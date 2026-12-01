import json
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError

secret_path = (
    Path(__file__).resolve().parent.parent
    / "config"
    / "sync_secret.txt"
)

token = secret_path.read_text(encoding="utf-8").strip()

data = {
    "message_id": "auth-test-001",
    "device_id": "f781e4c2-48b3-4b21-a964-c7adc0b2bbec",
    "category": "analysis",
    "payload": {
        "symbol": "XAUUSD",
        "timeframe": "M15",
        "signal": "NO_SIGNAL",
        "test": True
    }
}


def test_request(name, headers, expected_status):
    request = Request(
        "http://127.0.0.1:8000/sync/receive",
        data=json.dumps(data).encode("utf-8"),
        headers=headers,
        method="POST"
    )

    try:
        with urlopen(request) as response:
            status = response.status
            body = response.read().decode("utf-8")

    except HTTPError as error:
        status = error.code
        body = error.read().decode("utf-8")

    print(f"\n{name}")
    print("HTTP Status:", status)
    print("Response:", body)
    print("Test:", "PASS" if status == expected_status else "FAIL")


test_request(
    "Valid token",
    {
        "Content-Type": "application/json",
        "X-Sync-Token": token
    },
    200
)

test_request(
    "Missing token",
    {
        "Content-Type": "application/json"
    },
    401
)

test_request(
    "Invalid token",
    {
        "Content-Type": "application/json",
        "X-Sync-Token": "invalid-test-token"
    },
    401
)