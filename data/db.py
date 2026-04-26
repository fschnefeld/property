from pathlib import Path

import duckdb
import streamlit as st

_DB_PATH = str(Path(__file__).parent / "app.duckdb")


@st.cache_resource
def get_db() -> duckdb.DuckDBPyConnection:
    con = duckdb.connect(_DB_PATH)
    _init(con)
    return con


def _init(con: duckdb.DuckDBPyConnection) -> None:
    con.execute("""
        CREATE TABLE IF NOT EXISTS saved_profiles (
            id              INTEGER,
            name            VARCHAR NOT NULL,
            gross_income    DOUBLE,
            savings         DOUBLE,
            existing_debt   DOUBLE,
            has_coapplicant BOOLEAN,
            partner_income  DOUBLE,
            rk_product      VARCHAR,
            bk_product      VARCHAR,
            region_filter   VARCHAR,
            max_gearing     DOUBLE,
            created_at      TIMESTAMP DEFAULT NOW()
        )
    """)
    con.execute("""
        CREATE TABLE IF NOT EXISTS assessments (
            id           INTEGER,
            label        VARCHAR,
            asking_price DOUBLE,
            size_sqm     DOUBLE,
            neighborhood VARCHAR,
            notes        VARCHAR,
            assessed_at  TIMESTAMP DEFAULT NOW()
        )
    """)


def save_profile(con: duckdb.DuckDBPyConnection, name: str, data: dict) -> None:
    next_id = con.execute("SELECT COALESCE(MAX(id), 0) + 1 FROM saved_profiles").fetchone()[0]
    con.execute(
        """INSERT INTO saved_profiles
           (id, name, gross_income, savings, existing_debt, has_coapplicant,
            partner_income, rk_product, bk_product, region_filter, max_gearing)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        [next_id, name, data["gross_income"], data["savings"], data["existing_debt"],
         data.get("has_coapplicant", False), data.get("partner_income", 0),
         data["rk_product"], data["bk_product"],
         ",".join(data.get("region_filter", [])), data.get("max_gearing", 3.5)],
    )


def load_profiles(con: duckdb.DuckDBPyConnection) -> list[dict]:
    rows = con.execute(
        "SELECT id, name, gross_income, savings, existing_debt, has_coapplicant, "
        "partner_income, rk_product, bk_product, region_filter, max_gearing "
        "FROM saved_profiles ORDER BY created_at DESC"
    ).fetchall()
    cols = ["id", "name", "gross_income", "savings", "existing_debt",
            "has_coapplicant", "partner_income", "rk_product", "bk_product",
            "region_filter", "max_gearing"]
    return [dict(zip(cols, r)) for r in rows]


def delete_profile(con: duckdb.DuckDBPyConnection, profile_id: int) -> None:
    con.execute("DELETE FROM saved_profiles WHERE id = ?", [profile_id])


def save_assessment(con: duckdb.DuckDBPyConnection, label: str, asking_price: float,
                    size_sqm: float, neighborhood: str, notes: str = "") -> None:
    next_id = con.execute("SELECT COALESCE(MAX(id), 0) + 1 FROM assessments").fetchone()[0]
    con.execute(
        "INSERT INTO assessments (id, label, asking_price, size_sqm, neighborhood, notes) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        [next_id, label or "—", asking_price, size_sqm, neighborhood, notes],
    )


def load_assessments(con: duckdb.DuckDBPyConnection) -> list[dict]:
    rows = con.execute(
        "SELECT id, label, asking_price, size_sqm, neighborhood, notes, assessed_at "
        "FROM assessments ORDER BY assessed_at DESC LIMIT 30"
    ).fetchall()
    cols = ["id", "label", "asking_price", "size_sqm", "neighborhood", "notes", "assessed_at"]
    return [dict(zip(cols, r)) for r in rows]


def delete_assessment(con: duckdb.DuckDBPyConnection, assessment_id: int) -> None:
    con.execute("DELETE FROM assessments WHERE id = ?", [assessment_id])
