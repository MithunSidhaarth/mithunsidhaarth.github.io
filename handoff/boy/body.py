# anatomical body (MakeHuman, CC0) -> shaped, posed by IK, animated rest->seated. Person frame: faces +Y, Z up, metres, seat centre at origin
import numpy as np,json
D='/root/mh/f/'; T=np.load('/root/mh/pk/makehuman/data/targets.npz')
V=[];F=[];G={};g='';VG={}
for l in open(D+'base.obj'):
    if l.startswith('v '): V.append([float(q) for q in l.split()[1:4]])
    elif l.startswith('g '): g=l.split()[1]
    elif l.startswith('f '): f=[int(q.split('/')[0])-1 for q in l.split()[1:]]; G.setdefault(g,[]).append(f)
V=np.array(V)
def tg(n,w):
    k='targets/'+n; V[T[k+'.index']]+=T[k+'.vector'].astype(float)*(w*(1e-3 if T[k+'.vector'].dtype.kind=='i' else 1))
M='macrodetails/'
tg(M+'caucasian-male-young',.5); tg(M+'asian-male-young',.3); tg(M+'african-male-young',.2)
tg(M+'universal-male-young-averagemuscle-averageweight',.70); tg(M+'universal-male-young-maxmuscle-minweight',.15); tg(M+'universal-male-young-averagemuscle-minweight',.15)
P0=np.stack([-V[:,0],V[:,2],V[:,1]],1)*.1
S=json.load(open(D+'default.mhskel')); B=S['bones']; J={k:P0[v].mean(0) for k,v in S['joints'].items()}
W=json.load(open(D+'default_weights.mhw'))['weights']; names=list(B); ni={n:i for i,n in enumerate(names)}
order=[]; 
def vis(n):
    if n in order: return
    if B[n]['parent']: vis(B[n]['parent'])
    order.append(n)
[vis(n) for n in names]
WM=np.zeros((len(P0),len(names)),np.float32)
for n,l in W.items():
    for i,w in l: WM[int(i),ni[n]]+=w
s=WM.sum(1); bad=s<1e-6; WM[bad,ni['root']]=1; WM/=WM.sum(1)[:,None]
H={n:J[B[n]['head']] for n in names}; TL={n:J[B[n]['tail']] for n in names}
feet=P0[sorted({i for f in G['body'] for i in f})]; print('height',np.ptp(feet[:,2]),'foot z',feet[:,2].min())
def rx(a): c,s=np.cos(a),np.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def ry(a): c,s=np.cos(a),np.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def rz(a): c,s=np.cos(a),np.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1]])
r=np.radians; nrm=lambda v: v/np.linalg.norm(v)
def frame(d,h): d=nrm(d); h=nrm(h-d*(h@d)); return np.stack([d,h,np.cross(d,h)],1)
def pose(Q):
    """Q: dict of settings -> global rotation and head position for each bone"""
    R={};X={}
    def place(n):
        p=B[n]['parent']
        if p is None: X[n]=Q['root']; return np.eye(3)
        X[n]=X[p]+R[p]@(H[n]-H[p]); return R[p]
    sides=(('L',-1),('R',1))
    for n in order:
        Rp=place(n); loc=Q['loc'].get(n); R[n]=Rp@loc if loc is not None else Rp
        for sd,sg in sides:
            if n=='upperleg01.'+sd: limb(R,X,n,'upperleg',['upperleg01.','upperleg02.'],['lowerleg01.','lowerleg02.'],sd,H['lowerleg01.'+sd],H['foot.'+sd],Q['ank'+sd],Q['kpole'+sd],np.array([1.,0,0]))
            if n=='upperarm01.'+sd: limb(R,X,n,'arm',['upperarm01.','upperarm02.'],['lowerarm01.','lowerarm02.'],sd,H['lowerarm01.'+sd],H['wrist.'+sd],Q['wri'+sd],Q['epole'+sd],None)
            if n==('foot.'+sd): R[n]=Q['footR'+sd]
            if n==('wrist.'+sd): R[n]=R[n]@Q['handR'+sd]
            if n in FIX: R[n]=FIX[n]
    return R,X
FIX={}
def limb(R,X,n,kind,up,lo,sd,k0,e0,tgt,pole,hinge):
    h0=H[n]; a=X[n]; l1=np.linalg.norm(k0-h0); l2=np.linalg.norm(e0-k0); v=tgt-a; d=min(np.linalg.norm(v),(l1+l2)*.995); v=nrm(v)
    c=(l1*l1+d*d-l2*l2)/(2*l1*d); s=np.sqrt(max(0,1-c*c)); p=nrm(pole-v*(pole@v)); k=a+v*(l1*c)+p*(l1*s); e=a+v*d
    h_rest=hinge if hinge is not None else nrm(np.cross(k0-h0,e0-k0)); h_new=nrm(np.cross(k-a,e-k))
    if hinge is not None and h_new@np.array([1.,0,0])*1<0 and False: h_new=-h_new
    if hinge is not None: h_rest=nrm(np.cross(np.array([0,1.,0]),k0-h0))*1.; h_new=nrm(np.cross(p,k-a)); 
    U=frame(k-a,h_new)@frame(k0-h0,h_rest).T; L=frame(e-k,h_new)@frame(e0-k0,h_rest).T
    for q in up: FIX[q+sd]=U
    for q in lo: FIX[q+sd]=L
    R[n]=U
def skin(R,X,P,WM):
    O=np.zeros_like(P)
    for n in names:
        w=WM[:,ni[n]]; m=w>1e-5
        if m.any(): O[m]+=w[m,None]*((P[m]-H[n])@R[n].T+X[n])
    return O
