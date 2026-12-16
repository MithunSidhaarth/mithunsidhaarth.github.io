# the hood: sewn to the neckline, starts up, falls down his back
import sys; sys.path.insert(0,'/root/boy'); import bpy,numpy as np,time
src=sys.argv[1]; z=dict(np.load(src)); V=z['hoodie_v'].astype(float); F=z['hoodie_f']; Rr=z['hoodie_r']; A=z['hoodie_a']
e=np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,3]],F[:,[3,0]]]),1); ue,ct=np.unique(e,axis=0,return_counts=True); be=ue[ct==1]; adj={}
for a,b in be: adj.setdefault(a,[]).append(b); adj.setdefault(b,[]).append(a)
loops=[];seen=set()
for s in adj:
    if s in seen: continue
    l=[s]; seen.add(s)
    while True:
        nx=[q for q in adj[l[-1]] if q not in seen]
        if not nx: break
        l.append(nx[0]); seen.add(nx[0])
    loops.append(l)
loops.sort(key=lambda l:-Rr[l][:,2].mean()*(len(l)>20)); nk=loops[0]; print([ (len(l),Rr[l][:,2].mean().round(2)) for l in loops])
P=V[nk]; c=P.mean(0); rr=Rr[nk]; rc=rr.mean(0); ang=np.arctan2(rr[:,0]-rc[0],-(rr[:,1]-rc[1])) # 0 = nape
o_=np.argsort(ang); ang=ang[o_]; P=P[o_]
M,Nn=61,30; s=np.linspace(-1,1,M); th=s*2.75; neck=np.stack([np.interp(th,ang,P[:,k],period=2*np.pi) for k in range(3)],1)
n=np.array([0,0,1.]); up=np.array([0,-.12,1.]); up/=np.linalg.norm(up); back=np.array([0,-1.,0])
# rows climb from the neckline up and over the back of the head, pattern like a real hood: two panels closed along the middle
t=np.linspace(0,1,Nn); G=np.zeros((Nn,M,3)); hw=np.abs(neck[:,0]-c[0]).max()
for i,ti in enumerate(t):
    w=1+1.35*np.sin(np.pi*min(ti*1.15,1.)*.60); 
    closing=np.clip((ti-.70)/.30,0,1)**1.6
    q=neck.copy(); dx=q[:,0]-c[0]; dy=q[:,1]-c[1]
    q[:,0]=c[0]+dx*w*(1-closing*.93); q[:,1]=c[1]+dy*(1+.35*ti)-.10*ti-.06*np.sin(ti*np.pi); q[:,2]=neck[:,2]*(1-ti)+c[2]*ti+ti*.34; G[i]=q
ax=np.deg2rad(-58); cs,sn=np.cos(ax),np.sin(ax)
# laid back around the nape so gravity finishes it
piv=neck[M//2]
for i,ti in enumerate(t):
    k=np.deg2rad(62)*np.clip(ti*2.2,0,1); d=G[i]-piv; G[i]=piv+np.stack([d[:,0],d[:,1]*np.cos(k)-d[:,2]*np.sin(k),d[:,1]*np.sin(k)+d[:,2]*np.cos(k)],1) if True else G[i]
f=[[i*M+j,i*M+j+1,(i+1)*M+j+1,(i+1)*M+j] for i in range(Nn-1) for j in range(M-1)]
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.frame_end=70
def mesh(n_,v,f_): me=bpy.data.meshes.new(n_); me.from_pydata(np.asarray(v).tolist(),[],[list(dict.fromkeys(map(int,q))) for q in f_]); o=bpy.data.objects.new(n_,me); sc.collection.objects.link(o); bpy.context.view_layer.objects.active=o; return o
def col(o,t): o.modifiers.new('c','COLLISION'); o.collision.thickness_outer=t; o.collision.cloth_friction=25; o.collision.damping=.8
# collide with his back and his bare neck and head
vv=V; bx=np.abs(vv[:,0])<.5; k_=(vv[:,2]>c[2]-.42)&(vv[:,1]<c[1]+.12)&(np.abs(vv[:,0])<.28); col(mesh('top',vv,F[k_[F].all(1)]),.006); bv=z['body_v']; bf=z['body_f']; ok=(bv[:,2]>c[2]-.06)&(z['rest'][:,2]>z['headH'][2]-.13)&(np.abs(z['rest'][:,0])<.14); col(mesh('head',bv,bf[ok[bf].all(1)]),.006)
h=mesh('hood',G.reshape(-1,3),f); g=h.vertex_groups.new(name='pin'); g.add(list(range(M)),1.,'REPLACE'); g.add(list(range(M,2*M)),.5,'REPLACE')
m=h.modifiers.new('cl','CLOTH'); q=m.settings; q.quality=6; q.mass=.5; q.tension_stiffness=25; q.compression_stiffness=20; q.shear_stiffness=10; q.bending_stiffness=1.2; q.vertex_group_mass='pin'; q.air_damping=3; q.shrink_min=q.shrink_max=-.02; k=m.collision_settings; k.collision_quality=3; k.distance_min=.005; k.use_self_collision=False; k.self_distance_min=.006; m.point_cache.frame_end=70
t0=time.time()
for fr in range(1,48): sc.frame_set(fr); (fr%10==0) and print(fr,round(time.time()-t0),flush=True)
me=h.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); v=np.array([tuple(x.co) for x in me.vertices],'f4'); print('hood',v.min(0).round(2),v.max(0).round(2),'neck',c.round(2),round(time.time()-t0))
z['hood_v']=v; z['hood_f']=np.array(f,'i4'); z['hood_r']=np.stack([np.tile(s*.2,Nn),np.full(M*Nn,-.12),np.repeat(t*.3,M)+HEMZ if False else np.repeat(t*.3,M)+.45],1).astype('f4')
# jeans never show through the hoodie: drop the waistband it covers
jf=z['jeans_f']; jr=z['jeans_r']; fl=z['rest'][z['body_f'].ravel()][:,2].min(); jv=z['jeans_v'].astype(float); n=np.cross(jv[jf[:,2]]-jv[jf[:,0]],jv[jf[:,3]]-jv[jf[:,1]]); Nn_=np.zeros_like(jv); [np.add.at(Nn_,jf[:,k],n) for k in range(4)]; Nn_/=np.linalg.norm(Nn_,axis=1)[:,None]+1e-9; jv-=Nn_*(np.clip((jr[:,2]-(fl+.90))/.03,0,1)*.014)[:,None]; z['jeans_v']=jv.astype('f4')
np.savez(sys.argv[2],**z)
