import uuid

from datetime import datetime, timezone

from storage.repository import (
    add_sync_queue_item,
    get_pending_sync_items,
    update_sync_queue_status,
    record_sync_queue_attempt,
    get_sync_queue_item
)


def add_sync_item(category, record_id, data):
    item = {
        "sync_id": str(uuid.uuid4()),
        "category": category,
        "record_id": record_id,
        "data": data,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "status": "pending",
        "attempt_count": 0,
        "last_attempt_at": None,
        "last_error": None
    }

    return add_sync_queue_item(item)


def get_pending_items():
    return get_pending_sync_items()


def update_sync_item_status(sync_id, new_status):
    update_sync_queue_status(sync_id, new_status)

    return get_sync_queue_item(sync_id)


def record_sync_attempt(sync_id, error=None):
    record_sync_queue_attempt(sync_id, error)

    return get_sync_queue_item(sync_id)


if __name__ == "__main__":
    item = add_sync_item(
        category="analysis",
        record_id="test-001",
        data={
            "symbol": "XAUUSD",
            "timeframe": "M15",
            "signal": "NO_SIGNAL"
        }
    )

    print("Sync item created successfully.")
    print("Category:", item["category"])
    print("Status:", item["status"])
    print("Pending items:", len(get_pending_items()))