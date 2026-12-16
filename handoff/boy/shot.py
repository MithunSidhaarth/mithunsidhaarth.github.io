# python3 shot.py out w h spp cam   : test portrait with the site's kind of light
import sys,os; out,w,h,spp=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); cams=sys.argv[5].split(',')
import bpy,numpy as np; from mathutils import Vector,Matrix
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; exec(open('/root/boy/boy.py').read()); boy((0,0,0),int(os.environ.get('HAIR','60000')))
def chairq(s=.87,y=.065):
    bf=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath='/root/v3/ph/m/chair.shell-stacking.glb'); T=Matrix.Translation((0,y,0))@Matrix.Rotation(math.pi,4,'Z')@Matrix.Scale(s,4)
    for o in set(bpy.data.objects)-bf:
        if o.parent is None: o.matrix_world=T@o.matrix_world
chairq()
m,N,L=nt('fl'); b=N['Principled BSDF']; b.inputs['Base Color'].default_value=(.02,.02,.022,1); b.inputs['Roughness'].default_value=.12; bpy.ops.mesh.primitive_plane_add(size=40); bpy.context.object.data.materials.append(m)
wd=bpy.data.worlds.new('w'); sc.world=wd; wd.use_nodes=True; wd.node_tree.nodes['Background'].inputs[0].default_value=(.012,.013,.016,1)
def area(p,t,e,c,s,s2=None):
    l=bpy.data.lights.new('l','AREA'); l.energy=e; l.color=c; l.size=s; 
    if s2: l.shape='RECTANGLE'; l.size_y=s2
    o=bpy.data.objects.new('l',l); o.location=p; o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o)
area((-1.6,1.9,2.4),(0,0,.9),55,(.72,.85,1),.9,1.1); area((1.9,1.6,1.7),(0,0,.8),42,(1,.35,.22),.7,1.2); area((-2.2,-3.6,2.6),(0,0,.7),46,(.72,.82,1),1.6)
area((0,9,4),(0,0,1.5),160,(1,.10,.05),7,3)
cd=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cd); sc.collection.objects.link(co); sc.camera=co; sc.render.engine='CYCLES'; sc.cycles.samples=spp; sc.cycles.use_denoising=True; sc.render.resolution_x=w; sc.render.resolution_y=h; sc.view_settings.view_transform='AgX'; sc.view_settings.exposure=float(os.environ.get('EV','.6'))
C=dict(knee=((-4.5,-5.5,1.3),(-.28,.1,.36),300),back=((0,-9.8,2.05),(0.02,0,.63),205),side=((-5,-4.6,1.5),(0,0,.66),140),head=((-.6,-9.8,2.0),(.02,.2,1.02),640),front=((3.5,6,1.5),(0,0,.65),140),feet=((-1,-6,1.2),(0,.1,.15),230))
ims=[]
for k in cams:
    p,t,ln=C[k]; co.location=p; co.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); cd.lens=ln; sc.render.filepath=f'/tmp/shot_{k}.png'; bpy.ops.render.render(write_still=True); import cv2; ims.append(cv2.imread(sc.render.filepath))
cv2.imwrite(out,np.hstack(ims),[1,93])
