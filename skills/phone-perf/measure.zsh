#!/bin/zsh
# measure.zsh - V5 card W3: one Instruments recording of EngineLab on the iPhone for one mode, plus a text summary.
#   zsh measure.zsh <A|B> <device id> <out folder> [seconds]      (seconds default 90; MacBook only, phone attached)
#   zsh measure.zsh --parse <trace> <out folder>                  (re-summarise an existing .trace; no phone needed)
# Launches EngineLab on the phone (mode A gets the -modeA launch argument), records the "Animation Hitches" template
# plus the RealityKit Frames / RealityKit Metrics instruments while Luke runs the fixed route by hand
# (View 0 -> View 1 -> View 2 -> Bracket -> Pick -> Put back, 3 times), then exports the hitch and frame tables with
# `xctrace export` and writes <out>/mode<X>_summary.txt. Numbers it can't get are written "not measured".
# Holds the one-heavy-job lock. Does nothing without a device id.
set -u
# W27: APP=FungiV5 measures the demo app; the first argument is then a free label (e.g. D1S1, map, lab).
PROC=${APP:-EngineLab}
[[ $PROC == FungiV5 ]] && BUNDLE=com.thundergrouse.fungifriends || BUNDLE=com.thundergrouse.enginelab
LOCK="$HOME/YOUR-FOLDER/Mushroom-Game/app/.claude/skills/fungi-game-check/scripts/lock.zsh"

usage() {
  print "usage: zsh measure.zsh <A|B> <device id> <out folder> [seconds]"
  print "       zsh measure.zsh --parse <trace> <out folder>"
  print "device id: from 'xcrun devicectl list devices' (the iPhone 17 Pro row). Nothing was run."
  exit 2
}

# summarise <trace> <out> <label>: export the tables and write the summary text
summarise() {
  local trace=$1 out=$2 label=$3 s
  for s in hitches displayed-surfaces-per-second displayed-surfaces-interval; do
    xcrun xctrace export "$trace" --xpath "/trace-toc/run[@number=\"1\"]/data/table[@schema=\"$s\"]" \
      --output "$out/${label}_$s.xml" >/dev/null 2>&1 || print "export failed: $s" >&2
  done
  xcrun xctrace export "$trace" --toc --output "$out/${label}_toc.xml" >/dev/null 2>&1
  python3 -I - "$out" "$label" "$PROC" > "$out/${label}_summary.txt" <<'PY'
import sys, statistics, xml.etree.ElementTree as ET
from pathlib import Path
out, label, proc = Path(sys.argv[1]), sys.argv[2], sys.argv[3]

def rows(schema):
    """Rows of one exported xctrace table as lists of (mnemonic, raw text, fmt); resolves id/ref sharing."""
    p = out / f"{label}_{schema}.xml"
    if not p.exists() or p.stat().st_size == 0: return None
    try: root = ET.parse(p).getroot()
    except ET.ParseError: return None
    cols = [m.text for m in root.iter("mnemonic")]
    ids, res = {}, []
    for r in root.iter("row"):
        vals = {}
        for i, el in enumerate(list(r)):
            if el.tag == "sentinel": v = (None, None)
            elif "ref" in el.attrib: v = ids.get(el.attrib["ref"], (None, None))
            else:
                v = ((el.text or "").strip(), el.attrib.get("fmt", ""))
                if "id" in el.attrib: ids[el.attrib["id"]] = v
                for sub in el.iter():   # nested ids (e.g. a process holds a pid) can be referenced later
                    if sub is not el and "id" in sub.attrib: ids[sub.attrib["id"]] = ((sub.text or "").strip(), sub.attrib.get("fmt", ""))
            if i < len(cols): vals[cols[i]] = v
        res.append(vals)
    return res

def num(v):
    try: return float(v[0])
    except (TypeError, ValueError): return None

NM = "not measured"
lines = [f"trace summary: {label}"]
h = rows("hitches")
if h is None:
    lines += [f"hitches count: {NM}", f"hitches total ms: {NM}", f"app hitches count: {NM}", f"app hitches total ms: {NM}"]
else:
    d = [num(r.get("duration")) or 0 for r in h]
    app = [num(r.get("duration")) or 0 for r in h if proc in (r.get("process", (None, ""))[1] or "")]
    lines += [f"hitches count: {len(d)}", f"hitches total ms: {sum(d)/1e6:.1f}",
              f"app hitches count: {len(app)}", f"app hitches total ms: {sum(app)/1e6:.1f}"]

def busiest(rs):
    by = {}
    for r in rs: by.setdefault(r.get("display-name", (None, ""))[0], []).append(r)
    return max(by.items(), key=lambda kv: len(kv[1])) if by else (None, [])

ps = rows("displayed-surfaces-per-second")
if not ps:
    lines.append(f"median fps (surface swaps per second): {NM}")
else:
    disp, rs = busiest(ps)
    c = [num(r.get("count")) for r in rs if num(r.get("count")) is not None]
    lines.append(f"median fps (surface swaps per second, display {disp}): {statistics.median(c):.0f}" if c else f"median fps: {NM}")
iv = rows("displayed-surfaces-interval")
if not iv:
    lines.append(f"worst 1% frame time ms: {NM}")
else:
    disp, rs = busiest(iv)
    d = sorted(num(r.get("duration")) for r in rs if num(r.get("duration")) is not None)
    if len(d) >= 100:
        lines.append(f"worst 1% frame time ms (99th percentile of {len(d)} frames, display {disp}): {d[int(len(d)*0.99)]/1e6:.1f}")
    else:
        lines.append(f"worst 1% frame time ms: {NM} (only {len(d)} frames)")
print("\n".join(lines))
PY
  cat "$out/${label}_summary.txt"
}

if [[ ${1:-} == --parse ]]; then
  [[ -n ${2:-} && -n ${3:-} && -d ${2} ]] || usage
  mkdir -p "$3"; summarise "$2" "$3" "$(basename "${2%.trace}")"; exit 0
fi

MODE=${1:-}; DEV=${2:-}; OUT=${3:-}; SECS=${4:-90}
[[ -n $MODE && -n $DEV && -n $OUT ]] || usage
[[ $PROC == EngineLab && $MODE != A && $MODE != B ]] && usage
[[ $SECS == <-> ]] || usage
mkdir -p "$OUT"
[[ $PROC == EngineLab ]] && LABEL="mode$MODE" || LABEL="$MODE"; TRACE="$OUT/$LABEL.trace"
[[ -e $TRACE ]] && { print "$TRACE already exists; use a new out folder."; exit 2; }

ARGS=(); [[ $PROC == EngineLab && $MODE == A ]] && ARGS=(-modeA)
print "1/3 launching $PROC $LABEL on $DEV (sound: EngineLab plays none; keep the phone on silent anyway)"
xcrun devicectl device process launch --device "$DEV" --terminate-existing "$BUNDLE" -- $ARGS || { print "FAIL launch"; exit 1; }
print "    wait for the overlay to show 'load N s', then note load and mem. Recording starts in 10 s."
sleep 10

print "2/3 recording $SECS s. Run the route now, 3 times: View 0, View 1, View 2, Bracket, Pick, Put back."
print "    Tap the next button as soon as each glide stops."
FGC_WAIT=120 zsh "$LOCK" run "w3-phone-$LABEL" \
  xcrun xctrace record --template 'Animation Hitches' --instrument 'RealityKit Frames' --instrument 'RealityKit Metrics' \
    --device "$DEV" --attach "$PROC" --time-limit "${SECS}s" --no-prompt --output "$TRACE" \
  || { print "FAIL xctrace record (trace, if any: $TRACE)"; exit 1; }

print "3/3 exporting"
summarise "$TRACE" "$OUT" "$LABEL"
print "done: $OUT/${LABEL}_summary.txt  (open $TRACE in Instruments to look at single hitches)"
