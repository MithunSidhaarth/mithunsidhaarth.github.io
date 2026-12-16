# layered EXR -> denoised light layers (jpg, sqrt encoded) + mask + preview
import OpenEXR,numpy as np,cv2,sys,json,pyoidn
src,outd,tag=sys.argv[1:4]; opt=json.loads(sys.argv[4]) if len(sys.argv)>4 else {}
ch={k:v for p in OpenEXR.File(src,separate_channels=True).parts for k,v in p.channels.items()}; keys=list(ch)
def get(sub,comps='RGB'): return np.ascontiguousarray(np.stack([np.asarray(ch[[x for x in keys if x.endswith(sub+'.'+c)][0]].pixels,np.float32) for c in comps],-1))
alb=get('Denoising Albedo'); nrm=get('Denoising Normal','XYZ'); H,W=alb.shape[:2]; dev=pyoidn.Device(); dev.commit()
def dn(c):
    c=np.ascontiguousarray(np.nan_to_num(c)); out=np.zeros_like(c); f=pyoidn.Filter(dev,'RT')
    for n,a in(('color',c),('albedo',alb),('normal',nrm),('output',out)): f.set_image(n,a,pyoidn.OIDN_FORMAT_FLOAT3,W,H)
    f.set_bool('hdr',True); f.commit(); f.execute(); return out
z=np.asarray(ch[[k for k in keys if 'Denoising Depth' in k][0]].pixels,np.float32).reshape(H,W); ix=np.asarray(ch[[k for k in keys if 'Object Index' in k or 'IndexOB' in k][0]].pixels,np.float32).reshape(H,W)
names=[k.split('Combined_')[1][:-2] for k in keys if 'Combined_' in k and k.endswith('.R')]; y=np.linspace(0,1,H)[:,None]; x=np.linspace(0,1,W)[None]
water=ix==1; sky=(z>1200)|(z<=0); fogd=opt.get('fog',260.); zz=np.where(sky,0,z)
# water reflects hazed scenery: mirror the depth about the horizon for a rough reflected distance
hz=opt.get('horizon',.62); T=np.exp(-np.clip(zz-30,0,None)/fogd)
if water.any():
    yy=np.clip((2*hz-y)*H,0,H-1).astype(int).repeat(W,1); zr=np.where(sky,0,z)[yy,np.arange(W)[None].repeat(H,0)]; T=np.where(water,np.exp(-np.clip(zr-30,0,None)/fogd),T)
T=T[...,None]; sx,sy=opt.get('sun',[.545,.60]); fcol=np.array(opt.get('fogcol',[.030,.026,.034])); scol=np.array(opt.get('suncol',[1.0,.30,.085]))
d2=((x-sx)*1.6)**2+np.where(y<hz,(y-sy),(2*hz-y-sy))**2; sunw=np.exp(-d2*9)[...,None]
S=4.; lay={}
for n in names:
    c=dn(get('Combined_'+n))
    if n=='sky':
        ray=None
        c=c*T+(fcol+scol*sunw*opt.get('sunamt',.30))*(1-T)
        # light shafts: radial smear of the bright sky from the sun point
        s=cv2.resize(np.clip(c-.35,0,3)*(y<hz)[...,None],(W//4,H//4),interpolation=cv2.INTER_AREA).astype(np.float32); acc=np.zeros_like(s); cx,cy=sx*W/4,sy*H/4
        for i in range(48): k=1+i*.022; acc+=cv2.warpAffine(s,np.float32([[k,0,cx*(1-k)],[0,k,cy*(1-k)]]),(W//4,H//4))*(.962**i)
        c=c+cv2.resize(cv2.GaussianBlur(acc/26,(0,0),3),(W,H))*opt.get('rays',.5)*np.where(water,.35,1)[...,None]
    else:
        c=c*(.45+.55*T); s=cv2.resize(np.minimum(c,5),(W//4,H//4),interpolation=cv2.INTER_AREA); c=c+cv2.resize(sum(w*cv2.GaussianBlur(s,(0,0),W/4*r) for r,w in((.03,.05),(.10,.09))),(W,H))
    c=c*np.array(opt.get('gain',{}).get(n,[1,1,1]),np.float32); lay[n]=c.astype(np.float32); e=np.sqrt(np.clip(c/S,0,1))*255+np.random.default_rng(1).uniform(-.5,.5,c.shape); cv2.imwrite(f'{outd}/{tag}_{n}.jpg',e.clip(0,255).round().astype(np.uint8)[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,opt.get('q',90)])
w=cv2.GaussianBlur(water.astype(np.float32)*255,(0,0),1.0); dd=np.clip(np.where(sky,1,z/160),0,1)*255
cv2.imwrite(f'{outd}/{tag}_mask.jpg',np.stack([0*dd,cv2.GaussianBlur(dd.astype(np.float32),(0,0),2),w],-1).clip(0,255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,90])
t=sum(lay.values())*opt.get('exp',1.2); s=cv2.resize(np.clip(t-.6,0,6),(W//4,H//4),interpolation=cv2.INTER_AREA); t=t+cv2.resize(cv2.GaussianBlur(s,(0,0),W/4*.02)*.25+cv2.GaussianBlur(s,(0,0),W/4*.07)*.2,(W,H)); t=np.clip((t*(2.51*t+.03))/(t*(2.43*t+.59)+.14),0,1)
cv2.imwrite(f'{outd}/{tag}_preview.jpg',(t**(1/2.2) if opt.get('gamma',True) else t)[...,::-1]*255,[cv2.IMWRITE_JPEG_QUALITY,92]); print({n:round(float(np.percentile(v,99)),3) for n,v in lay.items()})
