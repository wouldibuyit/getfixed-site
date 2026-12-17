"""End card for The Real House Breaks of Sydney, in Get Fixed branding (real site wordmark: Archivo expanded 900,
"GET" white + "FIXED" yellow, brand blue). Rendered with Playwright so the type matches the website.
usage (from assemble.py): render(out_png, next_name, next_img=None). next_img = the next character's sheet; if it
doesn't exist yet, a mystery silhouette is shown (good for teasing a new housewife)."""
import os, base64, html
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, '..', 'fonts', 'Archivo-wdth.woff2')
DRIP = os.path.join(HERE, '..', 'veo', 'out', 'veo-test-1', 'drip_sheet.png')
BRAND = os.path.join(HERE, '..', 'brand', 'getfixed-logo.png')  # official logo (Jayden, 17 Dec 2026): stacked GET / FIXED. with a drop

def b64(p): return base64.b64encode(open(p, 'rb').read()).decode()

LOGO = os.path.join(HERE, 'neon-logo.png')  # made by: python3 intro.py --still neon-logo.png

def render(out_png, next_name, next_img=None):
    # Kept simple on Jayden's feedback (17 Dec 2026): one tease line, then the brand. Three things, nothing else.
    page = f'''<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:A;src:url(data:font/woff2;base64,{b64(FONT)});font-weight:100 900;font-stretch:62% 125%}}
@font-face{{font-family:Yt;src:url(data:font/woff2;base64,{b64(os.path.join(HERE,'..','fonts','Yellowtail.woff2'))})}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:720px;height:1280px;overflow:hidden;font-family:A;color:#fff;
 background:radial-gradient(ellipse 80% 55% at 50% 52%,#2f45e6 0%,#1F2FC9 45%,#0E1660 100%)}}
.c{{position:absolute;left:0;right:0;text-align:center}}
.nx{{top:250px;font:64px/1 Yt;color:#ffd1ec;text-shadow:0 0 6px #fff,0 0 18px #ff3ea5,0 0 40px #ff3ea5}}
.q{{top:470px;font-weight:800;font-size:46px}}
.logo{{position:absolute;top:548px;left:50%;width:440px;margin-left:-220px;height:187px;
 background:url(data:image/png;base64,{b64(BRAND)}) center/contain no-repeat}}
.url{{position:absolute;top:780px;left:50%;transform:translateX(-50%);background:#fff;color:#0E1660;font-weight:900;
 font-stretch:112%;font-size:34px;padding:14px 34px;border-radius:999px;box-shadow:0 0 0 4px #FFD23F}}
</style></head><body>
<div class="c nx">Next time: {html.escape(next_name.split(' the ')[0])}…</div>
<div class="c q">Need it fixed?</div>
<div class="logo"></div>
<div class="url">getfixed.com.au</div>
</body></html>'''
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={'width': 720, 'height': 1280})
        pg.set_content(page); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(300)
        pg.screenshot(path=out_png); b.close()

if __name__ == '__main__':
    import sys
    render(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
