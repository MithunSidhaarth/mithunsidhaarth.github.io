exec(open('/root/v3/city/head.py').read()); exec(open('/root/v3/city/real.py').read()); exec(open('/root/v3/city/hall.py').read())
SKY=((.0008,.001,.0016),1.); GROUPS=['sky','door','slots','caret']
dw,dh,dy=10.5,25.,25.5; hall(open_door=True,back=dy,dw=dw,dh=dh); sky_light(.5)
# the monolith: not a lamp, a door with weather on the other side
ob,m=emit('door',(1.,1.,1.),5.5,'door',quad((0,dy+.5,dh/2),dw,dh),[(0,1,2,3)]); scr.append(('door',quad((0,dy-.2,dh/2),dw,dh)))
N,L=m.node_tree.nodes,m.node_tree.links; e=[n for n in N if n.type=='EMISSION'][0]; tc=N.new('ShaderNodeNewGeometry'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1.,1.,.55); L.new(tc.outputs['Position'],mp.inputs[0]); t=N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=.17; t.inputs['Detail'].default_value=9; t.inputs['Distortion'].default_value=.7; L.new(mp.outputs[0],t.inputs['Vector']); cr=N.new('ShaderNodeValToRGB'); q=cr.color_ramp.elements; q[0].position=.30; q[0].color=(.42,.014,.006,1); q[1].position=.72; q[1].color=(1.,.135,.045,1); L.new(t.outputs[0],cr.inputs[0]); L.new(cr.outputs[0],e.inputs[0])
for i in range(6): box('conc',(0,dy-2.0-i*1.35,.95-i*.28),(dw+5+i*2.2,1.4,.5))
# fourteen slots in the wall, seven a side: thirteen essays and one paper
for s in(-1,1):
    for k in range(7):
        z=3.4+k*3.0; x=s*9.6
        for q,d in(((-1.62,0),(.12,.30,1.5)),((1.62,0),(.12,.30,1.5))): box('steel',(x+q[0],dy-.12,z),d)
        for q in(-.75,.75): box('steel',(x,dy-.12,z+q),(3.3,.30,.12))
        box('hole',(x,dy-.03,z),(3.2,.04,1.45)); emit('sl%d%d'%(s,k),(1.,.16,.05),1.5,'slots',quad((x,dy-.10,z-.56),2.9,.14),[(0,1,2,3)])
# three titles standing in the doorway, each as tall as he is: the bus stop, the perfume, the lighthouse
yy=dy-4.2; zz=1.15; bx=-3.3; X.append(xf((bx,yy,zz))); rod('steel',(0,0,0),(0,0,3.7),.055,10); box('steel',(.46,0,3.2),(.95,.07,.85)); box('wood',(.15,.1,.52),(1.6,.5,.07)); [rod('steel',(q,0,0),(q,0,.5),.045) for q in(-.5,.8)]; X.pop()
X.append(xf((3.45,yy,zz))); cyl('white',(0,0,1.5),.60,.36,3.,28); cyl('steel',(0,0,3.05),.56,.56,.10,28); cyl('glass',(0,0,3.32),.26,.26,.46,18); cyl('steel',(0,0,3.72),.36,.02,.36,24); [rod('steel',(math.cos(a)*.53,math.sin(a)*.53,3.1),(math.cos(a)*.53,math.sin(a)*.53,3.4),.014,4) for a in np.linspace(0,6.28,15)]; X.pop()
X.append(xf((1.5,yy-.3,zz))); box('glass',(0,0,.80),(1.05,.42,1.4)); box('steel',(0,0,1.56),(.30,.26,.16)); box('dark',(0,0,1.86),(.46,.34,.42)); X.pop()
chair(-4.6,dy-11.5,.5)
emit('caret',(1.,1.,1.),5.,'caret',quad((0,dy-.2,dh/2),.35,dh),[(0,1,2,3)],cam=False); scr.append(('caret',quad((0,dy-.2,dh/2),.35,dh)))
haze(.0045); sit(); exec(open('/root/v3/city/tail.py').read())
