from __future__ import annotations

import os
from collections.abc import Generator
from urllib.parse import quote_plus

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker


def _build_connection_url() -> str:
    driver = quote_plus(os.getenv("DB_DRIVER", "ODBC Driver 17 for SQL Server"))
    trust = "yes" if os.getenv("DB_TRUST_SERVER_CERTIFICATE", "true").lower() == "true" else "no"
    username = os.getenv("DB_USERNAME", "")
    password = os.getenv("DB_PASSWORD", "")
    server = os.getenv("DB_SERVER", "")
    database = os.getenv("DB_DATABASE", "")
    return (
        f"mssql+pyodbc://{username}:{password}"
        f"@{server}/{database}"
        f"?driver={driver}&TrustServerCertificate={trust}"
    )


engine = create_engine(_build_connection_url(), echo=False)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def row_to_dict(row) -> dict | None:
    if row is None:
        return None
    return dict(row._mapping)
