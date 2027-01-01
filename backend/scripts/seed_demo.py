"""Seed local demo users, legacy tables, profile, approved contract, tools, and policies."""

from datetime import UTC, datetime
from uuid import uuid4

from sqlalchemy import create_engine, make_url, text

from app.core.config import get_settings
from app.core.security import hash_password
from app.db.models import PolicyDecision, Source, User
from app.db.session import SessionLocal, read_only_engine
from app.services import compiler, contracts, profiler

TENANT_ID = "demo-tenant"

LEGACY_SCHEMA = """
DROP TABLE IF EXISTS line_item;
DROP TABLE IF EXISTS ordr;
DROP TABLE IF EXISTS cust;
CREATE TABLE cust (
    cst_id INTEGER PRIMARY KEY,
    cst_nm TEXT NOT NULL,
    cst_st_cd TEXT,
    cst_crdt_hld_fl BOOLEAN NOT NULL DEFAULT FALSE,
    cst_email TEXT,
    cst_acct_bal NUMERIC(12, 2)
);
CREATE TABLE ordr (
    ord_id INTEGER PRIMARY KEY,
    cst_id INTEGER NOT NULL REFERENCES cust(cst_id),
    ord_dt DATE NOT NULL,
    ord_amt NUMERIC(12, 2) NOT NULL,
    ord_stat_cd TEXT NOT NULL
);
CREATE TABLE line_item (
    li_id INTEGER PRIMARY KEY,
    ord_id INTEGER NOT NULL REFERENCES ordr(ord_id),
    sku TEXT NOT NULL,
    li_qty INTEGER NOT NULL,
    li_amt NUMERIC(12, 2) NOT NULL
);
INSERT INTO cust VALUES
 (1, 'Northwind Trading', 'NY', FALSE, 'ops@northwind.example', 12500.00),
 (2, 'Cascade Foods', 'WA', TRUE, 'billing@cascade.example', -430.25),
 (3, 'Red Rock Logistics', 'CO', FALSE, 'ap@redrock.example', 8820.50),
 (4, 'Harbor Freight Co', 'CA', FALSE, NULL, 340.00);
INSERT INTO ordr VALUES
 (100, 1, '2026-01-12', 2400.00, 'OPEN'),
 (101, 2, '2026-01-14', 515.75, 'HOLD'),
 (102, 1, '2026-02-03', 980.00, 'PAID'),
 (103, 3, '2026-02-11', 1750.25, 'OPEN');
INSERT INTO line_item VALUES
 (1, 100, 'SKU-42', 2, 1200.00),
 (2, 100, 'SKU-17', 4, 600.00),
 (3, 101, 'SKU-99', 1, 515.75),
 (4, 102, 'SKU-17', 2, 490.00),
 (5, 103, 'SKU-42', 1, 1750.25);
GRANT SELECT ON ALL TABLES IN SCHEMA public TO unearth_ro;
"""

POLICIES: list[tuple[str, str, str]] = [
    ("viewer", "cust.cst_id", "allow"),
    ("viewer", "cust.cst_nm", "allow"),
    ("viewer", "cust.cst_st_cd", "allow"),
    ("viewer", "cust.cst_email", "mask"),
    ("viewer", "cust.cst_crdt_hld_fl", "deny"),
    ("viewer", "cust.cst_acct_bal", "deny"),
    ("viewer", "ordr.*", "allow"),
    ("viewer", "line_item.*", "deny"),
    ("reviewer", "cust.*", "allow"),
    ("reviewer", "cust.cst_email", "mask"),
    ("reviewer", "ordr.*", "allow"),
    ("reviewer", "line_item.*", "allow"),
    ("admin", "*", "allow"),
]


def _legacy_write_engine():
    settings = get_settings()
    url = make_url(settings.database_url.get_secret_value())
    admin_url = url.set(database="legacy_demo")
    return create_engine(admin_url, future=True)


def seed() -> None:
    legacy = _legacy_write_engine()
    with legacy.connect() as conn:
        for stmt in LEGACY_SCHEMA.strip().split(";"):
            if stmt.strip():
                conn.execute(text(stmt))
        conn.commit()
    legacy.dispose()

    with SessionLocal() as session:
        now = datetime.now(UTC)
        users = {
            "viewer": User(id=str(uuid4()), tenant_id=TENANT_ID, email="viewer@unearth.local", password_hash=hash_password("viewer-pass"), role="viewer", created_at=now),
            "reviewer": User(id=str(uuid4()), tenant_id=TENANT_ID, email="reviewer@unearth.local", password_hash=hash_password("reviewer-pass"), role="reviewer", created_at=now),
            "admin": User(id=str(uuid4()), tenant_id=TENANT_ID, email="admin@unearth.local", password_hash=hash_password("admin-pass"), role="admin", created_at=now),
        }
        for user in users.values():
            if session.execute(text("SELECT 1 FROM users WHERE email = :e"), {"e": user.email}).scalar_one_or_none() is None:
                session.add(user)
        session.commit()

        if session.execute(text("SELECT 1 FROM sources LIMIT 1")).scalar_one_or_none() is not None:
            print("Demo metadata already seeded")
            return

        source = Source(
            id=str(uuid4()),
            tenant_id=TENANT_ID,
            name="Legacy demo database",
            kind="postgres",
            connection_ref="legacy_demo",
            created_at=now,
        )
        session.add(source)
        session.flush()

        snapshot, columns, relationships = profiler.profile_source(read_only_engine())
        profiler.persist_profile(session, TENANT_ID, source.id, snapshot, columns, relationships)
        proposal = contracts.create_proposal(session, TENANT_ID, source, profiler.latest_profile(session, TENANT_ID, source.id))  # type: ignore[arg-type]
        contracts.approve_contract(session, TENANT_ID, proposal.id, users["admin"].id)
        compiler.compile_tools(session, TENANT_ID, proposal.id)

        for role, object_ref, effect in POLICIES:
            session.add(
                PolicyDecision(
                    id=str(uuid4()),
                    tenant_id=TENANT_ID,
                    role=role,
                    object_ref=object_ref,
                    effect=effect,
                    created_at=now,
                )
            )
        session.commit()
        print(f"Seeded demo: source={source.id} contract={proposal.id} columns={len(columns)} relationships={len(relationships)}")


if __name__ == "__main__":
    seed()
