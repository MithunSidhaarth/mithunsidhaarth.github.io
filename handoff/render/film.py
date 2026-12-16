# layered EXR -> denoised light layers, mask, and a preview graded like exposed film
import OpenEXR,numpy as np,cv2,sys,json,pyoidn
cv2.setNumThreads(2)
def load(src):
    import os
    halves=[src.replace('.exr',s+'.exr') for s in('_L','_R')]
    class Ch:
        def __init__(s,p): s.pixels=p
    def rd(p): return {k:v.pixels for q in OpenEXR.File(p,separate_channels=True).parts for k,v in q.channels.items()}
    if all(os.path.exists(h) for h in halves): a,b=rd(halves[0]),rd(halves[1]); ch={k:Ch(np.concatenate([a.pop(k),b.pop(k)],1)) for k in list(a)}
    else: ch={k:Ch(v) for k,v in rd(src).items()}
    keys=list(ch)
    get=lambda sub,comps='RGB': np.ascontiguousarray(np.stack([np.asarray(ch[[x for x in keys if x.endswith(sub+'.'+c)][0]].pixels,np.float32) for c in comps],-1))
    alb=get('Denoising Albedo'); nrm=get('Denoising Normal','XYZ'); H,W=alb.shape[:2]; dev=pyoidn.Device(); dev.commit()
    def dn(c):
        c=np.ascontiguousarray(np.nan_to_num(c)); out=np.zeros_like(c); f=pyoidn.Filter(dev,'RT')
        for n,a in(('color',c),('albedo',alb),('normal',nrm),('output',out)): f.set_image(n,a,pyoidn.OIDN_FORMAT_FLOAT3,W,H)
        f.set_bool('hdr',True); f.commit(); f.execute(); return out
    z=np.asarray(ch[[k for k in keys if 'Denoising Depth' in k][0]].pixels,np.float32).reshape(H,W); ix=np.asarray(ch[[k for k in keys if 'Object Index' in k or 'IndexOB' in k][0]].pixels,np.float32).reshape(H,W)
    names=[k.split('Combined_')[1][:-2] for k in keys if 'Combined_' in k and k.endswith('.R')]
    return {n:dn(get('Combined_'+n)) for n in names},z,ix
def film(t,exp=1.,sat=1.,grain=1.,seed=1):
    H,W=t.shape[:2]; t=t.astype(np.float32)*exp; s=cv2.resize(np.minimum(t,14),(W//4,H//4),interpolation=cv2.INTER_AREA); G=lambda a,r:cv2.GaussianBlur(a,(0,0),W/4*r)
    hot=np.clip(s-.8,0,None); t=t+cv2.resize(G(s,.004)*.10+G(s,.016)*.05+G(s,.06)*.035,(W,H)); hal=cv2.resize(G(hot.mean(-1,keepdims=True).repeat(3,-1),.0045),(W,H)); t+=hal*np.float32([.30,.055,.012])
    # path to white: channels bleed into each other as they clip, the way dye layers do
    M=np.float32([[.90,.035,.02],[.06,.885,.055],[.04,.09,.87]]); t=t@M.T
    l=np.log2(np.maximum(t,1e-6)/.18); x=np.clip((l+8.2)/(8.2+5.2),0,1); y=1/(1+np.exp(-(x-.615)*11.5)); y0,y1=1/(1+np.exp(.615*11.5)),1/(1+np.exp(-.385*11.5)); y=(y-y0)/(y1-y0)
    g=y.mean(-1,keepdims=True); y=g+(y-g)*1.28*sat; y=y+np.float32([-.006,.002,.010])*(1-y)**4+np.float32([.012,.004,-.012])*y*(1-y)
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32); r=((xx/W-.5)**2*1.5+(yy/H-.5)**2)[...,None]; y=y*(1-.75*r)
    n=np.random.default_rng(seed).normal(size=(H,W,3)).astype(np.float32); n=cv2.GaussianBlur(n,(0,0),.65)*1.6; n=n.mean(-1,keepdims=True)*.8+n*.35; y=y+n*.021*grain*(.35+1.3*np.sqrt(np.clip(y,0,1))*(1-np.clip(y,0,1)))
    return (np.clip(y,0,1)*255).round().astype(np.uint8)
