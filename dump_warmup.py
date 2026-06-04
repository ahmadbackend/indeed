"""Dump warmup HTML to disk so we can grep for the GraphQL header convention."""
from curl_cffi import requests

session = requests.Session(impersonate="chrome")
r = session.get(
    "https://eg.indeed.com/jobs?q=software+engineer&l=Cairo",
    headers={"Accept-Language": "en-US,en;q=0.9"},
    timeout=30,
)
print("status:", r.status_code, "len:", len(r.text))
open("g:/indeed/warmup.html", "w", encoding="utf-8").write(r.text)
