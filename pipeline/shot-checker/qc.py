"""Shot inspector: rejects a take whose world breaks its own rules, before it reaches the edit.
python qc.py shot.json [report.json]      exit code 1 = rejected
shot.json: video, start, end (frames), objects {name: {box:[x0,y0,x1,y1] in 0..1, may_move:[f0,f1]?, live:true?}}, person, moves, speaks {t0,t1,wav}?, smile_ok?, room {cam, solids}?
A thing is compared with itself: its look at the start (or `ref` frame) against every later frame in which nobody stands in front of it."""
import sys,json,os,cv2,numpy as np
os.environ.setdefault('GLOG_minloglevel','3')
import mediapipe as mp
from mediapipe.tasks import python as mt
from mediapipe.tasks.python import vision as V
M=os.environ.get('QC_MODELS','/root/m/');B=lambda n:mt.BaseOptions(model_asset_path=M+n)
def frames(p,a,b):
    c=cv2.VideoCapture(p);i=0;o=[]
    while True:
        ok,f=c.read()
        if not ok or i>=b: break
        if i>=a: o.append(cv2.resize(f,(1280,720),interpolation=cv2.INTER_AREA) if f.shape[1]!=1280 else f)
        i+=1
    return o
def edges(g):
    g=cv2.GaussianBlur(g.astype(np.float32),(0,0),1.2);x=cv2.Sobel(g,5,1,0);y=cv2.Sobel(g,5,0,1);return np.dstack([x,y])
def ncc(a,b,w):
    w=w[...,None];n=(a*b*w).sum();return float(n/np.sqrt(max((a*a*w).sum()*(b*b*w).sum(),1e-6)))
def people(F,pose):
    s=V.ImageSegmenter.create_from_options(V.ImageSegmenterOptions(base_options=B('selfie_multiclass_256x256.tflite'),output_category_mask=True,running_mode=V.RunningMode.IMAGE));o=[]
    H,W=F[0].shape[:2]
    for f,P in zip(F,pose):
        m=np.zeros((H,W),np.uint8)
        for q in P:
            x=q[:,0]*W;y=q[:,1]*H;h=max(y.max()-y.min(),60);x0,x1=int(max(0,x.min()-.28*h)),int(min(W,x.max()+.28*h));y0,y1=int(max(0,y.min()-.22*h)),int(min(H,y.max()+.12*h))
            if x1-x0<20 or y1-y0<20: continue
            c=cv2.cvtColor(f[y0:y1,x0:x1],4);r=s.segment(mp.Image(image_format=mp.ImageFormat.SRGB,data=np.ascontiguousarray(c)));k=(r.category_mask.numpy_view().squeeze()>0).astype(np.uint8)
            m[y0:y1,x0:x1]|=cv2.resize(k,(x1-x0,y1-y0),interpolation=cv2.INTER_NEAREST)
            for a,b in((11,13),(13,15),(12,14),(14,16),(23,25),(25,27),(24,26),(26,28),(11,24),(12,23),(27,31),(28,32),(15,19),(16,20)):
                if min(q[a,2],q[b,2])>.4: cv2.line(m,(int(x[a]),int(y[a])),(int(x[b]),int(y[b])),1,int(max(6,.07*h)))
        o.append(m)
    return o
def run(J):
    F=frames(J['video'],J['start'],J['end']);H,W=F[0].shape[:2];n=len(F);R=[];add=lambda lvl,what,fr,msg:R.append({'level':lvl,'check':what,'frames':fr,'finding':msg})
    pl=V.PoseLandmarker.create_from_options(V.PoseLandmarkerOptions(base_options=B('pose_landmarker_heavy.task'),running_mode=V.RunningMode.VIDEO,num_poses=J.get('people',1),min_pose_detection_confidence=.4))
    pose=[]
    for i,f in enumerate(F):
        r=pl.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(f,4)),int(i*1000/24));pose.append([np.array([[l.x,l.y,l.visibility] for l in q]) for q in r.pose_landmarks])
    seen=sum(1 for p in pose if p)/n
    mask=people(F,pose) if J.get('people',1) else [np.zeros((H,W),np.uint8)]*n
    big=[cv2.dilate(m,np.ones((J.get('halo',31),)*2,np.uint8)) for m in mask]
    zone=np.zeros((H,W),np.uint8)              # where the record says something big moves on purpose (a door swinging): not used to judge the camera
    for z in J.get('moving_zone',[]): zone[int(z[1]*H):int(z[3]*H),int(z[0]*W):int(z[2]*W)]=1
    keep=[(1-np.maximum(b,zone))*255 for b in big]
    # line every frame up with the first, so that a camera move is not mistaken for a moving object
    orb=cv2.ORB_create(1500,fastThreshold=8);G=[cv2.cvtColor(f,6) for f in F];K0,D0=orb.detectAndCompute(G[0],keep[0]);bf=cv2.BFMatcher(cv2.NORM_HAMMING,True);cam=[(0,0,1.)]
    for i in range(1,n):
        k,d=orb.detectAndCompute(G[i],keep[i]);m=[q for q in bf.match(d,D0) if q.distance<48] if d is not None else [];A=None
        if len(m)>=25:
            A,inl=cv2.estimateAffinePartial2D(np.float32([k[q.queryIdx].pt for q in m]),np.float32([K0[q.trainIdx].pt for q in m]),ransacReprojThreshold=1.5)
            if A is not None and inl.sum()<18: A=None
        if A is None: cam.append(cam[-1]);continue
        p=A@np.array([W/2,H/2,1]);cam.append((float(p[0]-W/2),float(p[1]-H/2),float(np.hypot(A[0,0],A[0,1]))))
        if np.hypot(p[0]-W/2,p[1]-H/2)>.4 or abs(cam[-1][2]-1)>.0008:
            G[i]=cv2.warpAffine(G[i],A,(W,H),borderMode=cv2.BORDER_REPLICATE);big[i]=cv2.warpAffine(big[i],A,(W,H),flags=0)
    E=[edges(g) for g in G];c2=np.array(cam);dr=float(np.hypot(c2[:,0],c2[:,1]).max());st0={'drift_px':round(dr,1),'zoom':round(float(c2[:,2].max()-c2[:,2].min()),4)}
    if J.get('locked',True) and(dr>3 or st0['zoom']>.006): add('look','camera',[0,n-1],f'locked camera drifts {dr:.0f} px')
    # brightness of the still background: candle and fire may breathe, the room may not blink
    lum=np.array([float((G[i]*(1-big[i])).sum()/max((1-big[i]).sum(),1)) for i in range(n)]);st0['light_range']=[round(lum.min(),1),round(lum.max(),1)];dl=np.abs(lum[3:]-lum[:-3])/lum.mean() if n>4 else np.zeros(1)
    if dl.max()>.10: k=int(dl.argmax());add('reject','light',[k,k+3],f'the whole room changes brightness by {100*dl.max():.0f}% in 3 frames')
    # 1. object permanence
    st={'camera':st0}
    for name,o in J.get('objects',{}).items():
        x0,y0,x1,y1=[int(round(v*k)) for v,k in zip(o['box'],(W,H,W,H))];free=[1-big[i][y0:y1,x0:x1].mean() for i in range(n)]
        ref=o.get('ref');ref=ref if ref is not None else next((i for i in range(n) if free[i]>o.get('need',.40)),None)
        if ref is None: st[name]={'visible':0};add('look','object '+name,[0,n-1],'never clear of the character, so it cannot be checked by machine');continue
        T=E[ref][y0:y1,x0:x1];wt=1-big[ref][y0:y1,x0:x1].astype(np.float32);sc=[];relit=[];mv=o.get('may_move');bad=[];S=J.get('search',26)
        for i in range(n):
            w=wt*(1-big[i][y0:y1,x0:x1]);
            if w.mean()<.30 or(mv and i>=mv[0]): sc.append(None);continue
            c=ncc(T,E[i][y0:y1,x0:x1],w);best=(c,0,0)
            if c<.80:
                Y0,Y1,X0,X1=max(0,y0-S),min(H,y1+S),max(0,x0-S),min(W,x1+S)
                for sy in range(-S,S+1,2):
                    for sx in range(-S,S+1,2):
                        a,b=y0+sy,x0+sx
                        if a<0 or b<0 or a+y1-y0>H or b+x1-x0>W: continue
                        ww=w*(1-big[i][a:a+y1-y0,b:b+x1-x0])
                        if ww.mean()<.28: continue
                        q=ncc(T,E[i][a:a+y1-y0,b:b+x1-x0],ww)
                        if q>best[0]+.02: best=(q,sx,sy)
            sc.append((round(c,3),round(best[0],3),best[1],best[2]))
            thr=.35 if o.get('live') else .60
            if best[0]<thr:                    # second opinion: are the thing's own strong lines still there, with only the light on it changed?
                m=np.hypot(T[...,0],T[...,1]);strong=(m>np.percentile(m,85)).astype(np.float32)*w;yy,xx=y0+best[2],x0+best[1];q2=max(ncc(T,E[i][yy+v:yy+v+y1-y0,xx+u:xx+u+x1-x0],strong) for v in(-2,-1,0,1,2) for u in(-2,-1,0,1,2) if yy+v>=0 and xx+u>=0 and yy+v+y1-y0<=H and xx+u+x1-x0<=W)
                if q2>=.72: relit.append((i,q2));continue
            if best[0]<thr: bad.append((i,'gone or changed'))
            elif max(abs(best[1]),abs(best[2]))>=5 and best[0]-c>.08: bad.append((i,'moved %d px'%round(np.hypot(best[1],best[2]))))
        if mv and mv[1]<n-1:  # after its lawful move it must rest
            r2=next((i for i in range(mv[1],n) if 1-big[i][y0:y1,x0:x1].mean()>.7),None)
            if r2 is not None:
                T2=E[r2][y0:y1,x0:x1]
                for i in range(r2+1,n):
                    w=(1-big[r2][y0:y1,x0:x1].astype(np.float32))*(1-big[i][y0:y1,x0:x1])
                    if w.mean()>.4 and ncc(T2,E[i][y0:y1,x0:x1],w)<.6: bad.append((i,'moved again after it had come to rest'))
        vis=sum(s is not None for s in sc);st[name]={'visible':vis,'worst':min([s[0] for s in sc if s] or [None])}
        if relit: add('look','object '+name,[relit[0][0],relit[-1][0]],f'same shape and place, but the light on it changes ({len(relit)} frames)')
        if len(bad)>=3:
            kinds={};[kinds.setdefault(b[1].split(' ')[0],[]).append(b) for b in bad];k=max(kinds.values(),key=len);add('reject','object '+name,[k[0][0],k[-1][0]],f"{k[-1][1]} with no lawful cause ({len(bad)} frames)")
    # 2. sudden jumps (hidden cuts, popping) outside the character
    d=[]
    for i in range(1,n):
        w=(1-big[i])*(1-big[i-1]);e=np.abs(G[i].astype(np.int16)-G[i-1]);d.append(float((e*w).sum()/max(w.sum(),1)))
    d=np.array(d);md=np.median(d);j=[i+1 for i in range(len(d)) if d[i]>max(3.2,6*md)]
    if j: add('reject' if max(d)>8 else 'look','jump in the picture',[j[0],j[-1]],f'background changes {max(d):.1f} levels in one frame, usual {md:.2f}')
    # 3. body: limb lengths, feet
    if J.get('people',1)==1 and seen>.5:
        Q=np.array([p[0] if p else np.full((33,3),np.nan) for p in pose]);X=Q[...,:2]*[W,H];vis=Q[...,2]
        ht=np.nanmedian(np.linalg.norm((X[:,11]+X[:,12]-X[:,23]-X[:,24])/2,axis=1));fast=[]
        for a,nm in((27,'left foot'),(28,'right foot'),(15,'left hand'),(16,'right hand')):
            v=np.linalg.norm(np.diff(X[:,a],axis=0),axis=1);ok=np.minimum(vis[1:,a],vis[:-1,a])>.6;q=np.where(ok&(v>.55*ht))[0]
            if len(q): fast.append((nm,int(q[0])+1,float(v[q].max()/ht)))
        for nm,i,v in fast: add('look',nm,[i,i],f'jumps {v:.2f} torso lengths in one frame')
        if J.get('moves'):
            low=np.where(X[:,27,1]>X[:,28,1],27,28);sl=[]
            for i in range(1,n):
                a=low[i]
                if low[i-1]==a and min(vis[i,a],vis[i-1,a])>.6: sl.append((np.linalg.norm(X[i,a]-X[i-1,a])/ht,i))
            if sl:
                s=np.array([q[0] for q in sl]);frac=float((s>.05).mean());st['feet']={'checked':len(s),'median_slide':round(float(np.median(s)),4),'share_sliding':round(frac,3)}
                if frac>.30: add('look','feet',[sl[0][1],sl[-1][1]],f'the standing foot drifts in {100*frac:.0f}% of frames')
            else: add('look','feet',[0,n-1],'feet hidden, sliding cannot be checked')
    # 4. face
    fl=V.FaceLandmarker.create_from_options(V.FaceLandmarkerOptions(base_options=B('face_landmarker.task'),running_mode=V.RunningMode.IMAGE,output_face_blendshapes=True,num_faces=1,min_face_detection_confidence=.35));Z=[]
    for f in F:
        r=fl.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(f,4)));Z.append({c.category_name:c.score for c in r.face_blendshapes[0]} if r.face_blendshapes else None)
    ok=[z for z in Z if z];st['face_frames']=len(ok)
    if len(ok)>.6*n:
        bl=np.array([(z['eyeBlinkLeft']+z['eyeBlinkRight'])/2 if z else np.nan for z in Z]);sm=np.array([(z['mouthSmileLeft']+z['mouthSmileRight'])/2 if z else np.nan for z in Z]);jw=np.array([z['jawOpen'] if z else np.nan for z in Z]);b0=np.nanmedian(bl);cl=bl>b0+.25;k=int(np.nansum(np.diff(cl.astype(int))==1))
        st['face']={'blinks':k,'smile_max':round(float(np.nanmax(sm)),2),'jaw_max':round(float(np.nanmax(jw)),2)}
        if n>72 and k==0: add('look','blinking',[0,n-1],'no blink found in %.1f s'%(n/24))
        if not J.get('smile_ok') and np.nanmax(sm)>.45: i=np.where(sm>.45)[0];add('reject' if len(i)>8 else 'look','expression',[int(i[0]),int(i[-1])],f'reads as a smile ({np.nanmax(sm):.2f}) in a grave scene')
        if J.get('speaks'):
            from scipy.io import wavfile
            r,x=wavfile.read(J['speaks']['wav']);x=x.astype(float);x=x if x.ndim==1 else x.mean(1);o=J['speaks'].get('at',0);h=r//24;env=np.array([np.sqrt((x[max(0,int((i/24-o)*r)):max(0,int((i/24-o)*r))+h]**2).mean()) if 0<=(i/24-o)*r<len(x)-h else 0 for i in range(n)]);env=np.convolve(env/max(env.max(),1e-9),np.ones(3)/3,'same');jj=np.nan_to_num(jw,nan=np.nanmedian(jw));jj=np.convolve(jj,np.ones(3)/3,'same');best=max((float(np.corrcoef(jj[max(0,l):n+min(0,l)],env[max(0,-l):n-max(0,l)])[0,1]),l) for l in range(-8,9));st['lips']={'match':round(best[0],2),'offset_frames':best[1]}
            if best[0]<.35: add('look','lip sync',[0,n-1],f'mouth follows the voice weakly ({best[0]:.2f})')
            elif abs(best[1])>3: add('reject','lip sync',[0,n-1],f'mouth is {best[1]} frames off the voice')
    # 5. floor plan: where the feet stand, against the furniture in the world record
    if J.get('room') and J.get('people',1)==1:
        c=J['room']['cam'];e=np.array(c[:3]);at=np.array(c[3:6]);w=at-e;w/=np.linalg.norm(w);r=np.cross(w,[0,1,0]);r/=np.linalg.norm(r);u=np.cross(r,w);t=np.tan(np.radians(c[6]/2));path=[];hit={}
        for i,p in enumerate(pose):
            if not p: continue
            for a in(29,30):
                q=p[0][a]
                if q[2]<.6 or q[1]>.98: continue
                k=w+r*((q[0]*2-1)*t*W/H)+u*((1-q[1]*2)*t)
                if k[1]>-.02: continue
                g=e+k*((.05-e[1])/k[1]);path.append((i,round(float(g[0]),2),round(float(g[2]),2)))
                for nm,b in J['room']['solids'].items():
                    if b[0]+.06<g[0]<b[2]-.06 and b[1]+.06<g[2]<b[3]-.06: hit.setdefault(nm,[]).append(i)
        st['floor_path']=path[::6]
        for nm,i in hit.items():
            if len(i)>4: add('look','collision',[i[0],i[-1]],f'a foot reads as inside the {nm} for {len(i)} frames')
    for r in R:                                # a person looked and overruled the machine: the finding stays in the report, with the reason
        if r['level']=='reject' and r['check'] in J.get('cleared',{}): r['level']='cleared by eye';r['reason']=J['cleared'][r['check']]
    V_=('REJECT' if any(r['level']=='reject' for r in R) else 'ACCEPT, LOOK AT NOTES' if R else 'ACCEPT');return {'verdict':V_,'frames':n,'findings':R,'measured':st}
if __name__=='__main__':
    J=json.load(open(sys.argv[1]));r=run(J);print(json.dumps(r,indent=1))
    if len(sys.argv)>2: json.dump(r,open(sys.argv[2],'w'),indent=1)
    sys.exit(r['verdict']=='REJECT')
