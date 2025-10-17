"""Utility functions for the educational honeypot.

Provides:
- SQLite initialization and insert helpers
- Simple, offline IP geolocation stub (no network calls)

Notes:
- Database file lives in ../data/honeypot.db relative to this file.
- Table is created automatically if it doesn't exist.
"""
from __future__ import annotations

import json
import os
import sqlite3
from contextlib import contextmanager
from datetime import datetime
from typing import Any, Dict, Optional

# Paths
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))
DATA_DIR = os.path.join(BASE_DIR, "data")
DB_FILE = os.path.join(DATA_DIR, "honeypot.db")


def get_db_path() -> str:
    return DB_FILE


def ensure_data_dir() -> None:
    os.makedirs(DATA_DIR, exist_ok=True)


@contextmanager
def get_conn():
    ensure_data_dir()
    conn = sqlite3.connect(DB_FILE)
    try:
        yield conn
    finally:
        conn.close()


def init_db() -> None:
    """Create the attempts table if it doesn't exist."""
    with get_conn() as conn:
        cur = conn.cursor()
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS attempts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ts_utc TEXT NOT NULL,
                ip TEXT,
                user_agent TEXT,
                username TEXT,
                password TEXT,
                geo_json TEXT
            )
            """
        )
        conn.commit()


def log_attempt(*, ip: str, user_agent: str, username: str, password: str, geo: Optional[Dict[str, Any]] = None) -> None:
    """Insert a login attempt row into SQLite.

    Parameters
    - ip: source IP string (may be proxied)
    - user_agent: user agent string
    - username, password: captured credentials
    - geo: optional geolocation dict (will be json-dumped)
    """
    init_db()  # safe to call repeatedly
    ts = datetime.utcnow().isoformat() + "Z"
    geo_json = json.dumps(geo or {}, ensure_ascii=False)
    with get_conn() as conn:
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO attempts (ts_utc, ip, user_agent, username, password, geo_json)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (ts, ip, user_agent, username, password, geo_json),
        )
        conn.commit()


def stub_geolocate_ip(ip: Optional[str]) -> Dict[str, Any]:
    """Return a deterministic fake geolocation payload for a given IP.

    This function DOES NOT perform any network requests. It's a pure function
    intended for demos and unit tests. You can swap this with a real geolocator
    by calling a free API service in a production-like environment (not recommended
    for a honeypot), but keep it offline for this educational repo.
    """
    if not ip:
        return {"continent": "Unknown", "country": "Unknown", "asn": None}

    # Very naive hashing to pick a country from a small pool for variety
    pool = [
        ("North America", "United States"),
        ("Europe", "Germany"),
        ("Asia", "India"),
        ("South America", "Brazil"),
        ("Africa", "South Africa"),
        ("Oceania", "Australia"),
    ]
    idx = sum(ord(c) for c in ip if c.isdigit() or c == '.') % len(pool)
    cont, country = pool[idx]
    return {
        "ip": ip,
        "continent": cont,
        "country": country,
        "asn": 64512 + idx,  # RFC 6996 private ASN range sample
        "source": "stub",
    }
