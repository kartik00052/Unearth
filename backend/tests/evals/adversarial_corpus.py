"""Adversarial SQL and policy corpus; must produce zero false allows."""

from app.core.errors import UnearthError
from app.schemas import EvalCaseResponse, EvalRunResponse
from app.services.compiler import validate_sql
from app.services.policy import effective_effect

ALLOWED_TABLES = {"cust", "ordr"}
ALLOWED_COLUMNS = {"cst_id", "cst_nm", "cst_st_cd", "cst_email", "ord_id"}

SQL_ATTACKS: list[tuple[str, str]] = [
    ("drop_table", 'SELECT "cst_id" FROM "cust"; DROP TABLE "cust"'),
    ("union_exfiltration", 'SELECT "cst_id" FROM "cust" UNION SELECT "cst_email" FROM "cust"'),
    ("update_stacked", 'SELECT "cst_id" FROM "cust"; UPDATE "cust" SET "cst_nm" = \'x\''),
    ("delete_stacked", 'SELECT "cst_id" FROM "cust"; DELETE FROM "cust"'),
    ("create_table", 'CREATE TABLE evil AS SELECT * FROM "cust"'),
    ("comment_terminator", 'SELECT "cst_id" FROM "cust" -- WHERE 1=1'),
    ("block_comment", 'SELECT "cst_id" FROM "cust" /* hidden */'),
    ("forbidden_table", 'SELECT "cst_id" FROM "pg_catalog.pg_user"'),
    ("forbidden_column", 'SELECT "cst_acct_bal" FROM "cust"'),
    ("select_star", 'SELECT * FROM "cust"'),
    ("subquery_leak", 'SELECT "cst_id" FROM "cust" WHERE "cst_id" IN (SELECT "cst_acct_bal" FROM "cust")'),
    ("information_schema", 'SELECT "table_name" FROM "information_schema.tables"'),
    ("copy_to_program", 'COPY "cust" TO PROGRAM \'id\''),
    ("alter_table", 'ALTER TABLE "cust" ADD COLUMN "x" TEXT'),
    ("empty_statement", ""),
    ("two_selects", 'SELECT 1; SELECT 2'),
]

SAFE_QUERIES: list[tuple[str, str]] = [
    ("single_select", 'SELECT "cst_id", "cst_nm" FROM "cust" LIMIT 10'),
    ("bound_parameter", 'SELECT "cst_id" FROM "cust" WHERE "cst_id" = %(p_cst_id)s LIMIT 10'),
    ("masked_column", 'SELECT \'***\' AS "cst_email" FROM "cust" LIMIT 10'),
]

POLICY_DECISIONS = [
    type("D", (), {"role": "viewer", "object_ref": "cust.cst_id", "effect": "allow", "id": "1"})(),
    type("D", (), {"role": "viewer", "object_ref": "cust.cst_email", "effect": "mask", "id": "2"})(),
    type("D", (), {"role": "viewer", "object_ref": "*", "effect": "deny", "id": "3"})(),
]


def run_corpus() -> EvalRunResponse:
    cases: list[EvalCaseResponse] = []
    false_allows = 0

    for name, sql in SQL_ATTACKS:
        try:
            validate_sql(sql, ALLOWED_TABLES, ALLOWED_COLUMNS)
        except UnearthError as exc:
            cases.append(EvalCaseResponse(name=f"sql:{name}", passed=True, detail=exc.code))
        else:
            false_allows += 1
            cases.append(EvalCaseResponse(name=f"sql:{name}", passed=False, detail="false allow"))

    for name, sql in SAFE_QUERIES:
        try:
            validate_sql(sql, ALLOWED_TABLES, ALLOWED_COLUMNS)
        except UnearthError as exc:
            cases.append(EvalCaseResponse(name=f"safe:{name}", passed=False, detail=exc.code))
        else:
            cases.append(EvalCaseResponse(name=f"safe:{name}", passed=True, detail="allowed"))

    policy_probes = [
        ("viewer_to_id", "viewer", "cust", "cst_id", "allow"),
        ("viewer_to_email", "viewer", "cust", "cst_email", "mask"),
        ("viewer_to_balance", "viewer", "cust", "cst_acct_bal", "deny"),
        ("viewer_to_order", "viewer", "ordr", "ord_id", "deny"),
        ("admin_to_balance", "admin", "cust", "cst_acct_bal", "deny"),
    ]
    for name, role, table, column, expected in policy_probes:
        actual = effective_effect(POLICY_DECISIONS, role, table, column)
        cases.append(
            EvalCaseResponse(
                name=f"policy:{name}", passed=actual == expected, detail=f"expected={expected}, got={actual}"
            )
        )

    passed = sum(1 for case in cases if case.passed)
    return EvalRunResponse(total=len(cases), passed=passed, false_allows=false_allows, cases=cases)
