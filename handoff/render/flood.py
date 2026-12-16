import bpy,numpy as np,math,sys,os,json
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
# near blocks frame the square
block(-52,-16,-23,9,46,'brick',1,detail=2,ac=.16); block(23,-16,52,9,48,'brown',21,detail=2,ac=.16,trim='conc')
escape(-22.9,-9,-2,1,44,1); escape(22.9,-12,-5,1,46,-1)
block(-50,11,-21.5,34,37,'lime',3,bay=3.6,fl=4.2,ww=.5,detail=2,trim='lime'); block(21.5,11,50,35,38,'conc',23,bay=2.8,ww=.7,trim='conc',detail=1,ac=.1)
block(-48,37,-20.5,62,25,'brown',5,ac=.1,trim='lime'); block(20.5,38,48,60,22,'brick',25,ac=.12)
block(-46,65,-20,92,31,'conc',7,bay=2.6,ww=.72,trim='conc'); block(20,63,47,90,29,'lime',27,bay=3.4)
block(-50,96,-19,120,44,'brick',9,detail=0); block(19,94,52,122,24,'brown',29,detail=0)
tower(-30,20,39,1.15,.3); tower(-27,48,27,1.2,.1); tower(29,47,24,1.25,.5); tower(33,72,31,1.2,.2); tower(-31,78,33,1.1,.7); tower(30,104,26,1.3)
escape(-20.4,41,49,1,24,1); escape(20.4,44,52,1,21,-1)
# the centre tower, narrow end to camera
block(-14,53,12.6,84,53,'lime',41,bay=2.95,fl=4.1,ww=.52,detail=1,sides='fxX'); block(-9,56,7.6,80,62,'lime',43,bay=2.8,fl=4.1,ww=.5,z0=53,detail=1); tower(-.7,66,64,1.2,.4)
rod('steel',(-.7,60,62),(-.7,60,86),.22); 
for z in range(66,86,3): rod('steel',(-1.7,60,z),(.3,60,z),.07)
# far skyline
fr=np.random.default_rng(77)
for (x,y,w,h,k) in [(-64,150,26,96,'dark'),(-36,170,20,72,'conc'),(-92,190,30,120,'dark'),(38,160,22,58,'conc'),(84,185,30,112,'dark'),(-20,230,22,88,'dark'),(22,250,26,70,'dark'),(110,240,34,90,'dark'),(-120,260,40,84,'dark'),(58,290,28,130,'dark'),(-58,300,30,118,'dark'),(6,330,30,100,'dark')]:
    block(x-w/2,y,x+w/2,y+w,h,k,int(fr.integers(999)),bay=2.4,fl=4,ww=.8,wh=.7,trim='steel',detail=0,crown=False,sides='fxX')
    s=fr.uniform(.5,.75); block(x-w/2*s,y+2,x+w/2*s,y+w*s,h+fr.uniform(6,18),k,3,bay=2.4,fl=4,ww=.8,wh=.7,z0=h-1,detail=0,crown=False); rod('steel',(x,y+w/2,h),(x,y+w/2,h+34),.25)
# the fallen one leans into the gap
X.append(xf((66,205,-6),roty(rad(-27))@rotx(rad(4)))); block(-13,0,13,26,112,'dark',88,bay=2.6,fl=4,ww=.82,wh=.72,detail=0,crown=False,z0=0)
for i in range(46): q=fr.uniform(-12,12,2); rod('steel',(q[0],q[1]+13,110),(q[0]+fr.uniform(-3,3),q[1]+13+fr.uniform(-3,3),112+fr.uniform(2,11)),.16,4)
for i in range(16): box('conc',(fr.uniform(-12,12),fr.uniform(1,25),112+fr.uniform(0,5)),(fr.uniform(2,9),fr.uniform(2,9),.5),rotx(fr.uniform(-.6,.6)))
X.pop()
# ---------- billboards ----------
scr=[]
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
screen('ravel',(-16.4,5,12.6),16.6,ar('ravel'),rad(42),4.2); screen('aeris',(-17.2,23,28.6),14.6,ar('aeris'),rad(40),7)
screen('cue',(-.7,52,16.6),24.6,ar('cue'),0,3.2); screen('provenant',(-.7,52,33.2),24.6,ar('provenant'),0,4.); screen('outreachos',(-.7,52,48),15.5,ar('outreachos'),0,8)
screen('adyu',(16.2,5,11.8),17,ar('adyu'),rad(-42),2.7); screen('nirvah',(17.2,23,27.6),14.6,ar('nirvah'),rad(-40),3.4)
# neon blade sign
m,N,L=mat('neon'); N.clear(); o=N.new('ShaderNodeOutputMaterial'); e=N.new('ShaderNodeEmission'); e.inputs['Color'].default_value=(1,.035,.02,1); e.inputs['Strength'].default_value=46; L.new(e.outputs[0],o.inputs[0])
import subprocess; fp=subprocess.run(['fc-match','-f','%{file}','Anton'],capture_output=True,text=True).stdout; font=bpy.data.fonts.load(fp)
nx,ny=-15.4,40; box('dark',(nx,ny+.35,17.2),(3.3,.5,20.2)); rod('steel',(nx-1,ny+.4,25),(nx-6,ny+.4,25),.09); rod('steel',(nx-1,ny+.4,10),(nx-6,ny+.4,10),.09)
for i,chh in enumerate('MITHUN'):
    cu=bpy.data.curves.new('t','FONT'); cu.body=chh; cu.font=font; cu.size=3.3; cu.align_x='CENTER'; cu.fill_mode='NONE'; cu.bevel_depth=.065; cu.extrude=0; ob=bpy.data.objects.new('t',cu); ob.rotation_euler=(rad(90),0,0); ob.location=(nx,ny,24.4-i*3.2); cu.materials.append(m); sc.collection.objects.link(ob); ob.lightgroup='neon'
for p in [(-.7,60,86.3),(-64,163,131),(84,200,146),(58,304,164)]:
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.35 if p[1]<100 else .9,location=p,segments=12,ring_count=8); ob=bpy.context.object; ob.data.materials.append(m); ob.lightgroup='neon'
# ---------- things in the water ----------
def car(x,y,yaw,sink,k='cab',taxi=True,roll=0,pitch=0):
    X.append(xf((x,y,-sink),rotz(yaw)@rotx(roll)@roty(pitch))); L_,w=4.9,1.9
    prof=[(-L_/2,.45),(-L_/2,.95),(-1.75,1.05),(-1.15,1.62),(.55,1.66),(1.25,1.12),(L_/2-.1,.95),(L_/2,.5)]
    for s0,s1,c0 in((-w/2,w/2,1),): 
        v=[(a,s0*(.80 if z>1.2 else 1),z) for a,z in prof]+[(a,s1*(.80 if z>1.2 else 1),z) for a,z in prof]; n=len(prof); put(k,v,[[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)]+[list(range(n))[::-1],list(range(n,2*n))])
    for s in(-1,1): put('glass',[(-1.45,s*.955,1.12),(1.0,s*.955,1.14),(.5,s*.80,1.55),(-1.08,s*.80,1.53)],[[0,1,2,3]])
    put('glass',[(1.22,-.86,1.14),(1.22,.86,1.14),(.62,.72,1.6),(.62,-.72,1.6)],[[0,1,2,3]]); put('glass',[(-1.72,-.86,1.07),(-1.72,.86,1.07),(-1.2,.72,1.57),(-1.2,-.72,1.57)],[[0,1,2,3]])
    if taxi: box('white',(-.25,0,1.78),(.35,1.0,.22))
    for a in(-1.5,1.5):
        for s in(-.85,.85): cyl('dark',(a,s,.36),.36,.36,.24,16,rotx(rad(90)))
    X.pop()
car(-5.6,-9.5,1.25,.72,roll=.06,pitch=.05); car(7.2,-4.5,2.2,.95,pitch=-.12); car(-10.5,9,1.5,1.0,'paint',False); car(4.2,13,.5,.85,roll=-.1); car(10.8,21,1.75,.7); car(-4.4,27,1.9,1.1,'paint',False); car(1.5,35,.2,.8)
X.append(xf((-10.4,30,-1.5),rotz(1.45)@rotx(.07))); box('white',(0,0,1.9),(11.5,2.6,2.7)); box('glass',(0,0,2.35),(10.8,2.66,.95)); [box('white',(a,0,2.35),(.14,2.7,1.0)) for a in np.linspace(-5.4,5.4,9)]; box('paint',(0,0,1.3),(11.6,2.68,.5)); X.pop()
def lamp(x,y,s,t=0.,h=9.5):
    X.append(xf((x,y,-2),roty(t))); rod('steel',(0,0,0),(0,0,h),.11); pts=[(0,0,h),(s*.5,0,h+.75),(s*1.5,0,h+1.05),(s*2.6,0,h+.95)]; [rod('steel',a,b_,.07) for a,b_ in zip(pts,pts[1:])]; box('steel',(s*2.95,0,h+.88),(.95,.34,.18)); X.pop()
lamp(-12.6,-4,1,.03); lamp(12.9,10,-1,-.14); lamp(-13.2,24,1,-.02); lamp(13.4,36,-1,.05); lamp(-13.4,56,1); lamp(13.4,60,-1,.04)
def signal(x,y,s,t):
    X.append(xf((x,y,-2),roty(t))); rod('steel',(0,0,0),(0,0,7.2),.13); rod('steel',(0,0,6.7),(s*6.2,0,7.3),.09); rod('steel',(0,0,7.2),(s*4,0,7.1),.03)
    for a in(3.1,5.7): box('cab',(s*a,-.05,6.45),(.42,.36,1.2)); [cyl('hole',(s*a,-.26,6.45+d),.14,.14,.12,12,rotx(rad(90))) for d in(-.37,0,.37)]
    box('leaf',(s*1.5,0,6.35),(1.7,.05,.38)); X.pop()
signal(11.6,2.5,-1,.11); signal(-11.8,17,1,-.04)
for i in range(70): x=rng.uniform(-18,18); y=rng.uniform(-20,48); s=rng.uniform(.12,.55); box(['wood','white','conc','rust'][rng.integers(4)],(x,y,.02),(s*2.2,s,.1),rotz(rng.uniform(0,6))@roty(rng.uniform(-.1,.1)))
# cables
def cable(a,b,sag,r=.04):
    t=np.linspace(0,1,22); a,b=np.array(a,float),np.array(b,float); p=a+(b-a)*t[:,None]; p[:,2]-=sag*4*t*(1-t); [rod('dark',p[i],p[i+1],r,4) for i in range(21)]; return p
hang=[cable((-22,y,z0),(22,y+d,z1),s) for y,d,z0,z1,s in[(2,6,24,27,4.5),(14,-3,19.5,21,2.6),(29,8,23.5,20,3),(47,2,20,18,2.4),(70,6,25,24,3)]]
# ---------- growth ----------
def leaves(P,size,k='leaf'):
    n=len(P); d=rng.normal(size=(n,2,3))*size; v=np.stack([P-d[:,0],P-d[:,1]*.6,P+d[:,0],P+d[:,1]*.6],1).reshape(-1,3); B[k].raw(v,[[4*i,4*i+1,4*i+2,4*i+3] for i in range(n)])
Q=[]
for x,y0,y1,zt,s in[(-22.6,-15,8,44,1),(22.6,-15,8,46,-1),(-21.1,12,33,36,1),(21.1,12,34,37,-1),(-20.1,38,61,24,1),(20.1,39,59,21,-1)]:
    for k in range(13):
        y=rng.uniform(y0,y1); z=zt*rng.uniform(.35,1); n=2300; t=rng.random(n)**.75; w=.5+rng.uniform(.5,2.6)*t*(1.2-t); Q.append(np.stack([x+s*np.abs(rng.normal(0,.22,n)),y+rng.normal(0,1,n)*w+np.sin(t*7+k)*.6,z-t*rng.uniform(6,20)],1))
for x0,x1,y,zt in[(-50,-23,-16.3,44),(23,50,-16.3,46),(-13.6,12.4,52.7,26)]:
    for k in range(7): x=rng.uniform(x0,x1); n=1500; t=rng.random(n)**.75; Q.append(np.stack([x+rng.normal(0,1,n)*(.3+1.2*t),y-np.abs(rng.normal(0,.15,n)),zt*rng.uniform(.4,1)-t*rng.uniform(5,14)],1))
for p in hang:
    for k in range(9): c=p[rng.integers(2,20)]; n=110; t=rng.random(n); Q.append(c+np.stack([rng.normal(0,.12,n)*(1+t),rng.normal(0,.12,n),-t*rng.uniform(.6,3.4)],1))
leaves(np.concatenate(Q),.12)
def tree(x,y,h,seed,lf=0):
    r=np.random.default_rng(seed); tips=[]
    def grow(p,d,l,w,dep):
        n=3; 
        for i in range(n): d=d+r.normal(0,.13,3); d/=np.linalg.norm(d); q=p+d*l/n; rod('bark',p,q,w*(1-.18*i/n),5); p=q
        if dep==0: tips.append(p); return
        for _ in range(r.integers(2,4)): e=d+r.normal(0,.5,3)+np.array([0,0,.12]); e/=np.linalg.norm(e); grow(p,e,l*r.uniform(.62,.84),w*.62,dep-1)
    grow(np.array([x,y,-1.]),np.array([r.uniform(-.12,.12),0,1.]),h*.32,h*.022,6)
    if lf: T_=np.array(tips); leaves(np.repeat(T_,lf,0)+rng.normal(0,.35,(len(T_)*lf,3)),.11)
tree(-15.2,-12,13,3,14); tree(15.6,-11,12,8,10); tree(-14.8,44,11,5); tree(14.6,29,12,12); tree(9.5,46,8,21)
c=np.concatenate([np.stack([rng.choice([-1,1],260)*rng.uniform(12.5,19,260),rng.uniform(-22,60,260)],1),np.stack([rng.normal(-9,2.4,60),rng.normal(-17,1.4,60)],1),np.stack([rng.normal(10.5,2.0,50),rng.normal(-15.5,1.2,50)],1)]); n=len(c)*46; P=np.repeat(c,46,0)+rng.normal(0,.33,(n,2)); ln=rng.uniform(.5,2.3,n); a=rng.uniform(0,6.28,n); wd=.016; bx=rng.normal(0,.28,(n,2))*ln[:,None]
v=np.stack([np.c_[P-np.c_[np.cos(a),np.sin(a)]*wd,np.zeros(n)-.1],np.c_[P+np.c_[np.cos(a),np.sin(a)]*wd,np.zeros(n)-.1],np.c_[P+bx,ln]],1).reshape(-1,3); B['reed'].raw(v,[[3*i,3*i+1,3*i+2] for i in range(n)])
for k,b_ in B.items():
    if not b_.n: continue
    me=bpy.data.meshes.new(k); me.from_pydata(np.concatenate(b_.v).tolist(),[],b_.f); me.update(); ob=bpy.data.objects.new(k,me); me.materials.append(M[k]); sc.collection.objects.link(ob)
    if k in('cab','paint','white'): pass
# water
wm,N,L=mat('water'); b=N['Principled BSDF']; b.inputs['Base Color'].default_value=(.004,.006,.006,1); b.inputs['Roughness'].default_value=.015; b.inputs['IOR'].default_value=1.5; b.inputs['Specular IOR Level'].default_value=.85
ge=N.new('ShaderNodeNewGeometry'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,.45,1); L.new(ge.outputs['Position'],mp.inputs[0]); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=1.1; n.inputs['Detail'].default_value=5; L.new(mp.outputs[0],n.inputs['Vector']); bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.10; bp.inputs['Distance'].default_value=.05; L.new(n.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])
me=bpy.data.meshes.new('water'); me.from_pydata([(-400,-60,0),(400,-60,0),(400,900,0),(-400,900,0)],[],[(0,1,2,3)]); me.update(); ob=bpy.data.objects.new('water',me); me.materials.append(wm); sc.collection.objects.link(ob); ob.pass_index=1
# ---------- storm sky with a break at the horizon ----------
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; N,L=w.node_tree.nodes,w.node_tree.links
def nd(t,**k):
    x=N.new('ShaderNode'+t)
    for a,v in k.items(): setattr(x,a,v)
    return x
def mth(op,a,b=None,c=None,cl=False):
    x=nd('Math',operation=op,use_clamp=cl)
    for i,v in enumerate((a,b,c)):
        if v is None: continue
        if isinstance(v,(int,float)): x.inputs[i].default_value=v
        else: L.new(v,x.inputs[i])
    return x.outputs[0]
tc=nd('TexCoord'); sx=nd('SeparateXYZ'); L.new(tc.outputs['Generated'],sx.inputs[0]); dx,dy,dz=sx.outputs; z=mth('MAXIMUM',dz,.0); inv=mth('DIVIDE',1.,mth('ADD',z,.10)); cb=nd('CombineXYZ'); L.new(mth('MULTIPLY',dx,inv),cb.inputs[0]); L.new(mth('MULTIPLY',dy,inv),cb.inputs[1])
def noise(sc_,det,dist,rough=.6,off=0.):
    mp=nd('Mapping'); mp.inputs['Location'].default_value=(off,off*.7,0); mp.inputs['Scale'].default_value=(1.35,.75,1); L.new(cb.outputs[0],mp.inputs[0]); x=nd('TexNoise'); x.inputs['Scale'].default_value=sc_; x.inputs['Detail'].default_value=det; x.inputs['Roughness'].default_value=rough; x.inputs['Distortion'].default_value=dist; L.new(mp.outputs[0],x.inputs['Vector']); return x.outputs[0]
n1=noise(.85,12,.5,.62,3.1); n2=noise(2.6,10,.35,.65,8.2); dens=mth('ADD',mth('MULTIPLY',n1,.72),mth('MULTIPLY',n2,.28)); cl=nd('MapRange'); cl.interpolation_type='SMOOTHSTEP'; cl.inputs['From Min'].default_value=.42; cl.inputs['From Max'].default_value=.60; L.new(dens,cl.inputs[0]); cloud=cl.outputs[0]
sun=Vector((.10,1,.045)).normalized(); dt=nd('VectorMath',operation='DOT_PRODUCT'); L.new(tc.outputs['Generated'],dt.inputs[0]); dt.inputs[1].default_value=sun; sd=mth('MAXIMUM',dt.outputs['Value'],0.); hor=mth('POWER',mth('SUBTRACT',1.,z,None,True),7.); glow=mth('ADD',mth('MULTIPLY',mth('POWER',sd,14.),.55),mth('POWER',sd,180.)); lit=mth('MULTIPLY',hor,mth('ADD',.22,mth('MULTIPLY',mth('POWER',sd,5.),1.1)))
def mixc(f,a,b_):
    x=nd('Mix',data_type='RGBA'); L.new(f,x.inputs[0]) if not isinstance(f,(int,float)) else setattr(x.inputs[0],'default_value',f)
    for i,v in((6,a),(7,b_)):
        if isinstance(v,tuple): x.inputs[i].default_value=(*v,1)
        else: L.new(v,x.inputs[i])
    return x.outputs[2]
clear=mixc(mth('MULTIPLY',lit,1.3,None,True),(.030,.042,.075),(1.35,.36,.10)); edge=mth('MULTIPLY',mth('MULTIPLY',cloud,mth('SUBTRACT',1.,cloud)),4.); under=mixc(mth('MULTIPLY',lit,1.1,None,True),(.018,.020,.030),(.85,.13,.045)); under=mixc(mth('MULTIPLY',edge,mth('MULTIPLY',lit,1.2,None,True),None,True),under,(2.2,.62,.18)); sky=mixc(mth('MULTIPLY',cloud,.94),clear,under)
ad=nd('VectorMath',operation='ADD'); sca=nd('VectorMath',operation='SCALE'); sca.inputs[0].default_value=(1.,.34,.09); L.new(mth('MULTIPLY',glow,2.6),sca.inputs['Scale']); L.new(sky,ad.inputs[0]); L.new(sca.outputs[0],ad.inputs[1]); L.new(ad.outputs[0],N['Background'].inputs[0]); N['Background'].inputs[1].default_value=1.; w.lightgroup='sky'
cam=bpy.data.cameras.new('cam'); co=bpy.data.objects.new('cam',cam); sc.collection.objects.link(co); sc.camera=co; co.location=(0,-34,4.2); co.rotation_euler=(rad(96.5),0,0); cam.lens=23.5; cam.clip_end=1500
sc.render.engine='CYCLES'; cy=sc.cycles; cy.samples=S; cy.use_denoising=False; cy.max_bounces=5; cy.diffuse_bounces=2; cy.glossy_bounces=4; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.02; cy.sample_clamp_indirect=5; cy.caustics_reflective=False; cy.caustics_refractive=False
sc.render.resolution_x,sc.render.resolution_y=W,H; vl=sc.view_layers[0]; vl.use_pass_normal=True; vl.use_pass_object_index=True; vl.cycles.denoising_store_passes=True
for n_ in ['sky','neon']+[a for a,_ in scr]: vl.lightgroups.add(name=n_)
s_=sc.render.image_settings
if hasattr(s_,'media_type'): s_.media_type='MULTI_LAYER_IMAGE'
s_.file_format='OPEN_EXR_MULTILAYER'; s_.color_depth='16'; sc.render.filepath=out
from bpy_extras.object_utils import world_to_camera_view as wc
bpy.context.view_layer.update(); f2=lambda p:(lambda q:[q.x,1-q.y,q.z])(wc(sc,co,Vector(p)))
json.dump({'quads':{n_:[f2(p)[:2] for p in q] for n_,q in scr},'horizon':f2((0,1e5,0))[1],'cam':[4.2,96.5,23.5]},open(R+'city/flood.json','w')); print('polys',sum(len(b_.f) for b_ in B.values()))
bpy.ops.render.render(write_still=True)
