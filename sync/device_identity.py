
import json
import uuid
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
IDENTITY_FILE = PROJECT_ROOT / "storage" / "device_identity.json"


def get_device_identity():
    if IDENTITY_FILE.exists():
        with open(IDENTITY_FILE, "r", encoding="utf-8") as file:
            return json.load(file)

    identity = {
        "device_id": str(uuid.uuid4()),
        "device_name": "Windows PC",
        "device_type": "windows"
    }

    with open(IDENTITY_FILE, "w", encoding="utf-8") as file:
        json.dump(identity, file, indent=4)

    return identity


if __name__ == "__main__":
    identity = get_device_identity()

    print("Device identity initialized successfully.")
    print("Device name:", identity["device_name"])
    print("Device type:", identity["device_type"])
    print("Device ID:", identity["device_id"])
