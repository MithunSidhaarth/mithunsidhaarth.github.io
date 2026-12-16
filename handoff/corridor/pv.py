import sys; sys.path.insert(0,'/root/ldr'); from film import *
from PIL import Image
L,z,ix=load(sys.argv[1]); out=sys.argv[2]; W8=eval(sys.argv[3]) if len(sys.argv)>3 else {}
np.savez(sys.argv[1].replace('.exr','.npz'),**{k:v.astype('f2') for k,v in L.items()},z=z.astype('f4'),ix=ix.astype('u1'))
t=sum(L[k]*np.float32(W8.get(k,1.)) for k in L); Image.fromarray(film(t,float(sys.argv[4]) if len(sys.argv)>4 else 1.)).save(out,quality=92); print({k:round(float(v.mean()),4) for k,v in L.items()})
