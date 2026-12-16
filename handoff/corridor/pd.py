import sys; sys.path.insert(0,'/root/ldr'); from film import *; from PIL import Image
L,z,ix=load('/root/ldr/dc_t.exr'); A=[np.asarray(p.channels['ViewLayer.Combined.A'].pixels,'f4') for p in OpenEXR.File('/root/ldr/dc_t.exr',separate_channels=True).parts if 'ViewLayer.Combined.A' in p.channels][0]; H,W=z.shape; A=A.reshape(H,W,1)
np.savez('/root/ldr/dc_t.npz',A=A,**L); R=np.float32([1,.045,.016]); d=np.load('/root/ldr/dr_t.npz'); im=[]
for w in(.15,6):
    t=d['amb'].astype('f4')*3; c=L["amb"]*.35
    for k in range(6): q=np.clip(w-k,0,1); t=t+d[f's{k}'].astype('f4').mean(-1,keepdims=True)*q*R; c=c+L[f's{k}'].mean(-1,keepdims=True)*q*R
    im.append(film((t*(1-A)+c*1.2)*1.4*(4 if w<1 else 1)))
Image.fromarray(np.vstack(im)).save('/root/ldr/dr_t.jpg',quality=90)
