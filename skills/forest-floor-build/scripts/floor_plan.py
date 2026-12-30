#!/usr/bin/env python3
"""Make the plan file of one round floor from a forest's facts card alone. Nothing is built or drawn here.

  floor_plan.py CARD.json [--out PLAN.json] [--looks FILE] [--share N] [--far M] [--shade M] [--radius M]

It strews every kind that is laid by chance over the floor. Then it looks at it: standing, zoomed, in close looks, turned about, and in glides.
For each look it counts what the phone would draw, by the rule of PLAN-W1269, part 2.3.
Trees, logs and the gaps at spots are not in this count. On the true map of logs of old growth, with the uneven laying rules, the usual look
was 3 % lighter, and 1 look of 35,520 went over the limit instead of none (26 Dec 2026).

It fits when in every ordinary look the usual count is under the limit, at most 1 look in 100 goes over it, and the draw calls stay under their stop.
One look is not ordinary: a close look, pinched in, held level and turned round ("the corner"). There the game's own limit takes pieces away.
It is counted and printed, but it does not decide.

Exit 0 = it fits. 1 = too much, use the cut list. 2 = a fact is missing, so nothing is planned. 3 = the card cannot be read.
4 = it fits, but the limit is borrowed from another forest: this shows the size of the job, it is no pass.
--share N   N of every 100 solid pieces, each kind alike (needle clumps keep their amount). Cut 3 is --share 75
--far M     far pieces only to M metres. Cut 1 is --far 4.5
--shade M   soft shade only within M metres. Cut 2 is --shade 2
--radius M  9 = the whole floor round one standing place. Without it: the first patch, 5 m
--looks F   writes every look that `place room` and test 7 must go through: eye, turn, tilt, zoom and the points of a glide. All goals are made up.
            No real spot is in it. Metres from the standing place, heights from the floor
"""
import json, math, random, sys

# The method, the same in every forest. Numbers from PLAN-W1269.md, the part in brackets.
RADIUS, THIN_EDGE = 5.0, 1.0                     # the floor in metres and its thinning edge (2.1). At 9 m the edge is 0.7 (part 9)
NEAR, MIDDLE, FAR = 1.2, 3.5, 6.0                # rings by seen distance: metres x tan(zoom / 2) / tan(30 degrees) (2.3)
NOW_NEAR, NOW_MIDDLE, NOW_ANY = 1.8, 5.0, 7.0    # the same by the eye as it is now: they keep a glide light (2.3)
GOAL_OPENS = 4                                   # the goal's rings are open after a quarter of the glide (2.3)
CLOSE_REACH, CLOSE_FADE = 1.2, 0.15              # thin twigs and needle clumps: near shape only (2.3)
REACH_CUT = 0.7                                  # reach is cut by 0 to this, by chance, so no line shows (2.3)
FOCUS = 2270                                     # dots across 1 m at 1 m distance, zoom 60, 2622 dots high
WIDE, HIGH = 1206, 2622                          # the phone's picture, dots
MARGIN = 6.0                                     # degrees kept outside the picture, x the zoom number (2.3)
CLOSE_BACK, CLOSE_DOWN, AIM = 0.45, 40.0, 0.045  # a close look: metres from what it looks at, degrees down, height of its middle (4.1, rule 9)
OPENING = 14.3                                   # degrees down when the game opens a standing place
SQUARE, SHADE_TO, SHADE_CUT = 1.25, 3.5, 0.06    # shade squares, how far shade shows, where the shade of a twig or a stick is cut (5, step 4)
STICK_SQUARE = 3.0                               # on a floor over 5 m the long sticks lie in squares of this size (part 9)
CALLS, CALLS_WHOLE, SEED, OVER = 40, 50, 1269, 0.01
TURNS, GLIDES, STEPS = 36, 24, 9
ALL_TILTS, ALL_ZOOMS, ALL_ABOUT, ALL_STEPS = (0, 14.3, 25, 35, 42, 50, 60, 68.8), (20, 30, 40, 60, 80), (0, 45, 90, 135, 180, 225, 270, 315), 21     # for --looks
# recipe: which size decides the reach and how many dots it must keep (2.3); triangles near, middle, far; shapes near, middle, far; triangles of shade;
# far = the name of a far shape that two kinds would share; stays = no far shape: the middle one stays to the end of the reach
RECIPES = {
    "twig":       dict(by="thickness", dots=2,  tris=(72, 24, 12),  shapes=(2, 2, 2)),
    "thin twig":  dict(by="thickness", dots=2,  tris=(48, 0, 0),    shapes=(2, 0, 0), close=True),
    "stick":      dict(by="thickness", dots=2,  tris=(80, 80, 80),  shapes=(1, 0, 0)),
    "cone":       dict(by="thickness", dots=6,  tris=(400, 48, 30), shapes=(2, 2, 2), shade=10, size=(7.6, 3.3)),
    "small cone": dict(by="length",    dots=7,  tris=(200, 24, 8),  shapes=(2, 1, 1), shade=10, size=(2.1, 1.45)),
    "flake":      dict(by="length",    dots=12, tris=(72, 20, 6),   shapes=(2, 1, 1), shade=10),
    "wood":       dict(by="length",    dots=12, tris=(100, 30, 0),  shapes=(1, 1, 0), shade=16, stays=True),
    "needles":    dict(by="thickness", dots=2,  tris=(50, 0, 0),    shapes=(2, 0, 0), close=True),
}
SMALL_CONE, THIN_TWIG = 4.0, 0.25                # cm: a shorter cone is a small cone, a thinner twig a thin twig
CM = {"mm": .1, "cm": 1, "m": 100}
CUTS = ["far pieces only to 4.5 m (--far 4.5)", "shade only within 2 m (--shade 2)", "three quarters of the solid pieces (--share 75)", "leave the sun bend out", "one joined mesh for each sector"]


def number(e):
    """typical number, else halfway between low and high, else None"""
    if not isinstance(e, dict): return None
    if e.get("typ") is not None: return e["typ"]
    return (e["low"] + e["high"]) / 2 if e.get("low") is not None and e.get("high") is not None else None


def span(e):
    k = CM[e["unit"]]; t = number(e); return e.get("low", t) * k, t * k, e.get("high", t) * k


def cone(name, L, T):
    """Triangles of a cone that can really be built. A bigger one gets more scales, in step with length x thickness. A closed body has 2 x sides x rings."""
    r = RECIPES[name]; near = r["tris"][0] * max(1, L * T / (r["size"][0] * r["size"][1]))
    if name == "small cone": return 62 + 6 * round((near - 62) / 6), 24, 8
    slim = L / T > 3; body = 2 * 8 * (12 if slim else 6); return body + 2 * round((near - body) / 2), 2 * 6 * (5 if slim else 4), 2 * 5 * 3


def zoom_number(z): return math.tan(math.radians(z / 2)) / math.tan(math.radians(30))


def read(card, share_laid):
    missing, kinds, g = [], [], card["game"]
    for k in ("eye_height", "free_triangles", "near_log_share"):
        if number(g.get(k)) is None: missing.append(f"game.{k}")
    for q in card["pieces"]:
        if not q["laid"]: continue
        for k in ("length", "thickness", "count_laid"):
            if number(q.get(k)) is None: missing.append(f"pieces.{q['id']}.{k}")
        if q["recipe"] not in RECIPES: missing.append(f"pieces.{q['id']}.recipe: '{q['recipe']}' has no numbers in this script yet")
    if missing: return missing, None
    share = number(g["near_log_share"]) / 100; moss = (number(g.get("moss_share")) or 0) / 100
    for q in card["pieces"]:
        if not q["laid"]: continue
        name = q["recipe"]; L, T = span(q["length"]), span(q["thickness"])
        if name == "cone" and L[1] < SMALL_CONE: name = "small cone"
        if name == "twig" and T[1] < THIN_TWIG: name = "thin twig"
        r, n = RECIPES[name], number(q["count_laid"])
        if number(q.get("count_on_moss")) is not None: n = n * (1 - moss) + number(q["count_on_moss"]) * moss
        if "only_near_log" in q: n *= share
        if share_laid is not None and name != "needles": n *= share_laid / 100
        kinds.append(dict(id=q["id"], recipe=name, per_m2=n, L=L, T=T, by=r["by"], dots=r["dots"], close_only=bool(r.get("close")), tris=list(cone(name, L[1], T[1]) if "size" in r else r["tris"]),
                          shapes=r["shapes"], shade=r.get("shade"), far=r.get("far", q["id"]), stays=bool(r.get("stays")), guess=q["count_laid"]["flag"]))
    return [], kinds


def strew(kinds, radius, thin, rng):
    """pieces as (x, z, kind, reach, half its length, form a or b); shade triangles by square; long sticks as (x, z, triangles)"""
    pick = lambda s: rng.triangular(s[0], s[2], s[1]) if s[0] < s[2] else s[1]
    full = math.pi * (radius ** 2 + radius * thin + thin ** 2) / 3; bits, shade, sticks = [], {}, []
    for i, k in enumerate(kinds):
        k["in_patch"] = round(k["per_m2"] * full)
        for _ in range(k["in_patch"]):
            while True:
                r = radius * math.sqrt(rng.random())
                if r < thin or rng.random() < (radius - r) / (radius - thin): break
            a = rng.random() * 2 * math.pi; x, z, L, T = r * math.cos(a), r * math.sin(a), pick(k["L"]), pick(k["T"]); cell = (math.floor(x / SQUARE), math.floor(z / SQUARE))
            if k["recipe"] == "stick": sticks.append((x, z, k["tris"][0])); shade[cell] = shade.get(cell, 0) + 4 * math.ceil(L / 100 / SHADE_CUT); continue
            if k["close_only"]: reach = CLOSE_REACH - rng.random() * CLOSE_FADE       # no shade: it would lie there without them
            else:
                reach = min(FAR, FOCUS / 100 * (T if k["by"] == "thickness" else L) / k["dots"]) - rng.random() * REACH_CUT
                shade[cell] = shade.get(cell, 0) + (k["shade"] if k["shade"] is not None else 4 * math.ceil(L / 100 / SHADE_CUT))
            bits.append((x, z, i, reach, L / 200, rng.randrange(2)))
    return full, bits, shade, sticks


def boxes(cells, side): return [(i * side, -.02, j * side, (i + 1) * side, .05, (j + 1) * side, n) for (i, j), n in cells.items()]


def planes(yaw, tilt, zoom, more):
    """the four sides of the picture, widened by 'more' degrees, as directions that point inward"""
    up = min(1.55, math.radians(zoom / 2 + more)); side = min(1.55, math.atan(math.tan(math.radians(zoom / 2)) * WIDE / HIGH) + math.radians(more))
    c, s, ct, st = math.cos(yaw), math.sin(yaw), math.cos(tilt), math.sin(tilt); f = (ct * c, st, ct * s); r = (-s, 0, c); u = (-st * c, ct, -st * s)
    mix = lambda p, a, w: tuple(a * p[n] * math.cos(w) + f[n] * math.sin(w) for n in range(3))
    return mix(r, 1, side), mix(r, -1, side), mix(u, 1, up), mix(u, -1, up)


def kinds_tris(kinds, use): return next(k["tris"][use[1]] for k in kinds if use[0] in (k["id"], k["far"]))


class Floor:
    def __init__(self, kinds, bits, shade, sticks, whole, far, shade_to):
        self.kinds, self.bits, self.far, self.shade_to = kinds, bits, far, shade_to; self.shade = boxes(shade, SQUARE); self.all_sticks = sum(t for *_, t in sticks); cells = {}
        for x, z, t in sticks: c = (math.floor(x / STICK_SQUARE), math.floor(z / STICK_SQUARE)); cells[c] = cells.get(c, 0) + t
        self.sticks = boxes(cells, STICK_SQUARE) if whole else None; self.room = {}

    def boxes_on(self, rows, eye, sides, near):
        total = count = 0
        for x0, y0, z0, x1, y1, z1, n in rows:
            dx, dy, dz = min(max(eye[0], x0), x1) - eye[0], min(max(eye[1], y0), y1) - eye[1], min(max(eye[2], z0), z1) - eye[2]
            if dx * dx + dy * dy + dz * dz >= near * near: continue
            if all(((x1 if a > 0 else x0) - eye[0]) * a + ((y1 if b > 0 else y0) - eye[1]) * b + ((z1 if c > 0 else z0) - eye[2]) * c > 0 for a, b, c in sides): total += n; count += 1
        return total, count

    def look(self, eye, yaw, tilt, zoom, anchors=None):
        """anchors: (point, zoom, factor), the start and the goal of a glide. None: at rest, the eye alone"""
        k = zoom_number(zoom); (a0, a1, a2, a3) = planes(yaw, tilt, zoom, MARGIN * k); ex, ey, ez = eye; dy = .01 - ey; near, middle, far = NEAR, MIDDLE, self.far
        points = [(p[0], (.01 - p[1]) ** 2, p[2], zoom_number(z), f) for p, z, f in anchors or [] if f > 0]; count, tris, used, kinds = [0, 0, 0], 0, {}, self.kinds; rest = not anchors
        for x, z, i, reach, half, form in self.bits:
            dx, dz = x - ex, z - ez
            if dx * a0[0] + dy * a0[1] + dz * a0[2] <= -half or dx * a1[0] + dy * a1[1] + dz * a1[2] <= -half or dx * a2[0] + dy * a2[1] + dz * a2[2] <= -half or dx * a3[0] + dy * a3[1] + dz * a3[2] <= -half: continue
            now = math.sqrt(dx * dx + dy * dy + dz * dz) * k
            if now >= NOW_ANY: continue
            q, only = kinds[i], kinds[i]["close_only"]; l = 3
            if now <= reach: l = 0 if rest and now < near else 3 if only else 1 if now < middle else 2 if now < far else 3       # the moving eye gives no near shape
            for px, py, pz, pk, f in points:
                d = math.sqrt((x - px) ** 2 + py + (z - pz) ** 2) * pk
                if d > reach * f: continue
                l = min(l, 0 if d < near * f else 3 if only else 1 if d < middle * f else 2 if d < far * f else 3)
            if l == 0 and now > NOW_NEAR: l = 3 if only else 1
            if l == 1 and now > NOW_MIDDLE: l = 2
            if l == 2 and q["stays"]: l = 1
            if l == 3: continue
            count[l] += 1; tris += q["tris"][l]; n = q["shapes"][l]; key = (q["far"] if l == 2 else q["id"], l, form % n if n else 0); used[key] = used.get(key, 0) + 1
        for key, n in used.items(): self.room[key] = max(self.room.get(key, 0), n)
        by = [sum(n * kinds_tris(kinds, u) for u, n in used.items() if u[1] == l) for l in range(3)]
        sides = planes(yaw, tilt, zoom, 0); dark, sheets = self.boxes_on(self.shade, eye, sides, self.shade_to)
        wood, parts = (self.all_sticks, 1 if self.all_sticks else 0) if self.sticks is None else self.boxes_on(self.sticks, eye, sides, self.far / k)
        return dict(count=count, tris=tris + dark + wood, calls=len(used) + sheets + parts, by_level=by, shade=dark, sheets=sheets, sticks=wood, shapes=[len({u for u in used if u[1] == l}) for l in range(3)])


def made_up_goals(radius):
    """(what is looked at, the eye of a close look at it, its direction), spread evenly. No real spot is read"""
    e = math.radians(CLOSE_DOWN); last = min(7.9, radius - .2); goals = []
    for n in range(TURNS):
        r, a = 1.2 + (last - 1.2) * (n + .5) / TURNS, n * math.radians(137.5); c = (r * math.cos(a), AIM, r * math.sin(a)); goals.append((c, (c[0] - math.cos(a) * math.cos(e) * CLOSE_BACK, AIM + math.sin(e) * CLOSE_BACK, c[2] - math.sin(a) * math.cos(e) * CLOSE_BACK), a))
    return goals


def glides(eye, goals, steps):
    """(name, eye, turn, tilt, zoom, points) of every picture of every made-up glide"""
    aim = lambda p, c: (math.atan2(c[2] - p[2], c[0] - p[0]), math.atan2(c[1] - p[1], math.hypot(c[0] - p[0], c[2] - p[2]))); mix = lambda a, b, w: tuple(u + (v - u) * w for u, v in zip(a, b)); open_tilt = -math.radians(OPENING)
    for n in range(GLIDES):
        (c, p, _), (c2, p2, _) = goals[(n * 5) % TURNS], goals[(n * 23 + 11) % TURNS]
        for s in range(steps):
            s /= steps - 1; w = s * s * (3 - 2 * s); goal, start = min(1, GOAL_OPENS * s), 1 - s
            q = mix(eye, p, w); y, t = aim(q, c); yield "glide to a mushroom", q, y, open_tilt + (t - open_tilt) * w, 60 + 20 * w, [(eye, 60, start), (p, 80, goal)]
            q = mix(p, eye, w); y, t = aim(q, c); yield "glide back", q, y, t + (open_tilt - t) * w, 80 - 20 * w, [(p, 80, start), (eye, 60, goal)]
            q = mix(p, p2, w); q = (q[0], q[1] + .35 * math.sin(math.pi * w), q[2]); y, t = aim(q, mix(c, c2, w)); yield "glide to the next one", q, y, t, 80, [(p, 80, start), (p2, 80, goal)]


def all_looks(eye_height, radius):
    """The long list for `place room` and test 7: every tilt and zoom the game allows in 72 directions, close looks turned about, glides. Angles in degrees, tilt = degrees down"""
    eye, goals, out = (0, eye_height, 0), made_up_goals(radius), []; r = lambda p: [round(x, 4) for x in p]
    def add(name, eye, turn, tilt, zoom, points=(), corner=False): out.append(dict(name=name, corner=corner, eye=r(eye), turn=round(math.degrees(turn) % 360, 3), tilt=round(-math.degrees(tilt), 3), zoom=round(zoom, 3), points=[dict(eye=r(p), zoom=z, factor=round(f, 4)) for p, z, f in points]))
    for zoom in ALL_ZOOMS:
        for tilt in ALL_TILTS:
            for t in range(72): add("standing", eye, math.radians(5 * t), -math.radians(tilt), zoom)
            for about in ALL_ABOUT:
                for _, p, a in goals: add("close look", p, a + math.radians(about), -math.radians(tilt), zoom, corner=zoom <= 40 and tilt <= OPENING and 90 <= about <= 270)
    for look in glides(eye, goals, ALL_STEPS): add(*look)
    return out


def looks(floor, eye_height, radius):
    """name -> looks. A name that starts with * is the corner"""
    eye, out, turn = (0, eye_height, 0), {}, [2 * math.pi * t / TURNS for t in range(TURNS)]
    for name, down, zoom in (("first view", OPENING, 60), ("35 degrees down", 35, 60), ("at one's feet", 68.8, 60), ("zoomed out to 80", 35, 80), ("  and at one's feet", 68.8, 80), ("zoomed in to 40", 14.3, 40), ("zoomed in to 20", 35, 20)):
        out[name] = [floor.look(eye, t, -math.radians(down), zoom) for t in turn]
    goals = made_up_goals(radius)
    for name, down, zoom, about in (("close look", 40, 80, 0), ("  turned by 90", 40, 80, 90), ("  turned round", 40, 80, 180), ("  round, zoom 60", 14.3, 60, 180), ("* pinched in to 40", 14.3, 40, 180), ("* pinched in to 20", 14.3, 20, 180)):
        out[name] = [floor.look(p, a + math.radians(about), -math.radians(down), zoom) for _, p, a in goals]
    for name, q, yaw, tilt, zoom, points in glides(eye, goals, STEPS): out.setdefault(name, []).append(floor.look(q, yaw, tilt, zoom, points))
    return out


def plan(card, share_laid=None, far=None, shade_to=None, radius=None):
    missing, kinds = read(card, share_laid)
    if missing: return dict(missing=missing)
    g = card["game"]; radius = radius or RADIUS; whole = radius > RADIUS; full, bits, shade, sticks = strew(kinds, radius, radius - (.7 if whole else THIN_EDGE), random.Random(SEED))
    floor = Floor(kinds, bits, shade, sticks, whole, far or FAR, shade_to or SHADE_TO); v = looks(floor, number(g["eye_height"]), radius)
    cap, calls = int(number(g["free_triangles"]) // 100 * 100), CALLS_WHOLE if whole else CALLS; rows = {}
    for name, l in v.items():
        t, c, m = [x["tris"] for x in l], [x["calls"] for x in l], [sum(x["count"]) for x in l]
        rows[name] = dict(near=round(sum(x["count"][0] for x in l) / len(l)), middle=round(sum(x["count"][1] for x in l) / len(l)), far=round(sum(x["count"][2] for x in l) / len(l)), together_most=max(m), triangles_usual=round(sum(t) / len(t)), triangles_most=max(t),
                          over_limit=sum(x > cap for x in t), looks=len(t), calls_most=max(c), shade_most=max(x["shade"] for x in l))
    plain = {n: r for n, r in rows.items() if not n.startswith("*")}
    seen, over = sum(r["looks"] for r in plain.values()), sum(r["over_limit"] for r in plain.values())
    fits = max(r["calls_most"] for r in plain.values()) <= calls and all(r["triangles_usual"] <= cap for r in plain.values()) and over <= OVER * seen
    def heaviest(names):                                      # near, middle, far. What the plain grey sticks must weigh (8.1)
        x = max((x for n in names for x in v[n]), key=lambda x: x["tris"]); return dict(copies=x["count"], shapes=x["shapes"], triangles=x["by_level"], shade=x["shade"], shade_sheets=x["sheets"], long_sticks=x["sticks"], together=x["tris"], calls=x["calls"])
    standing = list(v)[:5]; zoomed = list(v)[5:7]; close = [n for n in plain if n not in standing + zoomed]
    return dict(card=card["id"], radius=radius, cap_triangles=cap, cap_from=g["free_triangles"]["flag"], cap_calls=calls, full_square_metres=round(full, 1), kinds=kinds, looks=rows, plain_sticks=dict(stand=heaviest(standing), zoomed=heaviest(zoomed), close=heaviest(close)),
                room={f"{a}, {('near', 'middle', 'far')[l]}, {'ab'[f]}": math.ceil(n * 1.1) for (a, l, f), n in sorted(floor.room.items(), key=str)}, pieces=len(bits) + len(sticks), shade_triangles=sum(shade.values()), shade_squares=len(shade),
                guessed_amounts=[k["id"] for k in kinds if k["guess"] == "guessed"], ordinary_looks=seen, ordinary_looks_over=over, fits=fits)


def main(a):
    if not a or a[0] in ("-h", "--help"): print(__doc__); return 3
    try: card = json.load(open(a[0], encoding="utf-8"))
    except (OSError, ValueError) as e: print("cannot read the card:", e); return 3
    word = lambda w: float(a[a.index(w) + 1]) if w in a else None
    if "--each" in a: print("--each is gone: it made a thin floor heavier. Use --share N, N of every 100 pieces"); return 3
    p = plan(card, word("--share"), word("--far"), word("--shade"), word("--radius"))
    if "missing" in p:
        print("STOP. These facts are missing. Do not guess them here; fill the card:"); print("\n".join("  " + m for m in p["missing"])); return 2
    print(f"{p['card']}, {p['radius']:g} m: {p['pieces']} pieces ({p['full_square_metres']} square metres' worth), shade {p['shade_triangles']:,} triangles in {p['shade_squares']} squares\n")
    print(f"{'kind':18}{'a m2':>7}{'laid':>7}   triangles near/middle/far   seen")
    for k in p["kinds"]: print(f"{k['id']:18}{k['per_m2']:7.1f}{k['in_patch']:7}   {'/'.join(map(str, k['tris'])):28}{'from close by' if k['close_only'] else 'always' if k['recipe'] == 'stick' else 'to its reach'}")
    print(f"\n{'look':24}{'near':>5}{'mid':>5}{'far':>5}{'most':>6}{'triangles, usual':>18}{'most':>8}{'over':>10}{'calls, most':>13}")
    for n, v in p["looks"].items(): print(f"{n:24}{v['near']:5}{v['middle']:5}{v['far']:5}{v['together_most']:6}{v['triangles_usual']:18,}{v['triangles_most']:8,}{str(v['over_limit']) + '/' + str(v['looks']):>10}{v['calls_most']:13}")
    print(f"* = the corner. The game's own limit works there, so it does not decide. Of the other {p['ordinary_looks']:,} looks {p['ordinary_looks_over']} go over the limit.")
    own = p["cap_from"] == "measured"
    whose = "this forest's own: a safety line, not a measured limit of a phone" if own else "borrowed: " + p["cap_from"]
    print(f"\nlimit {p['cap_triangles']:,} triangles ({whose}), {p['cap_calls']} draw calls. {'IT FITS' if p['fits'] else 'TOO MUCH. Cut in this order: ' + '; '.join(CUTS)}")
    if not own: print("The limit is not this forest's own. This plan shows the size of the job. It is not a pass.")
    if p["guessed_amounts"]: print("Amounts that are only a guess:", ", ".join(p["guessed_amounts"]))
    print("\nFor the plain sticks (8.1), near/middle/far:")
    for n, x in p["plain_sticks"].items(): print(f"  {n:7} {'/'.join(map(str, x['copies']))} copies in {'/'.join(map(str, x['shapes']))} shapes, {'/'.join(map(str, x['triangles']))} triangles; shade {x['shade']:,} in {x['shade_sheets']} sheets; long sticks {x['long_sticks']:,}; together {x['together']:,}, {x['calls']} calls")
    if "--out" in a:
        for k in p["kinds"]: k["length_cm"], k["thickness_cm"] = k.pop("L"), k.pop("T")
        json.dump(p, open(a[a.index("--out") + 1], "w", encoding="utf-8"), indent=1)
    if "--looks" in a:
        l = all_looks(number(card["game"]["eye_height"]), p["radius"]); json.dump(dict(contract="looks.v1", card=p["card"], radius=p["radius"], looks=l), open(a[a.index("--looks") + 1], "w", encoding="utf-8")); print(f"\n{len(l):,} looks written, {sum(x['corner'] for x in l):,} of them the corner")
    return 1 if not p["fits"] else 0 if own else 4


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
