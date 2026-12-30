"""Sample an sRGB hex range from a box in a reference photo (macOS sips + stdlib; no image library).

Usage: python3 -I sample_hex.py <photo> <x0> <y0> <x1> <y1>
The box is in fractions of width/height (0..1, from the top-left), e.g. 0.30 0.20 0.70 0.45 for a cap.
Look at the photo first and put the box wholly on the part (no background, no glare spot).
Prints the dark (15th percentile by brightness), median and light (85th) pixels as #RRGGBB.
Put the dark and light hexes in colours[].hex_range and the photo id in hex_from.
Camera white balance shifts colour: prefer 2+ photos and say which in the profile.
"""
import os
import struct
import subprocess
import sys
import tempfile


def read_bmp(path):
    b = open(path, "rb").read()
    off = struct.unpack_from("<I", b, 10)[0]
    w, h = struct.unpack_from("<ii", b, 18)
    bpp, comp = struct.unpack_from("<HI", b, 28)
    if bpp not in (24, 32) or comp not in (0, 3):
        sys.exit(f"unsupported BMP ({bpp} bit, compression {comp})")
    masks = (0x00FF0000, 0x0000FF00, 0x000000FF)
    if comp == 3:
        masks = struct.unpack_from("<III", b, 54)
    shifts = [(m & -m).bit_length() - 1 for m in masks]
    step = bpp // 8
    row = (w * step + 3) & ~3
    top_down = h < 0
    h = abs(h)

    def px(x, y):
        yy = y if top_down else h - 1 - y
        i = off + yy * row + x * step
        if bpp == 24:
            bl, g, r = b[i], b[i + 1], b[i + 2]
            return r, g, bl
        v = struct.unpack_from("<I", b, i)[0]
        return tuple((v & m) >> s for m, s in zip(masks, shifts))

    return w, h, px


def main():
    if len(sys.argv) != 6:
        sys.exit(__doc__)
    photo = sys.argv[1]
    x0, y0, x1, y1 = map(float, sys.argv[2:])
    if not (0 <= x0 < x1 <= 1 and 0 <= y0 < y1 <= 1):
        sys.exit("box must be 0 <= x0 < x1 <= 1 and 0 <= y0 < y1 <= 1")
    with tempfile.TemporaryDirectory() as tmp:
        bmp = os.path.join(tmp, "p.bmp")
        r = subprocess.run(["sips", "-s", "format", "bmp", photo, "--out", bmp], capture_output=True, text=True)
        if r.returncode or not os.path.isfile(bmp):
            sys.exit(f"sips could not convert {photo}: {r.stderr.strip()}")
        w, h, px = read_bmp(bmp)
        xa, xb, ya, yb = int(x0 * w), max(int(x1 * w), int(x0 * w) + 1), int(y0 * h), max(int(y1 * h), int(y0 * h) + 1)
        stride = max(1, int(((xb - xa) * (yb - ya) / 40000) ** 0.5))
        pts = [px(x, y) for y in range(ya, yb, stride) for x in range(xa, xb, stride)]
    pts.sort(key=lambda c: 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2])
    hexs = {k: "#%02X%02X%02X" % pts[int(q * (len(pts) - 1))] for k, q in (("dark", 0.15), ("median", 0.5), ("light", 0.85))}
    print(f"{os.path.basename(photo)} {w}x{h} box {x0:g},{y0:g}-{x1:g},{y1:g} ({len(pts)} px)")
    for k, v in hexs.items():
        print(f"{k:6} {v}")


if __name__ == "__main__":
    main()
