"""Shared helpers for the fungi-species-profile scripts. Stdlib only; run every script with python3 -I."""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
APP = os.path.abspath(os.path.join(SKILL, "..", "..", ".."))  # app/
FINDS3D = os.path.join(APP, "Art", "finds3d")
SPECIES_JSON = os.path.join(APP, "Content", "species.json")
TEMPLATE = os.path.join(SKILL, "templates", "profile.template.json")

# PLAN.md section 5 body-shape table (shape -> species count there). Odd forms are made by hand.
BODY_SHAPES = ["funnel", "gilled", "inkcap", "bolete", "tooth_pored", "oyster_fan", "shelf", "odd_form"]

# Numeric fields: key -> unit. Each is {"min", "max", "typical", "cites", "derivation"}.
MEASUREMENTS = {
    "cap_diameter_cm": "cm",
    "stem_length_cm": "cm",
    "stem_width_cm": "cm",
    "gill_spacing_per_cm": "per cm",
}

# Text fields: dotted path -> what goes there. Each is {"text", "cites"}.
TEXT_FIELDS = {
    "cap.shape": "cap shape, young and old",
    "cap.margin": "cap edge (in-rolled, wavy, split...)",
    "cap.surface": "cap surface (dry, sticky, scaly, felted...)",
    "hymenium.type": "gills, ridges (false gills), pores, teeth or smooth",
    "hymenium.attachment": "attachment to the stem (free, adnate, decurrent...)",
    "hymenium.forking": "forking / cross-veins",
    "stem.shape": "stem shape (tapering, club, equal, off-centre, none)",
    "stem.surface": "stem surface",
    "flesh": "flesh colour, cut colour change, latex/juice",
}

COLOUR_PARTS = ["cap", "hymenium", "stem"]
HEX_RE = re.compile(r"^#[0-9A-Fa-f]{6}$")

LEDGER_KINDS = ["web", "book", "paper", "luke_field"]
# Photo licences (PLAN 6a): texture = may be used as a texture; look_only = reference only; NC/ND are left out.
LICENCE_USE = {
    "cc0": "texture", "pd": "texture", "public domain": "texture", "unsplash": "texture",
    "pexels": "texture", "luke": "texture",
    "cc-by": "look_only", "cc by": "look_only", "cc-by-sa": "look_only", "cc by-sa": "look_only",
}
BANNED_LICENCE = re.compile(r"\b(nc|nd|non-?commercial|no-?deriv|all rights reserved)\b", re.I)

# No edibility, toxicity, taste or medicinal claims anywhere in a profile (Context-Library rule 2).
BANNED_WORDS = re.compile(
    r"\b(edible|inedible|edibility|poison\w*|toxic\w*|tasty|delicious|medicinal|"
    r"recipe|culinary|deadly|lethal|psychoactive|hallucinogen\w*)\b", re.I)


def licence_use(lic):
    if not lic or BANNED_LICENCE.search(lic):
        return None
    key = lic.strip().lower()
    key = re.sub(r"\s+\d+(\.\d+)?\s*$", "", key)  # drop " 4.0" (not the 0 of "cc0")
    for k, v in LICENCE_USE.items():
        if key == k or key.startswith(k + " ") or key.replace("_", "-") == k:
            return v
    return None


def species_index():
    try:
        with open(SPECIES_JSON, encoding="utf-8") as f:
            return {s["id"]: s for s in json.load(f)}
    except (OSError, ValueError, KeyError):
        return {}


def species_dir(species_id):
    if not re.fullmatch(r"[a-z0-9_]+", species_id or ""):
        sys.exit(f"bad species id {species_id!r}: use the Content/species.json id (lowercase snake_case)")
    return os.path.join(FINDS3D, species_id)


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def save(path, data):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")
    os.replace(tmp, path)


def get_path(d, dotted):
    cur = d
    for part in dotted.split("."):
        if not isinstance(cur, dict) or part not in cur:
            return None
        cur = cur[part]
    return cur
