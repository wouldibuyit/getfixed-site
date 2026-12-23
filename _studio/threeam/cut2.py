"""Cut a season-2 episode: hook (loudest 3.5 s of the horror clip, hook text from frame 1) -> diva scene -> confessional
(spoken lines as captions, from the transcripts) -> the real fix -> 'Follow for episode N+1'.
python3 cut2.py 5 6 ...  ->  build/s2/epN.mp4"""
import os, sys, json, re, subprocess, base64
import numpy as np
from playwright.sync_api import sync_playwright
from season2 import EPS

H = os.path.dirname(os.path.abspath(__file__))
V = os.path.join(H, '..', 'veo', 'out')
FONT = base64.b64encode(open(os.path.join(H, '..', 'fonts', 'Archivo-wdth.woff2'), 'rb').read()).decode()
E = '-c:v libx264 -crf 18 -preset veryfast -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -ar 48000 -ac 2'.split()
S = 'scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,fps=30'
NAMES = {5: 'TERMITE TINA', 6: 'AIRCON CAROL', 7: 'FRANK THE FRIDGE', 8: 'SMOKEY SHARON', 9: 'POSSUM PETE', 10: 'GUTTER GLORIA'}
CSS = f'''<style>@font-face{{font-family:A;src:url(data:font/woff2;base64,{FONT});font-weight:100 900;font-stretch:62% 125%}}
*{{margin:0;padding:0}} body{{width:1080px;height:1920px;overflow:hidden;font-family:A;color:#fff;background:transparent}}
.c{{position:absolute;left:70px;right:70px;text-align:center}} .sh{{text-shadow:0 2px 24px rgba(0,0,0,.9),0 0 3px rgba(0,0,0,.8)}}
.tc{{top:300px;font-weight:600;font-stretch:112%;font-size:40px;letter-spacing:.3em;opacity:.9;left:0;right:0;white-space:nowrap}} .tc b{{color:#ff3b30;font-weight:900}}
.big{{font-weight:900;font-size:112px;line-height:1.02;letter-spacing:-.01em}} .mid{{font-weight:800;font-size:74px;line-height:1.12}}
.y{{color:#FFD23F}} .cap{{top:1330px;font-weight:900;font-size:68px;line-height:1.1}}
.cap span{{background:rgba(0,0,0,.55);padding:6px 18px;border-radius:16px;box-decoration-break:clone;-webkit-box-decoration-break:clone}}
.tag{{top:220px;left:0;right:0}} .tag span{{background:#FFD23F;color:#0E1660;font-weight:900;font-stretch:112%;font-size:40px;letter-spacing:.12em;padding:10px 26px;border-radius:999px}}
</style>'''


def ff(*a): subprocess.run(['ffmpeg', '-v', 'error', '-y', *a], check=True)


def dur(p):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p],
                                capture_output=True, text=True).stdout)


def loudest(p, win=3.5):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', '8000', '-f', 's16le', '-'], capture_output=True).stdout
    a = np.frombuffer(raw, np.int16).astype(np.float32)
    if len(a) < 8000 * win: return 0.0
    e = np.convolve(a * a, np.ones(int(800)), 'valid')[::800]  # energy per 0.1 s
    w = int(win * 10); s = np.convolve(e, np.ones(w), 'valid')
    return max(0.0, min(np.argmax(s) / 10, dur(p) - win))


def secs(t):
    if isinstance(t, (int, float)): return float(t)
    m = re.match(r'(\d+):(\d+(?:\.\d+)?)', str(t)); return int(m[1]) * 60 + float(m[2]) if m else float(t)


def words(p):
    try:
        w = json.load(open(p))
        return [(secs(x['start']), secs(x['end']), x['text']) for x in w if x.get('text')]
    except Exception:
        return []


def render(pages, out):
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1080, 'height': 1920})
        for name, (body, bg) in pages.items():
            pg.set_content(f'<!doctype html><html><head>{CSS}</head><body style="{bg}">{body}</body></html>')
            pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(120)
            pg.screenshot(path=f'{out}/{name}.png', omit_background=not bg)
        b.close()


def caption_track(clip, phrases, t0, t1, tag, out, key):
    """overlay every phrase that falls in [t0, t1] at its time; returns (inputs, filter, label)"""
    pages = {f'{key}_tag': (f'<div class="c tag"><span>{tag}</span></div>', '')} if tag else {}
    keep = [(s, e, t) for s, e, t in phrases if e > t0 and s < t1]
    for i, (s, e, t) in enumerate(keep):
        pages[f'{key}_{i}'] = (f'<div class="c cap sh"><span>{t}</span></div>', '')
    render(pages, out)
    ins, f, last = [], f'[0:v]{S}[v0]', 'v0'
    imgs = ([f'{out}/{key}_tag.png'] if tag else []) + [f'{out}/{key}_{i}.png' for i in range(len(keep))]
    for k, img in enumerate(imgs):
        ins += ['-i', img]
        if tag and k == 0: en = 'gte(t,0)'
        else:
            s, e, _ = keep[k - (1 if tag else 0)]; nxt = keep[k - (1 if tag else 0) + 1][0] if k - (1 if tag else 0) + 1 < len(keep) else e + 0.3
            en = f"between(t,{max(0, s - t0):.2f},{max(0, min(nxt, e + 0.3) - t0):.2f})"
        f += f";[{last}][{k + 1}]overlay=enable='{en}'[v{k + 1}]"; last = f'v{k + 1}'
    return ins, f, last


def cut(n):
    e = EPS[n]; d = os.path.join(V, f'3am-sound-{n:02d}'); out = os.path.join(H, 'build', 's2', f'ep{n}'); os.makedirs(out, exist_ok=True)
    A, B, C = (f'{d}/ep{n}_clip_{c}.mp4' for c in 'abc')
    render({'hook': (f'<div class="c tc sh"><b>●</b>&nbsp; {e["tc"]}</div><div class="c big sh" style="top:1120px">{e["hook"]}</div>', ''),
            'fix': (f'<div class="c" style="top:600px;font-weight:700;font-stretch:112%;font-size:42px;letter-spacing:.2em;opacity:.85">THE REAL FIX</div>'
                    f'<div class="c mid sh" style="top:700px">{e["fix"]}</div>', ''),
            'end': (f'<div class="c" style="top:650px;font-weight:800;font-size:68px;line-height:1.1">'
                    f'{"Follow for episode " + str(n + 1) if n < 10 else "Follow for season 2"}</div>'
                    f'<div class="c" style="top:770px;font-weight:900;font-stretch:125%;font-style:italic;letter-spacing:-.03em;font-size:118px;line-height:1;left:0;right:0;white-space:nowrap">GET <span class="y">FIXED</span>'
                    f'<svg width="34" height="44" viewBox="0 0 20 26" style="margin-left:6px"><path d="M10 0 C10 0 20 12 20 17 A10 9 0 0 1 0 17 C0 12 10 0 10 0Z" fill="#FFD23F"/></svg></div>'
                    f'<div class="c" style="top:960px;font-weight:700;font-stretch:112%;font-size:44px;letter-spacing:.08em">The 3am Sound</div>',
                    'background:radial-gradient(ellipse 85% 55% at 50% 48%,#2f45e6 0%,#1F2FC9 45%,#0E1660 100%)')}, out)
    sc = os.path.join(out, 'sc'); os.makedirs(sc, exist_ok=True)
    # 1. hook: loudest 3.5 s, hook text from the first frame
    a0 = loudest(A)
    ff('-ss', f'{a0:.2f}', '-t', '3.5', '-i', A, '-i', f'{out}/hook.png', '-filter_complex',
       f'[0:v]{S}[v];[v][1]overlay,format=yuv420p[o];[0:a]afade=in:d=0.05,afade=out:st=3.3:d=0.2[au]', '-map', '[o]', '-map', '[au]', *E, f'{sc}/s1.mp4')
    # 2 and 3: the spoken scenes, trimmed to the speech
    for i, (clip, tag) in enumerate(((B, ''), (C, NAMES[n])), 2):
        ph = words(clip[:-4] + '_words.json'); L = dur(clip)
        t0 = max(0.0, ph[0][0] - 0.35) if ph else 0.0
        t1 = min(L, ph[-1][1] + 0.5) if ph else L
        ins, f, last = caption_track(clip, ph, t0, t1, tag, out, f'cap{i}')
        ff('-ss', f'{t0:.2f}', '-t', f'{t1 - t0:.2f}', '-i', clip, *ins, '-filter_complex',
           f + f';[{last}]format=yuv420p[o];[0:a]afade=in:d=0.05,afade=out:st={max(0, t1 - t0 - 0.15):.2f}:d=0.15[au]',
           '-map', '[o]', '-map', '[au]', *E, f'{sc}/s{i}.mp4')
    # 4. the real fix over the last frame of the confessional, darkened and blurred
    ff('-sseof', '-0.1', '-i', f'{sc}/s3.mp4', '-frames:v', '1', f'{sc}/last.png')
    ff('-framerate', '30', '-i', f'{sc}/last.png', '-i', f'{out}/fix.png', '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', '-filter_complex',
       '[0:v]format=yuv420p,loop=-1:1,trim=duration=2.6,eq=brightness=-0.18:saturation=0.6,gblur=sigma=9[v];[v][1]overlay,format=yuv420p[o]',
       '-map', '[o]', '-map', '2:a', '-t', '2.6', *E, f'{sc}/s4.mp4')
    # 5. end card
    ff('-framerate', '30', '-i', f'{out}/end.png', '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', '-filter_complex',
       '[0:v]format=yuv420p,loop=-1:1,trim=duration=1.8,fade=in:d=0.2[o]', '-map', '[o]', '-map', '1:a', '-t', '1.8', *E, f'{sc}/s5.mp4')
    open(f'{out}/list.txt', 'w').write(''.join(f"file 'sc/s{i}.mp4'\n" for i in range(1, 6)))
    tmp = f'{out}/final.tmp.mp4'
    ff('-f', 'concat', '-safe', '0', '-i', f'{out}/list.txt', '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', tmp)
    final = os.path.join(H, 'build', 's2', f'The 3am Sound ep{n}.mp4'); os.replace(tmp, final)
    return final, dur(final)


if __name__ == '__main__':
    for a in sys.argv[1:]:
        print(cut(int(a)))
