

import os
import sqlite3
from pathlib import Path

# Database file location
DB_PATH = Path(
    os.environ.get(
        "TIMETRACK_DB_PATH",
        Path(__file__).parent / "timetrack.db"
    )
)


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS time_entries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            employee_name TEXT NOT NULL,
            project TEXT NOT NULL,
            entry_date TEXT NOT NULL,
            hours REAL NOT NULL,
            description TEXT NOT NULL DEFAULT ''
        )
    """)

    count = conn.execute(
        "SELECT COUNT(*) FROM time_entries"
    ).fetchone()[0]

    if count == 0:
        seed = [
            ("Asha Patel", "Website Redesign", "2026-09-08", 6.5, "Homepage layout"),
            ("Rahul Mehta", "Internal Tools", "2026-09-09", 8.0, "Dashboard bug fixes"),
        ]

        conn.executemany(
            """
            INSERT INTO time_entries
            (employee_name, project, entry_date, hours, description)
            VALUES (?, ?, ?, ?, ?)
            """,
            seed,
        )

        conn.commit()

    conn.close()


def log_time(employee_name, project, entry_date, hours, description=""):
    if hours <= 0:
        raise ValueError("hours must be a positive number")

    conn = get_connection()

    cursor = conn.execute(
        """
        INSERT INTO time_entries
        (employee_name, project, entry_date, hours, description)
        VALUES (?, ?, ?, ?, ?)
        """,
        (employee_name, project, entry_date, hours, description),
    )

    conn.commit()

    row = conn.execute(
        "SELECT * FROM time_entries WHERE id = ?",
        (cursor.lastrowid,),
    ).fetchone()

    conn.close()

    return dict(row)


def get_project_summary(project: str) -> dict:
    conn = get_connection()

    rows = conn.execute(
        """
        SELECT employee_name, SUM(hours) AS total_hours
        FROM time_entries
        WHERE project = ?
        GROUP BY employee_name
        ORDER BY employee_name
        """,
        (project,),
    ).fetchall()

    conn.close()

    if not rows:
        raise ValueError(f"No time logged against project '{project}'")

    by_employee = {
        row["employee_name"]: row["total_hours"]
        for row in rows
    }

    return {
        "project": project,
        "total_hours": sum(by_employee.values()),
        "by_employee": by_employee,
    }

def get_timesheet(employee_name: str, start_date=None, end_date=None) -> list[dict]:
    conn = get_connection()

    query = """
        SELECT *
        FROM time_entries
        WHERE LOWER(employee_name) = LOWER(?)
    """
    params = [employee_name]

    if start_date:
        query += " AND entry_date >= ?"
        params.append(start_date)

    if end_date:
        query += " AND entry_date <= ?"
        params.append(end_date)

    query += " ORDER BY entry_date"

    rows = conn.execute(query, params).fetchall()
    conn.close()

    return [dict(row) for row in rows]


def list_projects() -> list[str]:
    conn = get_connection()

    rows = conn.execute("""
        SELECT DISTINCT project
        FROM time_entries
        ORDER BY project
    """).fetchall()

    conn.close()

    return [row["project"] for row in rows]


def list_all_entries() -> list[dict]:
    conn = get_connection()

    rows = conn.execute("""
        SELECT *
        FROM time_entries
        ORDER BY entry_date DESC, id DESC
    """).fetchall()

    conn.close()

    return [dict(row) for row in rows]
