# python3 develop.py set exr outdir|- preview.jpg  : air, then layers for the web, then one developed frame
import sys,json; from film import *
name,src,outd,prev=sys.argv[1:5]; L,z,ix=load(src); J=json.load(open(src.replace('.exr','.json'))); hz=J['horizon']; H,W=z.shape
RED=[1.,.050,.018]
C=dict(hero=dict(fog=0,use=dict(sky=.9,l0=1.35,l1=1.35,l2=1.35,l3=1.35,l4=1.35),hot=['l0','l1','l2','l3','l4']),
 mono=dict(fog=0,use=dict(sky=.8,door=1.,slots=1.)),
 end=dict(fog=0,use=dict(sky=.9,board=1.3,clock=.8,front=.22)),
 city=dict(fog=420,col=[.12,.064,.045],use=dict(sky=1.,neon=1.6,tock=1.,ravel=.62,cue=.62,adyu=.46)),
 wall=dict(fog=0,use=dict(sky=.6,cells=.8,red=.9,provenant=.6,outreachos=.8,aeris=.6,nirvah=.6,neuraspace=.6,console=.7)),
 tv=dict(fog=0,use=dict(sky=.6,teal=.35,root=1.,tv1=.7,tv2=.7,tv3=.8)),
 green=dict(fog=700,col=[.11,.018,.010],use=dict(sky=.8,house=.5,jars=1.,bolt=.0)))[name]
if len(sys.argv)>5: C['use'].update(json.loads(sys.argv[5]))
import os
mk=f'/root/v3/city/M_{name}.exr'
if os.path.exists(mk):
    ch={k:v for p in OpenEXR.File(mk,separate_channels=True).parts for k,v in p.channels.items()}; g=lambda s:np.asarray(ch[[k for k in ch if s in k][0]].pixels,np.float32); mi=cv2.resize(g('Object Index').reshape(g('Object Index').shape[:2]),(W,H),interpolation=cv2.INTER_NEAREST); z=cv2.resize(g('Denoising Depth').reshape(g('Denoising Depth').shape[:2]),(W,H),interpolation=cv2.INTER_NEAREST); ix=np.round(mi)
water=ix==1; sky=(z>1200)|(z<=0); zz=np.where(sky,0,z); y=np.linspace(0,1,H)[:,None]
if C['fog']:
    T=np.exp(-np.clip(zz-25,0,None)/C['fog']); yy=np.clip((2*hz-y)*H,0,H-1).astype(int).repeat(W,1); zr=np.where(sky,0,z)[yy,np.arange(W)[None].repeat(H,0)]; T=np.where(water,np.exp(-np.clip(zr-25,0,None)/C['fog']),T)[...,None].astype(np.float32); low=np.exp(-((y-hz)/.16)**2)[...,None]
    for n in L: L[n]=L[n]*(T if n=='sky' else .4+.6*T)
    L['sky']=L['sky']+np.float32(C['col'])*(1-T)*(.5+.8*low).astype(np.float32)
S=4.
if outd!='-':
    for n,c in L.items():
        g=1.; e=np.sqrt(np.clip(c/S,0,1))*255+np.random.default_rng(1).uniform(-.5,.5,c.shape); e=e.clip(0,255).round().astype(np.uint8)[...,::-1]
        lowres=n not in('sky',) and name in('hero','end','mono') and n in('caret','front'); q=94
        cv2.imwrite(f'{outd}/{name}_{n}.webp',e,[cv2.IMWRITE_WEBP_QUALITY,q]); h=cv2.resize(e,(W//2,H//2),interpolation=cv2.INTER_AREA); cv2.imwrite(f'{outd}/m/{name}_{n}.webp',h,[cv2.IMWRITE_WEBP_QUALITY,92])
    w=cv2.GaussianBlur(water.astype(np.float32)*255,(0,0),W/2400); dd=np.clip(np.where(sky,1,z/160),0,1).astype(np.float32)*255; m=np.stack([0*dd,cv2.GaussianBlur(dd,(0,0),2),w],-1).clip(0,255).astype(np.uint8)
    m2=cv2.resize(m,(1920,1200),interpolation=cv2.INTER_AREA); cv2.imwrite(f'{outd}/{name}_mask.webp',m2,[cv2.IMWRITE_WEBP_QUALITY,101]); cv2.imwrite(f'{outd}/m/{name}_mask.webp',m2,[cv2.IMWRITE_WEBP_QUALITY,101])
t=np.zeros_like(L['sky']); 
for n,k in C['use'].items():
    if n in C.get('hot',[]):
        for c in range(3): t=t+L[n][...,c:c+1]*np.float32(RED)*k
    else: t=t+L[n]*k
cv2.imwrite(prev,film(t)[...,::-1],[1,94]); print(name,{k:[round(float(np.percentile(v,q)),3) for q in(50,90,99)] for k,v in L.items()})
