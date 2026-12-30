"""Validate app/Art/finds3d/<species>/profile.json.

Usage: python3 -I validate_profile.py <species_id | path/to/profile.json>
Prints FAIL / WARN lines and a last line PASS or FAIL. Exit 0 = pass (warnings allowed), 1 = fail, 2 = unreadable.

Checks: every field is present; every number and every descriptive field cites ledger ids that exist;
each number is seen in a cited quote (directly or as mm / inches), or has a written derivation (WARN);
ledger entries are complete (book+page or URL, verbatim quote, licence, date); Luke's notes are labelled;
colour hexes are sRGB #RRGGBB and come from a listed photo or Luke; photo licences are allowed (no NC/ND);
downloaded refs match their sha256; a short photos-needed list exists; anything missing is listed as a gap;
no edibility / toxicity / taste / medicinal words anywhere.
"""
import hashlib
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import profile_lib as P  # noqa: E402

fails, warns = [], []


def fail(msg):
    fails.append(msg)


def warn(msg):
    warns.append(msg)


DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
NUM_RE = re.compile(r"\d+(?:[.,]\d+)?")
FRACTIONS = {"½": ".5", "¼": ".25", "¾": ".75"}


def quote_numbers(text):
    for k, v in FRACTIONS.items():
        text = re.sub(r"(\d)\s*" + k, r"\1" + v, text).replace(k, "0" + v)
    return [float(n.replace(",", ".")) for n in NUM_RE.findall(text)]


def seen_in(value, numbers, unit):
    # cm values may be quoted as cm, mm or inches; per-cm counts as per cm, per 10 mm or per inch.
    candidates = [value, value * 10, value / 2.54] if unit == "cm" else [value, value * 10, value * 2.54]
    for c in candidates:
        for n in numbers:
            if abs(n - c) <= max(0.051, 0.03 * abs(c)):
                return True
    return False


def walk_strings(obj, path=""):
    if isinstance(obj, str):
        yield path, obj
    elif isinstance(obj, dict):
        for k, v in obj.items():
            yield from walk_strings(v, f"{path}.{k}" if path else k)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from walk_strings(v, f"{path}[{i}]")


def main(arg):
    path = arg if arg.endswith(".json") else os.path.join(P.species_dir(arg), "profile.json")
    try:
        d = P.load(path)
    except (OSError, ValueError) as e:
        print(f"FAIL cannot read {path}: {e}")
        return 2
    folder = os.path.dirname(os.path.abspath(path))

    for k in ["schema", "species_id", "name", "latin_name", "region_taxa", "compiled", "body_shape",
              "measurements", "cap", "hymenium", "stem", "flesh", "colours", "ledger", "photos",
              "photos_needed", "gaps"]:
        if k not in d:
            fail(f"missing top-level field '{k}'")
    if fails:
        return report(path)

    sid = d["species_id"]
    if os.path.basename(folder) != sid:
        fail(f"species_id '{sid}' does not match folder '{os.path.basename(folder)}'")
    idx = P.species_index()
    if not idx:
        warn("Content/species.json not readable; species id not checked")
    elif sid not in idx:
        warn(f"species_id '{sid}' is not in Content/species.json")
    elif idx[sid].get("latinName") and idx[sid]["latinName"] != d["latin_name"]:
        warn(f"latin_name '{d['latin_name']}' differs from species.json '{idx[sid]['latinName']}' (fine if region_taxa explains)")
    for k in ["name", "latin_name", "region_taxa"]:
        if not str(d[k]).strip():
            fail(f"'{k}' is empty")
    if not DATE_RE.match(str(d["compiled"])):
        fail("'compiled' must be YYYY-MM-DD")
    if d["body_shape"] not in P.BODY_SHAPES:
        fail(f"body_shape '{d['body_shape']}' not one of {P.BODY_SHAPES}")

    # Gaps first: a field with no value is fine only when it is listed as a gap with a reason.
    gaps = {}
    for i, g in enumerate(d["gaps"] if isinstance(d["gaps"], list) else []):
        if not isinstance(g, dict) or not g.get("field") or not str(g.get("reason", "")).strip():
            fail(f"gaps[{i}] needs 'field' and 'reason'")
            continue
        gaps[g["field"]] = g

    # Ledger.
    ledger = {}
    for i, e in enumerate(d["ledger"] if isinstance(d["ledger"], list) else []):
        where = f"ledger[{i}]"
        if not isinstance(e, dict):
            fail(f"{where} is not an object")
            continue
        for k in ["id", "kind", "source", "url", "book_page", "quote", "licence", "opened", "checked"]:
            if k not in e:
                fail(f"{where} missing '{k}'")
        eid = e.get("id", "")
        if eid in ledger:
            fail(f"{where} duplicate id '{eid}'")
        ledger[eid] = e
        kind = e.get("kind")
        if kind not in P.LEDGER_KINDS:
            fail(f"{where} ({eid}) kind '{kind}' not one of {P.LEDGER_KINDS}")
        if kind == "luke_field":
            if not re.fullmatch(r"L\d+", eid or ""):
                fail(f"{where} Luke's field notes use ids L1, L2 ... (got '{eid}')")
            if not str(e.get("source", "")).startswith("Luke"):
                fail(f"{where} ({eid}) Luke's note must be labelled source 'Luke (field)'")
        else:
            if not re.fullmatch(r"S\d+", eid or ""):
                fail(f"{where} sources use ids S1, S2 ... (got '{eid}')")
            if kind == "book" and not str(e.get("book_page", "")).strip():
                fail(f"{where} ({eid}) a book needs book_page (title, edition, page)")
            if kind in ("web", "paper") and not str(e.get("url", "")).strip():
                fail(f"{where} ({eid}) a {kind} source needs a URL or DOI")
        q = str(e.get("quote", "")).strip()
        if not q:
            fail(f"{where} ({eid}) quote is empty: a ledger entry is a verbatim quote or nothing")
        elif len(q) > 450 or len(re.findall(r"[.!?](\s|$)", q)) > 2:
            warn(f"{where} ({eid}) quote is long; keep it to the one or two sentences that hold the fact")
        if not str(e.get("licence", "")).strip():
            fail(f"{where} ({eid}) licence is empty (e.g. 'CC BY-SA 4.0', 'copyright, short quote for reference')")
        if not DATE_RE.match(str(e.get("opened", ""))):
            fail(f"{where} ({eid}) 'opened' must be the YYYY-MM-DD the page was read")
        if kind != "luke_field" and not str(e.get("checked", "")).strip():
            warn(f"{eid} quote not yet checked (run check_quotes.py; books are checked by eye: set checked to 'by eye p.N')")

    used = set()

    def check_cites(where, cites, need=True):
        if not isinstance(cites, list) or (need and not cites):
            fail(f"{where} has no cites")
            return []
        out = []
        for c in cites:
            if c not in ledger:
                fail(f"{where} cites '{c}', which is not in the ledger")
            else:
                used.add(c)
                out.append(ledger[c])
        return out

    # Measurements.
    m = d["measurements"] if isinstance(d["measurements"], dict) else {}
    for key, unit in P.MEASUREMENTS.items():
        where = f"measurements.{key}"
        f_ = m.get(key)
        if not isinstance(f_, dict):
            fail(f"{where} missing")
            continue
        for k in ["min", "max", "typical", "cites", "derivation"]:
            if k not in f_:
                fail(f"{where} missing '{k}'")
        vals = {k: f_.get(k) for k in ["min", "max", "typical"]}
        if vals["min"] is None and vals["max"] is None:
            if where not in gaps:
                fail(f"{where} has no numbers and is not listed in gaps")
            continue
        if vals["min"] is None or vals["max"] is None:
            fail(f"{where} needs both min and max (or list it as a gap)")
            continue
        bad = [k for k, v in vals.items() if v is not None and (not isinstance(v, (int, float)) or isinstance(v, bool) or v <= 0)]
        if bad:
            fail(f"{where} {bad} must be positive numbers")
            continue
        if vals["min"] > vals["max"]:
            fail(f"{where} min > max")
        if vals["typical"] is not None and not vals["min"] <= vals["typical"] <= vals["max"]:
            fail(f"{where} typical is outside min..max")
        entries = check_cites(where, f_.get("cites"))
        numbers = [n for e in entries for n in quote_numbers(str(e.get("quote", "")))]
        for k, v in vals.items():
            if v is None or not entries:
                continue
            if not seen_in(v, numbers, unit):
                if str(f_.get("derivation", "")).strip():
                    warn(f"{where}.{k}={v} not in a cited quote; derivation: {f_['derivation']!r} - check it by hand")
                else:
                    fail(f"{where}.{k}={v} is not in any cited quote ({', '.join(f_.get('cites', []))}) and has no derivation")

    # Text fields.
    for dotted in P.TEXT_FIELDS:
        f_ = P.get_path(d, dotted)
        if not isinstance(f_, dict) or "text" not in f_ or "cites" not in f_:
            fail(f"{dotted} missing (needs text + cites)")
            continue
        if not str(f_["text"]).strip():
            if dotted not in gaps:
                fail(f"{dotted} is empty and not listed in gaps")
            continue
        check_cites(dotted, f_["cites"])

    # Photos.
    photos = {}
    refs = os.path.join(folder, "refs")
    for i, p in enumerate(d["photos"] if isinstance(d["photos"], list) else []):
        where = f"photos[{i}]"
        if not isinstance(p, dict):
            fail(f"{where} is not an object")
            continue
        for k in ["id", "url", "page_url", "licence", "author", "shows", "use", "file", "sha256"]:
            if k not in p:
                fail(f"{where} missing '{k}'")
        pid = p.get("id", "")
        if not re.fullmatch(r"R\d+", pid or ""):
            fail(f"{where} photo ids are R1, R2 ... (got '{pid}')")
        if pid in photos:
            fail(f"{where} duplicate id '{pid}'")
        photos[pid] = p
        lic = str(p.get("licence", ""))
        use = P.licence_use(lic)
        if use is None:
            fail(f"{where} ({pid}) licence '{lic}' not allowed (only CC0, PD, Unsplash, Pexels, Luke, CC BY, CC BY-SA; never NC/ND)")
        elif p.get("use") == "texture" and use != "texture":
            fail(f"{where} ({pid}) a {lic} photo is for looking at only: set use to 'look_only'")
        elif p.get("use") not in ("texture", "look_only"):
            fail(f"{where} ({pid}) use must be 'texture' or 'look_only'")
        if not str(p.get("author", "")).strip():
            fail(f"{where} ({pid}) author is empty")
        is_luke = (use == "texture" and lic.strip().lower().startswith("luke"))
        if not is_luke and not str(p.get("url", "")).startswith("https://"):
            fail(f"{where} ({pid}) url must be https")
        if p.get("file"):
            fp = os.path.normpath(os.path.join(folder, p["file"]))
            if os.path.dirname(fp) != refs:
                fail(f"{where} ({pid}) file must sit directly in refs/")
            elif not os.path.isfile(fp):
                fail(f"{where} ({pid}) file {p['file']} is missing")
            else:
                with open(fp, "rb") as fh:
                    h = hashlib.sha256(fh.read()).hexdigest()
                if p.get("sha256") != h:
                    fail(f"{where} ({pid}) sha256 does not match {p['file']}")
        else:
            warn(f"{pid} not downloaded yet (run fetch_refs.py)")
    if not photos and "photos" not in gaps:
        fail("no reference photos and no 'photos' gap")
    if os.path.isdir(refs):
        listed = {os.path.basename(p.get("file", "")) for p in photos.values() if p.get("file")}
        for f_ in sorted(os.listdir(refs)):
            if f_ not in listed and not f_.startswith("."):
                warn(f"refs/{f_} is not listed in photos")

    # Colours.
    cols = {c.get("part"): c for c in d["colours"] if isinstance(c, dict)} if isinstance(d["colours"], list) else {}
    for part in P.COLOUR_PARTS:
        where = f"colours.{part}"
        c = cols.get(part)
        if c is None:
            fail(f"{where} missing")
            continue
        for k in ["described_as", "cites", "hex_range", "hex_from"]:
            if k not in c:
                fail(f"{where} missing '{k}'")
        if str(c.get("described_as", "")).strip():
            check_cites(where, c.get("cites"))
        elif where not in gaps:
            fail(f"{where} described_as is empty and not listed in gaps")
        hexes = c.get("hex_range") or []
        if not hexes:
            if f"{where}.hex" not in gaps and where not in gaps:
                fail(f"{where} has no hex_range and no gap '{where}.hex'")
            continue
        if len(hexes) < 2:
            fail(f"{where} hex_range needs at least 2 hexes (light and dark end)")
        for h in hexes:
            if not isinstance(h, str) or not P.HEX_RE.match(h):
                fail(f"{where} '{h}' is not sRGB #RRGGBB")
        src = c.get("hex_from") or []
        if not src:
            fail(f"{where} hex_from is empty: hexes are sampled from a listed photo (R#) or given by Luke (L#)")
        for s in src:
            if s in photos:
                continue
            if s in ledger and ledger[s].get("kind") == "luke_field":
                used.add(s)
                continue
            fail(f"{where} hex_from '{s}' is not a listed photo or a Luke note")

    # Photos-needed list for Luke: short, always present.
    need = d["photos_needed"] if isinstance(d["photos_needed"], list) else []
    if not need:
        fail("photos_needed is empty: always ask Luke for at least the shots the web lacks")
    if len(need) > 8:
        warn(f"photos_needed has {len(need)} items; keep Luke's list short (8 or fewer)")
    for i, n in enumerate(need):
        if not isinstance(n, dict) or not str(n.get("shot", "")).strip():
            fail(f"photos_needed[{i}] needs 'shot'")

    # Gap fields must name real fields.
    for f_ in gaps:
        base = re.sub(r"\.hex$", "", f_)
        if base != "photos" and not base.startswith("colours.") and P.get_path(d, base) is None:
            warn(f"gap '{f_}' does not name a field in the profile")

    for eid in ledger:
        if eid not in used:
            warn(f"ledger {eid} is not cited by any field")

    # No edibility / toxicity / taste / medicinal claims.
    for p_, s in walk_strings(d):
        if p_.startswith("ledger[") and p_.endswith(".url"):
            continue
        mm = P.BANNED_WORDS.search(s)
        if mm:
            fail(f"{p_} contains '{mm.group(0)}': no edibility, toxicity, taste or medicinal words, even inside quotes")

    md = os.path.join(folder, "profile.md")
    if not os.path.isfile(md):
        warn("profile.md missing (run render_md.py)")
    elif os.path.getmtime(md) < os.path.getmtime(path):
        warn("profile.md is older than profile.json (run render_md.py)")

    return report(path)


def report(path):
    for f_ in fails:
        print("FAIL", f_)
    for w in warns:
        print("WARN", w)
    print(("FAIL" if fails else "PASS") + f" {path}: {len(fails)} fail, {len(warns)} warn")
    return 1 if fails else 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1]))
