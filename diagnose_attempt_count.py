import json

from pathlib import Path
from storage.database import get_connection

PROJECT_ROOT = Path(__file__).resolve().parent
JSON_FILE = PROJECT_ROOT / "storage" / "sync_queue.json"

with open(JSON_FILE, "r", encoding="utf-8") as file:
    original_items = json.load(file)["items"]

with get_connection() as connection:
    for item in original_items:
        row = connection.execute(
            "SELECT attempt_count FROM sync_queue WHERE sync_id = ?",
            (item["sync_id"],)
        ).fetchone()

        original = item.get("attempt_count", 0)
        migrated = row["attempt_count"]

        if original != migrated:
            print("Sync ID:", item["sync_id"])
            print("JSON value:", repr(original), type(original).__name__)
            print("SQLite value:", repr(migrated), type(migrated).__name__)
            print("-" * 40)