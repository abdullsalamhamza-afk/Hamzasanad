from storage.database import initialize_database, get_connection

initialize_database()

with get_connection() as connection:
    result = connection.execute(
        "SELECT name FROM sqlite_master WHERE type = ? AND name = ?",
        ("table", "sync_queue")
    ).fetchone()

    if result:
        print("SUCCESS: sync_queue table exists.")
    else:
        print("ERROR: sync_queue table was not found.")