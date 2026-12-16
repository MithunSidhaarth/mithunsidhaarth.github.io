# quick composite of a close-up: every layer summed at a typical light mix
import sys; sys.path.insert(0,'/root/v3/city'); from film import *
L,z,ix=load(sys.argv[1]); print(list(L),z.shape); g=dict(a.split('=') for a in sys.argv[3:]); s=sum(float(g.get(n,1))*c for n,c in L.items()); s=s/np.percentile(s,99.0)*1.1; o=np.clip(s/(1+s*.35),0,1)**(1/2.2); cv2.imwrite(sys.argv[2],(o[...,::-1]*255).clip(0,255).astype('uint8'),[1,94])
