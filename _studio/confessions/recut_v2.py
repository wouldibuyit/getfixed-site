import json,subprocess,os,sys
R='/home/claude/gf-repo'; O=R+'/_studio/veo/out'
def ts(v):
    v=str(v); p=v.split(':'); return float(p[0])*60+float(p[1]) if len(p)>1 else float(p[0])
def dur(f): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout)
NAME={'tina':'TINA THE TERMITE','carol':'CAROL THE AIRCON','frank':'FRANK THE FRIDGE','barry':'BARRY THE SWITCHBOARD','sharon':'SHARON THE SMOKE ALARM','pete':'PETE THE POSSUM','gloria':'GLORIA THE GUTTER'}
EPS=[('05-tina',['tina','carol','tina'],'The termite is hosting dinner. In your wall.'),
     ('06-carol',['carol','frank','carol'],'Carol held it together for 9 summers. Until tonight.'),
     ('07-frank',['frank','barry','frank'],"This is what your house says when everything's on."),
     ('08-sharon',['sharon','pete','sharon'],"It's 3am. Sharon has something to say. To everyone."),
     ('09-pete',['pete','tina','pete'],"That noise in your roof? He has a name. And a robe."),
     ('10-gloria',['gloria','sharon','gloria'],"Six years without a clean. Tonight, she gets revenge.")]
only=sys.argv[1:] 
for slug,sp,hook in EPS:
    if only and slug not in only: continue
    d=f'{O}/hb-{slug}'; cuts=[]
    for i,c in enumerate('abc'):
        w=json.load(open(f'{d}/clip_{c}_words.json')); L=dur(f'{d}/clip_{c}.mp4')
        a=max(0,ts(w[0]['start'])-0.2); b=min(L-0.05,ts(w[-1]['end'])+0.45)
        lab='' if i==0 or sp[i]==sp[0] else '@'+NAME[sp[i]]
        cuts.append(f'clip_{c}={a:.2f}-{b:.2f}{lab}')
    out=f'/home/claude/recut/{slug}.mp4'
    wd=f'/home/claude/recut/w-{slug}'; os.makedirs(wd,exist_ok=True)
    env=dict(os.environ,HOOK=hook,END_S='2.2')
    env.pop('OPEN',None)
    subprocess.run(['python3',R+'/_studio/confessions/assemble.py',f'hb-{slug}',NAME[sp[0]],'next',out,*cuts],cwd=wd,env=env,check=True)
    print(slug,'%.2f s'%dur(out),cuts)
