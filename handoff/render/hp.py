import sys; from film import *
src,out=sys.argv[1:3]; L,z,ix=load(src); RED=np.float32([1.,.050,.018]); print({k:[round(float(np.percentile(v,q)),4) for q in(50,90,99.5)] for k,v in L.items()})
t=L['sky']*float(sys.argv[3]); 
for i in range(5):
    for c in range(3): t=t+L['l%d'%i][...,c:c+1]*RED*float(sys.argv[4])
cv2.imwrite(out,film(t,1.)[...,::-1],[1,94])
t=L['sky']*float(sys.argv[3])
for k in(0,1,2): t=t+L['l0'][...,k:k+1]*RED*float(sys.argv[4])
cv2.imwrite(out.replace('.jpg','_b.jpg'),film(t,1.3)[...,::-1],[1,94])
