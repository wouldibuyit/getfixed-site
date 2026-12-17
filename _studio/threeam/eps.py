"""Text cards for each 3am Sound episode. python3 eps.py ep2  ->  build/ep2/{tc,hook,r1,r2,why,leak}.png
Same look as ep 1 (overlays.py): timecode top, one big line per beat, the last card is the shared end card."""
import os, sys, base64
from playwright.sync_api import sync_playwright
from overlays import BASE  # reuses ep 1's styles (also re-renders ep 1's cards, harmless)

EPS = {
 'ep2': dict(tc='2:48 AM &nbsp;·&nbsp; NORTH BONDI', hook='Who’s there?',
             r1='Nobody’s<br>walking.', r2='Your house is<br><span class="y">cooling off.</span>',
             why='After a hot day, the<br>boards shrink as the night<br>cools and rub on the nails.',
             leak='A loud new creak or<br>a bouncy spot? Get the<br>floor <span class="y">checked.</span>'),
 'ep3': dict(tc='1:52 AM &nbsp;·&nbsp; BONDI JUNCTION', hook='What’s<br>tapping?',
             r1='It’s your<br>roof.', r2='Cooling off after<br>a <span class="y">scorcher.</span>',
             why='Metal roofs bake in the<br>summer sun, then shrink<br>at night and tick.',
             leak='Loud bangs or a loose<br>sheet? Sort it before<br>the next <span class="y">storm.</span>'),
 'ep4': dict(tc='4:06 AM &nbsp;·&nbsp; BONDI', hook='Did the drain<br>just breathe?',
             r1='It’s not<br>haunted.', r2='It’s <span class="y">gasping<br>for air.</span>',
             why='A blockage or a blocked<br>vent makes the pipe<br>suck air through the water.',
             leak='Gurgling and slow<br>to drain? A blockage<br>is <span class="y">building.</span>'),
}

def card(body): return f'<!doctype html><html><head>{BASE}</head><body>{body}</body></html>'

def build(ep):
    e = EPS[ep]; out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'build', ep); os.makedirs(out, exist_ok=True)
    tc = f'<div class="c tc sh" style="left:0;right:0;white-space:nowrap;letter-spacing:.22em"><b>●</b>&nbsp; {e["tc"]}</div>'
    cards = {'tc': tc, 'hook': tc + f'<div class="c big sh" style="top:1120px">{e["hook"]}</div>',
             'r1': f'<div class="c big sh" style="top:420px">{e["r1"]}</div>',
             'r2': f'<div class="c big sh" style="top:420px">{e["r2"]}</div>',
             'why': f'<div class="c mid sh" style="top:560px">{e["why"]}</div>',
             'leak': f'<div class="c mid sh" style="top:560px">{e["why"]}</div><div class="c mid sh" style="top:880px;opacity:.92">{e["leak"]}</div>'}
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1080, 'height': 1920})
        for k, v in cards.items():
            pg.set_content(card(v)); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(150)
            pg.screenshot(path=f'{out}/{k}.png', omit_background=True)
        b.close()

if __name__ == '__main__':
    for ep in sys.argv[1:]: build(ep)
    print('ok')
