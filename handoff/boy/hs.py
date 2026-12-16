import sys; sys.path.insert(0,'/root/v3/city'); from film import *
import glob
s=sys.argv[1]; ims=[]
for f in sorted(glob.glob(f'/root/v3/city/heads/{s}_[0-9][0-9].exr')):
    L,z,ix=load(f); R=np.float32([1.,.05,.018]); c=0
    for n,v in L.items(): c=c+(v.sum(-1,keepdims=True)*R*1.35 if s=='hero' and n[0]=='l' else v)
    c=c*float(sys.argv[2]); o=np.clip(1-np.exp(-c*1.5),0,1)**(1/2.2); ims.append(cv2.resize((o[...,::-1]*255).astype('uint8'),None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC))
cv2.imwrite('/root/boy/hs.jpg',np.hstack(ims))
