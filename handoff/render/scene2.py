import bpy,numpy as np,math,sys,os
R=os.path.expanduser('~/v3/')
W,H,S=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]); out=sys.argv[4]
rng=np.random.default_rng(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
def mat(name): 
    m=bpy.data.materials.new(name); m.use_nodes=True; return m,m.node_tree.nodes,m.node_tree.links
def mesh(name,v,f,m,uv=None):
    me=bpy.data.meshes.new(name); me.from_pydata(np.asarray(v).tolist(),[],np.asarray(f).tolist()); me.update()
    o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); me.materials.append(m); return o
BF=np.array([[0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3]])
class Boxes:
    def __init__(s): s.v=[];s.f=[];s.n=0
    def add(s,c,d,yaw=0,tilt=0):
        p=np.array([[x,y,z] for x in(-.5,.5) for y in(-.5,.5) for z in(-.5,.5)])*d
        if tilt: 
            a,b=math.cos(tilt),math.sin(tilt); p=p@np.array([[a,0,b],[0,1,0],[-b,0,a]])
        a,b=math.cos(yaw),math.sin(yaw); p=p@np.array([[a,b,0],[-b,a,0],[0,0,1]])
        s.v.append(p+c); s.f.append(BF+s.n); s.n+=8
    def make(s,n,m): return mesh(n,np.concatenate(s.v),np.concatenate(s.f),m)
# materials
def rough(name,col,r,scale=.35,amt=.5,bump=.4):
    m,N,L=mat(name); b=N['Principled BSDF']; b.inputs['Roughness'].default_value=r
    tc=N.new('ShaderNodeTexCoord'); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=10; n.inputs['Roughness'].default_value=.65
    mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,1,.25); L.new(tc.outputs['Object'],mp.inputs[0]); L.new(mp.outputs[0],n.inputs['Vector'])
    cr=N.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position=.32; cr.color_ramp.elements[1].position=.72
    cr.color_ramp.elements[0].color=(*[c*(1-amt) for c in col],1); cr.color_ramp.elements[1].color=(*col,1)
    L.new(n.outputs['Fac'] if 'Fac' in n.outputs else n.outputs[0],cr.inputs[0]); L.new(cr.outputs[0],b.inputs['Base Color'])
    n2=N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=3; n2.inputs['Detail'].default_value=8; L.new(tc.outputs['Object'],n2.inputs['Vector'])
    bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.08; L.new(n2.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])
    return m
walls=[rough('w%d'%i,c,.85) for i,c in enumerate([(.20,.19,.18),(.15,.16,.17),(.24,.21,.18),(.12,.13,.14)])]
steel=rough('steel',(.07,.06,.055),.55,1.2,.6,.2)
g,N,L=mat('glass'); b=N['Principled BSDF']; b.inputs['Base Color'].default_value=(.012,.016,.02,1); b.inputs['Roughness'].default_value=.16
# ground with puddles
gm,N,L=mat('ground'); b=N['Principled BSDF']; tc=N.new('ShaderNodeTexCoord')
n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=.16; n.inputs['Detail'].default_value=6; L.new(tc.outputs['Object'],n.inputs['Vector'])
cr=N.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position=.52; cr.color_ramp.elements[1].position=.63; L.new(n.outputs[0],cr.inputs[0])
mr=N.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value=.025; mr.inputs['To Max'].default_value=.55; L.new(cr.outputs[0],mr.inputs[0]); L.new(mr.outputs[0],b.inputs['Roughness'])
n2=N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=9; n2.inputs['Detail'].default_value=10; n2.inputs['Roughness'].default_value=.7; L.new(tc.outputs['Object'],n2.inputs['Vector'])
vo=N.new('ShaderNodeTexVoronoi'); vo.feature='DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value=.33
wn=N.new('ShaderNodeMix'); wn.data_type='VECTOR'; wn.inputs[0].default_value=.12; L.new(tc.outputs['Object'],wn.inputs[4]); L.new(n2.outputs[1],wn.inputs[5]); L.new(wn.outputs[1],vo.inputs['Vector'])
ck=N.new('ShaderNodeValToRGB'); ck.color_ramp.elements[1].position=.018; L.new(vo.outputs[0],ck.inputs[0])
mul=N.new('ShaderNodeMath'); mul.operation='MULTIPLY'; L.new(n2.outputs[0],mul.inputs[0]); L.new(cr.outputs[0],mul.inputs[1])
mul2=N.new('ShaderNodeMath'); mul2.operation='MULTIPLY'; L.new(mul.outputs[0],mul2.inputs[0]); L.new(ck.outputs[0],mul2.inputs[1])
bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.7; bp.inputs['Distance'].default_value=.06; L.new(mul2.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])
c2=N.new('ShaderNodeValToRGB'); c2.color_ramp.elements[0].color=(.012,.013,.014,1); c2.color_ramp.elements[1].color=(.06,.058,.055,1); L.new(mul2.outputs[0],c2.inputs[0]); L.new(c2.outputs[0],b.inputs['Base Color'])
mesh('ground',[[-120,-40,0],[120,-40,0],[120,260,0],[-120,260,0]],[[0,1,2,3]],gm)
leaf=rough('leaf',(.07,.10,.035),.7,.5,.6,0)
# buildings
glass=Boxes(); st=Boxes(); W_=[Boxes() for _ in walls]
def building(cx,cy,w,d,h,k,bay=3.2,fl=3.9,seed=0):
    B=W_[k]; glass.add((cx,cy,h/2),(w-.7,d-.7,h-.4))
    B.add((cx,cy,h+.4),(w+.8,d+.8,1.0)); B.add((cx,cy,h+1.6),(w*.5,d*.5,2.4))
    r=np.random.default_rng(seed)
    for z in np.arange(5,h,fl): B.add((cx,cy,z),(w+.1,d+.1,1.15))
    B.add((cx,cy,5.2),(w+.7,d+.7,.6))
    for x in np.linspace(cx-w/2,cx+w/2,max(2,int(w/bay))+1):
        for s in(-1,1): B.add((x,cy+s*d/2,h/2),(.85,.6,h))
    for y in np.linspace(cy-d/2,cy+d/2,max(2,int(d/bay))+1):
        for s in(-1,1): B.add((cx+s*w/2,y,h/2),(.6,.85,h))
for a in [(-33,2,26,22,34,0),(-34,27,26,22,52,1),(-33,54,24,26,40,2),(-32,86,24,30,66,3),
          (33,0,26,20,30,2),(34,25,26,24,58,3),(33,55,24,28,44,0),(32,90,24,32,72,1),
          (-.6,60,21,22,50,1),(-16,135,30,20,84,3),(17,140,26,20,96,0),(-50,150,36,30,70,1),(52,150,36,30,60,2)]: building(*a,seed=a[4])
# screens
scr=[]
def screen(name,c,w,ar,yaw,strength=5.):
    h=w/ar; im=bpy.data.images.load(R+f'img/{name}.png')
    m,N,L=mat('s_'+name); N.clear(); o=N.new('ShaderNodeOutputMaterial'); e=N.new('ShaderNodeEmission'); t=N.new('ShaderNodeTexImage'); t.image=im; e.inputs['Strength'].default_value=strength
    L.new(t.outputs[0],e.inputs[0]); L.new(e.outputs[0],o.inputs[0])
    a,b=math.cos(yaw),math.sin(yaw); P=lambda x,y,z:(c[0]+x*a-y*b,c[1]+x*b+y*a,c[2]+z)
    q=[P(-w/2,-.35,-h/2),P(w/2,-.35,-h/2),P(w/2,-.35,h/2),P(-w/2,-.35,h/2)]
    ob=mesh('scr_'+name,q,[[0,1,2,3]],m); ob.lightgroup=name; uv=ob.data.uv_layers.new(); 
    for l,u in zip(uv.data,[(0,0),(1,0),(1,1),(0,1)]): l.uv=u
    st.add(P(0,0.05,0),(w+.5,.6,h+.5),yaw)
    for x in np.linspace(-w/2+.6,w/2-.6,5): st.add(P(x,1.0,0),(.18,1.6,h+1.6),yaw)
    for z in(-h/2,0,h/2): st.add(P(0,1.6,z),(w+.4,.18,.18),yaw)
    st.add(P(0,-.9,-h/2-.35),(w+.2,1.1,.1),yaw)
    scr.append((name,q))
rad=math.radians
screen('ravel',(-15.2,4,12.4),13,1.6,rad(50),4.5)
screen('aeris',(-15.9,36,25),14,1.6,rad(45),7)
screen('provenant',(-.6,48,31.5),20,1.6,0,4.5)
screen('cue',(-.6,48,18),20,787/453,0,4.5)
screen('adyu',(14.7,4,12.6),14,800/420,rad(-50),3)
screen('nirvah',(16,36,27),14,606/378,rad(-45),4)
screen('outreachos',(16.2,40,14.5),13,1.6,rad(-45),8)
# street furniture
for x,y,t in[(-11.5,14,.05),(11.8,20,-.16),(-11.5,44,.02),(11.5,48,.0)]:
    s=-1 if x>0 else 1
    st.add((x,y,4.2),(.2,.2,8.6),0,t); st.add((x+s*1.5+t*8,y,8.3),(3.2,.14,.14),0,t); st.add((x+s*3+t*8,y,8.2),(.9,.35,.16),0,t)
st.add((9.2,9,2.9),(.16,.16,5.8),0,.1); st.add((6.6,9,5.5),(5.6,.14,.14),0,.08)
for x in(4.4,6.6): st.add((x,9,4.95),(.38,.34,1.05),0,.1)
for i in range(9): W_[0].add((-9+i*2.25+rng.uniform(-.3,.3),33+rng.uniform(-1,1),.42),(1.9,.55,.85),rng.uniform(-.25,.25))
for i in range(420): # rubble
    x=rng.choice([-1,1])*rng.gamma(5,2.1); y=rng.uniform(-18,70); s=rng.gamma(1.6,.12)
    W_[int(rng.integers(4))].add((x,y,s*.3),(s*1.6,s,s*.8),rng.uniform(0,6),rng.uniform(-.5,.5))
# abandoned bus + cars (silhouettes)
def car(x,y,yaw,L_=4.5,h=1.0):
    a,b=math.cos(yaw),math.sin(yaw)
    for (dx,dz,l,w,hh) in [(0,.62,L_,1.8,.62),(-.15,1.12,L_*.52,1.6,.5)]: st.add((x+dx*a,y+dx*b,dz),(l,w,hh),yaw)
    for dx in(-L_*.31,L_*.31):
        for dy in(-.82,.82): st.add((x+dx*a-dy*b,y+dx*b+dy*a,.3),(.62,.2,.6),yaw)
    glass.add((x-.15*a,y-.15*b,1.14),(L_*.5,1.62,.34),yaw)
car(-6.2,12,1.35); car(6.8,22,1.8); car(-7.4,27,1.6); car(3.2,41,.4)
st.add((-9.6,33,1.75),(2.5,11,2.7),.12); glass.add((-9.6,33,2.1),(2.56,10.6,.9),.12)
for B,m in zip(W_,walls): B.make('wall',m)
st.make('steel',steel); glass.make('glass',g)
# cables
for i in range(9):
    y=rng.uniform(8,62); z0,z1=rng.uniform(14,30,2); t=np.linspace(0,1,24); sag=rng.uniform(1.5,5)
    cu=bpy.data.curves.new('c','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.045; sp=cu.splines.new('POLY'); sp.points.add(23)
    for p,tt in zip(sp.points,t): p.co=(-20+40*tt,y+3*tt,z0+(z1-z0)*tt-sag*4*tt*(1-tt),1)
    o=bpy.data.objects.new('c',cu); cu.materials.append(steel); sc.collection.objects.link(o)
# grass + ivy as one mesh of tris/quads
def blades(P,ln,wd,lean):
    n=len(P); a=rng.uniform(0,2*np.pi,n); dx=np.stack([np.cos(a),np.sin(a),0*a],1); b=rng.uniform(0,2*np.pi,n)
    tip=P+np.stack([np.cos(b)*lean*ln,np.sin(b)*lean*ln,ln],1)
    v=np.stack([P-dx*wd,P+dx*wd,tip],1).reshape(-1,3); return v,np.arange(3*n).reshape(-1,3)
c=np.stack([rng.choice([-1,1],900)*(rng.gamma(9,1.35,900)),rng.uniform(-22,75,900),np.zeros(900)],1)
P=np.repeat(c,60,0)+np.concatenate([rng.normal(0,.35,(54000,2)),np.zeros((54000,1))],1)
v,f=blades(P,rng.uniform(.15,.85,54000),.014,.35); mesh('grass',v,f,leaf)
Q=[]
for (x,y0,y1,zt,s) in[(-19.6,-9,13,34,1),(-20.6,16,38,40,1),(19.6,-10,10,30,-1),(20.6,13,37,44,-1)]:
    for k in range(16):
        y=rng.uniform(y0,y1); z=zt*rng.uniform(.5,1); n=2600; t=rng.random(n)**.8
        Q.append(np.stack([x+s*rng.uniform(0,.55,n),y+np.cumsum(rng.normal(0,.02,n))+rng.normal(0,1,n)*(.25+1.1*t),z-t*rng.uniform(5,16)],1))
Q=np.concatenate(Q); d=rng.normal(size=(len(Q),2,3))*.13
v=np.stack([Q-d[:,0],Q-d[:,1],Q+d[:,0],Q+d[:,1]],1).reshape(-1,3); mesh('ivy',v,np.arange(len(v)).reshape(-1,4),leaf)
# world: overcast dusk
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; N,L=w.node_tree.nodes,w.node_tree.links
tc=N.new('ShaderNodeTexCoord'); sx=N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'],sx.inputs[0]); r=N.new('ShaderNodeValToRGB'); L.new(sx.outputs[2],r.inputs[0])
e=r.color_ramp.elements; e[0].position=0; e[0].color=(.30,.27,.27,1); e[1].position=.75; e[1].color=(.045,.065,.10,1); x=e.new(.22); x.color=(.15,.17,.21,1)
L.new(r.outputs[0],N['Background'].inputs[0]); N['Background'].inputs[1].default_value=2.1
cam=bpy.data.cameras.new('cam'); co=bpy.data.objects.new('cam',cam); sc.collection.objects.link(co); sc.camera=co
co.location=(0,-30,3.2); co.rotation_euler=(rad(90+8),0,0); cam.lens=25; cam.clip_end=500
sc.render.engine='CYCLES'; cy=sc.cycles; cy.samples=S; cy.use_denoising=True; cy.max_bounces=5; cy.diffuse_bounces=2; cy.glossy_bounces=3; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.03; cy.sample_clamp_indirect=6
sc.render.resolution_x,sc.render.resolution_y=W,H; sc.view_settings.view_transform='AgX'
vl=sc.view_layers[0]; vl.use_pass_mist=True; w.mist_settings.start=20; w.mist_settings.depth=190; w.mist_settings.falloff='LINEAR'

for n in ['sky']+[a for a,_ in scr]: vl.lightgroups.add(name=n)
w.lightgroup='sky'; cy.use_denoising=False; vl.use_pass_normal=True; vl.cycles.denoising_store_passes=True
sc.render.image_settings.file_format='OPEN_EXR_MULTILAYER' if hasattr(sc.render.image_settings,'media_type')==False else sc.render.image_settings.file_format
if hasattr(sc.render.image_settings,'media_type'): sc.render.image_settings.media_type='MULTI_LAYER_IMAGE'
sc.render.image_settings.file_format='OPEN_EXR_MULTILAYER'; sc.render.image_settings.color_depth='16'; sc.render.filepath=out.replace('.png','.exr')
# screen corners in pixels
from bpy_extras.object_utils import world_to_camera_view as wc
from mathutils import Vector
bpy.context.view_layer.update(); import json
json.dump({n:[[wc(sc,co,Vector(p)).x,1-wc(sc,co,Vector(p)).y] for p in q] for n,q in scr},open(R+'city/quads.json','w'))
bpy.ops.render.render(write_still=True)

if hasattr(sc.render.image_settings,'media_type'): sc.render.image_settings.media_type='IMAGE'
sc.render.image_settings.file_format='PNG'
# depth plate
for o in sc.objects:
    if o.type in('MESH','CURVE'): o.data.materials.clear()
m,N,L=mat('depth'); N.clear(); o=N.new('ShaderNodeOutputMaterial'); e=N.new('ShaderNodeEmission'); cd=N.new('ShaderNodeCameraData'); mr=N.new('ShaderNodeMapRange'); mr.inputs['From Max'].default_value=200; L.new(cd.outputs['View Z Depth'],mr.inputs[0]); L.new(mr.outputs[0],e.inputs[0]); L.new(e.outputs[0],o.inputs[0])
vl.material_override=m; cy.samples=8; cy.use_denoising=False; N=w.node_tree.nodes; 
for l in list(N['Background'].inputs[0].links): w.node_tree.links.remove(l)
N['Background'].inputs[0].default_value=(1,1,1,1); N['Background'].inputs[1].default_value=1
sc.view_settings.view_transform='Raw'; sc.render.image_settings.color_mode='BW'; sc.render.image_settings.color_depth='16'; sc.render.filepath=out.replace('.png','_z.png'); bpy.ops.render.render(write_still=True)

blk,N,L=mat('blk'); N.clear(); o=N.new('ShaderNodeOutputMaterial'); e=N.new('ShaderNodeEmission'); e.inputs['Strength'].default_value=0; L.new(e.outputs[0],o.inputs[0])
vl.material_override=None
for ob in sc.objects:
    if ob.type in('MESH','CURVE'): ob.data.materials.clear(); ob.data.materials.append(gm if ob.name=='ground' else blk)
N,L=gm.node_tree.nodes,gm.node_tree.links; e=N.new('ShaderNodeEmission'); inv=N.new('ShaderNodeMath'); inv.operation='SUBTRACT'; inv.inputs[0].default_value=1; L.new(cr.outputs[0],inv.inputs[1]); L.new(inv.outputs[0],e.inputs['Strength'])
L.new(e.outputs[0],[n for n in N if n.type=='OUTPUT_MATERIAL'][0].inputs[0]); w.node_tree.nodes['Background'].inputs[1].default_value=0
sc.render.filepath=out.replace('.png','_w.png'); bpy.ops.render.render(write_still=True)
