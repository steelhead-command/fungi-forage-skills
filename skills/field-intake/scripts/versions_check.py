#!/usr/bin/env python3
"""versions_check.py (W1143, V401): does a look card name its versions?

  python3 -I scripts/versions_check.py CARD.md             check a card
  python3 -I scripts/versions_check.py --example FILE.md   check only the fenced blocks marked ```example in FILE
  python3 -I scripts/versions_check.py --selftest          11 built-in cases

A look card passes (GREEN) only if its text holds all six:
  1. 2 or 3 version lines, each starting "Version <name>:", the names all different;
  2. on each of those lines "differs in: <one named way>", no two the same;
  3. a time cap: a line with the words "time cap" and a number of minutes or hours;
  4. the words "Luke picks";
  5. the words "only the winner is finished";
  6. a line with "fresh re-check card" and a card number (W....) that is not this card's own.
Anything else is RED. Exit 0 = GREEN, 1 = RED, 2 = could not run.

It reads text only. It opens no forest file and writes nothing. Standard library only.
It is its own file: the intake validator (intake_check.py) and its eight refusals are not touched.
"""
import os
import re
import sys

VERSION_LINE = re.compile(r"^\s*(?:[-*]\s*)?\**\s*version\s+([A-Za-z0-9]+)\s*\**\s*:(.*)$", re.I)
DIFFERS = re.compile(r"differs in\s*:\s*(.*)$", re.I)
TIME_CAP = re.compile(r"time cap[^\n]*?\b\d+\s*(?:min|minutes|h|hours?)\b", re.I)
RECHECK = re.compile(r"fresh re-?check card[^\n]*", re.I)
CARD_NO = re.compile(r"\bW\d{3,5}[a-z]?\b")


def example_blocks(text):
    """The lines inside every fence opened as ```example."""
    out, inside = [], False
    for line in text.split("\n"):
        s = line.strip()
        if not inside and s.lower().startswith("```example"):
            inside = True
            continue
        if inside and s.startswith("```"):
            inside = False
            continue
        if inside:
            out.append(line)
    return "\n".join(out)


def check(text, own=None):
    """Return a list of (ok, message), one for each of the six rules."""
    res = []
    lines = text.split("\n")
    vers = []
    for line in lines:
        m = VERSION_LINE.match(line)
        if m:
            vers.append((m.group(1).upper(), m.group(2)))
    names = [n for n, _ in vers]
    n = len(vers)
    if n == 0:
        res.append((False, 'names no version (no line starts "Version <name>:"). A card with no version lines builds one version; a look round needs 2 or 3.'))
    elif n == 1:
        res.append((False, "names one version (%s). A look round needs 2 or 3." % names[0]))
    elif n > 3:
        res.append((False, "names %d versions (%s). A look round makes 2 or 3." % (n, ", ".join(names))))
    elif len(set(names)) != n:
        res.append((False, "a version name is used twice (%s)." % ", ".join(names)))
    else:
        res.append((True, "names %d versions (%s)" % (n, ", ".join(names))))

    ways, missing = [], []
    for name, rest in vers:
        m = DIFFERS.search(rest)
        way = re.sub(r"[\s.;]+$", "", m.group(1)).strip() if m else ""
        if not way or re.fullmatch(r"<[^>]*>", way):
            missing.append(name)
        else:
            ways.append(re.sub(r"\s+", " ", way.lower()))
    if n == 0:
        res.append((False, 'no "differs in: ..." line (there is no version line to carry one).'))
    elif missing:
        res.append((False, 'version %s has no "differs in: <one named way>" on its line.' % ", ".join(missing)))
    elif len(set(ways)) != len(ways):
        res.append((False, 'two versions give the same "differs in:" words. Each version differs in its own named way.'))
    else:
        res.append((True, 'each version line says "differs in: ..."'))

    if TIME_CAP.search(text):
        res.append((True, "a time cap with a number"))
    else:
        res.append((False, 'no time cap (a line with "time cap" and a number of minutes or hours).'))

    if re.search(r"luke picks", text, re.I):
        res.append((True, '"Luke picks"'))
    else:
        res.append((False, 'the words "Luke picks" are missing. The pair judge never picks; he does.'))

    if re.search(r"only the winner is finished", text, re.I):
        res.append((True, '"only the winner is finished"'))
    else:
        res.append((False, 'the words "only the winner is finished" are missing.'))

    cards = []
    for m in RECHECK.finditer(text):
        cards += CARD_NO.findall(m.group(0))
    others = [c for c in cards if own is None or c.upper() != own.upper()]
    if others:
        res.append((True, "a fresh re-check card (%s)" % others[0]))
    elif cards:
        res.append((False, "the fresh re-check card is this card itself (%s). The re-check is a card of its own, with a critic that never saw the round." % cards[0]))
    else:
        res.append((False, 'no fresh re-check card (a line with "fresh re-check card" and its card number, W....).'))
    return res


def report(label, text, own=None, quiet=False):
    res = check(text, own)
    green = all(ok for ok, _ in res)
    if not quiet:
        print("versions_check: %s" % label)
        for ok, msg in res:
            print("  %s  %s" % ("ok " if ok else "RED", msg))
        print("GREEN: the card names its versions" if green else
              "RED: %d of 6 missing. A look card names its versions." % sum(1 for ok, _ in res if not ok))
    return green


GOOD = """- **Do:** a look round on the floor near view 2.
- Version A: the mask alone. differs in: the edge is a plain soft mask
- Version B: the mask and the moss pattern. differs in: the edge follows the moss picture's own pattern
- Version C: as B with tints. differs in: the colour sits in the moss and litter themselves
- Rough: pictures only. Time cap: 45 min a version [p].
- Luke picks from one sheet: TODAY | A | B | C, same views.
- Only the winner is finished.
- Fresh re-check card W9002: a critic that never saw the round checks the finished winner against TODAY.
"""


def selftest():
    def without(needle):
        return "\n".join(l for l in GOOD.split("\n") if needle not in l)
    cases = [
        ("the good card, three versions", GOOD, None, True),
        ("the good card with version C removed (two versions)", without("Version C"), None, True),
        ("one version only", without("Version C").replace(GOOD.split("\n")[2] + "\n", ""), None, False),
        ("four versions", GOOD.replace("- Rough", "- Version D: more. differs in: a fourth way\n- Rough"), None, False),
        ("a version with no differs-in", GOOD.replace(" differs in: the edge is a plain soft mask", ""), None, False),
        ("two versions with the same differs-in", GOOD.replace("the edge follows the moss picture's own pattern", "the edge is a plain soft mask"), None, False),
        ("no time cap", without("Time cap"), None, False),
        ("no 'Luke picks'", GOOD.replace("Luke picks", "The judge picks"), None, False),
        ("no 'only the winner is finished'", without("Only the winner"), None, False),
        ("no fresh re-check card", without("re-check"), None, False),
        ("the re-check card is the card itself", GOOD, "W9002", False),
    ]
    good = 0
    for name, text, own, want in cases:
        if name != cases[0][0] and text == GOOD and own is None:
            print("FAIL  %s: the copy is the same as the good card (the self-test's edit did not land)" % name)
            continue
        got = report(name, text, own, quiet=True)
        ok = got == want
        good += ok
        print("%s  %s: %s (wanted: %s)" % ("ok  " if ok else "FAIL", name, "GREEN" if got else "RED", "GREEN" if want else "RED"))
    print("SELFTEST %s: %d of %d as wanted" % ("PASS" if good == len(cases) else "FAIL", good, len(cases)))
    return good == len(cases)


def main(argv):
    if argv == ["--selftest"]:
        return 0 if selftest() else 1
    example = False
    if argv and argv[0] == "--example":
        example, argv = True, argv[1:]
    if len(argv) != 1:
        print("usage: versions_check.py CARD.md | --example FILE.md | --selftest")
        return 2
    path = argv[0]
    try:
        with open(path, encoding="utf-8") as f:
            text = f.read()
    except OSError as e:
        print("CANNOT RUN: %s" % e)
        return 2
    own = None
    m = re.fullmatch(r"(W\d{3,5}[a-z]?)\.md", os.path.basename(path))
    if m:
        own = m.group(1)
    label = path
    if example:
        text = example_blocks(text)
        label = path + " (its ```example blocks)"
        if not text.strip():
            print("CANNOT RUN: no ```example block in %s" % path)
            return 2
    return 0 if report(label, text, own) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
