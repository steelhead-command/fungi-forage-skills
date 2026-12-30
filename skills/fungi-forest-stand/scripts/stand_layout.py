#!/usr/bin/env python3
"""Step 1: the stand's layout and photos -> Art/forest/stands/<stand>/layout.json (plain python, no Blender).
  python3 -I stand_layout.py <stand> [--snow]
The game's own stand (HuntLayout.stand, ported exactly in ffs_common.hunt_stand): viewpoints (one per spot = one view each),
the host trees inside the stand where finds hide behind trunks, the ring of trees, logs, stumps and props, in game metres;
plus every viewpoint's frame (view x/y, see ffs_common.to_view), the zone's species with their sourced hosts
(Content/species.json `hosts`) and the stand's photos ranked (Luke's first; look-only never as textures).
Prints LAYOUT / PHOTOS / FLAG / STOP lines."""
import argparse
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ffs_common as fc  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("stand")
ap.add_argument("--snow", action="store_true", help="the snow version (Silver fir heights only: photo-library/<map>/_snow)")
a = ap.parse_args()

mp, zone = fc.find_stand(a.stand)
if a.snow and not mp.get("snow"):
    sys.exit("STOP %s has no snow version (maps.json `snow` is not set for %s)" % (a.stand, mp["id"]))
st = fc.hunt_stand(zone)
species = {s["id"]: s for s in fc.content("species.json")}
trees_info = {t["id"]: t for t in fc.content("trees.json")}

zone_species = []
for sid in zone.get("species", []):
    s = species.get(sid, {})
    zone_species.append(dict(id=sid, name=s.get("name", sid), hosts=s.get("hosts") or [], closeUp=s.get("closeUp"),
                             model=os.path.exists(os.path.join(fc.FINDS3D, sid, sid + ".usdz"))))

views = []
for vp in st["viewpoints"]:
    near = []
    for t in st["trees"]:
        x, y = fc.to_view(t["x"], t["z"], vp)
        if y > 0.5 and abs(math.atan2(x, y)) < math.radians(30):
            near.append(dict(id=t["id"], kind=t["kind"], vx=round(x, 3), vy=round(y, 3)))
    views.append(dict(index=vp["index"], x=vp["x"], z=vp["z"], yaw=vp["yaw"], seat=vp["seat"],
                      trees_in_view=sorted(near, key=lambda d: d["vy"])))

photos = fc.stand_photos(mp["id"], a.stand, snow=a.snow)
missing_species = [k for k in zone["trees"] if k not in trees_info]
out = dict(map=mp["id"], map_name=mp["name"], stand=a.stand, name=zone["name"], ground=zone["ground"], snow=a.snow,
           trees_kinds=zone["trees"], tree_tells={k: trees_info.get(k, {}).get("tells", "") for k in zone["trees"]},
           spots=zone.get("spots"), species=zone_species, stand_layout=st, views=views, photos=photos,
           source="Content/maps.json zone + App/Sources/HuntLayout.swift HuntLayout.stand (ported in ffs_common.hunt_stand); "
                  "game metres, x east, z north; every placement is the game's [p]")
d = fc.stand_dir(a.stand + ("_snow" if a.snow else ""))
path = os.path.join(d, "layout.json")
with open(path, "w") as f:
    json.dump(out, f, indent=1)

print("LAYOUT %s (%s / %s) ground %s, trees %s, %d views, %d stand trees + %d ring, %d logs, %d props%s" % (
    a.stand, mp["name"], zone["name"], zone["ground"], ",".join(zone["trees"]), len(st["viewpoints"]),
    sum(not t["ring"] for t in st["trees"]), sum(t["ring"] for t in st["trees"]), len(st["logs"]), len(st["props"]),
    " SNOW" if a.snow else ""))
for v in views:
    print("LAYOUT view %d at (%.2f, %.2f) yaw %.1f deg: %d trees ahead, nearest %s" % (
        v["index"], v["x"], v["z"], math.degrees(v["yaw"]), len(v["trees_in_view"]),
        ", ".join("%s %.1f m" % (t["kind"], t["vy"]) for t in v["trees_in_view"][:3]) or "none"))
luke = sum(p["luke"] for p in photos)
tex = sum(p["use"] == "texture" for p in photos)
print("PHOTOS %d (%d Luke's, %d texture-licensed, %d look-only)" % (len(photos), luke, tex, len(photos) - tex))
for p in photos:
    if p["licence"] == "UNLOGGED":
        print("FLAG photo without a ledger row (look-only until logged):", p["rel"])
if len(photos) < 3:
    print("FLAG fewer than 3 stand photos: the pair and the critic need 3 (ask Luke / fill photo-library first)")
for k in missing_species:
    print("FLAG tree kind %s has no Content/trees.json row (no sourced tells)" % k)
for s in zone_species:
    if s["hosts"] and not set(s["hosts"]) & set(zone["trees"]):
        print("FLAG %s's sourced hosts %s are not among this stand's trees" % (s["id"], s["hosts"]))
print("wrote", path)
