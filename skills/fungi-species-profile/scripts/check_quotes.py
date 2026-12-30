"""Check that each ledger quote is word for word on its source (the source-scout quote_check, for web pages).

Usage: python3 -I check_quotes.py <species_id | path/to/profile.json> [--write]
web / paper with an https URL: fetches the page, strips tags, and plain-matches the quote (case, spaces,
quote marks and dashes normalised). A local .pdf path in url: uses pdftotext if installed.
books and Luke's notes: not checkable here (books are checked by eye: checked = "by eye p.N").
--write sets checked = "match YYYY-MM-DD" on matches. A MISS is the quote-writer's mistake: re-open the page.
"""
import datetime
import html
import os
import re
import shutil
import subprocess
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import profile_lib as P  # noqa: E402


def norm(s):
    s = html.unescape(s)
    s = s.translate(str.maketrans({"‘": "'", "’": "'", "“": '"', "”": '"',
                                   "–": "-", "—": "-", "−": "-", " ": " ", "­": ""}))
    s = re.sub(r"-\s*\n\s*", "-", s)
    return re.sub(r"\s+", " ", s).strip().lower()


def page_text(url):
    if url.lower().endswith(".pdf") and os.path.isfile(url):
        if not shutil.which("pdftotext"):
            return None
        return subprocess.run(["pdftotext", "-layout", url, "-"], capture_output=True, text=True, timeout=120).stdout
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (fungi-species-profile quote check)"})
    with urllib.request.urlopen(req, timeout=40) as r:
        raw = r.read(8 * 1024 * 1024).decode(r.headers.get_content_charset() or "utf-8", "replace")
    raw = re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", raw)
    return re.sub(r"<[^>]+>", " ", raw)


def main(arg, write):
    path = arg if arg.endswith(".json") else os.path.join(P.species_dir(arg), "profile.json")
    d = P.load(path)
    today = datetime.date.today().isoformat()
    miss = 0
    for e in d["ledger"]:
        eid, kind, url = e.get("id"), e.get("kind"), (e.get("url") or "").strip()
        if kind in ("book", "luke_field"):
            print(f"SKIP {eid}: {kind} (checked: {e.get('checked') or 'not yet'})")
            continue
        if url.startswith("10."):
            url = "https://doi.org/" + url
        if not (url.startswith("https://") or url.lower().endswith(".pdf")):
            print(f"SKIP {eid}: no fetchable url")
            continue
        try:
            text = page_text(url)
        except OSError as ex:
            print(f"ERROR {eid}: {ex} (paywall or block: open it in the browser and check by eye)")
            continue
        if text is None:
            print(f"SKIP {eid}: pdftotext not installed")
            continue
        if norm(e.get("quote", "")) in norm(text):
            print(f"MATCH {eid}")
            if write:
                e["checked"] = f"match {today}"
        else:
            miss += 1
            print(f"MISS {eid}: quote not found on {url}")
    if write:
        P.save(path, d)
    return 1 if miss else 0


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--write"]
    if len(args) != 1:
        sys.exit(__doc__)
    sys.exit(main(args[0], "--write" in sys.argv))
