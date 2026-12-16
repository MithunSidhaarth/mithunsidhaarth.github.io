# python3 tall_web.py set -> img/tall/  (the upright negative, plate x .10-.90, y -.55-1.95)
import sys,json,os; sys.path.insert(0,'/root/v3/city'); from film import *
from PIL import Image
s=sys.argv[1]; D='/home/claude/site4/img/tall/'; os.makedirs(D,exist_ok=True); L,z,ix=load(f'/root/v3/city/T_{s}.exr'); H,W=z.shape
ch={k:v for p in OpenEXR.File(f'/root/v3/city/TM_{s}.exr',separate_channels=True).parts for k,v in p.channels.items()}; g=lambda n:(lambda a:np.asarray(a,np.float32).reshape(a.shape[:2]))(ch[[k for k in ch if n in k][0]].pixels)
ix=cv2.resize(np.round(g('Object Index')),(W,H),interpolation=0); z=cv2.resize(g('Denoising Depth'),(W,H),interpolation=0); z=np.where(z<=0,9999,z); w=cv2.GaussianBlur((ix==1).astype(np.float32)*255,(0,0),.7); dd=np.clip(z/160,0,1)*255; Image.fromarray(np.stack([w,dd,0*dd],-1).clip(0,255).round().astype(np.uint8)).save(D+s+'_mask.webp',lossless=True)
fog={'city':(420,[.12,.064,.045]),'green':(700,[.11,.018,.010])}.get(s); tot=0
if fog:
    J=json.load(open(f'/root/v3/city/t_{s}.json'))['horizon']; y=(-.55+2.5*(np.arange(H)+.5)/H)[:,None]; zb=np.where(z>1200,0,z); yy=(((2*J-y)+.55)/2.5*H).clip(0,H-1).astype(int).repeat(W,1); zr=zb[yy,np.arange(W)[None].repeat(H,0)]; T=np.where(ix==1,np.exp(-np.clip(zr-25,0,None)/fog[0]),np.exp(-np.clip(zb-25,0,None)/fog[0]))[...,None].astype(np.float32); low=np.exp(-((y-J)/.16)**2)[...,None]
    for n in L: L[n]=L[n]*(T if n=='sky' else .4+.6*T)
    L['sky']=L['sky']+np.float32(fog[1])*(1-T)*(.5+.8*low).astype(np.float32)
for n,c in L.items():
    e=(np.sqrt(np.clip(c/4.,0,1))*255+np.random.default_rng(1).uniform(-.5,.5,c.shape)).clip(0,255).round().astype(np.uint8); Image.fromarray(e).save(D+f'{s}_{n}.jpg',quality=86,subsampling=0,optimize=True); tot+=os.path.getsize(D+f'{s}_{n}.jpg')
print(s,(W,H),round(tot/1e6,2),'MB')
