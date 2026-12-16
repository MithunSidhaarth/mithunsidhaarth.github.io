# bake one clothed, seated person with simulated cloth -> person.npz
import os; exec(open('/root/v3/city/head.py').read().split("def sit():")[0].replace("W,H,S=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]); out=sys.argv[4]","W=H=S=1; out=''"))
before=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath='/tmp/three/examples/models/gltf/Xbot.glb'); new=[o for o in bpy.data.objects if o not in before]
arm=[o for o in new if o.type=='ARMATURE'][0]; arm.animation_data_clear(); P=arm.pose.bones
for b in P: b.rotation_mode='XYZ'; b.rotation_euler=(0,0,0); b.location=(0,0,0)
pre='mixamorig:' if 'mixamorig:Hips' in P else 'mixamorig'
def rot(n,x=0,y=0,z=0): P[pre+n].rotation_euler=(rad(x),rad(y),rad(z))
rot('LeftUpLeg',-84,0,5); rot('RightUpLeg',-84,0,-5); rot('LeftLeg',88); rot('RightLeg',80); rot('Spine',10); rot('Spine1',9); rot('Spine2',8); rot('Neck',2); rot('Head',-4,7,0)
for n,a in zip(('LeftArm','RightArm','LeftForeArm','RightForeArm'),((0,0,-82),(0,0,82),(-42,0,8),(-42,0,-8))): rot(n,*a)
bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); V=[];F=[];C=[];n=0
cls=lambda s: 1 if any(k in s for k in('Spine','Shoulder','Arm')) else 2 if any(k in s for k in('Hips','UpLeg','Leg')) and 'Toe' not in s else 3 if 'Head' in s or 'Neck' in s else 4 if 'Hand' in s else 5
for o in new:
    if o.type!='MESH' or 'sphere' in o.name.lower(): continue
    g={v.index:v.name for v in o.vertex_groups}; C+=[cls(g[max(v.groups,key=lambda q:q.weight).group]) if v.groups else 1 for v in o.data.vertices]
    e=o.evaluated_get(dg); me=e.to_mesh(); V+=[o.matrix_world@v.co for v in me.vertices]; F+=[[i+n for i in p.vertices] for p in me.polygons]; n+=len(me.vertices); e.to_mesh_clear()
for o in new: bpy.data.objects.remove(o,do_unlink=True)
V=np.array([tuple(v) for v in V]); C=np.array(C); V=V-[(V[:,0].max()+V[:,0].min())/2,0,V[:,2].min()]; V*=1.36/V[:,2].max(); V=V@rotz(rad(180)).T; cen=V[(np.abs(V[:,0])<.12)&(V[:,2]>.40)&(V[:,2]<.62)]; V[:,1]+=-.21-cen[:,1].min()
from mathutils.kdtree import KDTree
kd=KDTree(len(V)); [kd.insert(v,i) for i,v in enumerate(V)]; kd.balance()
def mesh(name,V,F):
    me=bpy.data.meshes.new(name); me.from_pydata(np.asarray(V).tolist(),[],F); me.update(); o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; return o
def ev(o):
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me=e.to_mesh(); v=np.array([tuple(o.matrix_world@q.co) for q in me.vertices]); nn=np.array([tuple(q.normal) for q in me.vertices]); f=[list(p.vertices) for p in me.polygons]; e.to_mesh_clear(); return v,nn,f
b=mesh('body',V,F); m=b.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=.013; s=b.modifiers.new('s','SMOOTH'); s.iterations=6; BV,BN,BFc=ev(b); bpy.data.objects.remove(b,do_unlink=True)
BC=np.array([C[kd.find(v)[1]] for v in BV]); print('body',len(BV),np.bincount(BC))
body=mesh('body',BV-BN*.006,BFc); body.modifiers.new('c','COLLISION'); body.collision.thickness_outer=.004; body.collision.cloth_friction=12
seat=mesh('seat',[(-.23,-.26,.43),(.23,-.26,.43),(.23,.22,.43),(-.23,.22,.43),(-.23,-.26,.40),(.23,-.26,.40),(.23,.22,.40),(-.23,.22,.40)],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]); seat.modifiers.new('c','COLLISION'); seat.collision.thickness_outer=.004
def garment(name,keep,off,shrink,zcut=None):
    ok=np.isin(BC,keep)
    if zcut: ok&=zcut(BV)
    f=[q for q in BFc if all(ok[i] for i in q)]; u=sorted({i for q in f for i in q}); mp={i:k for k,i in enumerate(u)}; g=mesh(name,BV[u]+BN[u]*off,[[mp[i] for i in q] for q in f])
    s=g.modifiers.new('s','SMOOTH'); s.iterations=10; c=g.modifiers.new('cl','CLOTH'); t=c.settings; t.quality=7; t.mass=.35; t.tension_stiffness=18; t.compression_stiffness=14; t.shear_stiffness=8; t.bending_stiffness=.35; t.shrink_min=shrink; t.shrink_max=shrink; t.air_damping=2; cs=c.collision_settings; cs.collision_quality=3; cs.distance_min=.004; cs.use_self_collision=True; cs.self_distance_min=.004; return g
top=garment('top',[1,2],.030,-.16,lambda v:(v[:,2]>.50)&((v[:,2]>.62)|(np.abs(v[:,1]+.06)<.22))&((v[:,1]<.17)|(v[:,2]>.60)))
leg=garment('leg',[2],.014,-.07,lambda v:v[:,2]>.07)
for f in range(1,36): sc.frame_set(f)
out={}
for g in(top,leg):
    m=g.modifiers.new('sol','SOLIDIFY'); m.thickness=.006; s=g.modifiers.new('sub','SUBSURF'); s.levels=1; v,_,f=ev(g); out[g.name+'_v']=v.astype('f4'); out[g.name+'_f']=np.array([q if len(q)==4 else q+[q[-1]] for q in f],'i4'); print(g.name,len(v),v.min(0),v.max(0))
ok=np.isin(BC,[3,4,5])|((BC==2)&(BV[:,2]<.12)); f=[q for q in BFc if all(ok[i] for i in q)]; u=sorted({i for q in f for i in q}); mp={i:k for k,i in enumerate(u)}; out['skin_v']=BV[u].astype('f4'); out['skin_f']=np.array([[mp[i] for i in q] for q in f if len(q)==4],'i4')
H_=BV[BC==3]; T_=H_[H_[:,2]>H_[:,2].max()-.21]; out['head']=np.array([T_.min(0),T_.max(0)]); print('head',out['head']); np.savez('/root/v3/city/person.npz',**out)
