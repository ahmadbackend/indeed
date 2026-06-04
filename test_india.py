"""Test the same API key against in.indeed.com (Bangalore)."""
import json
import sys
from pathlib import Path
from curl_cffi import requests

ROOT = Path(__file__).parent
QUERY = (ROOT / "test-query.graphql").read_text(encoding="utf-8")

API_URL = "https://apis.indeed.com/graphql"
KEY = (
    "db7ac28c69eff9413df48909e55558cf"
    "4bf371590d8bef3165e4facbb7277a39"
)

variables = {
    "what": "software engineer",
    "location": {
        "where": "Bangalore, Karnataka",
        "radius": 25,
        "radiusUnit": "MILES",
    },
    "limit": 10,
}

headers = {
    "Content-Type": "application/json",
    "Accept": "application/json",
    "Origin": "https://in.indeed.com",
    "Referer": (
        "https://in.indeed.com/jobs?"
        "q=software+engineer&l=Bangalore"
    ),
    "indeed-co": "IN",
    "indeed-locale": "en-IN",
    "indeed-api-key": KEY,
}

session = requests.Session(impersonate="chrome")
resp = session.post(
    API_URL,
    json={"query": QUERY, "variables": variables},
    headers=headers,
    timeout=60,
)
print(f"status={resp.status_code} len={len(resp.text)}", file=sys.stderr)
data = resp.json()
(ROOT / "result_india.json").write_text(
    json.dumps(data, indent=2, ensure_ascii=False),
    encoding="utf-8",
)
if "errors" in data and data.get("data") in (None, {}):
    print(
        json.dumps(data["errors"], indent=2, ensure_ascii=False),
        file=sys.stderr,
    )
else:
    p = data["data"]["jobSearch"]
    print(
        f"OK estimatedTotal={p['estimatedTotalResultsCount']} "
        f"({p['estimatedTotalResultsCountType']}) "
        f"returned={len(p['results'])}",
        file=sys.stderr,
    )
