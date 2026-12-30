#!/bin/zsh
# W205 phone-build check: zsh build_check.zsh <path/to/FungiV5.app>
# Reads a built app folder only. It never builds, installs or launches anything.
#   - prints the build kind (Simulator or device), the config (Debug / Release / Beta) and the app size
#   - W239d: prints 'base app: X GB / 4.0 GB' (full file lengths); Beta or Release at 4.0 GB or more = FAIL
#   - lists the places (every *_scene.json) inside the app
#   - checks every art file named in EngineLab/Resources/Engine/*.sha256 that project.yml ships in FungiV5:
#     missing from the app or with a different sha256 = FAIL. The app keeps art loose at the top level, so files match by name.
#     Files the lists name but project.yml leaves out of FungiV5 (v1 records, splats) are counted as "not shipped", not missing.
#     W207: so are files the build's config leaves out on purpose (EXCLUDED_SOURCE_FILE_NAMES, e.g. Beta's 18 stands).
#   - W104: the green D1S1 floor try, folder floor_try/oregon_D1S1, is checked by its path inside the app against
#     FungiV5/Resources/floor_try.sha256 ("floor_try: N match, M missing, K changed"); a config that leaves the folder out
#     (floor_try in EXCLUDED_SOURCE_FILE_NAMES) prints "floor_try: left out (not shipped)" and FAILs if it is still there.
#     The live art above is never matched against the copies inside floor_try (same names, other bytes).
#   - W106: the same for W109d's fern floor folder fern_try/oregon_D1S1 against FungiV5/Resources/fern_try.sha256.
#   - W246: on a Beta build, the oregon_<D#S#> places must equal GameStore.showcaseStands (GameStore.swift) = else FAIL.
#   - W135: the forage rule, for an app with the Fungi Forage bundle id (com.thundergrouse.fungiforage [p]) or with the
#     flag --forage [p] (zsh build_check.zsh --forage <app>), whatever its id. Instead of Fungi Forage' art lists it checks:
#     the id; the name "Fungi Forage"; the places are exactly oregon_D1S1, D1S2, D1S3, D5S2 (each in its own folder
#     oregon_<id>/), the Oregon table and the cottage; no yard, lab, grow room, Nordmarka, alder creek, fern_try, golden
#     try, mycelium pictures or StoreKit file; every stand file, the table, the cottage and Baked.usda byte for byte
#     against their repo folders (the stand folders as in Edition.standFolders, FungiV5/Sources/ForageEdition.swift).
#   - W404: a scene file named by a ForayKinds row's `from` (a guest's source, e.g. the blue knight's oregon_D4S2) is not a
#     place: it is printed on its own line 'guest files: oregon_D4S2 (blue knight)' [p]. A stand no row names still FAILs.
#   - W161: the ten Fieldbook portraits Portraits/<id>.png byte for byte against FungiForage/Resources/Portraits
#     ("forage portraits: N match, M missing, K changed"); a Fungi Forage app carrying any of them FAILs and names it.
#   - W159: the icon. The largest icon PNG named in Info.plist must match the app's own source scaled down (normalised
#     RMSE <= 0.05 [p]): Fungi Forage = try 4 (FungiForage/Resources/ForageAssets.xcassets), Fungi Forage = its own
#     AppIcon-1024.png. 'icon: ok: ...' or 'FAIL  icon: ...'.
#   - W1216: the upload rule: zsh build_check.zsh --archive <FungiForage.xcarchive or its .app>. Everything --forage checks, and:
#     an iPhone build (not Simulator); Release (no *.debug.dylib, no build-commit.txt, no file sharing: Debug and Beta carry them);
#     the privacy list holds UserDefaults CA92.1 and SystemBootTime 35F9.1, and nothing else on Apple's list is called by the
#     program but not declared; the version is project.yml's and the build number a whole number; iPhone only; under 4.0 GB.
# Exit 0 = all good, 1 = something missing or changed, over the size limit, Beta stands off or a forage rule broken, 2 = bad usage.
setopt pipefail
HERE=${0:A:h}
REPO=${HERE:h:h:h:h}
FORAGE=0
ARCHIVE=0
[[ ${1:-} == --forage ]] && { FORAGE=1; shift }
[[ ${1:-} == --archive ]] && { FORAGE=1; ARCHIVE=1; shift }
APP=${1:-}
[[ -n $APP && -d $APP ]] || { print -u2 "usage: zsh build_check.zsh [--forage | --archive] <path/to/App.app or .xcarchive>"; exit 2 }
APP=${APP:A}
[[ $APP == *.xcarchive ]] && { INNER=($APP/Products/Applications/*.app(N)); (( $#INNER == 1 )) || { print -u2 "FAIL  ${#INNER} apps in $APP, want 1"; exit 2 }; APP=$INNER[1] }
[[ -f $APP/Info.plist ]] || { print -u2 "FAIL  no Info.plist in $APP (not an app folder)"; exit 2 }

exec /usr/bin/python3 -I - "$APP" "$REPO" "$FORAGE" "$ARCHIVE" <<'PY'
import fnmatch, hashlib, json, os, plistlib, re, subprocess, sys

app, repo = sys.argv[1], sys.argv[2]
force_forage = sys.argv[3] == "1"
archive = sys.argv[4] == "1"   # W1216
engine = os.path.join(repo, "EngineLab/Resources/Engine")

# build kind and config
with open(os.path.join(app, "Info.plist"), "rb") as f:
    info = plistlib.load(f)
platform = info.get("DTPlatformName", "?")
kind = {"iphonesimulator": "Simulator", "iphoneos": "device"}.get(platform, f"unknown ({platform})")
config = None
m = re.search(r"/(Debug|Release|Beta)-(iphonesimulator|iphoneos)/", app + "/")
if m:
    config = m.group(1)
elif os.path.exists(os.path.join(app, info.get("CFBundleExecutable", "FungiV5") + ".debug.dylib")):
    config = "Debug"
else:
    config = "Release or Beta (not told apart outside a Products folder)"

# size (allocated blocks, like Finder)
kb = int(subprocess.run(["du", "-sk", app], capture_output=True, text=True).stdout.split()[0])
size = f"{kb / 1e6:.1f} GB" if kb >= 1e6 else f"{kb / 1e3:.1f} MB"

# W239d (hq-plan P6): base app against Apple's 4 GB limit [p]. Counts each file's full length, not blocks used
# (a sparse or compressed file counts its whole length, as Apple counts the unpacked app). 1 GB = 1e9 bytes [p].
LIMIT = 4.0e9
nbytes = 0
for root, dirs, files in os.walk(app):
    for n in files:
        p = os.path.join(root, n)
        if not os.path.islink(p):
            nbytes += os.lstat(p).st_size
tenths = nbytes // 10**8  # round down, so a build just under the limit never reads "4.0 GB" without the FAIL
base_line = f"base app: {tenths // 10}.{tenths % 10} GB / {LIMIT / 1e9:.1f} GB"
size_over = (archive or config in ("Beta", "Release")) and nbytes >= LIMIT

print(f"app:    {app}")
print(f"kind:   {kind}")
print(f"config: {config}")
print(f"size:   {size}")
print(base_line)
if size_over:
    print(f"FAIL  base app {nbytes / 1e9:.2f} GB is at or over Apple's {LIMIT / 1e9:.1f} GB limit ({config})")

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()

PORTRAITS = "FungiForage/Resources/Portraits"   # W161: Fungi Forage's Fieldbook portraits, in the app as Portraits/<id>.png
# W159: each app carries its own icon. The icon PNGs named in Info.plist (CFBundleIcons, loose at the top level, e.g.
# AppIcon60x60@2x.png, AppIcon76x76@2x~ipad.png): the largest one is compared with the app's own source scaled down to
# its size and both are read as plain BMP pixels (sips, which every Mac has: the mini has no magick), then compared by
# normalised RMSE over red, green and blue in plain Python. Same picture ~0.01 to 0.03; another picture ~0.25.
ICON_LIMIT = 0.05   # [p]
def icon_check(src, label):
    import glob, struct, tempfile
    names = set()
    for key in ("CFBundleIcons", "CFBundleIcons~ipad"):
        names.update(info.get(key, {}).get("CFBundlePrimaryIcon", {}).get("CFBundleIconFiles", []))
    pngs = sorted({p for n in names for p in glob.glob(os.path.join(glob.escape(app), glob.escape(n) + "*.png"))})
    if not os.path.isfile(src):
        return f"FAIL  icon: no source picture {os.path.relpath(src, repo)}"
    if not pngs:
        return "FAIL  icon: no icon pictures named in Info.plist found in the app"
    def dims(p):
        with open(p, "rb") as f:
            head = f.read(24)
        return struct.unpack(">II", head[16:24]) if head[12:16] == b"IHDR" else (0, 0)
    big = max(pngs, key=lambda p: dims(p)[0] * dims(p)[1])
    w, h = dims(big)
    def bmp_rgb(path):
        # an uncompressed 24- or 32-bit BMP as sips writes it: rows of B, G, R(, A), padded to 4 bytes
        d = open(path, "rb").read()
        if d[:2] != b"BM":
            raise ValueError("not a BMP")
        off, = struct.unpack("<I", d[10:14])
        bw, bh = struct.unpack("<ii", d[18:26])
        bpp, comp = struct.unpack("<HI", d[28:34])
        if bpp not in (24, 32) or comp not in (0, 3):
            raise ValueError(f"BMP {bpp} bit, compression {comp}")
        step, row = bpp // 8, ((bpp * bw + 31) // 32) * 4
        rows = []
        for y in range(abs(bh)):
            r = d[off + y * row: off + y * row + bw * step]
            rows.append([r[i:i + 3] for i in range(0, bw * step, step)])
        if bh > 0:
            rows.reverse()            # a positive height means the file is stored bottom row first
        return bw, abs(bh), rows
    try:
        with tempfile.TemporaryDirectory() as td:
            a, b = os.path.join(td, "app.bmp"), os.path.join(td, "src.bmp")
            r1 = subprocess.run(["/usr/bin/sips", "-s", "format", "bmp", big, "--out", a], capture_output=True, text=True)
            r2 = subprocess.run(["/usr/bin/sips", "-s", "format", "bmp", "-z", str(h), str(w), src, "--out", b], capture_output=True, text=True)
            if r1.returncode or r2.returncode:
                return f"FAIL  icon: could not read {os.path.basename(big)} with sips ({(r1.stderr + r2.stderr).strip()[:200]})"
            aw, ah, ap = bmp_rgb(a)
            bw_, bh_, bp = bmp_rgb(b)
        if (aw, ah) != (bw_, bh_):
            return f"FAIL  icon: sizes differ after scaling ({aw}x{ah} against {bw_}x{bh_})"
        tot = 0
        for ra, rb in zip(ap, bp):
            for pa, pb in zip(ra, rb):
                tot += (pa[0] - pb[0]) ** 2 + (pa[1] - pb[1]) ** 2 + (pa[2] - pb[2]) ** 2
        rmse = (tot / (aw * ah * 3)) ** 0.5 / 255
    except Exception as e:
        return f"FAIL  icon: could not compare {os.path.basename(big)} ({e})"
    where = f"{os.path.basename(big)} {w}x{h} vs {os.path.relpath(src, repo)} scaled down, RMSE {rmse:.4f}, limit {ICON_LIMIT}"
    if rmse <= ICON_LIMIT:
        return f"icon: ok: {label} ({where})"
    return f"FAIL  icon: not {label} ({where})"

FORAGE_ICON = os.path.join(repo, "FungiForage/Resources/ForageAssets.xcassets/AppIcon.appiconset/AppIcon-1024.png")
FRIENDS_ICON = os.path.join(repo, "FungiV5/Resources/Assets.xcassets/AppIcon.appiconset/AppIcon-1024.png")

# W1216: what Apple would refuse, or what must not leave this Mac. Apple's five "required reason" kinds, with the calls a built
# program shows (nm -u: the names it takes from the system).
REASONS = {"NSPrivacyAccessedAPICategoryUserDefaults": ["CA92.1"], "NSPrivacyAccessedAPICategorySystemBootTime": ["35F9.1"]}
CALLS = {"NSPrivacyAccessedAPICategoryUserDefaults": r"_OBJC_CLASS_\$_NSUserDefaults",
         "NSPrivacyAccessedAPICategorySystemBootTime": r"_mach_absolute_time",
         "NSPrivacyAccessedAPICategoryFileTimestamp": r"_(f?stat|lstat|fstatat|f?getattrlist|getattrlist(bulk|at)|NSFile(Creation|Modification)Date|NSURL(Creation|ContentModification)DateKey)",
         "NSPrivacyAccessedAPICategoryDiskSpace": r"_(f?statv?fs|NSFileSystem(Free)?Size|NSURLVolume(Available|Total)Capacity\w*)",
         "NSPrivacyAccessedAPICategoryActiveKeyboards": r"_OBJC_CLASS_\$_UITextInputMode"}
def upload_problems():
    out = []
    want = lambda good, yes, no: print("upload: " + yes) if good else out.append("FAIL  upload: " + no)
    want(platform == "iphoneos", "an iPhone build", f"a {kind} build, not an iPhone build")
    left = sorted(n for n in os.listdir(app) if n.endswith(".debug.dylib") or n in ("build-commit.txt", "__preview.dylib"))
    want(not left and config not in ("Debug", "Beta"), "Release: nothing of a test build in it", f"not a Release build: {config}, {' '.join(left) or 'no test files'}")
    want(not info.get("UIFileSharingEnabled") and not info.get("LSSupportsOpeningDocumentsInPlace"), "file sharing off", "the game's files are open to the Files app (a test build's setting)")
    try:
        with open(os.path.join(app, "PrivacyInfo.xcprivacy"), "rb") as f:
            rows = {r["NSPrivacyAccessedAPIType"]: r["NSPrivacyAccessedAPITypeReasons"] for r in plistlib.load(f)["NSPrivacyAccessedAPITypes"]}
    except (OSError, KeyError, ValueError) as e:
        rows = {}
        out.append(f"FAIL  upload: the privacy list cannot be read ({e!r})")
    for k, r in REASONS.items():
        want(rows.get(k) == r, f"privacy list: {k[28:]} {' '.join(r)}", f"privacy list: {k[28:]} is {rows.get(k, 'not on it')}, want {r}")
    names = set()
    for n in [info.get("CFBundleExecutable", "")] + [x for x in os.listdir(app) if x.endswith(".dylib")]:
        r = subprocess.run(["/usr/bin/xcrun", "nm", "-u", os.path.join(app, n)], capture_output=True, text=True)
        if r.returncode:
            out.append(f"FAIL  upload: cannot read the program {n}")
        names.update(x.split()[-1] for x in r.stdout.splitlines() if x.strip())
    want(len(names) > 100, f"the program was read: {len(names)} names from the system", f"only {len(names)} names read from the program")
    for k, pat in CALLS.items():
        hit = sorted(x for x in names if re.fullmatch(pat, x))
        if hit and k not in rows:
            out.append(f"FAIL  upload: the program calls {' '.join(hit[:4])} and the privacy list has no {k[28:]}")
    version, number = info.get("CFBundleShortVersionString", "?"), str(info.get("CFBundleVersion", "?"))
    m = re.search(r"\n  FungiForage:.*?MARKETING_VERSION: \"([^\"]+)\"", open(os.path.join(repo, "project.yml"), encoding="utf-8").read(), re.S)
    want(bool(m) and version == m.group(1), f"version {version}", f"version {version}, project.yml says {m.group(1) if m else 'nothing'}")
    want(re.fullmatch(r"[1-9]\d*", number) is not None, f"build number {number} (each upload needs a higher one than the last)", f"build number {number} is not a whole number")
    want(info.get("UIDeviceFamily") == [1], "iPhone only", f"device families {info.get('UIDeviceFamily')}, want iPhone alone")
    want(nbytes < LIMIT, f"{nbytes / 1e9:.2f} GB, under {LIMIT / 1e9:.1f}", f"{nbytes / 1e9:.2f} GB, Apple's limit is {LIMIT / 1e9:.1f}")
    return out

# W135: the forage rule (by bundle id, or --forage whatever the id)
FORAGE_ID = "com.thundergrouse.fungiforage"   # [p]
bundle_id = info.get("CFBundleIdentifier", "?")
if force_forage or bundle_id == FORAGE_ID:
    bad = []
    print(f"rule:   forage ({'--forage' if force_forage else 'bundle id'})")
    if bundle_id == FORAGE_ID:
        print(f"forage: bundle id ok: {bundle_id}")
    else:
        bad.append(f"FAIL  forage: bundle id {bundle_id}, want {FORAGE_ID}")
    name = info.get("CFBundleDisplayName", info.get("CFBundleName", "?"))
    if name == "Fungi Forage":
        print("forage: name ok: Fungi Forage")
    else:
        bad.append(f"FAIL  forage: name '{name}', want 'Fungi Forage'")
    allfiles = []
    for root, dirs, files in os.walk(app):
        dirs[:] = [d for d in dirs if d != "_CodeSignature"]
        for n in files + [d + "/" for d in dirs]:
            allfiles.append(os.path.relpath(os.path.join(root, n), app))
    stands = {"D1S1": "FungiForage/Stands/oregon_D1S1", "D1S2": "FungiForage/Stands/oregon_D1S2",
              "D1S3": "EngineLab/Resources/Engine/oregon_D1S3", "D5S2": "FungiForage/Stands/oregon_D5S2"}
    want_places = sorted(["cottage", "oregon_table_v2"] + ["oregon_" + s for s in stands])
    scenes = sorted(r for r in allfiles if r.endswith("_scene.json"))
    have_places = sorted(os.path.basename(r)[: -len("_scene.json")] for r in scenes)
    # W404: a scene file named by a ForayKinds row's `from` (a guest's source, e.g. the blue knight's oregon_D4S2) is a guest
    # file, not a place: no player opens it. The rows are read from the repo's ForayKinds.json. A stand no row names stays a place.
    guest_of = {}
    try:
        with open(os.path.join(repo, "FungiForage/Resources/Foray/ForayKinds.json")) as f:
            for rows in json.load(f).get("forests", {}).values():
                for r in rows:
                    src = r.get("from", "own")
                    if src != "own":
                        guest_of.setdefault(os.path.basename(src.rstrip("/")), set()).add(r.get("kind", "?"))
    except (OSError, ValueError) as e:
        bad.append(f"FAIL  forage: cannot read FungiForage/Resources/Foray/ForayKinds.json ({e})")
    guests = sorted(p for p in set(have_places) if p in guest_of and p not in want_places)
    if guests:
        print("guest files: " + " ".join(f"{g} ({', '.join(k.replace('_', ' ') for k in sorted(guest_of[g]))})" for g in guests))   # [p]
        have_places = [p for p in have_places if p not in guests]
    print(f"places ({len(have_places)}): " + " ".join(have_places))
    if have_places == want_places:
        print("forage: places ok: " + " ".join(have_places))
    else:
        extra = sorted(set(have_places) - set(want_places))
        miss = sorted(set(want_places) - set(have_places))
        bad.append(f"FAIL  forage: places differ: {len(extra)} not in Fungi Forage ({' '.join(extra[:8])}{' ...' if len(extra) > 8 else ''}), "
                   f"{len(miss)} missing ({' '.join(miss)})")
    for s in stands:
        r = f"oregon_{s}/oregon_{s}_scene.json"
        if f"oregon_{s}_scene.json" in [os.path.basename(x) for x in scenes] and r not in scenes:
            bad.append(f"FAIL  forage: stand {s} is not in its own folder oregon_{s}/")
    out_pats = ["yard_*", "yardpiece_*", "grad_lab*", "w22[023]_*", "grow_*", "nordmarka*", "alder_creek*", "fern_try/",
                "*_r7try*", "*.storekit", "mycelium_*", "floor_try/"]
    left = sorted(r for r in allfiles if any(fnmatch.fnmatch(os.path.basename(r.rstrip("/")) + ("/" if r.endswith("/") else ""), p) for p in out_pats))
    if left:
        bad.append(f"FAIL  forage: {len(left)} left-out things in the app: " + " ".join(left[:8]) + (" ..." if len(left) > 8 else ""))
    else:
        print("forage: nothing left out is in the app (yard, lab, grow rooms, Nordmarka, alder creek, fern_try, golden try, mycelium, StoreKit)")
    # byte for byte: every stand file in its folder, the table, the cottage and the locked look at the top level
    pairs = []
    for s, src in stands.items():
        d = os.path.join(repo, src)
        if os.path.isdir(d):
            pairs += [(f"oregon_{s}/{n}", os.path.join(d, n)) for n in sorted(os.listdir(d)) if not n.startswith(".")]
    for rel in ["EngineLab/Resources/Engine/oregon_table/oregon_table_v2_scene.json", "EngineLab/Resources/Engine/oregon_table/oregon_table_v2.usdz",
                "EngineLab/Resources/Engine/cottage/cottage_scene.json", "EngineLab/Resources/Engine/cottage/cottage_patch.usdz",
                "Kit/Resources/Materials/Baked.usda"]:
        pairs.append((os.path.basename(rel), os.path.join(repo, rel)))
    fok = fmiss = fchg = 0
    for inapp, src in pairs:
        q = os.path.join(app, inapp)
        if not os.path.isfile(q):
            fmiss += 1
            bad.append(f"FAIL  forage: missing  {inapp}")
        elif sha(q) != sha(src):
            fchg += 1
            bad.append(f"FAIL  forage: changed  {inapp}  (sha256 differs from {os.path.relpath(src, repo)})")
        else:
            fok += 1
    print(f"forage art: {fok} match, {fmiss} missing, {fchg} changed (stand folders, Oregon table, cottage, Baked.usda)")
    # W161: the ten Fieldbook portraits, Portraits/<id>.png, byte for byte against FungiForage/Resources/Portraits
    pdir = os.path.join(repo, PORTRAITS)
    pok = pmiss = pchg = 0
    for n in sorted(x for x in os.listdir(pdir) if x.endswith(".png")) if os.path.isdir(pdir) else []:
        q = os.path.join(app, "Portraits", n)
        if not os.path.isfile(q):
            pmiss += 1
            bad.append(f"FAIL  forage: missing  Portraits/{n}")
        elif sha(q) != sha(os.path.join(pdir, n)):
            pchg += 1
            bad.append(f"FAIL  forage: changed  Portraits/{n}  (sha256 differs from {PORTRAITS}/{n})")
        else:
            pok += 1
    if pok + pmiss + pchg == 0:
        bad.append(f"FAIL  forage: no portraits in {PORTRAITS}")
    print(f"forage portraits: {pok} match, {pmiss} missing, {pchg} changed (Fieldbook portraits)")
    il = icon_check(FORAGE_ICON, "try 4 (Fungi Forage's icon)")
    if il.startswith("FAIL"):
        bad.append(il)
    else:
        print(il)
    if archive:
        up = upload_problems()
        print(f"upload: {len(up)} problem{'s' if len(up) != 1 else ''}")
        bad += up
    for b in bad:
        print(b)
    if bad or size_over:
        print(f"RESULT: FAIL ({'upload' if archive else 'forage'} rule: {len(bad)} problem{'s' if len(bad) != 1 else ''}{', size' if size_over else ''})")
        sys.exit(1)
    print(f"RESULT: OK ({'ready to upload' if archive else 'forage'})")
    sys.exit(0)

# index the app's files by name (art is loose at the top level; name matching also covers folders)
byname = {}
for root, dirs, files in os.walk(app):
    dirs[:] = [d for d in dirs if d not in ("_CodeSignature", "floor_try", "fern_try")]   # W104, W106: try folders are checked by path below
    for n in files:
        byname.setdefault(n, []).append(os.path.join(root, n))

places = sorted(n[: -len("_scene.json")] for n in byname if n.endswith("_scene.json"))
print(f"places ({len(places)}): " + " ".join(places))

# W246 (RESULT-W207 line 18): on a Beta build the Oregon stands in the app (oregon_<D#S#>_scene.json; the tables are
# not stands) must equal GameStore.showcaseStands, read from FungiV5/Sources/GameStore.swift. Debug has all 27.
stands_bad = False
if config == "Beta":
    have = {m.group(1) for p in places for m in [re.fullmatch(r"oregon_(D\d+S\d+)", p)] if m}
    want = set()
    try:
        for ln in open(os.path.join(repo, "FungiV5/Sources/GameStore.swift"), encoding="utf-8"):
            if re.search(r"static let showcaseStands", ln):
                want = set(re.findall(r'"(D\d+S\d+)"', ln))
                break
    except OSError:
        pass
    if not want:
        stands_bad = True
        print("FAIL  stands: could not read GameStore.showcaseStands (showcase list empty)")
    elif have == want:
        print(f"stands: {len(have)} Beta stands match GameStore.showcaseStands: " + " ".join(sorted(have)))
    else:
        stands_bad = True
        for sid in sorted(want - have):
            print(f"FAIL  stands: showcase stand {sid} is missing from the Beta app")
        for sid in sorted(have - want):
            print(f"FAIL  stands: {sid} is in the Beta app but not a showcase stand (GameStore.showcaseStands)")

# what project.yml ships in FungiV5: (source path, includes, excludes)
ship = []
try:
    lines = open(os.path.join(repo, "project.yml"), encoding="utf-8").read().splitlines()
except OSError:
    lines = []
inside, cur = False, None
globs = lambda s: re.findall(r'"([^"]+)"', s)
for ln in lines:
    if re.match(r"^  \S", ln):
        inside = ln.strip().startswith("FungiV5:")
        continue
    if not inside:
        continue
    m = re.match(r"^\s*- path:\s*(\S+)", ln)
    if m:
        cur = {"path": m.group(1).rstrip("/"), "inc": [], "exc": []}
        ship.append(cur)
    elif cur and re.match(r"^\s*includes:", ln):
        cur["inc"] = globs(ln)
    elif cur and re.match(r"^\s*excludes:", ln):
        cur["exc"] = globs(ln)

# W207: a config's EXCLUDED_SOURCE_FILE_NAMES in FungiV5 (the Beta config leaves 18 stands' art out on purpose)
config_excl = []
inside, cfg = False, None
for ln in lines:
    if re.match(r"^  \S", ln):
        inside = ln.strip().startswith("FungiV5:")
        continue
    if not inside:
        continue
    m = re.match(r"^        (\w+):\s*$", ln)
    if m:
        cfg = m.group(1)
        continue
    m = re.match(r"^\s+EXCLUDED_SOURCE_FILE_NAMES:\s*\"?([^\"#]*)", ln)
    if m and cfg == config:
        config_excl += m.group(1).split()
if config_excl:
    print(f"left out in {config}: " + " ".join(config_excl))

def shipped(rel):  # rel = "folder/file" under EngineLab/Resources/Engine
    src = "EngineLab/Resources/Engine/" + rel
    d, n = os.path.split(src)
    if any(fnmatch.fnmatch(n, g) for g in config_excl):
        return False
    for e in ship:
        if e["path"] == src:
            return True
        if e["path"] == d or src.startswith(e["path"] + "/"):
            inc = (not e["inc"]) or any(fnmatch.fnmatch(n, g) for g in e["inc"])
            if inc and not any(fnmatch.fnmatch(n, g) for g in e["exc"]):
                return True
    return False

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()

lists = sorted(n for n in os.listdir(engine) if n.endswith(".sha256"))
ok = missing = changed = skipped = 0
problems = []
for ls in lists:
    for ln in open(os.path.join(engine, ls), encoding="utf-8"):
        parts = ln.rstrip("\n").split("  ", 1)
        if len(parts) != 2:
            continue
        want, rel = parts[0].strip(), parts[1].strip()
        name = os.path.basename(rel)
        if not shipped(rel):
            skipped += 1
            continue
        found = byname.get(name, [])
        if not found:
            missing += 1
            problems.append(f"FAIL  missing  {name}  ({ls}: {rel})")
        elif all(sha(p) != want for p in found):
            changed += 1
            problems.append(f"FAIL  changed  {name}  ({ls}: {rel}, sha256 differs)")
        else:
            ok += 1

print(f"art:    {ok} match, {missing} missing, {changed} changed, {skipped} listed but not shipped in FungiV5 "
      f"(lists: {', '.join(lists)})")
# W104: the green floor try folder; W106: W109d's fern floor folder fern_try. Each by path, against its own list
floor_bad = False
for tryname in ("floor_try", "fern_try"):
    floor_list = os.path.join(repo, f"FungiV5/Resources/{tryname}.sha256")
    floor_dir = os.path.join(app, tryname)
    if not os.path.exists(floor_list):
        continue
    if tryname in config_excl:
        if os.path.exists(floor_dir):
            floor_bad = True
            print(f"FAIL  {tryname}: left out in {config} but in the app ({floor_dir})")
        else:
            print(f"{tryname}: left out (not shipped)")
    else:
        fok = fmiss = fchg = 0
        for ln in open(floor_list, encoding="utf-8"):
            parts = ln.rstrip("\n").split("  ", 1)
            if len(parts) != 2:
                continue
            q = os.path.join(floor_dir, parts[1].strip())
            if not os.path.isfile(q):
                fmiss += 1
                problems.append(f"FAIL  missing  {tryname}/{parts[1].strip()}")
            elif sha(q) != parts[0].strip():
                fchg += 1
                problems.append(f"FAIL  changed  {tryname}/{parts[1].strip()}")
            else:
                fok += 1
        print(f"{tryname}: {fok} match, {fmiss} missing, {fchg} changed")
        floor_bad = floor_bad or bool(fmiss or fchg)

# W161: nothing of Fungi Forage in Fungi Forage: no Fieldbook portrait (Portraits/<id>.png, or a file named like one)
forage_names = set(os.listdir(os.path.join(repo, PORTRAITS))) if os.path.isdir(os.path.join(repo, PORTRAITS)) else set()
in_friends = sorted(os.path.relpath(q, app) for n, qs in byname.items() for q in qs
                    if os.path.relpath(q, app).startswith("Portraits/") or (n in forage_names and n.endswith(".png")))
for r in in_friends:
    problems.append(f"FAIL  Fungi Forage's portrait in Fungi Forage  {r}")
print(f"forage-only: {len(in_friends)} Fieldbook portraits in Fungi Forage (want 0)")

icon_line = icon_check(FRIENDS_ICON, "Fungi Forage' own icon")
icon_bad = icon_line.startswith("FAIL")
if icon_bad:
    problems.append(icon_line)
else:
    print(icon_line)
for p in problems:
    print(p)
if in_friends:
    print("RESULT: FAIL (Fungi Forage's portraits in Fungi Forage)")
    sys.exit(1)
if icon_bad:
    print("RESULT: FAIL (icon)")
    sys.exit(1)
if floor_bad:
    print("RESULT: FAIL (try folder)")
    sys.exit(1)
if size_over:
    print(f"RESULT: FAIL (base app at or over {LIMIT / 1e9:.1f} GB)")
    sys.exit(1)
if stands_bad:
    print("RESULT: FAIL (Beta stands differ from GameStore.showcaseStands)")
    sys.exit(1)
if missing or changed:
    print(f"RESULT: FAIL ({missing} missing, {changed} changed)")
    sys.exit(1)
if ok == 0:
    print("RESULT: FAIL (no listed art found in the app)")
    sys.exit(1)
print("RESULT: OK")
PY
