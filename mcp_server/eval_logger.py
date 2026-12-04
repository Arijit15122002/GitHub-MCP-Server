import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

# The database file will live in the project root (one level above this mcp_server/ folder)
DB_PATH = Path(__file__).resolve().parent.parent / "eval_logs.db"


def get_connection():
    """
    Open a connection to the SQLite database.
    row_factory lets us read columns by name instead of by index.
    """
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """
    Create the eval_logs table if it doesn't already exist.
    Safe to run every time the application starts.
    """
    conn = get_connection()
    try:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS eval_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tool_name TEXT NOT NULL,
                args TEXT,
                expected_tool TEXT,
                actual_tool TEXT,
                success INTEGER NOT NULL DEFAULT 1,
                error_message TEXT,
                created_at TEXT NOT NULL
            )
        """)
        conn.commit()
    finally:
        conn.close()


def log_tool_call(
    tool_name: str,
    args: dict | None = None,
    success: bool = True,
    error_message: str | None = None,
    expected_tool: str | None = None,
):
    """
    Record one MCP tool execution in the database.

    Parameters:
        tool_name:      The MCP tool that was called (e.g., "get_issues")
        args:           The arguments passed to the tool (stored as JSON text)
        success:        True if the tool worked, False if it errored
        error_message:  The error text if success is False
        expected_tool:  During testing, the tool we *expected* the AI to choose
    """
    init_db()  # make sure the table exists before writing

    conn = get_connection()
    try:
        conn.execute(
            """
            INSERT INTO eval_logs (
                tool_name, args, expected_tool, actual_tool,
                success, error_message, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                tool_name,
                json.dumps(args) if args is not None else None,
                expected_tool,
                tool_name,  # actual_tool is what was really called
                1 if success else 0,
                error_message,
                datetime.now(timezone.utc).isoformat(),
            ),
        )
        conn.commit()
    finally:
        conn.close()


def get_recent_logs(limit: int = 50):
    """
    Fetch the most recent tool call logs for the dashboard table.
    """
    init_db()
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


def get_metrics():
    """
    Return summary numbers for the dashboard cards.
    """
    init_db()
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
