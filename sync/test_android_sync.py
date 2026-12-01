
import json
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError

# Read the existing sync token locally
secret_path = (
    Path(__file__).resolve().parent.parent
    / "config"
    / "sync_secret.txt"
)

token = secret_path.read_text(encoding="utf-8").strip()

# Simulated Android device identity
android_device_id = "android-test-device-001"

data = {
    "message_id": "android-inactive-device-test-001",    "device_id": android_device_id,
    "category": "analysis",
    "payload": {
        "symbol": "XAUUSD",
        "timeframe": "M15",
        "signal": "NO_SIGNAL",
        "test": True,
        "source": "Android simulation"
    }
}

request = Request(
    "http://127.0.0.1:8000/sync/receive",
    data=json.dumps(data).encode("utf-8"),
    headers={
        "Content-Type": "application/json",
        "X-Sync-Token": token
    },
    method="POST"
)

try:
    with urlopen(request) as response:
        print("HTTP Status:", response.status)
        print("Response:", response.read().decode("utf-8"))

except HTTPError as error:
    print("HTTP Status:", error.code)
    print("Response:", error.read().decode("utf-8"))
