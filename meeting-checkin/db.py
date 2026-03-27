from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List, Optional, Tuple


DB_PATH = Path(__file__).resolve().parent / "meeting.db"


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    conn = get_conn()
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS meetings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                token TEXT NOT NULL UNIQUE,
                meeting_name TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS checkins (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                meeting_id INTEGER NOT NULL,
                attendee_name TEXT NOT NULL,
                checkin_time TEXT NOT NULL,
                UNIQUE(meeting_id, attendee_name),
                FOREIGN KEY(meeting_id) REFERENCES meetings(id)
            )
            """
        )
        conn.commit()
    finally:
        conn.close()


def create_meeting(token: str, meeting_name: str) -> int:
    conn = get_conn()
    try:
        cur = conn.execute(
            "INSERT INTO meetings(token, meeting_name, created_at) VALUES(?,?,datetime('now'))",
            (token, meeting_name),
        )
        conn.commit()
        return int(cur.lastrowid)
    finally:
        conn.close()


def get_meeting_by_token(token: str) -> Optional[sqlite3.Row]:
    conn = get_conn()
    try:
        cur = conn.execute("SELECT * FROM meetings WHERE token = ?", (token,))
        return cur.fetchone()
    finally:
        conn.close()


def upsert_checkin(meeting_id: int, attendee_name: str) -> None:
    conn = get_conn()
    try:
        conn.execute(
            """
            INSERT INTO checkins(meeting_id, attendee_name, checkin_time)
            VALUES(?,?,datetime('now'))
            ON CONFLICT(meeting_id, attendee_name)
            DO UPDATE SET
              checkin_time = excluded.checkin_time
            """,
            (meeting_id, attendee_name),
        )
        conn.commit()
    finally:
        conn.close()


def list_checkins(meeting_id: int) -> List[sqlite3.Row]:
    conn = get_conn()
    try:
        cur = conn.execute(
            """
            SELECT attendee_name, checkin_time
            FROM checkins
            WHERE meeting_id = ?
            ORDER BY checkin_time ASC, attendee_name ASC
            """,
            (meeting_id,),
        )
        return list(cur.fetchall())
    finally:
        conn.close()


def count_checkins(meeting_id: int) -> int:
    conn = get_conn()
    try:
        cur = conn.execute(
            "SELECT COUNT(1) AS c FROM checkins WHERE meeting_id = ?",
            (meeting_id,),
        )
        row = cur.fetchone()
        return int(row["c"]) if row else 0
    finally:
        conn.close()

