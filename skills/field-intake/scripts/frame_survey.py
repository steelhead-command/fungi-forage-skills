#!/usr/bin/env python3
"""frame_survey.py (field-intake, W1070): a video -> a blur score for every frame, and the sharpest frames.

  python3 -I frame_survey.py VIDEO --out DIR [--n 6] [--gap 1.0] [--scale PX,METRES,"what the cue is"]

  --n      how many frames to keep (default 6)
  --gap    the kept frames are at least this many seconds apart (default 1.0), so they are not six neighbours
  --scale  a scale cue measured in one kept frame: its length in dots, its real length in metres, what it is.
           Only then is px per metre printed. With no cue the survey prints "no scale" and never guesses.

Blur score = the variance of the Laplacian of the frame's brightness, at the frame's own size (each dot's
Laplacian held to -128..127, which only tames the few hardest edges). Higher = sharper.
It compares frames of ONE video with each other. It is not a sharpness in px per metre and it does not compare
two videos fairly (more detail in view also raises it).

Reads the video through ffmpeg (never changes it). Writes into DIR only: survey.csv (every frame), the kept frames
as JPEG at quality 95 without colour thinning, sharpest.json and sharpest-sheet.jpg.
These frames are for judging colour and shade. They are not textures: a texture needs Luke's yes (V268).
Memory: one frame at a time, plus the best frame of each second (about 3 MB each at 720 x 1280).
Needs only PIL, so it runs as `python3 -I` (numpy sits in the user folder on this Mac and -I does not see it).
"""
import csv, json, os, statistics, subprocess, sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageStat

FFMPEG, FFPROBE = "/opt/homebrew/bin/ffmpeg", "/opt/homebrew/bin/ffprobe"


def font(size):
    for p in ("/System/Library/Fonts/Helvetica.ttc", "/System/Library/Fonts/Supplemental/Arial.ttf"):
        try:
            return ImageFont.truetype(p, size)
        except OSError:
            pass
    return ImageFont.load_default()


def probe(video):
    out = subprocess.run([FFPROBE, "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=width,height,avg_frame_rate,nb_frames,duration:stream_side_data=rotation",
                          "-of", "json", video], capture_output=True, text=True, check=True).stdout
    s = json.loads(out)["streams"][0]
    rot = 0
    for sd in s.get("side_data_list", []):
        rot = int(sd.get("rotation", 0) or 0)
    w, h = int(s["width"]), int(s["height"])
    if abs(rot) % 180 == 90:
        w, h = h, w  # ffmpeg turns the frames upright on its own
    a, b = s["avg_frame_rate"].split("/")
    return w, h, float(a) / float(b), float(s.get("duration", 0) or 0), int(s.get("nb_frames", 0) or 0)


LAPLACE = ImageFilter.Kernel((3, 3), [0, 1, 0, 1, -4, 1, 0, 1, 0], scale=1, offset=128)


def blur_score(im):
    g = im.convert("L").filter(LAPLACE)
    return float(ImageStat.Stat(g.crop((1, 1, g.width - 1, g.height - 1))).var[0])


def main(argv):
    if len(argv) < 3 or "--out" not in argv:
        print(__doc__)
        return 2
    video = argv[0]
    opt = lambda k, d=None: argv[argv.index(k) + 1] if k in argv else d
    out, n, gap, scale = opt("--out"), int(opt("--n", 6)), float(opt("--gap", 1.0)), opt("--scale")
    os.makedirs(out, exist_ok=True)
    w, h, rate, dur, frames = probe(video)
    fps = int(round(rate))
    print("%s: %d x %d upright, %.2f s, %d frames, about %d a second" % (os.path.basename(video), w, h, dur, frames, fps))
    p = subprocess.Popen([FFMPEG, "-v", "error", "-nostdin", "-i", video, "-vf", "fps=%d" % fps, "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    size, scores, best = w * h * 3, [], {}  # best: second -> (score, index, frame bytes)
    i = 0
    while True:
        buf = p.stdout.read(size)
        if len(buf) < size:
            break
        s = blur_score(Image.frombytes("RGB", (w, h), buf))
        scores.append(s)
        sec = int(i / fps)
        if sec not in best or s > best[sec][0]:
            best[sec] = (s, i, buf)
        i += 1
    p.wait()
    if not scores:
        print("CANNOT RUN: ffmpeg gave no frames")
        return 2
    with open(os.path.join(out, "survey.csv"), "w", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(["frame", "seconds", "blur_score"])
        for k, s in enumerate(scores):
            wr.writerow([k, "%.3f" % (k / fps), "%.1f" % s])
    med, lo, hi = statistics.median(scores), min(scores), max(scores)
    soft = sum(1 for s in scores if s < hi / 2) / len(scores)
    kept = []
    for s, k, buf in sorted(best.values(), key=lambda t: -t[0]):
        if all(abs(k - kk) / fps >= gap for _, kk, _ in kept):
            kept.append((s, k, buf))
        if len(kept) == n:
            break
    kept.sort(key=lambda t: t[1])
    rank = {k: r + 1 for r, (s, k, _) in enumerate(sorted(kept, key=lambda t: -t[0]))}
    rows = []
    for s, k, buf in kept:
        name = "frame-t%05.2fs.jpg" % (k / fps)
        Image.frombytes("RGB", (w, h), buf).save(os.path.join(out, name), quality=95, subsampling=0)
        rows.append({"file": name, "seconds": round(k / fps, 2), "frame": k, "blur_score": round(s, 1),
                     "rank": rank[k], "times_the_median": round(s / med, 2) if med else None})
    px_m = None
    if scale:
        px, metres, what = scale.split(",", 2)
        px_m = float(px) / float(metres)
    info = {"video": os.path.basename(video), "upright_size": [w, h], "seconds": round(dur, 2), "frames_scored": len(scores),
            "blur_score": "variance of the Laplacian of brightness (held to -128..127), frame's own size; higher = sharper; one video only",
            "median": round(med, 1), "lowest": round(lo, 1), "highest": round(hi, 1),
            "share_of_frames_under_half_the_best": round(soft, 3),
            "sharpest": rows,
            "px_per_metre": px_m if px_m else "no scale (no cue of known size in view)",
            "use": "colour and shade only; not a texture source without Luke's yes (V268)"}
    json.dump(info, open(os.path.join(out, "sharpest.json"), "w"), indent=1)
    # the sheet
    th = 520
    tw = int(w * th / h)
    sheet = Image.new("RGB", (len(rows) * (tw + 8) + 8, th + 62), (24, 24, 24))
    d = ImageDraw.Draw(sheet)
    for j, r in enumerate(rows):
        im = Image.open(os.path.join(out, r["file"])).resize((tw, th), Image.LANCZOS)
        x = 8 + j * (tw + 8)
        sheet.paste(im, (x, 8))
        d.text((x, th + 12), "%.2f s   blur score %.0f" % (r["seconds"], r["blur_score"]), fill=(255, 255, 255), font=font(19))
        d.text((x, th + 36), "rank %d   %.1f x the median" % (r["rank"], r["times_the_median"]), fill=(200, 200, 200), font=font(16))
    sheet.save(os.path.join(out, "sharpest-sheet.jpg"), quality=88)
    print("blur score over %d frames: lowest %.0f, median %.0f, highest %.0f; %.0f %% of frames score under half the best"
          % (len(scores), lo, med, hi, 100 * soft))
    print("the %d sharpest, at least %.1f s apart:" % (len(rows), gap))
    for r in rows:
        print("  %6.2f s  blur score %7.1f  (rank %d, %.1f x the median)  %s" % (r["seconds"], r["blur_score"], r["rank"],
                                                                              r["times_the_median"], r["file"]))
    print("source sharpness: %s" % ("%.0f px per metre (cue: %s)" % (px_m, scale.split(",", 2)[2]) if px_m else
                                    "no scale: nothing of known size is in view, so px per metre is not stated"))
    print("wrote %s" % out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
