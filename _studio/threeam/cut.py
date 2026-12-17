"""Cut a 3am Sound episode: hook shot, reveal shot, darkened explainer, shared end card.
python3 cut.py ep2  ->  build/ep2/final.mp4"""
import os, sys, subprocess
H = os.path.dirname(os.path.abspath(__file__)); V = os.path.join(H, '..', 'veo', 'out', '3am-sound-02')
# per episode: (A start, A length), (B start, B length), (explainer clip, start)
CUTS = {'ep2': ((1.2, 5.6), (0.6, 4.0), ('a', 5.0)),
        'ep3': ((2.2, 5.0), (1.2, 6.0), ('b', 7.2)),
        'ep4': ((2.0, 5.8), (0.8, 6.2), ('b', 7.0))}
E = '-c:v libx264 -crf 18 -preset veryfast -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -ar 48000 -ac 2'.split()
S = 'scale=1080:1920:flags=lanczos,setsar=1,fps=30'

def ff(*a): subprocess.run(['ffmpeg', '-v', 'error', '-y', *a], check=True)

def cut(ep):
    (a0, al), (b0, bl), (xc, x0) = CUTS[ep]; c = os.path.join(H, 'build', ep); sc = os.path.join(c, 'sc'); os.makedirs(sc, exist_ok=True)
    A = f'{V}/{ep}_clip_a.mp4'; B = f'{V}/{ep}_clip_b.mp4'; X = A if xc == 'a' else B
    ff('-ss', str(a0), '-t', str(al), '-i', A, '-i', f'{c}/tc.png', '-i', f'{c}/hook.png', '-filter_complex',
       f'[0:v]{S}[v];[v][1]overlay=enable=\'lt(t,0.8)\'[a];[a][2]overlay=enable=\'gte(t,0.8)\',format=yuv420p[o];[0:a]afade=in:d=0.1[au]',
       '-map', '[o]', '-map', '[au]', *E, f'{sc}/t1.mp4')
    mid = min(3.0, bl * 0.5)
    ff('-ss', str(b0), '-t', str(bl), '-i', B, '-i', f'{c}/r1.png', '-i', f'{c}/r2.png', '-filter_complex',
       f'[0:v]{S}[v];[v][1]overlay=enable=\'between(t,0.5,{mid})\'[a];[a][2]overlay=enable=\'gt(t,{mid})\',format=yuv420p[o]',
       '-map', '[o]', '-map', '0:a', *E, f'{sc}/t2.mp4')
    ff('-ss', str(x0), '-i', X, '-i', f'{c}/why.png', '-i', f'{c}/leak.png', '-filter_complex',
       f'[0:v]{S},tpad=stop_mode=clone:stop_duration=4,trim=duration=4.4,eq=brightness=-0.12:saturation=0.7,gblur=sigma=5[v];'
       f'[v][1]overlay=enable=\'lt(t,1.7)\'[a];[a][2]overlay=enable=\'gte(t,1.7)\',format=yuv420p[o];[0:a]apad,atrim=duration=4.4,afade=out:st=3.4:d=1[au]',
       '-map', '[o]', '-map', '[au]', '-t', '4.4', *E, f'{sc}/t3.mp4')
    open(f'{c}/list.txt', 'w').write(''.join(f"file 'sc/t{i}.mp4'\n" for i in (1, 2, 3)) + f"file '{H}/build/sc/t4.mp4'\n")
    ff('-f', 'concat', '-safe', '0', '-i', f'{c}/list.txt', '-c', 'copy', f'{c}/final.mp4')

if __name__ == '__main__':
    for ep in sys.argv[1:]: cut(ep); print(ep, 'ok')
