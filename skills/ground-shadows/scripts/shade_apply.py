#!/usr/bin/env python3
"""shade_apply.py - ground-shadows skill: the APPLY step (job loop step 5), its NUMBERS, and the SAVE step (step 6).

APPLY (W1064). The mask (shade_mask.py) gives every dot near the chosen wood a blocked share b, 0 to 1.
  light factor = (1 - b) ** power, never under 0.45 [p]. The game draws colour x light^2.2, so the stored
  level of a dot is multiplied by factor ** (1 / 2.2). Three strengths = three powers [p]:
  soft, medium, strong (see POWER). "off" changes nothing.
  Dither: each dot's new level is rounded up or down by a fixed pattern, so a slow ramp never shows as steps.
  A dot that was not black never becomes black.
  shade_levels() is the one place this is worked out; the stills (shade_stills.py, inside Blender) and the
  numbers below both call it, so what is measured is what is drawn.

NUMBERS (W1064), for a pictures-only job: nothing is saved, the shade is put on the pictures in memory only.
  python3 shade_apply.py numbers <forest_dump folder> <mask folder> [--strength soft medium strong] [--json F]
  prints, for each strength and each chosen object, the crease number and the wide-strip number before and
  after (contact_number.py's measure, on the shaded dots held in memory), the light factor that was really
  applied, and the checks: nothing else moved, no stepped rings, no new black, leaf cards.

SAVE (W1062; first used on a real job by W1064 after Luke's go, V347). Not used by a pictures-only job.
  python3 shade_apply.py apply <forest file .usdz> <mask folder> <off|soft|medium|strong> <out folder> [--only <picture> ...] [--json F]
  takes the masked light pictures out of the forest file, shades them, saves each as below into <out>/new/,
  checks what was SAVED (dots moved outside the shade, brighter dots, black dots, steps) and prints the
  "name=file" list for the repack (repack_usdz.py). "off" must give every picture back byte for byte.

The rule it keeps: art is never compressed again. A shaded light picture may differ from the old one
only where the shade is.

  PNG picture   saved as dots, no loss. Dots outside the shade are the same by construction. Every part of
                the old file that is not picture data (the notes that say how to read its colours) is kept
                byte for byte.
  JPEG picture  only the blocks that hold a changed dot are made again (same size, same quality tables,
                same colour sampling) and dropped into the old picture with `jpegtran -drop`.
                Every other block keeps its stored numbers exactly. A JPEG is stored in blocks
                (16 x 16 dots when colour is stored at half size, as these are), so the patch grows to
                whole blocks, and the decoder smooths colour across a block edge, so dots in the ONE
                ring of blocks round a patch can move by a level or two. Nothing further out can.
  no change     the output is a byte-for-byte copy of the input ("--strength off").

Use:
  python3 shade_apply.py save <old picture> <new dots: .png or .npy, the whole picture> <out picture> [--json F]
  python3 shade_apply.py prove <a JPEG light picture> <scratch folder> [--json F]

`prove` works on a scratch copy: it darkens a made-up slanted stripe of dots, saves it with the block
patch, and counts every dot that moved. It also shows what a plain whole-picture re-save would do.
Not in v0 (W1064 adds them): the mask, the three strengths, the dither, the repack into the forest file.
Needs jpegtran (libjpeg-turbo; on the MacBook, not on the mini). Run niced, one thread.
A memory guard stops the process itself over 2 GB; its peak memory is printed.
"""
import argparse, hashlib, json, os, shutil, subprocess, sys, tempfile
import numpy as np
try:                                    # Blender's own Python has no PIL; the apply step there needs none
    from PIL import Image, JpegImagePlugin
    Image.MAX_IMAGE_PIXELS = None
except ImportError:
    Image = JpegImagePlugin = None

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import forest_dump as fd

GUARD = fd.GUARD            # stops the process itself over 2 GB
RING = 1                 # blocks round a patch where the decoder's colour smoothing may move a dot

# ---- the apply step's numbers. Every one is a placeholder [p] until Luke's pick. ----
POWER = {"soft": 1.3, "medium": 2.5, "strong": 4.0}    # [p] light factor = (1 - blocked share) ** power
FLOOR = 0.45                # [p] the light factor never goes under this (the forest maker's own floor value)
STRENGTHS = ("soft", "medium", "strong")
CREASE_M, WIDE_M = (0.0, 0.06), (0.02, 0.20)           # the strips the applied factor is reported on (from the meeting line)


# --------------------------------------------------------------------------- apply (plain numpy; also runs inside Blender)
def light_factor(b, strength):
    """Light factor of a dot from its blocked share. 1.0 = untouched."""
    if strength == "off":
        return np.ones(len(b))
    return np.maximum(FLOOR, (1.0 - np.clip(b, 0.0, 1.0)) ** POWER[strength])


def dither(idx):
    """A fixed pattern in 0..1 from the dot's number: the same dot always rounds the same way."""
    return ((idx.astype(np.uint64) * np.uint64(2654435761)) % np.uint64(1 << 32)).astype(np.float64) / float(1 << 32)


def shade_levels(old, idx, b, strength):
    """New stored levels (0..255) of the masked dots. old: (n,) or (n, channels) levels; idx: the dots' numbers
    (row x width + column, rows counted from the top); b: blocked share."""
    old = np.asarray(old)
    if strength == "off":
        return old.astype(np.uint8)
    g = light_factor(b, strength) ** (1.0 / 2.2)
    u = dither(idx)
    if old.ndim == 2:
        g, u = g[:, None], u[:, None]
    new = np.floor(old.astype(np.float64) * g + u)
    new = np.maximum(new, np.minimum(old, 1))            # a dot that was not black does not become black
    return np.clip(np.minimum(new, old), 0, 255).astype(np.uint8)   # a shade never brightens


def load_mask(folder):
    """{picture file name without its ending: dict(idx, b, d, obj)} and the mask's report."""
    z = np.load(os.path.join(folder, "mask.npz"))
    rep = json.load(open(os.path.join(folder, "mask.json")))
    out = {}
    for k in z.files:
        name, part = k.split("|")
        out.setdefault(name, {})[part] = z[k]
    return out, rep


def shade_picture(dots, m, strength):
    """A copy of a whole picture (H x W [x channels] levels) with the mask applied. In memory only."""
    new = dots.copy()
    flat = new.reshape(dots.shape[0] * dots.shape[1], -1)
    flat[m["idx"]] = shade_levels(flat[m["idx"]], m["idx"], m["b"], strength).reshape(len(m["idx"]), -1)
    return new


# --------------------------------------------------------------------------- numbers (pictures-only: nothing is saved)
def biggest_step(pic, inside):
    """Largest jump between neighbouring dots that are both inside the shade (levels, any channel)."""
    a = pic.astype(np.int16)
    best = 0
    for ax in (0, 1):
        d = np.abs(np.diff(a, axis=ax)).reshape(a.shape[0] - (ax == 0), a.shape[1] - (ax == 1), -1).max(2)
        both = inside[1:, :] & inside[:-1, :] if ax == 0 else inside[:, 1:] & inside[:, :-1]
        if both.any():
            best = max(best, int(d[both].max()))
    return best


def numbers(dump, maskdir, strengths=STRENGTHS):
    import contact_number as cn
    meta, geo = fd.load_dump(dump)
    mask, mrep = load_mask(maskdir)
    texdir = os.path.join(dump, "tex")
    names = [o["object"] for o in mrep["objects"]]
    wood_names = [o["object"] for o in mrep["objects"] if o["kind"] == "wood"]
    res = dict(forest=meta.get("stand"), forest_sha256=meta.get("sha256"), power=POWER, floor=FLOOR, reach_m=mrep["reach_m"],
               objects=names, strengths={})
    before = {r["object"]: r for r in cn.measure(meta, geo, texdir, quiet=True, only=set(wood_names))["objects"]}
    res["before"] = {k: {q: before[k][q] for q in ("crease", "contact", "shade", "crease_meet", "contact_meet", "kind", "place", "dist_m")} for k in before}
    import shade_mask as sm                                # standing trunks: contact_number.py lists fallen wood only
    trunks = {o["object"]: sm.chosen_trunk(geo, o["object"]) for o in mrep["objects"] if o["kind"] == "trunk"}
    if trunks:
        fl0 = cn.Floor(meta, geo, texdir)
        for name, o in trunks.items():
            res["before"][name] = dict(sm.meeting_numbers(o, fl0), crease=None, contact=None, shade=None, kind="trunk", place=None, dist_m=None)
        del fl0
    floor_pics = [f for f, pinfo in mrep["pictures"].items() if pinfo["kind"] == "floor"]
    for s in strengths:
        out = dict(objects={}, checks={})

        def edit(floor, s=s, out=out):
            for f in floor_pics:
                m = mask[os.path.splitext(f)[0]]
                pic = floor.pics[f]
                old = pic.a
                new = shade_picture(old, m, s)
                changed = (old != new).reshape(pic.h * pic.w, -1).any(1)
                inside = np.zeros(pic.h * pic.w, bool)
                inside[m["idx"]] = True
                lum = lambda a: ((a.reshape(pic.h * pic.w, -1)[m["idx"]].astype(np.float64) / 255.0) ** 2.2).mean(1)
                lo, ln = lum(old), lum(new)
                for oi, name in enumerate(names):          # the factor that was really applied, strip by strip
                    sel = (m["obj"] == oi) & (m["d"] > 0)
                    row = out["objects"].setdefault(name, {})
                    for key, (a0, a1) in (("factor_crease", CREASE_M), ("factor_wide", WIDE_M)):
                        k = sel & (m["d"] > a0) & (m["d"] <= a1)
                        # dots of the strip the mask did not need to touch have factor 1; they are not in the mask, so the
                        # strip's true mean is reported by contact_number below. Here: the mean over the shaded dots.
                        row[key + "_shaded_dots"] = round(float(ln[k].sum() / max(lo[k].sum(), 1e-12)), 3) if k.any() else None
                    row["darkest_factor"] = round(float((ln[sel] / np.maximum(lo[sel], 1e-12)).min()), 3) if sel.any() else None
                ys, xs = m["idx"] // pic.w, m["idx"] % pic.w
                y0, y1, x0, x1 = int(ys.min()), int(ys.max()) + 1, int(xs.min()), int(xs.max()) + 1
                ins2 = inside.reshape(pic.h, pic.w)
                seen = np.zeros(pic.h * pic.w, bool)       # shaded dots the eye can see (not inside the wood)
                seen[m["idx"][m["d"] > 0]] = True
                seen2 = seen.reshape(pic.h, pic.w)
                step_b, step_a, vstep_b, vstep_a = 0, 0, 0, 0
                for oi in range(len(names)):               # per object, so the crop stays small
                    k = m["obj"] == oi
                    if not k.any():
                        continue
                    a0, a1, b0, b1 = int(ys[k].min()), int(ys[k].max()) + 1, int(xs[k].min()), int(xs[k].max()) + 1
                    step_b = max(step_b, biggest_step(old[a0:a1, b0:b1], ins2[a0:a1, b0:b1]))
                    step_a = max(step_a, biggest_step(new[a0:a1, b0:b1], ins2[a0:a1, b0:b1]))
                    vstep_b = max(vstep_b, biggest_step(old[a0:a1, b0:b1], seen2[a0:a1, b0:b1]))
                    vstep_a = max(vstep_a, biggest_step(new[a0:a1, b0:b1], seen2[a0:a1, b0:b1]))
                black = lambda a: int((a.reshape(pic.h * pic.w, -1).max(1) == 0).sum())
                out["checks"][f] = dict(dots=int(pic.h * pic.w), dots_in_the_mask=int(len(m["idx"])), dots_changed=int(changed.sum()),
                                        dots_changed_outside_the_mask=int((changed & ~inside).sum()),
                                        dots_brighter_than_before=int((new.astype(np.int16) > old.astype(np.int16)).sum()),
                                        biggest_step_inside_before=step_b, biggest_step_inside_after=step_a,
                                        biggest_step_seen_dots_before=vstep_b, biggest_step_seen_dots_after=vstep_a,
                                        factor_asked_lowest=round(float(light_factor(m["b"], s).min()), 3),
                                        black_dots_before=black(old), black_dots_after=black(new))
                pic.a = new
            GUARD.check()
        after = {r["object"]: r for r in cn.measure(meta, geo, texdir, quiet=True, edit=edit, only=set(wood_names))["objects"]}
        for k, r in after.items():
            out["objects"].setdefault(k, {}).update({q: r[q] for q in ("crease", "contact", "shade", "crease_meet", "contact_meet")})
        if trunks:
            fl1 = cn.Floor(meta, geo, texdir)
            edit(fl1, out=dict(objects={}, checks={}))
            for name, o in trunks.items():
                out["objects"].setdefault(name, {}).update(sm.meeting_numbers(o, fl1))
            del fl1
        res["strengths"][s] = out
        GUARD.check()
    c = mrep.get("cards")
    if c:
        res["cards"] = c
    return res


def print_numbers(res):
    print("forest %s  sha256 %s   reach %.0f cm, powers %s, floor %.2f" % (res["forest"], (res["forest_sha256"] or "")[:12], res["reach_m"] * 100, res["power"], res["floor"]))
    print("crease = drawn floor in the first 6 cm / floor 50 to 100 cm out; wide = 2 to 20 cm. 'meet' = measured from the meeting line; 'outline' = from the wood's outline seen from above (W1062's way).")
    hdr = "%-16s %-8s  %-22s %-22s  %-20s %s" % ("object", "strength", "crease meet (outline)", "wide meet (outline)", "factor in the crease", "darkest")
    print(hdr)
    f = lambda v: " - " if v is None else "%.2f" % v
    for name in res["objects"]:
        b = res["before"].get(name)
        if b:
            print("%-16s %-8s  %-22s %-22s" % (name, "before", "%s (%s)" % (f(b["crease_meet"]), f(b["crease"])), "%s (%s)" % (f(b["contact_meet"]), f(b["contact"]))))
        for s, o in res["strengths"].items():
            r = o["objects"].get(name, {})
            print("%-16s %-8s  %-22s %-22s  %-20s %s" % ("", s, "%s (%s)" % (f(r.get("crease_meet")), f(r.get("crease"))),
                                                       "%s (%s)" % (f(r.get("contact_meet")), f(r.get("contact"))), f(r.get("factor_crease_shaded_dots")), f(r.get("darkest_factor"))))
    for s, o in res["strengths"].items():
        for pic, c in o["checks"].items():
            print("%-8s %s: %d dots changed of %d in the mask; outside the mask %d; brighter %d; biggest step between seen dots %d -> %d (all shaded dots %d -> %d); black dots %d -> %d; lowest factor asked %.2f" % (
                s, pic, c["dots_changed"], c["dots_in_the_mask"], c["dots_changed_outside_the_mask"], c["dots_brighter_than_before"],
                c["biggest_step_seen_dots_before"], c["biggest_step_seen_dots_after"],
                c["biggest_step_inside_before"], c["biggest_step_inside_after"], c["black_dots_before"], c["black_dots_after"], c["factor_asked_lowest"]))


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def jpeg_info(path):
    im = Image.open(path)
    if im.format != "JPEG":
        return None
    sub = JpegImagePlugin.get_sampling(im) if im.mode != "L" else 0
    if sub not in (0, 1, 2):
        sys.exit("shade_apply: colour sampling of %s is not one this tool knows" % path)
    bw, bh = {0: (8, 8), 1: (16, 8), 2: (16, 16)}[sub]
    return dict(size=im.size, mode=im.mode, sampling=sub, block=(bw, bh), qtables=im.quantization,
                progressive=bool(im.info.get("progressive") or im.info.get("progression")))


def load_dots(path):
    if path.endswith(".npy"):
        return np.load(path)
    return np.asarray(Image.open(path))


def block_grid(changed, bw, bh):
    """True for every block that holds at least one changed dot."""
    H, W = changed.shape
    gh, gw = -(-H // bh), -(-W // bw)
    pad = np.zeros((gh * bh, gw * bw), bool)
    pad[:H, :W] = changed
    return pad.reshape(gh, bh, gw, bw).any((1, 3))


def rectangles(grid):
    """Cover the True blocks with rectangles (in blocks): runs along each row, joined downwards when equal."""
    open_, done = {}, []
    for r in range(grid.shape[0] + 1):
        runs = set()
        if r < grid.shape[0]:
            row = np.concatenate([[False], grid[r], [False]])
            edges = np.flatnonzero(row[1:] != row[:-1])
            runs = {(int(a), int(b)) for a, b in zip(edges[::2], edges[1::2])}
        for run in list(open_):
            if run not in runs:
                done.append((run[0], open_.pop(run), run[1], r))
        for run in runs:
            open_.setdefault(run, r)
    return done                                           # (col0, row0, col1, row1), end not included


def save_light_picture(old_path, new, out_path, work=None):
    """Write `new` (the whole picture as dots, H x W x 3 or H x W) so that only the shade differs from old_path.
    Returns a report dict."""
    old = np.asarray(Image.open(old_path))
    if old.shape != new.shape:
        sys.exit("shade_apply: the new dots are %s, the old picture is %s" % (new.shape, old.shape))
    changed = (old != new).reshape(old.shape[0], old.shape[1], -1).any(2)
    rep = dict(old=old_path, out=out_path, dots=int(changed.size), dots_asked_to_change=int(changed.sum()))
    if not changed.any():                                 # "off": the input, byte for byte
        shutil.copyfile(old_path, out_path)
        rep.update(kind="copy", patches=0, same_bytes=sha256(old_path) == sha256(out_path))
        return rep
    info = jpeg_info(old_path)
    if info is None:                                      # PNG: no loss, nothing else can move
        kept = None
        if Image.open(old_path).format == "PNG":
            kept = save_png_keeping_notes(old_path, new, out_path)
        else:
            Image.fromarray(new).save(out_path, format=Image.open(old_path).format)
        back = np.asarray(Image.open(out_path))
        rep.update(kind="lossless picture", patches=0, dots_moved_outside=int(((back != old).reshape(changed.shape + (-1,)).any(2) & ~changed).sum()),
                   new_dots_kept=bool((back == new).all()), bytes_old=os.path.getsize(old_path), bytes_out=os.path.getsize(out_path))
        if kept is not None:
            rep.update(colour_notes_kept_byte_for_byte=kept)
        rep.update(passed=bool(rep["dots_moved_outside"] == 0 and rep["new_dots_kept"] and kept is not False))
        return rep
    bw, bh = info["block"]
    grid = block_grid(changed, bw, bh)
    rects = rectangles(grid)
    tmp = tempfile.mkdtemp(dir=work)
    cur = os.path.join(tmp, "cur.jpg")
    shutil.copyfile(old_path, cur)
    flags = ["-copy", "all"] + (["-progressive"] if info["progressive"] else ["-optimize"])
    H, W = changed.shape
    for k, (c0, r0, c1, r1) in enumerate(rects):
        x0, y0, x1, y1 = c0 * bw, r0 * bh, min(c1 * bw, W), min(r1 * bh, H)
        patch = os.path.join(tmp, "patch.jpg")
        Image.fromarray(new[y0:y1, x0:x1]).save(patch, "JPEG", qtables=info["qtables"], subsampling=info["sampling"])
        if k == 0 and jpeg_info(patch)["qtables"] != info["qtables"]:
            sys.exit("shade_apply: the patch did not keep the old picture's quality tables")
        nxt = os.path.join(tmp, "next.jpg")
        r = subprocess.run(["jpegtran"] + flags + ["-drop", "+%d+%d" % (x0, y0), patch, "-outfile", nxt, cur], capture_output=True, text=True)
        if r.returncode or r.stderr.strip():
            sys.exit("shade_apply: jpegtran said: " + r.stderr.strip())
        os.replace(nxt, cur)
    shutil.copyfile(cur, out_path)
    shutil.rmtree(tmp)
    rep.update(kind="JPEG block patch", block=[bw, bh], patches=len(rects), blocks_patched=int(grid.sum()), blocks_total=int(grid.size),
               bytes_old=os.path.getsize(old_path), bytes_out=os.path.getsize(out_path))
    rep.update(check_saved(old_path, out_path, new, grid, (bw, bh), work))
    return rep


def png_chunks(data):
    """[(type, the chunk's whole bytes)] of a PNG file."""
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        sys.exit("shade_apply: not a PNG")
    out, p = [], 8
    while p < len(data):
        n = int.from_bytes(data[p:p + 4], "big")
        out.append((data[p + 4:p + 8], data[p:p + 12 + n]))
        p += 12 + n
    return out


def save_png_keeping_notes(old_path, new, out_path):
    """A PNG light picture carries notes that tell the game how to read its colours (sRGB, gamma, and the like).
    A plain re-save drops them. This writes the new dots and keeps every other part of the old file byte for
    byte, in its old place: only the picture data itself is new. True when the notes are the same in both files."""
    import io
    old = png_chunks(open(old_path, "rb").read())
    buf = io.BytesIO()
    Image.fromarray(new).save(buf, format="PNG")
    fresh = png_chunks(buf.getvalue())
    head = lambda ch: next(c for t, c in ch if t == b"IHDR")
    if head(old) != head(fresh):
        sys.exit("shade_apply: the new PNG's size or colour kind differs from the old one's")
    data = b"".join(c for t, c in fresh if t == b"IDAT")
    out, done = [b"\x89PNG\r\n\x1a\n"], False
    for t, c in old:
        if t == b"IDAT":
            if not done:
                out.append(data)
                done = True
        else:
            out.append(c)
    open(out_path, "wb").write(b"".join(out))
    notes = lambda ch: [c for t, c in ch if t != b"IDAT"]
    return notes(png_chunks(open(out_path, "rb").read())) == notes(old)


def apply_job(forest, maskdir, strength, out, only=None):
    """Job loop step 6 for a HELD job (after Luke's go): take the masked light pictures out of the forest file,
    shade them at one strength, save each without loss outside the shade, and check what was SAVED.
    Writes <out>/old/<picture>, <out>/new/<picture>. The repack into a forest file is a separate step."""
    import zipfile
    mask, mrep = load_mask(maskdir)
    z = zipfile.ZipFile(forest)
    arc = {os.path.splitext(os.path.basename(n))[0]: n for n in z.namelist()}
    rep = dict(forest=forest, forest_sha256=sha256(forest), strength=strength, power=POWER.get(strength), floor=FLOOR, pictures={}, replace=[])
    if mrep.get("forest_sha256") and mrep["forest_sha256"] != rep["forest_sha256"]:
        sys.exit("shade_apply: the mask was made from another forest file (%s...)" % mrep["forest_sha256"][:12])
    for d in ("old", "new"):
        os.makedirs(os.path.join(out, d), exist_ok=True)
    ok = True
    for key, m in mask.items():
        name = arc[key]
        base = os.path.basename(name)
        if only and base not in only:
            continue
        oldp, newp = os.path.join(out, "old", base), os.path.join(out, "new", base)
        open(oldp, "wb").write(z.read(name))
        old = np.asarray(Image.open(oldp))
        new = old if strength == "off" else shade_picture(old, m, strength)
        GUARD.check()
        r = save_light_picture(oldp, new, newp, out)
        H, W = old.shape[:2]
        saved = np.asarray(Image.open(newp)).astype(np.int16)
        d = (saved - old.astype(np.int16)).reshape(H, W, -1)
        moved = np.abs(d).max(2) > 0
        inm = np.zeros(H * W, bool)
        inm[m["idx"]] = True
        inm = inm.reshape(H, W)
        seen = np.zeros(H * W, bool)
        seen[m["idx"][m["d"] > 0]] = True
        seen = seen.reshape(H, W)
        err = np.abs(saved - new.astype(np.int16)).reshape(H, W, -1).max(2)
        up = d.max(2)
        black = lambda a: int((a.reshape(H * W, -1).max(1) == 0).sum())
        rows, cols = np.flatnonzero(inm.any(1)), np.flatnonzero(inm.any(0))
        box = (slice(rows[0], rows[-1] + 1), slice(cols[0], cols[-1] + 1))
        r.update(arcname=name, sha256_old=sha256(oldp), sha256_new=sha256(newp), same_bytes=sha256(oldp) == sha256(newp),
                 dots_in_the_mask=int(inm.sum()), dots_changed_in_the_mask=int((moved & inm).sum()),
                 dots_moved_outside_the_mask=int((moved & ~inm).sum()),
                 most_levels_outside_the_mask=int(np.abs(d).max(2)[~inm].max()),
                 mean_levels_of_the_dots_moved_outside=round(float(np.abs(d).max(2)[moved & ~inm].mean()), 2) if (moved & ~inm).any() else 0.0,
                 dots_brighter_than_before=int((up > 0).sum()), most_levels_brighter=int(max(up.max(), 0)),
                 dots_brighter_by_over_2_levels=int((up > 2).sum()),
                 saved_against_asked_in_the_mask_mean_levels=round(float(err[inm].mean()), 3), saved_against_asked_most_levels=int(err.max()),
                 black_dots_before=black(old), black_dots_after=black(saved),
                 biggest_step_seen_dots_before=biggest_step(old[box], seen[box]), biggest_step_seen_dots_after=biggest_step(saved[box].astype(np.uint8), seen[box]))
        if r.get("passed") is False or r["black_dots_after"] > r["black_dots_before"]:
            ok = False
        rep["pictures"][base] = r
        if not r["same_bytes"]:
            rep["replace"].append("%s=%s" % (name, newp))
    rep["passed"] = ok
    return rep


def check_saved(old_path, out_path, new, grid, block, work=None):
    """Count every dot that moved, and where. The pass: no dot moved beyond one ring of blocks round a patched block."""
    bw, bh = block
    old = np.asarray(Image.open(old_path)).astype(np.int16)
    out = np.asarray(Image.open(out_path)).astype(np.int16)
    H, W = old.shape[:2]
    diff = np.abs(out - old).reshape(H, W, -1).max(2)
    up = lambda g: np.repeat(np.repeat(g, bh, 0), bw, 1)[:H, :W]
    ring = grid.copy()
    for _ in range(RING):
        p = np.pad(ring, 1)
        ring = np.maximum.reduce([p[a:a + ring.shape[0], b:b + ring.shape[1]] for a in range(3) for b in range(3)])
    inside, near = up(grid), up(ring) & ~up(grid)
    beyond = ~up(ring)
    err = np.abs(out - new.astype(np.int16)).reshape(H, W, -1).max(2)
    rep = dict(dots_moved_inside_patches=int((diff[inside] > 0).sum()),
               dots_moved_in_the_one_ring=int((diff[near] > 0).sum()), most_levels_in_the_ring=int(diff[near].max()) if near.any() else 0,
               dots_moved_beyond_the_ring=int((diff[beyond] > 0).sum()), most_levels_beyond_the_ring=int(diff[beyond].max()) if beyond.any() else 0,
               asked_vs_saved_inside_mean_levels=round(float(err[inside].mean()), 3), asked_vs_saved_inside_most_levels=int(err[inside].max()))
    # stronger than dots: outside the patches' bounding box the STORED numbers are the same. jpegtran cuts the same
    # region out of both files without decoding; equal bytes = equal stored numbers.
    rows, cols = np.flatnonzero(ring.any(1)), np.flatnonzero(ring.any(0))
    y0, y1, x0, x1 = rows[0] * bh, min((rows[-1] + 1) * bh, H), cols[0] * bw, min((cols[-1] + 1) * bw, W)
    same, parts = True, 0
    tmp = tempfile.mkdtemp(dir=work)
    for (cx, cy, cw, ch) in ((0, 0, W, y0), (0, y1, W, H - y1), (0, y0, x0, y1 - y0), (x1, y0, W - x1, y1 - y0)):
        if cw <= 0 or ch <= 0:
            continue
        cut = []
        for src in (old_path, out_path):
            o = os.path.join(tmp, "cut%d.jpg" % len(cut))
            subprocess.run(["jpegtran", "-copy", "none", "-optimize", "-crop", "%dx%d+%d+%d" % (cw, ch, cx, cy), "-outfile", o, src], check=True)
            cut.append(sha256(o))
        same &= cut[0] == cut[1]
        parts += 1
    shutil.rmtree(tmp)
    rep.update(stored_numbers_same_outside_patch_box=bool(same), regions_compared=parts,
               passed=bool(rep["dots_moved_beyond_the_ring"] == 0 and same))
    return rep


def prove(jpeg, work):
    """The scratch proof: a made-up slanted stripe of shade on a scratch copy."""
    os.makedirs(work, exist_ok=True)
    src = os.path.join(work, "scratch-copy-" + os.path.basename(jpeg))
    shutil.copyfile(jpeg, src)
    old = np.asarray(Image.open(src))
    H, W = old.shape[:2]
    cx, cy, half_len, half_w = W // 2, H // 2, 300.0, 20.0        # a stripe 600 x 40 dots, slanted 30 degrees, soft edge
    ys, xs = slice(max(cy - 200, 0), min(cy + 200, H)), slice(max(cx - 300, 0), min(cx + 300, W))   # only this part is worked on
    yy, xx = np.mgrid[ys, xs]
    ca, sa = np.cos(np.radians(30)), np.sin(np.radians(30))
    along, across = (xx - cx) * ca + (yy - cy) * sa, -(xx - cx) * sa + (yy - cy) * ca
    d = np.hypot(np.maximum(np.abs(along) - half_len, 0), np.maximum(np.abs(across) - half_w, 0))
    f = (1.0 - (1.0 - 0.72) * np.clip(1.0 - d / 12.0, 0, 1)) ** (1 / 2.2)    # drawn light x 0.72 in the stripe
    new = old.copy()
    new[ys, xs] = np.clip(np.round(old[ys, xs] * (f[..., None] if old.ndim == 3 else f)), 0, 255).astype(np.uint8)
    GUARD.check()
    out = os.path.join(work, "patched-" + os.path.basename(jpeg))
    rep = save_light_picture(src, new, out, work)
    # "off" gives the input back byte for byte
    off = os.path.join(work, "off-" + os.path.basename(jpeg))
    rep_off = save_light_picture(src, old, off, work)
    rep["off_is_the_input_byte_for_byte"] = bool(rep_off["same_bytes"])
    # for comparison: what a plain whole-picture re-save at top quality does to dots outside the stripe
    plain = os.path.join(work, "plain-resave.jpg")
    Image.fromarray(new).save(plain, "JPEG", quality=100, subsampling=0)
    pd = np.abs(np.asarray(Image.open(plain)).astype(np.int16) - old.astype(np.int16)).reshape(H, W, -1).max(2)
    outside = (old == new).reshape(H, W, -1).all(2)
    rep["plain_resave_dots_moved_outside_the_shade"] = int((pd[outside] > 0).sum())
    rep["plain_resave_share_moved_outside_the_shade"] = round(float((pd[outside] > 0).mean()), 4)
    rep["plain_resave_most_levels"] = int(pd[outside].max())
    rep["input_sha256"], rep["scratch_copy_same_as_input"] = sha256(jpeg), sha256(jpeg) == sha256(src)
    return rep


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mode", choices=("numbers", "save", "prove", "apply"))
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--strength", nargs="*", default=list(STRENGTHS))
    ap.add_argument("--json")
    ap.add_argument("--only", nargs="*", help="apply: only these pictures (file names)")
    a = ap.parse_args()
    GUARD.start()
    if a.mode == "numbers":
        if len(a.paths) != 2:
            ap.error("numbers <forest_dump folder> <mask folder>")
        res = numbers(a.paths[0], a.paths[1], a.strength)
        print_numbers(res)
        print(GUARD.report())
        if a.json:
            json.dump(res, open(a.json, "w"), indent=1)
        return
    if a.mode == "apply":
        if len(a.paths) != 4:
            ap.error("apply <forest file .usdz> <mask folder> <off|soft|medium|strong> <out folder>")
        rep = apply_job(a.paths[0], a.paths[1], a.paths[2], a.paths[3], a.only)
        print(GUARD.report())
        for base, r in rep["pictures"].items():
            print("== %s (%s)" % (base, r["kind"]))
            for k, v in r.items():
                if k not in ("old", "out", "kind"):
                    print("  %-46s %s" % (k, v))
        print("repack with: " + (" ".join(rep["replace"]) or "(nothing to replace: every picture is the input byte for byte)"))
        if a.json:
            json.dump(rep, open(a.json, "w"), indent=1)
        print("SAVE PASS" if rep["passed"] else "SAVE FAIL")
        sys.exit(0 if rep["passed"] else 1)
    if a.mode == "save":
        if len(a.paths) != 3:
            ap.error("save <old picture> <new dots> <out picture>")
        rep = save_light_picture(a.paths[0], load_dots(a.paths[1]), a.paths[2])
    else:
        if len(a.paths) != 2:
            ap.error("prove <a JPEG light picture> <scratch folder>")
        rep = prove(a.paths[0], a.paths[1])
    print(GUARD.report())
    for k, v in rep.items():
        print("%-46s %s" % (k, v))
    if a.json:
        json.dump(rep, open(a.json, "w"), indent=1)
    if rep.get("passed") is False or rep.get("off_is_the_input_byte_for_byte") is False:
        print("SAVE PROOF FAIL")
        sys.exit(1)
    if a.mode == "prove":
        print("SAVE PROOF PASS")


if __name__ == "__main__":
    main()
