# the hall: one building used by the hero, the writings and the ending
def hall(back=25.5,open_door=True,dw=10.5,dh=25.):
    r=np.random.default_rng(5)
    def slab(c,d): box('conc',c,d)
    if open_door:
        for s in(-1,1): slab((s*(dw/2+20),back+1.5,20),(40,3,44))
        slab((0,back+1.5,dh+10),(dw,3,20))
        for s in(-1,1): slab((s*(dw/2+.45),back-.1,dh/2),(.9,2.6,dh+.9))
        slab((0,back-.1,dh+.45),(dw+1.8,2.6,.9))
    else: slab((0,back+1.5,20),(90,3,44))
    # poured in lifts: joints, tie holes, offsets that catch light
    for z in np.arange(3.2,38,3.6):
        for s in(-1,1): box('hole',(s*(dw/2+21),back-.005,z),(40,.05,.06))
    for x in np.arange(-38,39,4.2):
        if abs(x)>dw/2+1: box('hole',(x,back-.005,20),(.05,.05,44))
        for z in np.arange(1.4,36,3.6):
            for q in(1.0,3.1):
                if abs(x+q)>dw/2+1.2: cyl('hole',(x+q,back-.01,z),.07,.07,.06,10,rotx(rad(90)))
    for s in(-1,1):
        slab((s*31.5,-2,20),(3,60,44))
        for i,y in enumerate(np.arange(-20,24,8.6)):
            slab((s*28.2,y,20),(3.6,2.2,44)); slab((s*27.4,y,.4),(5.4,3.4,1.8)); box('steel',(s*26.35,y,6.2),(.12,2.3,.5)); box('steel',(s*26.35,y,13.),(.12,2.3,.3))
            rod('rust',(s*26.6,y+1.5,-1),(s*26.6,y+1.5,34),.14,10); [cyl('rust',(s*26.6,y+1.5,z),.2,.2,.12,10) for z in np.arange(2,34,4.)]
        for z in(9.,17.5): # galleries
            slab((s*28.6,1,z),(5.2,52,.45)); [rod('steel',(s*26.1,y,z+.2),(s*26.1,y,z+1.35),.035,5) for y in np.arange(-22,25,1.45)]; [rod('steel',(s*26.1,-22,z+q),(s*26.1,24.5,z+q),.035,5) for q in(.55,.95,1.35)]
        for z in(21.,22.1): rod('rust',(s*29.2,-22,z),(s*29.2,25,z),.28,12)
    # roof: trusses and a broken skylight
    for y in np.arange(-14,26,6.5):
        for z in(30.5,33.2): rod('steel',(-31,y,z),(31,y,z),.14,6)
        xs=np.arange(-30,31,3.); [rod('steel',(a,y,30.5 if i%2 else 33.2),(b_,y,33.2 if i%2 else 30.5),.075,5) for i,(a,b_) in enumerate(zip(xs[:-1],xs[1:]))]
    for s in(-1,1): slab((s*24,4,34.2),(22,62,.6))
    for x in np.arange(-13,13.1,2.6): rod('steel',(x,-26,34.),(x,26,34.),.06,4)
    for y in np.arange(-26,26,2.6):
        for x in np.arange(-13,12,2.6):
            if r.random()<.45: box('glass',(x+1.3,y+1.3,34.),(2.5,2.5,.04))
    for k in range(9): # things that hang
        x,y=r.uniform(-24,24),r.uniform(4,23); l=r.uniform(5,17); rod('steel',(x,y,33),(x+r.normal(0,.2),y,33-l),.025,4)
    # what came down
    for k in range(46):
        x=r.choice([-1,1])*r.uniform(9,25); y=r.uniform(-18,23); s=r.gamma(2.,.34); box('conc',(x,y,r.uniform(-.25,.15)*s),(s*r.uniform(.8,2.4),s*r.uniform(.6,1.5),s*r.uniform(.15,.5)),rotz(r.uniform(0,6))@rotx(r.normal(0,.35))@roty(r.normal(0,.3)))
        if k%3==0: a=np.array([x,y,.2]); [rod('rust',a,a+[r.normal(0,.8),r.normal(0,.5),r.uniform(.4,1.6)],.018,4) for _ in range(4)]
    for k in range(220): # leaves and paper on the water
        x=r.normal(0,15); y=r.uniform(-27,18); s=r.uniform(.03,.10); box('white' if k%6==0 else 'leaf',(x,y,.004),(s*1.8,s,.004),rotz(r.uniform(0,6)))
def sky_light(st=1.):
    emit('moon',(.42,.62,1.),9.*st,'sky',quad((0,0,39),24,50,0,rad(90)),[(0,1,2,3)],cam=True,glossy=True)
    emit('moon2',(.42,.62,1.),60.*st,'sky',quad((-9,-33,17),5,5,rad(200),rad(-35)),[(0,1,2,3)],cam=False,glossy=False)
def haze(d=.006):
    m=bpy.data.materials.new('haze'); m.use_nodes=True; N,L=m.node_tree.nodes,m.node_tree.links; N.clear(); o=N.new('ShaderNodeOutputMaterial'); v=N.new('ShaderNodeVolumeScatter'); v.inputs['Density'].default_value=d; v.inputs['Anisotropy'].default_value=.45; v.inputs['Color'].default_value=(.9,.95,1,1); L.new(v.outputs[0],o.inputs['Volume'])
    bpy.ops.mesh.primitive_cube_add(size=1,location=(0,-5,20.05)); c=bpy.context.object; c.scale=(60,64,40); c.data.materials.append(m)
