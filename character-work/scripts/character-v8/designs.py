# every character is one entry: face, colouring, hair and clothes. New characters for later films are added here.
BR=((.018,.007,.003),(.095,.040,.016),(.27,.130,.050));GB=((.012,.022,.028),(.065,.115,.140),(.27,.37,.41));GR=((.014,.022,.012),(.085,.110,.055),(.30,.32,.17));DK=((.008,.004,.002),(.045,.018,.008),(.14,.062,.026));HZ=((.020,.013,.006),(.120,.080,.030),(.33,.24,.10))
W=dict(eyesep=.03,cheek=.0025,low=.0,nose=.0,tip=.0006,jaw=.02,ears=.10,lip=.0003,chin=(.0020,.0015),hv=1.02,hand=1.03,head=1.06,iris=1.05,irisA=.50,out=3.,up=-3.,blush=.18)
I=dict(eyesep=.03,cheek=.0040,low=.0012,nose=-.10,tip=.0004,jaw=-.05,ears=.0,lip=.0011,chin=(.0005,.0010),hv=.99,hand=.96,head=1.06,iris=1.05,irisA=.53,out=3.,up=-3.,blush=.30)
sm=lambda v:{'mouthSmileLeft':v,'mouthSmileRight':v*.85}
ew=lambda v:{}
def d(b,**k):x=dict(b);x.update(k);return x
CFG=dict(
 # the weathered fisherman: long face, high cheekbones, strong jaw, slightly crooked nose
 w1=d(W,L2={'Race_Whiteman':.55,'Cheeks_BoneDefiniton':.45,'Cheeks_Zygomatic_Bone':.7,'Jaw_Mandible_GonialAngle':.7,'Chin_AnteriorMandibleWidth':.6,'Nose_NoseHeight':.25,'Face_FrontalBone_BrowRidge':.35,'Body_ReomMuscle':.25,'Body_ReomFat':.22,'Neck_Girth':.3,'Shoulders_ShoulderWidth':.5,'Body_Age':.25},L3={**ew(.55),**sm(1.0)},eye=.24,long=.006,wid=-.015,asym=(1,-1.4,1.8),freckle=0.35,
   tone=((.95,.83,.74),1.0,.90),lipc=(.40,.18,.14),iris3=GB,hairc=((.050,.027,.015),(.130,.072,.038)),hair=dict(kind='swept',L=1.15,curl=.0035,freq=3.2,part=.022),brow=dict(n=520,th=0.0036,h=1.12,arch=.16,ln=.0085),beard=1.),
 # the gentle dreamer: slimmer, softer jaw, dark curls, warm brown eyes
 w2=d(W,L2={'Race_MiddleEastern':.35,'Race_Whiteman':.25,'Cheeks_BoneDefiniton':.30,'Cheeks_Zygomatic_Bone':.5,'Jaw_Mandible_GonialAngle':.25,'Chin_AnteriorMandibleWidth':-.1,'Nose_NoseHeight':.15,'Mouth_Lips_Height':.25,'Body_ReomMuscle':.15,'Body_ReomFat':.14,'Shoulders_ShoulderWidth':.35},L3={**ew(.75),**sm(0.85)},eye=.52,irisA=.55,blush=.30,cheek=.0040,ears=.26,nose=.05,tip=.0017,head=1.10,brow_h=.15,lip=.0010,long=.007,wid=-.012,jaw=-.02,asym=(-1,1,-1),freckle=0.12,
   tone=((1.,.845,.725),1.10,.97),lipc=(.56,.20,.16),iris3=BR,hairc=((.012,.008,.006),(.045,.026,.017)),hair=dict(kind='swept',L=1.85,curl=.0062,freq=2.6,part=-.020,lift=.62),brow=dict(n=600,th=.0043,h=1.03,arch=.20,ln=.0085),beard=.35),
 # the proud seaman: broad cheekbones, square jaw, sandy hair, short full beard
 w3=d(W,L2={'Race_Whiteman':.85,'Cheeks_BoneDefiniton':.2,'Cheeks_Zygomatic_Bone':1.,'Jaw_Mandible_GonialAngle':1.,'Jaw_Mandible':.4,'Chin_AnteriorMandibleWidth':1.,'Face_FrontalBone_BrowRidge':.6,'Nose_NasalAngle':.4,'Body_ReomMuscle':.45,'Body_ReomFat':.35,'Neck_Girth':.6,'Shoulders_ShoulderWidth':.7,'Body_Age':.4},L3={**ew(.40),**sm(0.65)},eye=.18,long=.003,wid=.012,asym=(1.3,1,-1.4),freckle=0.4,
   tone=((.97,.82,.73),1.02,.92),lipc=(.42,.19,.15),iris3=GR,hairc=((.150,.078,.034),(.330,.190,.090)),hair=dict(kind='swept',L=1.0,curl=.0050,freq=3.6,part=.030),brow=dict(n=480,th=0.004,h=1.1,arch=.12,ln=.0090),beard=2.),
 # Ina, elegant and grave: oval face, high cheekbones, sea-green eyes, long dark waves
 i1=d(I,L2={'Body_FemaleNew':1.,'Cheeks_Zygomatic_Bone':.6,'Cheeks_BoneDefiniton':.12,'Mouth_Lips_Height':.35,'Mouth_BottomLipDepth':.15,'Jaw_Mandible_GonialAngle':-.2,'Eyes_EyelidsAngle':.9},L3={**ew(.85),**sm(1.0)},eye=.34,long=.004,wid=-.02,asym=(1,-1,.8),freckle=0.2,
   tone=((.985,.89,.84),.92,.99),lipc=(.52,.17,.16),iris3=GB,hairc=((.016,.009,.006),(.060,.032,.020)),hair=dict(kind='loose',curl=.011,freq=2.6),brow=dict(n=360,th=0.0023,h=1.2,arch=.26,ln=.0062),beard=0),
 # Ina, heart-shaped and warm: wider cheekbones, small chin, chestnut hair in a low knot, freckles
 i2=d(I,L2={'Body_FemaleNew':1.,'Cheeks_Zygomatic_Bone':1.,'Cheeks_CheekBonePositionZ':.4,'Chin_AnteriorMandibleWidth':-.6,'Jaw_Mandible_GonialAngle':-.6,'Mouth_Lips_Height':.25,'Eyes_EyelidsAngle':.6,'Generic_Stylized':.12},L3={**ew(.95),**sm(0.85)},eye=.40,long=-.001,wid=.008,jaw=-.10,asym=(-1.2,1,1),freckle=0.55,
   tone=((.99,.86,.78),.98,1.0),lipc=(.55,.20,.17),iris3=HZ,hairc=((.085,.034,.015),(.230,.100,.045)),hair=dict(kind='knot',curl=.004,freq=3.0),brow=dict(n=340,th=0.0023,h=1.2,arch=.22,ln=.0062),beard=0),
 # Ina, striking and proud: longer face, straight nose, strong brows, honey-blonde side braid
 i3=d(I,L2={'Body_FemaleNew':1.,'Race_Whiteman':.30,'Cheeks_BoneDefiniton':.28,'Cheeks_Zygomatic_Bone':.8,'Jaw_Mandible_GonialAngle':.1,'Mouth_Lips_Height':.45,'Mouth_Lips_Length':.2,'Nose_NoseHeight':.15,'Eyes_EyelidsAngle':.7},L3={**ew(.75),**sm(1.05)},eye=.52,irisA=.58,blush=.40,nose=-.17,tip=.0009,head=1.10,brow_h=.17,lip=.0016,low=.0020,long=.002,wid=.0,cheek=.0050,jaw=-.12,asym=(1,1.2,-1),freckle=0.3,
   tone=((1.,.885,.80),1.05,1.05),lipc=(.62,.19,.17),iris3=GR,hairc=((.210,.120,.050),(.470,.310,.150)),hair=dict(kind='braid',curl=.006,freq=2.2,vol=.012),brow=dict(n=400,th=.0029,h=1.05,arch=.24,ln=.0068),beard=0))

# the owner, Dec 29 2026: the two approved asset-first characters (Grab3D, CC0), worn by our movable base
CFG['w5']=d(CFG['w2'],irisA=.42,iris3=((.007,.004,.002),(.055,.028,.013),(.15,.080,.035)),out=0.,up=0.,gup=0.,hairc=((.030,.015,.008),(.095,.048,.025)),beard=0,freckle=.05,blush=.10,tone=((1.,.90,.82),1.0,1.02))
CFG['i5']=d(CFG['i3'],irisA=.50,iris3=((.005,.003,.002),(.040,.020,.010),(.12,.060,.028)),out=0.,up=0.,gup=0.,hairc=((.020,.010,.006),(.070,.036,.020)),beard=0,freckle=.05,blush=.12,tone=((1.,.90,.83),1.0,1.04))
CFG['w5']['lidc']=(.50,.29,.205);CFG['i5']['lidc']=(.56,.33,.245)
