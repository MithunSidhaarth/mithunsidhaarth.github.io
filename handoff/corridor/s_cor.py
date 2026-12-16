# a service corridor, forty metres, nine tubes
exec(open('/root/ldr/head.py').read()); exec(open('/root/ldr/real.py').read()); exec(open('/root/ldr/wet.py').read())
NT=9; GROUPS=['t%d'%i for i in range(NT)]+['caret']; r_=np.random.default_rng(4)
Wd,Ht,Ln=2.7,2.75,44.; hw=Wd/2
M['lime']=photo('lime_c','wall.plaster-white',2.6,(.60,.62,.58),dirt=.85,seed=4.1,streak=.9,wet=.45); M['conc']=photo('conc_c','wall.concrete',2.8,(.52,.52,.50),dirt=.8,seed=2.2,streak=.8,wet=.5); M['doorp']=photo('doorp','wall.plaster-clay',1.2,(.10,.12,.125),dirt=.5,rough=.55,streak=.7); B['doorp']=Bag()
# walls between recessed doors
doors={-1:[6.2,15.4,26.,35.5],1:[10.6,20.2,30.3]}
for s in(-1,1):
    e=[-8.]; 
    for d in doors[s]: e+=[d-.52,d+.52]
    e+=[Ln]
    for a,b_ in zip(e[::2],e[1::2]): box('lime',(s*(hw+.15),(a+b_)/2,Ht/2),(.3,b_-a,Ht))
    for d in doors[s]:
        box('lime',(s*(hw+.15),d,(Ht+2.1)/2),(.3,1.04,Ht-2.1)); box('doorp',(s*(hw+.17),d,1.05),(.06,.96,2.1)); [box('steel',(s*(hw+.02),d+q*.50,1.05),(.10,.06,2.16)) for q in(-1,1)]; box('steel',(s*(hw+.02),d,2.12),(.10,1.06,.06)); cyl('steel',(s*(hw+.10),d+.38,1.02),.012,.012,.16,10,rotx(rad(90))); box('steel',(s*(hw+.135),d,.16),(.01,.8,.28))
        box('steel',(s*(hw-.005),d,2.42),(.02,.34,.12))
    box('dark',(s*(hw-.012),(Ln-8)/2,.07),(.024,Ln+8,.14)) # skirting
    box('steel',(s*(hw-.03),(Ln-8)/2,.95),(.02,Ln+8,.10)) # trolley rail
box('conc',(0,(Ln-8)/2,Ht+.15),(Wd+1,Ln+8,.3))
for y in np.arange(-6,Ln,2.4): box('hole',(0,y,Ht-.001),(Wd,.015,.006))
for y in np.arange(1.2,Ln,7.2): box('conc',(0,y,Ht-.10),(Wd,.26,.2))
# services
for x,z,rr_,k in((-1.16,2.55,.055,'rust'),(-1.02,2.60,.035,'steel'),(-.90,2.615,.022,'steel'),(1.18,2.52,.075,'white')):
    rod(k,(x,-8,z),(x,Ln,z),rr_,14)
    for y in np.arange(-6,Ln,2.2): cyl(k,(x,y+(x*3)%1,z),rr_*1.35,rr_*1.35,.05,14,rotx(rad(90)))
    for y in np.arange(-5,Ln,2.2): box('steel',(x,y,Ht-.06),(.03,.03,.16))
for k in range(5):
    y=r_.uniform(2,38); x=r_.uniform(-.6,.6); l=r_.uniform(.3,.8); p=np.array([[x+q*.35*(1 if k%2 else -1),y,Ht-.03-l*math.sin(q*3.14)] for q in np.linspace(0,1,9)]); tube(p,.008,'dark')
box('steel',(hw-.07,4.2,1.35),(.14,.42,.6)); box('steel',(-hw+.06,12.2,1.5),(.12,.34,.5)); cyl('rust',(hw-.11,23.4,.62),.075,.075,.46,20); cyl('steel',(hw-.11,23.4,.88),.03,.05,.08,12)
# end: the corridor just stops in a black room
box('conc',(0,Ln+.15,Ht/2),(Wd+1,.3,Ht))
# tubes, two per fitting hung across a steel tray
for i in range(NT):
    y=3.2+i*4.55; tl=-.0 if i!=5 else 7.; X.append(xf((.0,y,Ht-.14),roty(rad(tl)))); box('white',(0,0,.045),(1.26,.16,.05)); [box('steel',(q*.63,0,.0),(.03,.10,.10)) for q in(-1,1)]; X.pop()
    n=12; vs=[];fs=[]; R0=rotx(0)
    for q in range(2):
        for a in range(n): an=a/n*2*np.pi; vs.append((-.6+1.2*q,y+math.cos(an)*.019,Ht-.135+math.sin(an)*.019+(-.6+1.2*q)*-math.sin(rad(tl))))
    fs=[(a,(a+1)%n,n+(a+1)%n,n+a) for a in range(n)]; emit('tube%d'%i,(1,1,1),26.,'t%d'%i,vs,fs)
# the cursor waits at the end, as tall as a person
cy_=Ln-2.2; cw,ch=.30,1.62; cz=1.02; emit('caret',(1,1,1),7.,'caret',[(a*cw/2,cy_+b_*.03,cz+c*ch/2) for a in(-1,1) for b_ in(-1,1) for c in(-1,1)],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)])
wetfloor(tile=2.2,pud=.53,edge=.07,col=(.46,.46,.45),size=(-1.6,1.6,-8,Ln+1),ns=.55)
fog(.020,(0,(Ln-8)/2,Ht/2),(Wd+.6,Ln+8.2,Ht+.2),.5)
setworld=lambda *a:None; w=bpy.data.worlds.new('w'); sc.world=w
CY=float(os.environ.get('CY','0')); CAM=((0,CY,1.42),(rad(88.6),0,0),24.); FOC=14.; FST=5.6
exec(open('/root/ldr/ltail.py').read())
