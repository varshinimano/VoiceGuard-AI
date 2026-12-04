
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from voiceguard.app import create_app

sample_file = ROOT / "data" / "sample_calls.json"

with sample_file.open("r", encoding="utf-8") as file:
    sample_calls = json.load(file)

app = create_app()

with app.test_client() as client:
    response = client.post("/api/audit/batch", json=sample_calls)
    results = response.get_json()["results"]

    successful = sum(1 for item in results if item["ok"])
    print(f"Sample records loaded: {successful}/{len(sample_calls)}")

print("VoiceGuard AI is running at http://127.0.0.1:8000")
app.run(host="127.0.0.1", port=8000)
