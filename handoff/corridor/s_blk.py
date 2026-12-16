# a block of flats at night. CLOSE=1 shoots the last window alone
exec(open('/root/ldr/head.py').read()); exec(open('/root/ldr/real.py').read()); exec(open('/root/ldr/wet.py').read())
GROUPS=['amb','lit','red']; r_=np.random.default_rng(int(os.environ.get('SEED','12'))); CL=bool(os.environ.get('CLOSE'))
NX,NZ=13,9; BW,FH=3.1,2.95; HX,HZ=6,4 # his window
M['conc']=photo('conc_b','wall.concrete',3.4,(.40,.42,.45),dirt=.9,seed=5.2,streak=1.2,wet=-4.); M['lime']=photo('lime_b','wall.plaster-white',3.,(.55,.55,.53),dirt=.8,seed=2.,streak=.9,wet=-4.); M['white']=photo('white_b','wall.plaster-white',.9,(.55,.55,.53),dirt=.6,seed=8.,streak=.9,wet=-4.)
M['room']=photo('room','wall.plaster-white',2.2,(.80,.74,.64),dirt=.3,seed=1.,streak=.0,wet=-9.); B['room']=Bag()
def pane(name,tint,r=.02):
    m,N,L=mat(name); N.clear(); o_=N.new('ShaderNodeOutputMaterial'); mx=N.new('ShaderNodeMixShader'); fr=N.new('ShaderNodeFresnel'); fr.inputs[0].default_value=1.5; tr=N.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(*tint,1); gl=N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value=r; L.new(fr.outputs[0],mx.inputs[0]); L.new(tr.outputs[0],mx.inputs[1]); L.new(gl.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],o_.inputs[0]); M[name]=m; B[name]=Bag()
pane('pane',(.82,.84,.82))
def sheer(name,col,t):
    m,N,L=mat(name); N.clear(); o_=N.new('ShaderNodeOutputMaterial'); mx=N.new('ShaderNodeMixShader'); mx.inputs[0].default_value=t; a=N.new('ShaderNodeBsdfTranslucent'); a.inputs[0].default_value=(*col,1); b=N.new('ShaderNodeBsdfDiffuse'); b.inputs[0].default_value=(*col,1); L.new(a.outputs[0],mx.inputs[1]); L.new(b.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],o_.inputs[0]); M[name]=m; B[name]=Bag()
CUR=[]
for i,c in enumerate(((.75,.68,.55),(.45,.12,.08),(.20,.30,.34),(.72,.70,.66),(.50,.40,.16))): sheer('cur%d'%i,c,.4); CUR.append('cur%d'%i)
def curtain(k,x0,x1,z0,z1,y):
    n=max(6,int((x1-x0)/.022)); xs=np.linspace(x0,x1,n); p=r_.uniform(0,6); ys=y+.035*np.sin(xs*38+p)+.02*np.sin(xs*71+p*2); V=[];F=[]
    for j,z in enumerate((z0,z1)): V+=[(x,y_,z) for x,y_ in zip(xs,ys)]
    F=[[i,i+1,n+i+1,n+i] for i in range(n-1)]; put(k,V,F)
WARM=((1,.62,.28),(1,.72,.42),(1,.80,.56),(.80,.95,1.),(1,.56,.22),(.86,1.,.86))
lamps={}
def cell(i,j):
    x0=(i-NX/2)*BW; z0=j*FH; his=(i,j)==(HX,HZ); ww,wh,sill=(1.86,1.42,.92) if r_.random()<.75 or his else (1.2,1.42,.92); cx=x0+BW/2; dep=3.2
    # slab, wall around the opening
    box('conc',(cx,.10,z0+.06),(BW,.36,.16)); 
    for s in(-1,1): w_=(BW-ww)/2; box('lime' if (i+j*3)%5 else 'conc',(cx+s*(ww/2+w_/2),.12,z0+FH/2),(w_,.24,FH))
    box('lime',(cx,.12,z0+sill/2),(ww,.24,sill)); box('lime',(cx,.12,(z0+sill+wh+z0+FH)/2),(ww,.24,FH-sill-wh))
    box('conc',(cx,-.06,z0+sill-.02),(ww+.16,.20,.05))
    # frame, mullions
    y=.14; k='white' if r_.random()<.7 else 'steel'; zc=z0+sill+wh/2
    for s in(-1,1): box(k,(cx+s*(ww/2-.025),y,zc),(.05,.06,wh)); box(k,(cx,y,zc+s*(wh/2-.025)),(ww,.06,.05))
    nm=3 if ww>1.5 else 2
    for q in range(1,nm): box(k,(cx-ww/2+ww*q/nm,y,zc),(.045,.05,wh))
    if not his: box('pane',(cx,y+.01,zc),(ww,.006,wh))
    # the room
    for s in(-1,1): box('room',(cx+s*(BW/2-.03),.24+dep/2,z0+FH/2),(.06,dep,FH))
    box('room',(cx,.24+dep,z0+FH/2),(BW,.06,FH)); box('room',(cx,.24+dep/2,z0+FH-.04),(BW,dep,.06)); box('wood',(cx,.24+dep/2,z0+.15),(BW,dep,.03))
    if his: his_room(cx,z0); return
    for _ in range(r_.integers(2,5)): s=r_.uniform(.3,.9,3); s[2]=r_.uniform(.5,2.0); box(['wood','dark','steel','white'][r_.integers(4)],(cx+r_.uniform(-1.,1.),.24+r_.uniform(1.0,2.9),z0+.16+s[2]/2),(s[0],.4,s[2]))
    q=r_.random(); c=CUR[r_.integers(5)]
    if q<.30: curtain(c,cx-ww/2-.1,cx+ww/2+.1,z0+sill-.25,z0+sill+wh+.1,.34)
    elif q<.72: a=r_.uniform(.15,.42)*ww; curtain(c,cx-ww/2-.08,cx-ww/2+a,z0+sill-.3,z0+sill+wh+.1,.34); b=r_.uniform(.12,.42)*ww; curtain(c,cx+ww/2-b,cx+ww/2+.08,z0+sill-.3,z0+sill+wh+.1,.34)
    elif q<.84:
        h=r_.uniform(.2,.95)*wh; [box('white',(cx,.30,z0+sill+wh-z),(ww,.03,.018),rotx(.5)) for z in np.arange(.02,h,.032)]
    col=WARM[r_.integers(len(WARM))]; st=r_.uniform(4.,12.); emit('lm%d_%d'%(i,j),col,st,'lit',quad((cx+r_.uniform(-.5,.5),1.5+r_.uniform(0,.8),z0+FH-.35),.42,.42,0,rad(90)),[(0,1,2,3)],cam=False)
    # what people hang outside
    q=r_.random()
    if q<.50: ax=cx+r_.choice([-1,1])*r_.uniform(.2,.55); az=z0+.52; box('white',(ax,-.24,az),(.80,.32,.56)); cyl('hole',(ax-.12,-.405,az),.21,.21,.01,24,rotx(rad(90))); [cyl('steel',(ax-.12,-.41,az),k_,k_,.004,24,rotx(rad(90)),False) for k_ in(.21,.15,.09)]; [rod('steel',(ax-.33,-.412,az+q_),(ax+.09,-.412,az+q_),.003,4) for q_ in np.arange(-.2,.21,.04)]; [rod('steel',(ax+s*.3,.0,az-.30),(ax+s*.3,-.42,az-.30),.012,4) for s in(-1,1)]; rod('dark',(ax+.4,-.1,az),(ax+.4,-.02,z0+FH*.98),.014,5)
    elif q<.62:
        for s in(-1,1): rod('steel',(cx+s*.8,0,z0+.85),(cx+s*.8,-.62,z0+.85),.012,4)
        for q_ in(-.25,-.42,-.6): rod('steel',(cx-.8,q_,z0+.85),(cx+.8,q_,z0+.85),.004,4)
        for _ in range(r_.integers(3,7)): a=cx+r_.uniform(-.7,.6); W_=r_.uniform(.18,.42); n=9; l=r_.uniform(.35,.8); y_=[-.25,-.42,-.6][r_.integers(3)]; xs=np.linspace(a,a+W_,n); put(CUR[r_.integers(5)],[(x,y_+.015*math.sin(x*40),z0+.85) for x in xs]+[(x,y_+.03*math.sin(x*37+1),z0+.85-l) for x in xs],[[i_,i_+1,n+i_+1,n+i_] for i_ in range(n-1)])
    elif q<.68: cyl('white',(cx+.9,-.35,z0+.7),.30,.02,.10,20,rotx(rad(70))); rod('steel',(cx+.9,0,z0+.5),(cx+.9,-.35,z0+.68),.015,5)
def his_room(cx,z0):
    # desk under the window's far wall, a monitor, a chair pushed back; he is not in it yet
    y=2.35; fz=z0+.165; box('wood',(cx,y,fz+.73),(1.7,.70,.035)); [box('steel',(cx+s*.8,y,fz+.36),(.04,.6,.72)) for s in(-1,1)]
    mz=fz+1.08; box('dark',(cx,y+.10,mz),(.84,.035,.50)); box('steel',(cx,y+.14,fz+.83),(.06,.06,.2)); box('steel',(cx,y+.08,fz+.755),(.26,.20,.012))
    emit('mon',(1,1,1),9.,'red',quad((cx,y+.079,mz),.80,.46),[(0,1,2,3)]); scr.append(('mon',quad((cx,y+.078,mz),.80,.46)))
    emit('bias',(1,1,1),190.,'red',quad((cx,y+.16,mz),.80,.44,rad(180)),[(0,1,2,3)],cam=False); emit('bulb',(1,1,1),42.,'red',quad((cx-.7,1.5,z0+FH-.4),.30,.30,0,rad(90)),[(0,1,2,3)],cam=False)
    box('dark',(cx-.02,y-.18,fz+.757),(.42,.14,.018)); [box('steel',(cx-.20+k*.028,y-.22+q*.027,fz+.769),(.023,.021,.006)) for k in range(14) for q in range(4)]
    cyl('white',(cx+.50,y-.12,fz+.80),.038,.034,.09,20); box('white',(cx-.58,y-.10,fz+.758),(.24,.32,.02),rotz(.2)); box('wood',(cx-.56,y-.11,fz+.775),(.2,.28,.02),rotz(-.1))
    chair(cx+.34,y-.80,rad(150),fz+.02)
    for k,(a,b_,w,h) in enumerate(((-.95,1.75,.5,.7),(.98,1.9,.36,.5),(.62,2.05,.28,.2),(-.45,2.1,.22,.3))): box(['lime','wood','white','lime'][k],(cx+a,3.38,fz+b_-.0),(w,.012,h),roty(rad([1,-2,1,3][k])))
    box('wood',(cx-1.2,2.9,fz+.9),(.34,.5,1.8)); [box(['white','dark','cur1','cur2','wood'][k%5],(cx-1.02,2.72+.04*(k%9),fz+.35+.44*(k//9)+.13),(.02,.032,.22+.05*((k*7)%3))) for k in range(36)]
    curtain('cur0',cx-1.02,cx-.60,z0+.6,z0+2.45,.34); curtain('cur0',cx+.74,cx+1.02,z0+.6,z0+2.45,.34)
for j in range(NZ):
    for i in range(NX):
        if CL and (abs(i-HX)>1 or abs(j-HZ)>1): r_.random(); continue
        cell(i,j)
# down pipes, cables, ledges
for i in range(0,NX+1,3): x=(i-NX/2)*BW; rod('rust',(x+.12,-.08,0),(x+.12,-.08,NZ*FH),.055,10); [cyl('rust',(x+.12,-.08,z),.075,.075,.06,10) for z in np.arange(1,NZ*FH,FH)]
for k in range(16): j=r_.integers(0,NZ); a=r_.uniform(-NX/2*BW,NX/2*BW-8); l=r_.uniform(4,10); z=j*FH+.17; tube(np.array([[a+l*q,-.05-.03*math.sin(q*3.1),z-.28*math.sin(q*3.14)] for q in np.linspace(0,1,10)]),.012,'dark')
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.20,.34,.62,1); w.node_tree.nodes['Background'].inputs[1].default_value=.02; w.lightgroup='amb'
emit('street',(1.,.50,.18),30.,'amb',quad((-9,-13,-4.),5,2,0,rad(-60)),[(0,1,2,3)],cam=False,glossy=False); emit('moon',(.42,.62,1.),1.2 if CL else 9.,'amb',quad((26,-30,44),16,16,rad(-40),rad(38)),[(0,1,2,3)],cam=False,glossy=False)
hx=(HX-NX/2)*BW+BW/2; hz=HZ*FH
if CL: CAM=((hx,-2.15,hz+1.42),(rad(89.4),0,0),27.); FOC=4.3; FST=4.
else: CAM=((hx,-23.,hz+1.42),(rad(90.),0,0),35.); FOC=23.; FST=4.
from bpy_extras.object_utils import world_to_camera_view as wc
exec(open('/root/ldr/ltail.py').read().replace("bpy.ops.render.render","bpy.context.view_layer.update(); print('QUAD',[[round(c,5) for c in (wc(sc,co,Vector(p)).x,1-wc(sc,co,Vector(p)).y)] for p in scr[-1][1]])\nbpy.ops.render.render"))
