# he turns his head: one small picture of it for each angle, in the light of whatever place this is
sys.path.insert(0,'/root/boy'); import seated as SE,body as BO,copy,json
YAWS=np.linspace(-60,60,int(os.environ['HEADS'])); SH=dict(neck01=.14,neck02=.20,neck03=.24,head=.42); hairo=[o for o in BOY if o.name.startswith('hair')][0]; T0=hairo.matrix_world.copy(); R0,X0=Z_['headR'],Z_['headX']; A=np.array(SKIN_O.matrix_world)
def turned(y):
    BO.FIX.clear(); Q=dict(SE.Q); Q['loc']={k:v.copy() for k,v in SE.Q['loc'].items()}
    for n,w in SH.items(): Q['loc'][n]=BO.rz(np.radians(y*w))@Q['loc'][n]
    Q['loc']['head']=Q['loc']['head']@BO.ry(np.radians(y*.05))@BO.rx(np.radians(-abs(y)*.03))
    R,X=BO.pose(Q); return BO.skin(R,X,BO.P0[SKIN_U],BO.WM[SKIN_U]),R['head'],X['head']
base=Z_['body_v'][SKIN_U]; P=[turned(y) for y in YAWS]; mid=turned(0.)[0]; print('rest error',float(np.abs(mid-base).max()))
hm=BO.P0[SKIN_U][:,2]>BO.H['neck02'][2]; pts=np.concatenate([p[0][hm] for p in P]); w=pts@A[:3,:3].T+A[:3,3]; q=np.array([f2(p)[:2] for p in w[::3]]); pad=np.array([.0042,.0068]); lo=q.min(0)-pad; hi=q.max(0)+pad*[1,.2]
px=lambda v,n:round(v*n); x0,x1,y0,y1=px(lo[0],W),px(hi[0],W),px(lo[1],H),px(hi[1],H); x0,y0=x0//4*4,y0//4*4; x1,y1=x0+(x1-x0+3)//4*4,y0+(y1-y0+3)//4*4; print('crop',x0,x1,y0,y1,'size',x1-x0,y1-y0,flush=True); json.dump(dict(box=[x0/W,y0/H,(x1-x0)/W,(y1-y0)/H],px=[x1-x0,y1-y0],yaws=YAWS.tolist()),open('/root/boy/heads.json','w'))
sc.render.use_border=True; sc.render.use_crop_to_border=True; sc.render.border_min_x,sc.render.border_max_x,sc.render.border_min_y,sc.render.border_max_y=x0/W,x1/W,1-y1/H,1-y0/H; sc.render.use_persistent_data=True
pick=[int(v) for v in os.environ['PICK'].split(',')] if os.environ.get('PICK') else range(len(YAWS))
def put(i): 
    v,R,X=P[i]; SKIN_O.data.vertices.foreach_set('co',v.astype('f4').ravel()); SKIN_O.data.update(); M=np.eye(4); M[:3,:3]=R@R0.T; M[:3,3]=X-M[:3,:3]@X0; hairo.matrix_world=T0@Matrix(M.tolist())
import time; t_=time.time()
for i in pick: put(i); sc.render.filepath=out.replace('.exr',f'_{i:02d}.exr'); bpy.ops.render.render(write_still=True); print('head',i,round(time.time()-t_),flush=True)
for o in bpy.data.objects:
    if o not in BOY: o.hide_render=True
sc.render.film_transparent=True; cy.samples=12; cy.max_bounces=0
for i in pick: put(i); sc.render.filepath=out.replace('.exr',f'_a{i:02d}.exr'); bpy.ops.render.render(write_still=True)
print('masks',round(time.time()-t_),flush=True)
