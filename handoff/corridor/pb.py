import sys; sys.path.insert(0,'/root/ldr'); from film import film; import numpy as np; from PIL import Image
a,l,r,o=[float(x) for x in sys.argv[1:4]]+[sys.argv[4]]
d=np.load(f'/root/ldr/{o}.npz'); A,B,R=[d[k].astype('f4') for k in('amb','lit','red')]
print([np.percentile(q,[50,90,99]).round(4) for q in(A,B,R)])
t=A*a+B*l+np.minimum(R*r,6)*np.float32([1,.05,.018]); Image.fromarray(film(t,1.)).save(f'/root/ldr/{o}.jpg',quality=92)
