import sys; sys.path.insert(0,'/root/ldr'); from film import film; import numpy as np; from PIL import Image
d=np.load('/root/ldr/set_t.npz'); a=d['amb'].astype('f4'); s=d['scr'].astype('f4'); print(np.percentile(a,[50,90,99]),np.percentile(s,[50,90,99]))
t=a*.18/np.percentile(a,70)*.55+np.minimum(s*float(sys.argv[1]),2)*np.float32([.9,.75,.6])
Image.fromarray(film(t,1.)).save('/root/ldr/set_t.jpg',quality=92)
