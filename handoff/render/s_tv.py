exec(open('/root/v3/city/head.py').read()); exec(open('/root/v3/city/real.py').read())
SKY=((.004,.010,.014),1.); GROUPS=['sky','teal','root','tv1','tv2','tv3']
rr=np.random.default_rng(21)
def crt(name,c,s,yaw,tilt,roll):
    """a television the size of a house"""
    r=rotz(yaw)@rotx(tilt)@roty(roll); X.append(xf(c,r)); w,h,d=1.62*s,1.28*s,1.15*s
    box('dark',(0,d*.30,0),(w,d*.6,h)); box('dark',(0,d*.72,-.02*s),(w*.82,d*.4,h*.80)); box('dark',(0,d*.98,-.04*s),(w*.5,d*.3,h*.5))
    sw,sh=1.16*s,.90*s; cx=-.16*s
    for q in(-1,1): box('wood',(cx,-.05*s,q*(sh/2+.07*s)),(sw+.28*s,.16*s,.14*s)); box('wood',(cx+q*(sw/2+.07*s),-.05*s,0),(.14*s,.16*s,sh))
    box('steel',(.66*s,-.02*s,0),(.26*s,.1*s,h*.94)); 
    for z in(.40,.17): cyl('white',(.66*s,-.11*s,z*s),.075*s,.06*s,.1*s,24,rotx(rad(90))); box('dark',(.66*s,-.17*s,z*s),(.018*s,.03*s,.12*s))
    for k in range(11): box('hole',(.66*s,-.075*s,(-.05-.042*k)*s),(.18*s,.02*s,.016*s))
    for k in range(16): box('hole',(-w/2-.005,(.2+.028*k)*s,.15*s),(.02*s,.012*s,.6*s))
    for q,l in((-.55,1.1),(.42,.95)): rod('steel',(0,.4*s,h/2),(q*s,.4*s,h/2+l*s*.8),.012*s,6)
    n=14; V=[];U=[];F=[]
    for j in range(n+1):
        for i in range(n+1): a,b_=i/n*2-1,j/n*2-1; V.append(tuple(r@np.array([cx+a*sw/2,-.03*s-.075*s*(1-a*a)*(1-b_*b_)-.02*s,b_*sh/2])+np.array(c))); U.append((i/n,j/n))
    F=[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(n) for i in range(n)]
    ob,m=emit(name,(1,.05,.02),1.,name,V,F); N,L=m.node_tree.nodes,m.node_tree.links; e=[q for q in N if q.type=='EMISSION'][0]; me=ob.data; uv=me.uv_layers.new(); [setattr(l,'uv',U[l2.vertex_index]) for l,l2 in zip(uv.data,me.loops)]; me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    tc=N.new('ShaderNodeUVMap'); sp=N.new('ShaderNodeVectorMath'); sp.operation='DISTANCE'; sp.inputs[1].default_value=(.5,.5,0); L.new(tc.outputs[0],sp.inputs[0]); mr=N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=.05; mr.inputs['From Max'].default_value=.72; mr.inputs['To Min'].default_value=3.2; mr.inputs['To Max'].default_value=.25; L.new(sp.outputs['Value'],mr.inputs[0]); L.new(mr.outputs[0],e.inputs['Strength'])
    q=[tuple(r@np.array([cx+a*sw/2,-.06*s,b_*sh/2])+np.array(c)) for a,b_ in((-1,-1),(1,-1),(1,1),(-1,1))]; scr.append((name,q)); GL.append((r,np.array(c),s,cx,sw,sh)); X.pop(); return c
GL=[]
T=[crt('tv1',(-15.5,6,6.2),9.6,rad(24),rad(-5),rad(-9)),crt('tv2',(.8,17,11.2),13.2,rad(-1),rad(-7),rad(3)),crt('tv3',(17.5,5,5.4),9.,rad(-25),rad(-4),rad(11))]
m,N,L=mat('rootm'); b=N['Principled BSDF']; b.inputs['Base Color'].default_value=(.34,.018,.010,1); b.inputs['Roughness'].default_value=.24; b.inputs['Coat Weight'].default_value=.5; b.inputs['Subsurface Weight'].default_value=.15; b.inputs['Subsurface Radius'].default_value=(.6,.1,.05); g=N.new('ShaderNodeNewGeometry'); n_=N.new('ShaderNodeTexNoise'); n_.inputs['Scale'].default_value=1.6; n_.inputs['Detail'].default_value=8; L.new(g.outputs['Position'],n_.inputs['Vector']); bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.8; bp.inputs['Distance'].default_value=.12; L.new(n_.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])
def clear(p,w):
    for r_,c_,s_,cx_,sw_,sh_ in GL:
        l=r_.T@(p-c_); a,b_=l[0]-cx_,l[2]; mx,mz=sw_/2+w+.02*s_,sh_/2+w+.02*s_
        if l[1]<.15*s_ and l[1]>-1.1*s_ and abs(a)<mx and abs(b_)<mz:
            if mx-abs(a)<mz-abs(b_): l[0]=cx_+math.copysign(mx,a or 1)
            else: l[2]=math.copysign(mz,b_ or 1)
            p=r_@l+c_
    return p
def root(p0,d0,n,w,pull,dep=0):
    p=np.array(p0,float); d=np.array(d0,float); pts=[(p.copy(),w)]
    for i in range(n):
        q=np.array(pull(p)); d=d*.80+rr.normal(0,.30,3)+q*.34; d/=np.linalg.norm(d); p=p+d*.95; 
        p=clear(p,w)
        if p[2]<-.8: p[2]=-.8; d[2]=abs(d[2])*.4
        pts.append((p.copy(),w*(1-.82*i/n)))
        if dep<2 and rr.random()<.14: root(p,d+rr.normal(0,.7,3),int(n*.5),w*(1-.82*i/n)*.6,pull,dep+1)
    cu=bpy.data.curves.new('r','CURVE'); cu.dimensions='3D'; cu.bevel_depth=1.; cu.bevel_resolution=3; s=cu.splines.new('NURBS'); s.points.add(len(pts)-1); s.use_endpoint_u=True; s.order_u=4
    for q,(a,w_) in zip(s.points,pts): q.co=(*a,1); q.radius=max(w_,.015)
    ob=bpy.data.objects.new('r',cu); cu.materials.append(m); sc.collection.objects.link(ob)
for c,s in((np.array(T[0]),9.6),(np.array(T[1]),13.2),(np.array(T[2]),9.)):
    def pull(p,c=c,s=s):
        v=p-(c+[0,s*.35,0]); l=np.linalg.norm(v/[1,.9,.85])+1e-6; rad_=s*.92; t=np.cross(v/l,[.25,.1,1.]); f=np.array([0,0,0.])
        if p[1]<c[1]+.15*s and abs(p[0]-c[0])<.62*s and abs(p[2]-c[2])<.5*s: f=np.array([np.sign(p[0]-c[0]+.01)*1.1,.0,np.sign(p[2]-c[2]+.01)*1.3])
        return t*.9-(v/l)*np.clip((l-rad_)/2.2,-1.4,1.4)+f
    for k in range(19): a=rr.uniform(0,6.28); root(c+np.array([math.cos(a)*s*.95,s*.2+rr.uniform(-.3,.5)*s,-c[2]]),(0,0,1),rr.integers(26,52),rr.uniform(.16,.55),pull)
for k in range(30): # between the sets and out toward the figure
    a,b_=T[rr.integers(3)],T[rr.integers(3)]; tg=np.array(b_) if rr.random()<.55 else np.array([rr.uniform(-7,7),-18,0.]); st=np.array(a)+rr.normal(0,3,3); st[2]=abs(st[2])*.4
    root(st,rr.normal(0,1,3),rr.integers(24,44),rr.uniform(.08,.34),lambda p,tg=tg:(tg-p)/(np.linalg.norm(tg-p)+1e-6)*.9-np.array([0,0,.35])*(p[2]>1))
# one trunk per television, joining under him: a branch, merged
for c,s in zip(T,(9.6,13.2,9.)):
    c=np.array(c); a=np.array([c[0]*.92,c[1]-s*.25,.1]); z_=np.array([FIG[0],FIG[1]+1.1,.01]); 
    for q_ in range(3): t_=np.linspace(0,1,16)[:,None]; p_=a+(z_-a)*t_; p_[:,0]+=np.sin(t_[:,0]*3.14)*np.sign(c[0]-.5)*3.4+np.sin(t_[:,0]*11+q_)*.28; p_[:,2]=.12+np.abs(np.sin(t_[:,0]*7+q_*2))*.34*(1-t_[:,0])-.05; cu_=tube(p_,.17-.045*q_,'dark'); cu_.data.materials.clear(); cu_.data.materials.append(m)
# what each set is about: a window, a phone, a voice
X.append(xf(np.array(T[0])+[-9.2,.5,-1.2],rotz(rad(24)))); [box('dark',(a,0,b_),(1.5,.3,1.5)) for a in(-.85,.85) for b_ in(-.85,.85)]; [box('paint',(a,-.16,b_),(1.2,.05,1.2)) for a in(-.85,.85) for b_ in(-.85,.85)]; X.pop()
X.append(xf((-5.0,7.,3.4),rotz(rad(-8))@rotx(rad(-13)))); box('dark',(0,0,0),(3.6,.4,7.2)); box('glass',(0,-.22,0),(3.3,.03,6.8)); box('dark',(0,-.25,3.1),(.9,.03,.22)); X.pop()
X.append(xf(np.array(T[2])+[1.5,2.,7.6],rotz(rad(-25))@rotx(rad(90)))); cyl('rust',(0,0,.6),2.1,.35,3.6,28,cap=False); cyl('dark',(0,0,-1.5),.35,.5,1.,16); X.pop()
chair(4.3,-13.5,-.5,.42,.10); [tube([(4.3+math.cos(a)*1.6,-13.5+math.sin(a)*1.2,-.1),(4.3+math.cos(a)*.9,-13.5+math.sin(a)*.7,.42),(4.3+math.cos(a+.6)*.15,-13.5+math.sin(a+.6)*.15,.46)],.07,'dark') for a in np.linspace(0,6,8)]
for i in range(260): # wreckage
    x=rr.normal(0,15); y=rr.uniform(-16,24); s=rr.gamma(1.6,.45); 
    if abs(x)<5.2 and y<2: continue
    box(['dark','steel','rust','white','conc'][rr.integers(5)],(x,y,rr.uniform(-.2,.5)*s),(s*1.7,s*.9,s*.16),rotz(rr.uniform(0,6))@rotx(rr.normal(0,.6))@roty(rr.normal(0,.5)))
emit('tl',(.05,.55,.75),5.,'teal',quad((0,62,24),150,20),[(0,1,2,3)],cam=False); emit('tl2',(.06,.5,.7),16.,'teal',quad((-44,2,26),10,16,rad(90)),[(0,1,2,3)],cam=False,glossy=False); emit('tl3',(.06,.5,.7),16.,'teal',quad((44,2,26),10,16,rad(-90)),[(0,1,2,3)],cam=False,glossy=False)
box('conc',(0,70,30),(260,2,90))
for k in range(40): p=(rr.uniform(-24,24),rr.uniform(-6,20),rr.uniform(.2,3.)); s=.05; emit('sp%d'%k,(1,.12,.03),240,'root',[(p[0]+a*s,p[1]+b_*s,p[2]+d*s) for a in(-1,1) for b_ in(-1,1) for d in(-1,1)],BF.tolist())
for k in range(22): cable((rr.uniform(-40,40),rr.uniform(10,40),rr.uniform(26,40)),(rr.uniform(-30,30),rr.uniform(0,30),rr.uniform(24,42)),rr.uniform(2,9),.07) if 'cable' in globals() else None
exec(open('/root/v3/city/hall.py').read()); haze(.005); sit(); exec(open('/root/v3/city/tail.py').read())
