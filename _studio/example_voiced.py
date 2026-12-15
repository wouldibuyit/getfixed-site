import sys, subprocess, os
sys.path.insert(0,'/home/claude/reel')
from engine import *
import week1
V='/home/claude/gf-repo/_studio/voice/out'
def dur(p): return float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",p],capture_output=True,text=True).stdout)
import reel as r1
R1=[(2.4,r1.scene_find,BLUE),(2.0,r1.scene_snap,YEL),(2.8,r1.scene_fixed,BLUE),(1.8,r1.scene_end,NAVY)]
JOBS={'reel1':(R1,'w1-reel1','R','Get Fixed reel 1 - Find it Snap it Get fixed.mp4')}
for k in 'ABCDE':
    sc,name=week1.REELS[k]; JOBS[k]=(sc,'w1-'+k,k,name)
for key in sys.argv[1:]:
    sc,folder,pre,name=JOBS[key]
    paths={i:f'{V}/{folder}/{pre}{i+1}.mp3' for i in range(len(sc)) if os.path.exists(f'{V}/{folder}/{pre}{i+1}.mp3')}
    sc2=fit(sc,{i:dur(p) for i,p in paths.items()})
    os.makedirs('voiced',exist_ok=True)
    print(key,round(render(sc2,'voiced/'+name,voice=paths),1),'s')
