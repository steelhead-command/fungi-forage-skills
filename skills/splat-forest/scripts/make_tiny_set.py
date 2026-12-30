#!/usr/bin/env python3
"""Tiny synthetic NeRF-format set for a Brush smoke test: 3 coloured spheres on a checker ground,
ray-cast with numpy. Usage: make_tiny_set.py <out_dir> [views] [px]"""
import json, math, os, sys
import numpy as np
from PIL import Image

out = sys.argv[1]; n = int(sys.argv[2]) if len(sys.argv) > 2 else 60; px = int(sys.argv[3]) if len(sys.argv) > 3 else 256
os.makedirs(os.path.join(out, "images"), exist_ok=True)
fov = math.radians(50); f = 0.5 * px / math.tan(fov / 2)
spheres = [((0, 0.5, 0), 0.5, (0.8, 0.3, 0.2)), ((1.1, 0.35, 0.4), 0.35, (0.2, 0.6, 0.3)), ((-0.9, 0.3, -0.5), 0.3, (0.3, 0.4, 0.8))]
light = np.array([0.4, 1.0, 0.3]); light /= np.linalg.norm(light)

def look_at(eye, tgt):
    fwd = tgt - eye; fwd /= np.linalg.norm(fwd)
    right = np.cross(fwd, [0, 1, 0]); right /= np.linalg.norm(right)
    up = np.cross(right, fwd)
    m = np.eye(4); m[:3, 0] = right; m[:3, 1] = up; m[:3, 2] = -fwd; m[:3, 3] = eye  # OpenGL: camera looks down -z
    return m

frames = []
j, i = np.meshgrid(np.arange(px), np.arange(px))
for k in range(n):
    a = 2 * math.pi * k / n; h = 1.0 + 0.8 * math.sin(3 * a)
    m = look_at(np.array([3.2 * math.cos(a), h, 3.2 * math.sin(a)]), np.array([0, 0.3, 0.0]))
    d = np.stack([(j - px / 2 + 0.5) / f, -(i - px / 2 + 0.5) / f, -np.ones_like(i, float)], -1)
    d = d @ m[:3, :3].T; d /= np.linalg.norm(d, axis=-1, keepdims=True)
    o = m[:3, 3]
    tbest = np.full(d.shape[:2], np.inf); col = np.tile(np.array([0.75, 0.85, 0.95]), (px, px, 1))  # sky
    tg = np.where(d[..., 1] < -1e-6, -o[1] / d[..., 1], np.inf)
    hit = tg < tbest
    p = o + d * tg[..., None]
    chk = ((np.floor(p[..., 0] * 2) + np.floor(p[..., 2] * 2)) % 2)[..., None]
    gcol = np.where(chk > 0, [0.45, 0.35, 0.25], [0.6, 0.5, 0.35]) * (0.5 + 0.5 * light[1])
    col = np.where(hit[..., None], gcol, col); tbest = np.where(hit, tg, tbest)
    for c, r, sc in spheres:
        oc = o - np.array(c); b = (d * oc).sum(-1); disc = b * b - (oc @ oc - r * r)
        t = np.where(disc > 0, -b - np.sqrt(np.maximum(disc, 0)), np.inf)
        hit = (t > 0) & (t < tbest)
        nrm = (o + d * t[..., None] - np.array(c)) / r
        shade = np.clip((nrm * light).sum(-1), 0, 1)[..., None] * 0.8 + 0.2
        col = np.where(hit[..., None], np.array(sc) * shade, col); tbest = np.where(hit, t, tbest)
    col = col + np.random.default_rng(k).normal(0, 0.015, col.shape)  # Brush 0.3.0 cannot read a PNG under 16 KB
    name = f"images/{k:04d}.png"
    Image.fromarray((np.clip(col, 0, 1) * 255).astype(np.uint8)).save(os.path.join(out, name))
    frames.append({"file_path": name, "transform_matrix": m.tolist()})
json.dump({"camera_angle_x": fov, "frames": frames}, open(os.path.join(out, "transforms_train.json"), "w"), indent=1)
json.dump({"camera_angle_x": fov, "frames": frames[::10]}, open(os.path.join(out, "transforms_test.json"), "w"), indent=1)
print(f"wrote {n} views at {px}px to {out}")
