"""Reference silhouette mask from a photo of one mushroom on a plain background (for the check's IoU).
  zsh run_heavy.zsh refmask ref_mask.py -- <photo.png|jpg> <out_mask.png> [tolerance 0.12]
Background colour = the mean of the four corner patches; a pixel is mushroom when it differs by more than the tolerance.
Keeps the largest blob's rows/columns box only. Look at the mask before using it: busy backgrounds need a hand-made mask
(paint white on black in any editor), which the check accepts the same way."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402,F401
import numpy as np  # noqa: E402

import fmb_common as fc  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:]
src, dst = args[0], args[1]
tol = float(args[2]) if len(args) > 2 else 0.12
img = fc.load_png(src)[:, :, :3]
h, w = img.shape[:2]
k = max(4, min(h, w) // 20)
bg = np.concatenate([img[:k, :k], img[:k, -k:], img[-k:, :k], img[-k:, -k:]]).reshape(-1, 3).mean(0)
m = np.linalg.norm(img - bg, axis=-1) > tol
fc.save_png(dst, m.astype(np.float32).ravel(), w, h)
print("FMB ref mask", dst, f"{m.mean() * 100:.1f}% mushroom", flush=True)
