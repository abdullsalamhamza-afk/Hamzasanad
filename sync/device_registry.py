
import json
from pathlib import Path
from datetime import datetime, timezone

from sync.device_identity import get_device_identity

PROJECT_ROOT = Path(__file__).resolve().parent.parent
REGISTRY_FILE = PROJECT_ROOT / "storage" / "device_registry.json"


def load_registry():
    if not REGISTRY_FILE.exists():
        return {"devices": []}

    with open(REGISTRY_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def register_current_device():
    identity = get_device_identity()
    registry = load_registry()

    now = datetime.now(timezone.utc).isoformat()

    device = {
        **identity,
        "last_seen": now,
        "status": "active"
    }

    devices = registry["devices"]

    for index, existing in enumerate(devices):
        if existing["device_id"] == identity["device_id"]:
            devices[index] = device
            break
    else:
        devices.append(device)

    registry["devices"] = devices

    with open(REGISTRY_FILE, "w", encoding="utf-8") as file:
        json.dump(registry, file, indent=4)

    return device


if __name__ == "__main__":
    device = register_current_device()

    print("Device registered successfully.")
    print("Device:", device["device_name"])
    print("Status:", device["status"])
    print("Last seen:", device["last_seen"])
