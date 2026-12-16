exec(open('/root/v3/city/head.py').read()); exec(open('/root/v3/city/real.py').read())
SKY=((.004,.006,.010),1.); GROUPS=['sky','cells','red','provenant','outreachos','aeris','nirvah','neuraspace','console']
# a curved cliff of televisions
def tvbox(c,w,h,yaw,k='dark',d=1.2):
    X.append(xf(c,rotz(yaw))); box(k,(0,d/2+.05,0),(w,d,h)); t=.07*w
    for s in(-1,1): box(k,(0,-.06,s*(h/2-t/2)),(w,.22,t)); box(k,(s*(w/2-t/2),-.06,0),(t,.22,h))
    X.pop()
Rr=47.; cyy=-34+8; big=[]; V=[];F=[];UV=[]
def place(u,z,w,h): a=u/Rr; return (math.sin(a)*Rr,cyy+math.cos(a)*Rr,z),-a
names=['provenant','aeris','neuraspace','nirvah','outreachos','console']; bw,bh=18.4,11.5; gap=1.5
for i,n_ in enumerate(names):
    u=(i%3-1)*(bw+gap); z=7.6+(1-i//3)*(bh+gap)+2.2; c,yaw=place(u,z,bw,bh); big.append((u,z)); screen(n_,c,bw,bw/bh,yaw,dict(provenant=3.4,aeris=8.,neuraspace=2.6,nirvah=3.4,outreachos=7.,console=4.5)[n_])
cw,chh=3.3,2.6; r=np.random.default_rng(5)
for row in range(-1,17):
    for col in range(-23,24):
        u=col*(cw+.16)+(.5 if row%2 else 0)*0; z=.35+row*(chh+.12)+chh/2
        if any(abs(u-bu)<(bw+cw)/2+.45 and abs(z-bz)<(bh+chh)/2+.5 for bu,bz in big): continue
        s=r.uniform(.86,1.); c,yaw=place(u,z,cw,chh); c=(c[0],c[1]+r.uniform(-.5,.4),c[2]); yw=yaw+r.normal(0,.035); tvbox(c,cw*s,chh*s,yw,['dark','steel','dark','wood'][r.integers(4)])
        if r.random()<.17: X.append(xf(c,rotz(yw))); box('hole',(0,-.02,0),(cw*s*.84,.04,chh*s*.84)); X.pop(); continue
        R_=rotz(yw); n0=len(V); i,j=r.integers(12),r.integers(8)
        for a,b_ in((-1,-1),(1,-1),(1,1),(-1,1)): V.append(tuple(np.array(c)+R_@np.array([a*cw*s*.42,-.03,b_*chh*s*.42]))); UV.append(((i+(a+1)/2*.96+.02)/12,(j+(b_+1)/2*.96+.02)/8))
        F.append((n0,n0+1,n0+2,n0+3))
m,N,L=mat('cells'); N.clear(); o=N.new('ShaderNodeOutputMaterial'); e=N.new('ShaderNodeEmission'); t=N.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(R+'img/atlas.png'); at=N.new('ShaderNodeAttribute'); at.attribute_name='lv'; mu=N.new('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=1.5; L.new(at.outputs['Fac'],mu.inputs[0]); L.new(mu.outputs[0],e.inputs['Strength']); L.new(t.outputs[0],e.inputs[0]); L.new(e.outputs[0],o.inputs[0])
me=bpy.data.meshes.new('cells'); me.from_pydata(V,[],F); me.update(); uv=me.uv_layers.new(); [setattr(l,'uv',u) for l,u in zip(uv.data,UV)]; lv=me.attributes.new('lv','FLOAT','FACE'); lv.data.foreach_set('value',r.gamma(1.6,.55,len(F)).astype(np.float32)); ob=bpy.data.objects.new('cells',me); me.materials.append(m); sc.collection.objects.link(ob); ob.lightgroup='cells'
# power cables pour down the face into the water
for k in range(58):
    u=r.choice([r.uniform(-62,-31),r.uniform(31,62),-9.95+r.normal(0,.22),9.95+r.normal(0,.22)],p=[.34,.34,.16,.16]); z0=r.uniform(10,40); p=[]; a=u; sw_=r.uniform(.3,1); en_=r.uniform(.5,5)
    for t_ in np.linspace(0,1,34): a+=r.normal(0,.10); c,_=place(a,z0*(1-t_)**1.3-.2,1,1); p.append((c[0]*.985,c[1]-1.2-2.6*math.sin(t_*3.1)*1.*(1-t_)*sw_-t_*en_,c[2]))
    for q,w_ in zip(p,p[1:]): rod('dark',q,w_,r.uniform(.04,.11),5)
for k in range(150):
    u=r.uniform(-50,50); z=r.uniform(.5,36); c,yaw=place(u,z,1,1); s=.07; emit('led%d'%k,(1,.02,.01),40,'red',[(c[0]+a*s,c[1]-1.5+b_*s,c[2]+d*s) for a in(-1,1) for b_ in(-1,1) for d in(-1,1)],BF.tolist()) if k<0 else None
chair(-11.5,-2.5,-.35,0.)
# the stamp: wrong in the air, right in the water
X.append(xf((-11.6,-12.0,-.35),rotz(rad(20))@roty(rad(-5)))); box('wood',(0,0,.45),(5.2,2.0,.9)); box('dark',(0,0,1.0),(5.0,1.8,.3)); cyl('wood',(0,0,-1.),.6,.5,2.,20); X.pop()
m_=M['fruitr']=surf('stamp',(.75,.03,.02),.4,.3,.2); f_=text('DENY','Anton',1.95,(0,0,0),'red',(1,.05,.03),.55); f_.data.extrude=.22; f_.rotation_euler=(rad(90),0,rad(20)); f_.scale=(1,-1,1); f_.location=(-11.3,-12.9,2.72)
# one television missing from the wall: the project not built yet
X.append(xf((6.0,-17.5,-.28),rotz(-.45)@rotx(rad(-62)))); box('dark',(0,.75,.6),(1.9,1.5,1.5)); box('hole',(0,-.02,.6),(1.5,.06,1.15)); X.pop(); emit('slot',(1,.06,.03),22,'red',[tuple((rotz(-.45)@rotx(rad(-62))@np.array(q))+np.array([6.0,-17.5,-.28])) for q in((-.5,-.07,.42),(-.36,-.07,.42),(-.36,-.07,.80),(-.5,-.07,.80))],[(0,1,2,3)])
# the cables all end under his chair
for k in range(26):
    u=r.choice([-10.,10.,-31.,31.])+r.normal(0,.5); c,_=place(u,6.+r.uniform(0,4),1,1); p0=np.array([c[0],c[1]-1.4,c[2]]); p3=np.array([r.normal(0,.35),FIG[1]+r.uniform(0,.5),.02]); mid=p0*[.9,.75,0]+[0,r.uniform(-6,0),.04]; m2=p3+np.array([np.sign(u)*r.uniform(1.5,7),r.uniform(3,11),.02]); tube([p0,(p0+mid)/2+[0,0,-1.5],mid,(mid+m2)/2+[r.normal(0,1.2),0,0],m2,(m2+p3)/2+[r.normal(0,.4),0,0],p3],r.uniform(.025,.06),'dark')
# drowned sets in the foreground
for x,y,rz,ry,s in[(12.4,-13,-.6,-.4,1.7),(16.5,-5,-.3,.5,2.4),(-21,3,.4,.2,3),(21,6,-.5,.2,3)]:
    X.append(xf((x,y,-.1*s),rotz(rz)@roty(ry))); w,h=1.5*s,1.15*s; box('dark',(0,.5*s,h*.4),(w,s,h)); box('hole',(0,-.02,h*.42),(w*.74,.05,h*.72)); [box('dark',(0,-.04,h*.4+q*(h/2-.05*s)),(w,.1,.1*s)) for q in(-1,1)]; [rod('steel',(0,.4*s,h*.9),(q*.8*s,.4*s,h*.9+1.1*s),.018*s,4) for q in(-.7,.6)]; X.pop()
exec(open('/root/v3/city/hall.py').read()); haze(.0035); spill(5.); sit(); exec(open('/root/v3/city/tail.py').read())
