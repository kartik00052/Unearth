from pathlib import Path

from app.schemas import ColumnProfile
from app.services.profiler import detect_pii, mask_value, profile_csv_file


def test_csv_profiler_computes_independent_stats(tmp_path: Path) -> None:
    csv_path = tmp_path / "tiny.csv"
    csv_path.write_text("cst_id,cst_st_cd,cst_email\n1,NY,a@example.com\n2,WA,b@example.com\n1,NY,c@example.com\n", encoding="utf-8")
    snapshot, columns = profile_csv_file(csv_path, "cust")
    assert snapshot == {"cust": {"cst_id": "VARCHAR", "cst_st_cd": "VARCHAR", "cst_email": "VARCHAR"}}
    by_name = {c.column_name: c for c in columns}
    assert by_name["cst_id"].count == 3
    assert by_name["cst_id"].distinct_count == 2
    assert by_name["cst_id"].null_count == 0
    assert by_name["cst_id"].null_rate == 0.0
    assert by_name["cst_st_cd"].top_values == ["NY", "WA"]
    assert by_name["cst_email"].pii_types == ["EMAIL_ADDRESS"]
    assert all(v.startswith(("a", "b", "c")) for v in by_name["cst_email"].top_values)
    assert all("***" in v for v in by_name["cst_email"].top_values)


def test_detect_pii_and_mask_value() -> None:
    assert "CREDIT_CARD" in detect_pii("payment_card", ["4111-1111-1111-1111"])
    assert detect_pii("cst_id", ["1", "2", "3"]) == []
    assert mask_value("alice@example.com") == "a***m"
    assert mask_value("ab") == "***"


def test_column_profile_fields_are_typed() -> None:
    profile = ColumnProfile(
        table_name="t", column_name="c", data_type="INTEGER", count=2, null_count=0,
        null_rate=0.0, distinct_count=2, top_values=["1", "2"], histogram=[1, 1],
    )
    assert profile.count == 2
