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
    z=np.load('/root/v3/city/person.npz'); off=np.array([FIG[0],FIG[1],-.02]); hd=z['head']+off
    def ob(n,v,f,m):
        me=bpy.data.meshes.new(n); me.from_pydata((v+off).tolist(),[],[list(dict.fromkeys(q)) for q in f.tolist()]); me.update(); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); o=bpy.data.objects.new(n,me); me.materials.append(m); sc.collection.objects.link(o); o.pass_index=2
    ob('top',z['top_v'],z['top_f'],cloth('hoodie',(.040,.037,.038),.85)); ob('leg',z['leg_v'],z['leg_f'],cloth('denim',(.020,.024,.034),.8,.3)); sk=mat('skin'); b=sk[1]['Principled BSDF']; b.inputs['Base Color'].default_value=(.30,.165,.10,1); b.inputs['Roughness'].default_value=.5; b.inputs['Subsurface Weight'].default_value=.12; b.inputs['Subsurface Radius'].default_value=(.02,.008,.004); ob('skin',z['skin_v'],z['skin_f'],sk[0])
    c=(hd[0]+hd[1])/2; H2=(hd[1]-hd[0])/2; r=np.random.default_rng(3)
    # the hood, fallen on his shoulders
    nu,nv=72,18; a=np.linspace(0,2*np.pi,nu,endpoint=False); q=np.linspace(0,2*np.pi,nv,endpoint=False); A,Q=np.meshgrid(a,q,indexing='ij'); back=.5-.5*np.sin(A); w=.026+.030*back+.006*np.sin(A*5+1)+.004*np.sin(A*9); hx=.098+.012*back; nk=np.array([c[0],hd[0][1]+.075,hd[0][2]-.055]); v=np.stack([nk[0]+np.cos(A)*(hx+np.cos(Q)*w),nk[1]+np.sin(A)*(.095+np.cos(Q)*w)-back*.03,nk[2]+np.sin(Q)*w*1.25-back*.035+.02*np.sin(A)],-1).reshape(-1,3); f=np.array([[i*nv+j,((i+1)%nu)*nv+j,((i+1)%nu)*nv+(j+1)%nv,i*nv+(j+1)%nv] for i in range(nu) for j in range(nv)]); ob('hood',v-off,f,bpy.data.materials['hoodie'])
    # hair: thirty thousand strands growing from a crown
    n=60000 if os.environ.get('FIGURE') else 30000; u=r.normal(size=(n*2,3)); u/=np.linalg.norm(u,axis=1)[:,None]; u=u[(u[:,2]>-.05)|((u[:,1]<-.1)&(u[:,2]>-.62))][:n]; n=len(u); base=c+[0,0,.004]+u*H2*[1.0,.98,1.0]; cr=np.array([.015,-.06,.1]); d=u*[.16,.16,.10]+np.cross(u,[.25,0,1.])*.75+np.array([.1,-.35,-.75])*(1.1-u[:,2:3].clip(0,1)); cl=np.sin(u[:,0:1]*41)*np.cos(u[:,1:2]*37); d=d+r.normal(0,.13,d.shape)+cl*.30; d/=np.linalg.norm(d,axis=1)[:,None]; l=r.uniform(.030,.062,n)[:,None]; s=np.cross(d,u); s/=np.linalg.norm(s,axis=1)[:,None]+1e-6; s*=.00048 if os.environ.get('FIGURE') else .00075
    p1=base+d*l*.5+u*.009; p2=base+d*l+u*.007; v=np.stack([base-s,base+s,p1+s,p1-s,p2],1).reshape(-1,3); fs=[]; [fs.extend([(5*i,5*i+1,5*i+2,5*i+3),(5*i+3,5*i+2,5*i+4)]) for i in range(n)]; me=bpy.data.meshes.new('hair'); me.from_pydata(v.tolist(),[],fs); hm,N,L=mat('hairm'); b=N['Principled BSDF']; b.inputs['Base Color'].default_value=(.010,.008,.007,1); b.inputs['Roughness'].default_value=.34; b.inputs['Anisotropic'].default_value=.6; me.materials.append(hm); o=bpy.data.objects.new('hair',me); sc.collection.objects.link(o); o.pass_index=2
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1,location=tuple(c+[0,0,.004]),segments=48,ring_count=30); k=bpy.context.object; k.scale=tuple(H2*[1.0,.97,1.0]); k.data.materials.append(hm); k.pass_index=2
    for s_ in(-1,1): bpy.ops.mesh.primitive_uv_sphere_add(radius=1,location=(c[0]+s_*H2[0]*1.02,c[1]+.005,c[2]-.018),segments=20,ring_count=14); k=bpy.context.object; k.scale=(.010,.020,.032); k.rotation_euler=(rad(10),0,s_*rad(-18)); k.data.materials.append(sk[0]); k.pass_index=2; bpy.ops.object.shade_smooth()
    chair(FIG[0],FIG[1]-(.085 if os.environ.get('FIGURE') else .02),0.)
    if os.environ.get('FIGURE'): # kicker, hair light and a soft fill, only for his own close-up
        K=float(os.environ.get('KICK','1'))
        emit('kicker',(.72,.85,1.),34.*K,'sky',quad((-1.5,-21.9,2.7),.9,1.1,rad(-38),rad(-30)),[(0,1,2,3)],cam=False,glossy=False); emit('kicker2',(1.,.50,.34),22.*K,'sky',quad((1.7,-22.1,2.2),.7,1.2,rad(40),rad(-24)),[(0,1,2,3)],cam=False,glossy=False); emit('fill',(.62,.74,1.),5.*K,'sky',quad((-2.4,-29.5,3.4),2.2,1.6,rad(204),rad(16)),[(0,1,2,3)],cam=False,glossy=False)
        for n_ in('kicker','kicker2','fill'): bpy.data.objects[n_].visible_volume_scatter=False

def spill(k=7.):
    """what a real LED wall does to a street: throws its average colour a long way"""
    for n_,q_ in list(scr):
        im=bpy.data.images.get(n_+'.png')
        if im is None: continue
        a=np.array(im.pixels[:],np.float32).reshape(-1,4)[::97,:3]; c=(a**2.2).mean(0); q=np.array(q_); u=q[1]-q[0]; v=q[3]-q[0]; nn=np.cross(u,v); nn/=np.linalg.norm(nn); cen=q.mean(0); nn*=np.sign(np.dot(nn,np.array([0,-34,2])-cen)); w=q+nn*.9; emit('sp_'+n_,tuple(c/max(c.max(),1e-4)),k*float(c.max())**.6,n_,w.tolist(),[(0,1,2,3)],cam=False,glossy=False)
