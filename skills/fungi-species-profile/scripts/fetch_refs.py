"""Download the listed reference photos into <species>/refs/ and record file + sha256 in profile.json.

Usage: python3 -I fetch_refs.py <species_id | path/to/profile.json>
refs/ must be empty or hold only files this script wrote for the same profile (downloads are untrusted:
they get their own folder and are never opened by an interpreter). Skips photos already downloaded and
any licence the validator would reject. Luke's own photos (licence "Luke"): put the local file path in url
and it is copied into refs/.
"""
import hashlib
import os
import shutil
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import profile_lib as P  # noqa: E402

MAX_BYTES = 25 * 1024 * 1024
EXT = {"image/jpeg": ".jpg", "image/png": ".png", "image/webp": ".webp"}


def main(arg):
    path = arg if arg.endswith(".json") else os.path.join(P.species_dir(arg), "profile.json")
    d = P.load(path)
    refs = os.path.join(os.path.dirname(os.path.abspath(path)), "refs")
    os.makedirs(refs, exist_ok=True)
    known = {os.path.basename(p["file"]) for p in d["photos"] if p.get("file")}
    stray = [f for f in os.listdir(refs) if f not in known and not f.startswith(".")]
    if stray:
        sys.exit(f"refs/ holds files not listed in profile.json: {stray}. Move them out first; nothing downloaded.")
    got = 0
    for p in d["photos"]:
        if p.get("file") or not p.get("id"):
            continue
        lic = p.get("licence", "")
        url = p.get("url", "")
        if P.licence_use(lic) is None:
            print(f"skip {p['id']}: licence '{lic}'")
            continue
        if lic.strip().lower().startswith("luke"):
            ext = os.path.splitext(url)[1].lower()
            if not os.path.isfile(url) or ext not in (".jpg", ".jpeg", ".png", ".heic", ".webp"):
                print(f"skip {p['id']}: Luke's photo needs its local image path in url")
                continue
            name = p["id"] + ext
            shutil.copyfile(url, os.path.join(refs, name))
            with open(os.path.join(refs, name), "rb") as f:
                p["sha256"] = hashlib.sha256(f.read()).hexdigest()
            p["file"] = "refs/" + name
            got += 1
            print(f"ok {p['id']} (Luke) -> refs/{name}")
            continue
        if not url.startswith("https://"):
            print(f"skip {p['id']}: not https")
            continue
        req = urllib.request.Request(url, headers={"User-Agent": "fungi-species-profile/1 (game reference photos)"})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                ctype = r.headers.get_content_type()
                if ctype not in EXT:
                    print(f"skip {p['id']}: content type {ctype}")
                    continue
                body = r.read(MAX_BYTES + 1)
        except OSError as e:
            print(f"FAIL {p['id']}: {e}")
            continue
        if len(body) > MAX_BYTES:
            print(f"skip {p['id']}: over 25 MB")
            continue
        name = p["id"] + EXT[ctype]
        with open(os.path.join(refs, name), "wb") as f:
            f.write(body)
        p["file"] = "refs/" + name
        p["sha256"] = hashlib.sha256(body).hexdigest()
        got += 1
        print(f"ok {p['id']} -> refs/{name} ({len(body) // 1024} KB)")
    P.save(path, d)
    print(f"{got} downloaded")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
