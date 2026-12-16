"""3-second title sequence for The Real House Breaks of Sydney.
usage: python3 intro.py out.mp4 "Barry the Switchboard=../veo/out/confessions-02-switchboard/switchboard_sheet.png" "Grant the Grout=..." ...
Cast cards pop in one after another (the episode's housewives, star first), then the title lands with a sparkle sting."""
import sys, os, math, random, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT = sys.argv[1]
CAST = [a.split('=', 1) for a in sys.argv[2:]]
FD = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'fonts')) + '/'
F = lambda w, s: ImageFont.truetype(FD + f'Archivo-{w}.ttf', s)
W, H, FPS, SEC = 720, 1280, 24, 3.0
N = int(FPS * SEC)
GOLD = (255, 210, 63); NAVY = (14, 22, 96); PINK = (255, 92, 168)
random.seed(7)
SPARK = [(random.uniform(0, W), random.uniform(0, H), random.uniform(0, 6.28), random.uniform(2, 5)) for _ in range(70)]

def card(path, size):
    im = Image.open(path).convert('RGB')
    w, h = im.size
    side = int(w * 0.92)
    top = int(h * 0.5 - side * 0.52)
    im = im.crop(((w - side) // 2, top, (w + side) // 2, top + side)).resize((size, size), Image.LANCZOS)
    mask = Image.new('L', (size, size), 0); ImageDraw.Draw(mask).ellipse((0, 0, size - 1, size - 1), fill=255)
    ring = Image.new('RGBA', (size + 16, size + 16), (0, 0, 0, 0))
    ImageDraw.Draw(ring).ellipse((0, 0, size + 15, size + 15), fill=GOLD)
    ring.paste(im, (8, 8), mask)
    return ring

def ease(t): t = max(0, min(1, t)); return 1 - (1 - t) ** 3
def pop(t):  # overshoot
    t = max(0, min(1, t)); return 1 + 2.2 * (t - 1) ** 3 + 1.2 * (t - 1) ** 2 if t < 1 else 1

n = max(1, len(CAST)); size = 300 if n <= 2 else 230
cards = [card(p, size) for _, p in CAST]
bg = Image.new('RGB', (W, H), NAVY); d = ImageDraw.Draw(bg)
for y in range(H):  # navy to deep magenta glow
    k = y / H; d.line((0, y, W, y), fill=(int(14 + 70 * k), int(22 + 4 * k), int(96 + 20 * k)))
glow = Image.new('L', (W, H), 0); ImageDraw.Draw(glow).ellipse((W / 2 - 420, 300, W / 2 + 420, 1100), fill=120)
bg = Image.composite(Image.new('RGB', (W, H), (110, 40, 140)), bg, glow.filter(ImageFilter.GaussianBlur(120)))

tmp = tempfile.mkdtemp()
for i in range(N):
    t = i / FPS
    fr = bg.copy().convert('RGBA'); d = ImageDraw.Draw(fr)
    for (x, y, ph, r) in SPARK:  # twinkles
        a = (math.sin(t * 6 + ph) + 1) / 2
        rr = r * a
        if rr > 0.6:
            d.line((x - rr * 3, y, x + rr * 3, y), fill=(255, 240, 200, int(220 * a)), width=2)
            d.line((x, y - rr * 3, x, y + rr * 3), fill=(255, 240, 200, int(220 * a)), width=2)
    # cast cards pop in from 0.0 s, 0.25 s apart; row centred around y=520
    gap = 30; total = n * (size + 16) + (n - 1) * gap; x0 = (W - total) / 2
    for k, (cimg, (name, _)) in enumerate(zip(cards, CAST)):
        s = pop((t - k * 0.25) / 0.45)
        if s <= 0.01: continue
        cs = cimg.resize((max(1, int(cimg.width * s)), max(1, int(cimg.height * s))), Image.LANCZOS)
        cx = x0 + k * (size + 16 + gap) + (size + 16) / 2; cy = 800
        fr.alpha_composite(cs, (int(cx - cs.width / 2), int(cy - cs.height / 2)))
        if s > 0.9:
            nf = F(900, 26 if n <= 2 else 22)
            parts = name.upper().split(' THE ')
            d.text((cx, cy + size / 2 + 34), parts[0], font=nf, fill='white', anchor='mm')
            if len(parts) > 1: d.text((cx, cy + size / 2 + 64), 'THE ' + parts[1], font=F(700, 20), fill=GOLD, anchor='mm')
    # title slams in at 0.9 s
    ts = ease((t - 0.9) / 0.35)
    if ts > 0:
        sc = 1.6 - 0.6 * ts; al = int(255 * ts)
        for txt, fsz, y, col in [('THE REAL', 52, 330, 'white'), ('HOUSE BREAKS', 80, 415, GOLD), ('OF SYDNEY', 52, 500, 'white')]:
            while F(900, fsz).getlength(txt) > 640: fsz -= 2
            f = F(900, max(8, int(fsz * sc)))
            lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
            ld.text((W / 2, y), txt, font=f, fill=col if isinstance(col, tuple) else (255, 255, 255), anchor='mm', stroke_width=4, stroke_fill=NAVY)
            a = lay.split()[3].point(lambda v: v * al // 255); lay.putalpha(a); fr.alpha_composite(lay)
    # bottom tag
    if t > 1.5:
        d.text((W / 2, 1150), 'a Get Fixed production', font=F(500, 24), fill=(220, 210, 245), anchor='mm')
    fr.convert('RGB').save(f'{tmp}/f{i:03d}.png')

# sting: sparkly rising arpeggio + shimmer, synthesised (no licensed music)
expr = ("0.22*sin(2*PI*523.25*t)*exp(-6*mod(t,0.12))*between(t,0,0.36)"
        "+0.22*sin(2*PI*659.25*t)*exp(-6*mod(t-0.12,0.12))*between(t,0.12,0.48)"
        "+0.22*sin(2*PI*783.99*t)*exp(-5*(t-0.24))*between(t,0.24,0.9)"
        "+0.18*(sin(2*PI*1046.5*t)+sin(2*PI*1318.5*t)+sin(2*PI*1568*t))*exp(-1.6*(t-0.9))*between(t,0.9,3)"
        "+0.04*sin(2*PI*2093*t)*sin(2*PI*9*t)*exp(-1.2*(t-0.9))*between(t,0.9,3)")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', f'{tmp}/f%03d.png',
                '-f', 'lavfi', '-i', f"aevalsrc='{expr}':s=48000:d={SEC}",
                '-filter_complex', '[1:a]aformat=channel_layouts=stereo,afade=t=out:st=2.6:d=0.4[a]',
                '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p',
                '-r', str(FPS), '-c:a', 'aac', '-ar', '48000', '-t', str(SEC), OUT], check=True)
print('ok', OUT)
