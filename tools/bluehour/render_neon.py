"""Draw the NEBULA THEATER neon sign in Chrome, on a transparent sheet, at a given width:height.
Writes neon-<w>x<h>.png and prints where the sign's own corners are on the sheet (the halo spills around them).
Run: python3 render_neon.py <aspect> <out.png> [border-radius]"""
import sys, json, asyncio, os, pathlib
from playwright.async_api import async_playwright

ASPECT = float(sys.argv[1]); OUT = sys.argv[2]; RADIUS = sys.argv[3] if len(sys.argv) > 3 else None
DSF = 3


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=os.environ.get('CHROME', '/usr/bin/google-chrome'), args=['--disable-gpu'])
        pg = await b.new_page(device_scale_factor=DSF, viewport={'width': 900, 'height': 400})
        await pg.goto(pathlib.Path(__file__).with_name('neon_sign.html').resolve().as_uri())
        await pg.evaluate('document.fonts.ready')
        # size the sign to the wall's shape: natural size first, then pad it out to the aspect
        nat = await pg.evaluate('(() => { const r = document.getElementById("s").getBoundingClientRect(); return [r.width, r.height]; })()')
        w, h = nat
        if w / h < ASPECT: w = h * ASPECT
        else: h = w / ASPECT
        js = f'(() => {{ const s = document.getElementById("s"); s.style.width = "{w}px"; s.style.height = "{h}px"; ' + \
             (f's.style.setProperty("--r", "{RADIUS}"); ' if RADIUS else '') + \
             'const r = s.getBoundingClientRect(); const bb = document.body.getBoundingClientRect(); return [r.left, r.top, r.width, r.height, bb.width, bb.height]; })()'
        box = await pg.evaluate(js)
        await pg.evaluate('document.fonts.ready')
        body = await pg.query_selector('body')
        await body.screenshot(path=OUT, omit_background=True)
        print(json.dumps({'sign': [v * DSF for v in box[:4]], 'sheet': [box[4] * DSF, box[5] * DSF], 'natural': nat}))
        await b.close()

asyncio.run(main())
