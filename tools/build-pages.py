#!/usr/bin/env python3
# tools/build-pages.py
# 29 Nov 2026 v1
#
# v1 - Writes the Alongside family pages from one place, so the header,
#   footer, Display button and page parts are the same everywhere:
#   the family front page, About, Accessibility, and Alongside: Home's pages
#   (overview, How it works, six situations, Free and Hearth).
#   Move's own pages (move/, edit-plan/) are hand-written and not touched.
#
# Run:  python3 tools/build-pages.py      (no packages needed)
# Then commit the pages it writes. Edit words here, never in the output.
import os, html, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
TODAY = "29 Nov 2026"
CSS_V = "1"
HOME_APP = "https://build-new-habits.github.io/Home-OS/"
MOVE_APP = "https://app.buildnewhabits.co.uk/"

WORDMARK = (ROOT / "assets/brand/alongside-wordmark.svg").read_text().replace(' role="img" aria-labelledby="t"><title id="t">Alongside</title>', ' aria-hidden="true" focusable="false">')
MARK = (ROOT / "assets/brand/bnh-mark.svg").read_text().replace(' role="img" aria-labelledby="t"><title id="t">Build New Habits</title>', ' aria-hidden="true" focusable="false">')

HEAD_SCRIPT = """<script>
(function(){var d=document.documentElement,p={};try{p=JSON.parse(localStorage.getItem('alongside-display')||'{}')||{};}catch(e){}
d.dataset.text=p.text||'standard';d.dataset.look=p.look||'device';d.dataset.font=p.font||'standard';d.dataset.motion=p.motion||'device';
d.dataset.contrast=p.contrast||((window.matchMedia&&matchMedia('(prefers-contrast: more)').matches)?'high':'standard');})();
</script>"""

def esc(s): return html.escape(s, quote=True)

def page(path, *, title, description, brand, area, sub=None, body, note):
    depth = path.count("/")
    up = "../" * depth
    nav = [("move", f"{up}move/", 'Alongside: <b>Move</b>', "lock move"),
           ("home", f"{up}home/", 'Alongside: <b>Home</b>', "lock home"),
           ("about", f"{up}about/", "About", "")]
    navhtml = "".join(f'<a href="{h}" class="{c}"{" aria-current=\"page\"" if area == k else ""}>{t}</a>' for k, h, t, c in nav)
    appbar = ""
    if brand == "home":
        subs = [("overview", f"{up}home/", "Overview"), ("how", f"{up}home/how-it-works/", "How it works"), ("plans", f"{up}home/free-and-hearth/", "Free and Hearth")]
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
<link rel="icon" href="{up}assets/brand/bnh-mark-teal.svg" type="image/svg+xml">
{HEAD_SCRIPT}
<link rel="preload" href="{up}assets/fonts/newsreader-latin-500-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{up}assets/fonts/inter-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{up}css/alongside.css?v={CSS_V}">
</head>
<body data-brand="{brand}">
<a class="skip" href="#main">Skip to main content</a>
<header class="site">
  <div class="wrap bar">
    <a class="brand" href="{up or './'}"><span class="vh">Alongside, the family of apps: front page</span>{WORDMARK}</a>
    <nav class="main" aria-label="Main">{navhtml}</nav>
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
    <a href="{up}about/">About</a><a href="{up}accessibility/">Accessibility</a>
    <span class="small email">hello@buildnewhabits.co.uk</span>
  </div>
</footer>
<script src="{up}js/alongside.js?v={CSS_V}"></script>
</body>
</html>
"""

def phone(src, alt, extra=""):
    return f'<figure class="phone"{extra}><img src="{src}" alt="{esc(alt)}" width="600" height="1298" loading="lazy" decoding="async"></figure>'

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
    <p class="lead">Built for real life: the good days, and the ones where everything feels like too much.</p>
    <div class="row"><a class="btn primary" href="move/">Meet Alongside: Move</a><a class="btn quiet" href="home/">Meet Alongside: Home</a></div>
  </div>
  <div class="duo rise" role="group" aria-label="Alongside: Move and Alongside: Home, side by side">
    <span class="disc" aria-hidden="true"></span>
    {phone("assets/screens/move/today.webp", "Alongside: Move’s Today screen: How are you today? Check in, or something gentler.")}
    {phone("assets/screens/home/upkeep.webp", "Alongside: Home’s Upkeep screen: How’s today looking? Energy and time, then your 20 minutes, hygiene first.")}
  </div>
</section>

<section class="band ruled" aria-labelledby="apps-h">
  <div class="wrap">
    <div class="head rise"><h2 id="apps-h" class="display l">Two apps, one way of doing things.</h2><p class="lead">Each does one part of life well, and neither ever makes you feel behind.</p></div>
    <div class="grid2">
      <a class="appcard move rise" href="move/">
        <div class="shot">{phone("assets/screens/move/checkin.webp", "")}</div>
        <div class="body"><p class="lockup">Alongside: <b>Move</b></p><p class="h">Exercise that fits the day you’re having.</p><p class="small">For bodies that change day to day, anyone carrying a niggle, and anyone the other apps left behind.</p><span class="go">See Alongside: Move</span></div>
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
      <li><strong>Accessibility is free</strong><span>Text size, contrast, themes and a reading font. Always.</span></li>
      <li><strong>Your data is yours</strong><span>Take all of it with you, whenever you like. No ads, ever.</span></li>
    </ul>
  </div>
</section>

<section class="band" aria-labelledby="yours-h">
  <div class="wrap showcase">
    <div class="stack rise">
      <h2 id="yours-h" class="display l">Make it yours, here too.</h2>
      <p class="lead">The same display settings as the apps: text size, light or dark, high contrast, an easier-to-read font, and less movement. Set them once; they stay on this device.</p>
      <div class="row"><button class="btn primary" type="button" data-open-display hidden>Open Display</button></div>
    </div>
    <div class="swatches rise" aria-hidden="true">
      <div class="sw a"><span class="aa">Aa</span><small>Standard, light</small></div>
      <div class="sw b"><span class="aa">Aa</span><small>Large, dark</small></div>
      <div class="sw c"><span class="aa">Aa</span><small>Largest, high contrast, easier to read</small></div>
    </div>
  </div>
</section>

<section class="band ruled" aria-labelledby="who-h">
  <div class="wrap founder rise">
    <span class="mark">{MARK}</span>
    <div class="stack" style="gap:10px;max-width:40rem">
      <h2 id="who-h" class="display l">Who makes them</h2>
      <p class="lead" style="max-width:none">I’m Graeme. I taught in classrooms for nearly twenty years, and I build the apps I needed and couldn’t find. Build New Habits is my company; Alongside is what it makes.</p>
      <a href="about/">Read why I built them</a>
    </div>
  </div>
</section>

<div class="wrap" style="padding-bottom:96px">
{signup("Hear about new apps", "Sign-up opens soon.", "em-family")}
</div>
"""
write("", page("index.html", title="Alongside: everyday apps that fit the day you’re having",
    description="Alongside makes everyday apps for real life: Alongside: Move for exercise, Alongside: Home for meals, shopping and the house. No streaks, no shame.",
    brand="family", area="", body=FAMILY,
    note="The Alongside family front page (website concept v1). Move's pages moved to /move/."))

# ===================================================================== Home
H = "assets/screens/home/"
HOME = f"""
<section class="wrap hero">
  <div class="stack rise">
    <h1 class="display xl" tabindex="-1">Meals, shopping and the house, planned around your week.</h1>
    <p class="lead">You don’t have to keep up with it. Home keeps up with you.</p>
    <p class="small">For busy households, people cooking for one, and anyone the other apps nagged.</p>
    <div class="row"><a class="btn primary" href="{HOME_APP}">Try the app</a><span class="small">Still being built, so things will change. Free to try.</span></div>
    <ul class="chips" aria-label="At a glance"><li>In testing now</li><li>Free to start</li><li>Built to be kind</li></ul>
  </div>
  <div class="duo rise" role="group" aria-label="Alongside: Home screens">
    <span class="disc" aria-hidden="true"></span>
    {phone("../" + H + "recipe.webp", "A recipe: Mushroom and lentil cottage pie. You have 0 of 10. Add the 10 missing to the list.")}
    {phone("../" + H + "shop.webp", "The shopping list, by where things go: carrots, mushrooms, onion, potatoes, lentils.")}
  </div>
</section>

<section class="band tint" aria-labelledby="sf-h">
  <div class="wrap">
    <div class="head rise"><h2 id="sf-h" class="display l">Sound familiar?</h2></div>
    <div class="grid3 rise">
      <p class="familiar">Three rows of “1 lemon” on the shopping list.</p>
      <p class="familiar">Bought it again, and it was already in the cupboard.</p>
      <p class="familiar">A cleaning app that scores you for a bad week.</p>
    </div>
    <p class="display m rise" style="margin-top:40px;color:var(--accent)">The app should do the remembering, not you.</p>
  </div>
</section>

<section class="band" aria-labelledby="see-h">
  <div class="wrap see" data-tier-scope>
    <div class="stack">
      <h2 id="see-h" class="display l">See it work</h2>
      <div class="switch" role="group" aria-label="Show the app on"><button type="button" aria-pressed="true" data-tier="free">Free</button><button type="button" aria-pressed="false" data-tier="hearth">Hearth</button></div>
      <p class="small" aria-live="polite" data-tier-note>Showing the app on Free.</p>
      <details class="steps" open><summary>What the screen shows</summary>
        <ol data-for="free"><li>Say how your energy is, and how long you have.</li><li>Hygiene first: the kitchen and bathroom come to the top.</li><li>Dusting can wait a few days.</li><li>Do it with me: one step at a time.</li><li>Stop when you need to. That still counts.</li></ol>
        <ol data-for="hearth"><li>See the whole week, evened out.</li><li>Make any day lighter.</li><li>Share the jobs out in the house.</li><li>Roast on Sunday? The oven clean follows.</li><li>Running low on bin bags? They go on the list.</li></ol>
      </details>
      <a href="how-it-works/">Compare Free and Hearth in six situations</a>
    </div>
    <figure class="screen" data-for="free">{phone("../" + H + "upkeep.webp", "Upkeep on Free: low energy, 20 minutes, three jobs, hygiene first.")}<figcaption>Low energy, 20 minutes: hygiene comes first.</figcaption></figure>
    <figure class="screen" data-for="hearth">{phone("../" + H + "upkeep-week.webp", "Upkeep on Hearth: the week evened out, so no day gets heavy.")}<figcaption>The same jobs, spread so no day gets heavy.</figcaption></figure>
  </div>
</section>

<section class="band tint" aria-labelledby="notice-h">
  <div class="wrap grid2" style="align-items:center">
    <div class="head rise" style="margin:0"><h2 id="notice-h" class="display l">A helper that notices</h2><p class="lead">Low on energy, with 20 minutes? Home says what matters today, and what can wait.</p></div>
    <div class="stack rise" style="gap:12px">
      <p class="line-said">Hygiene first: this one keeps the house healthy.</p>
      <p class="line-said">These can wait.</p>
      <p class="small">Lines the app really says.</p>
    </div>
  </div>
</section>

<section class="band" aria-labelledby="price-h">
  <div class="wrap">
    <div class="head rise"><h2 id="price-h" class="display l">Free, or Hearth</h2><p class="lead">Free helps with today. Hearth helps with the bigger picture: the whole week, the year ahead, and everyone in the house.</p></div>
    <div class="grid2 rise" style="margin-bottom:28px">
      <div class="price"><h3 class="h">Free</h3><p class="amt">£0</p><p class="small">Always. No ads.</p></div>
      <div class="price main"><h3 class="h">Hearth</h3><p class="amt">£3.99 <span>a month</span></p><p class="small">or £34.99 a year, for the whole household, every phone. 14 days to try it first.</p></div>
    </div>
    {table("What each one includes", [
      ("Plan", "Dinners, this week", "Every meal, any week, Shape my week"),
      ("Shopping list", "One list from the plan, minus the cupboard", "Three lists, regulars, built for you, shared live"),
      ("Pantry", "Up to 30 things", "Everything, with dates, filled from shopping"),
      ("Recipes and import", "10 recipes, 3 imports a month", "As many as you like, plus photos and Instagram"),
      ("Upkeep", "Today’s jobs, fitted to your energy and time", "Seasonal jobs, an even week, jobs shared out, cleaning supplies to your list"),
      ("Household", "One phone", "The whole family, synced"),
      ("Cook mode, text size, contrast, export", True, True)])}
    <p class="small" style="margin-top:16px">Hearth goes on sale after testing. Free stays free. <a href="free-and-hearth/">See everything in Free and Hearth</a></p>
  </div>
</section>

<section class="band tint" aria-labelledby="phone-h">
  <div class="wrap grid2">
    <div class="head rise" style="margin:0"><h2 id="phone-h" class="display l">Put it on your phone</h2><p class="lead">No app store needed while it’s in testing.</p></div>
    <div class="grid2 rise" style="gap:24px">
      <div><h3 class="h">Android</h3><ol class="plain"><li>Open the app in Chrome.</li><li>Tap the menu (three dots).</li><li>Tap Install app, or Add to home screen.</li></ol></div>
      <div><h3 class="h">iPhone</h3><ol class="plain"><li>Open the app in Safari.</li><li>Tap Share.</li><li>Tap Add to Home Screen.</li></ol></div>
    </div>
  </div>
</section>

<div class="wrap" style="padding-block:64px 96px">
{signup("Be one of the first testers", "Made for one family first. Sign-up opens soon.", "em-home")}
</div>
"""
write("home", page("home/index.html", title="Alongside: Home | Meals, shopping and the house, planned around your week",
    description="Alongside: Home plans the meals, builds the shopping list from what you don't have, and fits the house jobs to your energy. Free to start.",
    brand="home", area="home", sub="overview", body=HOME, note="Alongside: Home's overview (website concept v1, section 5)."))

# ------------------------------------------------------------- situations
SITS = [
  dict(slug="tea", title="When I want to know what’s for tea", short="…want to know what’s for tea",
       line="Free plans this week’s dinners. Hearth plans every meal, shaped around what’s on.",
       intro="Free plans this week’s dinners and helps you choose. Hearth plans every meal, any week ahead, shaped around what’s on.",
       free=("meal-coach", "Help me choose: what it’s for, how long you have, what you feel like.", "Help me choose narrows the recipes in a few taps.",
             ["Tap Help me choose.", "Say what it’s for and how long you have.", "Say what you feel like, or skip it.", "Pick one and plan it for tonight."]),
       hearth=("week-shaper", "Shape my week: the week so far, what’s on today, and ideas for dinner.", "Shape my week: the rules you set, and what’s on.",
               ["Set your rules once: fish twice, meat once, veggie otherwise.", "Add what’s on: a match, the gym, guests.", "Get ideas each day from your recipes and the whole library.", "Or let Home choose from what’s in the pantry."]),
       rows=[("Help me choose", True, True), ("Plan dinners this week", True, True), ("Breakfasts, lunches, snacks and drinks", False, True), ("Any week ahead, and repeat a week", False, True), ("Shape my week from your rules", False, True)]),
  dict(slug="recipes", title="When I’ve found a recipe I like", short="…have found a recipe I like",
       line="Both import from a link. Hearth also reads cookbook photos and Instagram.",
       intro="Both bring a recipe in from a link or pasted text, and work out its nutrition. Hearth also reads cookbook photos and social posts, and keeps as many as you like.",
       free=("recipe", "A recipe: what you have, what’s missing, and one tap to add it to the list.", "What you have, and what’s missing, in one place.",
             ["Share a recipe page to Home, or paste its link.", "Check it and save it.", "Nutrition is worked out for you.", "Add what’s missing to the shopping list."]),
       hearth=("import", "Import a recipe: a link, pasted text, or a photo of a cookbook page.", "A link, some text, or a photo of the page.",
               ["Take a photo of a cookbook page or a recipe card.", "Or share an Instagram or TikTok post.", "The steps come back plain, one action each.", "Keep as many recipes as you like."]),
       rows=[("Import from a link or pasted text", "3 a month", "As many as you like"), ("Photos, cookbook pages, Instagram and TikTok", False, True), ("Your own recipes", "Up to 10", "As many as you like"), ("Nutrition", "Calories", "Full macros, per person"), ("Community library", "10 recipes each month", "The whole library")]),
  dict(slug="shop", title="When I’m doing the big shop", short="…am doing the big shop",
       line="Both build the list minus the cupboard. Hearth splits it and shares it live.",
       intro="Both build the list from the plan and take off what’s already in. Hearth splits it into three lists, remembers your regulars and shares it live.",
       free=("shop", "The list, by where things go, with Have it on every row.", "One list, by where things go.",
             ["Build the list from this week’s plan.", "What’s already in the cupboard comes off.", "The same thing twice becomes one row.", "Tick it into the basket as you go."]),
       hearth=("shop-lists", "Groceries, Household and Toiletries, each its own list.", "Groceries, Household and Toiletries, kept apart.",
               ["Groceries, Household and Toiletries, kept apart.", "Your regulars come back each week.", "The list is built for you from the plan.", "A tick on one phone shows on the others."]),
       rows=[("Built from the plan, minus what’s in", True, True), ("Groceries, Household and Toiletries lists", False, True), ("Favourites and regulars", False, True), ("Shared live with the household", False, True)]),
  dict(slug="cupboards", title="When I want to use what we have", short="…want to use what we have",
       line="Free keeps a short cupboard list. Hearth keeps everything, with dates.",
       intro="Free keeps a short list of what’s in and finds what you can make. Hearth keeps everything, with dates, and fills it from your shopping.",
       free=("tonight", "What can I make? Recipes that need the fewest things to buy.", "What can I make with what we have?",
             ["Tick what you have.", "Ask What can I make?", "See what needs the fewest things to buy.", "Plan it, or add the missing bits to the list."]),
       hearth=("pantry", "The pantry: quick start, find something, and what’s worth using up.", "The whole pantry, and what to use first.",
               ["What you buy goes into the pantry.", "Use-by dates are kept for you.", "Worth using up shows what to cook first.", "What’s in comes off the shopping list."]),
       rows=[("Pantry", "Up to 30 things", "Everything"), ("What can I make?", True, True), ("Use-by dates", False, True), ("Filled from your shopping", False, True), ("Worth using up", False, True)]),
  dict(slug="house", title="When the house needs doing", short="…need the house doing",
       line="Both fit today’s jobs to your energy. Hearth evens out the week and shares the jobs.",
       intro="Both fit today’s jobs to your energy and time, hygiene first. Hearth evens out the whole week and shares the jobs around the house.",
       free=("upkeep", "Upkeep on Free: low energy, 20 minutes, three jobs, hygiene first.", "Low energy, 20 minutes: hygiene comes first.",
             ["Say how your energy is, and how long you have.", "Hygiene first: the bathroom comes to the top.", "Dusting can wait a few days.", "Do it with me: one step at a time.", "Stop when you need to. That still counts."]),
       hearth=("upkeep-week", "Upkeep on Hearth: the week evened out, so no day gets heavy.", "The same jobs, spread so no day gets heavy.",
               ["See the whole week, evened out.", "Make any day lighter.", "Share the jobs out in the house.", "Roast on Sunday? The oven clean follows.", "Running low on bin bags? They go on the list."]),
       rows=[("Today’s jobs, by energy and time", True, True), ("Do it with me, step by step", True, True), ("An even week, with lighter days", False, True), ("Jobs shared in the household", False, True), ("Jobs that follow your cooking", False, True)]),
  dict(slug="seasons", title="When the seasons change", short="…feel the seasons change",
       line="Free shows what’s in season. Hearth spreads a season’s jobs over Saturdays.",
       intro="Free shows what’s in season to cook. Hearth adds a season’s house jobs in one tap, spread over Saturdays, and a whole menu to your meals.",
       free=("occasions", "Seasons and occasions: menus for autumn, Halloween, Christmas and birthdays.", "Menus for the time of year.",
             ["Open Seasons and occasions.", "See what’s in season now.", "Open a menu, starter to pudding."]),
       hearth=("seasons", "Ready for winter: tick the jobs, and see the time they take.", "Ready for winter, ticked and spread out.",
               ["See the season’s jobs: radiators, alarms, the outside tap.", "Tick the ones you want.", "They are spread over Saturdays, so no weekend gets heavy.", "Add a whole menu to your meals in one tap."]),
       rows=[("Seasons and occasions menus", True, True), ("A whole menu into your meals in one tap", False, True), ("Seasonal house jobs", False, True), ("Spread over Saturdays", False, True)]),
]

cards = "".join(f'<a class="sit" href="{s["slug"]}/"><div class="t"><h3>{s["short"]}</h3><p>{s["line"]}</p><span class="go">See it on Free and Hearth</span></div><img src="../../{H}{s["free"][0]}.webp" alt="" loading="lazy"></a>' for s in SITS)
HOW = f"""
<div class="wrap page-top">
  <div class="head rise"><h1 class="display xl" tabindex="-1">How it works</h1><p class="lead">Pick the moment that sounds like you. Each one shows the app on Free and on Hearth.</p></div>
  <div class="grid2 rise" style="margin-bottom:56px">
    <div class="frame free"><p class="display m">Free helps with today.</p><p class="small">Tonight’s tea, this week’s list, today’s jobs.</p></div>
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
    fs, hs = s["free"], s["hearth"]
    pager = '<nav class="pager" aria-label="More situations">'
    if prev_: pager += f'<a href="../{prev_["slug"]}/"><small>Previous</small><strong>{prev_["title"]}</strong></a>'
    if next_: pager += f'<a class="next" href="../{next_["slug"]}/"><small>Next</small><strong>{next_["title"]}</strong></a>'
    else: pager += '<a class="next" href="../../free-and-hearth/"><small>Next</small><strong>Free and Hearth, side by side</strong></a>'
    pager += "</nav>"
    li = lambda xs: "".join(f"<li>{x}</li>" for x in xs)
    body = f"""
<div class="wrap" style="padding-block:40px 96px">
  <nav class="crumb" aria-label="Breadcrumb"><a href="../">How it works</a> / <span aria-current="page">{i + 1} of {len(SITS)}</span></nav>
  <div class="head rise"><h1 class="display xl" tabindex="-1">{s["title"]}</h1><p class="lead">{s["intro"]}</p></div>
  <div class="see" data-tier-scope>
    <div class="stack" style="gap:18px">
      <div class="switch" role="group" aria-label="Show the app on"><button type="button" aria-pressed="true" data-tier="free">Free</button><button type="button" aria-pressed="false" data-tier="hearth">Hearth</button></div>
      <p class="small" aria-live="polite" data-tier-note>Showing the app on Free.</p>
      <details class="steps" open><summary>What the screen shows</summary>
        <ol data-for="free">{li(fs[3])}</ol>
        <ol data-for="hearth">{li(hs[3])}</ol>
      </details>
      {table("What each one does", s["rows"], narrow=True, first="What it does")}
      <p><strong>Hearth:</strong> £3.99 a month, or £34.99 a year for the whole household. <a href="../../free-and-hearth/">Compare everything</a></p>
    </div>
    <figure class="screen" data-for="free">{phone("../../../" + H + fs[0] + ".webp", fs[1])}<figcaption>{fs[2]}</figcaption></figure>
    <figure class="screen" data-for="hearth">{phone("../../../" + H + hs[0] + ".webp", hs[1])}<figcaption>{hs[2]}</figcaption></figure>
  </div>
  {pager}
  <p class="small" style="margin-top:24px">All screens are from the app, with example data. Videos of each will follow. Hearth goes on sale after testing. Free stays free.</p>
</div>
"""
    write(f"home/how-it-works/{s['slug']}", page(f"home/how-it-works/{s['slug']}/index.html", title=f"{s['title']} | Alongside: Home",
        description=s["intro"], brand="home", area="home", sub="how", body=body, note=f"Home: situation {i + 1} of 6 (website concept v1)."))

PLANS = f"""
<div class="wrap page-top">
  <div class="head rise"><h1 class="display xl" tabindex="-1">Free and Hearth</h1><p class="lead">Free helps with today. Hearth helps with the bigger picture: the whole week, the year ahead, and everyone in the house.</p></div>
  <div class="grid3 rise" style="margin-bottom:40px">
    <div class="price"><h2 class="h">Free</h2><p class="amt">£0</p><p class="small">Always. One phone, this week’s dinners, today’s jobs.</p></div>
    <div class="price main"><h2 class="h">Hearth</h2><p class="amt">£3.99 <span>a month</span></p><p class="small">or £34.99 a year. The whole household, every phone. 14 days to try it first.</p></div>
    <div class="price founder"><h2 class="h">Founder price</h2><p class="amt">£29.99 <span>a year</span></p><p class="small">For the first households, kept for as long as you stay. Dates to be announced.</p></div>
  </div>
  {table("What Free and Hearth include", [
    ("Plan", "Dinners, this week", "All meals, any week ahead, repeat a week"),
    ("Week Shaper", False, "Your rules and the week’s events: five ideas a day, or one from your pantry"),
    ("Shopping list", "One list from the plan", "Groceries, Household and Toiletries; favourites and regulars; built each week; shared live"),
    ("Pantry", "A simple list, up to 30 things", "Everything, with use-by dates, filled from your shopping"),
    ("Your recipes", "Up to 10", "As many as you like"),
    ("Import", "3 a month, from a link or a caption", "As many as you like, plus Instagram, TikTok and cookbook photos"),
    ("Community library", "10 recipes each month", "The whole library"),
    ("Upkeep", "Today’s jobs, fitted to your energy and time; Do it with me", "Seasonal jobs spread over Saturdays, an even week with lighter days, jobs shared out, jobs that follow your cooking, cleaning supplies to your list"),
    ("Nutrition", "Calories", "Full macros, daily amounts, per person"),
    ("Household", "One phone", "The whole family, on every phone"),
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
    description="What Alongside: Home's Free and Hearth include. Hearth is £3.99 a month or £34.99 a year for the whole household.",
    brand="home", area="home", sub="plans", body=PLANS, note="Home: Free and Hearth (website concept v1). Prices are js/data/hearth.js in Home-OS."))

# ===================================================================== About
ABOUT = """
<div class="wrap page-top">
  <div class="head rise"><h1 class="display xl" tabindex="-1">Why I built them</h1><p class="lead">I’m Graeme. I was playing football, running and tennis. Then I got injured, and I couldn’t.</p></div>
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
  <section class="prose rise" aria-labelledby="story-h" style="margin-top:48px">
    <h2 id="story-h">My story</h2>
    <p>Apps told me to push. I couldn’t afford a physio. Walking into a gym took energy I didn’t have.</p>
    <p>I needed something that worked around what I could give that day. It didn’t exist, so I built it. That was Alongside: Move.</p>
    <p>Then I looked at the rest of the week: the meals, the shopping, the house. The apps for those wanted the same discipline, and scored the same bad weeks. So I built Alongside: Home, for my own family first.</p>
    <p class="display m">No streaks. No guilt when you’ve been away. Help that asks how you are first.</p>
  </section>
  <section class="band" aria-labelledby="believe-h" style="padding-bottom:0">
    <h2 id="believe-h" class="display l rise" style="margin-bottom:32px">What I believe</h2>
    <ul class="promises rise">
      <li><strong>Stopping isn’t failing</strong><span>If you disappear for two weeks, something was going on. The right answer is a kind welcome back.</span></li>
      <li><strong>Everyone deserves good support</strong><span>Safety, accessibility and getting your data out are never behind a paywall.</span></li>
      <li><strong>We are not separate</strong><span>Looking after ourselves is one way we reconnect, with ourselves and with each other.</span></li>
    </ul>
  </section>
  <section class="prose rise" aria-labelledby="hope-h" style="margin-top:64px">
    <h2 id="hope-h">What I hope they do</h2>
    <p>Feeling understood changes how you meet a hard day. You come back more easily.</p>
    <p>And you might find a little more room for the people around you. They’re having a day too.</p>
    <p class="display m">Graeme</p>
    <div class="row"><a class="btn primary" href="../move/">Alongside: Move</a><a class="btn quiet" href="../home/">Alongside: Home</a></div>
  </section>
</div>
"""
write("about", page("about/index.html", title="Why I built them | Alongside",
    description="Graeme, who makes Alongside: Move and Alongside: Home, on why he built them.",
    brand="family", area="about", body=ABOUT, note="About, now the family's (website concept v1). Move's story and recording kept word for word."))

# ============================================================= Accessibility
A11Y = """
<div class="wrap page-top">
  <article class="prose">
    <h1 class="display xl" tabindex="-1">Accessibility</h1>
    <p class="lead" style="max-width:none">Alongside is built for people other apps have let down, and that has to include people who use a screen reader, a keyboard, larger text or less motion.</p>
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
        <li>The videos have no sound and never play by themselves. Their captions are part of the picture, and every video has its steps written out underneath.</li>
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
        <li>Alongside: Home’s pages show still screens for now; their videos will follow.</li>
        <li>Some exercise pictures in Alongside: Move are being redrawn because they don’t show the position clearly.</li>
      </ul>
    </section>
    <section aria-labelledby="a11y-tell" class="prose">
      <h2 id="a11y-tell">Tell us</h2>
      <p>If something on the website or in an app is hard to use, or you need anything in a different format, email <span class="email">hello@buildnewhabits.co.uk</span>. Say what you were trying to do and, if you can, what you were using (a screen reader, a keyboard, a larger text size). We aim to reply within 5 working days.</p>
    </section>
    <p class="small">Prepared 18 October 2026. Last reviewed 29 November 2026.</p>
  </article>
</div>
"""
write("accessibility", page("accessibility/index.html", title="Accessibility | Alongside",
    description="How this website, Alongside: Move and Alongside: Home aim to meet WCAG 2.2 AA, what isn't right yet, and how to tell us.",
    brand="family", area="", body=A11Y, note="Accessibility statement, now covering the whole family (website concept v1)."))
