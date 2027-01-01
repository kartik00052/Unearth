from app.services.drift import _diff_snapshots


def test_diff_snapshots_detects_schema_changes() -> None:
    baseline = {"cust": {"cst_id": "INTEGER", "cst_nm": "TEXT", "cst_old": "TEXT"}}
    current = {"cust": {"cst_id": "VARCHAR", "cst_nm": "TEXT", "cst_new": "TEXT"}, "ordr": {"ord_id": "INTEGER"}}
    events = _diff_snapshots("src-1", baseline, current)
    kinds = {(e.kind, e.object_ref) for e in events}
    assert ("column_type_changed", "cust.cst_id") in kinds
    assert ("column_removed", "cust.cst_old") in kinds
    assert ("column_added", "cust.cst_new") in kinds
    assert ("table_added", "ordr") in kinds
