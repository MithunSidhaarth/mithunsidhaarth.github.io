# the close-up is also painted into the plates, so nobody else is ever sitting there while it loads
import numpy as np,cv2,glob,os,sys
from PIL import Image
D='/home/claude/site4/img/'; X0,Y0,WX,HY=.41,.62,.18,.38
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
for s in sys.argv[1:] or ['hero','tv','wall','city','mono','green','end']:
    for f in sorted(glob.glob(D+f'fig/{s}_*')):
        l=os.path.basename(f).rsplit('.',1)[0][len(s)+1:]; fg=np.asarray(Image.open(f).convert('RGB'))
        for d in('','m/'):
            p=D+d+f'{s}_{l}.webp'
            if not os.path.exists(p): print('no',p); continue
            b=np.asarray(Image.open(p).convert('RGB')).copy(); H,W=b.shape[:2]; x0,x1,y0=round(X0*W),round((X0+WX)*W),round(Y0*H); w,h=x1-x0,H-y0
            r=cv2.resize(fg,(w,h),interpolation=cv2.INTER_AREA); qx=(np.arange(w)+.5)/w; qy=(np.arange(h)+.5)/h; a=(ss(0,.16,np.minimum(qx,1-qx))[None]*ss(0,.09,qy)[:,None])[...,None]
            if l=='mask': a=(a>.5).astype(np.float32)
            b[y0:,x0:x1]=(b[y0:,x0:x1]*(1-a)+r*a).round().clip(0,255).astype(np.uint8); im=Image.fromarray(b); im.save(p,lossless=True) if l=='mask' else im.save(p,quality=94 if not d else 92,method=4)
    print(s,'ok',flush=True)
