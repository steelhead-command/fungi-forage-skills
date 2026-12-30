"""Step 2 check: the ecotype kit side by side on plain ground -> Art/forest/stands/_kit/<ecotype>/kit.png.
  zsh run_heavy.zsh kit-<ecotype> build_kit.py -- <ecotype> [--snow] [--season summer|fall|winter]
One tree per species in a row, 14 m apart [p], seen level from 60 m so each whole silhouette shows (crown shape, bark
colour, leader, spike top) for a quick look against the species tells in species.py before any stand is built."""
import argparse
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ffs_common as fc  # noqa: E402
import forest_lib as fl  # noqa: E402
import trees as tr  # noqa: E402
from species import ECOTYPES, SNOW, SPECIES  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("ecotype", choices=sorted(ECOTYPES))
ap.add_argument("--snow", action="store_true")
ap.add_argument("--season", default="summer")
a = ap.parse_args(argv)

kit = ECOTYPES[a.ecotype]
snow = SNOW["cover"] if a.snow else 0.0
fl.reset("preview", samples=16, pct=100, size=(1600, 900))
coll = fl.collection("KIT")
K = tr.kit_accs()
flat = lambda x, y: 0.0 * x  # noqa: E731
for i, sp in enumerate(kit):
    x = (i - (len(kit) - 1) / 2) * 14.0
    tr.add_tree(K, sp, x, 0.0, 0.0, 0.3, seed=11 + i, dist=60.0, ground_h=flat, snow=snow, season=a.season, fine=True)
tr.build_kit_objects(K, coll, tr.kit_materials(snow=snow, season=a.season))
g = fl.Acc()
g.add([(-80, -40, 0), (80, -40, 0), (80, 60, 0), (-80, 60, 0)], [(0, 1, 2, 3)])
g.build("ground", coll, [fl.plain_mat("g", ("#6A5A44", "#4E4232") if not a.snow else SNOW["hexes"], scale=0.5)])
camd = fl.bpy.data.cameras.new("kitcam")
camd.lens = 35
cam = fl.bpy.data.objects.new("kitcam", camd)
fl.bpy.context.scene.collection.objects.link(cam)
max_h = max(SPECIES[s]["H"] for s in kit)
cam.location = (0, -max(60.0, 1.6 * 14 * len(kit)), max_h * 0.5)
cam.rotation_euler = (math.radians(90), 0, 0)
fl.bpy.context.scene.camera = cam
fl.day_light(fog=0.0, snow=a.snow)
out = fc.stand_dir("_kit", a.ecotype + ("_snow" if a.snow else ""))
fl.render(os.path.join(out, "kit.png"))
fl.log("CHECK kit %s: %s" % (a.ecotype, ", ".join(kit)))
fl.done(out)
