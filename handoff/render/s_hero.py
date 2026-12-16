exec(open('/root/v3/city/head.py').read()); exec(open('/root/v3/city/real.py').read()); exec(open('/root/v3/city/hall.py').read())
SKY=((.0008,.001,.0016),1.); GROUPS=['sky','l0','l1','l2','l3','l4','caret']
hall(open_door=False); sky_light(.55)
from fontTools.ttLib import TTFont
FN='/tmp/f/hero.ttf'; tf=TTFont(FN); cm=tf.getBestCmap(); adv=tf['hmtx']; upm=tf['head'].unitsPerEm; FT=bpy.data.fonts.load(FN)
def face_mat(i):
    m,N,L=mat('face%d'%i); b=N['Principled BSDF']; b.inputs['Base Color'].default_value=(.16,.012,.008,1); b.inputs['Roughness'].default_value=.28; b.inputs['Coat Weight'].default_value=.5
    g=N.new('ShaderNodeNewGeometry'); a=N.new('ShaderNodeTexNoise'); a.inputs['Scale'].default_value=.9; a.inputs['Detail'].default_value=7; mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,1,.18); mp.inputs['Location'].default_value=(i*3.1,0,0); L.new(g.outputs['Position'],mp.inputs[0]); L.new(mp.outputs[0],a.inputs['Vector']); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=2.2; n.inputs['Detail'].default_value=9; L.new(g.outputs['Position'],n.inputs['Vector'])
    # tubes behind acrylic: soft vertical hot lines
    sx=N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Position'],sx.inputs[0]); s=N.new('ShaderNodeMath'); s.operation='SINE'; mu=N.new('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=13.; L.new(sx.outputs[2],mu.inputs[0]); L.new(mu.outputs[0],s.inputs[0])
    def mp_(v,a0,a1,b0,b1): x=N.new('ShaderNodeMapRange'); x.interpolation_type='SMOOTHSTEP'; [setattr(x.inputs[k],'default_value',q) for k,q in(('From Min',a0),('From Max',a1),('To Min',b0),('To Max',b1))]; L.new(v,x.inputs[0]); return x.outputs[0]
    def mul(p,q): x=N.new('ShaderNodeMath'); x.operation='MULTIPLY'; L.new(p,x.inputs[0]); (L.new(q,x.inputs[1]) if not isinstance(q,float) else setattr(x.inputs[1],'default_value',q)); return x.outputs[0]
    e=mul(mul(mp_(a.outputs[0],.34,.62,.30,1.),mp_(n.outputs[0],.30,.55,.55,1.)),mp_(s.outputs[0],-1.,1.,.72,1.15)); e=mul(e,9.)
    col=[0,0,0]; col[i%3]=1.; b.inputs['Emission Color'].default_value=(*col,1); L.new(e,b.inputs['Emission Strength']); return m
K=0; LET=[]; GS=1.44; GW=1.0
def glyph(ch,x,z,s,sx,off,ext,y,matr,group=None):
    cu=bpy.data.curves.new('g','FONT'); cu.font=FT; cu.body=ch; cu.size=s; cu.extrude=ext; cu.offset=off; cu.bevel_depth=.0; ob=bpy.data.objects.new('g',cu); ob.rotation_euler=(rad(90),0,0); ob.location=(x,y,z); ob.scale=(sx,1,1); cu.materials.append(matr); sc.collection.objects.link(ob)
    if group: ob.lightgroup=group
    return ob
STEEL=M['steel']
for word,wd,z0 in(('MITHUN',25.,13.4),('SIDHAARTH',33.,4.4)):
    S_=10.2; gap=.22; W0=sum(adv[cm[ord(c)]][0]/upm*S_ for c in word)+gap*(len(word)-1); sx=wd/W0; GW=1.05; x=-wd/2
    for ch in word:
        w=adv[cm[ord(ch)]][0]/upm*S_*sx; gp='l%d'%(K//3); fm=face_mat(K); dz=rng.normal(0,.03); dy=rng.normal(0,.05)
        glyph(ch,x,z0+dz,S_*GS,sx/GW,0.,.42,2.+dy,STEEL); glyph(ch,x,z0+dz,S_*GS,sx/GW,-.10,.02,1.56+dy,fm,gp)
        b=glyph(ch,x,z0+dz,S_*GS,sx/GW,-.10,.02,2.46+dy,fm,gp)
        LET.append((K,ch,x,w,z0)); K+=1; x+=w+gap*sx
    # what holds it up
    h=7.4
    for z in(z0-.22,z0+h*.5,z0+h+.1): rod('steel',(-wd/2-1.2,2.75,z),(wd/2+1.2,2.75,z),.11,8); rod('steel',(-wd/2-1.2,4.4,z),(wd/2+1.2,4.4,z),.09,6)
    box('steel',(0,3.4,z0-.5),(wd+2.4,2.1,.08)); box('steel',(0,2.0,z0-.30),(wd+1.,1.2,.16))
    for a in np.linspace(-wd/2-1,wd/2+1,int(wd/2.6)):
        rod('steel',(a,2.75,z0-.3),(a,2.75,z0+h+.3),.07,6); rod('steel',(a,2.75,z0+.2),(a,4.4,z0+h*.5),.05,5); rod('steel',(a,2.75,z0+h),(a,4.4,z0+h*.5),.05,5); rod('steel',(a,4.4,z0-.3),(a,4.4,z0+h+.3),.07,6)
for a in np.linspace(-16.5,16.5,8):
    for y in(2.75,4.4): rod('steel',(a,y,-1.5),(a,y,13.4),.14,8)
    rod('steel',(a,2.75,.2),(a,4.4,3.6),.05,5); box('conc',(a,3.5,-.1),(1.5,3.,1.1))
for a,b_ in zip(np.linspace(-16.5,16.5,8)[:-1],np.linspace(-16.5,16.5,8)[1:]): rod('steel',(a,4.4,.3),(b_,4.4,3.7),.05,5); rod('steel',(b_,4.4,.3),(a,4.4,3.7),.05,5); rod('steel',(a,2.75,1.9),(b_,2.75,1.9),.06,5)
r=np.random.default_rng(8)
for k in range(34): # the wiring, done by hand
    i=r.integers(len(LET)); _,_,x,w,z0=LET[i]; a=np.array([x+w*r.uniform(.2,.8),2.5,z0+r.uniform(-.1,.4)]); l=r.uniform(.6,2.8); b_=a+[r.uniform(-2.6,2.6),.2,r.uniform(-.2,.2)]; tube([a,a+[0,-.1,-l*.6],(a+b_)/2+[0,-.1,-l],b_+[0,0,-l*.6],b_],.022,'dark')
for k in range(7): x=r.uniform(-15,15); tube([(x,2.5,4.),(x+.2,2.2,2.),(x+r.normal(0,.6),1.6,.2),(x*.6,-6,-.02),(x*.25+r.normal(0,.5),-14,.01),(r.normal(0,.3),-23.6,.0)],.024,'dark')
for x_,yw,tl in((-2.5,.1,.05),(2.15,-.1,-.16)):
    emit('tube%d'%int(x_),(.78,.92,1.),26.,'sky',quad((x_,1.7,2.05),.09,2.5,yw)if abs(tl)<.1 else [(x_-.2,1.7,.75),(x_-.11,1.7,.75),(x_+.29,1.7,3.2),(x_+.2,1.7,3.2)],[(0,1,2,3)]); box('steel',(x_+.05,1.8,2.05),(.2,.1,2.7),roty(0 if abs(tl)<.1 else .16))
emit('caret',(1.,1.,1.),14.,'caret',quad((19.2,1.5,8.2),1.5,7.2),[(0,1,2,3)],cam=False); scr.append(('caret',quad((19.2,1.5,8.2),1.5,7.2)))
for K_,ch,x,w,z0 in LET: scr.append(('L%d'%K_,[(x,1.55,z0),(x+w,1.55,z0),(x+w,1.55,z0+7.4),(x,1.55,z0+7.4)]))
if os.environ.get('HAZE','1')!='0': haze(float(os.environ.get('HAZE','.004')))
emit('rim',(1.,1.,1.),1.,'l3',quad((0,0,-50),.1,.1),[(0,1,2,3)],cam=False)
sit(); exec(open('/root/v3/city/tail.py').read())
