"""Write profile.md (for people) from profile.json (the source of truth). Never edit profile.md by hand.

Usage: python3 -I render_md.py <species_id | path/to/profile.json>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import profile_lib as P  # noqa: E402


def cell(s):
    return str(s if s is not None else "").replace("|", "/").replace("\n", " ")


def cites(c):
    return ", ".join(f"[{x}]" for x in (c or [])) or "-"


def num(v):
    return "-" if v is None else f"{v:g}"


def main(arg):
    path = arg if arg.endswith(".json") else os.path.join(P.species_dir(arg), "profile.json")
    d = P.load(path)
    gaps = {g.get("field"): g for g in d.get("gaps", [])}
    L = [f"# {d['name']} (*{d['latin_name']}*): species profile", "",
         f"Game id `{d['species_id']}` · body shape **{d['body_shape']}** · compiled {d['compiled']}",
         "", f"Stands for: {d.get('region_taxa', '')}", "",
         "Generated from profile.json by render_md.py. Every number cites the quote ledger below; "
         "Luke's field notes are their own labelled source (L#). No edibility claims.", "",
         "## Measurements", "", "| What | Min | Max | Typical | Sources | Note |", "|---|---|---|---|---|---|"]
    for key, unit in P.MEASUREMENTS.items():
        m = d["measurements"].get(key, {})
        note = m.get("derivation", "")
        if m.get("min") is None and m.get("max") is None:
            note = "GAP: " + gaps.get(f"measurements.{key}", {}).get("reason", "")
        L.append(f"| {key.replace('_', ' ')} ({unit}) | {num(m.get('min'))} | {num(m.get('max'))} | "
                 f"{num(m.get('typical'))} | {cites(m.get('cites'))} | {cell(note)} |")
    L += ["", "## Form", "", "| Part | Description | Sources |", "|---|---|---|"]
    for dotted, what in P.TEXT_FIELDS.items():
        f = P.get_path(d, dotted) or {}
        text = f.get("text") or ("GAP: " + gaps.get(dotted, {}).get("reason", ""))
        L.append(f"| {dotted} | {cell(text)} | {cites(f.get('cites'))} |")
    L += ["", "## Colours (sRGB)", "", "| Part | Described as | Sources | Hex range | Hexes sampled from |", "|---|---|---|---|---|"]
    for c in d.get("colours", []):
        hx = " ".join(f"`{h}`" for h in c.get("hex_range", [])) or "-"
        L.append(f"| {c.get('part')} | {cell(c.get('described_as'))} | {cites(c.get('cites'))} | {hx} | {cites(c.get('hex_from'))} |")
    L += ["", "## Quote ledger", ""]
    for e in d.get("ledger", []):
        where = " · ".join(x for x in [e.get("url", ""), e.get("book_page", "")] if x)
        L.append(f"- **[{e['id']}]** {cell(e.get('source'))} ({e.get('kind')}) · {where} · licence: {cell(e.get('licence'))} · "
                 f"opened {e.get('opened')} · checked: {e.get('checked') or 'not yet'}")
        L.append(f"  > {cell(e.get('quote'))}")
    L += ["", "## Reference photos", "", "| Id | Shows | Author | Licence | Use | File | Page |", "|---|---|---|---|---|---|---|"]
    for p in d.get("photos", []):
        L.append(f"| {p.get('id')} | {cell(p.get('shows'))} | {cell(p.get('author'))} | {cell(p.get('licence'))} | "
                 f"{p.get('use')} | {p.get('file') or 'not downloaded'} | {p.get('page_url', '')} |")
    L += ["", "## Photos I need (for Luke)", ""]
    for n in d.get("photos_needed", []):
        L.append(f"- **{cell(n.get('shot'))}**: {cell(n.get('why'))}" + (f" (for {n['for']})" if n.get("for") else ""))
    if d.get("gaps"):
        L += ["", "## Gaps", ""]
        for g in d["gaps"]:
            L.append(f"- `{g.get('field')}`: {cell(g.get('reason'))}" + (" (ask Luke)" if g.get("ask_luke") else ""))
    out = os.path.join(os.path.dirname(os.path.abspath(path)), "profile.md")
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    print(f"wrote {out}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
