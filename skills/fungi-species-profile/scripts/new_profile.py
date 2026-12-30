"""Start a species profile: app/Art/finds3d/<species>/profile.json (from the template) and an empty refs/.

Usage: python3 -I new_profile.py <species_id> <body_shape> [YYYY-MM-DD]
Never overwrites an existing profile.json. Name and latin name come from Content/species.json.
"""
import datetime
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import profile_lib as P  # noqa: E402


def main():
    if len(sys.argv) not in (3, 4):
        sys.exit(__doc__)
    sid, shape = sys.argv[1], sys.argv[2]
    if shape not in P.BODY_SHAPES:
        sys.exit(f"body shape must be one of {P.BODY_SHAPES}")
    folder = P.species_dir(sid)
    out = os.path.join(folder, "profile.json")
    if os.path.exists(out):
        sys.exit(f"exists, not touched: {out}")
    sp = P.species_index().get(sid)
    if sp is None:
        sys.exit(f"'{sid}' is not in {P.SPECIES_JSON}")
    d = P.load(P.TEMPLATE)
    d.update(species_id=sid, name=sp.get("name", ""), latin_name=sp.get("latinName", ""), region_taxa="",
             compiled=sys.argv[3] if len(sys.argv) == 4 else datetime.date.today().isoformat(), body_shape=shape)
    d.pop("body_shape_note", None)
    for k in ["ledger", "photos", "photos_needed", "gaps"]:
        d[k] = []  # the template's rows are examples only
    os.makedirs(os.path.join(folder, "refs"), exist_ok=True)
    P.save(out, d)
    print(f"created {out}\nrefs dir {os.path.join(folder, 'refs')}")


if __name__ == "__main__":
    main()
