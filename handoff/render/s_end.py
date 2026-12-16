exec(open('/root/v3/city/head.py').read()); exec(open('/root/v3/city/real.py').read()); exec(open('/root/v3/city/hall.py').read())
SKY=((.0008,.001,.0016),1.); GROUPS=['sky','board','clock','front','caret']
hall(open_door=False); sky_light(.45)
r=np.random.default_rng(21)
# the departures board: 26 x 8 real flaps, none of them quite straight
BW,BH,BY,BZ=27.,11.6,3.,11.6; nc,nr=28,8; cw,chh=BW/nc,BH/nr
M['flap']=photo('flap','wall.plaster-clay',.7,(.16,.16,.17),dirt=.5,rough=.55,streak=.2,wet=-9); B['flap']=Bag()
box('steel',(0,BY+.75,BZ),(BW+1.5,1.3,BH+1.5)); box('hole',(0,BY+.08,BZ),(BW+.1,.05,BH+.1))
for s in(-1,1): box('steel',(s*(BW/2+.5),BY+.1,BZ),(.7,.9,BH+1.7)); box('steel',(0,BY+.1,BZ+s*(BH/2+.5)),(BW+1.7,.9,.7))
for i in range(nc):
    for j in range(nr):
        c=(-BW/2+(i+.5)*cw,BY-.02,BZ-BH/2+(j+.5)*chh)
        for s in(-1,1): box('flap',(c[0],c[1]+r.uniform(-.012,.012),c[2]+s*chh*.235),(cw*.90,.03,chh*.445),rotx(s*r.uniform(-.012,.03)))
        box('steel',(c[0]-cw*.45,c[1]-.03,c[2]),(.05,.08,.16)); box('steel',(c[0]+cw*.45,c[1]-.03,c[2]),(.05,.08,.16))
scr.append(('board',quad((0,BY-.05,BZ),BW,BH)))
for a in np.linspace(-12,12,9): # lamps on arms
    rod('steel',(a,BY,BZ+BH/2+.8),(a,BY-2.6,BZ+BH/2+1.7),.05,6); box('steel',(a,BY-2.7,BZ+BH/2+1.62),(1.9,.5,.22)); emit('lamp%d'%int(a*10),(1.,.80,.58),34.,'board',[(a-.85,BY-2.9,BZ+BH/2+1.5),(a+.85,BY-2.9,BZ+BH/2+1.5),(a+.85,BY-2.5,BZ+BH/2+1.5),(a-.85,BY-2.5,BZ+BH/2+1.5)],[(0,1,2,3)])
for a in(-11.5,-4,4,11.5):
    for y in(BY+.6,BY+2.2): rod('steel',(a,y,-1.5),(a,y,33),.16,8)
    for z in(2.6,18.6): rod('steel',(a,BY+.6,z),(a,BY+2.2,z+1.2),.06,5)
    box('conc',(a,BY+1.4,-.1),(1.5,3.4,1.1))
# the clock
CXX,CY_,CZ=18.6,2.6,14.2; cyl('steel',(CXX,CY_+.5,CZ),2.35,2.35,.9,56,rotx(rad(90))); ang=np.linspace(0,2*np.pi,57)[:-1]; emit('clockf',(1.,.90,.74),3.2,'clock',[(CXX+math.cos(a)*2.1,CY_,CZ+math.sin(a)*2.1) for a in ang],[list(range(56))]); scr.append(('clock',quad((CXX,CY_-.02,CZ),4.2,4.2))); rod('steel',(CXX,CY_+.5,CZ+2.3),(CXX,CY_+.5,33),.09,8)
# platform edge, and a timetable nobody updated
for s in(-1,1): box('conc',(s*17.5,9,.28),(17,15,1.1)); box('white',(s*17.5,1.62,.845),(17,.22,.012))
for x in(-16.5,-14.6): rod('steel',(x,2.6,0),(x,2.6,3.5),.06,8)
box('steel',(-15.55,2.6,2.5),(2.1,.16,1.9)); box('white',(-15.55,2.50,2.5),(1.9,.02,1.7))
CXv,CYv=1.28,-24.05; chair(CXv,CYv,-.16); emit('caret',(1.,1.,1.),16.,'caret',quad((CXv,CYv+.02,.88),.13,.80),[(0,1,2,3)],cam=False); scr.append(('caret',quad((CXv,CYv+.02,.88),.13,.80)))
emit('front',(1.,.80,.60),90.,'front',quad((-4.6,-31.6,4.6),2.2,2.2,rad(-128),rad(0)),[(0,1,2,3)],cam=False,glossy=False); emit('front2',(1.,.10,.04),40.,'front',quad((4.4,-29.6,2.6),1.2,2.2,rad(130)),[(0,1,2,3)],cam=False,glossy=False)
emit('wash',(1.,.80,.58),26.,'board',quad((0,BY-3.4,BZ+6.6),25,1.6,0,rad(-60)),[(0,1,2,3)],cam=False,glossy=False); emit('csp',(1.,.88,.70),16.,'clock',quad((CXX,CY_-.6,CZ),3.6,3.6),[(0,1,2,3)],cam=False,glossy=False)
for x_ in(-19.,19.5): emit('un%d'%int(x_),(.75,.90,1.),22.,'sky',quad((x_,6.,3.4),3.4,.10),[(0,1,2,3)])
for x_ in(-5.2,5.6): emit('un%d'%int(x_),(.75,.90,1.),20.,'sky',quad((x_,BY+1.,4.3),3.0,.09),[(0,1,2,3)]); box('steel',(x_,BY+1.08,4.4),(3.2,.2,.14))
haze(.004); sit(); exec(open('/root/v3/city/tail.py').read())
