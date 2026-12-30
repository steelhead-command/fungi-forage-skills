"""Self-test for validate_profile.py and render_md.py on a SYNTHETIC species in a temp folder.

Usage: python3 -I test_validate.py     (prints ok/FAILED per case; exit 1 on any failure)
The fixture's words and numbers are made up to exercise the checks. They are not fungus facts.
"""
import copy
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
FAKE = "SYNTHETIC TEST FIXTURE ONLY"

GOOD = {
    "schema": 1, "species_id": "zz_test_species", "name": "Test cap", "latin_name": "Testus fixturus",
    "region_taxa": FAKE, "compiled": "2026-10-29", "body_shape": "funnel",
    "measurements": {
        "cap_diameter_cm": {"min": 3, "max": 10, "typical": None, "cites": ["S1"], "derivation": ""},
        "stem_length_cm": {"min": 2, "max": 6, "typical": None, "cites": ["S2", "L1"], "derivation": ""},
        "stem_width_cm": {"min": 0.5, "max": 1.5, "typical": None, "cites": ["S1"], "derivation": ""},
        "gill_spacing_per_cm": {"min": None, "max": None, "typical": None, "cites": [], "derivation": ""},
    },
    "cap": {"shape": {"text": FAKE, "cites": ["S1"]}, "margin": {"text": FAKE, "cites": ["S1"]},
            "surface": {"text": FAKE, "cites": ["S1"]}},
    "hymenium": {"type": {"text": FAKE, "cites": ["S1"]}, "attachment": {"text": FAKE, "cites": ["S1"]},
                 "forking": {"text": FAKE, "cites": ["S1"]}},
    "stem": {"shape": {"text": FAKE, "cites": ["S2"]}, "surface": {"text": "", "cites": []}},
    "flesh": {"text": FAKE, "cites": ["S2"]},
    "colours": [
        {"part": "cap", "described_as": FAKE, "cites": ["S1"], "hex_range": ["#E0A030", "#F0C060"], "hex_from": ["R1"]},
        {"part": "hymenium", "described_as": FAKE, "cites": ["S1"], "hex_range": ["#E0A030", "#F0C060"], "hex_from": ["L1"]},
        {"part": "stem", "described_as": FAKE, "cites": ["S2"], "hex_range": [], "hex_from": []},
    ],
    "ledger": [
        {"id": "S1", "kind": "book", "source": FAKE, "url": "", "book_page": "Fixture book, p. 1",
         "quote": "Cap 30-100 mm across; stem 5-15 mm thick.", "licence": "copyright, short quote", "opened": "2026-10-29", "checked": "by eye p.1"},
        {"id": "S2", "kind": "web", "source": FAKE, "url": "https://example.org/fixture", "book_page": "",
         "quote": "Stem up to 2 in. long.", "licence": "CC BY-SA 4.0", "opened": "2026-10-29", "checked": ""},
        {"id": "L1", "kind": "luke_field", "source": "Luke (field)", "url": "", "book_page": "",
         "quote": "stem often 2-4 cm, up to 6 cm on big ones", "licence": "Luke's own", "opened": "2026-10-29", "checked": "luke"},
    ],
    "photos": [{"id": "R1", "url": "https://example.org/r1.jpg", "page_url": "https://example.org/r1", "licence": "CC BY 4.0",
                "author": FAKE, "shows": "top", "use": "look_only", "file": "", "sha256": ""}],
    "photos_needed": [{"shot": "underside with ruler", "why": FAKE, "for": "gill_spacing_per_cm"}],
    "gaps": [{"field": "measurements.gill_spacing_per_cm", "reason": FAKE, "ask_luke": True},
             {"field": "stem.surface", "reason": FAKE, "ask_luke": False},
             {"field": "colours.stem.hex", "reason": FAKE, "ask_luke": True}],
}


def run(profile, tmp):
    folder = os.path.join(tmp, profile["species_id"])
    os.makedirs(folder, exist_ok=True)
    p = os.path.join(folder, "profile.json")
    with open(p, "w") as f:
        json.dump(profile, f)
    r = subprocess.run([sys.executable, "-I", os.path.join(HERE, "validate_profile.py"), p], capture_output=True, text=True)
    return r.returncode, r.stdout


def mutate(fn):
    d = copy.deepcopy(GOOD)
    fn(d)
    return d


CASES = [
    ("good profile passes", GOOD, 0, None),
    ("number not in quote fails", mutate(lambda d: d["measurements"]["cap_diameter_cm"].update(max=12)), 1, "cap_diameter_cm.max=12"),
    ("derivation turns it into a warning", mutate(lambda d: d["measurements"]["cap_diameter_cm"].update(max=12, derivation="x")), 0, "WARN measurements.cap_diameter_cm.max"),
    ("unknown cite fails", mutate(lambda d: d["cap"]["shape"].update(cites=["S9"])), 1, "'S9'"),
    ("missing field fails", mutate(lambda d: d["measurements"].pop("stem_width_cm")), 1, "stem_width_cm missing"),
    ("empty without gap fails", mutate(lambda d: d["gaps"].pop(1)), 1, "stem.surface is empty"),
    ("NC photo fails", mutate(lambda d: d["photos"][0].update(licence="CC BY-NC 4.0")), 1, "not allowed"),
    ("BY photo as texture fails", mutate(lambda d: d["photos"][0].update(use="texture")), 1, "look_only"),
    ("bad hex fails", mutate(lambda d: d["colours"][0].update(hex_range=["#E0A03", "#F0C060"])), 1, "not sRGB"),
    ("hex from a source quote fails", mutate(lambda d: d["colours"][0].update(hex_from=["S1"])), 1, "hex_from 'S1'"),
    ("edibility word fails", mutate(lambda d: d["flesh"].update(text="a choice edible")), 1, "'edible'"),
    ("unlabelled Luke note fails", mutate(lambda d: d["ledger"][2].update(source="field note")), 1, "Luke (field)"),
    ("book without page fails", mutate(lambda d: d["ledger"][0].update(book_page="")), 1, "book_page"),
    ("empty photos_needed fails", mutate(lambda d: d.update(photos_needed=[])), 1, "photos_needed is empty"),
]


def main():
    bad = 0
    with tempfile.TemporaryDirectory() as tmp:
        for name, prof, want_code, want_text in CASES:
            code, out = run(prof, tmp)
            ok = code == want_code and (want_text is None or want_text in out)
            bad += not ok
            print(("ok     " if ok else "FAILED ") + name + ("" if ok else f"\n  exit {code}\n  " + out.replace("\n", "\n  ")))
        r = subprocess.run([sys.executable, "-I", os.path.join(HERE, "render_md.py"),
                            os.path.join(tmp, GOOD["species_id"], "profile.json")], capture_output=True, text=True)
        md = os.path.join(tmp, GOOD["species_id"], "profile.md")
        ok = r.returncode == 0 and os.path.isfile(md) and "Photos I need" in open(md).read()
        bad += not ok
        print(("ok     " if ok else "FAILED ") + "render_md writes profile.md" + ("" if ok else "\n  " + r.stderr))
    print(f"{len(CASES) + 1 - bad}/{len(CASES) + 1} passed")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
