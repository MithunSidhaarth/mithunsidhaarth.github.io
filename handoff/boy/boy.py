# builds the dressed boy into the current scene.  exec'd inside real.py's namespace (sc, mat, photo, rad, np, bpy available)
import numpy as np,bpy,math
Z_=np.load('/root/boy/boy.npz'); BOY=[]
def add(n,V,F,m,smooth=True,attrs={}):
    me=bpy.data.meshes.new(n); F=np.asarray(F); me.from_pydata(np.asarray(V,float).tolist(),[],[list(dict.fromkeys(map(int,q))) for q in F]); me.update(); me.polygons.foreach_set('use_smooth',[smooth]*len(me.polygons))
    for k,a in attrs.items():
        a=np.asarray(a,np.float32)
        if a.ndim==2: t=me.attributes.new(k,'FLOAT_VECTOR','POINT'); t.data.foreach_set('vector',a.ravel())
        else: t=me.attributes.new(k,'FLOAT','POINT'); t.data.foreach_set('value',a)
    o=bpy.data.objects.new(n,me); me.materials.append(m); bpy.context.scene.collection.objects.link(o); o.pass_index=2; BOY.append(o); return o
def nt(n):
    m=bpy.data.materials.new(n); m.use_nodes=True; return m,m.node_tree.nodes,m.node_tree.links
class G_:
    """tiny node-graph helper"""
    def __init__(s,N,L): s.N,s.L=N,L
    def n(s,t,**k): q=s.N.new('ShaderNode'+t); [setattr(q,a,b) for a,b in k.items()]; return q
    def put(s,sock,v): s.L.new(v,sock) if hasattr(v,'links') or hasattr(v,'is_output') else setattr(sock,'default_value',v)
    def m(s,op,a,b=0.,c=0.,clamp=False): q=s.n('Math',operation=op,use_clamp=clamp); s.put(q.inputs[0],a); s.put(q.inputs[1],b); s.put(q.inputs[2],c); return q.outputs[0]
    def ss(s,x,a,b): q=s.n('MapRange',interpolation_type='SMOOTHSTEP'); s.put(q.inputs[0],x); q.inputs[1].default_value=a; q.inputs[2].default_value=b; return q.outputs[0]
    def noise(s,v,sc,d=4,r=.55): q=s.n('TexNoise'); s.put(q.inputs['Vector'],v); q.inputs['Scale'].default_value=sc; q.inputs['Detail'].default_value=d; q.inputs['Roughness'].default_value=r; return q.outputs[0]
    def mix(s,f,a,b): q=s.n('Mix',data_type='RGBA'); s.put(q.inputs[0],f); s.put(q.inputs[6],a if hasattr(a,'is_output') else (*a,1)); s.put(q.inputs[7],b if hasattr(b,'is_output') else (*b,1)); return q.outputs[2]
    def attr(s,n): return s.n('Attribute',attribute_name=n)
fl_=Z_['rest'][Z_['body_f'].ravel()][:,2].min(); HEM_=fl_+.845
def fabric(name,kind):
    m,N,L=nt(name); g=G_(N,L); b=N['Principled BSDF']; a=g.attr('rest'); v=a.outputs['Vector']; sp=g.n('SeparateXYZ'); L.new(v,sp.inputs[0]); x,y,z=sp.outputs; arm=g.attr('arm').outputs['Fac']; ax=g.m('ABSOLUTE',x)
    big=g.noise(v,5,6); mid=g.noise(v,38,6,.65); fine=g.noise(v,900,2)
    if kind=='fleece':
        base=g.mix(g.ss(big,.35,.68),(.060,.061,.066),(.092,.092,.097)); base=g.mix(g.m('MULTIPLY',g.ss(mid,.5,.8),.35),base,(.12,.12,.125))
        wr=float(np.abs(Z_['hoodie_r'][:,0]).max()); cuff=g.m('MULTIPLY',g.ss(ax,wr-.070,wr-.064),arm); hem=g.m('MULTIPLY',g.m('SUBTRACT',1.,g.ss(z,HEM_+.052,HEM_+.058)),g.m('SUBTRACT',1.,arm)); rib=g.m('MAXIMUM',cuff,hem)
        ang=g.m('ARCTAN2',y,x); ribh=g.m('MULTIPLY',g.m('SINE',g.m('MULTIPLY',ang,150.)),hem); rc=g.m('MULTIPLY',g.m('SINE',g.m('MULTIPLY',z,1500.)),cuff); h=g.m('ADD',ribh,rc)
        # seams: armhole, shoulder, rib joins
        s1=g.m('SUBTRACT',1.,g.ss(g.m('ABSOLUTE',g.m('SUBTRACT',arm,.5)),.02,.10)); s2=g.m('SUBTRACT',1.,g.ss(g.m('ABSOLUTE',g.m('SUBTRACT',z,HEM_+.058)),.0,.004)); s2=g.m('MULTIPLY',s2,g.m('SUBTRACT',1.,arm)); seam=g.m('MAXIMUM',s1,s2)
        base=g.mix(g.m('MULTIPLY',seam,.45),base,(.02,.02,.022)); base=g.mix(g.m('MULTIPLY',rib,.25),base,(.03,.03,.033))
        # the cursor, printed between his shoulder blades
        back=g.m('LESS_THAN',y,float(np.median(Z_['hoodie_r'][Z_['hoodie_a']<.1][:,1]))); zc=HEM_+.275; px=g.m('SUBTRACT',1.,g.ss(g.m('ABSOLUTE',x),.0205,.0215)); pz=g.m('SUBTRACT',1.,g.ss(g.m('ABSOLUTE',g.m('SUBTRACT',z,zc)),.0405,.0415)); pr=g.m('MULTIPLY',g.m('MULTIPLY',px,pz),back); pr=g.m('MULTIPLY',pr,g.ss(g.noise(v,260,4,.7),.30,.42))
        base=g.mix(pr,base,(.62,.012,.008)); rough=.92; sheen=.45; H_=g.m('ADD',g.m('MULTIPLY',fine,.5),g.m('ADD',g.m('MULTIPLY',h,.9),g.m('MULTIPLY',seam,-1.6))); dist=.0012
    else:
        tw=g.m('SINE',g.m('MULTIPLY',g.m('ADD',g.m('ADD',x,y),z),2600.)); wash=g.ss(g.noise(v,9,7,.62),.38,.66); base=g.mix(wash,(.020,.026,.042),(.062,.076,.108)); streak=g.noise(v,60,8,.7); base=g.mix(g.m('MULTIPLY',g.ss(streak,.52,.78),.5),base,(.17,.20,.26))
        side=g.m('SUBTRACT',1.,g.ss(g.m('ABSOLUTE',g.m('SUBTRACT',y,float(np.median(Z_['jeans_r'][:,1])))),.0,.004)); knee=g.ss(z,fl_+.04,fl_+.075); hm=g.m('SUBTRACT',1.,knee); base=g.mix(g.m('MULTIPLY',side,.6),base,(.010,.012,.018)); base=g.mix(g.m('MULTIPLY',hm,.45),base,(.14,.16,.20)); rough=.86; sheen=.18; H_=g.m('ADD',g.m('MULTIPLY',fine,.35),g.m('ADD',g.m('MULTIPLY',tw,.25),g.m('MULTIPLY',side,1.2))); dist=.0009
    L.new(base,b.inputs['Base Color']); b.inputs['Roughness'].default_value=rough; b.inputs['Sheen Weight'].default_value=sheen; b.inputs['Sheen Roughness'].default_value=.45; b.inputs['Specular IOR Level'].default_value=.25
    fold=g.noise(v,22,5,.6); bp0=g.n('Bump'); bp0.inputs['Strength'].default_value=.35; bp0.inputs['Distance'].default_value=.006; L.new(fold,bp0.inputs['Height']); bp=g.n('Bump'); bp.inputs['Strength'].default_value=.8; bp.inputs['Distance'].default_value=dist; L.new(H_,bp.inputs['Height']); L.new(bp0.outputs[0],bp.inputs['Normal']); L.new(bp.outputs[0],b.inputs['Normal']); return m
def skinm():
    m,N,L=nt('boyskin'); g=G_(N,L); b=N['Principled BSDF']; v=g.attr('rest').outputs['Vector']; n=g.noise(v,30,6); red=g.attr('red').outputs['Fac']; sc_=g.attr('scalp').outputs['Fac']; c=g.mix(g.ss(n,.35,.7),(.250,.125,.070),(.330,.175,.105)); c=g.mix(red,c,(.34,.115,.070)); c=g.mix(sc_,c,(.035,.026,.021)); L.new(c,b.inputs['Base Color']); b.inputs['Roughness'].default_value=.46; b.inputs['Subsurface Weight'].default_value=.25; b.inputs['Subsurface Radius'].default_value=(.011,.004,.002); b.inputs['Subsurface Scale'].default_value=1.; bp=g.n('Bump'); bp.inputs['Strength'].default_value=.25; bp.inputs['Distance'].default_value=.0006; L.new(g.noise(v,700,4,.7),bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal']); return m
def hairgrow(off,n=85000,seed=4):
    r=np.random.default_rng(seed); P=Z_['rest'].astype(float); F=Z_['body_f']; tri=np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]]); hz=Z_['headH'][2]; c=P[tri].mean(1); tri=tri[c[:,2]>hz-.01]; HV=P[np.unique(tri)]; top=HV[:,2].max(); ex=HV[np.abs(HV[:,0])>np.abs(HV[:,0]).max()-.012]; ez,ey=ex[:,2].mean(),ex[:,1].mean(); etop=ex[:,2].max(); cy=(HV[HV[:,2]>top-.06][:,1].min()+HV[HV[:,2]>top-.06][:,1].max())/2; cen=np.array([0,cy,ez+.035])
    a,b_,c_=P[tri[:,0]],P[tri[:,1]],P[tri[:,2]]; nn=np.cross(b_-a,c_-a); ar=np.linalg.norm(nn,axis=1); nn/=ar[:,None]+1e-12; nn*=np.sign((nn*((a+b_+c_)/3-cen)).sum(1))[:,None]
    k=r.choice(len(tri),n*4,p=ar/ar.sum()); u,w=r.random((2,n*4)); f=u+w>1; u[f],w[f]=1-u[f],1-w[f]; p=a[k]+u[:,None]*(b_[k]-a[k])+w[:,None]*(c_[k]-a[k]); N_=nn[k]
    ph=np.degrees(np.arctan2(np.abs(p[:,0]),p[:,1]-cy)) # 0 front, 180 back
    line=np.interp(ph,[0,35,58,72,84,92,112,124,138,160,180],[top-.058,top-.060,top-.072,ez+.010,ez-.004,etop+.006,etop+.006,ez-.012,ez-.036,ez-.056,ez-.052])+np.sin(p[:,0]*160)*.0015
    earz=(np.abs(p[:,0])>np.abs(HV[:,0]).max()-.017)&(p[:,2]<etop+.004)&(ph>80)&(ph<135)
    hh=p[:,2]-line; keep=(hh>0)&~earz&(r.random(len(p))<np.clip(hh/.012,.25,1)); p,N_,ph,hh=p[keep][:n],N_[keep][:n],ph[keep][:n],hh[keep][:n]; n=len(p); print('strands',n)
    s=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
    tp=s(top-.085,top-.040,p[:,2]+.010*np.sin(p[:,0]*55+p[:,1]*30)); L_=(.0035+.011*s(0,.075,hh))*(1-tp)+tp*(.036+.016*s(-.02,.07,p[:,1]-cy)); 
    # clumps: each strand follows one of a few hundred locks
    nc=520; ci=r.choice(n,nc,replace=False); from scipy.spatial import cKDTree; _,lk=cKDTree(p[ci]).query(p); L_*=r.uniform(.78,1.12,n)*r.uniform(.72,1.18,nc)[lk]
    crown=np.array([.012,cy-.052,top]); rd=p-crown; rd[:,2]=0; rd/=np.linalg.norm(rd,axis=1)[:,None]+1e-6; sw=np.stack([-rd[:,1],rd[:,0],0*rd[:,0]],1); topd=rd*.75+sw*.60+np.array([.34,.10,0]); down=np.array([0,0,-1.])-N_*(-N_[:,2:3]); down/=np.linalg.norm(down,axis=1)[:,None]+1e-6; d=down*(1-tp[:,None])+topd*tp[:,None]; d-=N_*(d*N_).sum(1)[:,None]; d/=np.linalg.norm(d,axis=1)[:,None]+1e-6
    cw=r.normal(0,1,(nc,3))[lk]; d=d+cw*(.10+.34*tp[:,None])+r.normal(0,.09,(n,3)); lift=(.30*(1-tp)+tp*(.62+.26*r.uniform(-1,1,nc)[lk]))[:,None]
    K=7; q=np.zeros((n,K,3)); q[:,0]=p-N_*.001; v=d*.55+N_*lift; v/=np.linalg.norm(v,axis=1)[:,None]; st=(L_/(K-1))[:,None]; curl=r.normal(0,1,(nc,3))[lk]
    for i in range(1,K): q[:,i]=q[:,i-1]+v*st; v=v+d*.16+np.array([0,0,-.20])*tp[:,None]+curl*.055*tp[:,None]+r.normal(0,.03,(n,3)); v/=np.linalg.norm(v,axis=1)[:,None]
    # gather each lock toward its own centre line at the tip
    lead=np.zeros((nc,K,3)); cnt=np.bincount(lk,minlength=nc)[:,None]
    for i in range(K): [np.add.at(lead[:,i,a_],lk,q[:,i,a_]-q[:,0,a_]) for a_ in range(3)]; lead[:,i]/=cnt+1e-6; t_=(i/(K-1))**1.4*.52*tp[:,None]; root=np.zeros((nc,3)); [np.add.at(root[:,a_],lk,q[:,0,a_]) for a_ in range(3)]; root/=cnt+1e-6; q[:,i]=q[:,i]*(1-t_)+(root[lk]+lead[lk,i])*t_
    q=(q-Z_['headH'])@Z_['headR'].T+Z_['headX']+off
    hc=bpy.data.hair_curves.new('hair'); hc.add_curves([K]*n); hc.attributes['position'].data.foreach_set('vector',q.astype('f4').ravel()); ra=hc.attributes.get('radius') or hc.attributes.new('radius','FLOAT','POINT'); ra.data.foreach_set('value',(np.linspace(1,.35,K)[None]*np.where(tp>.5,.000072,.00006)[:,None]).astype('f4').ravel())
    m,N,L=nt('hairm'); [N.remove(x) for x in list(N) if x.type=='BSDF_PRINCIPLED']; h=N.new('ShaderNodeBsdfHairPrincipled'); h.parametrization='MELANIN'; 
    for k_,v_ in(('Melanin',1.),('Melanin Redness',.0),('Roughness',.28),('Radial Roughness',.35),('Random Color',.25),('Random Roughness',.2),('Coat',.1)):
        if k_ in h.inputs: h.inputs[k_].default_value=v_
    L.new(h.outputs[0],[x for x in N if x.type=='OUTPUT_MATERIAL'][0].inputs[0]); hc.materials.append(m); o=bpy.data.objects.new('hair',hc); bpy.context.scene.collection.objects.link(o); o.pass_index=2; BOY.append(o); return dict(top=top,ez=ez,etop=etop,cy=cy,xm=np.abs(HV[:,0]).max())
def boy(at,hair=85000):
    off=np.asarray(at,float); z=Z_
    for n,k in(('hoodie','fleece'),('jeans','denim')):
        o=add(n,z[n+'_v']+off,z[n+'_f'],fabric(n,k),attrs=dict(rest=z[n+'_r'],arm=z[n+'_a'])); s=o.modifiers.new('so','SOLIDIFY'); s.thickness=.0045; s.offset=-1; u=o.modifiers.new('su','SUBSURF'); u.levels=u.render_levels=1
    if 'hood_v' in z: o=add('hood',z['hood_v']+off,z['hood_f'],bpy.data.materials['hoodie'],attrs=dict(rest=z['hood_r'],arm=np.full(len(z['hood_v']),.0))); s=o.modifiers.new('so','SOLIDIFY'); s.thickness=.005; u=o.modifiers.new('su','SUBSURF'); u.levels=u.render_levels=1
    g=hairgrow(off,hair); P=z['rest']; hw=z['handw']; F=z['body_f']; ok=(P[:,2]>z['headH'][2]-.10)&(np.abs(P[:,0])<.2)|(hw>.2); F=F[ok[F].all(1)]
    ph=np.degrees(np.arctan2(np.abs(P[:,0]),P[:,1]-g['cy'])); line=np.interp(ph,[0,35,58,72,84,92,112,124,138,160,180],[g['top']-.058,g['top']-.060,g['top']-.072,g['ez']+.010,g['ez']-.004,g['etop']+.006,g['etop']+.006,g['ez']-.012,g['ez']-.036,g['ez']-.056,g['ez']-.052]); scalp=np.clip((P[:,2]-line)/.012+.2,0,1)*.9*(np.abs(P[:,0])<g['xm']-.014); ear=np.clip((np.abs(P[:,0])-(g['xm']-.020))/.012,0,1)*(P[:,2]>z['headH'][2]-.02)*(P[:,2]<g['etop']+.01); red=np.clip(ear*.75+(hw>.9)*.3,0,1)
    u,i=np.unique(F,return_inverse=True); o=add('skin',z['body_v'][u]+off,i.reshape(F.shape),skinm(),attrs=dict(rest=P[u],scalp=scalp[u]*(P[u][:,2]>z['headH'][2]-.04),red=red[u])); globals().update(SKIN_O=o,SKIN_U=u); s=o.modifiers.new('su','SUBSURF'); s.levels=s.render_levels=2
    # scanned sneakers (Shopify, CC BY 4.0)
    bf=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath='/tmp/three/examples/models/gltf/MaterialsVariantsShoe/glTF/MaterialsVariantsShoe.gltf'); nw=[o for o in bpy.data.objects if o not in bf]; sh=[o for o in nw if o.type=='MESH'][0]; me=sh.data; mw=np.array(sh.matrix_world); V=np.array([tuple(v.co) for v in me.vertices])@mw[:3,:3].T+mw[:3,3]; print('shoe',V.min(0).round(3),V.max(0).round(3),[m.name for m in me.materials]); globals()['SHOE']=(me,V,nw)
    for m_ in me.materials: # the black and red pair
        for q in m_.node_tree.nodes:
            if q.type=='TEX_IMAGE' and q.image and 'diffuse' in (q.image.filepath+q.image.name).lower(): q.image=bpy.data.images.load('/tmp/three/examples/models/gltf/MaterialsVariantsShoe/glTF/diffuseStreet.jpg'); print('street')
    ax=int(np.argmax(np.ptp(V,axis=0)[:2])); 
    import mathutils
    for sd,sg in(('L',-1),('R',1)):
        v=V-(V.min(0)+V.max(0))/2; v[:,2]+=np.ptp(V[:,2])/2; v=v if ax==1 else np.stack([-v[:,1],v[:,0],v[:,2]],1)
        v=v*SHOE_K; v[:,0]*=SHOE_F*sg; R=z['foot.'+sd+'R']; X=z['foot.'+sd+'X']; m2=me.copy(); fc=X+R@np.array([0,.062,0]); w=v@R.T+[fc[0],fc[1],0]+off; m2.vertices.foreach_set('co',w.astype('f4').ravel()); 
        if SHOE_F*sg<0: m2.flip_normals()
        m2.update(); o=bpy.data.objects.new('shoe'+sd,m2); bpy.context.scene.collection.objects.link(o); o.pass_index=2; BOY.append(o)
    for o in nw: bpy.data.objects.remove(o,do_unlink=True)
SHOE_K=1.; SHOE_F=1
