# build2.py
# 03 Dec 2026 v2
#
# v2 - Hold each screen on a clean frame just before its crossfade, not on
#   the cue time (which falls mid-fade and froze two screens on top of each
#   other). The fade itself then plays straight on into the next screen.
#
# Website voice-over, second way (Graeme, 3 Dec: "it sounds like you're
# chopping off the vocals"). The voice is one unbroken take and is never
# trimmed or sped up. It is only split in the middle of the pauses between
# lines. Each screen of the video is held (last frame frozen) until the coach
# has finished talking about it, so the video gets longer instead.
#
# Usage (from the website folder): python3 build2.py <name> <take.mp3> <cues.json> <script.json> <out_dir>
# Writes <out_dir>/<name>.mp4 and <out_dir>/<name>.vtt (every spoken word).
import json, re, subprocess, sys

name, mp3, cues_p, script_p, out = sys.argv[1:6]
c = json.load(open(cues_p))[name]
lines = json.load(open(script_p))[name]
cues, vdur, path = c["cues"], c["dur"], c["path"]
n = len(lines)
assert n == len(cues)

def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)

def dur(f):
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]).stdout)

D = dur(mp3)
err = run(["ffmpeg", "-i", mp3, "-af", "silencedetect=n=-40dB:d=0.3", "-f", "null", "-"]).stderr
starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", err)]
ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", err)]
sil = [(s, e) for s, e in zip(starts, ends) if s > 0.2 and e < D - 0.2]

# Pick the n-1 pauses that best fit where each line should end, favouring the long
# pauses the script asked for (1 s between lines).
chars = [len(l) for l in lines]
tot = sum(chars)
speech = D - sum(e - s for s, e in sil)
exp = []
acc = 0
for ch in chars[:-1]:
    acc += ch
    exp.append(acc / tot * speech)

def speech_before(t):
    return t - sum(min(e, t) - s for s, e in sil if s < t)

INF = 1e9
m = len(sil)
k = n - 1
if k:
    assert m >= k, f"{name}: only {m} pauses for {k} line breaks"
    best = [[INF] * m for _ in range(k)]
    back = [[-1] * m for _ in range(k)]
    for j in range(m):
        s, e = sil[j]
        cost = lambda i: abs(speech_before(s) - exp[i]) - 3.0 * (e - s)
        if j >= 0:
            best[0][j] = cost(0)
        for i in range(1, k):
            for p in range(j):
                if best[i - 1][p] + cost(i) < best[i][j]:
                    best[i][j] = best[i - 1][p] + cost(i)
                    back[i][j] = p
    j = min(range(m), key=lambda j: best[k - 1][j])
    picks = []
    for i in range(k - 1, -1, -1):
        picks.append(j)
        j = back[i][j]
    picks.reverse()
    bounds = [(sil[j][0] + sil[j][1]) / 2 for j in picks]
else:
    bounds = []

LEAD, TAIL = 0.4, 0.8
cuts = [0.0] + bounds + [D]
alen = [cuts[i + 1] - cuts[i] for i in range(n)]
alen[0] += LEAD
alen[-1] += TAIL
vseg = []
for i, (s, e, _) in enumerate(cues):
    e = vdur if i == n - 1 else cues[i + 1][0]
    vseg.append((s, e))
T = [max(e - s, a) for (s, e), a in zip(vseg, alen)]

# Frame-to-frame change, to find where each crossfade starts.
probe = run(["ffmpeg", "-loglevel", "error", "-i", path, "-vf",
             "scale=180:-1,format=gray,tblend=all_mode=difference,signalstats,metadata=print:key=lavfi.signalstats.YAVG:file=-",
             "-f", "null", "-"]).stdout
times = [float(x) for x in re.findall(r"pts_time:([\d.]+)", probe)]
vals = [float(x) for x in re.findall(r"YAVG=([\d.]+)", probe)]
diff = list(zip(times, vals))
def clean_before(e):
    # last still moment (4 quiet frames in a row) in the 2.5 s before e
    quiet = [t for t, v in diff if e - 2.5 <= t <= e + 0.05]
    vals_ = {t: v for t, v in diff}
    best = None
    for t in quiet:
        win = [v for tt, v in diff if t - 0.14 <= tt <= t]
        if len(win) >= 4 and max(win) < 0.05 and t <= e:
            best = t
    return (best - 0.04) if best is not None else e - 0.25
HOLD = [clean_before(e) if i < n - 1 else e for i, (s, e) in enumerate(vseg)]

# Video: each screen's own frames, then its last frame held for the rest.
fv, fa, cat = [], [], ""
for i, ((s, e), t) in enumerate(zip(vseg, T)):
    hold = t - (e - s)
    h = max(s + 0.1, min(HOLD[i], e))
    fv.append(f"[0:v]trim=start={s:.3f}:end={h:.3f},setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration={hold:.3f}[p{i}];"
              f"[0:v]trim=start={h:.3f}:end={e:.3f},setpts=PTS-STARTPTS[q{i}];[p{i}][q{i}]concat=n=2:v=1:a=0[v{i}]")
    a0, a1 = cuts[i], cuts[i + 1]
    pre = f"adelay={int(LEAD*1000)}," if i == 0 else ""
    fa.append(f"[1:a]atrim=start={a0:.3f}:end={a1:.3f},asetpts=PTS-STARTPTS,{pre}apad=whole_dur={t:.3f}[a{i}]")
    cat += f"[v{i}][a{i}]"
graph = ";".join(fv + fa) + f";{cat}concat=n={n}:v=1:a=1[v][a0];[a0]loudnorm=I=-16:TP=-1.5:LRA=11,aresample=44100[a]"
o = f"{out}/{name}.mp4"
r = run(["ffmpeg", "-y", "-loglevel", "error", "-i", path, "-i", mp3, "-filter_complex", graph,
         "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "96k", "-ac", "1", "-movflags", "+faststart", o])
assert r.returncode == 0, r.stderr

def ts(x):
    h, x = divmod(x, 3600)
    mi, x = divmod(x, 60)
    return f"{int(h):02d}:{int(mi):02d}:{x:06.3f}"
vtt = ["WEBVTT", ""]
t0 = 0.0
for i, (line, t) in enumerate(zip(lines, T)):
    vtt += [str(i + 1), f"{ts(t0)} --> {ts(t0 + t)}", line, ""]
    t0 += t
open(f"{out}/{name}.vtt", "w").write("\n".join(vtt))
fit = " ".join(f"{a:.1f}/{e-s:.1f}" for a, (s, e) in zip(alen, vseg))
print(f"{name}: {vdur:.1f}s -> {sum(T):.1f}s | holds " + " ".join(f"{e-h:.2f}" for h, (s, e) in zip(HOLD, vseg)))
