"""Download 100 consecutive articles every 2,000 rows of the 2023-11-01 snapshot."""
from pathlib import Path
import json
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

root = Path(__file__).resolve().parent
session = requests.Session()
session.mount("https://", HTTPAdapter(max_retries=Retry(total=4, backoff_factor=1, status_forcelist=[429, 500, 502, 503, 504])))
articles = []
for offset in range(0, 31437, 2000):
    response = session.get("https://datasets-server.huggingface.co/rows", params={
        "dataset": "wikimedia/wikipedia", "config": "20231101.kn", "split": "train",
        "offset": offset, "length": 100}, timeout=90)
    response.raise_for_status()
    rows = response.json()["rows"]
    assert len(rows) == 100 and all(not item["truncated_cells"] for item in rows)
    articles.extend(item["row"] for item in rows)
assert len({row["id"] for row in articles}) == len(articles)
(root / "articles.jsonl").write_text("".join(json.dumps(a, ensure_ascii=False) + "\n" for a in articles), encoding="utf8", newline="\n")
