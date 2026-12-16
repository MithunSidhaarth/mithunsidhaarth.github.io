import sys; sys.path.insert(0,'/root/boy'); from seated import *; import bpy,math
R,X=pose(Q); P=skin(R,X,P0,WM); bf=G['body']
for k in('upperleg01.L','lowerleg01.L','foot.L','lowerleg01.R','foot.R','upperarm01.L','lowerarm01.L','wrist.L','upperarm01.R','lowerarm01.R','wrist.R','head'): print(k,X[k].round(3))
b=P[sorted({i for f in bf for i in f})]; print('min z',b[:,2].min(),'top',b[:,2].max())
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
me=bpy.data.meshes.new('b'); me.from_pydata(P.tolist(),[],bf); o=bpy.data.objects.new('b',me); sc.collection.objects.link(o); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); m=bpy.data.materials.new('m'); me.materials.append(m); o.modifiers.new('s','SUBSURF').render_levels=1
def bx(c,s):
    bpy.ops.mesh.primitive_cube_add(location=c); bpy.context.object.scale=[q/2 for q in s]
bx((0,0,.43),(.42,.42,.02)); bx((0,.21,.72),(.40,.02,.18)); [bx((a,b_,.21),(.025,.025,.42)) for a in(-.19,.19) for b_ in(-.19,.19)]; bpy.ops.mesh.primitive_plane_add(size=20)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.5,.5,.55,1)
l=bpy.data.lights.new('l','AREA'); l.energy=120; l.size=2; lo=bpy.data.objects.new('l',l); lo.location=(-2,-2,3); from mathutils import Vector; lo.rotation_euler=(-Vector((-2,-2,2.3))).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(lo)
c=bpy.data.cameras.new('c'); c.lens=60; co=bpy.data.objects.new('c',c); sc.collection.objects.link(co); sc.camera=co
sc.render.engine='CYCLES'; sc.cycles.samples=10; sc.cycles.use_denoising=True; sc.render.resolution_x=440; sc.render.resolution_y=560
for i,p in enumerate([(0,-3.6,1.3),(-3.2,-1.2,1.1),(2.4,2.6,1.4)]):
    co.location=p; co.rotation_euler=(Vector((0,0,.66))-Vector(p)).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=f'/root/boy/l{i}.png'; bpy.ops.render.render(write_still=True)
import cv2; cv2.imwrite('/root/boy/l.jpg',np.hstack([cv2.imread(f'/root/boy/l{i}.png') for i in range(3)]))
