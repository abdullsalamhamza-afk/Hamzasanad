import uuid

from sync.sync_manager import (
    add_sync_item,
    get_pending_items,
    update_sync_item_status,
    record_sync_attempt
)

from storage.database import get_connection

record_id = "manager-test-" + str(uuid.uuid4())

try:
    # 1. اختبار إضافة سجل
    item = add_sync_item(
        category="test",
        record_id=record_id,
        data={"symbol": "XAUUSD", "signal": "NO_SIGNAL"}
    )

    sync_id = item["sync_id"]
    print("Add:", item["status"] == "pending")

    # 2. اختبار منع التكرار
    duplicate = add_sync_item(
        category="test",
        record_id=record_id,
        data={"symbol": "BTCUSD"}
    )

    print("Duplicate prevention:", duplicate["sync_id"] == sync_id)

    # 3. اختبار جلب المعلّق
    pending = get_pending_items()

    print(
        "Pending retrieval:",
        any(x["sync_id"] == sync_id for x in pending)
    )

    # 4. اختبار تسجيل محاولة
    attempted = record_sync_attempt(
        sync_id,
        "Test connection error"
    )

    print("Attempt count:", attempted["attempt_count"] == 1)
    print("Error recording:", attempted["last_error"] == "Test connection error")

    # 5. اختبار تحديث الحالة
    updated = update_sync_item_status(sync_id, "sent")

    print("Status update:", updated["status"] == "sent")

finally:
    # حذف سجل الاختبار فقط
    with get_connection() as connection:
        connection.execute(
            "DELETE FROM sync_queue WHERE record_id = ? AND category = ?",
            (record_id, "test")
        )

    print("Test record cleaned up.")

# 6. فحص السجلات الأصلية
with get_connection() as connection:
    rows = connection.execute(
        "SELECT status, COUNT(*) AS total FROM sync_queue GROUP BY status"
    ).fetchall()

    print("Remaining SQLite records:", connection.execute(
        "SELECT COUNT(*) FROM sync_queue"
    ).fetchone()[0])

    for row in rows:
        print(f"{row['status']}: {row['total']}")