#!/usr/bin/env python3
"""intake_check.py (field-intake, W1070): reads one intake record and refuses the eight cases.

  python3 -I intake_check.py records/FI-20261219-01.md      check one record (exit 0 pass, 1 refused, 2 cannot read)
  python3 -I intake_check.py --selftest                     the golden record must pass; each bad copy must be refused
  python3 -I intake_check.py RECORD --no-files              skip re-reading the files' sha256 (the field is still required)

Standard library only. Reads the record and, when they are on this Mac, the files it names. Writes nothing.
The eight refusals are frozen: the improve loop may not loosen them (SKILL.md, "Never changed by the improve loop").
Changed once, on Luke's words: refusal 4 reads a row of his that names both regions (V409, Sun 20 Dec 2026; old and
new text in CHANGELOG.md). Nothing else in the eight was changed.
"""
import hashlib, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
B = os.path.abspath(os.path.join(SKILL, "..", ".."))
LIB = os.path.expanduser("~/YOUR-FOLDER/Field-Photos")
GOLDEN = os.path.join(SKILL, "records", "FI-20261219-01.md")


# ---------------------------------------------------------------- reading a record
def _indent(s):
    return len(s) - len(s.lstrip(" "))


KEY = re.compile(r"^([a-z_][a-z0-9_]*):(?: (.*)|)$")


def _block(lines, base):
    """lines: (indent, text) pairs, all deeper than the parent. Returns a str, a list or a dict."""
    if not lines:
        return ""
    first_i, first_t = lines[0]
    if first_t.startswith("- "):
        items, cur = [], None
        for i, t in lines:
            if i == first_i and t.startswith("- "):
                cur = [(i + 2, t[2:])]
                items.append(cur)
            elif cur is not None:
                cur.append((i, t))
        out = []
        for it in items:
            out.append(_dict(it, it[0][0]) if KEY.match(it[0][1]) else " ".join(t for _, t in it))
        return out
    if KEY.match(first_t):
        return _dict(lines, first_i)
    return " ".join(t for _, t in lines)


def _dict(lines, ind):
    d, key, val, sub = {}, None, "", []

    def close():
        if key is None:
            return
        if val == "" and sub:
            d[key] = _block(sub, ind)
        else:
            d[key] = (val + " " + " ".join(t for _, t in sub)).strip()

    for i, t in lines:
        m = KEY.match(t) if i == ind else None
        if m:
            close()
            key, val, sub = m.group(1), (m.group(2) or "").strip(), []
        else:
            sub.append((i, t))
    close()
    return d


def read_record(text):
    m = re.match(r"^---\n(.*?)\n---\n?(.*)$", text, re.S)
    if not m:
        raise ValueError("no front matter between two --- lines")
    front, body = m.group(1), m.group(2)
    lines = []
    for raw in front.split("\n"):
        if not raw.strip() or raw.strip().startswith("#"):
            continue  # blank lines and comment lines say nothing
        lines.append((_indent(raw), raw.strip()))
    rec = _dict(lines, 0)
    rec["_front"] = "\n".join(t for _, t in lines)
    rec["_body"] = body
    rec["_table"] = _table(body)
    return rec


def _table(body):
    rows, head = [], None
    for line in body.split("\n"):
        if not line.strip().startswith("|"):
            head = None if not line.strip() else head
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if head is None:
            head = cells if "Species" in cells else False
            continue
        if head and not set("".join(cells)) <= set("-: "):
            rows.append(dict(zip(head, cells)))
    return rows


def as_list(v):
    return v if isinstance(v, list) else []


def as_dict(v):
    return v if isinstance(v, dict) else {}


def said(value):
    """A consent line counts as his yes only as: said, V<row>: "his words"."""
    v = (value or "").strip()
    return bool(v.lower().startswith("said") and re.search(r"\bV\d+\b", v)
                and re.search(r"[\"“][^\"”]*\w+\s+\w+[^\"”]*[\"”]", v))


def resolve(path):
    p = (path or "").strip()
    if p.startswith("B/"):
        return os.path.join(B, p[2:])
    if p.startswith("LIB/"):
        return os.path.join(LIB, p[4:])
    return os.path.expanduser(p)


# ---------------------------------------------------------------- the checks
def structure(rec):
    bad = []
    if not re.match(r"^FI-\d{8}-\d\d$", str(rec.get("id", ""))):
        bad.append("STRUCTURE: id is not FI-YYYYMMDD-nn")
    for k in ("received", "place", "maps_to", "open_questions"):
        if not str(rec.get(k, "")).strip():
            bad.append("STRUCTURE: no %s line" % k)
    if not as_list(rec.get("files")):
        bad.append("STRUCTURE: no files")
    if not as_list(rec.get("luke_words")):
        bad.append("STRUCTURE: no luke_words (write '(no words)' with the row when he sent none)")
    c = as_dict(rec.get("consent"))
    for k in ("texture_source", "art_edit", "fixed"):
        if not str(c.get(k, "")).strip():
            bad.append("STRUCTURE: consent has no %s line" % k)
    routes = as_list(rec.get("routes"))
    if not routes:
        bad.append("STRUCTURE: no routes")
    for r in routes:
        if not isinstance(r, dict) or not str(r.get("name", "")).strip():
            bad.append("STRUCTURE: a route has no name")
    if not rec.get("_table"):
        bad.append("STRUCTURE: no table with a Species column below the front matter")
    return bad


def _routes(rec):
    return [r for r in as_list(rec.get("routes")) if isinstance(r, dict)]


def _name(r):
    return '"%s"' % r.get("name", "?")


def _all(r):
    return " ".join(str(v) for v in r.values())


def is_texture_route(r):
    return bool(str(r.get("kind", "")).lower().startswith("texture")
                or re.search(r"\bT2\b", str(r.get("template", "")))
                or re.search(r"\b(tile_cut|make_maps|cut into|texture set|texture source|texture tile|as a texture)\b", _all(r), re.I))


def _quote(value):
    m = re.search(r"[\"“]([^\"”]*)[\"”]", value or "")
    return m.group(1).lower() if m else ""


def r1_texture_needs_yes(rec):
    c = as_dict(rec.get("consent")).get("texture_source", "")
    if said(c):
        return []
    return ['REFUSED 1: route %s is a texture route, but consent.texture_source reads "%s". A texture source needs '
            'his yes (V268), written as: said, V<row>: "his words".' % (_name(r), c[:60])
            for r in _routes(rec) if is_texture_route(r)]


GENERA = ("Amanita Russula Lactarius Boletus Suillus Leccinum Xerocomus Cantharellus Craterellus Hydnum Cortinarius "
          "Laccaria Lepista Clitocybe Mycena Tricholoma Hygrophorus Hygrocybe Armillaria Pleurotus Fomes Fomitopsis "
          "Trametes Ganoderma Piptoporus Laetiporus Coprinus Coprinopsis Agaricus Lycoperdon Morchella Gyromitra "
          "Entoloma Inocybe Hebeloma Pholiota Hypholoma Galerina Psilocybe Stropharia Marasmius Collybia Gymnopus "
          "Paxillus Cenococcum Tylopilus Imleria Calocera Phellinus Stereum Picea Pinus Abies Betula Pseudotsuga Tsuga "
          "Thuja Taxus Juniperus Alnus Populus Sorbus Quercus Acer Vaccinium Calluna Pteridium Polystichum "
          "Hylocomium Pleurozium Sphagnum Polytrichum Dicranum Cladonia Hypogymnia Usnea").split()
CAP_NAMES = (r"chanterelle|bolete|russula|amanita|fly agaric|porcini|penny bun|blewit|milk ?cap|brittlegill|webcap|"
             r"morel|puffball|oyster mushroom|honey fungus|deceiver|waxcap|death cap|destroying angel|ink ?cap|"
             r"hedgehog mushroom|sulphur tuft|shaggy|parasol mushroom")
UNNAMED = re.compile(r"to confirm|not named|not sure|unnamed|-like\b", re.I)


def _sourced(line):
    return bool(re.search(r"\bV\d+\b", line) and _quote(line)) or bool(re.search(r"\bsource: ?\S", line, re.I))


def r2_species_needs_source(rec):
    bad = []
    for row in rec.get("_table", []):
        cell = row.get("Species", "").strip()
        if cell.lower() in ("", "-", "none", "n/a", "unknown") or UNNAMED.search(cell) or _sourced(cell):
            continue
        bad.append('REFUSED 2: the table names a species ("%s") with no quote from Luke and no source. '
                   'Write "not named" or "<name> (to confirm)", or add: Luke V<row>: "his words", or source: <where>.' % cell)
    for line in (rec["_front"] + "\n" + rec["_body"]).split("\n"):
        if line.strip().startswith("|") or UNNAMED.search(line) or _sourced(line):
            continue
        m = re.search(r"\b(%s)\s+[a-z]{4,}\b" % "|".join(GENERA), line) or re.search(r"\b(%s)\b" % CAP_NAMES, line, re.I)
        if m:
            bad.append('REFUSED 2: a species name ("%s") with no quote from Luke and no source, in: "%s"'
                       % (m.group(0), line.strip()[:70]))
    return bad


def _norm(v):
    return re.sub(r"\s+", " ", re.sub(r"\(.*?\)", "", str(v or "")).lower()).strip(" .")


def r3_one_species_only(rec):
    bad = []
    for r in _routes(rec):
        if not is_texture_route(r):
            continue
        a, b = _norm(r.get("source_species")), _norm(r.get("target_species"))
        if not a or not b:
            bad.append("REFUSED 3: texture route %s does not say source_species and target_species, so one species "
                       "could land on another." % _name(r))
        elif a != b and not _sourced(str(r.get("species_allowed_by", ""))):
            bad.append('REFUSED 3: texture route %s takes "%s" onto "%s". A photo of one species is used only for that '
                       'species, unless a row of Luke\'s allows it by name (species_allowed_by: V<row>: "his words").'
                       % (_name(r), a, b))
    return bad


def r4_one_region_only(rec):
    bad = []
    yes = _quote(as_dict(rec.get("consent")).get("texture_source", ""))
    for r in _routes(rec):
        if not is_texture_route(r):
            continue
        a, b = _norm(r.get("source_region")), _norm(r.get("target_region"))
        if not a or not b:
            bad.append("REFUSED 4: texture route %s does not say source_region and target_region." % _name(r))
            continue
        guess = "guess" in a or "unknown" in a or "guess" in str(rec.get("place", "")).lower()
        a = a.replace("guess", "").strip()
        if (a == b and not guess) or (a and a in yes and b in yes):
            continue
        # V409 (Luke, Sun 20 Dec 2026): a row of his that names both regions lifts the region bar. It is read only
        # for a known place (a GUESS still needs his yes to name both), and his yes must still name the forest.
        row = str(r.get("region_allowed_by", ""))
        row_q = _quote(row)
        names_both = bool(re.search(r"\bV\d+\b", row) and a and a in row_q and b in row_q)
        if names_both and not guess and b in yes:
            continue
        if not row.strip():
            why = ""
        elif not names_both:
            why = (' Its region_allowed_by line is not a row of Luke\'s whose words name both "%s" and "%s" '
                   '(V<row>: "his words").' % (a, b))
        elif guess:
            why = " A row of Luke's allows the two regions, but the place is a GUESS: only his yes naming both clears a GUESS."
        else:
            why = (' A row of Luke\'s allows the two regions, but his yes does not name the forest of "%s" '
                   '(his texture yes is for that file and that forest, V268).' % b)
        bad.append('REFUSED 4: texture route %s goes from "%s"%s into a forest of "%s", and his yes does not name both.%s'
                   % (_name(r), a, " (a GUESS)" if guess else "", b, why))
    return bad


EDIBLE = re.compile(r"\b(edib\w*|inedib\w*|poison\w*|toxi\w*|venom\w*|deadly|lethal|tast[ye]\w*|delicious|flavou?r\w*|"
                    r"medicin\w*|remed(y|ies)|cure[sd]?|curative|culinary|safe to eat|eat(s|en|ing|able)?|ate|cook\w*|"
                    r"hallucinogen\w*|psychoactive|psychedelic)\b", re.I)


def r5_no_edibility_words(rec):
    text = rec["_front"] + "\n" + rec["_body"]
    text = re.sub(r"no edibility[a-z, ]{0,40}?(words?|claims?)", "", text, flags=re.I)  # the rule itself may be quoted
    found = sorted({m.group(0).lower() for m in EDIBLE.finditer(text)})
    return (['REFUSED 5: an edibility, toxicity, taste or medicine word: %s. Leave it out; if it is in Luke\'s own '
             'words, write [...] here and keep the full quote in its DECISIONS row.' % ", ".join(found)] if found else [])


def _sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


TOUCHED = re.compile(r"\b(was|were|been|got|is now|now)\s+(moved|edited|compressed|re-?encoded|resized|renamed|trimmed|"
                     r"cropped|deleted)\b", re.I)


def r6_his_file_untouched(rec, files=True):
    bad = []
    for f in as_list(rec.get("files")):
        if not isinstance(f, dict):
            bad.append("REFUSED 6: a file entry has no path and no sha256.")
            continue
        name, sha = f.get("path", "?"), str(f.get("sha256", "")).strip()
        if not re.match(r"^[0-9a-f]{64}$", sha):
            bad.append("REFUSED 6: file %s has no full sha256 (64 characters)." % name)
        elif files:
            for label, p in (("the file", resolve(name)), ("its library copy", resolve(str(f.get("in_library", "")).split(" ")[0]))):
                if p and os.path.isfile(p):
                    got = _sha256(p)
                    if got != sha:
                        bad.append("REFUSED 6: %s of %s reads sha256 %s..., the record says %s...: it is not the file "
                                   "he sent." % (label, name, got[:16], sha[:16]))
                    elif label == "the file" and str(f.get("bytes", "")).strip() not in ("", str(os.path.getsize(p))):
                        bad.append("REFUSED 6: file %s is %d bytes, the record says %s." % (name, os.path.getsize(p), f.get("bytes")))
        h = str(f.get("handling", "")).strip()
        if not h.lower().startswith("untouched"):
            bad.append('REFUSED 6: file %s: handling reads "%s". His file is never moved, edited or compressed; the line '
                       'must start "untouched".' % (name, h[:50]))
    for line in rec["_front"].split("\n"):
        m = TOUCHED.search(line)
        if m and not re.search(r"\b(never|not|nothing|no)\b", line, re.I):
            bad.append('REFUSED 6: the record says his file %s: "%s"' % (m.group(0), line.strip()[:70]))
    return bad


EMPTY = ("", "-", "none", "n/a", "na", "tbd", "?", "todo", "later")


def r7_route_is_whole(rec):
    bad = []
    for r in _routes(rec):
        miss = [k for k, label in (("base", "base"), ("hold", "hold"), ("check", "check"), ("sheet", "sheet-to-Luke step"))
                if str(r.get(k, "")).strip().lower().rstrip(".") in EMPTY]
        c = str(r.get("check", "")).lower()
        if "check" not in miss and not (re.search(r"\bred\b", c) and re.search(r"\bgreen\b", c)):
            miss.append("red-then-green check (its check names no red and no green)")
        if miss:
            bad.append("REFUSED 7: route %s has no %s." % (_name(r), ", no ".join(miss)))
    return bad


WRITES_NOTHING_OF_THE_GAMES = ("pictures only", "board text only", "maps folder only", "record only", "a profile only")


def saves_game_art(r):
    w = str(r.get("writes", "")).strip().lower()
    if not w.startswith(WRITES_NOTHING_OF_THE_GAMES):
        return 'writes "%s"' % (w[:50] or "nothing stated")
    m = re.search(r"(?<!no )\b(\w+_delivery|delivery folder|repack\w*|saved file)\b", _all(r), re.I)
    return 'names "%s"' % m.group(1) if m else ""


def r8_art_edit_needs_yes(rec):
    c = as_dict(rec.get("consent")).get("art_edit", "")
    if said(c):
        return []
    bad = []
    for r in _routes(rec):
        why = saves_game_art(r)
        if why:
            bad.append('REFUSED 8: route %s %s, but consent.art_edit reads "%s". Until his yes in words (said, V<row>: '
                       '"his words") a route makes pictures only: no picture of the game\'s is changed or saved and no '
                       'delivery folder is filled.' % (_name(r), why, c[:30]))
    return bad


REFUSALS = [r1_texture_needs_yes, r2_species_needs_source, r3_one_species_only, r4_one_region_only,
            r5_no_edibility_words, r6_his_file_untouched, r7_route_is_whole, r8_art_edit_needs_yes]


def check(rec, files=True):
    bad = structure(rec)
    for f in REFUSALS:
        bad += f(rec, files) if f is r6_his_file_untouched else f(rec)
    return bad


# ---------------------------------------------------------------- self-test
TEXTURE_ROUTE = """  - name: moss tile cut from the video
    to: local-materials
    template: T2
    kind: texture
    writes: maps folder only
    source_species: mixed moss, species not named
    target_species: mixed moss, species not named
    source_region: %(src)s
    target_region: %(dst)s
    base: none of its own (runs inside the calling card's lane)
    hold: the output is a folder of maps; nothing enters a forest file here
    check: red-then-green. Red: seams show in the 2 x 2 repeat. Green: no seam, mean colour within a few per cent
    sheet: the same frame before and after, to Luke
    card: W1074
"""


def _cases(gold):
    yes_tex = 'texture_source: said, V999: "Yes, cut the moss from my Norway video into the Norway forest floor"'
    yes_art = 'art_edit: said, V998: "Yes, change the floor picture at the logs"'
    add = lambda t, block: t.replace("  # not a route yet:", block + "  # not a route yet:", 1)
    tex_ok = lambda t: add(t.replace("texture_source: needs his yes", yes_tex, 1),
                           TEXTURE_ROUTE % {"src": "Norway", "dst": "Norway"})
    # V409 (Sun 20 Dec 2026): a row of Luke's that names both regions lifts the region bar, for a known place,
    # when his yes names the forest. These copies carry that row, word for word from B/DECISIONS-V5.md.
    v409 = 'region_allowed_by: V409: "The texture files can be used both for Norway and Oregon because the ecotype is the same."'
    yes_oregon = 'texture_source: said, V999: "Yes, cut the moss from this video into the Oregon forest floor"'
    yes_plain = 'texture_source: said, V999: "Yes, my own photos and videos may become textures"'
    known = lambda t: re.sub(r"\nplace: GUESS Norway[^\n]*", "\nplace: Norway: read from the file's own place tag (a line made up for this test copy)", t, count=1)
    cross = lambda t, yes, dst="Oregon", row=v409: add(t.replace("texture_source: needs his yes", yes, 1),
                                                         (TEXTURE_ROUTE % {"src": "Norway", "dst": dst})
                                                         .replace("    base: none of its own", "    " + row + "\n    base: none of its own", 1))
    return [
        ("the real record (round A as pictures only)", gold, None, None),
        ("bad copy 1: a texture route added, texture_source still 'needs his yes'",
         add(gold, TEXTURE_ROUTE % {"src": "Norway", "dst": "Norway"}), 1, "moss tile cut from the video", (4,)),
        # (refusal 4 comes with it, rightly: with no yes at all, no yes names the two places either)
        ("bad copy 2: round A says 'saved file, delivery folder', art_edit still 'needs his yes'",
         gold.replace("kind: look\n    writes: pictures only, nothing saved\n    base: none before his yes",
                      "kind: look\n    writes: saved file, delivery folder\n    base: none before his yes", 1),
         8, "the road, round A"),
        ("control: the same texture route with his yes in words", tex_ok(gold), None, None),
        ("control: round A saved, with his yes in words to the art edit",
         gold.replace("writes: pictures only, nothing saved\n    base: none before his yes",
                      "writes: saved file, delivery folder\n    base: none before his yes", 1)
             .replace("art_edit: needs his yes", yes_art, 1), None, None),
        ("a species name in the table with no quote and no source",
         gold.replace("| cap: not named |", "| cap: Lepista nuda |", 1), 2, None),
        ("a texture route from one species onto another",
         tex_ok(gold).replace("target_species: mixed moss, species not named", "target_species: Douglas-fir bark", 1),
         3, "moss tile cut from the video"),
        ("a texture route from Norway into an Oregon forest; no row of Luke's cited and his yes does not name Oregon",
         tex_ok(gold).replace("target_region: Norway", "target_region: Oregon", 1), 4, "moss tile cut from the video"),
        ("control (V409): Norway into an Oregon forest, the place known, V409 cited with his words, his yes names the Oregon forest",
         cross(known(gold), yes_oregon), None, None),
        ("V409 cited, but the place is still a GUESS", cross(gold, yes_oregon), 4, "moss tile cut from the video"),
        ("V409 cited, but his yes names no forest", cross(known(gold), yes_plain), 4, "moss tile cut from the video"),
        ("V409 cited for a forest it does not name",
         cross(known(gold), yes_oregon.replace("Oregon", "Elsewhere"), dst="Elsewhere"), 4, "moss tile cut from the video"),
        ("a region line with no row and no words of Luke's",
         cross(known(gold), yes_oregon, row="region_allowed_by: the front desk says the two forests are alike"), 4, "moss tile cut from the video"),
        ("an edibility word", gold.replace("- Logs sunk into the floor.", "- Logs sunk into the floor. The cap looks edible.", 1), 5, None),
        ("a file with no sha256", re.sub(r"\n    sha256: [0-9a-f]+", "", gold, count=1), 6, None),
        ("a record that says his file was compressed",
         gold.replace("handling: untouched (read only; one added copy in the library, same sha256)",
                      "handling: compressed to fit the board", 1), 6, None),
        ("a route with no hold", re.sub(r"\n    hold: none needed[^\n]*", "", gold, count=1), 7, "shot ask"),
        ("a route whose check names no red and no green",
         re.sub(r"check: red-then-green\. Red: zsh B/tools/shotlist_check\.zsh[^\n]*\n[^\n]*", "check: looks fine", gold, count=1),
         7, "shot ask"),
        ("a delivery folder named in a route, art_edit still 'needs his yes'",
         gold.replace("hold: the new colour exists only while each picture is drawn; the recipe is kept as a small text file",
                      "hold: held folder W1079_delivery", 1), 8, "the road, round A"),
    ]


def selftest():
    try:
        gold = open(GOLDEN).read()
    except OSError as e:
        print("CANNOT RUN: no golden record (%s)" % e)
        return 2
    fails = 0
    for case in _cases(gold):
        label, text, want, route = case[:4]
        also = case[4] if len(case) > 4 else ()
        if want is not None and text == gold:
            print("FAIL  %s: the bad copy is the same as the real record (the self-test's edit did not land)" % label)
            fails += 1
            continue
        bad = check(read_record(text))
        if want is None:
            ok = not bad
            got = "PASSES" if ok else "REFUSED: " + " / ".join(bad)
            print("%s  %s: %s (wanted: passes)" % ("ok  " if ok else "FAIL", label, got))
        else:
            hit = [b for b in bad if b.startswith("REFUSED %d:" % want) and (route is None or route in b)]
            extra = [b for b in bad if b not in hit]
            other = [b for b in extra if not any(b.startswith("REFUSED %d:" % n) for n in also)]
            ok = bool(hit) and not other
            got = (hit[0] if hit else ("PASSES" if not bad else " / ".join(bad)))
            if hit and other:
                got += "  [and, not wanted: " + " / ".join(other) + "]"
            elif hit and extra:
                got += "  [with it, as expected: " + " / ".join(b.split(":")[0] for b in extra) + "]"
            print("%s  %s: %s (wanted: refusal %d%s)" % ("ok  " if ok else "FAIL", label, got, want,
                                                       ", naming the route" if route else ""))
        fails += 0 if ok else 1
    n = len(_cases(gold))
    print("SELFTEST %s: %d of %d as wanted" % ("PASS" if not fails else "FAIL", n - fails, n))
    return 1 if fails else 0


def main(argv):
    if "--selftest" in argv:
        return selftest()
    paths = [a for a in argv if not a.startswith("--")]
    if len(paths) != 1:
        print(__doc__)
        return 2
    try:
        rec = read_record(open(paths[0]).read())
    except (OSError, ValueError) as e:
        print("CANNOT READ: %s" % e)
        return 2
    bad = check(rec, files="--no-files" not in argv)
    for b in bad:
        print(b)
    routes = as_list(rec.get("routes"))
    print("%s: %s, %d file(s), %d route(s): %s" % (
        "REFUSED" if bad else "PASS", rec.get("id", "?"), len(as_list(rec.get("files"))), len(routes),
        "; ".join("%s [%s]" % (r.get("name", "?"), r.get("writes", "?")) for r in routes if isinstance(r, dict))))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
