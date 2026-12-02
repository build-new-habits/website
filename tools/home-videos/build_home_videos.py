# tools/home-videos/build_home_videos.py
# 2 Dec 2026 v2
#
# v2 - Remade for Home as it is on 2 Dec 2026 (planning by day from lists,
#   the pool, Simple / Full detail, two trips, Upkeep's rooms and pace). The
#   captions are video_spec.json; the screens come from seed.js's household.
# v1 - The website's Alongside: Home videos (Graeme, 29 Nov: the Home pages
#   "don't have the videos"). The same method as Move's
#   (BNH-Files, Archive/website_free-videos_25nov2026): captioned slides of
#   real app screens, faded one into the next, no sound, 720 x 1280 H.264,
#   a poster from the first slide. Home's colours and type (brand guide v2):
#   oat ground, garden green, Newsreader captions, Inter labels.
#
# Screens come from Home in guest mode with a made-up household
# (capture_home_screens.py). Run, from the website folder:
#   python3 tools/home-videos/build_home_videos.py SHOTS OUT tools/home-videos/video_spec.json FONTS
# FONTS holds TrueType copies of assets/fonts (fontTools can convert them).
import sys, subprocess, os, json
from PIL import Image, ImageDraw, ImageFont

SHOTS, OUT, SPEC, FONTS = sys.argv[1:5]
W, H = 720, 1280
BG, INK, INK2, GREEN, LINE, FRAME = (246, 244, 238), (28, 38, 32), (78, 90, 82), (43, 102, 73), (227, 224, 215), (28, 38, 32)
serif = lambda s: ImageFont.truetype(os.path.join(FONTS, 'newsreader-latin-500-normal.ttf'), s)
semi = lambda s: ImageFont.truetype(os.path.join(FONTS, 'inter-latin-600-normal.ttf'), s)
VERSION = 'Alongside: Home  ·  2 Dec 2026 v2'

def wrap(d, text, font, maxw):
    words, lines, cur = text.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=font) <= maxw: cur = t
        else: lines.append(cur); cur = w
    lines.append(cur); return lines

def frame(tier, shot, caption, i, n, path):
    im = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(im)
    label = 'Free' if tier == 'free' else 'Hearth'
    f = semi(28); tw = d.textlength(label, font=f)
    if tier == 'hearth':
        d.rounded_rectangle((40, 40, 40 + tw + 40, 92), 26, fill=GREEN)
        d.text((60, 50), label, font=f, fill=(255, 255, 255))
    else:
        d.rounded_rectangle((40, 40, 40 + tw + 40, 92), 26, outline=GREEN, width=3)
        d.text((60, 50), label, font=f, fill=GREEN)
    d.text((40 + tw + 60, 56), 'Example screens', font=semi(22), fill=INK2)
    for k in range(n):
        x = W - 40 - (n - 1 - k) * 26
        d.ellipse((x - 7, 59, x + 7, 73), fill=GREEN if k == i else LINE)
    f = serif(54 if shot else 68); lines = wrap(d, caption, f, W - 100)
    lh = 62 if shot else 80
    if shot:
        for k, ln in enumerate(lines):
            d.text((W // 2, 122 + k * lh), ln, font=f, fill=INK, anchor='ma')
        py = 122 + lh * len(lines) + 34
        src = Image.open(os.path.join(SHOTS, shot)).convert('RGB')
        sw = 500; avail = H - py - 60
        crop_h = min(src.height, int(avail * src.width / sw))
        src = src.crop((0, 0, src.width, crop_h)).resize((sw, int(crop_h * sw / src.width)), Image.LANCZOS)
        ph = src.height; px = (W - sw) // 2
        r = Image.new('L', (sw + 24, ph + 24), 0); ImageDraw.Draw(r).rounded_rectangle((0, 0, sw + 23, ph + 23), 40, fill=255)
        im.paste(FRAME, (px - 12, py - 12), r)
        m = Image.new('L', (sw, ph), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, sw - 1, ph - 1), 30, fill=255)
        im.paste(src, (px, py), m)
    else:
        top = (H - lh * len(lines)) // 2 - 30
        for k, ln in enumerate(lines):
            d.text((W // 2, top + k * lh), ln, font=f, fill=INK, anchor='ma')
        d.text((W // 2, H - 90), VERSION, font=semi(24), fill=INK2, anchor='ma')
    im.save(path)

def build(v):
    name, tier, slides = v['name'], v['tier'], v['slides']
    tmp = os.path.join(OUT, name + '_frames'); os.makedirs(tmp, exist_ok=True)
    paths = []
    for i, (shot, cap) in enumerate(slides):
        p = os.path.join(tmp, f'{i:02d}.png'); frame(tier, shot, cap, i, len(slides), p); paths.append(p)
    dur, fade = 4.0, 0.5
    args = ['ffmpeg', '-y', '-loglevel', 'error']
    for p in paths: args += ['-loop', '1', '-t', str(dur), '-i', p]
    fc, prev, off = [], '[0:v]', 0.0
    for k in range(1, len(paths)):
        off += dur - fade
        out = f'[v{k}]'; fc.append(f'{prev}[{k}:v]xfade=transition=fade:duration={fade}:offset={off:.2f}{out}'); prev = out
    fc.append(f'{prev}format=yuv420p[out]')
    args += ['-filter_complex', ';'.join(fc), '-map', '[out]', '-r', '30', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '26',
             '-movflags', '+faststart', '-metadata', 'title=Alongside: Home ' + name + ' 2 Dec 2026 v2', os.path.join(OUT, name + '.mp4')]
    subprocess.run(args, check=True)
    Image.open(paths[0]).save(os.path.join(OUT, name + '_poster.webp'), quality=80)
    seconds = round(len(paths) * dur - (len(paths) - 1) * fade)
    return seconds

spec = json.load(open(SPEC))
lengths = {}
for v in spec:
    if len(sys.argv) > 5 and v['name'] not in sys.argv[5:]: continue
    lengths[v['name']] = build(v)
    print('built', v['name'], lengths[v['name']], 's')
json.dump(lengths, open(os.path.join(OUT, 'lengths.json'), 'w'), indent=1)
