import sys; sys.path.insert(0,'/root/boy'); from seated import *; import bpy,struct,time
from scipy.spatial.transform import Rotation as Ro, Slerp
import sys as _s; PC=_s.argv[2]
N1,N2=2,(34 if PC=='jeans' else 26); NF=N1+N2
R1,X1=pose(Q); loc1={n:(R1[B[n]['parent']].T@R1[n] if B[n]['parent'] else R1[n]) for n in order}
sl={n:Slerp([0,1],Ro.from_matrix([np.eye(3),loc1[n]])) for n in order}
def at(t):
    t=float(np.clip(t,0,1)); t=t*t*(3-2*t); R={};X={}; zup=.30*(1-t)
    for n in order:
        p=B[n]['parent']; l=sl[n](t).as_matrix()
        if p is None: R[n]=l; X[n]=X1[n]+np.array([0,0,zup])
        else: X[n]=X[p]+R[p]@(H[n]-H[p]); R[n]=R[p]@l
    return R,X
fr=[at(1.)]*(NF+1)
def pc2(path,seq):
    with open(path,'wb') as f: f.write(struct.pack('<12siiffi',b'POINTCACHE2\0',1,len(seq[0]),1.,1.,len(seq))); [f.write(s.astype('<f4').tobytes()) for s in seq]
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.frame_start=1; sc.frame_end=NF+1; sc.gravity=(0,0,-9.8)
def mesh(n,V,F):
    me=bpy.data.meshes.new(n); me.from_pydata(np.asarray(V).tolist(),[],[list(map(int,f)) for f in F]); o=bpy.data.objects.new(n,me); sc.collection.objects.link(o); bpy.context.view_layer.objects.active=o; return o
def cache(o,seq):
    p=f'/tmp/{o.name}_{PC}.pc2'; pc2(p,seq); m=o.modifiers.new('mc','MESH_CACHE'); m.cache_format='PC2'; m.filepath=p; m.frame_start=1; m.forward_axis='POS_Y'; m.up_axis='POS_Z'; return m
def compact(F): u=sorted({i for f in F for i in f}); mp={i:k for k,i in enumerate(u)}; return np.array(u),[[mp[i] for i in f] for f in F]
def coll(o,fr_=10,th=.004): o.modifiers.new('c','COLLISION'); o.collision.thickness_outer=th; o.collision.cloth_friction=fr_; o.collision.damping=.6
# body collider
def soft(f):
    # the inside of a bent knee or elbow must not trap cloth
    w=WM[f].mean(0); p=P0[f].mean(0)
    for sd in 'LR':
        a=sum(w[ni[n+sd]] for n in('upperleg01.','upperleg02.')); b_=sum(w[ni[n+sd]] for n in('lowerleg01.','lowerleg02.')); k=H['lowerleg01.'+sd]
        if min(a,b_)>.06 and p[1]<k[1]+.006 and abs(p[2]-k[2])<.09: return False
        a=sum(w[ni[n+sd]] for n in('upperarm01.','upperarm02.')); b_=sum(w[ni[n+sd]] for n in('lowerarm01.','lowerarm02.')); k=H['lowerarm01.'+sd]
        if min(a,b_)>.10 and p[1]>k[1]+.006: return False
    return True
u,bf=compact([f for f in G['body'] if soft(f)]); body=mesh('body',P0[u],bf); cache(body,[skin(R,X,P0[u],WM[u]) for R,X in fr]); coll(body)
if PC=='jeans': # kneecaps, so the denim pulls tight over a real joint
    for sd in 'LR':
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.052,segments=24,ring_count=14); k=bpy.context.object; k.name='knee'+sd; coll(k,4)
        for f,(R,X) in enumerate(fr[:1]):
            d=nrm(nrm(X['lowerleg01.'+sd]-X['upperleg01.'+sd])-nrm(X['foot.'+sd]-X['lowerleg01.'+sd])+1e-9) ; k.location=X['lowerleg01.'+sd]+d*.004+R['lowerleg01.'+sd]@np.array([0,0,-.004]); break
# chair colliders rise in as he sits
def box(n,c,s,hide):
    v=np.array([[a,b,c_] for a in(-.5,.5) for b in(-.5,.5) for c_ in(-.5,.5)])*s+c; o=mesh(n,v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]); m=o.modifiers.new('sb','SUBSURF'); m.subdivision_type='SIMPLE'; m.levels=4; coll(o,14)
    o.location=(0,0,0)
box('seat',(0,-.07,.395),(.40,.40,.03),1); box('rest',(0,.25,.70),(.40,.035,.30),1)
fl=feet[:,2].min()
# ---- garments, cut from a fitted suit in the standing pose
def sub(V,F,A):
    """one level of plain subdivision carrying attributes"""
    E={};V=list(V);A=list(A);F2=[]
    def mid(a,b):
        k=(min(a,b),max(a,b))
        if k not in E: E[k]=len(V); V.append((V[a]+V[b])/2); A.append((A[a]+A[b])/2)
        return E[k]
    for f in F:
        c=len(V); V.append(np.mean([V[i] for i in f],0)); A.append(np.mean([A[i] for i in f],0)); m=[mid(f[i],f[(i+1)%len(f)]) for i in range(len(f))]
        for i in range(len(f)): F2.append([f[i],m[i],c,m[i-1]])
    return np.array(V),F2,np.array(A)
def normals(V,F):
    F=np.array(F); n=np.cross(V[F[:,2]]-V[F[:,0]],V[F[:,3]]-V[F[:,1]]); N=np.zeros_like(V); [np.add.at(N,F[:,k],n) for k in range(4)]; return N/(np.linalg.norm(N,axis=1)[:,None]+1e-9)
def lap(V,F,it,k=.5,keep=None):
    F=np.array(F); e=np.unique(np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,3]],F[:,[3,0]]]),1),axis=0); d=np.bincount(e.ravel(),minlength=len(V))[:,None]
    for _ in range(it):
        s=np.zeros_like(V); np.add.at(s,e[:,0],V[e[:,1]]); np.add.at(s,e[:,1],V[e[:,0]]); W_=V+(s/d-V)*k; V=W_ if keep is None else np.where(keep[:,None],V,W_)
    return V
def garment(name,test,off,opts,pins,shrink,subdiv=1,smooth=6):
    Fg=[f for f in G['helper-tights'] if all(test(P0[i],WM[i]) for i in f)]; u,f=compact(Fg); V=P0[u]; A=WM[u]
    for _ in range(subdiv): V,f,A=sub(V,f,A)
    e=np.sort(np.concatenate([np.array(f)[:,[0,1]],np.array(f)[:,[1,2]],np.array(f)[:,[2,3]],np.array(f)[:,[3,0]]]),1); ue,ct=np.unique(e,axis=0,return_counts=True); bd=np.zeros(len(V),bool); bd[ue[ct==1].ravel()]=True
    V=lap(V,f,smooth,keep=bd); n=normals(V,f); n=lap(n,f,4); V2=V+n/(np.linalg.norm(n,axis=1)[:,None])*off(V,A)[:,None]; V2=lap(V2,f,4,keep=bd); print(name,len(V2),'verts; boundary',bd.sum())
    As=A
    for _ in range(10): # softer joints than the body's, so nothing starts folded through itself
        As=lap(As,f,1)
    S0=skin(*fr[0],V2,As); S0=lap(S0,f,5,keep=bd); o=mesh(name,S0,f); o.shape_key_add(name='Basis'); k_=o.shape_key_add(name='cut'); k_.data.foreach_set('co',V2.astype('f4').ravel()); k_.value=0; pg=o.vertex_groups.new(name='pin'); sg=o.vertex_groups.new(name='shrink')
    pw=pins(V,A); sw=shrink(V,A)
    for i in range(len(V2)):
        if pw[i]>.001: pg.add([i],float(pw[i]),'REPLACE')
        sg.add([i],float(sw[i]),'REPLACE')
    c=o.modifiers.new('cl','CLOTH'); t=c.settings; t.quality=(10 if name=='jeans' else 6); t.vertex_group_mass='pin'; t.pin_stiffness=8; t.vertex_group_shrink='shrink'; t.rest_shape_key=o.data.shape_keys.key_blocks['cut']; cs=c.collision_settings; cs.collision_quality=3; cs.distance_min=.004; cs.use_self_collision=False; cs.self_distance_min=.004; cs.self_friction=8
    for k,v in opts.items(): setattr(t,k,v)
    c.point_cache.frame_start=1; c.point_cache.frame_end=NF+1; return o,V,A,f
armw=lambda A:A[...,[ni[n] for n in names if any(k in n for k in('upperarm','lowerarm','wrist','shoulder0','finger','metacarp'))]].sum(-1)
legw=lambda A:A[...,[ni[n] for n in names if any(k in n for k in('upperleg','lowerleg','foot','toe'))]].sum(-1)
ss=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
wx=abs(H['wrist.L'][0]); HEM=fl+.845; nz=H['neck01'][2]
handw=lambda A:A[...,[ni[n] for n in names if any(k in n for k in('wrist','finger','metacarp'))]].sum(-1)
sleeve=lambda V:np.abs(V[...,0])
SD=int(sys.argv[1]); PC=sys.argv[2]
# hoodie: heavy fleece, long sleeves that stack at the wrist, ribbed cuffs and hem
def hoff(V,A): a=armw(A); cuff=ss(wx-.075,wx-.04,sleeve(V)); hem=1-ss(HEM+.02,HEM+.07,V[:,2])*1.; hem=np.where(a>.4,0,hem); neck=ss(nz-.02,nz+.035,V[:,2])*(1-ss(.10,.16,np.abs(V[:,0]))); return (.034*(1-a)+.030*a)*(1-.78*cuff)*(1-.35*hem)*(1-.55*neck)
def hpin(V,A): neck=ss(nz-.005,nz+.03,V[:,2])*(1-ss(.10,.14,np.abs(V[:,0]))); return np.clip(neck,0,1)
def hshr(V,A): a=armw(A); cuff=ss(wx-.07,wx-.045,sleeve(V)); hem=np.where(a>.4,0,1-ss(HEM+.035,HEM+.065,V[:,2])); return np.clip(np.maximum(cuff,hem),0,1)
if PC=='hoodie': hood=garment('hoodie',lambda p,w:(p[2]>HEM or armw(w)>.5) and abs(p[0])<wx+.004 and p[2]<nz+.05,hoff,dict(mass=.45,tension_stiffness=22,compression_stiffness=16,shear_stiffness=9,bending_stiffness=.8,air_damping=2,shrink_min=-.05,shrink_max=.14),hpin,hshr,SD)
# jeans: straight, a little long, breaking over the shoe
WST=fl+1.03
def joff(V,A): k=1-ss(fl+.10,fl+.62,V[:,2]); w=ss(WST-.05,WST,V[:,2]); return (.013+.012*k)*(1-.6*w)
def jpin(V,A): return ss(WST-.06,WST-.03,V[:,2])
def jshr(V,A): return ss(WST-.06,WST-.03,V[:,2])*.6
if PC=='jeans': jean=garment('jeans',lambda p,w:p[2]<WST and p[2]>fl+.045 and armw(w)<.3 and abs(p[0])<.45,joff,dict(mass=.5,tension_stiffness=40,compression_stiffness=30,shear_stiffness=14,bending_stiffness=.9,air_damping=2,shrink_min=-.055,shrink_max=.03),jpin,jshr,SD)
t0=time.time()
for f in range(1,NF+2): sc.frame_set(f); (f%3==0) and print(f,round(time.time()-t0),flush=True)
dg=bpy.context.evaluated_depsgraph_get(); out={}
for o,V,A,f in[hood if PC=='hoodie' else jean]: e=o.evaluated_get(dg); me=e.to_mesh(); out[o.name+'_v']=np.array([tuple(v.co) for v in me.vertices],'f4'); out[o.name+'_f']=np.array(f,'i4'); out[o.name+'_r']=V.astype('f4'); out[o.name+'_a']=armw(A).astype('f4')
R,X=pose(Q); out['body_v']=skin(R,X,P0,WM).astype('f4'); bb=G['body']; out['body_f']=np.array([list(q)+[q[-1]]*(4-len(q)) for q in bb],'i4'); out['rest']=P0.astype('f4'); out['headR']=R['head']; out['headX']=X['head']; out['headH']=H['head']
for k in('foot.L','foot.R'): out[k+'R']=R[k]; out[k+'X']=X[k]; out[k+'H']=H[k]
hw=WM[:,[ni[n] for n in names if any(k in n for k in('wrist','finger','metacarp'))]].sum(1); out['handw']=hw.astype('f4')
np.savez(f'/root/boy/p_{PC}.npz',**out); print('done',round(time.time()-t0))
