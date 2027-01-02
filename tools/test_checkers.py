#!/usr/bin/env python3
"""Proves that the checkers still catch faults: small made-up examples, one good and one bad for each. Runs in seconds, needs no project data."""
import sys,json,math,subprocess,tempfile
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parents[1];K=R/'.claude/skills'
for k in('quality-control','hands','cinematography','sound','scriptwriting','characters'):sys.path.insert(0,str(K/f'hiddentimes-{k}'/'scripts'))
import check_body as B,check_face as F,check_objects as O,check_video as V,check_cuts as C,check_sound as S,check_fingers as H,script_stats as T,check_dialogue as DL,grip as G,shot_plan as SP,scene_map as SM,approved as AP
from scipy.spatial.transform import Rotation as Ro
n=0;fail=0
def t(name,ok):
    global n,fail;n+=1;fail+=not ok;print('ok  ' if ok else 'FAIL',name)
# a small stick person: z up, faces -y
J=['Hips','Spine2','Head'];par=[-1,0,1];pos=[(0,0,1.),(0,0,1.3),(0,0,1.6)]
def j(a,p,x):J.append(a);par.append(J.index(p));pos.append(x)
for s,q in(('Left',1),('Right',-1)):
    j(s+'Arm','Spine2',(.18*q,0,1.45));j(s+'ForeArm',s+'Arm',(.20*q,0,1.17));j(s+'Hand',s+'ForeArm',(.12*q,-.2,1.05))
    for i,f in enumerate(('Index','Middle','Ring','Pinky')):
        for k in(1,2,3):j(f'{s}Hand{f}{k}',s+'Hand' if k==1 else f'{s}Hand{f}{k-1}',(.12*q-(.05+.03*k)*q,-.24-.006*k*k,1.05+.025-.017*i))
    j(s+'HandThumb3',s+'Hand',(.09*q,-.23,1.10));j(s+'ToeBase','Hips',(.1*q,-.1,.02))
M=np.tile(np.eye(4),(len(J),1,1));M[:,:3,3]=pos;tail=M[:,:3,3]+[0,-.02,-.012];rig=dict(n=np.array(J),par=np.array(par),M=M,tail=tail);N=120;f=np.arange(N);I={k:i for i,k in enumerate(J)}
rot=lambda ax,a:Ro.from_rotvec(np.outer(a,ax)).as_matrix()
def act():
    L=np.tile(np.eye(3),(N,len(J),1,1));L[:,I['Spine2']]=rot([1,0,0],-.06*np.sin(f/9));L[:,I['Head']]=rot([0,0,1],.12*np.sin(f/11));return dict(L=L,r=np.tile(np.array(pos[0],float),(N,1))+np.c_[.01*np.sin(f/20),0*f,0*f])
has=lambda r,k:any(k in x['check'] and x['level']=='FAULT' for x in r['findings'])
g=B.check(rig,act());t('body: calm person has no fault',g['verdict']!='FAULT')
d=act();d['L'][40:90]=d['L'][40];d['r'][40:90]=d['r'][40];t('body: frozen stretch found',has(B.check(rig,d),'frozen'))
d=act();d['r'][60:]+=[.4,0,0];t('body: teleport found',has(B.check(rig,d),'sudden'))
d=act();d['L'][:,I['LeftHand']]=rot([-.08,-.2,-.12]/np.linalg.norm([.08,.2,.12]),np.full(N,2.6));t('body: flipped wrist found',has(B.check(rig,d),'wrist'))
d=act();d['L'][:,I['Spine2']]=rot([0,1,0],np.full(N,.5));t('body: sideways lean found',has(B.check(rig,d),'lean'))
sc=dict(contacts=dict(x=dict(Left=[[5,100]])));d=act();d['r'][:,0]+=f*.002;t('body: sliding foot found',has(B.check(rig,d,sc,'x',1.),'foot'));t('body: feet not judged without a scale',not has(B.check(rig,d,sc,'x'),'foot'))
ok=H.check(rig,act())[0];t('fingers: thumbs on top pass',not any('underneath' in x[1] for x in ok))
d=act()
for s in('Left','Right'):d['L'][:,I[s+'Hand']]=rot([0,1,0],np.full(N,np.pi))
t('fingers: thumbs underneath found',any('underneath' in x[1] for x in H.check(rig,d)[0]))
d=act()
for s in('Left','Right'):
    for q in H.Q:
        for k in(1,2,3):d['L'][:,I[f'{s}Hand{q}{k}']]=rot([0,0,1],np.full(N,1.2))
t('fingers: claw found',any(x[0]=='FAULT' for x in H.check(rig,d)[0]))
nm=['eyeBlinkLeft','browUp','cheek','mouthL','mouthR'];g=np.arange(240);v=np.array([(g%80<4)*1.]+[.2+.12*np.sin(g/(4+i)) for i in range(4)]);t('face: living face passes',not F.check(nm,v)[0]);w=v.copy();w[1:,60:150]=w[1:,60:61];t('face: frozen face found',any(x[0]=='FAULT' for x in F.check(nm,w)[0]))
p=np.zeros((200,3));p[50:]=[.2,0,0];q=p.copy();q[50:70]=np.linspace(0,1,20)[:,None]*[.2,0,0];t('objects: carried cup passes',not O.check(dict(c=q),dict(c=[(50,71)])));t('objects: move one frame after the allowed end found',bool(O.check(dict(c=q),dict(c=[(50,68)])))) ;t('objects: cup that moves alone found',bool(O.check(dict(c=q),dict(c=[]))));t('objects: missing cup found',bool(O.check({},dict(c=[]))));t('objects: jump found',bool(O.check(dict(c=p),dict(c=[(50,71)]))))
s0=[('a',0,48,(2,0,1.5),(2,0,1.5),(0,0,1),(0,0,1),35),('b',48,120,(1,1.5,1.5),(1,1.5,1.5),(0,0,1),(0,0,1),25)];t('cuts: good plan passes',not C.check(s0,120)[0]);s1=[s0[0],('b',50,120)+s0[1][3:]];t('cuts: gap found',any(x[0]=='FAULT' for x in C.check(s1,120)[0]));t('cuts: crossed line found',any('line' in x[1] for x in C.check([s0[0],s0[1],('c',120,170,(-2,-3,1.5),(-2,-3,1.5),(0,0,1),(0,0,1),30)],170,(-1,0,3,0.1))[0]))
sr=48000;x=np.random.default_rng(1).normal(size=sr*4)*.001
for a in(1.,2.5):i=int(a*sr);x[i:i+2400]+=np.random.default_rng(2).normal(size=2400)*np.exp(-np.arange(2400)/400)*.15
ev=lambda o:[dict(sound='knock',frame=int(a*24),time=a+o) for a in(1.,2.5)];r,m=S.check(x,sr,ev(0));t('sound: hits on their frame pass',not r and m['clear']==2);t('sound: hits 3 frames late found',len(S.check(x,sr,ev(-3/24))[0])==2)
t('sound: hit in the last frames does not stop the check',S.check(x,sr,[dict(sound='knock',frame=93,time=3.9)])[1]['hits']==1)
z=T.read('## 1. A\n*He stops. He looks.*\n**WILL (quiet):** There is always tea.\n');t('script: words and actions counted',z[0]['words']['WILL']==4 and z[0]['actions']==2)
with tempfile.TemporaryDirectory() as d:
    mk=lambda o,vf:subprocess.run(['ffmpeg','-y','-v','error','-f','lavfi','-i','testsrc2=s=320x180:r=24:d=4','-vf',vf,'-pix_fmt','yuv420p',f'{d}/{o}.mp4'],check=True);mk('good','null');mk('black',"drawbox=enable='between(n,40,55)':color=black:t=fill");mk('hold',"tpad=stop_mode=clone:stop_duration=2");mk('flash',"drawbox=enable='eq(n,48)':color=white:t=fill")
    fl=lambda o:[m for l,m in V.check(f'{d}/{o}.mp4')[0] if l=='FAULT'];t('video: good clip passes',not fl('good'));t('video: black found',any('black' in m for m in fl('black')));t('video: frozen picture found',any('still' in m for m in fl('hold')));t('video: flash found',any('flash' in m for m in fl('flash')))
q=np.array([(np.isin(g,s)|np.isin(g-1,s))*1. for s in([20,58,81,140,163,215],[20,58,96,134,172,210])]);w1,w2=np.vstack([q[:1],v[1:]]),np.vstack([q[1:],v[1:]]);t('face: uneven blinks pass',not F.check(nm,w1)[0]);t('face: clockwork blinks found',any('clock' in x[1] for x in F.check(nm,w2)[0]))
dn=['jawOpen','browUp','cheek','smile'];e=np.abs(np.sin(np.arange(40)/3.));al=np.array([.2+.1*np.sin(g/(3+i)) for i in range(4)]);al[0]=0;sp=al.copy();sp[0,100:140]=e*.6;hd=al*0+.2;hd[0]=0;sc_=dict(lines=dict(a1=100));lp=dict(a1=dict(env=e));wh=dict(a='ann',b='bob')
z_=lambda x,y:DL.check(sc_,lp,dict(ann=(dn,x),bob=(dn,y)),wh)[0];t('talk: right mouth, living listener pass',not z_(sp,al));t('talk: wrong mouth found',any("mouth is talking" in x[1] for x in z_(al,sp)));t('talk: frozen listener found',any('frozen' in x[1] for x in z_(sp,hd)))
FR=20;rot=np.tile(np.eye(3),(FR,1,1));wr=np.tile([.06,0,.05],(FR,1));Lf=np.tile(np.eye(3),(FR,15,1,1));shp=dict(radius=.04,height=.09,handle=[.08,.03,.07,.006]);pt=np.tile([0,.052,.05],(FR,20,1));t('grip: fingers on the wall pass',not G.judge(rot,wr,Lf,pt,shp)[0]);t('grip: finger in the cup found',any('goes into' in x[1] for x in G.judge(rot,wr,Lf,pt*[1,.7,1],shp)[0]));t('grip: finger in the handle found',any('goes into' in x[1] for x in G.judge(rot,wr,Lf,np.tile([.08,.002,.05],(FR,20,1)),shp)[0]));t('grip: sliding hand found',any('slides' in x[1] for x in G.judge(rot,wr+np.linspace(0,.03,FR)[:,None]*[0,0,1],Lf,pt,shp)[0]))
full=dict(name='a',size='close',angle='eye level',lens=35,camera='still',seconds=2.,who='Ann',action='looks up',line='You came back.',feels='relief',hides='fear',new='she knew');t('plan: complete shot passes',not SP.check([full],[s0[0]]));t('plan: empty field found',any('feels' in x[1] for x in SP.check([dict(full,feels='')])));t('plan: line too long found',any('cannot be spoken' in x[1] for x in SP.check([dict(full,line='one two three four five six seven eight nine')])));t('plan: disagreement with the film found',any('film has' in x[1] for x in SP.check([dict(full,seconds=4)],[s0[0]])))
pe=dict(Ann=(np.tile([0,0,1.],(120,1)),None));fl=('floor',-3,-3,0,3,3,0);t('map: camera on a person passes',not SM.check(s0,pe,fl,[('table',-.5,-.5,0,.5,.5,.7)])[0]);t('map: camera in a cupboard found',any('inside cupboard' in x[1] for x in SM.check(s0,pe,fl,[('cupboard',1.8,-.3,0,2.2,.3,2)])[0]));t('map: camera that misses everybody found',any('no face' in x[1] for x in SM.check([('a',0,120,(2,0,1.5),(2,0,1.5),(3,0,1),(3,0,1),35)],pe,fl)[0]))
with tempfile.TemporaryDirectory() as d:
    p_=Path(d)/'a.txt';p_.write_text('one');L_={};AP.add(L_,'a',d,['a.txt'],'approved','2026-12-31','yes');t('originals: untouched file passes',not AP.check(L_,d)[0]);p_.write_text('two');t('originals: changed file found',bool(AP.check(L_,d)[0]));t('originals: unknown name found',bool(AP.check(L_,d,['b'])[0]))
    def stops(f):
        try:f()
        except SystemExit:return True
    t('originals: overwritten original refused',stops(lambda:AP.add(L_,'a',d,['a.txt'],'current','2027-01-01','')));p_.write_text('one');(Path(d)/'a2.txt').write_text('two');AP.add(L_,'a',d,['a2.txt'],'current','2027-01-01','');t('originals: both versions stay intact',len(L_['a'])==2 and not AP.check(L_,d)[0])
t('plan: empty list found',bool(SP.check([])));t('plan: seconds and lens must be numbers',all(SP.check([dict(full,**x)]) for x in(dict(seconds='two'),dict(seconds=0),dict(seconds=-2),dict(seconds=float('nan')),dict(lens='wide'))))
t('map: straight-down camera sees the person',SM.sees(np.array([0,0,3.]),np.array([0,0,1.]),35,1.78,np.array([0,0,1.6])));t('grip: wrong hand refused',stops(lambda:G.place('mug','will-round-body',None,None,None,None,hand='Left')))
t('grip: unknown name found',subprocess.run([sys.executable,G.__file__,'check','mug','typo','x','y','z','--frames','0-1'],capture_output=True).returncode==1)
with tempfile.TemporaryDirectory() as q:
    q=Path(q);s=q/'shared';c=s/'blender-film/asset-first/scripts/short';c.mkdir(parents=True);w=q/'code';w.mkdir();(s/'script.md').write_text('He said: the grey cat sleeps on my boat.')
    (c/'caps_full.json').write_text(json.dumps(dict(cap=[[0,1,'A green door opens twice.']])));x=w/'a.py';x.write_text("T={'a':'cat sleeps on my','b':\"a green door\",'c':'open file now'}\n")
    leak=lambda *z:subprocess.run([sys.executable,str(R/'tools/check_dialogue_leak.py'),str(w),'--shared',*map(str,z)],capture_output=True,text=True)
    r=leak(s);t('leak: two private lines found, words not printed',r.returncode==1 and '2 private lines' in r.stdout and 'cat' not in r.stdout)
    r=leak(s,'--fix');t('leak: fix keeps other text and working code',r.returncode==0 and eval(x.read_text()[2:])==dict(a='[line]',b='[line]',c='open file now'))
    (s/'script.md').write_text('He said: the grey cat sleeps on my boat.\n\n"Go away."\n');hide=dict(multiline='x="""the grey\\ncat sleeps"""',escaped=r'x="the gr\x65y cat"',joined='x=("the grey "\n "cat sleeps")',short='x="Go away."',longer='x="Mara: a green door opens twice, later"',accent='é="é";x="the grey cat"')
    def one(src,*z,ext='py'):
        for o in w.iterdir():o.unlink()
        (w/f'b.{ext}').write_text(src);return leak(s,*z).returncode
    t('leak: hidden forms found and fixed',all(one(v)==1 and one(v,'--fix')==0 and '[line]' in (w/'b.py').read_text() and not compile((w/'b.py').read_text(),'b','exec') is None for v in hide.values()))
    t('leak: escaped json found',one(r'{"a":"the gr\u0065y cat"}',ext='json')==1)
    t('leak: f-string and comment reported, not called clean',one('x=f"the grey cat {1}"','--fix')==1 and one('# a green door opens twice','--fix')==1)
    t('leak: short names in code are left alone',one('x="away";y="go"')==0)
    t('leak: broken script and missing folder stop it',one('x=(')==2 and subprocess.run([sys.executable,str(R/'tools/check_dialogue_leak.py'),str(q/'none'),'--shared',str(s)],capture_output=True).returncode==2)
    t('leak: stops when the script is missing',leak(q/'none').returncode==2)
print(f'{n-fail} of {n} passed');sys.exit(bool(fail))
