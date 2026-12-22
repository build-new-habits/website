#!/usr/bin/env python3
# tools/build-pages.py
# 22 Dec 2026 v15
#
# v15 - Alongside: Home is hidden until its own launch (Graeme, 22 Dec 2026):
#   SHOW_HOME = False. The front page, About, Accessibility, Policies and the
#   menu are about Move only; Home's own pages stay at their addresses (the
#   Home app links to them) with noindex. Every Home word is still here.
#
# v14 - A Home guide's words that name a screen's own heading in quotation
#   marks (make-week: To make this week, no day yet) are shown as screen
#   words, in bold, as every step already shows them, not as a quotation:
#   on Move's site a quotation is a coach line (the app's gate
#   verify-website 2b). The words are unchanged; the download (.txt) and
#   the captions keep them as the voice says them.
#
# v13 - Home help videos have a voice: Graeme's cloned voice reads each
#   guide (tools/home-guides/narration/). When lengths.json says sound, the
#   video isn't muted, its label says so, the "No sound yet" note goes, and
#   what the voice says is under the video and as a transcript to download.
#
# v12 - Home help: How do I…? and one page per guide, with a picture per
#   step, a captioned video and a print sheet (Move's how-to spec). Words
#   from Home-OS js/data/guides.js via tools/home-guides/guides.json.
#
# v11 - The policies (Graeme, 7 Dec 2026: every policy on the website, with
#   a branded PDF to download, linked from the website for Move and Home).
#   Each policy's body comes from tools/build-policies.py (tools/policies/);
#   this wraps it in the family page at /privacy/, /terms/, /safeguarding/
#   (Move), /home/privacy/, /home/terms/ (Home; no safeguarding page, Graeme 7 Dec) and
#   /complaints/ (both), and writes /policies/, which lists them all. Every
#   footer links to Policies. CSS v8.
#
# v10 - Home's voice-over now in Chloe's voice (ElevenLabs library voice
#   KXlCX4WPwUZLtxuuZWcu; Graeme, 3 Dec); lengths.json updated.
#
# v9 - The videos were voiced again in the Alongside coach voice, with the
#   coach explaining in full and the captions as the short version (Graeme,
#   3 Dec). What the coach says now comes from tools/home-videos/voiceover.json
#   (the steps under each video, the transcript and the caption track all
#   carry every spoken word); lengths.json has the new lengths.
#
# v8 - Every video now has a voice-over (Graeme's coach voice, 3 Dec):
#   lengths.json sound is true, so Home's videos are not muted, and the
#   Home pages and accessibility statement no longer say "no sound".
#
# v7 - Phone or laptop layout (Graeme, 3 Dec): the head script picks the
#   layout for the device (<html data-layout>), and the header has a Layout
#   button beside Display that swaps it in one click.
# v6 - "When I…" (Graeme, 3 Dec: "Compare Free and Hearth in six situations"
#   was hiding in plain sight): Home's overview has its own band of the six
#   situations in the reader's words, each a whole link to its page, in place
#   of the line of text under See it work.
# v5 - The videos speak (Graeme, 2 Dec): each has the coach's words as
#   burned-in captions, a caption track and a transcript to download, and
#   "What the coach says" lists those words. Home's See it work shows meal
#   planning (What's for tea), where Free and Hearth differ most.
# v4 - Use the width on a laptop (Graeme, 2 Dec): About and Accessibility
#   sit in two columns on a wide screen (.cols2 in css/alongside.css v5).
#   Words unchanged.
# v3 - Home as it is on 2 Dec 2026 (Home-OS main 89c7452; where the app and
#   the old words disagreed, the app wins): planning by day from lists and
#   the pool, Simple / Full detail, two trips, Upkeep's rooms and pace. New
#   screens and videos, the six situations and the Free and Hearth table
#   rewritten from the code, CSS v4 (the founder price card). Carries PR #9's
#   Move line, so building no longer undoes it.
# v2 - The Home pages show their videos (tools/home-videos/): each
#   situation and Home's See it work, Free and Hearth; the written steps are
#   the videos' captions, word for word.
# v1 - Writes the Alongside family pages from one place, so the header,
#   footer, Display button and page parts are the same everywhere:
#   the family front page, About, Accessibility, and Alongside: Home's pages
#   (overview, How it works, six situations, Free and Hearth).
#   Move's own pages (move/, edit-plan/) are hand-written and not touched.
#
# Run:  python3 tools/build-pages.py      (no packages needed)
# Then commit the pages it writes. Edit words here, never in the output.
import os, html, pathlib
import re as _re_v14
_re_sw = _re_v14.compile(r"“([^”]+)”")   # v14: a screen's own label in quotation marks

ROOT = pathlib.Path(__file__).resolve().parent.parent
TODAY = "22 Dec 2026"
# Alongside: Home is hidden until its own launch (Graeme, 17 and 22 Dec 2026;
# pencilled for about September or October 2027). False: no family page, menu
# or list mentions Home, and Home's own pages stay at their addresses but ask
# search engines not to list them, because the Home app links to them (Help
# and Hearth). To bring Home back: set this to True, run this file, put
# Home's addresses back in sitemap.xml, and see README.md.
SHOW_HOME = False
CSS_V = 10
HOME_APP = "https://build-new-habits.github.io/Home-OS/"
MOVE_APP = "https://app.buildnewhabits.co.uk/"

WORDMARK = (ROOT / "assets/brand/alongside-wordmark.svg").read_text().replace(' role="img" aria-labelledby="t"><title id="t">Alongside</title>', ' aria-hidden="true" focusable="false">')
MARK = (ROOT / "assets/brand/bnh-mark.svg").read_text().replace(' role="img" aria-labelledby="t"><title id="t">Build New Habits</title>', ' aria-hidden="true" focusable="false">')

HEAD_SCRIPT = """<script>
(function(){var d=document.documentElement,p={};try{p=JSON.parse(localStorage.getItem('alongside-display')||'{}')||{};}catch(e){}
d.dataset.text=p.text||'standard';d.dataset.look=p.look||'device';d.dataset.font=p.font||'standard';d.dataset.motion=p.motion||'device';
d.dataset.contrast=p.contrast||((window.matchMedia&&matchMedia('(prefers-contrast: more)').matches)?'high':'standard');
d.dataset.view=p.view||'device';var q=window.matchMedia&&matchMedia('(hover: hover) and (pointer: fine)');
window.alongsideLayout=function(){var v=d.dataset.view,w=window.innerWidth;d.dataset.layout=v==='phone'?'narrow':v==='laptop'?'wide':(w>=760||(q&&q.matches&&w>=640))?'wide':'narrow';};
alongsideLayout();window.addEventListener('resize',alongsideLayout);})();
</script>"""

def esc(s): return html.escape(s, quote=True)
def screen_words(s):
    """v14: escape, then a screen's own label in “…” becomes bold screen words."""
    return _re_sw.sub(r"<b>\1</b>", esc(s))

def page(path, *, title, description, brand, area, sub=None, body, note):
    depth = path.count("/")
    up = "../" * depth
    nav = [("move", f"{up}move/", 'Alongside: <b>Move</b>', "lock move"),
           ("home", f"{up}home/", 'Alongside: <b>Home</b>', "lock home"),
           ("about", f"{up}about/", "About", "")]
    if not SHOW_HOME: nav = [n for n in nav if n[0] != "home"]
    hidden = brand == "home" and not SHOW_HOME
    robots = '<meta name="robots" content="noindex">\n' if hidden else ""
    brandname = "Alongside, the family of apps: front page" if SHOW_HOME else "Alongside: front page"
    # The Policies page leaves Home out while it is hidden, so Home's own pages link to its two.
    homepol = f'<a href="{up}home/privacy/">Home privacy</a><a href="{up}home/terms/">Home terms</a>' if hidden else ""
    navhtml = "".join(f'<a href="{h}" class="{c}"{" aria-current=\"page\"" if area == k else ""}>{t}</a>' for k, h, t, c in nav)
    appbar = ""
    if brand == "home":
        subs = [("overview", f"{up}home/", "Overview"), ("how", f"{up}home/how-it-works/", "How it works"), ("plans", f"{up}home/free-and-hearth/", "Free and Hearth"), ("help", f"{up}home/help/", "Help")]
        links = "".join(f'<a href="{h}"{" aria-current=\"page\"" if sub == k else ""}>{t}</a>' for k, h, t in subs)
        appbar = f'<nav class="appbar" aria-label="Alongside: Home"><div class="wrap"><span class="name">Alongside: Home</span>{links}<a class="btn primary pill try" href="{HOME_APP}">Try the app</a></div></nav>'
    return f"""<!DOCTYPE html>
<!--
  {path}
  {TODAY} v1 (written by tools/build-pages.py; edit the words there)
  {note}
-->
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
{robots}<link rel="icon" href="{up}assets/brand/bnh-mark-teal.svg" type="image/svg+xml">
{HEAD_SCRIPT}
<link rel="preload" href="{up}assets/fonts/newsreader-latin-500-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{up}assets/fonts/inter-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{up}css/alongside.css?v={CSS_V}">
</head>
<body data-brand="{brand}">
<a class="skip" href="#main">Skip to main content</a>
<header class="site">
  <div class="wrap bar">
    <a class="brand" href="{up or './'}"><span class="vh">{brandname}</span>{WORDMARK}</a>
    <nav class="main" aria-label="Main">{navhtml}</nav>
    <button class="lbtn" type="button" data-layout-toggle hidden><span data-show="wide"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="4" y="5" width="16" height="11" rx="1.5"/><path d="M2 19h20"/></svg><span class="t">Laptop</span></span><span data-show="narrow"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="7" y="3" width="10" height="18" rx="2"/><path d="M11 18h2"/></svg><span class="t">Phone</span></span></button>
    <button class="dbtn" type="button" data-open-display hidden><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M4 7h10M18 7h2M4 17h4M12 17h8"/><circle cx="16" cy="7" r="2"/><circle cx="10" cy="17" r="2"/></svg>Display</button>
  </div>
  {appbar}
</header>
<main id="main">
{body}
</main>
<footer class="site">
  <div class="wrap">
    <span class="c">{MARK}&copy; Build New Habits</span>
    <a href="{up}about/">About</a><a href="{up}accessibility/">Accessibility</a><a href="{up}policies/">Policies</a>{homepol}
    <span class="small email">hello@buildnewhabits.co.uk</span>
  </div>
</footer>
<script src="{up}js/alongside.js?v={CSS_V}"></script>
</body>
</html>
"""

def phone(src, alt, extra="", lazy=True):
    load = ' loading="lazy"' if lazy else ''
    return f'<figure class="phone"{extra}><img src="{src}" alt="{esc(alt)}" width="600" height="1298"{load} decoding="async"></figure>'

VSPEC = {v["name"]: v for v in __import__("json").loads((ROOT / "tools/home-videos/video_spec.json").read_text())}
VLEN = __import__("json").loads((ROOT / "tools/home-videos/lengths.json").read_text())
VOICE = __import__("json").loads((ROOT / "tools/home-videos/voiceover.json").read_text())

def steps_of(name):
    return VOICE[name]

def said(up, name, tier):
    """What the coach says in one video, and its transcript to download."""
    label = "Free" if tier == "free" else "Hearth"
    items = "".join(f"<li>{esc(x)}</li>" for x in steps_of(name))
    return (f'<div data-for="{tier}"><ol>{items}</ol>'
            f'<p class="small"><a href="{up}assets/video/home/{name}.txt" download>Download the transcript ({label}, text)</a></p></div>')

def video(up, name, tier, sid):
    label = "Free" if tier == "free" else "Hearth"
    secs, sound = VLEN[name]["secs"], VLEN[name]["sound"]
    art = "an" if str(secs).startswith(("8", "11", "18")) else "a"
    what = "a voice-over and captions" if sound else "captions and no sound"
    return (f'<figure class="screen" data-for="{tier}"><div class="vid"><video controls{"" if sound else " muted"} playsinline preload="none" '
            f'poster="{up}assets/video/home/{name}_poster.webp" width="720" height="1280" '
            f'aria-label="{label}: {art} {secs}-second video with {what}" aria-describedby="{sid}">'
            f'<source src="{up}assets/video/home/{name}.mp4" type="video/mp4">'
            f'<track kind="captions" src="{up}assets/video/home/{name}.vtt" srclang="en" label="English"></video></div></figure>')

def signup(heading, line, fid):
    return f"""<div class="signup rise">
  <div class="stack" style="gap:8px"><h2 class="display m">{heading}</h2><p class="small">{line}</p></div>
  <form aria-label="{esc(heading)}" onsubmit="return false"><div class="field"><label for="{fid}">Email</label><input id="{fid}" type="email" autocomplete="email" disabled></div><button class="btn" type="submit" disabled>Not open yet</button><p class="small">This form is switched off, so nothing you type here is sent.</p></form>
</div>"""

def table(caption, rows, narrow=False, first="Part of the app"):
    def cell(v):
        if v is True: return '<td><span class="yes">Yes</span></td>'
        if v is False: return '<td>No</td>'
        return f'<td>{v}</td>'
    body = "".join(f'<tr><th scope="row">{r[0]}</th>{cell(r[1])}{cell(r[2])}</tr>' for r in rows)
    return f"""<div class="scroll rise" tabindex="0" role="region" aria-label="{esc(caption)}: scrolls sideways on a small screen">
<table{' class="narrow"' if narrow else ''}><caption>{caption}</caption>
<thead><tr><th scope="col">{first}</th><th scope="col">Free</th><th scope="col">Hearth</th></tr></thead>
<tbody>{body}</tbody></table></div>"""

def write(path, text):
    f = ROOT / path / "index.html" if path else ROOT / "index.html"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(text)
    print("wrote", f.relative_to(ROOT))

# ===================================================================== family
FAMILY = f"""
<section class="wrap hero">
  <div class="stack rise">
    <h1 class="display xl" tabindex="-1">Everyday apps that fit the day you’re having.</h1>
    <p class="lead">Move fits exercise to your energy and anything sore. Home fits the house jobs to how today feels and the minutes you have.</p>
    <div class="row"><a class="btn primary" href="move/">Meet Alongside: Move</a><a class="btn quiet" href="home/">Meet Alongside: Home</a></div>
  </div>
  <div class="duo rise" role="group" aria-label="Alongside: Move and Alongside: Home, side by side">
    <span class="disc" aria-hidden="true"></span>
    {phone("assets/screens/move/today.webp", "Alongside: Move’s Today screen: How are you today? Check in, or something gentler.", lazy=False)}
    {phone("assets/screens/home/upkeep.webp", "Alongside: Home’s Upkeep screen: today feels low and there are 20 minutes, so three kitchen jobs that take 17 minutes.", lazy=False)}
  </div>
</section>

<section class="band ruled" aria-labelledby="apps-h">
  <div class="wrap">
    <div class="head rise"><h2 id="apps-h" class="display l">Two apps, one way of doing things.</h2><p class="lead">Neither keeps streaks, and neither scores you for a bad week.</p></div>
    <div class="grid2">
      <a class="appcard move rise" href="move/">
        <div class="shot">{phone("assets/screens/move/checkin.webp", "")}</div>
        <div class="body"><p class="lockup">Alongside: <b>Move</b></p><p class="h">Exercise that fits the day you’re having.</p><p class="small">For bodies that change day to day, anyone whose body feels different some days, and anyone the other apps left behind.</p><span class="go">See Alongside: Move</span></div>
      </a>
      <a class="appcard home rise" href="home/">
        <div class="shot">{phone("assets/screens/home/shop.webp", "")}</div>
        <div class="body"><p class="lockup">Alongside: <b>Home</b></p><p class="h">Meals, shopping and the house, planned around your week.</p><p class="small">For busy households, people cooking for one, and anyone the other apps nagged.</p><span class="go">See Alongside: Home</span></div>
      </a>
    </div>
  </div>
</section>

<section class="band tint" aria-labelledby="promise-h">
  <div class="wrap">
    <div class="head rise"><h2 id="promise-h" class="display l">What every Alongside app promises</h2></div>
    <ul class="promises rise">
      <li><strong>No shame</strong><span>A missed day is a fact, never a failure. No streaks to lose.</span></li>
      <li><strong>It says why</strong><span>Every suggestion shows its reason. Unknown is never shown as zero.</span></li>
      <li><strong>Accessibility is free</strong><span>Text size, contrast, themes and a reading font, here too. <button class="link" type="button" data-open-display hidden>Open Display</button></span></li>
      <li><strong>Your data is yours</strong><span>Take all of it with you, whenever you like. No ads, ever.</span></li>
    </ul>
  </div>
</section>

<section class="band" aria-labelledby="who-h">
  <div class="wrap founder rise">
    <span class="mark">{MARK}</span>
    <div class="stack" style="gap:8px;max-width:40rem">
      <h2 id="who-h" class="display m">Made by Graeme, a teacher for nearly twenty years, building the apps he needed.</h2>
      <a href="about/">Why I built them</a>
    </div>
  </div>
</section>
"""
FRONT_TITLE = "Alongside: everyday apps that fit the day you’re having"
FRONT_DESC = "Alongside makes everyday apps for real life: Alongside: Move for exercise, Alongside: Home for meals, shopping and the house. No streaks, no shame."

def swap(text, pairs):
    """Change words while Home is hidden; each must be there exactly once."""
    for old, new in pairs:
        assert text.count(old) == 1, (text.count(old), old)
        text = text.replace(old, new)
    return text

if not SHOW_HOME:
    FRONT_TITLE = "Alongside: an everyday app that fits the day you’re having"
    FRONT_DESC = "Alongside: Move is an exercise app that fits the day you’re having. No streaks, no shame."
    a, b = FAMILY.index('<section class="band ruled" aria-labelledby="apps-h">'), FAMILY.index('<section class="band tint" aria-labelledby="promise-h">')
    FAMILY = swap(FAMILY[:a] + FAMILY[b:], [
        ("Everyday apps that fit the day you’re having.", "An everyday app that fits the day you’re having."),
        ("Move fits exercise to your energy and anything sore. Home fits the house jobs to how today feels and the minutes you have.", "Alongside: Move fits exercise to your energy and anything sore."),
        ('<a class="btn quiet" href="home/">Meet Alongside: Home</a>', ""),
        ("Alongside: Move and Alongside: Home, side by side", "Alongside: Move screens"),
        (phone("assets/screens/home/upkeep.webp", "Alongside: Home’s Upkeep screen: today feels low and there are 20 minutes, so three kitchen jobs that take 17 minutes.", lazy=False),
         phone("assets/screens/move/checkin.webp", "The check-in: How’s your energy today? Running on empty, Low, Okay, Good or Full of it.", lazy=False)),
        ("What every Alongside app promises", "What Alongside promises"),
        ("building the apps he needed.", "building the app he needed."),
        ("Why I built them", "Why I built it"),
    ])
write("", page("index.html", title=FRONT_TITLE,
    description=FRONT_DESC,
    brand="family", area="", body=FAMILY,
    note="The Alongside family front page (website concept v1). Move's pages moved to /move/."))

# ===================================================================== Home
H = "assets/screens/home/"
WHEN = "".join(f'<li><a href="how-it-works/{slug}/">{title}</a></li>' for slug, title in [
    ("tea", "When I want to know what’s for tea"), ("shop", "When I’m doing the big shop"),
    ("recipes", "When I’ve found a recipe I like"), ("cupboards", "When I want to use what we have"),
    ("house", "When the house needs doing"), ("seasons", "When the seasons change")])

HOME = f"""
<section class="wrap hero">
  <div class="stack rise">
    <h1 class="display xl" tabindex="-1">Meals, shopping and the house, planned around your week.</h1>
    <p class="lead">Plan the week’s meals. Home builds the shopping list from them and fits the house jobs to the time you have.</p>
    <p class="small">For busy households, people cooking for one, and anyone the other apps nagged.</p>
    <div class="row"><a class="btn primary" href="{HOME_APP}">Try the app</a><span class="small">In testing, free to try. Things will change.</span></div>
  </div>
  <div class="duo rise" role="group" aria-label="Alongside: Home screens">
    <span class="disc" aria-hidden="true"></span>
    {phone("../" + H + "recipe.webp", "A recipe: Roast turkey crown with lemon and thyme. Serves 8, about 3 hours 5 minutes in all, with Add to plan and Add to a list.", lazy=False)}
    {phone("../" + H + "shop.webp", "The shopping list from the plan, by where things go: chicken breasts, anchovy fillets and cod fillets, each with Have it.", lazy=False)}
  </div>
</section>

<section class="band tint" aria-labelledby="sf-h">
  <div class="wrap grid2" style="align-items:center">
    <div class="rise"><h2 id="sf-h" class="display l">Sound familiar?</h2>
      <ul class="familiar-list"><li>Three rows of “1 lemon” on the shopping list.</li><li>Bought it again, and it was already in the cupboard.</li><li>A cleaning app that scores you for a bad week.</li></ul></div>
    <p class="display m rise" style="color:var(--accent)">Home makes one list from your plan, and leaves off what’s already in the cupboard.</p>
  </div>
</section>

<section class="band" aria-labelledby="see-h">
  <div class="wrap see" data-tier-scope>
    <div class="stack">
      <h2 id="see-h" class="display l">See it work</h2>
      <div class="switch" role="group" aria-label="Show the app on"><button type="button" aria-pressed="true" data-tier="free">Free</button><button type="button" aria-pressed="false" data-tier="hearth">Hearth</button></div>
      <p class="small" aria-live="polite" data-tier-note>Showing the app on Free.</p>
      <details class="steps"><summary id="see-steps">What the coach says</summary>
        {said("../", "tea_free", "free")}
        {said("../", "tea_hearth", "hearth")}
      </details>
    </div>
    {video("../", "tea_free", "free", "see-steps")}
    {video("../", "tea_hearth", "hearth", "see-steps")}
  </div>
</section>

<section class="band tint" aria-labelledby="when-h">
  <div class="wrap">
    <div class="head rise"><h2 id="when-h" class="display l">Where would Home help most?</h2><p class="lead">Pick the part of your week. You’ll see it on Free and on Hearth.</p></div>
    <ul class="when rise">{WHEN}</ul>
  </div>
</section>

<section class="band" aria-labelledby="price-h">
  <div class="wrap">
    <div class="head rise"><h2 id="price-h" class="display l">Free, or Hearth</h2><p class="lead">Free helps with today. Hearth helps with the bigger picture: the whole week, the year ahead, and everyone in the house.</p></div>
    {table("What each one includes", [
      ("Price", "£0, always. No ads.", "£3.99 a month or £29.99 a year, for the whole household. Your first month is free."),
      ("Plan dinners for the next seven days", True, True),
      ("Plan every meal, weeks ahead", False, True),
      ("A shopping list built from your plan, minus what you have", True, True),
      ("Groceries, Household and Toiletries lists, and your usuals each week", False, True),
      ("Pantry", "Up to 30 things", "Everything, with use-by dates"),
      ("Your own recipes", "Up to 10", "As many as you like"),
      ("Import a recipe from a link", "3 a month", "As many as you like, plus photos of cookbook pages"),
      ("Today’s house jobs, fitted to how today feels", True, True),
      ("The whole week of jobs, evened out to fit your time", False, True),
      ("Shared with everyone in the house", True, True),
      ("Text size, contrast, cook mode, and getting your data out", True, True)], narrow=True, first="What you get")}
    <p style="margin-top:20px"><a href="free-and-hearth/">See everything in Free and Hearth</a></p><p class="small" style="margin-top:6px">Hearth goes on sale after testing. Free stays free.</p>
  </div>
</section>

<section class="band tint" aria-labelledby="try-h">
  <div class="wrap grid2">
    <div class="stack rise">
      <h2 id="try-h" class="display l">Try it on your phone</h2>
      <div class="row"><a class="btn primary" href="{HOME_APP}">Try the app</a></div>
      <details class="steps"><summary>How to put it on your home screen</summary><ol class="plain" style="margin-top:12px"><li>Android: open the app in Chrome, tap the menu (three dots), then Install app, or Add to home screen.</li><li>iPhone: open it in Safari, tap Share, then Add to Home Screen.</li></ol></details>
    </div>
    <div class="stack rise" style="gap:8px;align-content:center">
      <h3 class="h">Want to help test it?</h3>
      <p class="small">Tester sign-up opens soon, on this page. Until then, the app is free to try.</p>
    </div>
  </div>
</section>
"""
write("home", page("home/index.html", title="Alongside: Home | Meals, shopping and the house, planned around your week",
    description="Alongside: Home helps you plan the meals, builds the shopping list from what you don't have, and fits the house jobs to how today feels. Free to start.",
    brand="home", area="home", sub="overview", body=HOME, note="Alongside: Home's overview (website concept v1, section 5)."))

# ------------------------------------------------------------- situations
SITS = [
  dict(slug="tea", title="When I want to know what’s for tea", short="…want to know what’s for tea", img="plan",
       line="Free plans dinners a day at a time. Hearth plans every meal and fills the gaps.",
       intro="Both keep lists of what you fancy and put them on days, one day at a time. Anything not on a day waits in the pool. Free plans dinners for the next seven days. Hearth plans every meal, adds up the day, and fills the open meals for you to choose from.",
       rows=[("Dinners for the next seven days", True, True), ("Lists of meals you fancy", "Up to 3", "As many as you like"), ("The pool: anything not on a day yet", True, True), ("Help me choose", True, True), ("Breakfasts, lunches, snacks and drinks", False, True), ("Weeks ahead", False, True), ("Fill the open meals, and you choose", False, True), ("Before your meals: soak, marinate, defrost", False, True)]),
  dict(slug="recipes", title="When I’ve found a recipe I like", short="…have found a recipe I like", img="recipe",
       line="Both import from a link. Hearth also reads a cookbook photo.",
       intro="Both bring a recipe in from a link or pasted text, and show every recipe Simple or in Full detail. Full detail is on more recipes each week. Hearth also reads a photo of a cookbook page or a messy caption, and opens the whole library.",
       rows=[("Import from a link or pasted text", "3 a month", "As many as you like"), ("A photo of a cookbook page, or a messy caption", False, True), ("Your own recipes", "Up to 10", "As many as you like"), ("Simple or Full detail", True, True), ("Community library", "10 recipes each month", "The whole library"), ("Search by name or ingredient, and filters", True, True), ("Nutrition", "Per serving", "Per serving, and the whole day added up")]),
  dict(slug="shop", title="When I’m doing the big shop", short="…am doing the big shop", img="shop",
       line="Both build the list from the plan. Hearth keeps three lists and your usuals.",
       intro="Both build the list from the plan, by where things go, and take off what you already have. Split it into a big shop and a top-up, or send it to someone. Hearth keeps Groceries, Household and Toiletries apart, and brings back your usuals each week.",
       rows=[("Built from the plan, minus what you have", True, True), ("Two trips: a big shop and a top-up", True, True), ("Send to someone", True, True), ("Shared with the household", True, True), ("Groceries, Household and Toiletries lists", False, True), ("Favourites and usuals, back each week", False, True), ("Fresh things moved nearer the day", False, True)]),
  dict(slug="cupboards", title="When I want to use what we have", short="…want to use what we have", img="tonight",
       line="Free keeps a short cupboard list. Hearth keeps everything, with dates.",
       intro="Both tick off what you have and find what you can make with it. Cooked food waits in the pool with a best-by date. Hearth keeps the whole pantry with dates, fills it from your shopping, and offers food that needs using for a meal.",
       rows=[("Pantry", "Up to 30 things", "Everything"), ("What can I make?", True, True), ("Cooked food in the pool, with a best-by date", True, True), ("Use-by dates", False, True), ("Filled from your shopping", False, True), ("Worth using up", False, True)]),
  dict(slug="house", title="When the house needs doing", short="…need the house doing", img="upkeep",
       line="Both fit today’s jobs to how today feels. Hearth evens out the week.",
       intro="Both fit today’s jobs to how today feels and the minutes you have. Set how tidy you like each room and how often each job comes round. Hearth fits the whole week to your time, evens it out, and lets jobs take turns.",
       rows=[("Today’s jobs, fitted to how today feels", True, True), ("Choose a job, and the board", True, True), ("How tidy each room, how often each job", True, True), ("Do it with me, step by step", True, True), ("The week evened out, fitted to your time", False, True), ("Taking turns", False, True), ("Jobs that follow your cooking", False, True)]),
  dict(slug="seasons", title="When the seasons change", short="…feel the seasons change", img="occasions",
       line="Free has menus for the time of year. Hearth plans the jobs ahead.",
       intro="Both have menus for each season and occasion, starter to pudding, and the year’s jobs you add yourself. Hearth adds a season’s jobs in one tap, lays out the jobs before Christmas or guests weeks ahead, and suggests jobs for each time of year.",
       rows=[("Seasons and occasions menus", True, True), ("Your own jobs for times of year", True, True), ("A whole menu into your meals in one tap", False, True), ("A season’s jobs, spread over Saturdays", False, True), ("Planning ahead for an occasion", False, True), ("Ideas for each time of year", False, True)]),
]

# Home's "When I…" band (WHEN, above) must name the situations exactly as their pages do.
assert WHEN == "".join(f'<li><a href="how-it-works/{x["slug"]}/">{x["title"]}</a></li>' for x in sorted(SITS, key=lambda x: ["tea","shop","recipes","cupboards","house","seasons"].index(x["slug"]))), "WHEN and SITS disagree"

cards = "".join(f'<a class="sit" href="{s["slug"]}/"><div class="t"><h3>{s["short"]}</h3><p>{s["line"]}</p><span class="go">See it on Free and Hearth</span></div><img src="../../{H}{s["img"]}.webp" alt="" loading="lazy"></a>' for s in SITS)
HOW = f"""
<div class="wrap page-top">
  <div class="head rise"><h1 class="display xl" tabindex="-1">How it works</h1><p class="lead">Pick the moment that sounds like you. Each one shows the app on Free and on Hearth.</p></div>
  <div class="grid2 rise" style="margin-bottom:56px">
    <div class="frame free"><p class="display m">Free helps with today.</p><p class="small">This week’s dinners, the shopping list, today’s jobs.</p></div>
    <div class="frame hearth"><p class="display m">Hearth helps with the bigger picture.</p><p class="small">The whole week, the year ahead, and everyone in the house.</p></div>
  </div>
  <h2 class="display l rise" style="margin-bottom:24px">When I…</h2>
  <div class="grid2 rise">{cards}</div>
  <p class="small" style="margin-top:32px">All screens are from the app, with example data. Hearth goes on sale after testing. Free stays free.</p>
</div>
"""
write("home/how-it-works", page("home/how-it-works/index.html", title="How it works | Alongside: Home",
    description="Six everyday moments, each shown on Free and on Hearth: what’s for tea, a recipe you like, the big shop, using what you have, the house, and the seasons.",
    brand="home", area="home", sub="how", body=HOW, note="Home: How it works, the index of six situations (website concept v1)."))

for i, s in enumerate(SITS):
    prev_ = SITS[i - 1] if i > 0 else None
    next_ = SITS[i + 1] if i < len(SITS) - 1 else None
    pager = '<nav class="pager" aria-label="More situations">'
    if prev_: pager += f'<a href="../{prev_["slug"]}/"><small>Previous</small><strong>{prev_["title"]}</strong></a>'
    if next_: pager += f'<a class="next" href="../{next_["slug"]}/"><small>Next</small><strong>{next_["title"]}</strong></a>'
    else: pager += '<a class="next" href="../../free-and-hearth/"><small>Next</small><strong>Free and Hearth, side by side</strong></a>'
    pager += "</nav>"
    li = lambda xs: "".join(f"<li>{x}</li>" for x in xs)
    body = f"""
<div class="wrap" style="padding-block:40px 96px">
  <nav class="crumb" aria-label="Breadcrumb"><a href="../">How it works</a> / <span aria-current="page">{i + 1} of {len(SITS)}</span></nav>
  <div class="head rise"><h1 class="display l" tabindex="-1">{s["title"]}</h1><p class="lead">{s["intro"]}</p></div>
  <div class="sitlay" data-tier-scope>
    <div class="ctrl">
      <div class="switch" role="group" aria-label="Show the app on"><button type="button" aria-pressed="true" data-tier="free">Free</button><button type="button" aria-pressed="false" data-tier="hearth">Hearth</button></div>
      <p class="small" aria-live="polite" data-tier-note>Showing the app on Free.</p>
    </div>
    {video("../../../", s["slug"] + "_free", "free", "steps-" + s["slug"])}
    {video("../../../", s["slug"] + "_hearth", "hearth", "steps-" + s["slug"])}
    <div class="more">
      <details class="steps"><summary id="steps-{s['slug']}">What the coach says</summary>
        {said("../../../", s["slug"] + "_free", "free")}
        {said("../../../", s["slug"] + "_hearth", "hearth")}
      </details>
      {table("What each one does", s["rows"], narrow=True, first="What it does")}
      <p><strong>Hearth:</strong> £3.99 a month, or £29.99 a year for the whole household. First month free. <a href="../../free-and-hearth/">Compare everything</a></p>
    </div>
  </div>
  {pager}
  <p class="small" style="margin-top:24px">All screens are from the app, with example data. The videos have a voice-over and never play by themselves. Hearth goes on sale after testing. Free stays free.</p>
</div>
"""
    write(f"home/how-it-works/{s['slug']}", page(f"home/how-it-works/{s['slug']}/index.html", title=f"{s['title']} | Alongside: Home",
        description=s["intro"], brand="home", area="home", sub="how", body=body, note=f"Home: situation {i + 1} of 6 (website concept v1)."))

PLANS = f"""
<div class="wrap page-top">
  <div class="head rise"><h1 class="display xl" tabindex="-1">Free and Hearth</h1><p class="lead">Free helps with today. Hearth helps with the bigger picture: the whole week, the year ahead, and everyone in the house.</p></div>
  <div class="grid3 rise" style="margin-bottom:40px">
    <div class="price"><h2 class="h">Free</h2><p class="amt">£0</p><p class="small">Always. This week’s dinners, the shopping list, today’s jobs.</p></div>
    <div class="price main"><h2 class="h">Hearth</h2><p class="amt">£3.99 <span>a month</span></p><p class="small">or £29.99 a year: one price for the whole household. Your first month is free.</p></div>
    <div class="price founder"><h2 class="h">Founder price</h2><p class="amt">£29.99 <span>a year</span></p><p class="small">For the first households, kept for as long as you stay. Dates to be announced.</p></div>
  </div>
  {table("What Free and Hearth include", [
    ("Plan", "Dinners for the next seven days, a day at a time; up to 3 lists; the pool", "Every meal, weeks ahead, as many lists as you like, hidden lists, Fill the open meals"),
    ("Before your meals", False, "Soak, marinate and defrost on the right day"),
    ("Shopping list", "From the plan, minus what you have; two trips; Send to someone", "Groceries, Household and Toiletries; favourites and usuals; fresh things moved nearer the day"),
    ("Pantry", "Up to 30 things; What can I make?; cooked food with a best-by date", "Everything, with use-by dates, filled from your shopping; Worth using up"),
    ("Your recipes", "Up to 10", "As many as you like"),
    ("Import", "3 a month, from a link or pasted text", "As many as you like, plus cookbook photos and messy captions"),
    ("Recipes", "Simple or Full detail", "Simple or Full detail"),
    ("Community library", "10 recipes each month; search and filters", "The whole library"),
    ("Nutrition", "Per serving", "Per serving, and the whole day added up"),
    ("Upkeep", "Today’s jobs fitted to how today feels and your minutes; Choose a job; the board; how tidy each room; how often each job; Do it with me; your own jobs for times of year", "The week fitted to your time and evened out; a season’s jobs in one tap; planning ahead for an occasion; ideas for each time of year; taking turns; jobs that follow your cooking"),
    ("Seasons and occasions", "Menus, starter to pudding", "A whole menu into your meals in one tap"),
    ("Household", "Sharing with everyone in the house", "Taking turns"),
    ("Cook mode", True, True),
    ("Text size, contrast and themes", True, True),
    ("Export and backup", True, True)])}
  <div class="grid2 rise" style="margin-top:40px">
    <div class="frame hearth"><h2 class="h">Never paid for</h2><ul class="plain"><li>Text size, contrast, themes and the reading font</li><li>Cook mode</li><li>Getting your data out</li><li>No ads, ever</li></ul></div>
    <div class="frame free"><h2 class="h">Moving between them</h2><p>Nothing is ever deleted. Past a Free limit, everything you made is still there to open and cook; only adding more waits for Hearth.</p></div>
  </div>
  <p class="small" style="margin-top:28px">Hearth goes on sale after testing. Free stays free.</p>
</div>
"""
write("home/free-and-hearth", page("home/free-and-hearth/index.html", title="Free and Hearth | Alongside: Home",
    description="What Alongside: Home's Free and Hearth include. Hearth is £3.99 a month or £29.99 a year for the whole household, first month free.",
    brand="home", area="home", sub="plans", body=PLANS, note="Home: Free and Hearth (website concept v1). Prices are js/data/hearth.js in Home-OS."))

# ================================================================ Home help
# v12 (13 Dec 2026): how-to guides, as Move's spec (§2.4, §4, §5). The words
# come from Home-OS js/data/guides.js through scripts/record_guides.mjs,
# which also takes one picture per step and records each guide's video
# from the real app. Edit guides there, then re-run that script and this.
import re as _re
HG = __import__("json").loads((ROOT / "tools/home-guides/guides.json").read_text())
HG_LEN = __import__("json").loads((ROOT / "assets/video/home/help/lengths.json").read_text())
HG_BY = {g["id"]: g for g in HG["guides"]}

def bold(t):
    return _re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", esc(t))

def plain(t): return t.replace("**", "")

def guide_page(g):
    up = "../../../"
    pics = sorted(p.name for p in (ROOT / "assets/img/home/help").glob(f"{g['id']}-*.webp"))
    steps = ""
    for n, st in enumerate(g["steps"], 1):
        pic = f"{g['id']}-{n}.webp"
        fig = phone(f"{up}assets/img/home/help/{pic}", f"Step {n}: {plain(st['say'])} The button is ringed on the screen.") if pic in pics else ""
        steps += f'<li class="guide-step"><p>{bold(st["say"])}</p>{fig}</li>'
    vid = ""
    if g["id"] in HG_LEN:
        L = HG_LEN[g["id"]]
        secs, sound, said = L["secs"], L.get("sound", False), L.get("transcript") or []
        src = f"{up}assets/video/home/help/{g['id']}"
        what = "a voice reading each step, and captions" if sound else "captions and no sound"
        vid = (f'<figure class="screen guide-video"><div class="vid"><video controls{"" if sound else " muted"} playsinline preload="none" '
               f'poster="{src}_poster.webp" width="720" height="1558" '
               f'aria-label="A {secs}-second video of these steps in the app, with {what}" aria-describedby="guide-steps">'
               f'<source src="{src}.mp4" type="video/mp4">'
               f'<track kind="captions" src="{src}.vtt" srclang="en" label="English"></video></div></figure>')
        if sound and said:
            (ROOT / f"assets/video/home/help/{g['id']}.txt").write_text(
                f"{plain(g['title'])}\nWhat the voice says in the video, in order.\n\n" + "\n\n".join(said) + "\n", encoding="utf-8")
            vid += ('<details class="steps guide-said"><summary>Read what the voice says</summary><div class="prose">'
                    + "".join(f"<p>{screen_words(t)}</p>" for t in said)
                    + f'<p class="small"><a href="{src}.txt" download>Download it (text)</a></p></div></details>')
        elif not sound:
            vid += '<p class="small guide-video-note">No sound yet. The captions say each step.</p>'
    others = "".join(f'<li><a href="../{o}/">{esc(HG_BY[o]["title"])}</a></li>' for o in g["notQuite"] if o in HG_BY)
    tier = '<p class="small">Part of Hearth.</p>' if g["hearth"] else ""
    body = f"""
<div class="wrap narrow guide">
  <p class="small guide-back"><a href="../">‹ How do I…?</a></p>
  <h1 class="display l" tabindex="-1">{esc(g["title"])}</h1>
  {tier}
  <p class="lead"><b>You’ll end up with:</b> {screen_words(g["end"])}</p>
  {vid}
  {f'<h2 class="h">The {len(g["steps"])} {"step" if len(g["steps"]) == 1 else "steps"}</h2><ol class="guide-steps" id="guide-steps">{steps}</ol>' if g["steps"] else ""}
  <div class="row guide-actions">
    <a class="btn primary" href="{HOME_APP}#/help?g={g["id"]}">Do it in the app, with Guide me through it</a>
    <button class="btn quiet guide-print" type="button" onclick="window.print()">Print or save this guide</button>
  </div>
  {f'<h2 class="h">Not quite what you need?</h2><ul class="plain">{others}</ul>' if others else ""}
  <p class="small">Still stuck? Email <a href="mailto:hello@buildnewhabits.co.uk">hello@buildnewhabits.co.uk</a> and say what you were trying to do.</p>
</div>
"""
    write(f"home/help/{g['id']}", page(f"home/help/{g['id']}/index.html", title=f"{plain(g['title'])} | Alongside: Home help",
        description=f"{plain(g['title'])} A step-by-step guide to Alongside: Home, with pictures and a short video.",
        brand="home", area="home", sub="help", body=body, note="Home help guide (from Home-OS js/data/guides.js)."))

cats = ""
for c in HG["categories"]:
    gs = [g for g in HG["guides"] if g["category"] == c["key"]]
    if not gs: continue
    items = "".join(f'<li><a href="{g["id"]}/">{esc(g["title"])}</a>{" <span class=\"small\">(Hearth)</span>" if g["hearth"] else ""}</li>' for g in gs)
    cats += f'<section class="guide-cat"><h2 class="h">{esc(c["label"])}</h2><ul class="plain guide-list">{items}</ul></section>'
HELP = f"""
<div class="wrap narrow">
  <h1 class="display l" tabindex="-1">How do I…?</h1>
  <p class="lead">Every guide is here, with a picture of each step and a short video. In the app, Help (top right on every screen) has the same guides, and Guide me through it shows each step over the real buttons.</p>
  {cats}
  <p class="small">Still stuck? Email <a href="mailto:hello@buildnewhabits.co.uk">hello@buildnewhabits.co.uk</a>. A real person reads it.</p>
</div>
"""
write("home/help", page("home/help/index.html", title="How do I…? | Alongside: Home help",
    description="Step-by-step guides to Alongside: Home: planning dinners, the shopping list, lists, Upkeep and settings.",
    brand="home", area="home", sub="help", body=HELP, note="Home help index (from Home-OS js/data/guides.js)."))
for _g in HG["guides"]: guide_page(_g)

# ===================================================================== About
ABOUT = """
<div class="wrap page-top">
  <div class="head rise"><h1 class="display xl" tabindex="-1">Why I built them</h1><p class="lead">I’m Graeme. I was playing football, running and tennis. Then I got injured, and I couldn’t.</p></div>
  <div class="cols2">
  <section class="listen rise" aria-labelledby="listen-h">
    <h2 id="listen-h" class="display m">Hear it from me</h2>
    <p class="small" id="listen-note">About 1 minute 30 seconds. Read in my own voice, recreated with ElevenLabs.</p>
    <audio controls preload="none" src="../assets/audio/founder-why.mp3" aria-describedby="listen-note"><a href="../assets/audio/founder-why.mp3">Download the recording (MP3)</a></audio>
    <details class="steps"><summary>Read the transcript</summary><div class="prose" style="margin-top:12px">
      <p>Hello. I’m Graeme, and I built Alongside: Move.</p>
      <p>For a long time, I was the person fitness apps were made for. I ran. I played football and tennis. Probably too much, but I loved it.</p>
      <p>Then I got injured. My hamstring, my glutes, my lower back. Running stopped. Some days, even walking far was hard.</p>
      <p>So I opened fitness apps. The ones I tried didn’t ask whether I was carrying an injury. Or how much energy I had. Or what kind of day it was. They told me to push through. My body was telling me something different.</p>
      <p>I went through it in stages. Motivated first. Then frustrated. Then disappointed, in myself as much as in the apps. Then sad. And then I gave up.</p>
      <p>But the injury was only part of it. I’ve spent a lot of my life feeling like the rules changed when I wasn’t looking. Feeling judged. Feeling I should just know things nobody had taught me.</p>
      <p>What I needed wasn’t a programme. It was something that understood where I was, and worked with what I could give that day.</p>
      <p>It didn’t exist. So I built it.</p>
      <p>Alongside: Move asks how you are before it asks anything of you. When your energy is low, the session is gentler. When something’s sore, it leaves some moves out. There are no streaks, and no telling you off for the days you didn’t come.</p>
      <p>And there’s one more thing I hope it does. Everyone you pass today is carrying a day you can’t see. Once you’ve been met where you are, it gets a little easier to meet other people there too.</p>
      <p>I hope you find it useful.</p>
    </div></details>
  </section>
  <section class="prose rise" aria-labelledby="story-h">
    <h2 id="story-h">My story</h2>
    <p>Apps told me to push. I couldn’t afford a physio. Walking into a gym took energy I didn’t have.</p>
    <p>I needed something that worked around what I could give that day. It didn’t exist, so I built it. That was Alongside: Move.</p>
    <p>Then I looked at the rest of the week: the meals, the shopping, the house. The apps for those wanted the same discipline, and scored the same bad weeks. So I built Alongside: Home, for my own family first.</p>
    <p class="display m">No streaks. No guilt when you’ve been away. Help that asks how you are first.</p>
  </section>
  </div>
  <section class="band" aria-labelledby="believe-h" style="padding-bottom:0">
    <h2 id="believe-h" class="display l rise" style="margin-bottom:32px">What I believe</h2>
    <ul class="promises rise">
      <li><strong>Stopping isn’t failing</strong><span>If you disappear for two weeks, something was going on. The right answer is a kind welcome back.</span></li>
      <li><strong>Everyone deserves good support</strong><span>Safety, accessibility and getting your data out are never behind a paywall.</span></li>
      <li><strong>We are not separate</strong><span>Looking after ourselves is one way we reconnect, with ourselves and with each other.</span></li>
    </ul>
  </section>
  <section class="cols2 rise" aria-labelledby="hope-h" style="margin-top:64px">
    <div class="prose">
    <h2 id="hope-h">What I hope they do</h2>
    <p>Feeling understood changes how you meet a hard day. You come back more easily.</p>
    <p>And you might find a little more room for the people around you. They’re having a day too.</p>
    </div>
    <div class="stack">
    <p class="display m">Graeme</p>
    <div class="row"><a class="btn primary" href="../move/">Alongside: Move</a><a class="btn quiet" href="../home/">Alongside: Home</a></div>
    </div>
  </section>
</div>
"""
ABOUT_TITLE, ABOUT_DESC = "Why I built them | Alongside", "Graeme, who makes Alongside: Move and Alongside: Home, on why he built them."
if not SHOW_HOME:
    ABOUT_TITLE, ABOUT_DESC = "Why I built it | Alongside", "Graeme, who makes Alongside: Move, on why he built it."
    ABOUT = swap(ABOUT, [
        ("Why I built them", "Why I built it"),
        ("    <p>Then I looked at the rest of the week: the meals, the shopping, the house. The apps for those wanted the same discipline, and scored the same bad weeks. So I built Alongside: Home, for my own family first.</p>\n", ""),
        ("What I hope they do", "What I hope it does"),
        ('<a class="btn quiet" href="../home/">Alongside: Home</a>', ""),
    ])
write("about", page("about/index.html", title=ABOUT_TITLE,
    description=ABOUT_DESC,
    brand="family", area="about", body=ABOUT, note="About, now the family's (website concept v1). Move's story and recording kept word for word."))

# ============================================================= Accessibility
A11Y = """
<div class="wrap page-top">
  <article>
    <div class="head"><h1 class="display xl" tabindex="-1">Accessibility</h1>
    <p class="lead">Alongside is built for people other apps have let down, and that has to include people who use a screen reader, a keyboard, larger text or less motion.</p></div>
    <div class="cols2">
    <section aria-labelledby="a11y-target" class="prose">
      <h2 id="a11y-target">What we aim for</h2>
      <p>This website, Alongside: Move and Alongside: Home aim to meet the Web Content Accessibility Guidelines (WCAG) 2.2 at level AA.</p>
      <p>This statement covers this website, the Move app at app.buildnewhabits.co.uk, and the Home app at build-new-habits.github.io/Home-OS. Both apps are still being tested, so all three are changing week by week.</p>
    </section>
    <section aria-labelledby="a11y-site" class="prose">
      <h2 id="a11y-site">This website</h2>
      <ul>
        <li>The Display button on every page sets the text size, light or dark, high contrast, an easier-to-read font, and less movement. Your choices are kept on your device only, and match the settings in the apps. Without JavaScript the pages follow your device’s own settings.</li>
        <li>Every page can be used with a keyboard alone, starts with a link to skip to the main content, and shows where the keyboard is.</li>
        <li>The Free and paid switches say which one is chosen, and the steps of every screen are written out underneath.</li>
        <li>The videos have a voice-over and never play by themselves. Their captions are part of the picture, so they make sense with the sound off, and every video has its words written out underneath. Every video also has a caption track you can switch on with every word the coach says, and Home’s videos have a transcript to download.</li>
        <li>Text and background colours were checked for contrast in every theme, including high contrast.</li>
        <li>Tables have proper row and column headings.</li>
      </ul>
    </section>
    <section aria-labelledby="a11y-app" class="prose">
      <h2 id="a11y-app">The apps</h2>
      <ul>
        <li>Both apps have the same display settings as this website, on Free and on the paid tiers, always.</li>
        <li>Every screen of Alongside: Move is checked automatically, on both Free and the Plan, at normal text and at 1.45 and 2 times the size: nothing may run off the side of a phone, and no word may be split.</li>
        <li>Every screen of Alongside: Home is checked automatically on every change, including colour contrast in every theme and every button’s name.</li>
        <li>Both apps follow your phone’s Reduce motion setting.</li>
        <li>Every button and switch has a name a screen reader can read.</li>
      </ul>
    </section>
    <section aria-labelledby="a11y-known" class="prose">
      <h2 id="a11y-known">What isn't right yet</h2>
      <ul>
        <li>Neither the website nor the apps have had an independent accessibility audit, or been tested by disabled people. Both are planned before the apps are offered more widely.</li>
        <li>The mailing list sign-up is switched off until it is connected, so it cannot be used by anyone yet.</li>
        <li>Some exercise pictures in Alongside: Move are being redrawn because they don’t show the position clearly.</li>
      </ul>
    </section>
    <section aria-labelledby="a11y-tell" class="prose">
      <h2 id="a11y-tell">Tell us</h2>
      <p>If something on the website or in an app is hard to use, or you need anything in a different format, email <span class="email">hello@buildnewhabits.co.uk</span>. Say what you were trying to do and, if you can, what you were using (a screen reader, a keyboard, a larger text size). We aim to reply within 5 working days.</p>
    </section>
    </div>
    <p class="small" style="margin-top:40px">Prepared 18 October 2026. Last reviewed 29 November 2026.</p>
  </article>
</div>
"""
A11Y_DESC = "How this website, Alongside: Move and Alongside: Home aim to meet WCAG 2.2 AA, what isn't right yet, and how to tell us."
if not SHOW_HOME:
    A11Y_DESC = "How this website and Alongside: Move aim to meet WCAG 2.2 AA, what isn't right yet, and how to tell us."
    A11Y = swap(A11Y, [
        ("This website, Alongside: Move and Alongside: Home aim", "This website and Alongside: Move aim"),
        ("covers this website, the Move app at app.buildnewhabits.co.uk, and the Home app at build-new-habits.github.io/Home-OS. Both apps are still being tested, so all three are changing week by week.", "covers this website and the Move app at app.buildnewhabits.co.uk. The app is still being tested, so both are changing week by week."),
        ("match the settings in the apps.", "match the settings in the app."),
        (" with every word the coach says, and Home’s videos have a transcript to download.", " with every word the coach says."),
        ('<h2 id="a11y-app">The apps</h2>', '<h2 id="a11y-app">The app</h2>'),
        ("Both apps have the same display settings as this website, on Free and on the paid tiers, always.", "The app has the same display settings as this website, on Free and on the Plan, always."),
        ("        <li>Every screen of Alongside: Home is checked automatically on every change, including colour contrast in every theme and every button’s name.</li>\n", ""),
        ("Both apps follow your phone’s", "The app follows your phone’s"),
        ("Neither the website nor the apps have had", "Neither the website nor the app has had"),
        ("before the apps are offered more widely", "before the app is offered more widely"),
        ("on the website or in an app is hard", "on the website or in the app is hard"),
    ])
write("accessibility", page("accessibility/index.html", title="Accessibility | Alongside",
    description=A11Y_DESC,
    brand="family", area="", body=A11Y, note="Accessibility statement, now covering the whole family (website concept v1)."))

# ================================================================== Policies
import json as _json
POLICIES = _json.loads((ROOT / "tools/policies/built.json").read_text())
APPS = {"move": "Alongside: Move", "home": "Alongside: Home", "family": "Alongside: Move and Alongside: Home" if SHOW_HOME else "Build New Habits"}

def policy_body(p, up):
    html_body = (ROOT / "tools/policies/html" / (p["src"][:-3] + ".html")).read_text()
    toc = ""
    if len(p["toc"]) >= 4:
        items = "".join(f'<li><a href="#{sid}">{t}</a></li>' for sid, t in p["toc"])
        toc = f'<nav class="toc" aria-labelledby="toc-h"><h2 id="toc-h">On this page</h2><ul>{items}</ul></nav>'
    others = [q for q in POLICIES if q["app"] == p["app"] and q is not p] if p["app"] != "family" else []
    other = ""
    if others:
        other = "Also for " + APPS[p["app"]] + ": " + ", ".join(f'<a href="{up}{q["slug"]}/">{esc(q["title"])}</a>' for q in others) + ". "
    return f"""
<div class="wrap page-top policy">
  <article>
    <div class="head">
      <p class="small">{esc(APPS[p["app"]])}</p>
      <h1 class="display xl" tabindex="-1">{esc(p["heading"])}</h1>
      <p class="version">{esc(p["version"])}</p>
      <div class="row"><a class="btn quiet" href="{up}{p["pdf"]}" download>Download as a PDF<span class="vh">: {esc(p["heading"])}</span> ({p["pdf_kb"]} KB)</a></div>
    </div>
    {toc}
    <div class="prose">
{html_body}
    </div>
    <p class="other small">{other}<a href="{up}policies/">All our policies</a>, and <a href="{up}complaints/">how to complain</a>.</p>
  </article>
</div>
"""

for p in POLICIES:
    depth = p["slug"].count("/") + 1
    up = "../" * depth
    brand = p["app"] if p["app"] != "family" else "family"
    area = p["app"] if p["app"] in ("move", "home") else ""
    write(p["slug"], page(f'{p["slug"]}/index.html', title=f'{p["heading"]} | Alongside',
        description=f'{p["heading"]}, {p["version"]}. Also as a PDF to download.',
        brand=brand, area=area, body=policy_body(p, up),
        note=f'{p["title"]}, {p["version"]}, from tools/policies/ (build-policies.py). Words are written in BNH-Files.'))

def pol_card(app, heading, up="../"):
    items = ""
    for p in [q for q in POLICIES if q["app"] == app]:
        items += f'<li><a class="doc" href="{up}{p["slug"]}/">{esc(p["title"])}</a><span class="small">{esc(p["version"])} · <a href="{up}{p["pdf"]}" download>PDF<span class="vh">: {esc(p["heading"])}</span>, {p["pdf_kb"]} KB</a></span></li>'
    return f'<section class="pol-card" aria-labelledby="pol-{app}"><h2 id="pol-{app}">{heading}</h2><ul>{items}</ul></section>'

POLICIES_PAGE = f"""
<div class="wrap page-top">
  <div class="head"><h1 class="display xl" tabindex="-1">Policies</h1>
  <p class="lead">What each app keeps about you, the terms for using it, how we help keep you safe, and how to complain. Each one is a page to read here, and a PDF to download.</p></div>
  <div class="pol-grid">
    {pol_card("move", "Alongside: Move")}
    {pol_card("home", "Alongside: Home")}
    <section class="pol-card" aria-labelledby="pol-both"><h2 id="pol-both">Both apps</h2><ul>{"".join(f'<li><a class="doc" href="../{p["slug"]}/">{esc(p["title"])}</a><span class="small">{esc(p["version"])} · <a href="../{p["pdf"]}" download>PDF<span class="vh">: {esc(p["heading"])}</span>, {p["pdf_kb"]} KB</a></span></li>' for p in POLICIES if p["app"] == "family")}<li><a class="doc" href="../accessibility/">Accessibility</a><span class="small">This website and both apps</span></li></ul></section>
  </div>
  <p class="small" style="margin-top:40px">Need one in a different format? Email <span class="email">hello@buildnewhabits.co.uk</span>.</p>
</div>
"""
POL_DESC = "Privacy, terms, keeping you safe and complaints, for Alongside: Move and Alongside: Home. Each as a page and a PDF."
if not SHOW_HOME:
    POL_DESC = "Privacy, terms, keeping you safe and complaints, for Alongside: Move. Each as a page and a PDF."
    POLICIES_PAGE = swap(POLICIES_PAGE, [
        ("What each app keeps about you", "What the app keeps about you"),
        (pol_card("home", "Alongside: Home"), ""),
        ('<h2 id="pol-both">Both apps</h2>', '<h2 id="pol-both">Complaints and accessibility</h2>'),
        ("This website and both apps", "This website and the app"),
    ])
write("policies", page("policies/index.html", title="Policies | Alongside",
    description=POL_DESC,
    brand="family", area="", body=POLICIES_PAGE, note="Every policy, each with its PDF."))
