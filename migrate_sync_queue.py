
import json

from pathlib import Path
from storage.database import initialize_database, get_connection


PROJECT_ROOT = Path(__file__).resolve().parent
JSON_FILE = PROJECT_ROOT / "storage" / "sync_queue.json"


def migrate_sync_queue():
    if not JSON_FILE.exists():
        raise FileNotFoundError("Sync queue JSON file not found.")

    with open(JSON_FILE, "r", encoding="utf-8") as file:
        queue = json.load(file)

    items = queue.get("items")

    if not isinstance(items, list):
        raise ValueError("Invalid sync queue format.")

    initialize_database()

    with get_connection() as connection:
        for item in items:
            connection.execute(
                """
                INSERT OR IGNORE INTO sync_queue (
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
                    item.get("attempt_count", 0),
                    item.get("last_attempt_at"),
                    item.get("last_error")
                )
            )

        connection.commit()

        total = connection.execute(
            "SELECT COUNT(*) FROM sync_queue"
        ).fetchone()[0]

        print("Migration completed.")
        print("SQLite total records:", total)


if __name__ == "__main__":
    migrate_sync_queue()
