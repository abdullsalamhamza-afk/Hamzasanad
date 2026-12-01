import uuid

from storage.database import get_connection
from storage.repository import (
    add_sync_queue_item,
    get_pending_sync_items,
    update_sync_queue_status,
    record_sync_queue_attempt
)

sync_id = str(uuid.uuid4())

item = {
    "sync_id": sync_id,
    "category": "test",
    "record_id": "repository-test-001",
    "data": {
        "symbol": "XAUUSD",
        "signal": "NO_SIGNAL"
    },
    "created_at": "2026-11-23T00:00:00+00:00",
    "status": "pending",
    "attempt_count": 0,
    "last_attempt_at": None,
    "last_error": None
}

try:
    # 1. اختبار الإضافة
    saved = add_sync_queue_item(item)
    print("Add:", saved["sync_id"] == sync_id)

    # 2. اختبار منع التكرار
    duplicate = dict(item)
    duplicate["sync_id"] = str(uuid.uuid4())

    result = add_sync_queue_item(duplicate)
    print("Duplicate prevention:", result["sync_id"] == sync_id)

    # 3. اختبار جلب السجلات المعلقة
    pending = get_pending_sync_items()
    print("Pending retrieval:", any(x["sync_id"] == sync_id for x in pending))

    # 4. اختبار تسجيل محاولة
    record_sync_queue_attempt(sync_id, "Test connection error")

    # 5. اختبار تحديث الحالة
    update_sync_queue_status(sync_id, "sent")

    with get_connection() as connection:
        row = connection.execute(
            "SELECT * FROM sync_queue WHERE sync_id = ?",
            (sync_id,)
        ).fetchone()

        print("Status update:", row["status"] == "sent")
        print("Attempt count:", row["attempt_count"] == 1)
        print("Error recording:", row["last_error"] == "Test connection error")

finally:
    # حذف سجل الاختبار فقط
    with get_connection() as connection:
        connection.execute(
            "DELETE FROM sync_queue WHERE sync_id = ?",
            (sync_id,)
        )

    print("Test record cleaned up.")