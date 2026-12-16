import sys; sys.path.insert(0,'/root/v3/city'); from film import *
L,z,ix=load(sys.argv[1]); nm=sys.argv[3]; R=np.float32([1.,.05,.018]); c=0
for n,v in L.items(): c=c+(v.sum(-1,keepdims=True)*R*1.35 if nm=='hero' and n[0]=='l' else v*(.9 if n=='sky' else 1.))
c=c*float(sys.argv[4]) if len(sys.argv)>4 else c
c=np.where(True,c,c); b=cv2.GaussianBlur(c.astype(np.float32),(0,0),14)*.10; c=c+b; o=1-np.exp(-c*1.5); o=np.clip(o,0,1)**(1/2.2); h,w=o.shape[:2]; o=cv2.resize(o.astype(np.float32),(int(w*1000/h),1000)); cv2.imwrite(sys.argv[2],(o[...,::-1]*255).clip(0,255).astype('uint8'),[1,94])
