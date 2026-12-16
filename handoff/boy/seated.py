from body import *
# backwards on the chair, left forearm across the backrest, right hand on the knee with the elbow out, chin turned
hipz=.565
Q=dict(root=np.array([0,-.115,hipz+.0]),loc={})
j=H['upperleg01.L']; Q['root']=H['root']-np.array([(H['upperleg01.L'][0]+H['upperleg01.R'][0])/2,(j[1]),j[2]])+np.array([.0,-.09,.505])
L=Q['loc']
L['root']=rx(r(2))@ry(r(2)) if False else np.eye(3)
for n,a in (('spine05',-9),('spine04',-9),('spine03',-8),('spine02',-7),('spine01',-6)): L[n]=rx(r(a))@ry(r(.6))@rz(r(.5))
for n,a,b,c in (('neck01',4,0,0),('neck02',6,0,0),('neck03',7,0,0),('head',13,-1.5,-3)): L[n]=rx(r(a))@ry(r(b))@rz(r(c)) # straight ahead, chin a little up: he is reading his own name
L['clavicle.L']=ry(r(7))@rz(r(0)); L['clavicle.R']=ry(r(-10))
Q['ankL']=np.array([-.385,.21,.112]); Q['ankR']=np.array([.42,.11,.112]); Q['kpoleL']=np.array([-.55,.75,.6]); Q['kpoleR']=np.array([.62,.75,.6])
Q['footRL']=rz(r(34)); Q['footRR']=rz(r(-40))
Q['wriL']=np.array([.02,.30,.895]); Q['epoleL']=np.array([-1.,-.25,.05]); Q['wriR']=np.array([.325,.265,.605]); Q['epoleR']=np.array([1.,-.45,.35])
Q['handRL']=np.eye(3); Q['handRR']=np.eye(3)
