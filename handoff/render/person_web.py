# python3 person_web.py set  -> img/fig/set_layer.jpg (4:4:4) + lossless mask
import sys,json,os; sys.path.insert(0,'/root/v3/city'); from film import *
from PIL import Image
s=sys.argv[1]; D='/home/claude/site4/img/fig/'; os.makedirs(D,exist_ok=True)
L,z,ix=load(f'/root/v3/city/NP_{s}.exr'); H,W=z.shape
ch={k:v for p in OpenEXR.File(f'/root/v3/city/NM_{s}.exr',separate_channels=True).parts for k,v in p.channels.items()}; g=lambda n:(lambda a:np.asarray(a,np.float32).reshape(a.shape[:2]))(ch[[k for k in ch if n in k][0]].pixels)
ix=np.round(g('Object Index')); z=g('Denoising Depth'); w=cv2.GaussianBlur((ix==1).astype(np.float32)*255,(0,0),.8); dd=np.clip(z/160,0,1)*255; Image.fromarray(np.stack([w,dd,0*dd],-1).clip(0,255).round().astype(np.uint8)).save(D+s+'_mask.webp',lossless=True)
UP={'hero':1.15,'tv':2.0,'wall':4.2,'city':1.4,'mono':1.5,'green':2.6,'end':1.25}; UP.update(json.loads(os.environ.get('UP','{}'))); him=cv2.GaussianBlur(((ix==2)&(z<12.2)).astype(np.float32),(0,0),1.0)[...,None]
for n in L: print('  ',n,(L[n]*him).sum((0,1))/him.sum(),end='')
L['sky']=L['sky']*(1+him*(UP[s]-1))
G={'city':dict(k=.34,t=(1.12,.86,.66),g=1.55,p=.30)}.get(s)  # the street lamp behind the camera flattens him: keep the edges, let the back fall away
if G:
    c=L['sky']; l=c@np.float32([.3,.59,.11]); l=l[...,None]; m=G['k']*np.power(np.maximum(l,1e-5)/G['p'],G['g']-1); gr=(c*.45+l*.55)*np.float32(G['t'])*m; L['sky']=c*(1-him)+gr*him
fog={'city':(420,[.12,.064,.045]),'green':(700,[.11,.018,.010])}.get(s); tot=0
if fog:
    J=json.load(open(f'/root/v3/city/t_{s}.json'))['horizon']; y=(.62+.38*(np.arange(H)+.5)/H)[:,None]; P=f'/root/v3/city/M_{s}.exr'; cb={k:v for p in OpenEXR.File(P,separate_channels=True).parts for k,v in p.channels.items()}; zb=(lambda a:np.asarray(a,np.float32).reshape(a.shape[:2]))(cb[[k for k in cb if 'Denoising Depth' in k][0]].pixels); hb,wb=zb.shape; sk=(zb>1200)|(zb<=0); zb=np.where(sk,0,zb); yy=((2*J-y)*hb).clip(0,hb-1).astype(int).repeat(W,1); xx=((.41+.18*(np.arange(W)+.5)/W)*wb).astype(int)[None].repeat(H,0); zr=zb[yy,xx]; T=np.where(ix==1,np.exp(-np.clip(zr-25,0,None)/fog[0]),np.exp(-np.clip(z-25,0,None)/fog[0]))[...,None].astype(np.float32); low=np.exp(-((y-J)/.16)**2)[...,None]
    for n in L: L[n]=L[n]*(T if n=='sky' else .4+.6*T)
    L['sky']=L['sky']+np.float32(fog[1])*(1-T)*(.5+.8*low).astype(np.float32)
for n,c in L.items():
    e=(np.sqrt(np.clip(c/4.,0,1))*255+np.random.default_rng(1).uniform(-.5,.5,c.shape)).clip(0,255).round().astype(np.uint8); Image.fromarray(e).save(D+f'{s}_{n}.jpg',quality=94,subsampling=0,optimize=True); tot+=os.path.getsize(D+f'{s}_{n}.jpg')
print(s,(W,H),round(tot/1e6,2),'MB')
