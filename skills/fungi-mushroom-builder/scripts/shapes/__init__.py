"""One body-shape generator per module. Each exposes NAME, PROVEN, DEFAULTS and build(params, seed) -> shape dict:
prof [(r, z, part)] (part 0 stem, 1 underside, 2 cap top, 3 foot), segs, warp(X, Y, Z, th, r, z) or None,
theta None (full turn) or (a, b) (open sheet), under_kind, n, fork, gill_start_t, cap_d_units.
Units: model units (M1 is about 1 unit tall); the plan's cm_per_unit turns them into centimetres.
PROVEN means: rebuilt a real species that passed both critics. Only funnel is proven (it rebuilds M1)."""
import importlib

SHAPES = ["funnel", "gilled", "inkcap", "bolete", "tooth_pored", "oyster_fan", "shelf", "odd_form"]


def get(name):
    if name not in SHAPES:
        raise SystemExit(f"unknown body shape {name!r}. Known: {SHAPES} (odd forms: dung cannon, bird's nest, truffle "
                         f"use odd_form)")
    return importlib.import_module(f"shapes.{name}")
