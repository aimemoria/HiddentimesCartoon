"""Woven cloth you can see: threads, flecks, fuzz and relief at three sizes, so it reads both close up and at full length.
make(name, kind, base, light, flecks) ; kinds: wool, tweed, suiting, linen, paisley, lace, silk"""
import bpy
def make(name,kind,c1,c2,flecks=(),bands=(),stitch=()):
    from human import mat
    from clothes import math_,mix
    m,N,L,b=mat(name,c1,.9);at=N.new('ShaderNodeAttribute');at.attribute_name='cl';P=at.outputs['Vector'];sp=N.new('ShaderNodeSeparateXYZ');L.new(P,sp.inputs[0]);z=sp.outputs[2]
    M=lambda op,a,b_=None,cl=False:math_(N,L,op,a,b_,cl)
    def nz(s,det=3,sc=1.,rough=.55):
        mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=s;L.new(P,mp.inputs[0]);n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=sc;n.inputs['Detail'].default_value=det;n.inputs['Roughness'].default_value=rough;L.new(mp.outputs[0],n.inputs['Vector']);return n.outputs[0]
    def rng(v,a,b_,lo=0.,hi=1.):r=N.new('ShaderNodeMapRange');r.inputs[1].default_value=a;r.inputs[2].default_value=b_;r.inputs[3].default_value=lo;r.inputs[4].default_value=hi;L.new(v,r.inputs[0]);return r.outputs[0]
    def spots(sc,t,rnd=1.):v=N.new('ShaderNodeTexVoronoi');v.inputs['Scale'].default_value=sc;v.inputs['Randomness'].default_value=rnd;L.new(P,v.inputs['Vector']);s=N.new('ShaderNodeSeparateColor');L.new(v.outputs['Color'],s.inputs[0]);return M('MULTIPLY',M('GREATER_THAN',s.outputs[0],t),rng(v.outputs['Distance'],.62,.30))
    k=dict(wool=(420,34,.95,.0030),tweed=(380,40,.8,.0016),suiting=(620,30,.7,.0014),linen=(980,46,.75,.0010),paisley=(420,40,.9,.0022),lace=(700,60,.8,.002),silk=(1300,60,.35,.0008))[kind];f,s,bs,bd=k
    warp=nz((f,f,s));weft=nz((s*1.3,s*1.3,f));thr=M('ADD',M('MULTIPLY',warp,.5),M('MULTIPLY',weft,.5));big=nz((7,7,5),5);mid=nz((95,95,95),4,1.,.7);fine=nz((1100,1100,1100),2)
    c=mix(N,L,c1,c2,rng(thr,.38,.62,.0 if kind!='lace' else .75,1. if kind!='lace' else .95));hgt=M('ADD',M('MULTIPLY',thr,1.),M('MULTIPLY',fine,.45))
    if kind in('wool','tweed','suiting'):
        c=mix(N,L,c,mix(N,L,c,(.45,.42,.42),1.,'MULTIPLY'),rng(mid,.40,.70,0,.75))
        for i,(cl,t,sc,a) in enumerate(flecks):c=mix(N,L,c,cl,M('MULTIPLY',spots(sc,t),a))
        hgt=M('ADD',hgt,M('MULTIPLY',mid,.8 if kind=='wool' else .5))
    if kind=='suiting':   # a quiet diagonal twill
        d=M('SINE',M('MULTIPLY',M('ADD',z,M('ADD',sp.outputs[0],sp.outputs[1])),1500.));c=mix(N,L,c,mix(N,L,c,(.55,.52,.5),1.,'MULTIPLY'),rng(d,-.2,1.,0,.5));hgt=M('ADD',hgt,M('MULTIPLY',d,.12))
    if kind=='tweed':   # herringbone: slanting ribs that turn back every centimetre
        hx=M('MULTIPLY',M('PINGPONG',sp.outputs[0],.009),1.);d=M('SINE',M('MULTIPLY',M('ADD',z,hx),1250.));c=mix(N,L,c,mix(N,L,c,(.42,.40,.38),1.,'MULTIPLY'),rng(d,-.1,.9,0,.62));hgt=M('ADD',hgt,M('MULTIPLY',d,-.20))
    if kind=='linen':   # thick and thin threads, a few lighter slubs
        for sl in(nz((520,520,15),2),nz((15,15,520),2)):c=mix(N,L,c,c2,rng(sl,.60,.74,0,.55));hgt=M('ADD',hgt,M('MULTIPLY',rng(sl,.55,.75),.5))
    if kind=='paisley':
        sw=N.new('ShaderNodeTexNoise');sw.inputs['Scale'].default_value=16;L.new(P,sw.inputs['Vector']);ad=N.new('ShaderNodeVectorMath');ad.operation='SCALE';ad.inputs[3].default_value=.030;L.new(sw.outputs['Color'],ad.inputs[0]);a2=N.new('ShaderNodeVectorMath');L.new(P,a2.inputs[0]);L.new(ad.outputs[0],a2.inputs[1])
        v=N.new('ShaderNodeTexVoronoi');v.inputs['Scale'].default_value=38;v.inputs['Randomness'].default_value=.45;L.new(a2.outputs[0],v.inputs['Vector']);D=v.outputs['Distance']
        for lo,hi,cl,a in((.0,.17,flecks[0],.55),(.20,.25,flecks[1],.45),(.31,.36,flecks[0],.45),(.44,.47,flecks[1],.30)):c=mix(N,L,c,cl,M('MULTIPLY',M('MULTIPLY',M('GREATER_THAN',D,lo),M('LESS_THAN',D,hi)),M('MULTIPLY',rng(thr,.36,.56,.35,1.),a)))
    if kind=='lace':
        v=N.new('ShaderNodeTexVoronoi');v.inputs['Scale'].default_value=230;v.inputs['Randomness'].default_value=.25;v.feature='DISTANCE_TO_EDGE';L.new(P,v.inputs['Vector']);v2=N.new('ShaderNodeTexVoronoi');v2.inputs['Scale'].default_value=62;v2.inputs['Randomness'].default_value=.2;L.new(P,v2.inputs['Vector'])
        net=rng(v.outputs['Distance'],.10,.17,1.,0.);fl=rng(v2.outputs['Distance'],.32,.27);sol=M('MAXIMUM',net,fl);c=mix(N,L,mix(N,L,c1,(.66,.60,.52),1.,'MULTIPLY'),c,sol);hgt=M('ADD',M('MULTIPLY',hgt,.4),M('MULTIPLY',sol,.9))
    for z0,z1,cl in bands:c=mix(N,L,c,cl,M('MULTIPLY',M('GREATER_THAN',z,z0),M('LESS_THAN',z,z1)))
    for z0 in stitch:hgt=M('SUBTRACT',hgt,M('MULTIPLY',M('LESS_THAN',M('ABSOLUTE',M('SUBTRACT',z,z0)),.0012),2.5));c=mix(N,L,c,mix(N,L,c,(.35,.35,.35),1.,'MULTIPLY'),M('LESS_THAN',M('ABSOLUTE',M('SUBTRACT',z,z0)),.0012))
    c=mix(N,L,c,mix(N,L,c,(.60,.57,.55),1.,'MULTIPLY'),rng(big,.40,.72,0,.8));L.new(c,b.inputs['Base Color'])
    b.inputs['Roughness'].default_value=.62 if kind=='silk' else .93;b.inputs['Specular IOR Level'].default_value=.30 if kind=='silk' else .14
    b.inputs['Sheen Weight'].default_value=dict(wool=.55,tweed=.4,suiting=.25,linen=.12,paisley=.4,lace=.1,silk=.4)[kind];b.inputs['Sheen Roughness'].default_value=.55;b.inputs['Sheen Tint'].default_value=(*[min(1,x*2.5+.06) for x in c2],1)
    bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=bs;bp.inputs['Distance'].default_value=bd;L.new(hgt,bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal']);return m
