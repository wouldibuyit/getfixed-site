# Re-cut eps 1 and 2 (27 Dec 2026) into the new format: hook caption, no opener, new end card; Barry zoomed so no sparks show
import json,subprocess,os
R='/home/claude/gf-repo'; O=R+'/_studio/veo/out'
def ts(v):
    v=str(v); p=v.split(':'); return float(p[0])*60+float(p[1]) if len(p)>1 else float(p[0])
def dur(f): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout)
EPS=[('01-grout','confessions-01-grout','GRANT THE GROUT',[('a',''),('b','')],"Scrubbed your shower and it came back? Meet Grant."),
     ('02-barry','confessions-02-switchboard-v2','BARRY THE SWITCHBOARD',[('a2z',''),('c','@GRANT THE GROUT'),('dz','')],"Barry gave the house one warning. Nobody listened.")]
for slug,req,name,clips,hook in EPS:
    d=f'{O}/{req}'; cuts=[]
    for c,lab in clips:
        w=json.load(open(f'{d}/clip_{c}_words.json')); L=dur(f'{d}/clip_{c}.mp4')
        a=max(0,ts(w[0]['start'])-0.2); b=min(L-0.05,ts(w[-1]['end'])+0.45)
        cuts.append(f'clip_{c}={a:.2f}-{b:.2f}{lab}')
    out=f'{R}/_studio/confessions/episodes/new-cast-v2/{slug}.mp4'
    wd=f'/home/claude/recut/w-{slug}'; os.makedirs(wd,exist_ok=True)
    env=dict(os.environ,HOOK=hook,END_S='2.2'); env.pop('OPEN',None); env.pop('INTRO',None)
    subprocess.run(['python3',R+'/_studio/confessions/assemble.py',req,name,'next',out,*cuts],cwd=wd,env=env,check=True)
    print(slug,'%.2f s'%dur(out),cuts)
