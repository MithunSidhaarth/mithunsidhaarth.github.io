import OpenEXR,numpy as np,cv2,sys,json,pyoidn
src,outd=sys.argv[1],sys.argv[2]
ch={k:v for p in OpenEXR.File(src,separate_channels=True).parts for k,v in p.channels.items()}
keys=list(ch); 
def get(sub,comps='RGB'):
    r=[]
    for c in comps:
        k=[x for x in keys if x.endswith(sub+'.'+c)]; assert k,(sub,c,keys[:60]); r.append(np.asarray(ch[k[0]].pixels,np.float32))
    return np.ascontiguousarray(np.stack(r,-1))
alb=get('Denoising Albedo'); nrm=get('Denoising Normal','XYZ'); H,W=alb.shape[:2]
dev=pyoidn.Device(); dev.commit()
def dn(c):
    c=np.ascontiguousarray(c); out=np.zeros_like(c); f=pyoidn.Filter(dev,'RT')
    f.set_image('color',c,pyoidn.OIDN_FORMAT_FLOAT3,W,H); f.set_image('albedo',alb,pyoidn.OIDN_FORMAT_FLOAT3,W,H); f.set_image('normal',nrm,pyoidn.OIDN_FORMAT_FLOAT3,W,H); f.set_image('output',out,pyoidn.OIDN_FORMAT_FLOAT3,W,H)
    f.set_bool('hdr',True); f.commit(); f.execute(); return out
z=cv2.imread(src.replace('.exr','_z.png'),-1).astype(np.float32); z=z if z.ndim==2 else z[...,0]; z=z/65535*200
y=np.linspace(0,1,H)[:,None]; fog=1-np.exp(-np.clip(z-22,0,None)/120); fog=np.where(z>198,0,fog)
T=(1-fog)[...,None]; names=['sky','ravel','aeris','provenant','cue','adyu','nirvah','outreachos']
S=4.0
for i,n in enumerate(names):
    c=dn(np.nan_to_num(get('Combined_'+n)))
    if n=='sky':
        t=np.clip(y/.68,0,1)[...,None]; fc=(np.array([.028,.034,.046])*(1-t)+np.array([.15,.125,.115])*t)
        c=c*T+fc*fog[...,None]; gain=1.0
    else:
        c=c*(.35+.65*T); s=cv2.resize(np.minimum(c,6),(W//4,H//4),interpolation=cv2.INTER_AREA)
        b=sum(w*cv2.GaussianBlur(s,(0,0),W/4*r) for r,w in((.008,.10),(.03,.10),(.09,.16))); c=c*.9+cv2.resize(b,(W,H))
        gain=1.0
    print(n,float(np.percentile(c,99.5)),float(c.mean()))
    e=np.sqrt(np.clip(c*gain/S,0,1)); e=(e*255+np.random.default_rng(i).uniform(-.5,.5,e.shape)).clip(0,255).round().astype(np.uint8)
    cv2.imwrite(f'{outd}/l{i}.jpg',e[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,88])
w=cv2.imread(src.replace('.exr','_w.png'),-1); w=w if w.ndim==2 else w[...,0]
w=(w/256).astype(np.uint8) if w.dtype==np.uint16 else w
d=np.clip(z/120,0,1)*255
cv2.imwrite(f'{outd}/mask.jpg',np.stack([0*d,cv2.GaussianBlur(d,(0,0),2),w],-1).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,90])
