# everything that makes it look photographed: scanned surfaces, a clothed person, a real chair, a lens
PM='/root/v3/ph/m/'; IMG={}
def ld(p,data=False):
    if p not in IMG: IMG[p]=bpy.data.images.load(p); IMG[p].colorspace_settings.name='Non-Color' if data else 'sRGB'
    return IMG[p]
def photo(name,src,tile=4.,tint=(1,1,1),dirt=.75,rough=1.,nrm=1.,wet=1.6,seed=0.,streak=.6,metal=0.):
    """box-projected scan + large scale staining + vertical leaks + a wet, algae-dark tide line"""
    m,N,L=mat(name); b=N['Principled BSDF']; g=N.new('ShaderNodeNewGeometry')
    def nd(t,**k):
        x=N.new('ShaderNode'+t)
        for a,v in k.items(): setattr(x,a,v)
        return x
    def mth(op,a,b_=None,cl=False):
        x=nd('Math',operation=op,use_clamp=cl)
        for i,v in enumerate((a,b_)):
            if v is None: continue
            if isinstance(v,(int,float)): x.inputs[i].default_value=v
            else: L.new(v,x.inputs[i])
        return x.outputs[0]
    def noise(s,d,z=1.,off=0.):
        mp=nd('Mapping'); mp.inputs['Scale'].default_value=(1,1,z); mp.inputs['Location'].default_value=(off,off*.7,off*.3); L.new(g.outputs['Position'],mp.inputs[0]); n=nd('TexNoise'); n.inputs['Scale'].default_value=s; n.inputs['Detail'].default_value=d; n.inputs['Roughness'].default_value=.62; L.new(mp.outputs[0],n.inputs['Vector']); return n.outputs[0]
    def rng_(v,a,b_,c=0.,d=1.):
        x=nd('MapRange'); x.interpolation_type='SMOOTHSTEP'; [setattr(x.inputs[k],'default_value',q) for k,q in(('From Min',a),('From Max',b_),('To Min',c),('To Max',d))]; L.new(v,x.inputs[0]); return x.outputs[0]
    mp=nd('Mapping'); mp.inputs['Scale'].default_value=(1/tile,)*3; mp.inputs['Location'].default_value=(seed,seed*.37,seed*.61); L.new(g.outputs['Position'],mp.inputs[0])
    def im(k,d):
        t=nd('TexImage',projection='BOX',projection_blend=.25); t.image=ld(PM+f'{src}_{k}.png',d); L.new(mp.outputs[0],t.inputs[0]); return t.outputs[0]
    col=im('col',False); orm=nd('SeparateColor'); L.new(im('orm',True),orm.inputs[0]); nt=im('nrm',True)
    big=noise(.11,7,1.,seed+3); leak=noise(1.3,9,.045,seed+9); fine=noise(2.6,9,.5,seed+1)
    stain=mth('MULTIPLY',rng_(big,.36,.62),1.); drip=mth('MULTIPLY',rng_(leak,.46,.70),streak); sx=nd('SeparateXYZ'); L.new(g.outputs['Position'],sx.inputs[0]); tide=rng_(mth('ADD',sx.outputs[2],mth('MULTIPLY',fine,-1.6)),-.7,wet)
    k=mth('MULTIPLY',mth('ADD',1-dirt,mth('MULTIPLY',stain,dirt)),mth('SUBTRACT',1.,mth('MULTIPLY',drip,.62))); k=mth('MULTIPLY',k,mth('ADD',mth('MULTIPLY',fine,.7),.62)); k=mth('MULTIPLY',k,mth('ADD',.10,mth('MULTIPLY',tide,.90)))
    mx=nd('Mix',data_type='RGBA',blend_type='MULTIPLY'); mx.inputs[0].default_value=1.; L.new(col,mx.inputs[6]); mx.inputs[7].default_value=(*tint,1); hv=nd('Mix',data_type='RGBA',blend_type='MULTIPLY'); hv.inputs[0].default_value=1.; L.new(mx.outputs[2],hv.inputs[6]); cc=nd('CombineColor'); [L.new(k,cc.inputs[i]) for i in range(3)]; L.new(cc.outputs[0],hv.inputs[7]); L.new(hv.outputs[2],b.inputs['Base Color'])
    r=mth('MULTIPLY',orm.outputs[1],rough); r=mth('MULTIPLY',r,mth('ADD',.16,mth('MULTIPLY',tide,.84))); r=mth('MULTIPLY',r,mth('SUBTRACT',1.,mth('MULTIPLY',drip,.6))); L.new(r,b.inputs['Roughness']); b.inputs['Metallic'].default_value=metal
    nm=nd('NormalMap'); nm.inputs['Strength'].default_value=nrm; L.new(nt,nm.inputs['Color']); bp=nd('Bump'); bp.inputs['Strength'].default_value=.35; bp.inputs['Distance'].default_value=.06; L.new(fine,bp.inputs['Height']); L.new(nm.outputs[0],bp.inputs['Normal']); L.new(bp.outputs[0],b.inputs['Normal']); return m
for k,a in dict(conc=('wall.concrete',5.5,(.62,.62,.60)),lime=('wall.plaster-white',3.,(.75,.71,.62)),brick=('wall.brick-red',3.2,(.55,.42,.38)),brown=('wall.plaster-clay',4.,(.62,.55,.50)),wood=('timber.grey-oak',1.6,(.20,.145,.10)),white=('wall.plaster-white',1.5,(.8,.8,.78))).items(): M[k]=photo(k,a[0],a[1],a[2],seed=len(k)*1.7)
M['steel']=photo('steel2','wall.plaster-clay',1.1,(.13,.115,.11),dirt=.7,rough=.62,streak=.9,metal=.75); M['rust']=photo('rust2','floor.concrete',1.2,(.55,.21,.09),dirt=.6,streak=.8); M['dark']=photo('dark2','wall.plaster-clay',.9,(.07,.07,.075),dirt=.6,rough=.7,streak=.6)
def chair(x,y,yaw=0.,dz=0.,tilt=0.,k=None,lg=None):
    before=set(bpy.data.objects)
    if 'CH' not in globals():
        bpy.ops.import_scene.gltf(filepath=PM+'chair.shell-stacking.glb'); nw=[o for o in bpy.data.objects if o not in before]; g=[]
        for o in nw:
            if o.type=='MESH': g.append((o.data,np.array(o.matrix_world)))
        for o in nw: bpy.data.objects.remove(o,do_unlink=True)
        globals()['CH']=g
        for me,_ in g:
            for m_ in me.materials:
                b=m_.node_tree.nodes.get('Principled BSDF')
                if b: # darker, damp
                    s=[l for l in m_.node_tree.links if l.to_socket==b.inputs['Base Color']]
                    if s: src=s[0].from_socket; mx=m_.node_tree.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1.; mx.inputs[7].default_value=(.50,.44,.40,1); m_.node_tree.links.new(src,mx.inputs[6]); m_.node_tree.links.new(mx.outputs[2],b.inputs['Base Color'])
    for me,mw in CH:
        o=bpy.data.objects.new('chair',me); T=np.eye(4); T[:3,:3]=rotz(yaw+CHYAW)@rotx(tilt); T[:3,3]=(x,y,dz-.02); o.matrix_world=Matrix((T@mw).tolist()); sc.collection.objects.link(o)
CHYAW=0.
def cloth(name,col,r,sheen=.5,weave=260.):
    m,N,L=mat(name); b=N['Principled BSDF']; b.inputs['Roughness'].default_value=r; b.inputs['Sheen Weight'].default_value=sheen; b.inputs['Sheen Roughness'].default_value=.5; g=N.new('ShaderNodeNewGeometry'); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=7; n.inputs['Detail'].default_value=10; L.new(g.outputs['Position'],n.inputs['Vector']); c=N.new('ShaderNodeValToRGB'); c.color_ramp.elements[0].color=(*[x*.5 for x in col],1); c.color_ramp.elements[1].color=(*[x*1.3 for x in col],1); c.color_ramp.elements[0].position=.3; c.color_ramp.elements[1].position=.7; L.new(n.outputs[0],c.inputs[0]); L.new(c.outputs[0],b.inputs['Base Color'])
    n2=N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=weave; n2.inputs['Detail'].default_value=2; L.new(g.outputs['Position'],n2.inputs['Vector']); bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.5; bp.inputs['Distance'].default_value=.0015; L.new(n2.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal']); return m
def sit():
    """him: an anatomical body in simulated clothes, sitting backwards on the chair"""
    g=globals(); b0=set(bpy.data.objects); exec(open('/root/boy/boy.py').read(),g); g['boy']((0,0,0),int(os.environ.get('HAIR','90000')))
    bf=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=PM+'chair.shell-stacking.glb'); T=Matrix.Translation((0,.065,0))@Matrix.Rotation(math.pi,4,'Z')@Matrix.Scale(.87,4); nw=[o for o in bpy.data.objects if o not in bf]
    for o in nw:
        if o.parent is None: o.matrix_world=T@o.matrix_world
    for o in nw:
        if o.type!='MESH': continue
        for m_ in o.data.materials:
            b_=m_.node_tree.nodes.get('Principled BSDF'); bc=b_.inputs['Base Color']
            if 'worn' in m_: continue
            m_['worn']=1; L_=m_.node_tree.links; N_=m_.node_tree.nodes; src=bc.links[0].from_socket if bc.links else None; bw=N_.new('ShaderNodeRGBToBW'); rm=N_.new('ShaderNodeMapRange'); rm.inputs['To Max'].default_value=.10; cc=N_.new('ShaderNodeCombineColor')
            if src: L_.new(src,bw.inputs[0])
            else: bw.inputs[0].default_value=bc.default_value
            L_.new(bw.outputs[0],rm.inputs[0]); [L_.new(rm.outputs[0],cc.inputs[k_]) for k_ in range(3)]; L_.new(cc.outputs[0],bc)
    bpy.context.view_layer.update(); T=Matrix.Translation((FIG[0],FIG[1],-.03))@Matrix.Scale(float(os.environ.get('BIG','1.4')),4) # he holds the frame
    for o in set(bpy.data.objects)-b0:
        if o.parent is None: o.matrix_world=T@o.matrix_world
    if os.environ.get('NOBOY'):
        for o in BOY: o.hide_render=True
    if os.environ.get('FIGURE'): # kicker, hair light and a soft fill, only for his own close-up
        K=float(os.environ.get('KICK','1')); nm=os.path.basename(sys.argv[0])[2:-3]
        # only the light that place really has: two rims from the far side in its own colours, and a breath of bounce off the water
        A,B_,F_,ka,kb,kf=dict(hero=((1,.10,.045),(1,.13,.06),(1,.22,.16),34,30,1.6),city=((1,.50,.20),(1,.22,.10),(1,.55,.34),26,20,1.6),wall=((.62,.78,1.),(1,.16,.10),(.70,.80,1.),22,16,1.5),mono=((1,.36,.18),(1,.36,.18),(1,.55,.40),20,20,1.5),tv=((.30,.78,.85),(1,.12,.06),(.9,.35,.28),18,26,1.5),green=((1,.16,.08),(.72,1.,.70),(1,.35,.26),22,16,1.5),end=((.70,.84,1.),(1,.12,.06),(.70,.80,1.),20,16,1.5))[nm]
        emit('kicker',A,ka*K,'sky',quad((-2.3,-21.2,2.6),.9,1.5,rad(46),rad(20)),[(0,1,2,3)],cam=False,glossy=False); emit('kicker2',B_,kb*K,'sky',quad((2.4,-21.3,2.4),.9,1.5,rad(-48),rad(18)),[(0,1,2,3)],cam=False,glossy=False); emit('fill',F_,kf*1.3,'sky',quad((-2.0,-30.5,.35),3.0,.7,rad(164),rad(-12)),[(0,1,2,3)],cam=False,glossy=False)
        for n_ in('kicker','kicker2','fill'): bpy.data.objects[n_].visible_volume_scatter=False

def spill(k=7.):
    """what a real LED wall does to a street: throws its average colour a long way"""
    for n_,q_ in list(scr):
        im=bpy.data.images.get(n_+'.png')
        if im is None: continue
        a=np.array(im.pixels[:],np.float32).reshape(-1,4)[::97,:3]; c=(a**2.2).mean(0); q=np.array(q_); u=q[1]-q[0]; v=q[3]-q[0]; nn=np.cross(u,v); nn/=np.linalg.norm(nn); cen=q.mean(0); nn*=np.sign(np.dot(nn,np.array([0,-34,2])-cen)); w=q+nn*.9; emit('sp_'+n_,tuple(c/max(c.max(),1e-4)),k*float(c.max())**.6,n_,w.tolist(),[(0,1,2,3)],cam=False,glossy=False)
