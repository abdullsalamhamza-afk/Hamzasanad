from storage.database import get_connection

with get_connection() as connection:
    result = connection.execute(
        "PRAGMA integrity_check"
    ).fetchone()[0]

print("Database integrity:", result)

if result == "ok":
    print("SUCCESS: Database is healthy.")
else:
    print("WARNING: Database integrity issue detected.")