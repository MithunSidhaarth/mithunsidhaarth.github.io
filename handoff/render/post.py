import cv2,numpy as np,sys
p,o,q=sys.argv[1],sys.argv[2],int(sys.argv[3])
i=cv2.imread(p).astype(np.float32)/255; z=cv2.imread(p.replace('.png','_z.png'),-1).astype(np.float32)/65535*200
z=z if z.ndim==2 else z[...,0]; H,W=z.shape
lum=i.max(2); y=np.linspace(0,1,H)[:,None]
f=1-np.exp(-np.clip(z-22,0,None)/105); f*=np.clip(1.15-.35*(y<.25)*(1-y/.25),0,1); f=np.where(z>198,.35,f)
top=np.array([.30,.235,.185]);bot=np.array([.43,.43,.47]); t=np.clip(y/.68,0,1)[...,None]; fog=(top*(1-t)+bot*t)
g=np.clip((lum-.30)/.3,0,1)*(z<198); keep=1-.72*g
out=i*(1-(f*keep)[...,None])+fog*(f*keep)[...,None]
s=cv2.resize(i*g[...,None],(W//4,H//4),interpolation=cv2.INTER_AREA)
bl=sum(w*cv2.GaussianBlur(s,(0,0),W/4*r) for r,w in((.008,.20),(.03,.20),(.09,.30)))
b=cv2.resize(bl,(W,H)); out=1-(1-np.clip(out,0,1))*(1-np.clip(b,0,1))
x=np.linspace(-1,1,W)[None]; v=1-.22*np.clip(x**2+((y-.5)*2)**2*.6-.5,0,1); out*=v[...,None]; out=np.clip(out*1.12,0,1); out=out*.75+.25*(3*out**2-2*out**3)
out+=np.random.default_rng(1).normal(0,.008,(H,W,1)).astype(np.float32)
cv2.imwrite(o,np.clip(out*255,0,255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,q])
