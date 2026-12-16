import sys; sys.argv=['x','700','620','24','/tmp/f/fig2.png']
exec(open('/root/v3/city/head.py').read()); exec(open('/root/v3/city/real.py').read())
sit()
for k,b_ in B.items():
    if not b_.n: continue
    me=bpy.data.meshes.new(k); me.from_pydata(np.concatenate(b_.v).tolist(),[],b_.f); ob=bpy.data.objects.new(k,me); me.materials.append(M[k]); sc.collection.objects.link(ob)
emit('k',(1,.45,.3),26,'a',quad((1.5,-18,3.5),5,3,0),[(0,1,2,3)]); emit('f',(.6,.75,1),9,'a',quad((-3.5,-27.5,3.6),2,2,rad(140)),[(0,1,2,3)]); box('conc',(0,-24,-.1),(40,40,.1))
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[1].default_value=.25
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co; co.location=(-1.1,-27.8,1.6); d=Vector((0,-24.2,.72))-co.location; co.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); cam.lens=62
sc.render.engine='CYCLES'; sc.cycles.samples=24; sc.cycles.use_denoising=False; sc.render.resolution_x,sc.render.resolution_y=700,620; sc.render.filepath=out; sc.view_settings.view_transform='AgX'; bpy.ops.render.render(write_still=True)
