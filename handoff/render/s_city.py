exec(open('/root/v3/city/head.py').read()); exec(open('/root/v3/city/real.py').read())
SKY=('hdri','wasteland_clouds_puresky_2k.hdr',(1.5,.62,.36),1.7,14.,1.15,.10); GROUPS=['sky','neon','tock','ravel','cue','adyu']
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
block(-16,53,14.6,84,46,'lime',41,bay=2.95,fl=4.1,ww=.52,detail=1,sides='fxX'); block(-10,56,8.6,80,58,'lime',43,bay=2.8,fl=4.1,ww=.5,z0=46,detail=1); tower(-.7,66,60,1.2,.4)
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

screen('ravel',(-16.6,4,13.4),18.5,ar('ravel'),rad(42),4.2); screen('cue',(-.7,52,21.5),31,ar('cue'),0,3.0); screen('adyu',(16.4,4,12.6),18.6,ar('adyu'),rad(-42),2.5)
# dead billboards
def dead(c,w,h,yaw,t):
    """the two sites before this one, switched off"""
    X.append(xf(c,rotz(yaw))); box('dark',(0,0,0),(w,.7,h)); box('steel',(0,-.1,h/2+.2),(w+.6,.9,.35)); box('steel',(0,-.1,-h/2-.2),(w+.6,.9,.35)); box('steel',(0,-1.1,-h/2-.6),(w,1.2,.08)); [rod('steel',(a,-.4,h/2+.3),(a,-1.8,h/2+.8),.035,4) for a in np.linspace(-w/2+1,w/2-1,5)]; X.pop()
    cu=bpy.data.curves.new('dead','FONT'); cu.font=bpy.data.fonts.load('/tmp/f/hero.ttf'); cu.body=t; cu.size=8.6; cu.extrude=.12; cu.align_x='CENTER'; o=bpy.data.objects.new('dead',cu); o.rotation_euler=(rad(90),0,yaw); p=np.array(c)+rotz(yaw)@np.array([0,-.55,-3.05]); o.location=tuple(p); cu.materials.append(photo('worn'+t,'wall.plaster-white',1.3,(1.3,1.25,1.15),dirt=.45,streak=.8,wet=-99,seed=len(t)+c[0])); sc.collection.objects.link(o); q=lambda x,y,z:tuple(np.array(c)+rotz(yaw)@np.array([x,y,z])); emit('dl'+t,(1.,.72,.46),100.,'sky',[q(-2.4,-3.2,h/2+1.3),q(2.4,-3.2,h/2+1.3),q(2.4,-2.6,h/2+1.6),q(-2.4,-2.6,h/2+1.6)],[(0,1,2,3)],cam=False,glossy=False)
dead((-17.6,23,31),13,8,rad(40),'V1'); dead((17.6,23,30),13,8,rad(-40),'V2')
box('dark',(-.7,52.2,37.4),(19,.5,4.6)); text('MITHUN','Anton',4.6,(-.7,51.7,35.5),'neon',(1,.03,.015),30,bevel=.085,fill=False,spacing=1.25)
for p in [(-.7,60,82),(-64,163,131),(84,200,146),(58,304,164)]:
    s0=.35 if p[1]<100 else .9; emit('bcn%d'%p[0],(1,.03,.015),60,'neon',[(p[0]+a*s0,p[1]+b*s0,p[2]+d*s0) for a in(-1,1) for b in(-1,1) for d in(-1,1)],BF.tolist())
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
car(-7.6,-10.5,1.25,.72,roll=.06,pitch=.05); car(8.4,-7.5,2.2,.9,pitch=-.12); car(-10.5,9,1.5,1.0,'paint',False); car(4.2,13,.5,.85,roll=-.1); car(10.8,21,1.75,.7); car(-4.4,27,1.9,1.1,'paint',False); car(1.5,35,.2,.8)
X.append(xf((-10.4,30,-1.5),rotz(1.45)@rotx(.07))); box('white',(0,0,1.9),(11.5,2.6,2.7)); box('glass',(0,0,2.35),(10.8,2.66,.95)); [box('white',(a,0,2.35),(.14,2.7,1.0)) for a in np.linspace(-5.4,5.4,9)]; box('paint',(0,0,1.3),(11.6,2.68,.5)); X.pop()
def lamp(x,y,s,t=0.,h=9.5):
    X.append(xf((x,y,-2),roty(t))); rod('steel',(0,0,0),(0,0,h),.11); pts=[(0,0,h),(s*.5,0,h+.75),(s*1.5,0,h+1.05),(s*2.6,0,h+.95)]; [rod('steel',a,b_,.07) for a,b_ in zip(pts,pts[1:])]; box('steel',(s*2.95,0,h+.88),(.95,.34,.18)); X.pop()
lamp(-21.,-9,1,.03); lamp(-13.2,24,1,-.02); lamp(13.4,36,-1,.05); lamp(-13.4,56,1); lamp(13.4,60,-1,.04)
def signal(x,y,s,t):
    X.append(xf((x,y,-2),roty(t))); rod('steel',(0,0,0),(0,0,7.2),.13); rod('steel',(0,0,6.7),(s*6.2,0,7.3),.09); rod('steel',(0,0,7.2),(s*4,0,7.1),.03)
    for a in(3.1,5.7): box('cab',(s*a,-.05,6.45),(.42,.36,1.2)); [cyl('hole',(s*a,-.26,6.45+d),.14,.14,.12,12,rotx(rad(90))) for d in(-.37,0,.37)]
    box('leaf',(s*1.5,0,6.35),(1.7,.05,.38)); X.pop()
signal(11.6,2.5,-1,.11); signal(-11.8,17,1,-.04)
for i in range(70): x=rng.uniform(-18,18); y=rng.uniform(-20,48); s=rng.uniform(.12,.55); box(['wood','white','conc','rust'][rng.integers(4)],(x,y,.02),(s*2.2,s,.1),rotz(rng.uniform(0,6))@roty(rng.uniform(-.1,.1)))
# cables
def cable(a,b,sag,r=.04):
    t=np.linspace(0,1,22); a,b=np.array(a,float),np.array(b,float); p=a+(b-a)*t[:,None]; p[:,2]-=sag*4*t*(1-t); [rod('dark',p[i],p[i+1],r,4) for i in range(21)]; return p
hang=[cable((-22,y,z0),(22,y+d,z1),s) for y,d,z0,z1,s in[(1,6,27,29,3.2),(70,6,25,24,3)]]
# ---------- growth ----------
Q=[]
for x,y0,y1,zt,s in[(-22.6,-15,-6,44,1),(22.6,-15,-6,46,-1),(-21.1,12,33,36,1),(21.1,12,34,37,-1),(-20.1,38,61,24,1),(20.1,39,59,21,-1)]:
    for k in range(13):
        y=rng.uniform(y0,y1); z=zt*rng.uniform(.35,1); n=2300; t=rng.random(n)**.75; w=.5+rng.uniform(.5,2.6)*t*(1.2-t); Q.append(np.stack([x+s*np.abs(rng.normal(0,.22,n)),y+rng.normal(0,1,n)*w+np.sin(t*7+k)*.6,z-t*rng.uniform(6,20)],1))
for x0,x1,y,zt in[(-50,-23,-16.3,44),(23,50,-16.3,46)]:
    for k in range(7): x=rng.uniform(x0,x1); n=1500; t=rng.random(n)**.75; Q.append(np.stack([x+rng.normal(0,1,n)*(.3+1.2*t),y-np.abs(rng.normal(0,.15,n)),zt*rng.uniform(.4,1)-t*rng.uniform(5,14)],1))
for p in hang:
    for k in range(9): c=p[rng.integers(2,20)]; n=110; t=rng.random(n); Q.append(c+np.stack([rng.normal(0,.12,n)*(1+t),rng.normal(0,.12,n),-t*rng.uniform(.6,3.4)],1))
leaves(np.concatenate(Q),.12)

tree(-14.8,44,11,5); tree(14.6,31,12,12); tree(10.5,44,8,21)
c=np.concatenate([np.stack([rng.choice([-1,1],260)*rng.uniform(12.5,19,260),rng.uniform(-22,60,260)],1),np.stack([rng.normal(-9,2.4,60),rng.normal(-17,1.4,60)],1),np.stack([rng.normal(10.5,2.0,50),rng.normal(-15.5,1.2,50)],1)]); n=len(c)*46; P=np.repeat(c,46,0)+rng.normal(0,.33,(n,2)); ln=rng.uniform(.5,2.3,n); a=rng.uniform(0,6.28,n); wd=.016; bx=rng.normal(0,.28,(n,2))*ln[:,None]
v=np.stack([np.c_[P-np.c_[np.cos(a),np.sin(a)]*wd,np.zeros(n)-.1],np.c_[P+np.c_[np.cos(a),np.sin(a)]*wd,np.zeros(n)-.1],np.c_[P+bx,ln]],1).reshape(-1,3); B['reed'].raw(v,[[3*i,3*i+1,3*i+2] for i in range(n)])

# Tock, on the top edge of his own billboard
tx_,ty_,tz_=6.4,51.3,32.3; ellipsoid((tx_,ty_,tz_),(1.95,1.1,1.12),'tockm','tock',(1.,.42,.02),1.5)
for s in(-.55,.55): box('hole',(tx_+s,ty_-1.08,tz_+.02),(.24,.12,.66))
# Ravel's thread: from the billboard, under the water, up to the chair leg. Three others hang cut.
a0=np.array([-9.6,10.0,7.9]); e0=np.array([FIG[0]-.23,FIG[1]+.2,.22]); t=np.linspace(0,1,60); sg=lambda a,b,x:(lambda q:q*q*(3-2*q))(np.clip((x-a)/(b-a),0,1))
t=np.linspace(0,1,50); lin=a0+(e0-a0)*t[:,None]; lin[:,2]=np.maximum(lin[:,2]-4*2.5*t*(1-t)*(1-.35*t),.16); pth=lin; tube(pth,.020,'thread','neon',st=2.2); tube([e0+np.array([math.cos(q)*.035,math.sin(q)*.035,-.02+.006*q]) for q in np.linspace(0,19,40)],.008,'thread','neon',st=2.5)
for dx,l in((-2.6,2.2),(-4.9,3.4),(-7.4,1.5)): q=np.array([-9.6+dx*.74,10.0+dx*.67,7.9]); tube([q,q+[.04,-.05,-l*.35],q+[-.05,-.05,-l*.7],q+[.12,-.1,-l],q+[.3,-.15,-l-.12]],.018,'thread','neon',st=1.4)
# Adyu's mailbox, and the letters that never went out
X.append(xf((6.4,-13.5,-.25),rotz(-.5)@roty(.16))); box('paint',(0,0,.55),(.72,.9,1.1)); cyl('paint',(0,0,1.1),.36,.36,.9,20,rotx(rad(90))); box('hole',(0,-.46,1.12),(.5,.02,.07)); X.pop()
for i in range(15): x,y=6.0-abs(rng.gamma(2.2,.75)),-14.6+rng.normal(0,1.3); box('white',(x,y,.015),(.34,.21,.012),rotz(rng.uniform(0,6)))
# someone else's chair, far down the avenue
chair(-3.4,17,.25,-.28,.05)
spill(16.); emit('dusk',(1.,.52,.34),3.2,'sky',quad((0,60,120),220,260,0,rad(90)),[(0,1,2,3)],cam=False,glossy=False); emit('dusk2',(.45,.55,.85),11.,'sky',quad((0,-60,50),60,40,0,rad(-35)),[(0,1,2,3)],cam=False,glossy=False); emit('nsp',(1.,.10,.04),14.,'neon',quad((0,48,42),14,5),[(0,1,2,3)],cam=False,glossy=False)
sit()
exec(open('/root/v3/city/tail.py').read())
