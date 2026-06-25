import json
import os
import time
import uuid

HISTORY_FILE = "./data/history.json"


def _ensure():
    os.makedirs(os.path.dirname(HISTORY_FILE), exist_ok=True)
    if not os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "w") as f:
            json.dump([], f)


def load_all() -> list:
    _ensure()
    with open(HISTORY_FILE) as f:
        return json.load(f)


def save_one(record: dict):
    _ensure()
    record.setdefault("id", uuid.uuid4().hex[:12])
    record.setdefault("created_at", int(time.time()))
    data = load_all()
    data.insert(0, record)
    with open(HISTORY_FILE, "w") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def search(keyword: str) -> list:
    if not keyword:
        return load_all()
    kw = keyword.lower()
    return [r for r in load_all() if kw in json.dumps(r, ensure_ascii=False).lower()]


def get_by_id(record_id: str) -> dict | None:
    for r in load_all():
        if r.get("id") == record_id:
            return r
    return None