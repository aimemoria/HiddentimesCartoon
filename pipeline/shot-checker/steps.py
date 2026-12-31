"""python steps.py clip start end : when each foot lands, read off the picture (ankle speed falls to rest after a swing)"""
import sys,cv2,numpy as np,mediapipe as mp
import qc
from scipy.signal import find_peaks
v,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);F=qc.frames(v,a,b);H,W=F[0].shape[:2]
pl=qc.V.PoseLandmarker.create_from_options(qc.V.PoseLandmarkerOptions(base_options=qc.B('pose_landmarker_heavy.task'),running_mode=qc.V.RunningMode.VIDEO,min_pose_detection_confidence=.4))
Q=[]
for i,f in enumerate(F):
    r=pl.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(f,4)),int(i*1000/24));Q.append([[l.x*W,l.y*H,l.visibility] for l in r.pose_landmarks[0]] if r.pose_landmarks else np.full((33,3),np.nan))
Q=np.array(Q,float)
hip=Q[:,[23,24],:2].mean(1);sh=Q[:,[11,12],:2].mean(1)
for i in range(0,len(Q),3): print(i,'hip',hip[i].round(),'L',Q[i,27].round(1),'R',Q[i,28].round(1),'hd',Q[i,0,:2].round())
sep=Q[:,27,0]-Q[:,28,0];k=np.ones(3)/3;s=np.convolve(sep,k,'same');p=np.sort(np.concatenate([find_peaks(s,prominence=8)[0],find_peaks(-s,prominence=8)[0]]));print('widest stride (heel lands)',p,s[p].round())
