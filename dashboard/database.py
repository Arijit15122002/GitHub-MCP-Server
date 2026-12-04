import sqlite3
from pathlib import Path

# Points to the same eval_logs.db created by mcp_server/eval_logger.py
DB_PATH = Path(__file__).resolve().parent.parent / "eval_logs.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def get_metrics():
    """
    Returns summary numbers for dashboard cards:
    total calls, successes, failures, correct tool picks, wrong tool picks.
    """
    conn = get_connection()
    try:
        total = conn.execute("SELECT COUNT(*) FROM eval_logs").fetchone()[0]
        successes = conn.execute(
            "SELECT COUNT(*) FROM eval_logs WHERE success = 1"
        ).fetchone()[0]
        failures = conn.execute(
            "SELECT COUNT(*) FROM eval_logs WHERE success = 0"
        ).fetchone()[0]
        correct = conn.execute(
            """
            SELECT COUNT(*) FROM eval_logs
            WHERE expected_tool IS NOT NULL AND expected_tool = actual_tool
            """
        ).fetchone()[0]
        wrong = conn.execute(
            """
            SELECT COUNT(*) FROM eval_logs
            WHERE expected_tool IS NOT NULL AND expected_tool != actual_tool
            """
        ).fetchone()[0]
        return {
            "total": total,
            "successes": successes,
            "failures": failures,
            "correct_tool": correct,
            "wrong_tool": wrong,
        }
    finally:
        conn.close()


def get_recent_logs(limit: int = 50):
    """
    Returns the most recent tool call rows for the dashboard table.
    """
    conn = get_connection()
    try:
        rows = conn.execute(
            """
            SELECT * FROM eval_logs
            ORDER BY created_at DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()
