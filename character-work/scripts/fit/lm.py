import mediapipe as mp,numpy as np,cv2,sys
from mediapipe.tasks.python import vision,BaseOptions
L=vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path='/root/m/face_landmarker.task'),num_faces=1,min_face_detection_confidence=.2))
for w in('Will','Ina'):
    for k in('f','b'):
        im=cv2.imread(f'/root/af/{w}_{k}.png');r=L.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(im,cv2.COLOR_BGR2RGB).copy()))
        P=np.array([[q.x,q.y] for q in r.face_landmarks[0]]) if r.face_landmarks else None;print(w,k,None if P is None else P.shape);np.save(f'/root/af/{w}_{k}_lm.npy',P)
        for x,y in P*900:cv2.circle(im,(int(x),int(y)),2,(0,255,0),-1)
        cv2.imwrite(f'/tmp/lm_{w}_{k}.png',im)
