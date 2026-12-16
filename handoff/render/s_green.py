exec(open('/root/v3/city/head.py').read()); exec(open('/root/v3/city/real.py').read())
SKY=('hdri','aristea_wreck_puresky_2k.hdr',(1.15,.16,.085),1.,5.,2.1,.45); GROUPS=['sky','house','jars','bolt']
r=np.random.default_rng(8); GX,GY,GW,GL,GH,GR=0,10,21.,15.,7.6,5.6
X.append(xf((GX,GY,.5))); box('conc',(0,GL/2,-.45),(GW+1.6,GL+1.6,.9))
fr='white'; nb=8
def bar(a,b_,w=.11): rod(fr,a,b_,w,6)
for y in np.linspace(0,GL,6):
    for s in(-1,1): bar((s*GW/2,y,0),(s*GW/2,y,GH),.13); bar((s*GW/2,y,GH),(0,y,GH+GR),.12)
    bar((-GW/2,y,GH),(GW/2,y,GH),.07)
for z in(0,.9,GH*.55,GH): [bar((s*GW/2,0,z),(s*GW/2,GL,z),.08) for s in(-1,1)]
bar((0,0,GH+GR),(0,GL,GH+GR),.16)
for k in range(1,4): [bar((s*GW/2*(1-k/4),0,GH+GR*k/4),(s*GW/2*(1-k/4),GL,GH+GR*k/4),.06) for s in(-1,1)]
for y in(0,GL):
    for i in range(nb+1): x=-GW/2+GW*i/nb; bar((x,y,0),(x,y,GH+GR*(1-abs(x)/(GW/2))),.10)
    for z in(0,.9,GH*.55,GH): bar((-GW/2,y,z),(GW/2,y,z),.08)
box('white',(0,-.06,2.6),(.1,.1,5.2)); 
for i in range(nb): scr.append((f'p{i}',[tuple(np.array((GX,GY-.05,.5))+np.array(q)) for q in((-GW/2+GW*i/nb,0,.9),(-GW/2+GW*(i+1)/nb,0,.9),(-GW/2+GW*(i+1)/nb,0,GH),(-GW/2+GW*i/nb,0,GH))]))
# misted glass
gm,N,L=mat('pane'); b=N['Principled BSDF']; b.inputs['Base Color'].default_value=(.85,.95,.9,1); b.inputs['Roughness'].default_value=.22; b.inputs['Transmission Weight'].default_value=1.; b.inputs['IOR'].default_value=1.02; b.inputs['Alpha'].default_value=.34; M['pane']=gm; B['pane']=Bag()
put('pane',[(-GW/2,0,0),(GW/2,0,0),(GW/2,0,GH),(0,0,GH+GR),(-GW/2,0,GH)],[[0,1,2,3,4]]); [put('pane',[(s*GW/2,0,0),(s*GW/2,GL,0),(s*GW/2,GL,GH),(s*GW/2,0,GH)],[[0,1,2,3]]) for s in(-1,1)]; [put('pane',[(s*GW/2,0,GH),(s*GW/2,GL,GH),(0,GL,GH+GR),(0,0,GH+GR)],[[0,1,2,3]]) for s in(-1,1)]
# what grows inside
def plant(x,y,h,k,fruit):
    for s_ in range(k):
        p=np.array([x+r.normal(0,.25),y+r.normal(0,.3),.6]); d=np.array([r.normal(0,.12),r.normal(0,.12),1.]); L_=[]
        for i in range(9): q=p+d*h/9; rod('leaf',p,q,.035*(1-i/12),5); p=q; d=d+r.normal(0,.13,3); d/=np.linalg.norm(d); L_.append(p)
        for q in L_:
            for j in range(13):
                a=r.uniform(0,6.28); l=r.uniform(.5,1.15); t=np.array([math.cos(a),math.sin(a),r.uniform(-.35,.45)]); n=np.cross(t,[0,0,1]); n/=np.linalg.norm(n)+1e-6; w=l*.19; e_=q+t*l+np.array([0,0,-l*.22]); put('lush',[q,q+t*l*.45+n*w,e_,q+t*l*.45-n*w],[[0,1,2,3]])
            if fruit and r.random()<.55: f=q+np.array([r.normal(0,.35),r.normal(0,.35),-.2]); cyl('fruit',f,.20,.16,.26,10); cyl('fruit',f+[0,0,-.17],.10,.20,.1,10)
M['lush']=surf('lush',(.10,.26,.045),.5,.45,.1); B['lush']=Bag(); M['fruit']=surf('fruit',(.80,.03,.015),.25,.2,0); B['fruit']=Bag()
for i in range(nb):
    x=-GW/2+GW*(i+.5)/nb
    for y in(1.4,4.6,8.2,12.): box('wood',(x,y,.35),(GW/nb*.86,1.3,.7)); plant(x,y,r.uniform(3.6,7.4)*(1 if abs(i-3.5)<3 else .8),4,i%2==0)
X.pop()
emit('lampo',(1.,.93,.72),26.,'house',[(GX+a,GY+b_,GH+.3) for a,b_ in((-8.5,2),(-8.5,13),(8.5,13),(8.5,2))],[(0,1,2,3)],cam=False); emit('lampl',(.85,1.,.80),10.,'house',[(GX+a,GY+b_,1.6) for a,b_ in((-9,.7),(9,.7),(9,.9),(-9,.9))],[(0,1,2,3)],cam=False,glossy=False)
emit('bolt',(.75,.82,1.),520.,'bolt',quad((-70,190,150),90,24,0,rad(70)),[(0,1,2,3)],cam=False)
p=np.array([-52.,185,120]); 
def zig(p,d,n,w,dep=0):
    for i in range(n):
        q=p+d*5+r.normal(0,2.6,3)*[1,.2,.5]; v=q-p; nrm=np.array([w,0,0]); emit('z%d%d%d'%(dep,i,r.integers(1e6)),(.8,.86,1.),240,'bolt',[p-nrm,p+nrm,q+nrm,q-nrm],[(0,1,2,3)]); p=q
        if dep<2 and r.random()<.22: zig(p,d+np.array([r.choice([-1,1])*.9,0,.1]),int((n-i)*.5),w*.5,dep+1)
        if p[2]<0: break
zig(p,np.array([.18,0,-1.]),26,.42)
# a drowned field: fence posts, a dead tree, far pylons
for i in range(26): x=-60+i*4.7; rod('bark',(x,30+r.normal(0,.4),-.5),(x+r.normal(0,.2),30,1.7),.09,5) if abs(x)>14 else None
tree(-19.5,-4,13,5); tree(25,16,15,8); tree(-34,30,17,21)
for x,y,h in[(-70,150,38),(-30,210,40),(62,170,40),(120,230,42)]:
    for s in(-1,1): rod('steel',(x+s*4,y,0),(x+s*.6,y,h),.3,4)
    for z in(.62,.76,.9): rod('steel',(x-8*(1.2-z),y,h*z),(x+8*(1.2-z),y,h*z),.25,4)
    for q in range(8): z0,z1=h*q/8,h*(q+1)/8; w0,w1=4-3.4*q/8,4-3.4*(q+1)/8; rod('steel',(x-w0,y,z0),(x+w1,y,z1),.12,4); rod('steel',(x+w0,y,z0),(x-w1,y,z1),.12,4)
c=np.concatenate([np.stack([r.choice([-1,1],420)*r.uniform(8.5,46,420),r.uniform(-20,40,420)],1),np.stack([r.normal(0,14,160),r.normal(7.5,1.2,160)],1)]); n=len(c)*40; P=np.repeat(c,40,0)+r.normal(0,.45,(n,2)); ln=r.uniform(.4,1.9,n); a=r.uniform(0,6.28,n); bx=r.normal(0,.3,(n,2))*ln[:,None]
v=np.stack([np.c_[P-np.c_[np.cos(a),np.sin(a)]*.018,np.zeros(n)-.1],np.c_[P+np.c_[np.cos(a),np.sin(a)]*.018,np.zeros(n)-.1],np.c_[P+bx,ln]],1).reshape(-1,3); B['reed'].raw(v,[[3*i,3*i+1,3*i+2] for i in range(n)])

def sprout(x,y,h):
    p=np.array([x,y,.35]); d=np.array([.1,0,1.])
    for i in range(6):
        q=p+d*h/6; rod('leaf',p,q,.03,6); p=q; d=d+r.normal(0,.13,3); d/=np.linalg.norm(d)
        for j in range(4): a=i*2.4+j*1.57; l=(.36-.03*i)*h; t=np.array([math.cos(a),math.sin(a),.35]); n=np.cross(t,[0,0,1]); n/=np.linalg.norm(n); e_=p+t*l+np.array([0,0,-l*.2]); put('lush',[p,p+t*l*.45+n*l*.2,e_,p+t*l*.45-n*l*.2],[[0,1,2,3]])
# the wires bring the lightning home
for x,y,h_ in((-30,210,40),(62,170,40)):
    for s,e_ in((-3.5,9.5),(3.5,24.)): q=np.array([x+s,y,h_*.9]); p=np.array([0.,e_+.5,GH+GR+.8]); t=np.linspace(0,1,40)[:,None]; w_=q+(p-q)*t; w_[:,2]-=34*t[:,0]*(1-t[:,0])*.9; tube(w_,.05,'dark')
rod('steel',(0,9.6,GH+GR+.4),(0,9.6,GH+GR+2.4),.07); cyl('steel',(0,9.6,GH+GR+2.6),.22,.22,.22,12)
# three bell jars, one for each skill he gave away
gl_,N,L=mat('bell'); b=N['Principled BSDF']; b.inputs['Base Color'].default_value=(1,1,1,1); b.inputs['Roughness'].default_value=.04; b.inputs['Transmission Weight'].default_value=1.; b.inputs['IOR'].default_value=1.25; b.inputs['Alpha'].default_value=.6; b.inputs['Coat Weight'].default_value=1.; b.inputs['Emission Color'].default_value=(1,.8,.6,1); b.inputs['Emission Strength'].default_value=.015; M['bell']=gl_; B['bell']=Bag()
for i,(x,y,s) in enumerate([(-6.4,-13.5,1.25),(5.6,-15.2,1.05),(9.6,-10.5,1.35)]):
    cyl('wood',(x,y,.12),.78*s,.82*s,.3,28); X.append(xf((x,y,.27))); a_=np.linspace(0,2*np.pi,28,endpoint=False); pr=[(.66,0),(.66,1.05),(.62,1.3),(.5,1.52),(.3,1.67),(.06,1.73)]; V_=np.concatenate([np.stack([np.cos(a_)*q*s,np.sin(a_)*q*s,0*a_+z*s],1) for q,z in pr]); put('bell',V_,[[k*28+j,k*28+(j+1)%28,(k+1)*28+(j+1)%28,(k+1)*28+j] for k in range(5) for j in range(28)]); cyl('bell',(0,0,1.80*s),.09*s,.09*s,.16*s,12); [rod('steel',(math.cos(a)*.665*s,math.sin(a)*.665*s,0),(math.cos(a)*.665*s,math.sin(a)*.665*s,1.05*s),.010,5) for a in np.linspace(0,2*np.pi,9)[:8]]; cyl('steel',(0,0,.02),.70*s,.70*s,.05,28,cap=False); cyl('steel',(0,0,1.05*s),.67*s,.67*s,.03,28,cap=False); X.pop()
    GX0=X[-1]; sprout(x,y,1.2*s); ellipsoid((x,y,.27+.72*s),(.11*s,.11*s,.11*s),'seed%d'%i,'jars',(1.,.62,.22),40.); scr.append(('j%d'%i,quad((x,y-.7*s,.27+.86*s),1.5*s,1.8*s)))
chair(-2.35,-18.6,.42); tube([(-2.6,-18.3,.0),(-2.62,-18.42,.2),(-2.5,-18.38,.36),(-2.45,-18.5,.5),(-2.3,-18.42,.62)],.018,'leaf'); cyl('glass',(-2.3,-18.55,.16),.05,.05,.2,14); cyl('glass',(-2.3,-18.55,.31),.02,.02,.1,10)
sit(); exec(open('/root/v3/city/tail.py').read())
