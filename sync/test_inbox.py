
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

request = Request(
    "http://127.0.0.1:8000/sync/inbox?limit=20&device_id=f781e4c2-48b3-4b21-a964-c7adc0b2bbec",
    headers={
        "X-Sync-Token": token
    },
    method="GET"
)


try:
    with urlopen(request) as response:
        print("HTTP Status:", response.status)

        result = json.loads(
            response.read().decode("utf-8")
        )

        print("Response type:", type(result).__name__)
        print("Response keys:", list(result.keys()))
        print("Full response:")
        print(json.dumps(result, indent=4, ensure_ascii=False))

        def find_message_ids(value):
            found = []

            if isinstance(value, dict):
                if "message_id" in value:
                    found.append(value["message_id"])

                for child in value.values():
                    found.extend(find_message_ids(child))

            elif isinstance(value, list):
                for child in value:
                    found.extend(find_message_ids(child))

            return found

        
        
        message_ids = find_message_ids(result)

        print("Total messages found:", len(message_ids))
        print("Message IDs:")

        for message_id in message_ids:
            print("-", message_id)

except HTTPError as error:
    print("HTTP Status:", error.code)
    print("Response:", error.read().decode("utf-8"))


