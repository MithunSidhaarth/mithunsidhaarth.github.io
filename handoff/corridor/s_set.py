# a dead television on a stool in a wet room
exec(open('/root/ldr/head.py').read()); exec(open('/root/ldr/real.py').read()); exec(open('/root/ldr/wet.py').read())
GROUPS=['scr','amb']; r_=np.random.default_rng(8)
M['lime']=photo('lime_t','wall.plaster-white',2.4,(.50,.50,.46),dirt=.95,seed=7.3,streak=1.,wet=.6); M['shell']=photo('shell','timber.grey-oak',.55,(.30,.19,.12),dirt=.35,rough=.55,streak=.1,wet=-2.,nrm=.5); B['shell']=Bag()
pm,N,L=mat('bake'); b=N['Principled BSDF']; b.inputs['Base Color'].default_value=(.012,.012,.013,1); b.inputs['Roughness'].default_value=.42; M['bake']=pm; B['bake']=Bag()
cm,N,L=mat('chrome'); b=N['Principled BSDF']; b.inputs['Base Color'].default_value=(.5,.5,.5,1); b.inputs['Metallic'].default_value=1; b.inputs['Roughness'].default_value=.25; M['chrome']=cm; B['chrome']=Bag()
BY=2.3
box('lime',(0,BY+.15,2),(14,.3,5)); box('wood',(0,BY-.015,.09),(14,.03,.18))
for x in(-2.35,): # a door frame with no door, cold night behind
    pass
# peeled patch: brick behind plaster
M['brick']=photo('brick_t','wall.brick-red',2.2,(.34,.24,.21),dirt=.9,seed=3.,wet=.4)
# wall bits: socket, cable, calendar nail
box('white',(1.42,BY-.015,.42),(.11,.03,.085)); box('hole',(1.42,BY-.032,.42),(.05,.004,.02))
# stool
X.append(xf((0,.12,0))); box('wood',(0,0,.50),(.86,.52,.035)); [rod('wood',(a*.36,b_*.20,.49),(a*.40,b_*.23,0),.022,8) for a in(-1,1) for b_ in(-1,1)]; [rod('wood',(-.38,b_*.215,.2),(.38,b_*.215,.2),.012,6) for b_ in(-1,1)]; X.pop()
import math as _m
dm,N,L=mat('deadp'); b=N['Principled BSDF']; b.inputs['Base Color'].default_value=(.045,.052,.048,1); b.inputs['Roughness'].default_value=.6; DEAD=dm
def tv(pos,yaw,live=False,roll=0):
    w,h,d=.78,.57,.46; X.append(xf(pos,rotz(rad(yaw))@roty(rad(roll))))
    t=.028; box('shell',(0,0,h/2-t/2),(w,d,t)); box('shell',(0,0,-h/2+t/2),(w,d,t)); box('shell',(-w/2+t/2,0,0),(t,d,h)); box('shell',(w/2-t/2,0,0),(t,d,h)); box('bake',(0,d/2,0),(w*.97,.03,h*.97)); box('bake',(0,d/2+.09,-.01),(w*.55,.2,h*.6))
    sw,sh=.50,.375; sx=-.105; fy=-d/2+.022
    # bakelite mask around the tube, sloping in
    n=40
    def rrx(a,hw,hh,p): c,s=_m.cos(a),_m.sin(a); return hw*_m.copysign(abs(c)**(2/p),c),hh*_m.copysign(abs(s)**(2/p),s)
    rings=[(sw/2+.045,sh/2+.055,fy-.012,14),(sw/2+.030,sh/2+.036,fy-.016,10),(sw/2+.012,sh/2+.014,fy+.002,7.5),(sw/2-.002,sh/2-.002,fy+.022,6.5)]; V=[];F=[]
    for hw,hh,y,p in rings: V+=[(sx+rrx(a,hw,hh,p)[0],y,rrx(a,hw,hh,p)[1]) for a in np.linspace(0,2*np.pi,n,endpoint=False)]
    for k in range(3): F+=[[k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i] for i in range(n)]
    put('bake',V,F)
    # control panel
    px=w/2-t-.072; box('bake',(px,fy+.004,0),(.150,.03,h-2*t)); box('chrome',(px,fy-.013,.222),(.11,.004,.018))
    for z,r0 in((.135,.036),(.035,.036)): cyl('bake',(px,fy-.03,z),r0,r0*.86,.045,40,rotx(rad(90))); cyl('chrome',(px,fy-.0535,z),r0*.62,r0*.62,.003,40,rotx(rad(90))); box('white',(px+r0*.4*_m.cos(1.1),fy-.055,z+r0*.4*_m.sin(1.1)),(.004,.003,.018),roty(rad(27)))
    for k in range(12): a=k/12*6.283; [box('white',(px+.048*_m.cos(a),fy-.0125,z+.048*_m.sin(a)),(.0035,.001,.0035)) for z in(.135,.035)]
    for k in range(13): box('hole',(px,fy-.012,-.055-k*.0135),(.108,.006,.006)); 
    for q in(-.03,.03): box('chrome',(sx+sw/2+.0+q-.03,fy-.014,-h/2+.047),(.0,.0,.0))
    [rod('bake',(a*w*.38,b_*d*.35,-h/2-.02),(a*w*.38,b_*d*.35,-h/2),.018,12) for a in(-1,1) for b_ in(-1,1)]
    if live: 
      for q,l in((-.36,.62),(.30,.50)): rod('chrome',(.03,.06,h/2),(.03+q,.10,h/2+l),.0032,8); cyl('chrome',(.03+q,.10,h/2+l),.006,.006,.012,10)
    cyl('bake',(.03,.06,h/2+.012),.045,.030,.03,24)
    # the tube: a curved phosphor face behind glass
    m_=24; V=[];F=[]
    for j in range(m_+1):
        for i in range(m_+1):
            a,b_=i/m_*2-1,j/m_*2-1; V.append(tuple(np.array([sx+a*(sw/2+.004),fy+.020-.030*(1-a*a)*(1-b_*b_),b_*(sh/2+.004)])))
    F=[(j*(m_+1)+i,j*(m_+1)+i+1,(j+1)*(m_+1)+i+1,(j+1)*(m_+1)+i) for j in range(m_) for i in range(m_)]
    m4=X[-1]; V=np.array(V)@m4[:3,:3].T+m4[:3,3]; 
    if live: emit('tube',(1,1,1),6.,'scr',V,F)
    else:
        me=bpy.data.meshes.new('dead'); me.from_pydata(V.tolist(),[],F); me.update(); od=bpy.data.objects.new('dead',me); me.materials.append(DEAD); sc.collection.objects.link(od)
    q_=[tuple(np.array([sx+a*sw/2,fy+.004,b_*sh/2])@m4[:3,:3].T+m4[:3,3]) for a,b_ in((-1,-1),(1,-1),(1,1),(-1,1))];
    if live:  scr.append(('scr',q_))
    # glass over it catches the room
    gm,N,L=mat('tglass'); N.clear(); o_=N.new('ShaderNodeOutputMaterial'); mx=N.new('ShaderNodeMixShader'); fr=N.new('ShaderNodeFresnel'); fr.inputs[0].default_value=1.5; tr=N.new('ShaderNodeBsdfTransparent'); gl=N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value=.05; L.new(fr.outputs[0],mx.inputs[0]); L.new(tr.outputs[0],mx.inputs[1]); L.new(gl.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],o_.inputs[0])
    me=bpy.data.meshes.new('tg'); me.from_pydata((V-m4[:3,:3]@np.array([0,.006,0])).tolist(),[],F); me.update(); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); og=bpy.data.objects.new('tg',me); me.materials.append(gm); sc.collection.objects.link(og)
    X.pop()
    
tv((0,.10,.823),-4,True)
for p_,y_,r__ in(((-1.02,.42,.285),24,0),((-.98,.50,.86),31,0),((1.10,.34,.285),-27,0),((1.16,.62,.86),-19,0),((-1.78,.06,.285),47,0),((1.92,-.02,.285),-50,0),((-1.00,.58,1.435),20,0),((.45,1.35,.285),-8,0),((2.15,-.85,.30),-112,90)): tv(p_,y_,False,r__)
# the cable: red, off the back, across the floor, out past us
p=[(.30,.42,.75),(.46,.50,.35),(.55,.36,.02),(.82,.1,.012),(.60,-.45,.012),(.95,-.85,.012),(.75,-1.6,.012),(1.05,-2.6,.012)]; tube(p,.008,'paint').data.materials[0]=(lambda q:(q[1]['Principled BSDF'].inputs['Base Color'].__setattr__('default_value',(.42,.010,.006,1)),q[1]['Principled BSDF'].inputs['Roughness'].__setattr__('default_value',.35),q[0])[2])(mat('redc'))
# rubble, one tape
for k in range(70): x=r_.uniform(-2.6,2.6); y=BY-.05-abs(r_.normal(0,.30)); s=r_.gamma(1.6,.016); box('lime',(x,y,s*.3),(s*2,s*1.4,s*.7),rotz(r_.uniform(0,6))@rotx(r_.normal(0,.3)))
box('bake',(-.62,-.30,.014),(.19,.105,.026),rotz(.5)); box('white',(-.62,-.30,.0275),(.14,.05,.001),rotz(.5))
wetfloor(tile=2.4,pud=.52,edge=.05,col=(.42,.40,.38),size=(-8,8,-6,BY),ns=.9)
# night through a window behind the camera, off to one side
emit('win',(.45,.66,1.),46.,'amb',quad((-4.6,1.2,2.5),.7,1.5,rad(80),0),[(0,1,2,3)],cam=False,glossy=True); emit('win2',(.45,.66,1.),9.,'amb',quad((2.6,-3.8,2.6),1.4,.9,rad(205),rad(-20)),[(0,1,2,3)],cam=False,glossy=True)
fog(.010,(0,-.5,1.5),(9,6,3.4),.3)
w_=bpy.data.worlds.new('w'); sc.world=w_
CAM=((.0,-3.35,.60),(rad(90.4),0,rad(0)),34.); FOC=3.2; FST=2.
from bpy_extras.object_utils import world_to_camera_view as wc
exec(open('/root/ldr/ltail.py').read().replace("bpy.ops.render.render","bpy.context.view_layer.update(); print('QUAD',[[round(c,5) for c in (wc(sc,co,Vector(p)).x,1-wc(sc,co,Vector(p)).y)] for p in scr[-1][1]])\nbpy.ops.render.render"))
