from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def _token(email: str, password: str) -> str:
    response = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert response.status_code == 200, response.text
    return str(response.json()["access_token"])


def _headers(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def test_vertical_slice_profile_contract_tools_policy_mcp_and_audit() -> None:
    admin = _headers(_token("admin@unearth.local", "admin-pass"))
    viewer = _headers(_token("viewer@unearth.local", "viewer-pass"))
    assert client.get("/api/v1/me", headers=admin).json()["role"] == "admin"
    assert client.get("/api/v1/sources", headers=viewer).status_code == 200

    sources = client.get("/api/v1/sources", headers=admin).json()["items"]
    postgres_sources = [s for s in sources if s["kind"] == "postgres"]
    assert postgres_sources
    source_id = postgres_sources[0]["id"]

    profile_resp = client.post(f"/api/v1/sources/{source_id}/profile", headers=admin)
    assert profile_resp.status_code == 200, profile_resp.text
    profile = profile_resp.json()
    assert len(profile["columns"]) == 16
    assert len(profile["relationships"]) >= 3
    assert any("cust" in r["evidence"] for r in profile["relationships"])

    proposal_resp = client.post(f"/api/v1/sources/{source_id}/propose", headers=admin)
    assert proposal_resp.status_code == 200, proposal_resp.text
    contract = proposal_resp.json()
    assert contract["odcs_version"] == "3.2.0"
    assert contract["status"] == "draft"
    first_field = contract["fields"][0]
    edit_resp = client.patch(
        f"/api/v1/contracts/{contract['id']}/fields/{first_field['id']}",
        headers=admin,
        json={"meaning": "Verified customer identifier"},
    )
    assert edit_resp.status_code == 200
    assert any(f["meaning"] == "Verified customer identifier" for f in edit_resp.json()["fields"])

    approved = client.post(f"/api/v1/contracts/{contract['id']}/approve", headers=admin)
    assert approved.status_code == 200, approved.text
    assert approved.json()["status"] == "approved"

    compiled = client.post(f"/api/v1/contracts/{contract['id']}/compile", headers=admin)
    assert compiled.status_code == 200, compiled.text
    tools = compiled.json()
    assert len(tools) == 3
    cust_tool = next(t for t in tools if t["table_name"] == "cust")
    assert "%(key)s" in cust_tool["sql_template"]

    viewer_exec = client.post(
        f"/api/v1/tools/{cust_tool['id']}/execute", headers=viewer, json={"params": {"limit": 10}}
    )
    assert viewer_exec.status_code == 200, viewer_exec.text
    rows = viewer_exec.json()["rows"]
    assert rows
    assert "cst_acct_bal" not in rows[0]
    assert "cst_crdt_hld_fl" not in rows[0]
    assert viewer_exec.json()["masked_columns"] == ["cst_email"]
    assert all(row["cst_email"] == "***" for row in rows)

    admin_exec = client.post(
        f"/api/v1/tools/{cust_tool['id']}/execute", headers=admin, json={"params": {"key": 1}}
    )
    assert admin_exec.status_code == 200, admin_exec.text
    assert admin_exec.json()["row_count"] == 1
    assert "%(p_cst_id)s" in admin_exec.json()["sql"]
    assert "cst_acct_bal" in admin_exec.json()["rows"][0]

    bad_limit = client.post(
        f"/api/v1/tools/{cust_tool['id']}/execute", headers=admin, json={"params": {"limit": "1; DROP TABLE cust"}}
    )
    assert bad_limit.status_code == 400
    assert bad_limit.json()["error"]["code"] == "UNSAFE_SQL_REJECTED"

    drift = client.post(f"/api/v1/sources/{source_id}/drift-check", headers=admin)
    assert drift.status_code == 200
    assert drift.json()["has_drift"] is False

    csv_bytes = b"cst_id,cst_nm,cst_st_cd\n1,Ada,NY\n2,Grace,WA\n"
    upload = client.post("/api/v1/uploads", headers=admin, files={"file": ("demo.csv", csv_bytes, "text/csv")})
    assert upload.status_code == 201, upload.text
    csv_source_id = upload.json()["source_id"]
    csv_profile = client.get(f"/api/v1/profiles/{csv_source_id}", headers=admin)
    assert csv_profile.status_code == 200
    assert csv_profile.json()["columns"][0]["distinct_count"] == 2
    csv_proposal = client.post(f"/api/v1/sources/{csv_source_id}/propose", headers=admin)
    assert csv_proposal.status_code == 200
    csv_contract_id = csv_proposal.json()["id"]
    assert client.post(f"/api/v1/contracts/{csv_contract_id}/approve", headers=admin).status_code == 200
    csv_tools = client.post(f"/api/v1/contracts/{csv_contract_id}/compile", headers=admin).json()
    csv_exec = client.post(
        f"/api/v1/tools/{csv_tools[0]['id']}/execute", headers=admin, json={"params": {"limit": 5}}
    )
    assert csv_exec.status_code == 200, csv_exec.text
    assert csv_exec.json()["row_count"] == 2

    audit = client.get("/api/v1/audit", headers=admin)
    assert audit.status_code == 200
    assert audit.json()["total"] > 0
    assert all(item["redacted"] for item in audit.json()["items"])
