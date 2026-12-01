import json

from datetime import datetime, timezone
from storage.database import get_connection

def save_analysis(symbol, timeframe, signal, analysis):
    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO analysis_history
            (symbol, timeframe, signal, analysis)
            VALUES (?, ?, ?, ?)
            """,
            (symbol, timeframe, signal, analysis)
        )


def get_recent_analyses(limit=20):
    with get_connection() as connection:
        return connection.execute(
            """
            SELECT *
            FROM analysis_history
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,)
        ).fetchall()


def save_message(role, message):
    if role not in ("user", "assistant"):
        raise ValueError("Invalid conversation role")

    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO conversations (role, message)
            VALUES (?, ?)
            """,
            (role, message)
        )


def get_recent_messages(limit=50):
    with get_connection() as connection:
        return connection.execute(
            """
            SELECT *
            FROM conversations
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,)
        ).fetchall()
        
def _convert_sync_row(row):
    if row is None:
        return None

    item = dict(row)
    item["data"] = json.loads(item["data"])

    return item


def add_sync_queue_item(item):
    with get_connection() as connection:
        connection.execute("BEGIN IMMEDIATE")

        existing = connection.execute(
            """
            SELECT *
            FROM sync_queue
            WHERE category = ? AND record_id = ?
            """,
            (item["category"], item["record_id"])
        ).fetchone()

        if existing:
            return _convert_sync_row(existing)

        connection.execute(
            """
            INSERT INTO sync_queue (
                sync_id,
                category,
                record_id,
                data,
                created_at,
                status,
                attempt_count,
                last_attempt_at,
                last_error
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                item["sync_id"],
                item["category"],
                item["record_id"],
                json.dumps(item["data"], ensure_ascii=False),
                item["created_at"],
                item["status"],
                item["attempt_count"],
                item["last_attempt_at"],
                item["last_error"]
            )
        )

        saved = connection.execute(
            "SELECT * FROM sync_queue WHERE sync_id = ?",
            (item["sync_id"],)
        ).fetchone()

        return _convert_sync_row(saved)


def get_pending_sync_items():
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT *
            FROM sync_queue
            WHERE status = 'pending'
            ORDER BY created_at ASC
            """
        ).fetchall()

        return [_convert_sync_row(row) for row in rows]


def update_sync_queue_status(sync_id, new_status):
    allowed_statuses = ("pending", "sent", "failed")

    if new_status not in allowed_statuses:
        raise ValueError("Invalid sync status")

    with get_connection() as connection:
        cursor = connection.execute(
            """
            UPDATE sync_queue
            SET status = ?
            WHERE sync_id = ?
            """,
            (new_status, sync_id)
        )

        if cursor.rowcount == 0:
            raise ValueError("Sync item not found")

        return True


def record_sync_queue_attempt(sync_id, error=None):
    now = datetime.now(timezone.utc).isoformat()

    clean_error = error.strip() if error and error.strip() else None

    with get_connection() as connection:
        cursor = connection.execute(
            """
            UPDATE sync_queue
            SET
                attempt_count = attempt_count + 1,
                last_attempt_at = ?,
                last_error = ?
            WHERE sync_id = ?
            """,
            (now, clean_error, sync_id)
        )

        if cursor.rowcount == 0:
            raise ValueError("Sync item not found")

        return True

def get_sync_queue_item(sync_id):
    with get_connection() as connection:
        row = connection.execute(
            """
            SELECT *
            FROM sync_queue
            WHERE sync_id = ?
            """,
            (sync_id,)
        ).fetchone()

        return _convert_sync_row(row)