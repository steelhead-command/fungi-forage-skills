"""Contact sheet of a playthrough run's stills, grouped and labelled by stage.

usage: python3 -I sheet.py <stills folder> <sheet.jpg> [max per group]
- stills/tests/<Class.test>/ come from `xcresulttool export attachments`: files are renamed to the attachment's
  human name from manifest.json first (kept unique), so the sheet and the report can cite them.
- stills/walks/<Letter><nn>_...png come from the walk runner; the letter is the walk (P lab, A travel, ...).
Each group gets a header band; each still its file name under it. 8 across, small thumbnails.
"""
import json, os, re, sys
from PIL import Image, ImageDraw, ImageFont

root, dest = sys.argv[1], sys.argv[2]
cap = int(sys.argv[3]) if len(sys.argv) > 3 else 16
WALKS = {"P": "H lab dish path (walk P)", "A": "B/E travel + cottage map (walk A)", "B": "taps in glides (walk B)",
         "C": "L relaunch mid-step (walk C)", "D": "F log bed relaunch (walk D)", "E": "K grow rooms (walk E)",
         "F": "H lab relaunch (walk F)", "G": "travel pairs (walk G)", "I": "F real yard memory (walk I)",
         "J": "F real yard stations (walk J)", "K": "L home screen and back (walk K)", "L": "rapid spend taps (walk L)",
         "M": "double tap spend (walk M)", "N": "crate double tap (walk N)"}

def rename_from_manifest(d):
    m = os.path.join(d, "manifest.json")
    if not os.path.exists(m):
        return
    try:
        data = json.load(open(m))
    except Exception:
        return
    for test in data:
        for a in test.get("attachments", []):
            src = os.path.join(d, a.get("exportedFileName", ""))
            name = re.sub(r"[^A-Za-z0-9_.-]+", "_", a.get("suggestedHumanReadableName", ""))
            if not name or not os.path.exists(src):
                continue
            base, ext = os.path.splitext(name)
            ext = ext or os.path.splitext(src)[1]
            dst, k = os.path.join(d, base + ext), 1
            while os.path.exists(dst):
                dst, k = os.path.join(d, f"{base}_{k}{ext}"), k + 1
            os.rename(src, dst)
    os.rename(m, m + ".done")

groups = []
tests = os.path.join(root, "tests")
if os.path.isdir(tests):
    for t in sorted(os.listdir(tests)):
        d = os.path.join(tests, t)
        if not os.path.isdir(d):
            continue
        rename_from_manifest(d)
        pngs = sorted(f for f in os.listdir(d) if f.lower().endswith((".png", ".jpg", ".jpeg")))
        if pngs:
            groups.append((f"test {t}", [os.path.join(d, f) for f in pngs]))
walks = os.path.join(root, "walks")
if os.path.isdir(walks):
    by = {}
    for f in sorted(os.listdir(walks)):
        if f.lower().endswith(".png"):
            key = f[0] if f[0].isalpha() and f[1:2].isdigit() else ("K" if f.startswith("K_") else "A-N numbered")
            by.setdefault(key, []).append(os.path.join(walks, f))
    for k in sorted(by):
        groups.append((WALKS.get(k, f"walk {k}"), by[k]))

W, TW, TH, LBL, HDR = 8, 200, 434, 26, 34
try:
    font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 14)
    hfont = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 20)
except Exception:
    font = hfont = ImageFont.load_default()
rows = sum(HDR + ((min(len(g[1]), cap) + W - 1) // W) * (TH + LBL) for g in groups)
sheet = Image.new("RGB", (W * TW, max(rows, 60)), (24, 24, 24))
dr = ImageDraw.Draw(sheet)
y = 0
for title, files in groups:
    dr.rectangle([0, y, W * TW, y + HDR - 4], fill=(70, 50, 20))
    extra = f"  (+{len(files) - cap} more not shown)" if len(files) > cap else ""
    dr.text((8, y + 6), f"{title}: {len(files)} stills{extra}", fill=(255, 230, 180), font=hfont)
    y += HDR
    for i, p in enumerate(files[:cap]):
        x, yy = (i % W) * TW, y + (i // W) * (TH + LBL)
        try:
            im = Image.open(p).convert("RGB")
            im.thumbnail((TW - 4, TH - 4))
            sheet.paste(im, (x + 2, yy + 2))
        except Exception:
            dr.text((x + 4, yy + 4), "unreadable", fill=(255, 80, 80), font=font)
        dr.text((x + 3, yy + TH + 4), os.path.basename(p)[:26], fill=(230, 230, 230), font=font)
    y += ((min(len(files), cap) + W - 1) // W) * (TH + LBL)
sheet.save(dest, quality=82)
print(f"{dest}: {len(groups)} groups, {sum(len(g[1]) for g in groups)} stills")
