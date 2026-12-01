
import json

from pathlib import Path
from storage.database import get_connection


PROJECT_ROOT = Path(__file__).resolve().parent
JSON_FILE = PROJECT_ROOT / "storage" / "sync_queue.json"


with open(JSON_FILE, "r", encoding="utf-8") as file:
    original_items = json.load(file)["items"]


with get_connection() as connection:
    rows = connection.execute(
        "SELECT * FROM sync_queue"
    ).fetchall()

    migrated_items = {
        row["sync_id"]: row
        for row in rows
    }

    errors = []

    for item in original_items:
        row = migrated_items.get(item["sync_id"])

        if row is None:
            errors.append(f"Missing: {item['sync_id']}")
            continue

        if row["category"] != item["category"]:
            errors.append(f"Category mismatch: {item['sync_id']}")

        if row["record_id"] != item["record_id"]:
            errors.append(f"Record ID mismatch: {item['sync_id']}")

        if json.loads(row["data"]) != item["data"]:
            errors.append(f"Data mismatch: {item['sync_id']}")

        for field in (
            "created_at",
            "status",
            "attempt_count",
            "last_attempt_at",
            "last_error"
        ):
            expected = item.get(field, 0) if field == "attempt_count" else item.get(field)

            if row[field] != expected:
                errors.append(f"{field} mismatch: {item['sync_id']}")

    print("JSON records:", len(original_items))
    print("SQLite records:", len(rows))

    for status in ("pending", "sent", "failed"):
        count = sum(row["status"] == status for row in rows)
        print(f"{status}: {count}")

    if not errors and len(rows) == len(original_items):
        print("SUCCESS: All records migrated correctly.")
    else:
        print("ERRORS:", errors)
