def wetfloor(tile=3.,pud=.5,col=(.5,.5,.5),size=(-60,60,-60,60),z=0.,src='floor.concrete',depth=.0,edge=.1,ns=.35,rip=0.):
    """scanned concrete with real puddles: where a low noise dips, the surface goes mirror flat and dark"""
    m,N,L=mat('wetfloor'); b=N['Principled BSDF']; g=N.new('ShaderNodeNewGeometry')
    mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1/tile,)*3; L.new(g.outputs['Position'],mp.inputs[0])
    def im(k,d): t=N.new('ShaderNodeTexImage'); t.image=ld(PM+f'{src}_{k}.png',d); L.new(mp.outputs[0],t.inputs[0]); return t.outputs[0]
    n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=ns; n.inputs['Detail'].default_value=7; n.inputs['Roughness'].default_value=.55; L.new(g.outputs['Position'],n.inputs['Vector'])
    mr=N.new('ShaderNodeMapRange'); mr.interpolation_type='SMOOTHSTEP'; mr.inputs['From Min'].default_value=pud-edge; mr.inputs['From Max'].default_value=pud; L.new(n.outputs[0],mr.inputs[0]) # 0 puddle 1 dry-ish
    c=im('col',False); mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; L.new(mr.outputs[0],mx.inputs[0]); wt=N.new('ShaderNodeMix'); wt.data_type='RGBA'; wt.blend_type='MULTIPLY'; wt.inputs[0].default_value=1; L.new(c,wt.inputs[6]); wt.inputs[7].default_value=(col[0]*.32,col[1]*.32,col[2]*.32,1); dr=N.new('ShaderNodeMix'); dr.data_type='RGBA'; dr.blend_type='MULTIPLY'; dr.inputs[0].default_value=1; L.new(c,dr.inputs[6]); dr.inputs[7].default_value=(*col,1)
    L.new(wt.outputs[2],mx.inputs[6]); L.new(dr.outputs[2],mx.inputs[7]); L.new(mx.outputs[2],b.inputs['Base Color'])
    r=N.new('ShaderNodeMapRange'); r.inputs['To Min'].default_value=.02; r.inputs['To Max'].default_value=.34; L.new(mr.outputs[0],r.inputs[0]); L.new(r.outputs[0],b.inputs['Roughness'])
    nm=N.new('ShaderNodeNormalMap'); L.new(im('nrm',True),nm.inputs['Color']); L.new(mr.outputs[0],nm.inputs['Strength'])
    bp=N.new('ShaderNodeBump'); rp=N.new('ShaderNodeTexNoise'); rp.inputs['Scale'].default_value=2.2; rp.inputs['Detail'].default_value=3; L.new(g.outputs['Position'],rp.inputs['Vector']); L.new(rp.outputs[0],bp.inputs['Height']); bp.inputs['Strength'].default_value=.05; bp.inputs['Distance'].default_value=.03; L.new(nm.outputs[0],bp.inputs['Normal']); L.new(bp.outputs[0],b.inputs['Normal'])
    x0,x1,y0,y1=size; me=bpy.data.meshes.new('floor'); me.from_pydata([(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],[],[(0,1,2,3)]); me.update(); ob=bpy.data.objects.new('floor',me); me.materials.append(m); sc.collection.objects.link(ob); ob.pass_index=1; return ob
def fog(d,c,s,an=.4):
    m=bpy.data.materials.new('haze'); m.use_nodes=True; N,L=m.node_tree.nodes,m.node_tree.links; N.clear(); o=N.new('ShaderNodeOutputMaterial'); v=N.new('ShaderNodeVolumeScatter'); v.inputs['Density'].default_value=d; v.inputs['Anisotropy'].default_value=an; L.new(v.outputs[0],o.inputs['Volume'])
    bpy.ops.mesh.primitive_cube_add(size=1,location=c); q=bpy.context.object; q.scale=s; q.data.materials.append(m)
