import secrets


import json
import sqlite3

from fastapi import FastAPI, Depends, Header, HTTPException
from sync.device_registry import load_registry
from datetime import datetime, timezone
from pathlib import Path


from pydantic import BaseModel, Field


app = FastAPI(
    title="Trading Assistant Sync API",
    version="1.0.0"
)

DATABASE_PATH = (
    Path(__file__).resolve().parent.parent
    / "storage"
    / "assistant.db"
)

SECRET_PATH = (
    Path(__file__).resolve().parent.parent
    / "config"
    / "sync_secret.txt"
)

if not SECRET_PATH.exists():
    raise RuntimeError("Sync secret file is missing.")

SYNC_SECRET = SECRET_PATH.read_text(encoding="utf-8").strip()


def verify_sync_token(
    sync_token: str | None = Header(default=None, alias="X-Sync-Token")
):
    if not sync_token or not secrets.compare_digest(
        sync_token, SYNC_SECRET
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid or missing authentication token"
        )
        
def verify_registered_device(device_id: str):
    registry = load_registry()

    for device in registry.get("devices", []):
        if (
            device.get("device_id") == device_id
            and device.get("status") == "active"
        ):
            return True

    raise HTTPException(
        status_code=403,
        detail="Device is not registered or is inactive"
    )

class SyncItem(BaseModel):
    message_id: str = Field(min_length=1, max_length=100)
    device_id: str = Field(min_length=1, max_length=100)
    category: str = Field(min_length=1, max_length=50)
    payload: dict



def initialize_sync_storage():
    with sqlite3.connect(DATABASE_PATH) as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS sync_inbox (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                device_id TEXT NOT NULL,
                category TEXT NOT NULL,
                payload TEXT NOT NULL,
                received_at TEXT NOT NULL
            )
        """)

        columns = {
            row[1]
            for row in connection.execute(
                "PRAGMA table_info(sync_inbox)"
            ).fetchall()
        }

        if "message_id" not in columns:
            connection.execute(
                "ALTER TABLE sync_inbox ADD COLUMN message_id TEXT"
            )

        connection.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS
            idx_sync_inbox_device_message
            ON sync_inbox(device_id, message_id)
            WHERE message_id IS NOT NULL
        """)



initialize_sync_storage()


@app.get("/")
def home():
    return {
        "application": "Trading Assistant",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.now(timezone.utc).isoformat()
    }




@app.post("/sync/receive")
def receive_sync_item(
    item: SyncItem,
    authenticated: None = Depends(verify_sync_token)
):
    # Verify that the sender device is registered and active
    verify_registered_device(item.device_id)

    received_at = datetime.now(timezone.utc).isoformat()
    payload_json = json.dumps(item.payload)

    with sqlite3.connect(DATABASE_PATH) as connection:
        cursor = connection.execute(
            """
            INSERT INTO sync_inbox
            (message_id, device_id, category, payload, received_at)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT DO NOTHING
            """,
            (
                item.message_id,
                item.device_id,
                item.category,
                payload_json,
                received_at
            )
        )

        if cursor.rowcount == 0:
            existing = connection.execute(
                """
                SELECT id FROM sync_inbox
                WHERE device_id = ? AND message_id = ?
                """,
                (item.device_id, item.message_id)
            ).fetchone()

            return {
                "status": "duplicate",
                "saved_to_database": False,
                "item_id": existing[0] if existing else None,
                "message_id": item.message_id
            }

        item_id = cursor.lastrowid

    return {
        "status": "received",
        "saved_to_database": True,
        "item_id": item_id,
        "message_id": item.message_id,
        "device_id": item.device_id,
        "category": item.category,
        "received_at": received_at
    }





@app.get("/sync/inbox")
def get_sync_inbox(
    limit: int = 20,
    device_id: str | None = None,
    authenticated: None = Depends(verify_sync_token)
):
    if limit < 1 or limit > 100:
        return {
            "status": "error",
            "message": "Limit must be between 1 and 100"
        }

    if not device_id:
        return {
            "status": "error",
            "message": "Device ID is required"
        }

    with sqlite3.connect(DATABASE_PATH) as connection:
        connection.row_factory = sqlite3.Row

        rows = connection.execute(
            """
            SELECT
                id,
                message_id,
                device_id,
                category,
                payload,
                received_at
        FROM sync_inbox
        WHERE device_id != ?
        AND device_id IN (
                SELECT json_extract(value, '$.device_id')
                FROM json_each(?)
                WHERE json_extract(value, '$.status') = 'active'
        )
        ORDER BY id DESC
        LIMIT ?
        """,
        (
            device_id,
            json.dumps(load_registry().get("devices", [])),
            limit
        )
    ).fetchall()

    items = [
        {
            "id": row["id"],
            "message_id": row["message_id"],
            "device_id": row["device_id"],
            "category": row["category"],
            "payload": json.loads(row["payload"]),
            "received_at": row["received_at"]
        }
        for row in rows
    ]

    return {
        "status": "success",
        "count": len(items),
        "items": items
    }

