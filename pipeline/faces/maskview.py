import numpy as np;from PIL import Image
S=Image.new('RGB',(1200,600))
for a,w in enumerate(('Will','Ina')):
    D=np.load(f'out/{w}_head2.npz');P=D['P'];t=D['M_tone'][:len(P)]
    for b,(u,d,sg) in enumerate(((0,1,1),(1,0,1))):
        m=P[:,1]<.08 if b==0 else P[:,0]>0
        q=P[m];c=t[m];o=np.argsort(-q[:,1] if b==0 else q[:,0]);X=((q[:,u]-q[:,u].mean())*1000+150).astype(int)[o].clip(0,299);Z=(560-(q[:,2]-P[:,2].min())*1500).astype(int)[o].clip(0,599)
        A=np.zeros((600,300,3),np.uint8);A[Z,X]=np.stack([255*c[o]]*2+[80+0*c],1).astype(np.uint8);S.paste(Image.fromarray(A),(a*600+b*300,0))
S.save('/tmp/M.png')
