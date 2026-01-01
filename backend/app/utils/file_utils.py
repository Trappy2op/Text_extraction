import os, json
from datetime import datetime

OUTPUT_DIR = "extracted_json"

def save_json(data: dict):
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    name = f"ocr_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    path = os.path.join(OUTPUT_DIR, name)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)
    return path

