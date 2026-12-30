"""List licensed photo candidates from iNaturalist (research grade, CC0 / CC BY / CC BY-SA only).

Usage: python3 -I find_photos.py "<Latin name>" [count=10] [place_id]
Prints one JSON object per line, ready to paste into profile.json "photos" (set id, shows, use).
Look at each picture before adding it: research grade means the id was agreed, not that the photo shows
what the model needs. Never adds NC or ND photos (the API filter excludes them; the validator re-checks).
"""
import json
import sys
import urllib.parse
import urllib.request

LIC = {"cc0": ("CC0", "texture"), "cc-by": ("CC BY", "look_only"), "cc-by-sa": ("CC BY-SA", "look_only")}


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    name = sys.argv[1]
    count = int(sys.argv[2]) if len(sys.argv) > 2 else 10
    # per_page stays 50: taxon_name also returns split-off or child taxa, which are filtered out below.
    q = {"taxon_name": name, "quality_grade": "research", "photo_license": ",".join(LIC), "per_page": 50}
    if len(sys.argv) > 3:
        q["place_id"] = sys.argv[3]
    url = "https://api.inaturalist.org/v1/observations?" + urllib.parse.urlencode(q)
    req = urllib.request.Request(url, headers={"User-Agent": "fungi-species-profile/1 (game reference photos)"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    n = 0
    for o in data.get("results", []):
        if (o.get("taxon") or {}).get("name") != name:
            continue  # skip sub- or other taxa
        for p in o.get("photos", []):
            lic = LIC.get(p.get("license_code"))
            if not lic:
                continue
            user = o.get("user") or {}
            print(json.dumps({
                "id": "", "url": p["url"].replace("/square.", "/large."), "page_url": o.get("uri", ""),
                "licence": lic[0], "author": user.get("name") or user.get("login", ""),
                "attribution": p.get("attribution", ""), "shows": "", "use": lic[1], "file": "", "sha256": ""},
                ensure_ascii=False))
            n += 1
            if n >= count:
                return
    print(f"# {n} candidates of {data.get('total_results', 0)} observations", file=sys.stderr)


if __name__ == "__main__":
    main()
