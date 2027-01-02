"""join_full.py framesdir W H out.mp4 : cuts, captions, title and sound; a missing picture is held from the one before"""
import sys,os,json,subprocess;from PIL import Image,ImageDraw,ImageFont,ImageEnhance;sys.path.insert(0,'/root/short');from order import CUTS
D,W,H,O=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4];J=json.load(open('/root/short/caps_full.json'));N=round(J['END']*24)
seq=[(c[0],k) for c in CUTS for k in range(c[3])];F=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf',int(W*.066));FT=ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf',int(W*.135));FS=ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf',int(W*.055))
P=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-i','/root/short/full.wav','-c:v','libx264','-crf','19','-preset','medium','-pix_fmt','yuv420p','-profile:v','high','-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest',O],stdin=subprocess.PIPE)
last=None;LUM=dict(drown=1.22,always=1.22,walks=1.18);held=0
def _w(t,d,m):
    L=[];w=''
    for x in t.split():
        if w and d.textlength(w+' '+x,font=F)>m:L.append(w);w=x
        else:w=(w+' '+x).strip()
    return L+[w]
def wrap(t,d):
    """narrowest width that keeps the same number of lines: no single word left alone"""
    L=_w(t,d,W*.80)
    for k in range(78,24,-2):
        M=_w(t,d,W*k/100)
        if len(M)!=len(L) or max(d.textlength(x,font=F) for x in M)>W*.8:break
        L=M
    return L
for f in range(N):
    t=f/24
    if f<len(seq):
        n,k=seq[f];p=f'{D}/{n}_{k:03d}.png'
        if os.path.exists(p):last=Image.open(p).convert('RGB').resize((W,H),Image.LANCZOS);last=ImageEnhance.Brightness(last).enhance(LUM.get(n,1.06))
        else:held+=1
        im=last.copy()
    else:im=Image.new('RGB',(W,H),(4,5,8))
    T=J['T0']['cottage'];a=min(1,max(0,(t-T-.5)/.5))*min(1,max(0,(J['END']-t)/.4))
    if f>=len(seq):im=ImageEnhance.Brightness(last).enhance(LUM.get('cottage',1.06)*max(0,1-(t-J['PIC'])/max(.1,J['END']-J['PIC'])))
    d=ImageDraw.Draw(im,'RGBA')
    if a>0:d.text((W/2,H*.30),'LOW WATER',font=FT,fill=(238,230,212,int(255*a)),anchor='mm')
    for a,b,tx in [c for c in J['cap'] if c[0]-.02<=t<c[1]+.10][-1:]: # never two captions on top of each other
        if a-.02<=t<b+.10 and f<len(seq):
            L=wrap(tx,d);y=H*(.30 if n=='salt' else .715)-(len(L)-1)*W*.042
            for i,l in enumerate(L):d.text((W/2,y+i*W*.084),l,font=F,fill=(255,250,238),stroke_width=max(2,int(W*.009)),stroke_fill=(8,8,12),anchor='mm')
    P.stdin.write(im.tobytes())
P.stdin.close();P.wait();print('frames',N,'held',held)
