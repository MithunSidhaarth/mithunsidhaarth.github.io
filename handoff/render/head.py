import bpy,subprocess,numpy as np,math,sys,os,json
from mathutils import Matrix,Vector
R='/root/v3/'; W,H,S=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]); out=sys.argv[4]
rng=np.random.default_rng(11); rad=math.radians
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
def mat(n): m=bpy.data.materials.new(n); m.use_nodes=True; return m,m.node_tree.nodes,m.node_tree.links
def surf(name,col,r,streak=.6,bump=.35,metal=0,scale=.22,var=.5):
    m,N,L=mat(name); b=N['Principled BSDF']; b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=metal
    g=N.new('ShaderNodeNewGeometry'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,1,.12); L.new(g.outputs['Position'],mp.inputs[0])
    a=N.new('ShaderNodeTexNoise'); a.inputs['Scale'].default_value=scale*4; a.inputs['Detail'].default_value=9; a.inputs['Roughness'].default_value=.7; L.new(mp.outputs[0],a.inputs['Vector'])
    c=N.new('ShaderNodeTexNoise'); c.inputs['Scale'].default_value=scale; c.inputs['Detail'].default_value=8; L.new(g.outputs['Position'],c.inputs['Vector'])
    f=N.new('ShaderNodeMath'); f.operation='MULTIPLY'; L.new(a.outputs[0],f.inputs[0]); L.new(c.outputs[0],f.inputs[1])
    cr=N.new('ShaderNodeValToRGB'); e=cr.color_ramp.elements; e[0].position=.14; e[1].position=.40; e[0].color=(*[x*(1-streak) for x in col],1); e[1].color=(*[min(1,x*(1+var*.4)) for x in col],1); L.new(f.outputs[0],cr.inputs[0])
    # waterline grime: dark and green near z=0
    sx=N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Position'],sx.inputs[0]); ad=N.new('ShaderNodeMath'); ad.operation='MULTIPLY_ADD'; ad.inputs[1].default_value=3.; ad.inputs[2].default_value=-.9; L.new(c.outputs[0],ad.inputs[0]); su=N.new('ShaderNodeMath'); su.operation='SUBTRACT'; L.new(sx.outputs[2],su.inputs[0]); L.new(ad.outputs[0],su.inputs[1])
    mr=N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=0; mr.inputs['From Max'].default_value=1.6; L.new(su.outputs[0],mr.inputs[0]); mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; L.new(mr.outputs[0],mx.inputs[0]); mx.inputs[6].default_value=(.012,.016,.009,1); L.new(cr.outputs[0],mx.inputs[7]); L.new(mx.outputs[2],b.inputs['Base Color'])
    n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=4; n.inputs['Detail'].default_value=8; L.new(g.outputs['Position'],n.inputs['Vector']); bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.05; L.new(n.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal']); return m
M=dict(brick=surf('brick',(.21,.095,.065),.85),brown=surf('brown',(.17,.12,.09),.85),lime=surf('lime',(.34,.31,.27),.8),conc=surf('conc',(.23,.225,.21),.85),dark=surf('dark',(.07,.072,.078),.55),
 steel=surf('steel',(.055,.05,.048),.5,.7,.2,.6),rust=surf('rust',(.16,.06,.028),.8,.7),blind=surf('blind',(.42,.39,.33),.8,.5,0),hole=surf('hole',(.006,.006,.006),.9,.2,0),wood=surf('wood',(.14,.09,.055),.85),cab=surf('cab',(.62,.36,.02),.33,.75,.05),paint=surf('paint',(.16,.19,.21),.35,.7,.05),white=surf('white',(.5,.5,.48),.6,.5),leaf=surf('leaf',(.045,.075,.022),.6,.6,0),reed=surf('reed',(.13,.11,.045),.8,.6,0),bark=surf('bark',(.035,.028,.024),.9,.5,.2))
g,N,L=mat('glass'); b=N['Principled BSDF']; b.inputs['Base Color'].default_value=(.012,.016,.02,1); b.inputs['Roughness'].default_value=.07; b.inputs['Specular IOR Level'].default_value=.9
ge=N.new('ShaderNodeNewGeometry'); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=.35; L.new(ge.outputs['Position'],n.inputs['Vector']); bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.12; bp.inputs['Distance'].default_value=.3; L.new(n.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal']); M['glass']=g
BF=np.array([[0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3]]); CU=np.array([[x,y,z] for x in(-.5,.5) for y in(-.5,.5) for z in(-.5,.5)])
class Bag:
    def __init__(s): s.v=[];s.f=[];s.n=0
    def raw(s,v,f): s.v.append(np.asarray(v,float)); s.f+= [[i+s.n for i in q] for q in f]; s.n+=len(v)
B={k:Bag() for k in M}; X=[np.eye(4)]
def put(k,v,f):
    v=np.asarray(v,float); m=X[-1]; B[k].raw(v@m[:3,:3].T+m[:3,3],f)
def rotz(a): c,s=math.cos(a),math.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def roty(a): c,s=math.cos(a),math.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def rotx(a): c,s=math.cos(a),math.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def box(k,c,d,r=None): v=CU*d; put(k,(v@r.T if r is not None else v)+c,BF)
def cyl(k,c,r0,r1,h,n=14,r=None,cap=True):
    a=np.linspace(0,2*np.pi,n,endpoint=False); v=np.concatenate([np.stack([np.cos(a)*q,np.sin(a)*q,0*a+z],1) for q,z in((r0,-h/2),(r1,h/2))]); f=[[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)]+([list(range(n))[::-1],list(range(n,2*n))] if cap else [])
    put(k,(v@r.T if r is not None else v)+c,f)
def rod(k,a,b,r,n=6):
    a,b=np.array(a,float),np.array(b,float); d=b-a; l=np.linalg.norm(d); z=d/l; x=np.cross(z,[0,0,1.] if abs(z[2])<.95 else [1.,0,0]); x/=np.linalg.norm(x); y=np.cross(z,x); cyl(k,(a+b)/2,r,r,l,n,np.stack([x,y,z],1),False)
def xf(t,r=np.eye(3)): m=np.eye(4); m[:3,:3]=r; m[:3,3]=t; return X[-1]@m
# ---------- facades ----------
def face(o,u,w,z0,z1,wall,bay,fl,seed,ww=.58,wh=.62,trim='lime',ac=.05,detail=1):
    """one wall: origin o (left foot), unit direction u, outward normal n = u x z"""
    r=np.random.default_rng(seed); u=np.array(u,float); n=np.array([u[1],-u[0],0]); R_=np.stack([u,-n,[0,0,1]],1); o=np.array(o,float); nb=max(1,int(round(w/bay))); bw=w/nb; nf=int((z1-z0)/fl)
    P=lambda a,d,z: o+u*a+n*d+np.array([0,0,z])
    box('glass',P(w/2,-.42,(z0+z1)/2),(w,.1,z1-z0),R_)
    for i in range(nb+1): box(wall,P(min(max(i*bw,.25),w-.25),-.1,(z0+z1)/2),(bw*(1-ww),.55,z1-z0),R_)
    for j in range(nf+1):
        z=z0+j*fl; box(wall,P(w/2,-.12,z+fl*(1-wh)/2-.1),(w,.5,fl*(1-wh)),R_)
        if detail and j%4==0: box(trim,P(w/2,.2,z),(w+.3,.28,.28),R_)
    if detail:
        for j in range(nf):
            for i in range(nb):
                z=z0+j*fl+fl*(1-wh); a=(i+.5)*bw; h=fl*wh; q=r.random(); W_=bw*ww
                if q<.34: k=r.uniform(.15,.95); box('blind',P(a,-.36,z+h*(1-k/2)-.1),(W_,.03,h*k),R_)
                elif q<.52: box('hole',P(a,-.35,z+h/2-.1),(W_,.03,h),R_)
                elif q<.57: box('wood',P(a+r.uniform(-.1,.1),-.2,z+h/2-.1),(W_,.05,h*.9),R_)
                if detail>1 or q>.5: box('white' if detail>1 else 'dark',P(a,-.3,z+h/2-.1),(W_,.07,.09),R_); box('white' if detail>1 else 'dark',P(a,-.3,z+h/2-.1),(.07,.07,h),R_)
                box(trim,P(a,.2,z-.12),(W_+.25,.26,.14),R_)
                if r.random()<ac: box('white',P(a,.42,z+.28),(.8,.6,.5),R_)
def block(x0,y0,x1,y1,h,wall,seed,bay=3.,fl=3.7,ww=.58,wh=.62,trim='lime',detail=1,z0=-3,sides='fxX',crown=True,ac=.05):
    box(wall,((x0+x1)/2,(y0+y1)/2+.3,(h+z0)/2),(x1-x0-1.1,y1-y0-1.1,h-z0-.3))
    if 'f' in sides: face((x0,y0,0),(1,0,0),x1-x0,z0,h,wall,bay,fl,seed,ww,wh,trim,ac,detail)
    if 'X' in sides: face((x1,y0,0),(0,1,0),y1-y0,z0,h,wall,bay,fl,seed+1,ww,wh,trim,ac,detail)
    if 'x' in sides: face((x0,y1,0),(0,-1,0),y1-y0,z0,h,wall,bay,fl,seed+2,ww,wh,trim,ac,detail)
    if crown:
        cx,cy,w,d=(x0+x1)/2,(y0+y1)/2,x1-x0,y1-y0
        for dz,ex,t in((0,.5,.5),(.5,1.1,.35),(.9,1.5,.3)): box(trim,(cx,cy,h+dz),(w+ex,d+ex,t))
        box(wall,(cx,cy,h+1.6),(w-.4,d-.4,1.2)); r=np.random.default_rng(seed+9)
        for _ in range(int(3+w*d/90)): s=r.uniform(.8,2.6,3); box(['conc','steel','white'][r.integers(3)],(r.uniform(x0+2,x1-2),r.uniform(y0+2,y1-2),h+2+s[2]/2),s)
        for _ in range(3): a=(r.uniform(x0+1,x1-1),r.uniform(y0+1,y1-1),h+2); rod('steel',a,(a[0],a[1],h+2+r.uniform(2,7)),.05)
def tower(x,y,h,s=1.,r=0):
    X.append(xf((x,y,h),rotz(r)))
    for a in(-1.3,1.3):
        for b in(-1.3,1.3): rod('steel',(a*s,b*s,0),(a*s,b*s,4*s),.13*s)
    for a in(-1.3,1.3): rod('steel',(a*s,-1.3*s,.3),(a*s,1.3*s,3.8*s),.07*s); rod('steel',(-1.3*s,a*s,.3),(1.3*s,a*s,3.8*s),.07*s)
    box('wood',(0,0,4.1*s),(3.9*s,3.9*s,.25)); cyl('wood',(0,0,6.4*s),1.9*s,1.8*s,4.4*s,20)
    for z in(4.7,5.6,6.5,7.4,8.3): cyl('steel',(0,0,z*s),1.95*s,1.95*s,.09,20)
    cyl('steel',(0,0,9.3*s),2.1*s,.1,1.6*s,20); X.pop()
def escape(x,y0,y1,z0,z1,sx,fl=3.7):
    X.append(xf((x,0,0)))
    d=1.3*sx; i=0
    for z in np.arange(z0,z1,fl):
        box('rust',(d/2,(y0+y1)/2,z),(1.3,y1-y0,.07))
        for a in np.linspace(y0,y1,12): rod('rust',(d,a,z),(d,a,z+1.05),.022,4)
        for q in(.5,1.05): rod('rust',(d,y0,z+q),(d,y1,z+q),.03,4)
        a,b=(y0+.6,y1-1.2) if i%2 else (y1-.6,y0+1.2); rod('rust',(d*.45,a,z),(d*.45,b,z+fl),.05,4); rod('rust',(d*.85,a,z),(d*.85,b,z+fl),.05,4)
        for t in np.linspace(.05,.95,9): box('rust',(d*.65,a+(b-a)*t,z+fl*t),(.5,.22,.03))
        i+=1
    X.pop()
# ---------- billboards ----------
scr=[]
EXTRA={}
def screen(name,c,w,ar,yaw,strength):
    h=w/ar; im=bpy.data.images.load(R+f'img/{name}.png'); m,N,L=mat('s_'+name); N.clear(); o=N.new('ShaderNodeOutputMaterial'); e=N.new('ShaderNodeEmission'); t=N.new('ShaderNodeTexImage'); t.image=im; t.extension='EXTEND'; e.inputs['Strength'].default_value=strength; L.new(t.outputs[0],e.inputs[0]); L.new(e.outputs[0],o.inputs[0])
    r=rotz(yaw); X.append(xf(c,r)); P=lambda x,y,z: tuple((r@np.array([x,y,z]))+np.array(c)); q=[P(-w/2,-.42,-h/2),P(w/2,-.42,-h/2),P(w/2,-.42,h/2),P(-w/2,-.42,h/2)]
    me=bpy.data.meshes.new(name); me.from_pydata(q,[],[(0,1,2,3)]); me.update(); uv=me.uv_layers.new(); [setattr(l,'uv',u) for l,u in zip(uv.data,[(0,0),(1,0),(1,1),(0,1)])]; ob=bpy.data.objects.new('scr_'+name,me); me.materials.append(m); sc.collection.objects.link(ob); ob.lightgroup=name
    box('steel',(0,0,0),(w+.2,.7,h+.2))
    for s in(-1,1): box('dark',(0,-.3,s*(h/2+.22)),(w+.9,.5,.44)); box('dark',(s*(w/2+.22),-.3,0),(.44,.5,h+.9))
    for a in np.linspace(-w/2+.5,w/2-.5,7): rod('steel',(a,1.6,-h/2),(a,1.6,h/2),.1); rod('steel',(a,.4,-h/2),(a,1.6,-h/2+h/4),.06); rod('steel',(a,.4,h/4),(a,1.6,h/2),.06); rod('steel',(a,1.6,-h/4),(a,5.5,-h/4),.1); rod('steel',(a,1.6,h/4),(a,5.5,h/4),.1)
    box('steel',(0,-1.1,-h/2-.7),(w+.4,1.3,.08))  # catwalk
    for a in np.linspace(-w/2,w/2,int(w/1.2)): rod('steel',(a,-1.7,-h/2-.7),(a,-1.7,-h/2+.25),.025,4)
    rod('steel',(-w/2,-1.7,-h/2+.25),(w/2,-1.7,-h/2+.25),.035,4); rod('steel',(-w/2,-1.7,-h/2-.2),(w/2,-1.7,-h/2-.2),.025,4)
    for a in np.linspace(-w/2+1,w/2-1,5): rod('steel',(a,-.5,h/2+.4),(a,-2.1,h/2+.9),.035,4); box('steel',(a,-2.15,h/2+.8),(.5,.25,.2))
    X.pop(); scr.append((name,q))
ar=lambda n:(lambda s:s[0]/s[1])(bpy.data.images.load(R+f'img/{n}.png').size)
def leaves(P,size,k='leaf'):
    n=len(P); d=rng.normal(size=(n,2,3))*size; v=np.stack([P-d[:,0],P-d[:,1]*.6,P+d[:,0],P+d[:,1]*.6],1).reshape(-1,3); B[k].raw(v,[[4*i,4*i+1,4*i+2,4*i+3] for i in range(n)])
def tree(x,y,h,seed,lf=0):
    r=np.random.default_rng(seed); tips=[]
    def grow(p,d,l,w,dep):
        n=3; 
        for i in range(n): d=d+r.normal(0,.13,3); d/=np.linalg.norm(d); q=p+d*l/n; rod('bark',p,q,w*(1-.18*i/n),5); p=q
        if dep==0: tips.append(p); return
        for _ in range(r.integers(2,4)): e=d+r.normal(0,.5,3)+np.array([0,0,.12]); e/=np.linalg.norm(e); grow(p,e,l*r.uniform(.62,.84),w*.62,dep-1)
    grow(np.array([x,y,-1.]),np.array([r.uniform(-.12,.12),0,1.]),h*.32,h*.022,6)
    if lf: T_=np.array(tips); leaves(np.repeat(T_,lf,0)+rng.normal(0,.35,(len(T_)*lf,3)),.11)

def emit(name,col,st,group,verts,faces,cam=True,glossy=True):
    m,N,L=mat(name); N.clear(); o=N.new('ShaderNodeOutputMaterial'); e=N.new('ShaderNodeEmission'); e.inputs['Color'].default_value=(*col,1); e.inputs['Strength'].default_value=st; L.new(e.outputs[0],o.inputs[0])
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts],[],faces); me.update(); ob=bpy.data.objects.new(name,me); me.materials.append(m); sc.collection.objects.link(ob); ob.lightgroup=group; ob.visible_camera=cam; ob.visible_glossy=glossy; return ob,m
def quad(c,w,h,yaw=0,tilt=0): r=rotz(yaw)@rotx(tilt); return [tuple(np.array(c)+r@np.array(p)) for p in((-w/2,0,-h/2),(w/2,0,-h/2),(w/2,0,h/2),(-w/2,0,h/2))]
def text(body,fontname,size,loc,group,col,st,bevel=0,fill=True,cam=True,extrude=0,spacing=1.,sx=1.):
    m,N,L=mat('t_'+body); N.clear(); o=N.new('ShaderNodeOutputMaterial'); e=N.new('ShaderNodeEmission'); e.inputs['Color'].default_value=(*col,1); e.inputs['Strength'].default_value=st; L.new(e.outputs[0],o.inputs[0])
    fp=subprocess.run(['fc-match','-f','%{file}',fontname],capture_output=True,text=True).stdout if not fontname.startswith('/') else fontname
    cu=bpy.data.curves.new('t','FONT'); cu.body=body; cu.font=bpy.data.fonts.load(fp); cu.size=size; cu.align_x='CENTER'; cu.space_character=spacing; cu.extrude=extrude
    if not fill: cu.fill_mode='NONE'; cu.bevel_depth=bevel
    ob=bpy.data.objects.new('t',cu); ob.rotation_euler=(rad(90),0,0); ob.location=loc; ob.scale=(sx,1,1); cu.materials.append(m); sc.collection.objects.link(ob); ob.lightgroup=group; ob.visible_camera=cam; return ob
FIG=(0,-24.2); ARM=eval(os.environ.get('ARM','((0,0,-82),(0,0,82),(-42,0,8),(-42,0,-8))'))
def figure():
    """one seated person, back to camera"""
    before=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath='/tmp/three/examples/models/gltf/Xbot.glb'); new=[o for o in bpy.data.objects if o not in before]
    arm=[o for o in new if o.type=='ARMATURE'][0]; arm.animation_data_clear(); P=arm.pose.bones
    for b in P: b.rotation_mode='XYZ'; b.rotation_euler=(0,0,0); b.location=(0,0,0)
    pre='mixamorig:' if 'mixamorig:Hips' in P else ('mixamorig' if 'mixamorigHips' in P else '')
    def rot(n,x=0,y=0,z=0): P[pre+n].rotation_euler=(rad(x),rad(y),rad(z))
    rot('LeftUpLeg',-84,0,5); rot('RightUpLeg',-84,0,-5); rot('LeftLeg',88); rot('RightLeg',80)
    rot('Spine',8); rot('Spine1',7); rot('Spine2',5); rot('Neck',-4); rot('Head',-9,6,0); Z=float(os.environ.get('AZ','1')); rot('LeftArm',*ARM[0]); rot('RightArm',*ARM[1]); rot('LeftForeArm',*ARM[2]); rot('RightForeArm',*ARM[3])
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); V=[];F=[];n=0
    for o in new:
        if o.type!='MESH' or 'sphere' in o.name.lower(): continue
        e=o.evaluated_get(dg); me=e.to_mesh(); V+= [o.matrix_world@v.co for v in me.vertices]; F+=[[i+n for i in p.vertices] for p in me.polygons]; n+=len(me.vertices); e.to_mesh_clear()
    for o in new: bpy.data.objects.remove(o,do_unlink=True)
    V=np.array([tuple(v) for v in V]); return V,F
def sit():
    V,F=figure(); V=V-[(V[:,0].max()+V[:,0].min())/2,0,V[:,2].min()]; hgt=V[:,2].max(); V*=1.36/hgt
    r=rotz(rad(180)) if not os.environ.get('NOFLIP') else np.eye(3); V=V@r.T; cen=V[(np.abs(V[:,0])<.12)&(V[:,2]>.40)&(V[:,2]<.62)]; V[:,1]+=-.21-cen[:,1].min(); 
    # an oversized jacket, so the silhouette reads as clothes
    rings=[(.43,.235,.20,-.02),(.52,.235,.185,-.03),(.66,.215,.165,-.02),(.82,.225,.155,.0),(.94,.235,.135,.02),(1.02,.215,.115,.035),(1.07,.13,.10,.045),(1.12,.085,.095,.04)]; na=28; J=[]
    tor=V[(np.abs(V[:,0])<.2)&(V[:,2]>.8)&(V[:,2]<1.0)]; oy=(tor[:,1].min()+tor[:,1].max())/2
    for z,wx,wy,fy in rings:
        a=np.linspace(0,2*np.pi,na,endpoint=False); cy_=-.02+(oy+.02)*min(1,max(0,(z-.43)/.45)); J.append(np.stack([np.sign(np.cos(a))*np.abs(np.cos(a))**.8*wx,cy_+np.sin(a)*wy,0*a+z],1))
    n0=len(V); V=np.concatenate([V]+J); k=len(rings)
    F=F+[[n0+j*na+i,n0+j*na+(i+1)%na,n0+(j+1)*na+(i+1)%na,n0+(j+1)*na+i] for j in range(k-1) for i in range(na)]+[[n0+i for i in range(na)][::-1],[n0+(k-1)*na+i for i in range(na)]]
    V=V+[FIG[0],FIG[1],-.02]
    me=bpy.data.meshes.new('fig'); me.from_pydata(V.tolist(),[],F); me.update(); ob=bpy.data.objects.new('fig',me); sc.collection.objects.link(ob); bpy.context.view_layer.objects.active=ob; ob.select_set(True)
    md=ob.modifiers.new('r','REMESH'); md.mode='VOXEL'; md.voxel_size=.018; sm=ob.modifiers.new('s','SMOOTH'); sm.iterations=7; dm=ob.modifiers.new('d','DISPLACE'); tx=bpy.data.textures.new('c','CLOUDS'); tx.noise_scale=.16; dm.texture=tx; dm.strength=.05; dm.mid_level=.0; sh=ob.modifiers.new('s2','SMOOTH'); sh.iterations=2
    m=surf('coat',(.035,.032,.034),.75,.4,.3); me.materials.append(m); ob.pass_index=2
    # hair
    top=V[V[:,2]>V[:,2].max()-.20]; c=(top.max(0)+top.min(0))/2; n=3200; u=rng.normal(size=(n,3)); u/=np.linalg.norm(u,axis=1)[:,None]; u=u[u[:,2]>-.45]; base=c+u*np.array([.092,.112,.115])+[0,0,.005]; a=rng.uniform(0,6.28,len(u)); tip=base+u*.035+np.stack([rng.normal(0,.02,len(u)),rng.normal(0,.02,len(u)),-rng.uniform(.0,.05,len(u))],1); d=np.stack([np.cos(a),np.sin(a),0*a],1)*.012
    v=np.stack([base-d,base+d,tip],1).reshape(-1,3); h=bpy.data.meshes.new('hair'); h.from_pydata(v.tolist(),[],[(3*i,3*i+1,3*i+2) for i in range(len(u))]); ho=bpy.data.objects.new('hair',h); h.materials.append(surf('hairm',(.012,.010,.010),.5,.2,0)); sc.collection.objects.link(ho); ho.pass_index=2
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1,location=tuple(c+np.array([0,0,.008]))); k=bpy.context.object; k.scale=(.095,.113,.118); k.data.materials.append(bpy.data.materials['hairm']); k.pass_index=2
    # chair
    x0,y0=FIG; s=.23
    X.append(xf((x0,y0,0)))
    for a in(-1,1): rod('wood',(a*s,.20,-.1),(a*s,.20,.42),.018,8); rod('wood',(a*s,-.24,-.1),(a*s*.96,-.30,.98),.019,8)
    box('wood',(0,-.02,.43),(.50,.48,.035))
    for z,hh in((.70,.05),(.82,.05),(.94,.07)): box('wood',(0,-.275-.03*(z-.7),z),(.45,.018,hh))
    for q in(.16,): rod('wood',(-s,.2,q),(s,.2,q),.012,6); rod('wood',(-s,-.25,q),(s,-.25,q),.012,6); rod('wood',(-s,.2,q),(-s,-.25,q),.012,6); rod('wood',(s,.2,q),(s,-.25,q),.012,6)
    X.pop()

def chair(x,y,yaw=0.,dz=0.,tilt=0.,k='wood'):
    X.append(xf((x,y,dz),rotz(yaw)@rotx(tilt))); s=.23
    for a in(-1,1): rod(k,(a*s,.20,-.1),(a*s,.20,.42),.018,8); rod(k,(a*s,-.24,-.1),(a*s*.96,-.30,.98),.019,8)
    box(k,(0,-.02,.43),(.50,.48,.035))
    for z,hh in((.70,.05),(.82,.05),(.94,.07)): box(k,(0,-.275-.03*(z-.7),z),(.45,.018,hh))
    q=.16; rod(k,(-s,.2,q),(s,.2,q),.012,6); rod(k,(-s,-.25,q),(s,-.25,q),.012,6); rod(k,(-s,.2,q),(-s,-.25,q),.012,6); rod(k,(s,.2,q),(s,-.25,q),.012,6)
    X.pop()
def tube(pts,r,matname,group=None,col=(1,.03,.015),st=1.2):
    cu=bpy.data.curves.new('tb','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=3; s=cu.splines.new('NURBS'); s.points.add(len(pts)-1); s.use_endpoint_u=True; s.order_u=4
    for q,a in zip(s.points,pts): q.co=(*[float(v) for v in a],1)
    ob=bpy.data.objects.new('tb',cu)
    if group:
        m=bpy.data.materials.get('e_'+matname) or bpy.data.materials.new('e_'+matname); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*[c*.5 for c in col],1); b.inputs['Emission Color'].default_value=(*col,1); b.inputs['Emission Strength'].default_value=st; b.inputs['Roughness'].default_value=.4; ob.lightgroup=group
    else: m=M[matname]
    cu.materials.append(m); sc.collection.objects.link(ob); return ob
def ellipsoid(c,r,name,group,col,st,yaw=0):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1,location=c,segments=40,ring_count=22); o=bpy.context.object; o.scale=r; bpy.ops.object.shade_smooth(); m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=.18; b.inputs['Coat Weight'].default_value=1.; b.inputs['Emission Color'].default_value=(*col,1); b.inputs['Emission Strength'].default_value=st; o.data.materials.append(m); o.lightgroup=group; return o
