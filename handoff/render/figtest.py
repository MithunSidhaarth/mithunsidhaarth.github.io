import sys; sys.argv=['x','300','400','12','/tmp/f/fig.exr']
exec(open('/root/v3/city/head.py').read())
import io
def preview(path,raw=False):
    sit()
    for k,b_ in B.items():
        if not b_.n: continue
        me=bpy.data.meshes.new(k); me.from_pydata(np.concatenate(b_.v).tolist(),[],b_.f); me.update(); ob=bpy.data.objects.new(k,me); me.materials.append(M[k]); sc.collection.objects.link(ob)
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1)
    sc.render.engine='CYCLES'; sc.cycles.samples=12; sc.cycles.use_denoising=True; sc.render.resolution_x=300; sc.render.resolution_y=400; sc.view_settings.exposure=1.5
    cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co; cam.lens=50
    for i,(dx,dy) in enumerate([(0,-4),(4,0),(-2.6,-3),(0,4)]):
        co.location=(FIG[0]+dx,FIG[1]+dy,1.2); d=Vector((FIG[0],FIG[1],.7))-co.location; co.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); sc.render.filepath=f'/tmp/f/fig{i}.png'; bpy.ops.render.render(write_still=True)
bpy.ops.import_scene.gltf(filepath='/tmp/three/examples/models/gltf/Xbot.glb'); a=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; print('BONES',[b.name for b in a.pose.bones][:70]); print('REST',{n:[round(x,2) for x in (a.matrix_world@a.data.bones[n].head_local)] for n in [b.name for b in a.pose.bones] if any(q in n for q in('Hips','Head','LeftUpLeg','LeftLeg','LeftFoot','LeftArm','LeftForeArm','LeftHand')) and 'Thumb' not in n and 'Index' not in n}); print([ (o.name,o.type) for o in bpy.data.objects])
for o in list(bpy.data.objects): bpy.data.objects.remove(o,do_unlink=True)
preview('x')
