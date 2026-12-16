# the door. LAYER=room: the hall with the crowd's shadows but not the crowd. LAYER=crowd: the crowd alone, on nothing
exec(open('/root/ldr/head.py').read()); exec(open('/root/ldr/real.py').read()); exec(open('/root/ldr/wet.py').read())
NS=6; GROUPS=['s%d'%i for i in range(NS)]+['amb']; r_=np.random.default_rng(5); LAYER=os.environ.get('LAYER','room')
DW,DH,DY=6.4,15.5,17.
M['conc']=photo('conc_d','wall.concrete',4.2,(.40,.40,.39),dirt=.9,seed=3.3,streak=1.1,wet=.5); M['steel']=photo('steel_d','wall.plaster-clay',1.6,(.12,.11,.105),dirt=.7,rough=.6,streak=1.,metal=.7,seed=2.)
hw=11.
for s in(-1,1):
    box('conc',(s*(DW/2+8),DY+1.,11),(16,2.,26)); box('conc',(s*(hw+.5),2,11),(1,44,26))
    for y in np.arange(-14,DY,5.2): box('conc',(s*(hw-.55),y,11),(1.1,1.3,26)); box('steel',(s*(hw-1.13),y,2.4),(.06,1.1,.5))
    box('conc',(s*(hw-1.2),2,8.2),(2.6,44,.5)); [rod('steel',(s*(hw-2.45),y,8.4),(s*(hw-2.45),y,9.5),.03,6) for y in np.arange(-14,DY,1.3)]; [rod('steel',(s*(hw-2.45),-14,8.4+q),(s*(hw-2.45),DY,8.4+q),.03,6) for q in(.55,1.1)]
    rod('rust',(s*(hw-1.3),-14,6.6),(s*(hw-1.3),DY,6.6),.16,16); rod('steel',(s*(hw-1.3),-14,6.2),(s*(hw-1.3),DY,6.2),.07,12)
    # the rail the leaves run on, and the hazard-worn lower edge
    box('steel',(s*(DW/2+.12),DY-.10,DH/2),(.24,.36,DH)); 
box('conc',(0,DY+1.,DH+6),(DW,2,12)); box('steel',(0,DY-.35,DH+.30),(DW*2.6,.5,.5)); [cyl('steel',(x,DY-.62,DH+.30),.22,.22,.10,20,rotx(rad(90))) for x in(-6.2,-4.,4.,6.2)]
for x in np.arange(-10,10.1,3.3):
    for z in np.arange(1.6,22,3.):
        if abs(x)>DW/2+.9 or z>DH+1: cyl('hole',(x,DY-.01,z),.05,.05,.04,10,rotx(rad(90)))
for y in np.arange(-12,DY,4.): rod('steel',(-hw,y,18.5),(hw,y,18.5),.12,8); rod('steel',(-hw,y,20.),(hw,y,20.),.12,8)
box('conc',(0,2,23.),(24,44,.5))
# light through the gap, in six pairs of strips so the opening can be any width
for k in range(NS):
    a,b_=k*DW/2/NS,(k+1)*DW/2/NS; V=[];F=[]
    for s in(-1,1): n=len(V); V+=[(s*a,DY+.6,0),(s*b_,DY+.6,0),(s*b_,DY+.6,DH),(s*a,DY+.6,DH)]; F.append((n,n+1,n+2,n+3))
    emit('st%d'%k,(1,1,1),5.2,'s%d'%k,V,F)
# the crowd: people waiting, backs to us
def load(p,pose):
    before=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath='/tmp/three/examples/models/gltf/'+p); new=[o for o in bpy.data.objects if o not in before]
    for arm in [o for o in new if o.type=='ARMATURE']:
        arm.animation_data_clear(); P=arm.pose.bones
        for b in P: b.rotation_mode='XYZ'; b.rotation_euler=(0,0,0); b.location=(0,0,0)
        for k,a in pose.items():
            for pre in('mixamorig:','mixamorig',''):
                if pre+k in P: P[pre+k].rotation_euler=[rad(q) for q in a]; break
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); V=[];F=[];n=0
    for o in new:
        if o.type!='MESH' or 'sphere' in o.name.lower() or 'headwear' in o.name.lower() or 'glasses' in o.name.lower(): continue
        print('MESH',o.name)
        e=o.evaluated_get(dg); me=e.to_mesh(); V+=[tuple(o.matrix_world@v.co) for v in me.vertices]; F+=[[i+n for i in p.vertices] for p in me.polygons]; n+=len(me.vertices); e.to_mesh_clear()
    for o in new: bpy.data.objects.remove(o,do_unlink=True)
    V=np.array(V); V-=[(V[:,0].max()+V[:,0].min())/2,(V[:,1].max()+V[:,1].min())/2,V[:,2].min()]; V/=V[:,2].max(); return V,F
down=lambda q,e:{'LeftArm':(q,0,-72),'RightArm':(q,0,72),'LeftForeArm':(-e,0,0),'RightForeArm':(-e,0,0)}
SRC=[('readyplayer.me.glb',{'LeftArm':(66,0,0),'RightArm':(66,0,0)}),('Xbot.glb',{'LeftArm':(0,0,-78),'RightArm':(0,0,78),'LeftForeArm':(-18,0,6),'RightForeArm':(-18,0,-6),'Head':(8,0,0)}),('Michelle.glb',{'LeftArm':(68,0,0),'RightArm':(68,0,0)})]
PPL=[load(*s) for s in SRC]
cmm,N,L=mat('coats'); b=N['Principled BSDF']; b.inputs['Base Color'].default_value=(.030,.028,.030,1); b.inputs['Roughness'].default_value=.75; b.inputs['Sheen Weight'].default_value=.6
hmm,N,L=mat('hairs'); b=N['Principled BSDF']; b.inputs['Base Color'].default_value=(.012,.010,.010,1); b.inputs['Roughness'].default_value=.45
CRW=[]
if LAYER=='test': PPL=PPL
spots=[(-1.95,-5.9,1),(-1.02,-5.35,0),(1.12,-5.75,0),(2.05,-5.3,1),(-2.75,-5.0,0),(3.05,-4.9,0),(-1.75,-4.3,0),(-.72,-3.6,1),(.95,-3.9,0),(1.95,-3.5,0),(-3.7,-3.7,1),(-2.6,-2.7,0),(3.9,-3.4,1),(2.9,-2.3,0),(-1.35,-1.9,0),(1.15,-1.2,1),(-4.9,-2.0,0),(5.1,-1.6,0),(-3.4,-.6,0),(-1.9,.8,1),(2.3,.6,0),(4.1,.6,1),(-5.8,1.2,0),(-.75,2.6,0),(1.5,3.4,0),(-3.3,3.2,1),(3.6,3.9,0),(6.1,2.4,0)]
def blob(c,sz,m,nz=.0):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1,location=tuple(c),segments=40,ring_count=26); q=bpy.context.object; q.scale=sz; q.data.materials.append(m); bpy.ops.object.shade_smooth()
    if nz: d=q.modifiers.new('d','DISPLACE'); tx=bpy.data.textures.new('h','CLOUDS'); tx.noise_scale=.35; d.texture=tx; d.strength=nz; d.mid_level=.4
    CRW.append(q); return q
def strands(c,sz,n,l,low):
    u=r_.normal(size=(n*2,3)); u/=np.linalg.norm(u,axis=1)[:,None]; u=u[u[:,2]>low][:n]; n=len(u); p=c+u*sz; d=u*.5+r_.normal(0,.5,(n,3))+np.array([0,-.2,-.5]); d/=np.linalg.norm(d,axis=1)[:,None]; s=np.cross(d,u)*.0016; q=p+d*(r_.uniform(.4,1.,n)*l)[:,None]; me=bpy.data.meshes.new('st_h'); me.from_pydata(np.stack([p-s,p+s,q],1).reshape(-1,3).tolist(),[],[(3*i,3*i+1,3*i+2) for i in range(n)]); o=bpy.data.objects.new('hairs',me); me.materials.append(hmm); sc.collection.objects.link(o); CRW.append(o)
V0,F0=PPL[0]; CL_=[]
for c_ in((.030,.028,.030),(.05,.045,.04),(.02,.024,.032),(.045,.02,.018)): m,N,L=mat('coat%d'%len(CL_)); b=N['Principled BSDF']; b.inputs['Base Color'].default_value=(*c_,1); b.inputs['Roughness'].default_value=.8; b.inputs['Sheen Weight'].default_value=.5; CL_.append(m)
for i,(x,y,k) in enumerate(spots):
    hgt=r_.uniform(1.60,1.88); wide=r_.uniform(.98,1.16); tw=rad(180)+r_.normal(0,.22); v=V0*hgt*[wide,wide*1.05,1.]; hm=V0[:,2]>.875; v[hm,:2]=V0[hm,:2]*hgt; v=v@rotz(tw).T+[x,y,0]; me=bpy.data.meshes.new('p%d'%i); me.from_pydata(v.tolist(),[],F0); me.update(); o=bpy.data.objects.new('p%d'%i,me); me.materials.append(CL_[i%4]); sc.collection.objects.link(o); CRW.append(o)
    bpy.context.view_layer.objects.active=o; m=o.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=.014; m=o.modifiers.new('s','SMOOTH'); m.iterations=3; tx=bpy.data.textures.new('c%d'%i,'CLOUDS'); tx.noise_scale=.11; tx.noise_depth=3; m=o.modifiers.new('d','DISPLACE'); m.texture=tx; m.strength=.030; m.mid_level=.35; m.texture_coords='GLOBAL'; m=o.modifiers.new('s2','SMOOTH'); m.iterations=2; me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    top=v[hm]; top=top[top[:,2]>top[:,2].max()-.20]; c=(top.max(0)+top.min(0))/2; h=[0,3,2,0,1,3,4,0,3,2,4,0,3,1,0,4][i%16]; n_=12000 if y<-3 else 4000
    if h in(0,3): strands(c+[0,.0,.02],np.array([.082,.100,.112]),n_,.045,-.25)
    elif h==1: strands(c+[0,.0,.02],np.array([.088,.106,.114]),int(n_*1.6),.12,-.35); blob(c+[0,-.02,-.02],(.088,.098,.13),hmm)
    elif h==2: blob(c+[0,.005,.035],(.092,.112,.100),CL_[(i+1)%4],.006)
    else: blob(c+[0,-.012,.0],(.115,.130,.152),o.data.materials[0],.02); blob(c+[0,-.05,-.17],(.17,.12,.07),o.data.materials[0],.03)
if LAYER=='room':
    for o in CRW: o.visible_camera=False
wetfloor(tile=4.5,pud=.52,edge=.06,col=(.40,.40,.39),size=(-12,12,-16,DY+1),ns=.28)
fog(.016,(0,2,11),(22,40,22),.55)
w=bpy.data.worlds.new('w'); sc.world=w
emit('sky',(.45,.65,1.),5.,'amb',quad((0,-2,21.8),7,14,0,rad(90)),[(0,1,2,3)],cam=False,glossy=False)
CAM=((0,-8.6,1.50),(rad(95.0),0,0),25.); FOC=25.6; FST=.35 if LAYER=='crowd' else 2.
if LAYER=='crowd':
    TRANSP=True
    for o in bpy.data.objects:
        if o.type=='MESH' and o not in CRW and not o.name.startswith('st') and o.name!='sky': o.visible_camera=False
def after():
    if LAYER=='crowd':
        for o in bpy.data.objects:
            if o.type=='MESH' and o not in CRW and not (o.name.startswith('st') and o.name[2:].isdigit()) and o.name!='haze': o.visible_camera=False
            if o.name.startswith('Cube') or o.name.startswith('st') and o.name[2:].isdigit(): o.visible_camera=False
        [bpy.data.objects.remove(o,do_unlink=True) for o in list(bpy.data.objects) if o.type=='MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name=='haze']
exec(open('/root/ldr/ltail.py').read().replace("bpy.ops.render.render","after()\nbpy.ops.render.render"))
