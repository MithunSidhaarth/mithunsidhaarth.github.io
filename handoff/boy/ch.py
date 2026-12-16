import bpy,numpy as np,sys,glob
sys.argv=['x','64','40','1','/tmp/x.exr']
src=open('/root/v3/city/head.py').read(); exec(src); exec(open('/root/v3/city/real.py').read())
n0=set(bpy.data.objects); chair(0,0,0.); V=[]
for o in set(bpy.data.objects)-n0:
    if o.type=='MESH': V.append(np.array([tuple(o.matrix_world@v.co) for v in o.data.vertices])); print(o.name,len(V[-1]),V[-1].min(0).round(3),V[-1].max(0).round(3),[m.name for m in o.data.materials])
V=np.concatenate(V); hi=V[V[:,2]>.6]; print('back',hi.min(0).round(3),hi.max(0).round(3)); st=V[(V[:,2]>.38)&(V[:,2]<.5)&(abs(V[:,0])<.1)]; print('seat',st.min(0).round(3),st.max(0).round(3)); lo=V[V[:,2]<.05]; print('feet',lo.min(0).round(3),lo.max(0).round(3))
np.save('/root/boy/chair.npy',V)
