"""Load the Indeed Cairo SERP with camoufox and dump all leaked API keys."""
import re
import sys
from camoufox.sync_api import Camoufox

URL = "https://eg.indeed.com/jobs?q=software+engineer&l=Cairo"

pat_keys = re.compile(
    r'(oneGraph\w*)\s*"?:\s*"([0-9a-fA-F]{32,})"'
)
pat_apikey = re.compile(r'"(?:apiKey|api_key|apikey)"\s*:\s*"([^"]{16,})"')

with Camoufox(headless=False, humanize=True) as browser:
    page = browser.new_page()
    page.goto(URL, wait_until="domcontentloaded", timeout=60000)
    # Wait for Cloudflare challenge to clear (title leaves "Just a moment...").
    try:
        page.wait_for_function(
            "document.title && !/Just a moment|Security Check/i.test(document.title)",
            timeout=60000,
        )
    except Exception as e:
        print(f"[warn] CF wait timeout: {e}", file=sys.stderr)
    try:
        page.wait_for_load_state("networkidle", timeout=30000)
    except Exception as e:
        print(f"[warn] networkidle timeout: {e}", file=sys.stderr)
    title = page.title()
    url_final = page.url
    html = page.content()

print(f"final_url={url_final}", file=sys.stderr)
print(f"title={title!r}", file=sys.stderr)
print(f"html_len={len(html)}", file=sys.stderr)

found = pat_keys.findall(html)
print("=== oneGraph* keys ===")
for name, val in found:
    print(f"  {name} = {val}")

found2 = pat_apikey.findall(html)
print("=== generic apiKey occurrences ===")
for v in sorted(set(found2)):
    print(f"  {v}")

open("g:/indeed/serp.html", "w", encoding="utf-8").write(html)
print("saved serp.html", file=sys.stderr)
