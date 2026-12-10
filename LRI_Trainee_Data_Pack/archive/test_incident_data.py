import json
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent

INCIDENT_FILE = (
    BASE_DIR / "data" / "active_incidents.json"
)


def inspect_incidents():

    with open(
        INCIDENT_FILE,
        encoding="utf-8"
    ) as file:

        incidents = json.load(file)

    print("\nACTIVE INCIDENT DATA")
    print("====================")

    print(json.dumps(
        incidents,
        indent=2
    ))


if __name__ == "__main__":
    inspect_incidents()