# python3 head_web.py set -> img/head/set_layer.jpg : 25 heads stacked, graded like the rest of him
import sys,json,os; sys.path.insert(0,'/root/v3/city'); src=open('/root/v3/city/person_web.py').read()
import numpy as np
s=sys.argv[1]; J0=json.load(open(f'/root/v3/city/heads/{s}.json')); D2='/home/claude/site4/img/head/'; os.makedirs(D2,exist_ok=True); x0,y0,w_,h_=J0['box']; w,h=J0['px']
# the close-up's own background depth behind the head, with the old head filled in
pre=src[:src.index("L,z,ix=load(")]; exec(pre)
def chans(p): ch={k:v for q in OpenEXR.File(p,separate_channels=True).parts for k,v in q.channels.items()}; return lambda n:(lambda a:np.asarray(a,np.float32).reshape(a.shape[:2]))(ch[[k for k in ch if n in k][0]].pixels)
g0=chans(f'/root/v3/city/NM_{s}.exr'); Z=g0('Denoising Depth'); I=np.round(g0('Object Index')); X0,Y0=round(x0*6000)-round(.41*6000),round(y0*3750)-round(.62*3750); zc=Z[Y0:Y0+h,X0:X0+w].copy(); ic=I[Y0:Y0+h,X0:X0+w].copy(); bad=(ic==2)
bg=np.where(bad,np.nan,zc); col=np.nanmedian(bg,axis=1); col=np.where(np.isnan(col),np.nanmedian(bg),col); zc=np.where(bad,col[:,None],zc); ic=np.where(bad,1,ic)
body=src[src.index("UP={"):src.index("for n,c in L.items():\n    e=")].replace("person_web","head_web"); out={}; al=[]
body=body.replace("y=(.62+.38*(np.arange(H)+.5)/H)[:,None]","y=(y0+h_*(np.arange(H)+.5)/H)[:,None]").replace("(.41+.18*(np.arange(W)+.5)/W)","(x0+w_*(np.arange(W)+.5)/W)")
assert 'y0+h_' in body and 'x0+w_' in body
import io,contextlib
for i in range(25):
    L,z,ix=load(f'/root/v3/city/heads/{s}_{i:02d}.exr'); H,W=z.shape; a=chans(f'/root/v3/city/heads/{s}_a{i:02d}.exr')('Combined.A') if True else 0; a=np.clip(a,0,1); al.append(a)
    z=np.where(a>.5,9.9,zc); ix=np.where(a>.5,2.,ic); tot=0
    with contextlib.redirect_stdout(io.StringIO()): exec(body)
    for n,c in L.items(): out.setdefault(n,[]).append((np.sqrt(np.clip(c/4.,0,1))*255+np.random.default_rng(1).uniform(-.5,.5,c.shape)).clip(0,255).round().astype(np.uint8))
tot=0
for n,v in out.items(): p=D2+f'{s}_{n}.jpg'; Image.fromarray(np.concatenate(v)).save(p,quality=91,subsampling=0,optimize=True); tot+=os.path.getsize(p)
p=D2+f'{s}_a.jpg'; Image.fromarray(np.repeat((np.concatenate(al)*255).round().astype(np.uint8)[...,None],3,2)).save(p,quality=90); json.dump(dict(box=J0['box'],px=J0['px']),open(D2+s+'.json','w')); print(s,'heads',round(tot/1e6,2),'MB')
