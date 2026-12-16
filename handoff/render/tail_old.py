for k,b_ in B.items():
    if not b_.n: continue
    me=bpy.data.meshes.new(k); me.from_pydata(np.concatenate(b_.v).tolist(),[],b_.f); me.update(); ob=bpy.data.objects.new(k,me); me.materials.append(M[k]); sc.collection.objects.link(ob)
    if k in('cab','paint','white'): pass
# water
wm,N,L=mat('water'); b=N['Principled BSDF']; b.inputs['Base Color'].default_value=(.004,.006,.006,1); b.inputs['Roughness'].default_value=.015; b.inputs['IOR'].default_value=1.5; b.inputs['Specular IOR Level'].default_value=.85
ge=N.new('ShaderNodeNewGeometry'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,.45,1); L.new(ge.outputs['Position'],mp.inputs[0]); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=1.1; n.inputs['Detail'].default_value=5; L.new(mp.outputs[0],n.inputs['Vector']); bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.10; bp.inputs['Distance'].default_value=.05; L.new(n.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])
me=bpy.data.meshes.new('water'); me.from_pydata([(-400,-60,0),(400,-60,0),(400,900,0),(-400,900,0)],[],[(0,1,2,3)]); me.update(); ob=bpy.data.objects.new('water',me); me.materials.append(wm); sc.collection.objects.link(ob); ob.pass_index=1

def setworld(col,st): 
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; b=w.node_tree.nodes['Background']; b.inputs[0].default_value=(*col,1); b.inputs[1].default_value=st; w.lightgroup='sky'
if SKY=='storm':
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
else: setworld(*SKY)
cam=bpy.data.cameras.new('cam'); co=bpy.data.objects.new('cam',cam); sc.collection.objects.link(co); sc.camera=co; co.location=(0,-34,2.1); co.rotation_euler=(rad(97.2),0,0); cam.lens=23.5; cam.clip_end=1500
sc.render.engine='CYCLES'; cy=sc.cycles; cy.samples=S; cy.use_denoising=False; cy.max_bounces=5; cy.diffuse_bounces=2; cy.glossy_bounces=4; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.02; cy.sample_clamp_indirect=5; cy.caustics_reflective=False; cy.caustics_refractive=False
sc.render.resolution_x,sc.render.resolution_y=W,H; vl=sc.view_layers[0]; vl.use_pass_normal=True; vl.use_pass_object_index=True; vl.cycles.denoising_store_passes=True
for n_ in GROUPS: vl.lightgroups.add(name=n_)
s_=sc.render.image_settings
if hasattr(s_,'media_type'): s_.media_type='MULTI_LAYER_IMAGE'
s_.file_format='OPEN_EXR_MULTILAYER'; s_.color_depth='16'; sc.render.filepath=out
from bpy_extras.object_utils import world_to_camera_view as wc
bpy.context.view_layer.update(); f2=lambda p:(lambda q:[round(q.x,5),round(1-q.y,5),round(q.z,2)])(wc(sc,co,Vector(p)))
def pk(q): a=[f2(p) for p in q]; return {'w':[[round(float(v),3) for v in p] for p in q],'q':[p[:2] for p in a],'z':round(sum(p[2] for p in a)/4,1),'m':[f2((p[0],p[1],-p[2]))[:2] for p in q]}
json.dump({'quads':{n_:pk(q) for n_,q in scr},'horizon':f2((0,1e5,0))[1]},open(out.replace('.exr','.json'),'w')); print('polys',sum(len(b_.f) for b_ in B.values()))
bpy.ops.render.render(write_still=True)
