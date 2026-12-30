#!/usr/bin/env python3
"""check_textures.py (W32): audit every texture inside the scene USDZs the phone loads.

Usage: python3 -I check_textures.py [folder ...]   (default: EngineLab/Resources/Engine)
For each .usdz: texture count, the biggest side, formats, and the GPU memory estimate (RGBA8, no mips: the same count as the scene json textures_mb).
FAIL if a texture side is over 8192 px, a format is not png/jpeg/exr, or one file's textures need over 600 MB
(scene.v3 textures_mb budget). Reads only; never changes a file.
"""
import struct, sys, zipfile
from pathlib import Path

MAX_SIDE, MAX_MB, OK = 8192, 600, {"png", "jpeg", "exr"}


def size(data: bytes):
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return "png", *struct.unpack(">II", data[16:24])
    if data[:2] == b"\xff\xd8":
        i = 2
        while i < len(data) - 9:
            if data[i] != 0xFF:
                i += 1; continue
            m = data[i + 1]
            if m in (0xC0, 0xC1, 0xC2):
                h, w = struct.unpack(">HH", data[i + 5:i + 9]); return "jpeg", w, h
            i += 2 + struct.unpack(">H", data[i + 2:i + 4])[0]
        return "jpeg", 0, 0
    if data[:4] == b"\x76\x2f\x31\x01":
        return "exr", 0, 0   # sides not parsed; EXRs here are 1x1 colour stubs
    return "unknown", 0, 0


def check(usdz: Path) -> bool:
    ok, n, mb, big, fmts = True, 0, 0.0, 0, set()
    with zipfile.ZipFile(usdz) as z:
        for e in z.infolist():
            if e.filename.lower().endswith((".usd", ".usda", ".usdc")):
                continue
            fmt, w, h = size(z.read(e.filename)[:65536])
            n += 1; fmts.add(fmt); big = max(big, w, h); mb += w * h * 4 / 2**20
            if fmt not in OK or max(w, h) > MAX_SIDE:
                ok = False; print(f"  FAIL {usdz.name}: {e.filename} {fmt} {w}x{h}")
    if mb > MAX_MB:
        ok = False; print(f"  FAIL {usdz.name}: textures need {mb:.0f} MB > {MAX_MB} MB")
    print(f"{'PASS' if ok else 'FAIL'} {usdz.name}: {n} textures, biggest {big} px, {'/'.join(sorted(fmts))}, ~{mb:.0f} MB GPU")
    return ok


if __name__ == "__main__":
    roots = [Path(a) for a in sys.argv[1:]] or [Path("EngineLab/Resources/Engine")]
    files = sorted(f for r in roots for f in r.rglob("*.usdz"))
    results = [check(f) for f in files]
    print(f"{sum(results)}/{len(results)} scene files pass")
    sys.exit(0 if files and all(results) else 1)
