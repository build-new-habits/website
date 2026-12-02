# tools/home-videos/build_home_videos.py
# 2 Dec 2026 v3
#
# v3 - Graeme, 2 Dec 2026: reading a heading while watching the screen was too
#   much, the videos went too fast, and the screens were too small.
#   - The app screen now fills the frame (680 of 720 px wide); the heading is
#     gone. The coach's words (video_spec.json "say") are burned in as
#     captions under the screen, two lines at a time.
#   - Each screen stays up for as long as its words take: the length of the
#     coach's recorded clip when there is one, otherwise a calm reading pace.
#   - With --audio DIR, clips named <video>_<n>.mp3 (n from 1) are laid under
#     their screens and the video has sound. Without them it is silent.
#   - Writes <video>.vtt (captions to switch on) and <video>.txt (the
#     transcript to download) beside each video.
# v2 - Remade for Home as it was on 2 Dec 2026.
#
# Builds the 12 Alongside: Home videos from screens captured in guest mode
# (capture_home_screens.py). Run, from the website folder:
#   python3 tools/home-videos/build_home_videos.py SHOTS OUT tools/home-videos/video_spec.json FONTS [--audio DIR] [names...]
# FONTS holds TrueType copies of assets/fonts (fontTools can convert them).
import sys, subprocess, os, json, re
from PIL import Image, ImageDraw, ImageFont

args = sys.argv[1:]
AUDIO = None
if '--audio' in args:
    i = args.index('--audio'); AUDIO = args[i + 1]; del args[i:i + 2]
SHOTS, OUT, SPEC, FONTS = args[:4]
ONLY = args[4:]
W, H = 720, 1280
BG, INK, INK2, GREEN, LINE = (246, 244, 238), (28, 38, 32), (78, 90, 82), (43, 102, 73), (210, 206, 196)
serif = lambda s: ImageFont.truetype(os.path.join(FONTS, 'newsreader-latin-500-normal.ttf'), s)
semi = lambda s: ImageFont.truetype(os.path.join(FONTS, 'inter-latin-600-normal.ttf'), s)
VERSION = 'Alongside: Home  ·  2 Dec 2026 v3'
SCREEN_X, SCREEN_Y, SCREEN_W, SCREEN_B = 20, 88, 680, 1112   # the app screen's box
CAP_FONT, CAP_LH, CAP_W = semi(32), 44, 660                  # captions under it
PACE, LEAD, TAIL, MIN_SECS = 2.4, 0.4, 0.8, 3.5               # words a second without audio; pauses

def wrap(d, text, font, maxw):
    words, lines, cur = text.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=font) <= maxw: cur = t
        else: lines.append(cur); cur = w
    lines.append(cur); return lines

def chunks(text):
    """The coach's line, cut into captions of at most two lines, never across a sentence."""
    d = ImageDraw.Draw(Image.new('RGB', (10, 10)))
    out = []
    for sentence in re.split(r'(?<=[.?!])\s+', text.strip()):
        lines = wrap(d, sentence, CAP_FONT, CAP_W)
        for k in range(0, len(lines), 2): out.append(lines[k:k + 2])
    return out

def top_strip(d, tier, i, n):
    label = 'Free' if tier == 'free' else 'Hearth'
    f = semi(26); tw = d.textlength(label, font=f)
    if tier == 'hearth':
        d.rounded_rectangle((20, 22, 20 + tw + 36, 68), 23, fill=GREEN); d.text((38, 30), label, font=f, fill=(255, 255, 255))
    else:
        d.rounded_rectangle((20, 22, 20 + tw + 36, 68), 23, outline=GREEN, width=3); d.text((38, 30), label, font=f, fill=GREEN)
    d.text((20 + tw + 52, 34), 'Example screens', font=semi(21), fill=INK2)
    for k in range(n):
        x = W - 30 - (n - 1 - k) * 24
        d.ellipse((x - 7, 38, x + 7, 52), fill=GREEN if k == i else LINE)

def screen_frame(tier, shot, lines, i, n, path):
    im = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(im)
    top_strip(d, tier, i, n)
    src = Image.open(os.path.join(SHOTS, shot)).convert('RGB')
    sh = SCREEN_B - SCREEN_Y
    crop_h = min(src.height, int(sh * src.width / SCREEN_W))
    src = src.crop((0, 0, src.width, crop_h)).resize((SCREEN_W, int(crop_h * SCREEN_W / src.width)), Image.LANCZOS)
    d.rounded_rectangle((SCREEN_X - 2, SCREEN_Y - 2, SCREEN_X + SCREEN_W + 1, SCREEN_Y + src.height + 1), 30, fill=LINE)
    m = Image.new('L', src.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, src.width - 1, src.height - 1), 28, fill=255)
    im.paste(src, (SCREEN_X, SCREEN_Y), m)
    zone = (SCREEN_B + H) // 2
    y = zone - CAP_LH * len(lines) // 2
    for k, ln in enumerate(lines):
        d.text((W // 2, y + k * CAP_LH), ln, font=CAP_FONT, fill=INK, anchor='ma')
    im.save(path)

def card_frame(tier, text, i, n, path):
    im = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(im)
    top_strip(d, tier, i, n)
    f = serif(64); lines = wrap(d, text, f, W - 100); lh = 78
    top = (H - lh * len(lines)) // 2 - 30
    for k, ln in enumerate(lines):
        d.text((W // 2, top + k * lh), ln, font=f, fill=INK, anchor='ma')
    d.text((W // 2, H - 90), VERSION, font=semi(24), fill=INK2, anchor='ma')
    im.save(path)

def clip_secs(path):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path], capture_output=True, text=True, check=True)
    return float(r.stdout.strip())

def stamp(t):
    h, rem = divmod(t, 3600); m, s = divmod(rem, 60)
    return f'{int(h):02d}:{int(m):02d}:{s:06.3f}'

def build(v):
    name, tier, slides = v['name'], v['tier'], v['slides']
    tmp = os.path.join(OUT, name + '_frames'); os.makedirs(tmp, exist_ok=True)
    n = len(slides); t = 0.0
    concat, cues, clips = [], [], []
    for i, s in enumerate(slides):
        say = s['say']
        clip = os.path.join(AUDIO, f'{name}_{i + 1}.mp3') if AUDIO else None
        if clip and not os.path.exists(clip): clip = None
        if clip:
            speak = clip_secs(clip); clips.append((clip, t + LEAD))
            dur = LEAD + speak + TAIL
        else:
            speak = len(say.split()) / PACE
            dur = max(MIN_SECS, LEAD + speak + TAIL)
        if s['shot']:
            parts = chunks(say)
            weights = [len(' '.join(p).split()) for p in parts]; total = sum(weights)
            start = t
            for k, (p, wgt) in enumerate(zip(parts, weights)):
                share = speak * wgt / total
                seg = share + (LEAD if k == 0 else 0) + (TAIL if k == len(parts) - 1 else 0)
                path = os.path.join(tmp, f'{i:02d}_{k:02d}.png'); screen_frame(tier, s['shot'], p, i, n, path)
                concat.append((path, seg)); cues.append((start, start + seg, ' '.join(p))); start += seg
        else:
            path = os.path.join(tmp, f'{i:02d}_00.png'); card_frame(tier, say, i, n, path)
            concat.append((path, dur)); cues.append((t, t + dur, say))
        t += dur
    lst = os.path.join(tmp, 'list.txt')
    with open(lst, 'w') as f:
        for p, d in concat: f.write(f"file '{p}'\nduration {d:.3f}\n")
        f.write(f"file '{concat[-1][0]}'\n")
    mp4 = os.path.join(OUT, name + '.mp4')
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst]
    for c, _ in clips: cmd += ['-i', c]
    cmd += ['-t', f'{t:.3f}', '-vf', 'fps=30,format=yuv420p', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '24']
    if clips:
        fc = ';'.join(f'[{k + 1}:a]adelay={int(at * 1000)}:all=1[a{k}]' for k, (_, at) in enumerate(clips))
        fc += ';' + ''.join(f'[a{k}]' for k in range(len(clips))) + f'amix=inputs={len(clips)}:normalize=0,apad[aout]'
        cmd += ['-filter_complex', fc, '-map', '0:v', '-map', '[aout]', '-c:a', 'aac', '-b:a', '128k']
    else:
        cmd += ['-an']
    cmd += ['-movflags', '+faststart', '-metadata', 'title=Alongside: Home ' + name + ' 2 Dec 2026 v3', mp4]
    subprocess.run(cmd, check=True)
    Image.open(concat[0][0]).save(os.path.join(OUT, name + '_poster.webp'), quality=80)
    with open(os.path.join(OUT, name + '.vtt'), 'w') as f:
        f.write('WEBVTT\n\n')
        for k, (a, b, text) in enumerate(cues, 1): f.write(f'{k}\n{stamp(a)} --> {stamp(b)}\n{text}\n\n')
    with open(os.path.join(OUT, name + '.txt'), 'w') as f:
        f.write(f"Alongside: Home, {'Free' if tier == 'free' else 'Hearth'}: what the coach says\n\n")
        for k, s in enumerate(slides, 1): f.write(f"{k}. {s['say']}\n")
    return {'secs': round(t), 'sound': bool(clips)}

spec = json.load(open(SPEC))
lengths = {}
for v in spec:
    if ONLY and v['name'] not in ONLY: continue
    lengths[v['name']] = build(v)
    print('built', v['name'], lengths[v['name']])
json.dump(lengths, open(os.path.join(OUT, 'lengths.json'), 'w'), indent=1)
