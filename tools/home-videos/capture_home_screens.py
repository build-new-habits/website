# tools/home-videos/capture_home_screens.py
# 29 Nov 2026 v1 - captures the screens for the Home videos (see build_home_videos.py).
# Run: python3 capture_home_screens.py HOME-OS-FOLDER SHOTS capture_spec.json
# Needs Chrome and Playwright. Hearth screens are taken by serving hearth.js with
# Hearth switched on, for the capture only; the app itself is not changed.
# Captures Home app screens for the website videos, in guest mode with a
# made-up household. A shot: route, optional clicks, optional scroll-to-text.
import asyncio, mimetypes, pathlib, sys, json
from playwright.async_api import async_playwright

ROOT = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2]); SPEC = json.loads(pathlib.Path(sys.argv[3]).read_text())
ORIGIN = 'https://home.example.test'
HEARTH = {'on': False}

async def serve(route):
    url = route.request.url
    if not url.startswith(ORIGIN): await route.abort(); return
    path = url[len(ORIGIN):].split('?')[0].split('#')[0] or '/index.html'
    f = ROOT / path.lstrip('/')
    if not f.is_file(): await route.fulfill(status=404, body=''); return
    body = f.read_bytes()
    if HEARTH['on'] and path.endswith('/js/data/hearth.js'):
        body = body.replace(b"known = { hearth: false, until: null, from: 'default' };", b"known = { hearth: true, until: null, from: 'default' };")
    ctype = 'text/javascript' if f.suffix in ('.js', '.mjs') else (mimetypes.guess_type(str(f))[0] or 'application/octet-stream')
    await route.fulfill(status=200, body=body, headers={'content-type': ctype})

SEED = """async () => {
  const up = await import('/js/data/upkeep.js');
  const today = new Date().toISOString().slice(0,10);
  await up.setUpHome({bedrooms:3, bathrooms:1, kids:true, pets:false, garden:true, binDay:2}, new Proxy({}, {get: () => 'while'}), today);
  return 'seeded';
}"""

async def run(p, hearth, shots):
    HEARTH['on'] = hearth
    b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx = await b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, service_workers='block', reduced_motion='reduce')
    await ctx.route('**/*', serve)
    pg = await ctx.new_page()
    pg.on('pageerror', lambda e: print('  pageerror', str(e)[:160]))
    await pg.add_init_script("try{localStorage.setItem('home-os-mode','local')}catch(e){}")
    await pg.goto(f'{ORIGIN}/index.html#/dashboard', wait_until='load'); await pg.wait_for_timeout(1500)
    print(await pg.evaluate(SEED))
    for s in shots:
        if s.get('route'):
            await pg.goto(f"{ORIGIN}/index.html#{s['route']}", wait_until='load'); await pg.wait_for_timeout(1800)
        for c in s.get('clicks', []):
            loc = pg.get_by_role('button', name=c).first
            if await loc.count() == 0: loc = pg.get_by_role('link', name=c).first
            if await loc.count() == 0: loc = pg.get_by_text(c, exact=False).first
            try:
                await loc.click(timeout=4000); await pg.wait_for_timeout(1500)
            except Exception as e:
                print('  could not click', c)
        if s.get('scroll'):
            await pg.evaluate("t => { const el=[...document.querySelectorAll('main *')].find(e=>e.children.length===0&&e.textContent.trim().startsWith(t)); if(el){ el.scrollIntoView({block:'start'}); window.scrollBy(0,-90);} }", s['scroll'])
        else:
            await pg.evaluate('window.scrollTo(0,0)')
        await pg.evaluate('document.activeElement && document.activeElement.blur()')
        await pg.wait_for_timeout(400)
        await pg.screenshot(path=str(OUT / f"{s['out']}.png"))
        m = await pg.query_selector('main')
        print(s['out'], '->', (await pg.evaluate('location.hash')), ((await m.inner_text())[:90].replace('\n', ' | ') if m else ''))
    await b.close()

async def main():
    async with async_playwright() as p:
        await run(p, False, [s for s in SPEC if not s.get('hearth')])
        await run(p, True, [s for s in SPEC if s.get('hearth')])

asyncio.run(main())
