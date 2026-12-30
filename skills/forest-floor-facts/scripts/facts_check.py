#!/usr/bin/env python3
"""Check the facts card of one forest. Python's own library only. Writes nothing.

  facts_check.py check  CARD... [--decisions FILE]   every fault, and how many numbers carry which flag. Exit 0 = no fault, 1 = faults.
                                                     Every V-number is looked up in the board's DECISIONS-V5.md: is this file, this forest,
                                                     this tree and this use in the row's own words? FILE: another place for that file
  facts_check.py ready  CARD          which building steps this card can feed, and what is missing. Exit 0 = all, 2 = not all
  facts_check.py plain  CARD          the ten lines for Luke, filled in from the card, and the colours we chose ourselves
  facts_check.py pick   CARD [SEED]   five numbers for a second helper to look up in their sources
  facts_check.py level  R G B         how light a colour is, 0 to 255, measured as light
  facts_check.py paint  R G B PHOTO GAME   a colour off a photo -> the colour for the card. PHOTO, GAME: light level of the same floor in the photo and in the game
  facts_check.py sticks POUNDS CLASS  pounds an acre -> metres of stick on a square metre. CLASS: thin, middle, thick
  facts_check.py logs   PIECES        pieces an acre -> pieces on 10 x 10 m
  facts_check.py selftest CARD...     plants one fault at a time in a copy of each card. Every one must be caught
"""
import copy, json, math, random, re, sys
from pathlib import Path

DECISIONS = Path(__file__).resolve().parents[min(4, len(Path(__file__).resolve().parents) - 1)] / "DECISIONS-V5.md"     # the board's own file
FLAGS = {"measured": "measured", "stand-in": "from a similar forest", "estimated": "worked out", "guessed": "our guess", "not found": "nobody knows"}
UNITS = {"mm", "cm", "m", "m2", "%", "years", "times", "degrees", "of 255", "triangles", "pieces", "per piece", "per m2", "per 100 m2", "per hectare",
         "m per m2", "g per m2 per year", "per m2 per year", "m3 per hectare", "places", "per second", "GB"}
VALUES = ("low", "typ", "high")
# fields whose text may hold digits: they explain a number or name a place. Everywhere else a digit is a number that hides from this check
FREE = {"at", "note", "basis", "looked", "until_then", "from", "where", "licence", "what", "read", "id", "card", "why_not", "scene", "forest_file",
        "standing_file", "places_file", "made_from", "yes", "yes_for", "yes_words", "yes_note", "src", "shelf", "recipe_note", "off", "of_tree"}
TOP = ("card", "id", "state", "forest", "for_luke", "sources", "trees", "layers", "nature", "fall", "pieces", "rules", "never", "files", "game")
PIECE = ("name", "recipe", "recipe_state", "from_trees", "laid", "length", "thickness", "count_nature", "count_laid", "spread", "sunk", "colours", "detail", "made_from")
RECIPES = {"twig", "stick", "cone", "flake", "wood", "needles", "leaf", "stone", "moss"}
STATES = {"none", "written", "built"}                # none: no numbers in pieces.md. written: numbers, never built. built: made and passed, with the date in recipe_note
BETWEEN = {"half", "fewer and fewer", "nothing"}     # what lies between 'full' and 'none' metres from a trunk
LAYING = {"log", "hollow", "uneven", "none"}         # which laying rule a rule of nature feeds. none: known, but no laying rule uses it
COUNTS = ("count_nature", "count_laid", "count_on_moss")
# a licence that may be used, word for word. Anything else is a candidate at best
USABLE = re.compile(r"^(his own|(CC0( 1\.0)?|public domain|released into the public domain worldwide), read on its own page)$")
# how a decision of Luke's names a forest, a thing and a tree. A new forest gets its line here, from the words of his own row. The usual words, not every one: a second helper reads the row too
FORESTS = {"pnw-old-growth": r"first floor patch|old growth|old forest", "pnw-new-growth": r"new growth|new forest|young forest", "norway-spruce": r"spruce (forest|floor)|Norwegian forest"}
THINGS = {"twig": r"\btwigs?\b", "stick": r"\bsticks?\b", "cone": r"\bcones?\b", "flake": r"\bbark\b", "wood": r"\bwood\b", "needles": r"\bneedles?\b", "leaf": r"\b(leaf|leaves)\b", "stone": r"\bstones?\b", "moss": r"\bmoss\b"}
TREES = ("douglas-fir", "hemlock", "redcedar", "spruce", "pine", "birch", "beech", "oak", "maple", "alder", "aspen", "larch")
ONE_SPECIES = {"cone", "flake", "needles", "leaf"}   # things one can tell a tree by: a photo of one species only for that species (V409)
NO = re.compile(r"\b(no|not|never|nor|none|except)\b", re.I)
BORROWS = re.compile(r"\bno answer\b|\b(take|borrow|copy|use)\b[^.;]*\bcolou?rs?\b", re.I)
CONDITION = re.compile(r"CC[ -]?BY|restrict|rights reserved|share ?alike|non-?commercial|no deriv|editorial|condition", re.I)
YES = re.compile(r"^(V\d+|not asked|asked|no|not usable)$")
BANNED_KEYS = {"finds", "find", "taken", "mushrooms", "mushroom_places", "twins", "spot_list"}
BANNED_WORDS = re.compile(r"\b(edible|edibility|inedible|poisonous|toxic|tasty|delicious)\b", re.I)
# a mushroom, a find or a spot together with a place, in any text of the card. It catches the usual forms, not every one: a person reads the notes too
PLACE = re.compile(r"\b(mushrooms?|finds?|spots?|twins?|chanterelles?)\b[^;]{0,80}?(\b[xyz]\s*[=:]?\s*-?\d|\d(\.\d+)?\s*(m|cm|metres?|steps?)\s+(north|south|east|west|left|right|from|off|behind|beside|away)"
                   r"|\b(stands?|grows?|sits?|lies?)\b[^;]{0,40}\b(beside|behind|under|next to|left of|right of|by|at)\b[^;]{0,30}\b(log|stump|fir|hemlock|spruce|tree|stone|trunk)\b)", re.I)
MM = {"mm": 1, "cm": 10, "m": 1000}
# Fuel handbook GTR INT-129: thickness squared (inches), weight against water, slant factor
STICK = {"thin": (0.0151, .48), "middle": (0.289, .48), "thick": (2.76, .40)}


def is_entry(o): return isinstance(o, dict) and "flag" in o


def entries(o, path=""):
    if is_entry(o): yield path, o
    elif isinstance(o, dict):
        for k, v in o.items(): yield from entries(v, f"{path}.{k}" if path else k)
    elif isinstance(o, list):
        for i, v in enumerate(o): yield from entries(v, f"{path}.{v['id'] if isinstance(v, dict) and 'id' in v else i}")


def texts(o, path=""):
    if isinstance(o, dict):
        for k, v in o.items(): yield from texts(v, f"{path}.{k}" if path else k)
    elif isinstance(o, list):
        for i, v in enumerate(o): yield from texts(v, f"{path}.{v['id'] if isinstance(v, dict) and 'id' in v else i}")
    elif isinstance(o, str): yield path, o


def middle(e):
    """The number to work with: the typical one, else halfway between low and high. None if there is none."""
    if not is_entry(e): return None
    if e.get("typ") is not None: return e["typ"]
    if e.get("low") is not None and e.get("high") is not None: return (e["low"] + e["high"]) / 2
    return None


def level(rgb):
    """How light a colour is, 0 to 255, measured as light."""
    r, g, b = [(c / 255) ** 2.2 for c in rgb]
    return 255 * (0.2126 * r + 0.7152 * g + 0.0722 * b) ** (1 / 2.2)


def entry_faults(p, e, sources):
    out, flag = [], e["flag"]
    if flag not in FLAGS: return [f"{p}: flag '{flag}' is not one of {', '.join(FLAGS)}"]
    if e.get("unit") not in UNITS: out.append(f"{p}: unit '{e.get('unit')}' is not on the list")
    have = [k for k in VALUES if e.get(k) is not None]
    if flag == "not found":
        if have or "rgb" in e: out.append(f"{p}: 'not found' but it holds a number")
        for k in ("looked", "until_then"):
            if not str(e.get(k, "")).strip(): out.append(f"{p}: 'not found' needs '{k}'")
        return out
    if "rgb" in e:
        if len(e["rgb"]) != 3 or not all(0 <= c <= 255 for c in e["rgb"]): out.append(f"{p}: rgb must be three numbers from 0 to 255")
        elif abs(level(e["rgb"]) - e.get("typ", -99)) > 3: out.append(f"{p}: light level {e.get('typ')} does not fit the colour, which gives {level(e['rgb']):.0f}")
    elif not (e.get("typ") is not None or {"low", "high"} <= set(have)): out.append(f"{p}: needs a typical number, or low and high")
    v = [e[k] for k in have]
    if v != sorted(v): out.append(f"{p}: low, typical, high are not in order")
    if any(x < 0 for x in v): out.append(f"{p}: below zero")
    if e["unit"] == "%" and any(x > 100 for x in v): out.append(f"{p}: more than 100 %")
    src = e.get("src", []); src = [src] if isinstance(src, str) else src
    for s in src:
        if s not in sources: out.append(f"{p}: source '{s}' is not in the list of sources")
    if not src: out.append(f"{p}: needs a source. Our own choice has the source 'ours'")
    if "ours" in src and flag != "guessed": out.append(f"{p}: our own choice is 'guessed', never '{flag}'")
    if src and not str(e.get("at", "")).strip(): out.append(f"{p}: say where in the source ('at': page, table or part)")
    if flag == "stand-in" and not str(e.get("from", "")).strip(): out.append(f"{p}: 'stand-in' needs 'from': which forest was measured")
    if flag in ("estimated", "guessed") and not str(e.get("basis", "")).strip(): out.append(f"{p}: '{flag}' needs 'basis': why this number")
    return out


def bare(o, path="", key=""):
    """Numbers outside an entry, and digits in text that hide one."""
    if is_entry(o): return
    if isinstance(o, dict):
        for k, v in o.items():
            if k in BANNED_KEYS: yield f"{path}.{k}: a card never says where a mushroom stands"
            yield from bare(v, f"{path}.{k}" if path else k, k)
    elif isinstance(o, list):
        for i, v in enumerate(o): yield from bare(v, f"{path}.{i}", key)
    elif isinstance(o, bool) or o is None: return
    elif isinstance(o, (int, float)):
        if path != "card": yield f"{path}: the number {o} stands alone. It needs unit, flag and source"
    elif key not in FREE:
        text = re.sub(r"\{[^}]*\}|\b[VW]\d+\b", "", o)
        if re.search(r"\d", text): yield f"{path}: a number hides in the text: {o[:60]}"


def look(card, path):
    o = card
    for part in path.split("."):
        if isinstance(o, list): o = next((x for x in o if isinstance(x, dict) and x.get("id") == part), None)
        elif isinstance(o, dict): o = o.get(part)
        if o is None: return None
    return o


def say(e, short=False):
    if e["flag"] == "not found": return "an unknown number of" if short else "not known"
    n = lambda x: f"{x:,.10g}"
    if e.get("typ") is not None: t = n(e["typ"])
    else: t = f"{n(e['low'])} to {n(e['high'])}"
    return t if short else f"{t} {e['unit']}".replace(" %", " percent")


def plain(card):
    lines = []
    for t in card["for_luke"]:
        used = []
        def fill(m):
            p, _, how = m.group(1).partition("|"); e = look(card, p)
            if not is_entry(e): return f"<<{p}?>>"
            used.append(FLAGS[e["flag"]]); return say(e, how == "n")
        s = re.sub(r"\{([^}]*)\}", fill, t)
        lines.append(s + (f" ({', '.join(dict.fromkeys(used))})" if used else ""))
    return lines


def row_of(v, decisions):
    return next((r for r in decisions or [] if re.match(rf"\W*{v}\b", r)), None)


def alike(name):
    """One name, written with spaces in a row and with low lines in an address, is the same name."""
    return re.sub(r"[\s_-]+", "_", str(name)).lower()


def clause_of(row, words):
    """The part of a decision that speaks of one file: between two numbers in brackets, semicolons or sentences."""
    return next((c.strip() for c in re.split(r"\(\d+\)|;|(?<=[a-z)])\. (?=[A-Z])", row or "") if words and all(w in c for w in words)), None)


def names_forest(row, me):
    """Does the row speak of this forest without a 'not' beside it? 'Yes for new growth, not for old growth' names new growth only."""
    return any(re.search(FORESTS.get(me, "^$"), part, re.I) and not NO.search(part) for part in re.split(r"[;,]|\. ", row or ""))


def worn(q):
    """The files a piece uses: those it wears, and those its colours were read off."""
    off = [str(e.get("off")) for e in q.get("colours", {}).values() if is_entry(e) and e.get("off") not in (None, "own", "source")]
    return dict.fromkeys(list(q.get("made_from", [])) + [f for f in off if not f.startswith("card:")])


def yes_faults(card, decisions):
    """Does Luke's own row say what the card says? File, forest, tree and use, each against the words of the row."""
    out, me, files = [], card.get("id"), {f.get("id"): f for f in card["files"]}; name = {t.get("id"): str(t.get("name", "")) for t in card["trees"]}
    for f in card["files"]:
        n, yes = f"files.{f.get('id')}", str(f.get("yes", ""))
        if not re.match(r"V\d+$", yes): continue
        row = row_of(yes, decisions)
        if row is None: out.append(f"{n}: no row {yes} in the decisions, so there is no yes"); continue
        c = clause_of(row, f.get("yes_words"))
        if c is None: out.append(f"{n}: row {yes} does not name this file ({', '.join(f.get('yes_words') or [])})"); continue
        if me not in FORESTS: out.append(f"{n}: the script does not know how a decision names the forest '{me}'. Add the words of Luke's row to FORESTS")
        elif not names_forest(row, me): out.append(f"{n}: row {yes} does not name this forest ({me})")
        if not re.search(r"\byes\b", row, re.I) or NO.search(c): out.append(f"{n}: row {yes} does not read like a plain yes for this file. A person must read it")
        if str(f.get("used_for", "")) not in c: out.append(f"{n}: the use '{f.get('used_for')}' does not stand word for word in row {yes}: '{c}'")
        for q in card["pieces"]:
            if f.get("id") not in worn(q): continue
            p = f"pieces.{q.get('id')}"
            if not re.search(THINGS.get(q.get("recipe"), "^$"), c, re.I): out.append(f"{p}: row {yes} gives {f['id']} for another thing: '{c}'")
            said, mine = {t for t in TREES if t in c.lower()}, {t for x in q.get("from_trees", []) for t in TREES if t in name.get(x, x).lower()}
            if said and not (mine and mine <= said): out.append(f"{p}: row {yes} gives {f['id']} for another tree: '{c}'")
    for q in card["pieces"]:
        for k in worn(q):
            f, p, tree = files.get(k), f"pieces.{q.get('id')}", str(files.get(k, {}).get("of_tree", ""))
            if f is None or not tree: continue                # both are faults of their own
            if tree == "none" and q.get("recipe") in ONE_SPECIES: out.append(f"{p}: {k} names no tree, so it cannot dress a {q['recipe']}")
            if tree != "none" and list(q.get("from_trees", [])) != [tree]: out.append(f"{p}: {k} shows {tree} only. A photo of one species is only for that species")
    return out


def colour_faults(card, decisions, others):
    """Every colour says where it comes from. A gap stays a gap: silence is never a yes."""
    out, me, files = [], card.get("id"), {f.get("id"): f for f in card["files"]}; theirs = {tuple(e["rgb"]): (i, p) for i, c in (others or {}).items() if i != me for p, e in entries(c.get("pieces", [])) if "rgb" in e}
    for q in card["pieces"]:
        for k, e in (q.get("colours") or {}).items():
            n, off = f"pieces.{q.get('id')}.colours.{k}", str(e.get("off", ""))
            if e.get("flag") == "not found":
                if BORROWS.search(str(e.get("until_then", ""))): out.append(f"{n}: a colour nobody gave stays a gap, and painting stops. No borrowing, no 'no answer'")
                continue
            if not off: out.append(f"{n}: 'off' is empty: which photo, 'source' (a number in a paper, no picture), 'own', or 'card:<another card>'")
            elif off == "own":
                if e.get("flag") != "guessed" or "ours" not in ([e["src"]] if isinstance(e.get("src"), str) else e.get("src", [])): out.append(f"{n}: our own colour is 'guessed', with the source 'ours'")
            elif off == "source":
                if e.get("flag") == "guessed": out.append(f"{n}: a colour out of a source is never 'guessed'")
            elif off.startswith("card:"):
                row = row_of(str(e.get("yes", "?")), decisions)
                if row is None or not names_forest(row, me) or not names_forest(row, off[5:]) or not re.search(r"\bcolou?rs?\b", row, re.I): out.append(f"{n}: borrowed from {off[5:]}, but no V-number of Luke's says that this colour may go to this forest")
            elif off not in files: out.append(f"{n}: file '{off}' is not on the list of files")
            elif not re.match(r"V\d+$", str(files[off].get("yes", ""))): out.append(f"{n}: file '{off}' has no yes from Luke")
            if "rgb" in e and tuple(e["rgb"]) in theirs and not off.startswith("card:"): i, p = theirs[tuple(e["rgb"])]; out.append(f"{n}: the very colour of {i} ({p}), and the card does not say that it is borrowed")
    return out


def first_patch_only(card, decisions):
    """Files whose yes speaks of the first patch only. A card is for a whole forest, so this is said aloud. It is no fault."""
    return [f["id"] for f in card["files"] if re.match(r"V\d+$", str(f.get("yes", ""))) and re.search(r"\bfirst (floor )?patch\b", row_of(f["yes"], decisions) or "", re.I)]


def own_colours(card): return [f"{q['name']}: {k}" for q in card["pieces"] if q.get("laid") for k, e in q["colours"].items() if e.get("off") == "own"]


def file_faults(card):
    out, me = [], card.get("id")
    for f in card["files"]:
        n = f"files.{f.get('id')}"
        for k in ("what", "where", "licence", "used_for", "of_tree", "yes"):
            if not str(f.get(k, "")).strip(): out.append(f"{n}: '{k}' is empty")
        yes, licence = str(f.get("yes", "")), str(f.get("licence", ""))
        if yes and not YES.match(yes): out.append(f"{n}: 'yes' holds a V-number alone, or: not asked, asked, no, not usable. Other words go into 'yes_note'")
        if CONDITION.search(licence) and yes != "not usable": out.append(f"{n}: the licence has a condition ({licence[:40]}). It is 'not usable'")
        if re.match(r"V\d+$", yes):
            if not USABLE.match(licence): out.append(f"{n}: has a yes, but its licence is not one we may use: CC0 or public domain, read on its own page, or his own")
            if me not in (f.get("yes_for") or []): out.append(f"{n}: the yes {yes} is not for this forest ('yes_for' must name {me})")
            if not f.get("yes_words"): out.append(f"{n}: 'yes_words' is empty: the words the decision must hold, such as the file's name")
            elif not all(alike(w) in alike(f.get("where")) or alike(w) in alike(f.get("id")) for w in f["yes_words"]): out.append(f"{n}: 'yes_words' is not this file's own name: it must stand in 'where' or 'id' too")
    return out


def faults(card, decisions=None, others=None):
    out = [f"the part '{k}' is missing" for k in TOP if k not in card]
    if out: return out
    src = card["sources"]
    for k, s in src.items():
        for f in ("what", "where", "read"):
            if not str(s.get(f, "")).strip(): out.append(f"sources.{k}: '{f}' is empty")
    for p, e in entries({k: v for k, v in card.items() if k != "sources"}): out += entry_faults(p, e, src)
    out += list(bare({k: v for k, v in card.items() if k != "sources"}))
    for m in BANNED_WORDS.finditer(json.dumps(card)): out.append(f"the word '{m.group(0)}': no page says what can be eaten")
    out += [f"{p}: this reads like the place of a mushroom. A card never says where one stands" for p, t in texts(card) if PLACE.search(t)]
    out += file_faults(card) + yes_faults(card, decisions) + colour_faults(card, decisions, others)
    trees, files = {t["id"] for t in card["trees"]}, {f["id"]: f for f in card["files"]}
    for q in card["pieces"]:
        n = f"pieces.{q.get('id')}"
        miss = [f for f in PIECE if f not in q]
        if miss: out.append(f"{n}: missing {', '.join(miss)}"); continue
        if q["recipe"] not in RECIPES: out.append(f"{n}: recipe '{q['recipe']}' is not in pieces.md")
        if q["recipe_state"] not in STATES: out.append(f"{n}: 'recipe_state' must be one of {', '.join(sorted(STATES))}")
        if q["recipe_state"] == "built" and not str(q.get("recipe_note", "")).strip(): out.append(f"{n}: 'built' needs 'recipe_note': when, and where the proof lies")
        if not q["from_trees"]: out.append(f"{n}: names no tree. Each thing lies only near its own tree")
        for t in q["from_trees"]:
            if t not in trees: out.append(f"{n}: tree '{t}' does not stand in this forest")
        for x in q["spread"]:
            if x.get("tree") not in q["from_trees"]: out.append(f"{n}: spread names '{x.get('tree')}', which is not one of its trees")
            if x.get("between") not in BETWEEN: out.append(f"{n}: 'between' must be one of {', '.join(sorted(BETWEEN))}")
            a, b = middle(x.get("full")), middle(x.get("none"))
            if a is not None and b is not None and a > b: out.append(f"{n}: 'full' reaches farther than 'none'")
        for k in COUNTS:
            if is_entry(q.get(k)) and q[k].get("unit") != "per m2": out.append(f"{n}.{k}: is what lies there, so 'per m2'. What falls in a year goes into 'fall'")
        t = q.get("near_trunk")
        if t is not None:
            if not (isinstance(t, dict) and t.get("tree") in q["from_trees"] and all(is_entry(t.get(k)) for k in ("trees_over", "within", "count"))): out.append(f"{n}: 'near_trunk' needs tree, trees_over, within and count")
        if q["laid"]:
            if middle(q["count_laid"]) is None: out.append(f"{n}: is laid, but nobody said how many")
            if is_entry(q["count_laid"]) and q["count_laid"]["flag"] == "measured": out.append(f"{n}: the laid amount is our choice, so it is never 'measured'")
            if not q["spread"]: out.append(f"{n}: is laid, but no distance from its tree is given")
        elif not str(q.get("why_not", "")).strip(): out.append(f"{n}: is not laid, but 'why_not' is empty")
        a, b = q["length"], q["thickness"]
        if middle(a) and middle(b) and middle(a) * MM.get(a["unit"], 1) < middle(b) * MM.get(b["unit"], 1): out.append(f"{n}: thicker than long")
        for f in q["made_from"]:
            if f not in files: out.append(f"{n}: file '{f}' is not on the list of files")
            elif not re.match(r"V\d+$", str(files[f].get("yes", ""))): out.append(f"{n}: file '{f}' has no yes from Luke")
    for i, r in enumerate(card["rules"]):
        if r.get("laying") not in LAYING: out.append(f"rules.{i}: 'laying' must be one of {', '.join(sorted(LAYING))}")
        elif r["laying"] != "none" and middle(r.get("strength")) is None: out.append(f"rules.{i}: feeds the laying rule '{r['laying']}', but has no strength")
    if not card["never"]: out.append("never: no look-alike is named. Every forest has some")
    if len(card["for_luke"]) != 10: out.append(f"for_luke: {len(card['for_luke'])} lines, not ten")
    out += [f"for_luke: {s}" for s in plain(card) if "<<" in s]
    return out


STEPS = ("1 plan file", "2 plain sticks", "3 shapes", "4 bake and picture", "6 lay", "7 hand over")     # the numbers of forest-floor-build


def ready(card):
    """step -> (what is missing, what must be tried on one piece first). A gap stops only the steps that need it."""
    g, laid = card["game"], [q for q in card["pieces"] if q["laid"]]
    need, trial = {k: [] for k in STEPS}, {k: [] for k in STEPS}
    def want(step, path, e, own=False):
        ok = (middle(e) is not None or "rgb" in e) if is_entry(e) else e not in (None, "", [])
        if ok and own and is_entry(e) and e["flag"] in ("stand-in", "guessed"): need[step].append(f"{path}: only {FLAGS[e['flag']]}; must be measured in this very forest")
        elif not ok: need[step].append(path)
    s1, s2, s3, s4, s6, s7 = STEPS
    for k in ("eye_height", "free_triangles", "near_log_share"): want(s1, f"game.{k}", g.get(k))
    want(s2, "game.forest_file", g.get("forest_file")); want(s2, "game.free_triangles", g.get("free_triangles"), own=True)
    for q in laid:
        n = f"pieces.{q['id']}"
        for k in ("length", "thickness", "count_laid"): want(s1, f"{n}.{k}", q[k])
        for k in ("length", "thickness"): want(s3, f"{n}.{k}", q[k])
        for k, e in q["detail"].items(): want(s3, f"{n}.detail.{k}", e)
        if q["recipe_state"] == "none": need[s3].append(f"{n}: no recipe with numbers in pieces.md")
        elif q["recipe_state"] == "written": trial[s6 if q["recipe"] == "stick" else s3].append(q["id"])      # a long stick has no near shape: the laying tool makes it
        if not q["colours"]: need[s4].append(f"{n}.colours")
        for k, e in q["colours"].items(): want(s4, f"{n}.colours.{k}", e)
        if not q["spread"]: need[s6].append(f"{n}.spread")
        for i, s in enumerate(q["spread"]):
            for k in ("full", "none"): want(s6, f"{n}.spread.{i}.{k}", s.get(k))
        want(s6, f"{n}.sunk", q["sunk"])
    want(s4, "game.light_level", g.get("light_level"), own=True)
    for k in ("forest_file", "standing_file", "places_file", "floor_meshes", "log_meshes", "log_over", "trunk_meshes"): want(s6, f"game.{k}", g.get(k))
    for k in ("eye_height", "free_triangles", "light_picture_side", "light_level"): want(s7, f"game.{k}", g.get(k), own=True)
    if card["forest"].get("shelf"):      # parked: nothing but the first count, whatever the card holds. No trial shape either
        for k in STEPS[1:]: need[k].insert(0, "Luke's word. The forest is parked"); trial[k] = []
    return {k: (need[k], trial[k]) for k in STEPS}


MADE_UP = "- V99998 (a made-up row, for selftest only) \"Yes to D9B79A1D: colours of rotten wood and twigs, in every other place. Not for old growth, not for the new growth, not for the spruce forest.\""


def planted(card, others):
    """name, a copy with one fault in it, and a word that must stand in the answer: so that it is caught for the right reason."""
    def f(name, change, word=""):
        c = copy.deepcopy(card); change(c); return name, c, word
    laid = next(i for i, q in enumerate(card["pieces"]) if q["laid"])
    P = lambda c: c["pieces"][laid]
    me = card["id"]; there = "norway-spruce" if me != "norway-spruce" else "pnw-old-growth"
    good = dict(id="x", what="x", where="folder/D9B79A1D.jpg", licence="his own", used_for="colours of rotten wood and twigs", of_tree="none", yes="V619", yes_for=[me], yes_words=["D9B79A1D"])
    fir = {**good, "where": "page/Douglas_Fir_Female_Cone.jpg", "licence": "CC0 1.0, read on its own page", "used_for": "only for Douglas-fir cones", "of_tree": "douglas-fir", "yes_words": ["Douglas_Fir_Female_Cone"]}
    wear = lambda **k: lambda c: (c["files"].append({**good, **k}), P(c)["made_from"].append("x"))
    first = lambda c, recipe, tree=None: next((q for q in c["pieces"] if q["recipe"] == recipe and tree not in q["from_trees"]), c["pieces"][0])
    dress = lambda file, recipe, tree=None: lambda c: (c["files"].append({**file, "id": "x"}), first(c, recipe, tree)["made_from"].append("x"))
    paint = lambda **k: lambda c: P(c).__setitem__("colours", {"outside": {"rgb": [100, 90, 80], "typ": 91, "unit": "of 255", "flag": "guessed", "src": "ours", "at": "here", "basis": "x", "off": "own", **k}})
    def moved(c):                                    # the same yes, claimed for a spruce forest
        c["id"] = "norway-spruce"
        for x in c["files"]: x["yes_for"] = ["norway-spruce"]
        if not any(str(x["yes"]).startswith("V") for x in c["files"]): dress({**good, "yes_for": ["norway-spruce"]}, "twig")(c)
    colour = next((e["rgb"] for i, o in sorted(others.items()) if i != me for _, e in entries(o.get("pieces", [])) if "rgb" in e), [100, 90, 80])
    yield f("a bare number", lambda c: P(c).__setitem__("count_laid", 18))
    yield f("low above high", lambda c: P(c)["length"].update(low=99, high=1))
    yield f("no source", lambda c: next(e for _, e in entries(c["layers"]) if e["flag"] in ("measured", "stand-in")).pop("src"))
    yield f("unknown source", lambda c: next(e for _, e in entries(c["layers"]) if "src" in e).update(src="nowhere"))
    yield f("a guess without a reason", lambda c: P(c)["count_laid"].update(basis=""))
    yield f("a gap with a number in it", lambda c: P(c)["length"].update(flag="not found", looked="x", until_then="x"))
    yield f("a silent gap", lambda c: P(c).__setitem__("length", {"unit": "cm", "flag": "not found"}))
    yield f("wrong unit", lambda c: P(c)["length"].update(unit="inches"))
    yield f("a wrong distance", lambda c: P(c)["spread"][0]["none"].update(typ=0.1))
    yield f("our choice called measured", lambda c: P(c)["count_laid"].update(src="ours", flag="measured"))
    yield f("a tree that is not there", lambda c: P(c).__setitem__("from_trees", ["banana"]))
    yield f("a laid thing without a distance", lambda c: P(c).__setitem__("spread", []))
    yield f("a yearly fall as what lies there", lambda c: P(c)["count_laid"].update(unit="per m2 per year"))
    yield f("a file without Luke's yes", wear(yes="not asked"), "has no yes from Luke")
    yield f("a licence with a condition", wear(licence="CC BY 4.0"), "has a condition")
    yield f("a licence with all rights reserved", wear(licence="All rights reserved"), "has a condition")
    yield f("a licence nobody read", wear(licence="not read"), "not one we may use")
    yield f("CC0, but not read on its own page", wear(licence="CC0 in the record"), "not one we may use")
    yield f("a yes that belongs to another forest", wear(yes_for=["another-forest"]), "is not for this forest")
    yield f("a V-number with other words behind it", wear(yes="V99999: Luke said no"), "holds a V-number alone")
    yield f("a V-number nobody can find", wear(yes="V99999"), "no row V99999")
    yield f("V619 claimed for a forest it does not name", moved, "does not name this forest")
    yield f("a yes in a row that says no to this forest", wear(yes="V99998"), "does not name this forest")
    yield f("a file that hides behind another file's yes", dress({**fir, "where": "page/Another_cone.jpg"}, "cone"), "not this file's own name")
    yield f("the fir cone photo on another tree's cone", dress(fir, "cone", "douglas-fir"), "for another tree")
    yield f("the moss photo on bark", dress(good, "flake"), "for another thing")
    yield f("a use that is not in Luke's row", wear(used_for="scales of any cone"), "does not stand word for word")
    yield f("a sister scan that hides behind the yes for another", dress({**good, "where": "page/dry_branches_medium_02", "licence": "CC0, read on its own page", "used_for": "for twigs, long sticks and rotten wood", "yes": "V629", "yes_words": ["Dry Branches Medium 01"]}, "wood"), "not this file's own name")
    yield f("a photo of one species on a thing of two", dress({**good, "of_tree": "douglas-fir"}, "wood", "douglas-fir" if me == "norway-spruce" else None), "only for that species")
    yield f("a colour that does not say where it comes from", paint(off=""), "'off' is empty")
    yield f("a colour off a photo without a yes", lambda c: (c["files"].append({**good, "yes": "asked"}), paint(off="x", flag="estimated", src="plan" if "plan" in c["sources"] else next(iter(c["sources"])))(c)), "has no yes from Luke")
    yield f("a colour quietly taken from another card", paint(rgb=colour, typ=round(level(colour))), "the very colour of")
    yield f("a borrowed colour with a yes that does not name it", paint(off="card:" + there, yes="V619"), "borrowed from")
    yield f("silence taken as a yes", lambda c: P(c).__setitem__("colours", {"outside": {"unit": "of 255", "flag": "not found", "looked": "x", "until_then": "ask Luke. No answer on the first day: take the twig's colour of old growth"}}), "stays a gap")
    yield f("a bad licence that only waits", lambda c: c["files"].append({**good, "licence": "CC BY 4.0", "yes": "not asked"}))
    yield f("a list of mushrooms", lambda c: c["game"].update(finds=[]))
    yield f("a mushroom's place in a note", lambda c: P(c)["length"].update(note="one mushroom at x 1.0, z 2.0"))
    yield f("a mushroom's place in words", lambda c: c["never"][0].update(why="a spot lies behind the big log"))
    yield f("a word about eating", lambda c: c["never"][0].update(why="it is edible"))
    yield f("a number hidden in words", lambda c: c["never"][0].update(why="lies 3 to a square metre"))
    yield f("a rule that feeds nothing", lambda c: c["rules"][0].update(laying="maybe"))
    yield f("a recipe nobody named", lambda c: P(c).update(recipe_state="fine"))
    yield f("nine lines for Luke", lambda c: c["for_luke"].pop())
    yield f("a line that points at nothing", lambda c: c["for_luke"].__setitem__(0, "{layers.nothing}"))


def main(a):
    if not a or a[0] in ("-h", "--help"): print(__doc__); return 0
    cmd, rest = a[0], a[1:]
    if cmd == "sticks":
        d2, s = STICK[rest[1]]; print(f"{float(rest[0]) / 2000 / (11.64 * d2 * s * 1.13) * 3.2808 * math.pi / 2:.2f} m per m2"); return 0
    if cmd == "logs": print(f"{float(rest[0]) / 40.468564:.2f} per 100 m2"); return 0
    if cmd == "level": print(f"light level {level([float(x) for x in rest[:3]]):.0f}"); return 0
    if cmd == "paint":
        c = [min(255, float(x) * float(rest[4]) / float(rest[3])) for x in rest[:3]]; print(f"rgb {', '.join(f'{x:.0f}' for x in c)}, light level {level(c):.0f}"); return 0
    book = DECISIONS
    if "--decisions" in rest: i = rest.index("--decisions"); book = Path(rest[i + 1]); rest = rest[:i] + rest[i + 2:]
    decisions = book.read_text(encoding="utf-8").splitlines() if book.is_file() else []
    if cmd not in ("check", "ready", "plain", "pick", "selftest") or not rest: print(__doc__); return 3
    bad = 0
    for path in rest if cmd in ("check", "selftest") else rest[:1]:
        try: card = json.load(open(path, encoding="utf-8"))
        except (OSError, ValueError) as err: print(f"cannot read {path}: {err}"); return 3
        others = {}
        for p in sorted(Path(path).resolve().parent.glob("*.json")):
            try: o = json.loads(p.read_text(encoding="utf-8")); others[o.get("id")] = o
            except ValueError: pass
        if cmd in ("check", "selftest") and not decisions: print(f"no file of decisions at {book}: no V-number can be looked up. Give --decisions FILE")
        if cmd == "check":
            f = faults(card, decisions, others); tally = {k: 0 for k in FLAGS}; far = 0
            for _, e in entries(card):
                tally[e["flag"]] = tally.get(e["flag"], 0) + 1; s = e.get("src", []); s = [s] if isinstance(s, str) else s
                far += e["flag"] in ("measured", "stand-in") and bool(s) and all(str(card.get("sources", {}).get(x, {}).get("read", "")).startswith("second hand") for x in s)
            print(f"{card.get('id') or path}: {len(f)} faults. " + ", ".join(f"{n} {k}" for k, n in tally.items()))
            if far: print(f"  {far} of the measured and stand-in numbers are second hand: we did not open the page ourselves")
            own = own_colours(card) if not f else []
            if own: print("  colours we chose ourselves, tell Luke:", "; ".join(own))
            for x in f: print("  FAULT", x)
            first = first_patch_only(card, decisions) if not f else []
            if first: print("  this yes speaks of the first patch only. Ask Luke again, file by file, before a second place or a whole floor:", ", ".join(first))
            bad |= bool(f)
        elif cmd == "ready":
            if card["forest"].get("shelf"): print("NOT READY  ", card["forest"]["shelf"]); bad = 2
            for step, (miss, trial) in ready(card).items():
                print(f"{'STOPS      ' if miss else 'TRIAL FIRST' if trial else 'CAN START  '} {step}")
                for m in miss: print("              missing:", m); bad = 2
                if trial: print("              written, never built.", "Lay ONE and have it looked at before the rest:" if step == STEPS[4] else "Make ONE near shape of each and have it looked at before the rest:", ", ".join(trial))
        elif cmd == "plain":
            print("\n".join(f"{i}. {s}" for i, s in enumerate(plain(card), 1)))
            if own_colours(card): print("Colours we chose ourselves, no photo of yours is named for them: " + "; ".join(own_colours(card)))
        elif cmd == "pick":
            r = random.Random(int(rest[1]) if len(rest) > 1 else 1269)
            pool = [(p, e) for p, e in entries(card) if e["flag"] in ("measured", "stand-in")]
            for p, e in r.sample(pool, min(5, len(pool))):
                for s in [e["src"]] if isinstance(e["src"], str) else e["src"]: print(f"{p} = {say(e)}\n    look in: {card['sources'][s]['where']}\n    at: {e['at']}")
        else:
            base = faults(card, decisions, others)
            if base: print(f"{path}: has {len(base)} real faults. Mend them first"); bad = 1; continue
            for name, c, word in planted(card, others):
                hit = any(word in x for x in faults(c, decisions + [MADE_UP], others)); print(f"{'caught' if hit else 'MISSED'}  {name}"); bad |= not hit
            c = copy.deepcopy(card); next(q for q in c["pieces"] if q["laid"])["recipe_state"] = "none"; hit = any("no recipe" in m for m in ready(c)["3 shapes"][0]); print(f"{'caught' if hit else 'MISSED'}  'ready' and a thing without a recipe"); bad |= not hit
            c = copy.deepcopy(card); c["game"]["light_level"] = {"unit": "of 255", "flag": "not found", "looked": "x", "until_then": "x"}; hit = "game.light_level" in ready(c)["4 bake and picture"][0]; print(f"{'caught' if hit else 'MISSED'}  'ready' and paint without the floor's light level"); bad |= not hit
            c = copy.deepcopy(card); c["forest"]["shelf"] = "parked"; r = ready(c); hit = all(r[k][0] and not r[k][1] for k in STEPS[1:]); print(f"{'caught' if hit else 'MISSED'}  'ready' and a parked forest that wants a trial shape"); bad |= not hit
    return bad


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
