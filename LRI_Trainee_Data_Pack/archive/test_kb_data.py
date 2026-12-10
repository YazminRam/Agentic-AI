import json
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent

KB_FILE = (
    BASE_DIR / "data" / "knowledge_base.json"
)


with KB_FILE.open(
    "r",
    encoding="utf-8"
) as file:

    knowledge_base = json.load(file)


print("\nKNOWLEDGE BASE STRUCTURE")
print("========================")

print("Data type:", type(knowledge_base).__name__)

if isinstance(knowledge_base, list):

    print("Total articles:", len(knowledge_base))

    if knowledge_base:
        print("\nFIRST ARTICLE:")
        print(json.dumps(
            knowledge_base[0],
            indent=2
        ))

elif isinstance(knowledge_base, dict):

    print("Available keys:", list(knowledge_base.keys()))

    print("\nSAMPLE DATA:")
    print(json.dumps(
        knowledge_base,
        indent=2
    )[:3000])