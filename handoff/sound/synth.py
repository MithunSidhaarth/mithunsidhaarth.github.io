# every sound on the site, made here from models. python3 synth.py
import numpy as np,os,json,subprocess
from scipy.signal import butter,sosfilt,fftconvolve,lfilter,sosfiltfilt
SR=48000; R=np.random.default_rng(7); O='/root/snd/out/'
n_=lambda s:int(round(s*SR)); T=lambda s:np.arange(n_(s))/SR; db=lambda d:10**(d/20)
def bp(x,lo,hi,o=2): return sosfilt(butter(o,[lo,min(hi,23000)],'band',fs=SR,output='sos'),x,axis=0)
def lp(x,f,o=2): return sosfilt(butter(o,f,'low',fs=SR,output='sos'),x,axis=0)
def hp(x,f,o=2): return sosfilt(butter(o,f,'high',fs=SR,output='sos'),x,axis=0)
def colour(n,slope,ch=1,r=R):
    """periodic coloured noise: amplitude ~ f^-slope; loops by construction"""
    X=np.fft.rfft(r.normal(size=(n,ch)),axis=0); f=np.fft.rfftfreq(n,1/SR); f[0]=1; X*=(np.maximum(f,18)**-slope)[:,None]; X[0]=0; x=np.fft.irfft(X,n,axis=0); return x/x.std(0)
def per(x,curve):
    """periodic filtering of a loop: curve(f) amplitude"""
    n=len(x); return np.fft.irfft((np.fft.rfft(x,axis=0).T*curve(np.fft.rfftfreq(n,1/SR))).T,n,axis=0)
band=lambda lo,hi,s=2:(lambda f:1/np.sqrt(1+(lo/np.maximum(f,1))**(2*s))/np.sqrt(1+(f/hi)**(2*s)))
def put(buf,x,i,pan=0.,g=1.,wrap=True):
    """mix a mono grain into a (possibly circular) stereo buffer, with level and a hair of time difference"""
    a=(pan+1)*np.pi/4; d=int(abs(pan)*.00035*SR); N=len(buf)
    for c,(lv,dl) in enumerate(((np.cos(a),d if pan>0 else 0),(np.sin(a),d if pan<0 else 0))):
        k=np.arange(i+dl,i+dl+len(x)); 
        if wrap: np.add.at(buf[:,c],k%N,x*lv*g)
        else: m=k<N; buf[k[m],c]+=x[m]*lv*g
def ir(sec,lo=6000,r=R,pre=.012,ch=2,early=14,size=.06):
    """a room: sparse early walls, then a tail whose highs die first"""
    n=n_(sec*1.25); t=np.arange(n)/SR; y=np.zeros((n,ch))
    for f0,f1,k in((40,250,1.15),(250,1000,1.),(1000,3000,.72),(3000,9000,.42)):
        f1=min(f1,lo)
        if f1<=f0*1.05: continue
        y+=bp(r.normal(size=(n,ch)),f0,f1)*np.exp(-6.9*t/(sec*k))[:,None]
    y*=np.minimum(t/pre,1)[:,None]**.5; 
    for _ in range(early): i=n_(pre*.3+r.random()*size); y[i]+=r.uniform(-1,1,ch)*3.*np.exp(-i/SR/size)
    return y/np.sqrt((y**2).sum(0).mean())
def cconv(x,h):
    """circular convolution, so a wet loop stays a loop"""
    n=len(x); H=np.zeros((n,h.shape[1])); 
    for i in range(0,len(h),n): s=h[i:i+n]; H[:len(s)]+=s
    if x.ndim==1: x=x[:,None].repeat(2,1)
    return np.fft.irfft(np.fft.rfft(x,axis=0)*np.fft.rfft(H,axis=0),n,axis=0)
def env(x,a=.002,d=.01): n=len(x); e=np.ones(n); k=min(n_(a),n//2); e[:k]=np.linspace(0,1,k); m=min(n_(d),n//2); e[-m:]*=np.linspace(1,0,m)**1.5; return x*(e if x.ndim==1 else e[:,None])
HALL=ir(3.6,5500,pre=.03,size=.11); STREET=ir(1.1,5000,pre=.02,size=.16,early=20); GLASS=ir(.9,8000,pre=.004,size=.02); BIG=ir(2.4,4200,pre=.02,size=.09)
# ---- grains
def bubble(f,d,a=1.,rise=.12):
    t=T(d*6); ff=f*(1+rise*t/d*.35); return a*np.sin(2*np.pi*np.cumsum(ff)/SR)*np.exp(-t/d)*np.minimum(t/.0006,1)
def drop(r,f=None,big=1.):
    """impact, a breath of nothing, then the bubble it traps rings"""
    f=f or np.exp(r.uniform(np.log(520),np.log(1900))); y=np.zeros(n_(.42)); k=n_(.004); y[:k]+=hp(r.normal(size=k),2500)*np.exp(-np.arange(k)/SR/.0007)*.16*big; i=n_(r.uniform(.006,.016)); b=bubble(f,r.uniform(.016,.034)*np.sqrt(900/f)*1.5,1.,r.uniform(.1,.5))[:len(y)-i]; y[i:i+len(b)]+=b*.8
    if r.random()<.6: i2=i+n_(r.uniform(.03,.08)); b=bubble(f*r.uniform(1.2,1.9),.012,.35,.3)[:len(y)-i2]; y[i2:i2+len(b)]+=b
    return env(y,.0003,.05)
def splash(r,s=.55,n=150,lo=350,hi=4200,thud=0.):
    y=np.zeros(n_(s+.3)); t=np.arange(len(y))/SR; nz=r.normal(size=len(y)); y+=bp(nz,500,2600)*np.exp(-t/(.07*s/.55))*.30*np.minimum(t/.004,1)+hp(nz,3000)*np.exp(-t/(.045*s/.55))*.14*np.minimum(t/.002,1)
    for _ in range(n): i=n_(min(r.exponential(.16*s/.55),s)); f=np.exp(r.uniform(np.log(lo),np.log(hi))); b=bubble(f,r.uniform(.004,.011)*np.sqrt(1400/f),(700/f)**.55*r.random()**2*.34*np.exp(-i/SR/.28),r.uniform(0,.5)); m=min(len(b),len(y)-i); y[i:i+m]+=b[:m]
    if thud: y+=np.sin(2*np.pi*(62*t+26*(1-np.exp(-t/.02))*.4))*np.exp(-t/.045)*thud
    return env(y,.0004,.15)
def modal(fs,ds,as_,r,dur,click=.2):
    t=T(dur); y=np.zeros(len(t)); 
    for f,d,a in zip(fs,ds,as_): y+=a*np.sin(2*np.pi*f*t+r.uniform(0,6.28))*np.exp(-t/d)
    k=n_(.0025); y[:k]+=r.normal(size=k)*np.exp(-np.arange(k)/SR/.0006)*click; return env(y,.0002,.02)
def arc(r,d,f0=100.,res=1150):
    """gas breaking down: noise chopped a hundred times a second, ringing in a glass tube"""
    t=T(d); ph=(t*f0+r.random())%1; g=np.exp(-ph*r.uniform(4,8)); x=r.normal(size=len(t))*g; y=bp(x,res*.8,res*1.35)*1.2+bp(x,3200,9000)*.5+bp(x,300,700)*.4; return env(y,.0006,min(.02,d/3))
def tube(r,flick=4,dur=1.5,res=1150,contact=.5):
    """starter relay, a few failed arcs, then it catches and the choke settles"""
    y=np.zeros(n_(dur)); t=np.arange(len(y))/SR
    def add(x,i,g=1.): m=min(len(x),len(y)-i); y[i:i+m]+=x[:m]*g
    add(modal([1480,2310,3720,5900],[.010,.008,.005,.003],[.5,.4,.3,.2],r,.06,.5),0,contact); add(np.sin(2*np.pi*92*T(.09))*np.exp(-T(.09)/.022),0,contact*.9); at=.02
    for k in range(flick): d=r.uniform(.016,.045); add(arc(r,d,100,res*r.uniform(.9,1.1)),n_(at),r.uniform(.28,.6)); add(modal([2700*r.uniform(.9,1.1),4400],[.006,.004],[.3,.2],r,.03,.25),n_(at),.35); at+=d+r.uniform(.02,.075)
    i=n_(.29); add(modal([res*1.9,res*3.1,res*4.7],[.07,.045,.02],[.20,.13,.07],r,.4,.35),i,.8); tt=T(dur-.3); h=sum(a*np.sin(2*np.pi*f*tt+p) for f,a,p in((100,.5,0),(200,.34,1),(300,.17,2),(400,.10,.5),(600,.06,1.7),(1200,.018,.3))); bz=bp(r.normal(size=len(tt))*np.exp(-((tt*100)%1)*7),1800,5200)*.14; add((h*.55+bz)*(.35+.65*np.exp(-tt/.22))*np.minimum(tt/.012,1)*np.exp(-tt/.42),i+n_(.004),.5); return env(y,.0004,.25)
def flapgrain(r,n=6,d=.085):
    y=np.zeros(n_(d+.06))
    for _ in range(n): k=r.uniform(.86,1.18); x=modal([780*k,1490*k,2450*k,3900*k,6100*k],[.009,.007,.005,.003,.002],[.45,.5,.4,.3,.18],r,.045,.7)*r.uniform(.25,1); i=n_(r.random()*d); m=min(len(x),len(y)-i); y[i:i+m]+=x[:m]
    return env(y,.0003,.03)
def murmur(r,f0,syl,dur):
    """a voice through a television speaker, too far away to make out"""
    t=T(dur); pit=f0*(1+.10*np.sin(2*np.pi*.9*t+r.random()*6)-.16*t/dur)*(1+.006*np.interp(t,np.linspace(0,dur,60),r.normal(size=60))); ph=np.cumsum(pit)/SR; g=((ph%1)<.42)*np.sin(np.pi*np.minimum((ph%1)/.42,1))**2; g=np.diff(g,prepend=0)*30; g=lp(g,3200)+hp(r.normal(size=len(t)),1500)*.05; y=np.zeros(len(t)); ed=np.sort(r.random(syl-1)*.6+.2*np.arange(1,syl)/syl*2)[:syl-1]; ed=np.concatenate([[0],np.linspace(0,1,syl+1)[1:-1]+r.uniform(-.03,.03,syl-1),[1]])*dur
    V=[(310,2100),(430,1800),(680,1250),(560,900),(370,820),(620,1650),(480,1150)]
    for k in range(syl):
        a,b=n_(ed[k]),n_(ed[k+1]); F=V[r.integers(len(V))]; s=g[a:b]; 
        if len(s)<400: continue
        e=np.sin(np.pi*np.linspace(0,1,len(s))**.7)**.7*r.uniform(.5,1); q=sum(bp(s,f*.88,f*1.13)*w for f,w in((F[0],1.),(F[1],.62),(2650,.22))); y[a:b]+=q*e
        if r.random()<.45: c=n_(.04); c=min(c,len(s)); y[a:a+c]+=bp(r.normal(size=c),2600,5200)*np.hanning(c)*.5*y.std() if y.std()>0 else 0
    return env(bp(y,420,2700)/np.abs(y).max(),.01,.06)
def horn(r):
    t=T(6.2); on=np.minimum(t/.22,1)*np.clip((3.9-t)/.18,0,1); f=154*(1-.30*np.clip((t-3.45)/.4,0,1)**2)*(1+.002*np.sin(2*np.pi*4.1*t)); ph=2*np.pi*np.cumsum(f)/SR; y=sum(np.sin(ph*k+k)*a for k,a in((1,1.),(2,.62),(3,.5),(4,.28),(5,.2),(6,.10),(7,.07)))+lp(r.normal(size=len(t)),500)*.25; y=lp(y*on,620); far=ir(2.8,1800,r,pre=.09,size=.35); w=fftconvolve(y[:,None].repeat(2,1),far,axes=0)[:len(t)]; w=w*.45+w.mean(1,keepdims=True)*.75; return env(y[:,None]*.25+w*.045,.01,.9)
def thunder(r,dur=6.5,near=0.):
    """sound arriving from every bend of a channel some kilometres long"""
    N=n_(dur); y=np.zeros(N); w=T(.05); nw=np.interp(w,[0,.0015,.011,.0125,.05],[0,1,-1,0,0])
    for c,(at,sp,m,a) in enumerate(((.02,.10,60,1.),(.35,.35,120,.75),(1.1,.5,150,.62),(2.1,.8,170,.42),(3.3,1.,120,.22))):
        for i in (r.exponential(sp,m)+at)*SR: 
            i=int(i); k=r.uniform(.7,2.6); x=np.interp(np.arange(0,len(nw)/k),np.arange(len(nw))/k,nw) if False else np.interp(np.linspace(0,len(nw)-1,int(len(nw)*k)),np.arange(len(nw)),nw); e=min(len(x),N-i)
            if e>0: y[i:i+e]+=x[:e]*a*r.random()**2*r.choice((-1,1))
    f=lp(y,150+near*900,2)+lp(hp(y,90),520,2)*.22; W=ir(3.,900,r,pre=.05,size=.4); s=fftconvolve(f[:,None].repeat(2,1),W,axes=0)[:N]; s=s/np.abs(s).max()+f[:,None]/np.abs(f).max()*.45; return env(hp(s,28),.16,1.6)
def wave(r):
    """rises in front of you, goes over, and you hear the bubbles it left"""
    N=n_(3.9); t=np.arange(N)/SR; y=np.zeros((N,2)); pk=.80; up=np.where(t<pk,np.exp((t-pk)/.24),np.exp(-(t-pk)/.55)); lo=lp(r.normal(size=(N,2)),95,2); mid=bp(r.normal(size=(N,2)),140,900); hi=hp(r.normal(size=(N,2)),1400)
    late=np.where(t<pk+.1,np.exp((t-pk-.1)/.13),np.exp(-(t-pk-.1)/.42)); y+=lo/lo.std()*(up**.8)[:,None]*.62+mid/mid.std()*up[:,None]*.40+lp(hi/hi.std(),6800)*late[:,None]*.20
    m=y.mean(1,keepdims=True); wd=np.clip((t-.2)/.7,0,1)[:,None]; y=m*(1-wd)+y*wd
    for _ in range(900): i=n_(.7+r.gamma(2.,.36)); f=np.exp(r.uniform(np.log(180),np.log(2600))); b=bubble(f,r.uniform(.006,.016)*np.sqrt(900/f),(400/f)**.5*r.random()**2*.16*np.exp(-max(i/SR-1.,0)/.9),r.uniform(0,.6)); i<N and put(y,b,i,r.uniform(-.9,.9),1.,False)
    return env(hp(y,26),.02,.9)
def bus(r):
    """headlights, then an engine you feel first, brakes, and the long breath of the doors"""
    N=n_(7.6); t=np.arange(N)/SR; rpm=np.interp(t,[0,.7,1.5,2.4,3.1,7.6],[1250,1380,1050,760,640,630])*(1+.006*np.interp(t,np.linspace(0,7.6,200),r.normal(size=200))); ph=np.cumsum(rpm/60*3)/SR; c=ph%1; cyl=np.floor(ph).astype(int)%6; w=np.array([1,.86,1.06,.92,1.02,.8])[cyl]; pul=np.exp(-c*9)*w-.11; bang=pul*(1+.55*r.normal(size=N)); e=lp(bang,170)*2.+bp(bang,170,520)*1.+bp(bang,600,1900)*.34; e/=e.std()
    ap=np.interp(t,[0,.6,1.3,2.6,3.4,6.,7.6],[.10,.62,.95,.80,.58,.5,.0]); L=np.zeros((N,2)); a=np.interp(t,[0,1.4,7.6],[-.75,.05,.12]); pn=(a+1)*np.pi/4; L[:,0]=e*ap*np.cos(pn); L[:,1]=e*ap*np.sin(pn)
    sp=np.interp(t,[0,.5,1.3,2.5,3.],[.45,1,.9,.25,0]); tyre=bp(r.normal(size=(N,2)),700,5200); L+=tyre/tyre.std()*(sp**1.5)[:,None]*.34
    sq=np.sin(2*np.pi*np.cumsum(np.interp(t,[1.6,2.9],[1720,1460])*(1+.003*np.sin(2*np.pi*23*t)))/SR)*np.interp(t,[1.6,1.9,2.6,2.95],[0,1,.7,0])*.035; L+=sq[:,None]
    for at,d,g in((3.15,.75,.62),(4.45,.30,.34)): k=np.where(t>at,(1-np.exp(-np.maximum(t-at,0)/.006))*np.exp(-np.maximum(t-at,0)/(d*.42)),0); h=bp(r.normal(size=(N,2)),1300,8200); L+=h/h.std()*k[:,None]*g*.42
    for at in(4.95,5.02): put(L,modal([140,310,620,1150],[.05,.04,.03,.015],[1,.6,.4,.2],r,.3,.3),n_(at),.12,.5,False)
    W=fftconvolve(L,BIG,axes=0)[:N]; return env(hp(L*.7+W*.16*2.2,30),.7,1.6)
# ---- rooms that loop
def rain(r,s=12.):
    N=n_(s); y=per(colour(N,.35,2,r),band(420,5200,2))*.20; y/=1; sl=1+.14*np.sin(2*np.pi*np.arange(N)/N*2)[:,None]+.08*np.sin(2*np.pi*np.arange(N)/N*5+1)[:,None]; y*=sl; wet=np.zeros((N,2))
    k=int(s*520); at=r.integers(0,N,k); am=r.pareto(2.6,k)*.06
    for i,a in zip(at,np.minimum(am,.5)): d=r.uniform(.0012,.005); n=n_(d*4); x=r.normal(size=n)*np.exp(-np.arange(n)/SR/d); f=r.uniform(900,4200); x=lfilter([1,-1],[1,-2*.93*np.cos(2*np.pi*f/SR),.865],x); put(y,x*a*.5,i,r.uniform(-1,1))
    for _ in range(int(s*26)): f=np.exp(r.uniform(np.log(900),np.log(4200))); put(wet,bubble(f,r.uniform(.006,.014),1.,.3),r.integers(N),r.uniform(-1,1),r.random()**2.5*.22)
    y=y+wet; return y+cconv(y,STREET)*.22
def air(r,s=12.):
    N=n_(s); lo=per(colour(N,.9,2,r),band(24,170,1)); f=np.fft.rfftfreq(N,1/SR); y=lo/lo.std(); md=sum(per(colour(N,.0,2,r),lambda q,f0=f0:np.exp(-((q-f0)/(f0*.018))**2))*a for f0,a in((41,1.),(58,.8),(77,.7),(103,.45),(138,.3))) ; y+=md/md.std()*.45; hi=per(colour(N,.6,2,r),band(350,2600,1)); y+=hi/hi.std()*.13; b=1+.22*np.sin(2*np.pi*np.arange(N)/N+1)[:,None]+.12*np.sin(2*np.pi*3*np.arange(N)/N)[:,None]; return y*b
def crt(r,s=9.):
    N=n_(s); t=np.arange(N)/SR; y=np.zeros((N,2))
    for k in range(7): f0=50; p=r.uniform(-1,1); h=sum(np.sin(2*np.pi*f0*m*t+r.uniform(0,6.28))*a for m,a in((1,.4),(2,1.),(3,.28),(4,.5),(6,.22),(8,.12),(12,.06))); am=1+.25*np.sin(2*np.pi*t/s*r.integers(1,5)+r.random()*6); put(y,h*am*.10,0,p)
    st=per(colour(N,.1,2,r),band(1600,7200,2)); m=1+.35*np.sin(2*np.pi*t/s*3)[:,None]*np.array([1,-1])+.2*np.sin(2*np.pi*t/s*7+1)[:,None]; y+=st/st.std()*.075*m
    for k in range(5): # far channels, talking over each other
        v=murmur(r,r.uniform(95,210),r.integers(5,9),r.uniform(1.6,2.6)); put(y,lp(v,1700),r.integers(N),r.uniform(-.9,.9),.16)
    return y+cconv(y,GLASS)*.15
def roots(r,s=11.):
    N=n_(s); t=np.arange(N)/SR; y=np.zeros((N,2)); h=sum(np.sin(2*np.pi*50*m*t+m)*a for m,a in((1,.7),(2,1.),(3,.5),(4,.3),(5,.3),(7,.14),(9,.08))); th=1+.4*np.sin(2*np.pi*np.round(.35*s)/s*t); y+=(h*th*.085)[:,None]
    nz=per(colour(N,.8,2,r),band(60,420,1)); y+=nz/nz.std()*.16
    for _ in range(int(s*1.5)): # a fault wakes somewhere in the tangle
        c=r.integers(N); p=r.uniform(-1,1); g=r.random()**1.6; 
        for _ in range(r.integers(3,26)): n=n_(r.uniform(.0008,.006)); x=r.normal(size=n)*np.exp(-np.arange(n)/SR/(n/SR*.3)); f=r.uniform(1300,5200); x=lfilter([1,-1],[1,-2*.9*np.cos(2*np.pi*f/SR),.81],x); put(y,x,c+n_(r.exponential(.11)),np.clip(p+r.normal()*.1,-1,1),g*r.random()**2*.30)
        if r.random()<.35: put(y,arc(r,r.uniform(.05,.22),100,r.uniform(700,1500)),c,p,g*.16)
    return y+cconv(y,GLASS)*.12
def insects(r,s=13.):
    N=n_(s); t=np.arange(N)/SR; y=np.zeros((N,2)); dry=np.zeros((N,2))
    for k in range(9): # field crickets: three or four rubs, a rest
        f=r.uniform(4100,4900); p=r.uniform(-1,1); dist=r.uniform(.12,1)**1.5; n=r.integers(19,27); per_=s/n; off=r.random()*s
        for c in range(n):
            if r.random()<.10: continue
            for q in range(r.integers(3,5)): d=.016; tt=T(d); x=np.sin(2*np.pi*(f+120*np.sin(np.pi*tt/d))*tt)*np.sin(np.pi*tt/d)**1.3; put(dry if dist>.4 else y,x,n_(off+c*per_+r.normal()*.006+q*.034),p,dist*.10)
    for f,p,g,rate in((2850,-.6,.030,41),(3230,.7,.024,53),(5900,.2,.010,67)): # tree crickets, one long trill each
        m=np.round(rate*s)/s; ff=np.round(f*s)/s; am=np.maximum(np.sin(2*np.pi*m*t),0)**1.5*(.55+.45*np.sin(2*np.pi*t/s*r.integers(1,3)+r.random()*6)); put(y,np.sin(2*np.pi*ff*t)*am,0,p,g)
    y+=dry; nz=per(colour(N,.7,2,r),band(90,900,1)); y+=nz/nz.std()*.022; h=sum(np.sin(2*np.pi*100*m*t+m)*a for m,a in((1,1.),(2,.6),(3,.3),(4,.2),(6,.1))); y+=(h*.016)[:,None]; return y+cconv(y,GLASS)*.35
# ---- loudness (BS.1770 weighting, ungated) and writing
def lufs(x):
    x=x if x.ndim==2 else x[:,None].repeat(2,1); a=lfilter([1.53512485958697,-2.69169618940638,1.19839281085285],[1,-1.69065929318241,.73248077421585],x,axis=0); b=lfilter([1,-2,1],[1,-1.99004745483398,.99007225036621],a,axis=0); return -.691+10*np.log10((b**2).mean(0).sum()+1e-12)
MAN={}; PAD=.12
def write(name,x,kbps,loop=None,level=None,peak=None):
    if x.ndim==1: x=x[:,None]
    if level is not None: x=x*db(level-lufs(x))
    if peak is not None: x=x*db(peak)/np.abs(x).max()
    if loop: p=n_(PAD); x=np.concatenate([x[-p:],x,x[:p]])
    pk=float(np.abs(x).max()); assert pk<1,(name,pk); np.save(O+name+'.npy',x.astype('f4')); raw=(x*32767).round().astype('<i2').tobytes(); ch=x.shape[1]
    for ext,c in(('webm',['-c:a','libopus','-b:a',f'{kbps}k','-vbr','on','-frame_duration','20']),('m4a',['-c:a','aac','-b:a',f'{int(kbps*1.2)}k','-movflags','+faststart'])): subprocess.run(['ffmpeg','-y','-v','error','-f','s16le','-ar',str(SR),'-ac',str(ch),'-i','-',*c,O+name+'.'+ext],input=raw,check=True)
    MAN[name]=dict(s=round(len(x)/SR,4),peak=round(float(20*np.log10(pk)),1),lufs=round(float(lufs(x)),1),kb=round(os.path.getsize(O+name+'.webm')/1024,1),kbm=round(os.path.getsize(O+name+'.m4a')/1024,1)); 
    if loop: MAN[name]['loop']=[PAD,PAD+(len(x)/SR-2*PAD)]
    print(name,MAN[name],flush=True)
if __name__=='__main__':
    q=lambda k:np.random.default_rng(k)
    write('air',air(q(1)),40,True,-27); write('rain',rain(q(2)),56,True,-24); write('crt',crt(q(3)),48,True,-25); write('roots',roots(q(4)),48,True,-26); write('insects',insects(q(5)),46,True,-27)
    write('wave',wave(q(6)),64,peak=-3); write('thunder',np.concatenate([thunder(q(8)),np.zeros((n_(.1),2)),thunder(q(9),6.,.25)]),40,peak=-3); write('horn',horn(q(10)),32,peak=-6); write('bus',bus(q(11)),64,peak=-3)
    # one sprite of everything small
    S=[];at=0.;sp={}
    def many(n,xs,pk):
        global at; sp[n]=[]
        for x in xs: x=x*db(pk)/np.abs(x).max(); sp[n].append([round(at,4),round(len(x)/SR,4)]); S.append(x); S.append(np.zeros(n_(.04))); at+=len(x)/SR+.04
    r=q(20); many('drop',[drop(r,f) for f in(560,720,900,1130,1420,1800)],-6); many('splash',[splash(r),splash(r,.6,180),splash(r,.5,130,450)],-4); many('step',[splash(r,.22,42,420,3400,.35) for _ in range(5)],-5)
    many('tube',[tube(r,f,1.5,res) for f,res in((4,1150),(3,1020),(5,1260),(2,1090))],-5); many('letter',[tube(r,2,.95,res,1.) for res in(760,860,980,1120,1300)],-5); many('flap',[flapgrain(r,k) for k in(4,5,6,7,6,5)],-7)
    many('glass',[modal(np.array([1750,3120,4630,7000])*k,[.05,.035,.02,.01],[.6,.45,.3,.15],r,.35,.35) for k in(1,1.16,.88)],-8); many('relay',[modal([1900*k,3300*k,5200*k],[.006,.004,.003],[.5,.4,.3],r,.05,.6) for k in(1,1.1)],-9)
    many('talk',[murmur(r,118,5,1.1),murmur(r,172,6,1.2),murmur(r,141,4,.9)],-8); many('clock',[modal([2300*k,3650*k,620*k],[.007,.005,.012],[.5,.35,.5],r,.07,.5) for k in(1,.84)],-9)
    write('small',np.concatenate(S),46); MAN['small']['at']=sp; json.dump(MAN,open(O+'man.json','w')); import re,shutil; J='/home/claude/site4/sound.js'; js=open(J).read(); js,c=re.subn(r'const AT = \{.*?\}; /\*AT\*/',lambda m:'const AT = '+json.dumps(sp,separators=(',',':'))+'; /*AT*/',js); assert c==1; open(J,'w').write(js); D='/home/claude/site4/snd/'; os.makedirs(D,exist_ok=True); [shutil.copy(O+n+e,D) for n in MAN for e in('.webm','.m4a')]; print('TOTAL webm',round(sum(m['kb'] for m in MAN.values())),'m4a',round(sum(m['kbm'] for m in MAN.values())))
