"""expressions as groups of muscles working together (values 0 to 1); g = where the eyes look, in metres"""
EX=dict(rest={},blink=dict(eyeBlink=1),half=dict(eyeBlink=.5),lookL=dict(g=(.0036,0)),lookR=dict(g=(-.0036,0)),down=dict(g=(0,-.0030),eyeLookDown=1),up=dict(g=(0,.0022),eyeLookUp=1),
 smile=dict(mouthSmile=.85,cheekSquint=.75,eyeSquint=.7,mouthDimple=.15,browOuterUp=.12),
 talk=dict(jawOpen=.30,mouthLowerDown=.45,mouthUpperUp=.35,mouthStretch=.15,browInnerUp=.2,browOuterUp=.15),oh=dict(jawOpen=.30,mouthFunnel=.8,mouthPucker=.4),
 laugh=dict(jawOpen=.42,mouthSmile=1.,cheekSquint=1.,eyeSquint=1.,eyeBlink=.18,mouthUpperUp=.45,mouthLowerDown=.3,noseSneer=.2,browOuterUp=.2,browInnerUp=.15),
 worried=dict(browInnerUp=1.,browDown=.35,eyeWide=.25,cheekSquint=.15,mouthFrown=.6,mouthStretch=.3,mouthPress=.35,mouthShrugLower=.35),
 angry=dict(browDown=1.15,eyeSquint=.65,eyeWide=.3,cheekSquint=.35,noseSneer=.8,mouthPress=.8,mouthFrown=.55,mouthUpperUp=.15,mouthShrugLower=.4),
 shock=dict(eyeWide=1.1,browInnerUp=.9,browOuterUp=1.,jawOpen=.55,mouthStretch=.2,mouthLowerDown=.2),jaw=dict(jawOpen=1.))
