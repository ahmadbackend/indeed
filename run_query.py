"""Try each candidate OneGraph key against the jobSearch endpoint."""
import json
import sys
from pathlib import Path
from curl_cffi import requests

ROOT = Path(__file__).parent
QUERY = (ROOT / "test-query.graphql").read_text(encoding="utf-8")
VARIABLES = json.loads(
    (ROOT / "test-vars.json").read_text(encoding="utf-8")
)

API_URL = "https://apis.indeed.com/graphql"

# Keys scraped from the live Cairo SERP via camoufox.
KEYS = [
    "932ff348f4e5e04e956959091a9da709cae3b75063cb1a79ada0e62bd198fd0a",
    "db7ac28c69eff9413df48909e55558cf4bf371590d8bef3165e4facbb7277a39",
    "8a0b9a0515af41addb33361deed717802de3577937ca4b28d5cbdaf56d947dc9",
    "4086ceca9111dcf325f624ef9a6bd663960b35b3ca93a109c0ec4ec12557c55e",
    "4478d7e8947a5d00ef519267aceb40da79a62388a57366b00e5a0c090533c6fd",
    "eac18cd3a45d091ee9e8bd4b3b181c30303c641d383cb69f86dfdab1876f9047",
]

session = requests.Session(impersonate="chrome")
payload = {"query": QUERY, "variables": VARIABLES}

base_headers = {
    "Content-Type": "application/json",
    "Accept": "application/json",
    "Origin": "https://eg.indeed.com",
    "Referer": "https://eg.indeed.com/jobs?q=software+engineer&l=Cairo",
    "indeed-co": "EG",
    "indeed-locale": "en-EG",
}

winner = None
for key in KEYS:
    headers = {**base_headers, "indeed-api-key": key}
    resp = session.post(
        API_URL, json=payload, headers=headers, timeout=60
    )
    body = resp.text
    is_forbidden = "FORBIDDEN" in body or "does not have access" in body
    has_data = '"jobSearch"' in body and '"results"' in body
    flag = (
        "OK" if has_data else
        "FORBIDDEN" if is_forbidden else
        "OTHER"
    )
    print(
        f"[{flag}] key={key[:12]}... "
        f"status={resp.status_code} len={len(body)}",
        file=sys.stderr,
    )
    if has_data:
        winner = (key, resp)
        break
    # Show first error message to know why
    try:
        msg = resp.json().get("errors", [{}])[0].get("message", "")
        print(f"    msg: {msg[:200]}", file=sys.stderr)
    except Exception:
        pass

if winner:
    key, resp = winner
    print(f"\n=== WORKING KEY: {key} ===\n", file=sys.stderr)
    data = resp.json()
    out_path = ROOT / "result.json"
    out_path.write_text(
        json.dumps(data, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(f"saved {out_path}", file=sys.stderr)
    # Concise summary to stderr (ASCII-only).
    p = data["data"]["jobSearch"]
    print(
        f"estimatedTotal={p['estimatedTotalResultsCount']} "
        f"({p['estimatedTotalResultsCountType']})  "
        f"results_returned={len(p['results'])}",
        file=sys.stderr,
    )
else:
    print("\nNo key returned job-search results.", file=sys.stderr)
