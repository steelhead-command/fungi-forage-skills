"""Kit asset: young Norway spruce (Picea abies). species.py tell (Content/trees.json): conic, upper branches level and
lower ones drooping, branchlets hanging; orange-brown finely flaking bark. Drawn here [p all]: a straight stem to a
leader, branch whorls every 0.25-0.5 m (4-6 limbs) plus small internodal shoots, limbs level near the top and
drooping lower down with upturned tips, the lowest whorl long enough that its skirt rests on the moss; side shoots
in a flat comb, every shoot clothed in dense dark needle shoots (bottlebrush prototypes), so the tree has real
volume. Variants: A 4.2 m full cone, B 3.0 m, C 5.0 m narrower and a little lop-sided, D (r1) 3.6 m sparse
shade-suppressed. LOD 0 hero, 1 mid, 2 far.
r1 (blind judge pass 7, 6/10): mid-green needles #3F6B3A-#4E7A43 with light new tips #7FA55A, subsurface, low
specular; thin reddish-brown scaly bark (kit_common.spruce_bark_kit); branches curve up toward the tips with clear
whorl gaps on the leader, side twigs hang only on older lower limbs, bottom tier ~25 % shorter; bottlebrush shoots
needled all round; a visible leader with buds; dead lower twigs and brown needles near the base; denser shoots [p all].
r2 (blind judge pass 7 again 6/10: "dense Christmas-tree fir / plastic"): whorls 30-60 cm apart with clear gaps, no
internodal shoots, ~40 % less foliage, side shoots hang as combs below the lower and mid limbs; matte needles
(rough 0.75, spec 0.05), mid green with yellow-green fresh tips and tree-to-tree shift; dead lower limbs grey-brown bare
twigs with few needles; grey-brown stem; upper limbs rise with upturned tips, the lowest sweep down then turn up;
single vertical leader; variants differ in height and density, not shape [p all]."""
import math
import random

import numpy as np

import kit_common as kc

VARIANTS = {
    "A": dict(seed=81, H=4.2, r0=0.07, Rk=0.36, whorl=(0.34, 0.52), lop=0.0, dens=0.62),
    "B": dict(seed=93, H=3.0, r0=0.055, Rk=0.38, whorl=(0.30, 0.45), lop=0.0, dens=0.7),
    "C": dict(seed=97, H=5.0, r0=0.085, Rk=0.34, whorl=(0.38, 0.6), lop=0.05, dens=0.55),
    "D": dict(seed=71, H=3.6, r0=0.05, Rk=0.30, whorl=(0.42, 0.62), lop=0.05, nb=(3, 5), dens=0.4, dead=0.45),
}
LOD = {0: dict(tsegs=10, lsides=5, k=1.0, step=0.032), 1: dict(tsegs=8, lsides=4, k=1.3, step=0.05),
       2: dict(tsegs=6, lsides=3, k=1.9, step=0.12)}
MATS = {}


def shoot_proto(seed, quality, dead=False):
    """A spruce shoot (+X) 10-16 cm: needles 1.3-2 cm all round but more on the upper side and swept forward, on a
    brown twig; quality 1 half the needles, 2 a few broad cards [p]."""
    def make(coll):
        r = random.Random(seed)
        A = kc.Acc()
        L = r.uniform(0.10, 0.16)
        pts = [np.array([L * u, 0, 0.0]) for u in np.linspace(0, 1, 4)]
        V, F = kc.tube(pts, np.linspace(0.0025, 0.0012, 4), 4)
        A.add(V, F, 1, tip=np.zeros(len(V)))
        n = {0: 150, 1: 80, 2: 22}[quality]
        w = {0: 0.0019, 1: 0.0026, 2: 0.008}[quality]
        for k in range(n):
            u = (k + 0.5) / n
            a = k * 2.39996 + r.uniform(-0.3, 0.3)
            base = np.array([L * u, 0, 0])
            ang = math.radians(r.uniform(48, 78))   # r1 bottlebrush all round
            nl = r.uniform(0.016, 0.024) * (1.3 if quality == 2 else 1.0)
            d = kc.nrm(np.array([math.cos(ang), math.sin(ang) * math.cos(a), math.sin(ang) * math.sin(a) + 0.05]))
            side = np.cross(d, [1, 0, 0])
            side = side / (np.linalg.norm(side) + 1e-9) * w
            p1 = base + d * nl * 0.6
            p2 = base + d * nl
            Vn = np.array([base - side, base + side, p1 + side, p1 - side, p2 + side * 0.2, p2 - side * 0.2])
            A.add(Vn, np.array([[0, 1, 2, 3], [3, 2, 4, 5]]), 0, tip=np.array([0, 0, 0.6, 0.6, 1.0, 1.0]))
        return A.build(f"spruce_shoot_{seed}_{quality}{'_dead' if dead else ''}", coll,
                       [MATS["dead_needle" if dead else "needle"], MATS["twig"]])
    return make


def materials(barks, gaps=None):
    MATS.update(
        needle=kc.foliage_mat("spruce_needle", "#4A7640", "#5E8A4A", tip="#A2BE62", trans=0.3, rough=0.75, sss=0.12,
                              gaps=gaps, spec=0.05, shade_k=0.5, inner="#1C3020", tv_col="#6E7E3E", tv_k=0.4),
        dead_needle=kc.foliage_mat("spruce_dead", "#6A6052", "#837768", tip="#8E8070", trans=0.1, rough=0.85, spec=0.05,
                                   shade_k=0.3),
        twig=kc.wood_mat("spruce_twig", "#4A3424", "#62452E", rough=0.8),
        deadwood=kc.wood_mat("spruce_deadwood", "#66605A", "#857E76", rough=0.9),
        bud=kc.wood_mat("spruce_bud", "#7A4E2E", "#9A6438", rough=0.6),
        bark=barks["spruce"],
        limb=kc.wood_mat("spruce_limb", "#5A4030", "#6E5040", rough=0.85),
    )
    return MATS


def protos(quality):
    return dict(shoot=kc.source(f"src_spruce_shoot_q{quality}", [shoot_proto(300 + i, quality) for i in range(4)]),
                dead=kc.source(f"src_spruce_dead_q{quality}", [shoot_proto(340 + i, quality, True) for i in range(2)]))


def build(name, var="A", lod=0, x0=0.0, y0=0.0, z0=0.0, crown_mode="full", z_frame_top=None):
    v = VARIANTS[var]
    q = LOD[lod]
    rng = random.Random(v["seed"])
    T = kc.Tree(name, lod)
    H, r0 = v["H"], v["r0"]
    tid = rng.random()
    T.tv = tid
    axis, rad = kc.trunk(T, "bark", x0, y0, z0, r0, H, rng, q["tsegs"], tid, lean_deg=(0, 1.5), flare=0.25, taper=0.95,
                         zs=np.concatenate([np.linspace(-0.15, 0.4, 4), np.linspace(0.6, H, 12)]), top_r=0.004)
    rk = random.Random(v["seed"] * 3 + lod)
    lop_a = rng.uniform(0, 6.28)
    branches = []                                      # (P, R, inner)
    z = rng.uniform(0.08, 0.16)
    wi = 0
    while z < H - 0.18:
        u = z / H                                      # 0 base .. 1 top
        nb = rng.randint(*v.get("nb", (4, 6)))
        deadw = z < H * 0.22                           # the lowest whorls: some limbs dead / browning [p]
        a0 = rng.uniform(0, 6.28)
        for k in range(nb):
            a = a0 + 2 * math.pi * k / nb + rng.uniform(-0.35, 0.35)
            if v["lop"] and rng.random() < v["lop"]:
                a = lop_a + rng.uniform(-0.9, 0.9)
            L = (H - z) * v["Rk"] * rng.uniform(0.85, 1.12) * (0.75 if u < 0.12 else 1.0) / (0.9 + 0.1 * u)
            L = max(L, 0.12)
            # r2: upper limbs rise 15-30 deg; the lowest start down (-18 deg) and turn up at the tips [p]
            elev = math.radians(rng.uniform(-3, 5) + 26 * u - 16 * max(0.0, 1 - u / 0.3))
            d0 = np.array([math.cos(a) * math.cos(elev), math.sin(a) * math.cos(elev), math.sin(elev)])
            droop = 0.08 * max(0.0, 1 - u / 0.35) ** 1.5

            def bend(uu, droop=droop):                  # sags a little low down, every tip curves up
                return -droop * (1 - uu) + 0.22 * uu ** 1.5
            P = kc.grow(axis(z) + d0 * rad(z) * 0.6, d0, L, 6, rng, bend, wobble=0.05)
            P[:, 2] = np.maximum(P[:, 2], z0 + 0.02 + 0.03 * np.arange(len(P)) / len(P))   # skirt rests on the moss
            R = np.geomspace(max(rad(z) * 0.35, 0.006), 0.003, len(P))
            dead = deadw and rng.random() < v.get("dead", 0.3)
            T.add_tube("deadwood" if dead else "limb", P, R, q["lsides"])
            branches.append((P, R, 0.25, dead))
            # flat comb of side shoots, both sides, hanging a little [p]
            S = kc.arc(P)
            ns = int(S[-1] / (0.16 if dead else 0.09))   # r2: 0.06 -> 0.09 (airier); dead limbs sparse
            for j in range(ns):
                s = S[-1] * (0.12 + 0.85 * j / max(ns, 1))
                p, t, r = kc.at(P, R, s, S)
                sd = kc.rot_about(kc.nrm(np.cross(t, [0, 0, 1])) * (1 if j % 2 else -1), t, rng.uniform(-0.7, 0.7))
                L2 = (S[-1] - s) * rng.uniform(0.35, 0.55) + 0.06
                L2 = min(L2, 0.55)
                hang = u < 0.6                          # r2: combs hang below lower and mid limbs
                dz = rng.uniform(-0.45, -0.2) if hang else rng.uniform(0.0, 0.2)
                d2 = kc.nrm(t * 0.55 + sd * 0.8 + np.array([0, 0, dz]))
                P2 = kc.grow(p, d2, L2, 3, rng, (lambda uu: -0.12 * uu) if hang else (lambda uu: 0.08 * uu), wobble=0.08)
                if lod == 0 or dead:
                    T.add_tube("deadwood" if dead else "limb", P2, np.geomspace(0.004, 0.0018, len(P2)), 3)
                branches.append((P2, np.geomspace(0.004, 0.0018, len(P2)), 0.0, dead))
        # a few small internodal shoots between whorls [p]
        zn = z + rng.uniform(0.08, 0.2)
        for k in range(rng.randint(1, 3)):
            if True:                                   # r2: no internodal shoots (clear gaps between tiers)
                break
            a = rng.uniform(0, 6.28)
            d0 = np.array([math.cos(a), math.sin(a), 0.1])
            P = kc.grow(axis(zn) + d0 * rad(zn) * 0.6, d0, (H - zn) * 0.18 + 0.08, 3, rng, lambda uu: -0.05, wobble=0.08)
            branches.append((P, np.geomspace(0.004, 0.002, len(P)), 0.4, False))
        z += rng.uniform(*v["whorl"]) * (1.0 - 0.3 * u)
        wi += 1
    # the leader and the top whorl: shoots pointing up [p]
    # r1: a visible leader (last year's shoot) with a bud cluster on top and buds on the top whorl [p]
    lead = np.array([axis(H - 0.35 + 0.45 * t_) for t_ in np.linspace(0, 1, 5)])
    T.add_tube("limb", lead, np.geomspace(0.008, 0.003, 5), 5)
    branches.append((lead[:3], np.full(3, 0.004), 0.0, False))
    if lod < 2:
        tipz = lead[-1]
        for k in range(5):
            d = np.array([0, 0, 1.0]) if k == 0 else kc.nrm(np.array([math.cos(k * 1.57), math.sin(k * 1.57), 1.2]))
            T.add_tube("bud", [tipz, tipz + d * 0.012, tipz + d * 0.022], np.array([0.0035, 0.004, 0.0008]), 5)
    cxy = np.array([x0, y0])
    sk = v.get("dens", 1.0)
    for P, R, inner, dead in branches:
        S = kc.arc(P)
        n = max(1, int(S[-1] / q["step"] * (0.06 if dead else sk)))   # r2 dead 0.35 -> 0.06
        for k in range(n + 1):
            s = S[-1] * min(1.0, (k + rk.random() * 0.5) / n)
            p, t, _ = kc.at(P, R, s, S)
            sd = kc.rot_about(kc.perp(t), t, rk.uniform(0, 6.28))
            d = kc.nrm(t * 0.8 + sd * 0.45 + np.array([0, 0, rk.uniform(-0.15, 0.2)]))
            dist = np.hypot(*(p[:2] - cxy))
            hz = (p[2] - z0) / H
            shade = float(np.clip(inner + 0.6 * (1 - dist / max(0.2, (1 - hz) * H * v["Rk"])) + rk.uniform(-0.1, 0.1), 0, 1))
            T.leaf("dead" if dead else "shoot", p, d, rk.uniform(1.2, 1.6) * q["k"], rk.randrange(4), shade, roll=rk.uniform(0, 6.28))
    kc.apply_crown_mode(T, crown_mode, z_frame_top, v["seed"])
    return T


PREVIEW = dict(
    hero=[("A", -2.6, 0.0), ("B", 0.9, 0.8), ("C", 4.4, -0.3), ("D", -6.2, 3.2)],
    back=[("A", 1, -6, 9), ("D", 1, 6, 11), ("C", 1, -1, 15), ("B", 2, -11, 20), ("A", 2, 3, 24), ("C", 2, 11, 18),
          ("A", 2, -5, 30), ("B", 2, 8, 32), ("C", 2, -16, 28), ("A", 2, 16, 27)]
         + [("ABCD"[i % 4], 2, -30 + 4 * i + 2 * ((i * 7) % 3), 36 + 5 * ((i * 5) % 3)) for i in range(16)],
    game=dict(loc=(0.6, -9.5, 1.6), target=(0.6, 0.0, 1.9), lens=26.0, size=(1600, 1200)),
    close=dict(loc=(-0.4, -2.8, 1.3), target=(-2.4, 0.0, 1.2), lens=24.0, size=(900, 1200)),
    fog=0.006, far=0.01,
)
