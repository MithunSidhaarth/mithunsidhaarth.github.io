/* The corridor. A real 46 m corridor (every pipe and hinge is geometry), lit by light baked for each lamp on its own,
   so any lamp can strike, fail or die and the whole place answers.
   LOADER.start(canvasOrParent, { base, target }) . LOADER.set(0..1) . await LOADER.finish() . LOADER.stop()
   LOADER.target = { x, y, w, h } in CSS px: where the hero's cursor stands. May also be a function that returns it. */
(() => {
const VSQ = `#version 300 es
out vec2 v;void main(){vec2 p=vec2(gl_VertexID&1,gl_VertexID>>1)*2.;v=p;gl_Position=vec4(p*2.-1.,0,1);}`;
const COM = `
const vec3 RED=vec3(1.,.047,.016),TUBE=vec3(.86,1.,.93);
float sat(float x){return clamp(x,0.,1.);}float h1(float n){return fract(sin(n*127.1)*43758.5453);}float h2(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+1.),f.x),f.y);}
#define ss smoothstep
`;
const VSG = `#version 300 es
precision highp float;layout(location=0)in vec3 aP;layout(location=1)in vec2 aU;layout(location=2)in vec3 aN;layout(location=3)in float aM;
uniform mat4 uVP;uniform float uMir;out vec3 w;out vec3 n;out vec2 lu;flat out int m;
void main(){w=vec3(-2.,-3.,-.5)+aP*vec3(4.,50.,4.);n=aN;lu=aU*8191.875/vec2(2048.,1024.);m=int(aM+.5);gl_Position=uVP*vec4(w,1.);if(uMir>.5&&m==7)gl_Position=vec4(0,0,2,1);}`;
const FSG = `#version 300 es
precision highp float;precision highp int;in vec3 w;in vec3 n;in vec2 lu;flat in int m;out vec4 o;
uniform sampler2D l0,l1,l2,l3,wa,wn,fa,fn,ca,cn,gn,rf;uniform float uTb[9],uSc[10],uCa,uMir,uT,uHi;uniform vec3 uE,uDr[4];uniform vec2 uR,uSub;
${COM}
// light from a bar a..b, seen from p along r: closest point that matters
vec3 rep(vec3 a,vec3 b,vec3 p,vec3 r){vec3 L0=a-p,L1=b-p,d=L1-L0;float rd=dot(r,d),t=(dot(r,L0)*rd-dot(L0,d))/max(dot(d,d)-rd*rd,1e-4);return L0+d*clamp(t,0.,1.);}
vec3 near(vec3 a,vec3 b,vec3 p){vec3 d=b-a;return a+d*clamp(dot(p-a,d)/dot(d,d),0.,1.)-p;}
float ggx(vec3 N,vec3 V,vec3 L,float a,float a2){vec3 H=normalize(V+L);float nh=sat(dot(N,H)),nl=sat(dot(N,L)),nv=sat(dot(N,V))+.02,d=nh*nh*(a*a-1.)+1.,k=a*.5;return a*a2/(3.1416*d*d)*nl/((nl*(1.-k)+k)*(nv*(1.-k)+k)*4.);}
vec3 nm(vec4 t){vec2 q=t.rg*2.-1.;return vec3(q,sqrt(max(1.-dot(q,q),.04)));}
void main(){
 vec3 N=normalize(n),V=normalize(uE-w),T,B,al=vec3(.3);float dist=length(uE-w),rg=.6,me=0.,f0=.04,wet=0.,pud=0.;vec3 nt=vec3(0,0,1);vec2 gu;float mic=ss(9.,2.5,dist)*uHi;
 if(abs(N.x)>.6){T=vec3(0,1,0);B=vec3(0,0,1);gu=w.yz;}else if(abs(N.z)>.6){T=vec3(0,1,0);B=vec3(1,0,0);gu=w.yx;}else{T=vec3(1,0,0);B=vec3(0,0,1);gu=w.xz;}
 vec4 g=texture(gn,gu/.55);vec2 gs=(g.gb*0.+g.rg*2.-1.)/1.2;
 if(m==0){ // painted plaster, two coats of council paint, letting go where it is damp
  float along=abs(N.x)>.6?(N.x>0.?w.y:37.-w.y):w.x*1.+w.y*.31+3.;vec2 u=vec2(along/11.+(N.x>0.?0.:.43),1.-w.z/2.75);float a=texture(wa,u).r;a*=a;vec4 t=texture(wn,u);nt=nm(t);if(N.x<0.)nt.x=-nt.x;nt.xy+=gs*.55*mic;float pe=ss(.62,.74,t.b);
  float ln=.984+.007*vn(vec2(w.y*1.7,1.))+.002*vn(vec2(w.y*11.,2.));float lo=1.-ss(-.0016,.0016,w.z-ln);float band=ss(.011,.0085,abs(w.z-ln-.008));
  vec3 up=vec3(.80,.86,.78),dn=vec3(.150,.215,.190);al=mix(up,dn,lo);al=mix(al,vec3(.055,.07,.065),band*.85);al=mix(al,vec3(.92,.88,.82),pe);al*=a*1.12;rg=mix(t.b*mix(1.,.62,lo),.92,pe);f0=.045;rg=clamp(rg-.04*g.b*mic,.16,.95);}
 else if(m==1){vec2 u=abs(N.z)>.6?vec2(w.y/5.5,w.x/2.75+.5):vec2(w.x/5.5+.3,w.z/2.75*1.);float a=texture(ca,u).r;a*=a;nt=nm(texture(cn,u));nt.xy+=gs*.8*mic;al=vec3(.97,1.,.95)*a*.95;rg=.86;
  // where the cover has blown off and the bars show
  vec4 S[4]=vec4[4](vec4(-.45,7.3,.42,1.),vec4(.62,16.8,.55,2.),vec4(-.2,25.4,.5,3.),vec4(.3,36.1,.4,4.));for(int i=0;i<4;i++){vec2 d=(w.xy-S[i].xy)/S[i].z;if(dot(d,d)<3.){float q=length(d*vec2(1.,.82))+(vn(w.xy*5.+S[i].w*9.)-.5)*.85+(vn(w.xy*23.)-.5)*.30+(vn(w.xy*90.)-.5)*.10;float k=1.-ss(.80,.83,q),e=ss(.20,.0,abs(q-.80));vec4 b1=texture(fa,w.xy*vec2(.31,.9)),b2=texture(fn,w.yx*vec2(.22,.95));float rg1=b1.r*b1.r*2.5;al=mix(al,vec3(.40,.36,.31)*rg1*(.55+.5*vn(w.xy*9.)),k);al*=1.-.6*e*k;al=mix(al,vec3(.95,1.,.93)*a*.75,ss(.14,.0,q-.82)*(1.-k)*.45);nt.xy+=k*((b2.rg*2.-1.)*3.2+(texture(gn,w.xy*1.1).rg*2.-1.)*1.2);float ru=ss(.5,.0,abs(d.y*1.+.0))*.0;}}}
 else if(m==7){vec2 u=vec2(w.y/11.+.11,.5+w.x/2.7);vec4 t=texture(fa,u),t2=texture(fn,u);float a=t.r*t.r;nt=nm(t2);nt.xy+=gs*.7*mic;float h=(t.g-.5)/.14+(g.b-.5)*.10*mic;pud=1.-ss(-.06,.05,h);wet=1.-ss(-.0,.95,h+(t.b-.5)*1.2);
  al=vec3(.98,.95,.88)*a*.95*mix(1.,.40,max(wet,pud));rg=mix(.62,.26,wet);rg=mix(rg,.03,pud);nt.xy*=mix(1.,.45,wet)*(1.-pud);
  // still water, except under the drips
  vec2 rp=vec2(0);if(pud>0.){vec2 q=w.xy;rp=vec2(vn(q*3.1+uT*.22)-vn(q*3.1+vec2(.7,0)+uT*.22),vn(q*2.7-uT*.19)-vn(q*2.7+vec2(0,.7)-uT*.19))*.006;for(int i=0;i<4;i++){vec2 d=q-uDr[i].xy;float l=length(d)+1e-4,ag=uDr[i].z,wv=ag*.62,k=(l-wv)/.045;rp+=d/l*exp(-k*k)*cos(k*4.2)*exp(-ag*2.1)*.10*step(0.,ag)*ss(.0,.03,l);}}
  nt.xy+=rp.yx*pud;f0=mix(.04,.022,pud);}
 else{float a=texture(fa,gu*vec2(.37,.9)+vec2(0.,.2)).r;a*=a*2.4;float b=texture(wn,gu*vec2(.6,.5)).b;nt.xy=gs*.35*mic;
  if(m==2){al=mix(vec3(.052,.082,.080),vec3(.030,.045,.046),b)*(.6+.5*a);float s1=ss(.80,.92,texture(fn,gu*vec2(1.1,.5)).b*1.25);al=mix(al,vec3(.16,.17,.16),s1*.5*step(w.z,1.2));rg=.34+.25*b;f0=.05;}
  else if(m==3){al=vec3(.20,.20,.195)*(.5+.6*a);me=.75;rg=.42+.2*b;}
  else if(m==4){float k=ss(.34,.62,a);al=mix(vec3(.155,.055,.022),vec3(.075,.030,.016),k);al=mix(al,vec3(.20,.10,.045),ss(.6,.9,b)*.6);rg=.82;}
  else if(m==5){al=vec3(.66,.67,.61)*(.72+.35*a);al*=mix(1.,.6,ss(.5,.75,b)*.6);rg=.42;}
  else if(m==6){al=vec3(.028)*(.7+.6*a);rg=.5;}
  else if(m==8){al=vec3(.105,.085,.070)*(.55+.8*a);rg=.36+.2*b;f0=.05;}
  else if(m==9){al=vec3(.46,.48,.48)*(.62+.45*a);me=.85;rg=.40+.18*b;}
  else if(m==10){al=vec3(.004);rg=.06;f0=.06;}
  else if(m==11){al=vec3(.28,.012,.008)*(.7+.4*a);rg=.28;}
  else{al=vec3(.004);rg=.9;}}
 vec3 Nn=normalize(T*nt.x+B*nt.y+N*nt.z);
 vec3 a0=texture(l0,lu).rgb,a1=texture(l1,lu).rgb,a2_=texture(l2,lu).rgb;float a3=texture(l3,lu).r;float E[10];E[0]=a0.r;E[1]=a0.g;E[2]=a0.b;E[3]=a1.r;E[4]=a1.g;E[5]=a1.b;E[6]=a2_.r;E[7]=a2_.g;E[8]=a2_.b;E[9]=a3;
 float wh=0.,rd=0.;vec3 sp=vec3(0);vec3 R=reflect(-V,Nn);float a=rg*rg;int c0=int(floor((w.y-3.2)/4.55+.5));vec3 F0=mix(vec3(f0),al,me),kd=al*(1.-me);
 float tl=.0;
 for(int i=0;i<9;i++){float e=E[i]*E[i]*uSc[i]*uTb[i];if(e<1e-6)continue;vec3 A=vec3(-.596,3.2+float(i)*4.55,2.61),Z=vec3(.596,A.y,2.61);if(i==5){A.z+=.073;Z.z-=.073;}
  vec3 L=near(A,Z,w);float d=length(L);L/=d;float g0=dot(N,L),g1=dot(Nn,L);float md=clamp(1.+(g1-g0)/(max(g0,0.)+.22)*.85,.15,2.2);wh+=e*md;
  if(abs(i-c0)<3){vec3 q=rep(A,Z,w,R);float dq=length(q);vec3 Lq=q/dq;float a2=a/min(a+.0165/(2.*dq)+.08/(dq+.4)*.0+.02,1.);float occ=ss(0.,.004,E[i]);float s=ggx(Nn,V,Lq,a,a2*1.)*occ/(dq*dq+.15)*.62*uTb[i];float fr=pow(1.-sat(dot(normalize(V+Lq),V)),5.);sp+=(F0+(1.-F0)*fr)*s*TUBE;}}
 {float e=E[9]*E[9]*uSc[9]*uCa;if(e>1e-7){vec3 A=vec3(0,41.8,.21),Z=vec3(0,41.8,1.83);vec3 L=near(A,Z,w);float d=length(L);L/=d;float g0=dot(N,L),g1=dot(Nn,L);rd=e*clamp(1.+(g1-g0)/(max(g0,0.)+.18)*.85,.1,2.4);vec3 q=rep(A,Z,w,R);float dq=length(q);vec3 Lq=q/dq;float s=ggx(Nn,V,Lq,a,a/min(a+.15/(2.*dq)+.02,1.))*ss(0.,.004,E[9])/(dq*dq+.15)*2.6*uCa;float fr=pow(1.-sat(dot(normalize(V+Lq),V)),5.);sp+=(F0+(1.-F0)*fr)*s*RED;}}
 vec3 c=kd*(wh*TUBE*10.5+rd*RED*46.);
 // metals see the lit room, not just the lamps
 c+=F0*me*(wh*TUBE*10.5+rd*RED*46.)*.75;
 if(m==7&&uMir<.5){vec2 s=gl_FragCoord.xy/uR;vec2 ds=nt.xy*vec2(.9,1.6)*(.18+.6/(dist+1.));float lod=mix(.85,5.2,sat((rg-.03)*2.4));vec3 r=vec3(0);vec2 q=vec2(s.x,s.y)+vec2(ds.y,ds.x)*vec2(1.,.55)*mix(.10,1.,pud);float st=mix(.0,.030,sat(rg*2.5));for(int i=-1;i<2;i++)r+=textureLod(rf,clamp(q+vec2(0.,st*float(i)),.002,.998)*uSub,lod).rgb;r/=3.;float fr=f0+(1.-f0)*pow(1.-sat(dot(N,V)),5.);fr*=mix(mix(.35,.9,wet),1.,pud);c=c*(1.-fr)+r*fr;sp*=.2*(1.-wet)*(1.-pud);}
 if(m==10){float k=sat(1.-abs(fract(gu.x/.0135+gu.y/.0135)-.5)*9.)+sat(1.-abs(fract(gu.x/.0135-gu.y/.0135)-.5)*9.);c+=vec3(.012)*k*wh*4.;}
 c+=sp;c*=exp(-dist*.010);o=vec4(min(c,vec3(30.)),1.);}`;
const VSL = `#version 300 es
precision highp float;uniform mat4 uVP;uniform float uTb[9],uCa;out vec3 q;flat out int k;out vec3 nn;
// nine tubes of 14 sides, then the cursor
void main(){int id=gl_VertexID;vec3 p;if(id<9*84){int t=id/84,v=id%84,s=v/6,c=v%6;float e=(c==1||c==2||c==4)?1.:0.,a=float(s+((c==2||c==4||c==5)?1:0))/14.*6.28318;k=t;nn=vec3(0,cos(a),sin(a));p=vec3(mix(-.596,.596,e),nn.y*.0165,nn.z*.0165);q=vec3(e,0,0);if(t==5)p.z-=p.x*.1228;p+=vec3(0,3.2+float(t)*4.55,2.61);}
 else{k=9;int v=id-756,c=v%6,f=v/6;vec2 r=vec2((c==1||c==2||c==4)?1.:-1.,(c==2||c==4||c==5)?1.:-1.);nn=vec3(0,-1,0);if(f==0)p=vec3(r.x*.15,-.03,r.y*.81);else if(f==1)p=vec3(-.15,r.x*.03,r.y*.81);else if(f==2)p=vec3(.15,r.x*.03,r.y*.81);else p=vec3(r.x*.15,r.y*.03,f==3?.81:-.81);q=vec3(r,0);p+=vec3(0,41.8,1.02);}
 gl_Position=uVP*vec4(p,1.);}`;
const FSL = `#version 300 es
precision highp float;in vec3 q;flat in int k;in vec3 nn;uniform float uTb[9],uPre[9],uCa,uB;out vec4 o;${COM}
void main(){if(k==9){if(uB<.5)discard;o=vec4(RED*5.5*uCa*uB,1.);return;}float e=min(q.x,1.-q.x);float b=uTb[k];vec3 c=mix(vec3(1.,.80,.60),TUBE*1.06,ss(.0,.045,e))*(b*9.)*mix(.45,1.,ss(.0,.06,e));c+=vec3(1.,.30,.08)*uPre[k]*2.2*exp(-e*70.);c+=vec3(.045,.05,.047)*.4;o=vec4(c*uB,1.);}`;
const VSD = `#version 300 es
precision highp float;layout(location=0)in vec4 aD;uniform mat4 uVP;uniform vec3 uE,uDr[4];uniform float uT,uPx,uTb[9],uCa;out vec3 c;out float st;const vec3 RED=vec3(1.,.047,.016),TUBE=vec3(.86,1.,.93);
float h(float n){return fract(sin(n*91.7)*4375.85);}
void main(){vec3 p;st=0.;if(gl_InstanceID<4){float per=uDr[gl_InstanceID].z;float fall=-per;p=vec3(uDr[gl_InstanceID].xy,0.);float t=max(fall,0.);p.z=per<0.?9.8*.5*( .70*.70-(.70-t)*(.70-t)):-5.;p.z=per<0.?4.9*(2.*.70*t-t*t):-5.;st=1.;}
 else{p=aD.xyz;p+=vec3(sin(uT*.21+aD.w*40.)*.10,uT*.035*(h(aD.w)-.3),-uT*.018+cos(uT*.17+aD.w*70.)*.06);p.y=uE.y+.5+mod(p.y-uE.y,9.);p.z=mod(p.z,2.6);}
 float b=0.;for(int i=0;i<9;i++){vec3 d=vec3(p.x*.6,p.y-3.2-float(i)*4.55,p.z-2.61);b+=uTb[i]/(dot(d,d)+.10);}vec3 dc=p-vec3(0,41.8,1.);c=TUBE*b*(st>.5?.5:.035)*(.4+h(aD.w*3.))+RED*uCa*2.2/(dot(dc,dc)+.5)*.2;
 gl_Position=uVP*vec4(p,1.);float D=max(gl_Position.w,.05);float sz=(st>.5?.011:.0022+.0022*h(aD.w*7.))/D*uPx;float coc=st>.5?0.:abs(1./D-1./4.5)*.0065*uPx;float s=max(sz,1.)+coc;c*=min(sz,1.)*(sz*sz)/(s*s)*1.6+.0;c*=ss_(D);gl_PointSize=min(s*(st>.5?2.6:1.),90.);}`.replace('c*=ss_(D);', 'c*=smoothstep(.25,.9,D);');
const FSD = `#version 300 es
precision highp float;in vec3 c;in float st;out vec4 o;void main(){vec2 q=gl_PointCoord*2.-1.;if(st>.5)q.x*=2.6;float r=length(q);o=vec4(c*(1.-smoothstep(.75,1.,r)),1.);}`;
const HQ = `#version 300 es
precision highp float;in vec2 v;out vec4 o;uniform vec2 uR,uSub;uniform float uT;${COM}`;
// light hanging in the damp air: the exact glow of each lamp along each line of sight, down to the wall it hits
const FOG = HQ + `uniform vec3 uE,uX,uY,uZ;uniform float uTb[9],uCa;void main(){vec2 s=v*2.-1.;vec3 r=uZ+uX*s.x+uY*s.y;float l=length(r);r/=l;vec3 t3=(mix(vec3(-1.35,-2.,0.),vec3(1.35,44.,2.75),step(0.,r))-uE)/(r+sign(r)*1e-5);float T=min(min(t3.x,t3.y),t3.z);
 float a=0.;for(int i=0;i<9;i++){if(uTb[i]<.002)continue;vec3 d=vec3(0,3.2+float(i)*4.55,2.61)-uE;float b=dot(d,r);float h=sqrt(max(dot(d,d)-b*b,.0)+.10);a+=uTb[i]*(atan((T-b)/h)+atan(b/h))/h;}
 vec3 d=vec3(0,41.8,1.02)-uE;float b=dot(d,r);vec3 cl=d-r*b;cl.z=max(abs(cl.z)-.62,0.);float h=sqrt(dot(cl,cl)+.10);float q=(atan((T-b)/h)+atan(b/h))/h;float n=.75+.5*vn(r.xz*vec2(5.,3.)+vec2(uT*.05,uT*.02));o=vec4((TUBE*a*.0062+RED*q*uCa*.034)*n,1.);}`;
const DOWN = HQ + `uniform sampler2D t0;uniform vec2 uD;uniform float uK;void main(){vec2 u=v*uSub;vec3 c=vec3(0);for(int i=0;i<4;i++){vec2 d=vec2(i&1,i>>1)*2.-1.;vec3 q=texture(t0,min(u+d*uD,uSub-uD*.5)).rgb;c+=min(q,vec3(14.))*(uK>.5?1./(1.+dot(q,vec3(.12))):1.);}o=vec4(c*.25,1.);}`;
const BLUR = HQ + `uniform sampler2D t0;uniform vec2 uD;void main(){vec2 u=v*uSub;vec3 c=texture(t0,u).rgb*.196;float w[4]=float[4](.175,.121,.065,.041);for(int i=1;i<5;i++)c+=(texture(t0,min(u+uD*float(i)*1.35,uSub)).rgb+texture(t0,max(u-uD*float(i)*1.35,vec2(0))).rgb)*w[i-1];o=vec4(c,1.);}`;
const OUT = HQ + `uniform sampler2D t0,t1,t2,t3;uniform float uEx,uRm,uRush,uQ,uStill;uniform vec4 uBar;uniform float uBp;uniform vec2 uVp,uTx;
vec3 film(vec3 t,vec2 q){t=mat3(.90,.06,.04,.035,.885,.09,.02,.055,.87)*t;vec3 l=log2(max(t,1e-6)/.18),x=clamp((l+8.2)/13.4,0.,1.),y=1./(1.+exp(-(x-.615)*11.5));float a=1./(1.+exp(.615*11.5)),b=1./(1.+exp(-.385*11.5));y=(y-a)/(b-a);float g=dot(y,vec3(.3333));y=g+(y-g)*1.28;vec3 iy=1.-y;y+=vec3(-.006,.002,.010)*iy*iy*iy*iy+vec3(.012,.004,-.012)*y*iy;return y*(1.-.62*(q.x*q.x*1.5+q.y*q.y));}
vec3 S(vec2 u){return texture(t0,clamp(u,vec2(0),vec2(1))*uSub).rgb;}
void main(){vec2 s=v,q=s-.5;vec3 c=vec3(0),hb=vec3(0);if(uRm>.001){vec2 e=q-vec2(0,uVp.y);vec2 ab=q*dot(q,q)*.0022;
  c=S(s);if(uQ>.001){vec2 p=uTx;vec3 n=S(s+vec2(0,p.y)),d=S(s-vec2(0,p.y)),l=S(s-vec2(p.x,0)),r=S(s+vec2(p.x,0));vec3 mn=min(c,min(min(n,d),min(l,r))),mx=max(c,max(max(n,d),max(l,r)));vec3 a=sqrt(clamp(min(mn,4.-min(mx,vec3(4.)))/max(mx,1e-3),0.,1.))*-.19*uQ;c=max((c+(n+d+l+r)*a)/(1.+4.*a),0.);}
  c.r=mix(c.r,S(s+ab).r,.85);c.b=mix(c.b,S(s-ab).b,.85);
  if(uRush>.002){vec3 k=c;float j=h2(gl_FragCoord.xy)-.5;for(int i=1;i<7;i++)k+=S(s-e*uRush*dot(e,e)*4.*(float(i)+j)/6.);c=k/7.;}
  hb=texture(t1,s*uSub).rgb;vec3 b2=texture(t2,s*uSub).rgb;c+=texture(t3,s).rgb;c+=hb*.085+b2*.055;float ho=max(dot(hb,vec3(.333))-.28,0.);c+=ho*vec3(.34,.062,.014);c*=uEx*uRm;}
 if(uBp>.001){vec2 k=vec2(uR.x/uR.y,1.),d=(abs(vec2(s.x,1.-s.y)-uBar.xy)-uBar.zw)*k;float e=length(max(d,0.))+min(max(d.x,d.y),0.),px=1./uR.y;float co=1.-ss(-px,px,e);e=max(e,0.);vec3 b=RED*5.5*co+RED*(1.-co)*(.62*exp(-e*62.)+.20*exp(-e*15.)+.035*exp(-e*4.));c=max(c,b*uBp*uEx);c+=co*RED*0.;}
 vec3 y=film(c,q);float n=h2(gl_FragCoord.xy+fract(uT*7.31)*911.*uStill)+h2(gl_FragCoord.yx*1.7+fract(uT*3.7)*577.*uStill)-1.,L=clamp(dot(y,vec3(.333)),0.,1.);y+=n*.020*(.35+1.3*sqrt(L)*(1.-L));o=vec4(y,1.);}`;

const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), sm = (a, b, x) => { x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x); }, mix = (a, b, t) => a + (b - a) * t, rnd = (n) => { const s = Math.sin(n * 127.1) * 43758.5453; return s - Math.floor(s); };
const strike = (t, s, calm) => { if (t <= 0) return 0; if (calm) return sm(0, .9, t); const a = t < .3 && rnd(s) < .85 ? (rnd(Math.floor(t * 31) + s * 7) < .6 ? .9 * (1 - t / .42) : 0) : 0, b = t > .1 && t < .15 ? 1 : 0, w = 1 - Math.exp(-Math.max(t - .3, 0) * 9); return Math.max(a, b, w); };
const SC = [/*SCALE*/0.12364,0.21814,0.14467,0.093831,0.14119,0.12688,0.23282,0.080689,0.09915,0.058728/*END*/];
let L = null;
function start(host, opt = {}) {
  stop(); const own = !(host && host.tagName === 'CANVAS'), cv = own ? document.createElement('canvas') : host; if (own) { cv.style.cssText = 'position:absolute;inset:0;width:100%;height:100%;display:block;background:#000'; cv.setAttribute('aria-hidden', 'true'); (host || document.body).append(cv); }
  const calm = opt.still ?? matchMedia('(prefers-reduced-motion: reduce)').matches, base = opt.base ?? LOADER.base, me = (L = { cv, own, dead: false, want: 0, p: 0, t: 0, run: 0, e: 0, land: 0, fin: false, fast: false, calm, done: null, q: 1 });
  if (opt.target) LOADER.target = opt.target; me.promise = new Promise((r) => (me.done = r));
  const gl = cv.getContext('webgl2', { antialias: false, alpha: false, depth: false, powerPreference: 'high-performance', preserveDrawingBuffer: !!opt.keep });
  const ext = gl && gl.getExtension('EXT_color_buffer_float'); if (!ext) { me.nogl = true; return LOADER; } me.gl = gl; gl.getExtension('OES_texture_float_linear'); const an = gl.getExtension('EXT_texture_filter_anisotropic');
  const dbg = gl.getExtension('WEBGL_debug_renderer_info'), gpu = (dbg && gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL)) || '', weak = /intel|uhd|iris|mali|adreno [1-6]|swiftshader|llvmpipe/i.test(gpu), phone = Math.min(innerWidth, innerHeight) < 640; me.gpu = gpu; me.q = weak ? .8 : 1;
  const bad = []; const prog = (vs, fs) => { const p = gl.createProgram(); for (const [t, s] of [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]]) { const h = gl.createShader(t); gl.shaderSource(h, s); gl.compileShader(h); gl.attachShader(p, h); bad.push(h); } gl.linkProgram(p); let u = null; return { p, get u() { if (u) return u; u = {}; if (!gl.getProgramParameter(p, gl.LINK_STATUS) && !gl.isContextLost()) console.error('corridor', gl.getProgramInfoLog(p), bad.map((h) => gl.getShaderInfoLog(h)).filter(Boolean).join('\n')); const n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS) || 0; for (let i = 0; i < n; i++) { const a = gl.getActiveUniform(p, i), k = a.name.replace('[0]', ''); u[k] = [gl.getUniformLocation(p, a.name), a.type, a.size]; } return u; } }; };
  const P = { out: prog(VSQ, OUT), geo: prog(VSG, FSG), lamp: prog(VSL, FSL), dust: prog(VSD, FSD), fog: prog(VSQ, FOG), down: prog(VSQ, DOWN), blur: prog(VSQ, BLUR) };
  const use = (p, set, tex) => { gl.useProgram(p.p); const u = p.u; let i = 0; for (const k in tex || {}) { if (!u[k]) continue; gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, tex[k]); gl.uniform1i(u[k][0], i++); } for (const k in set) { const x = set[k], l = u[k]; if (!l) continue; if (l[1] === gl.FLOAT_MAT4) gl.uniformMatrix4fv(l[0], false, x); else if (typeof x === 'number') gl.uniform1f(l[0], x); else if (l[1] === gl.FLOAT) gl.uniform1fv(l[0], x); else if (l[1] === gl.FLOAT_VEC2) gl.uniform2fv(l[0], x); else if (l[1] === gl.FLOAT_VEC3) gl.uniform3fv(l[0], x); else gl.uniform4fv(l[0], x); } };
  const quad = gl.createVertexArray(), geo = gl.createVertexArray(), dust = gl.createVertexArray();
  const par = (f) => { gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, f); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR); };
  const flat = (r, g, b) => { const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, 1, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array([r, g, b, 255])); par(gl.LINEAR); return t; };
  const T = { l0: flat(0, 0, 0), l1: flat(0, 0, 0), l2: flat(0, 0, 0), l3: flat(0, 0, 0), wa: flat(205, 205, 205), wn: flat(128, 128, 130), fa: flat(150, 128, 128), fn: flat(128, 128, 140), ca: flat(170, 170, 170), cn: flat(128, 128, 200), gn: flat(128, 128, 128) };
  // pictures are decoded off the main thread and swapped in between frames, one a frame
  const queue = []; const img = (k, f, rep, aniso) => fetch(base + f).then((r) => { if (!r.ok) throw r.status; return r.blob(); }).then((b) => createImageBitmap(b, { colorSpaceConversion: 'none', premultiplyAlpha: 'none' })).then((b) => new Promise((ok) => queue.push(() => { if (me.dead) return; const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, b); if (rep) { gl.generateMipmap(gl.TEXTURE_2D); par(gl.LINEAR_MIPMAP_LINEAR); if (an) gl.texParameterf(gl.TEXTURE_2D, an.TEXTURE_MAX_ANISOTROPY_EXT, weak ? 4 : 12); } else { par(gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); } gl.deleteTexture(T[k]); T[k] = t; b.close && b.close(); ok(); }))).catch((e) => { if (!me.dead) console.warn('corridor: ' + f, e); });
  const D = 'cor/'; const geom = fetch(base + D + 'geo.json').then((r) => r.json()).then((j) => { const t = atob(j.gz), u = new Uint8Array(t.length); for (let i = 0; i < t.length; i++) u[i] = t.charCodeAt(i); return new Response(new Blob([u]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(); }).then((b) => { if (me.dead) return; const n = new Uint32Array(b, 0, 1)[0], c = n * 4; const st = new ArrayBuffer(c * 16), dv16 = new Uint16Array(st), dv8 = new Int8Array(st), du8 = new Uint8Array(st); let o = 4; for (let k = 0; k < 3; k++, o += c * 2) { const a = new Uint16Array(b.slice(o, o + c * 2)); for (let i = 0; i < c; i++) dv16[i * 8 + k] = a[i]; } for (let k = 0; k < 2; k++, o += c * 2) { const a = new Uint16Array(b.slice(o, o + c * 2)); for (let i = 0; i < c; i++) dv16[i * 8 + 4 + k] = a[i]; } for (let k = 0; k < 3; k++, o += c) { const a = new Int8Array(b, o, c); for (let i = 0; i < c; i++) dv8[i * 16 + 12 + k] = a[i]; } const m = new Uint8Array(b, o, n); for (let i = 0; i < c; i++) du8[i * 16 + 15] = m[i >> 2]; const ix = new Uint32Array(n * 6); for (let i = 0; i < n; i++) ix.set([i * 4, i * 4 + 1, i * 4 + 2, i * 4, i * 4 + 2, i * 4 + 3], i * 6);
    queue.push(() => { gl.bindVertexArray(geo); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, st, gl.STATIC_DRAW); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, ix, gl.STATIC_DRAW); for (const [l, s, t, nz, of] of [[0, 3, gl.UNSIGNED_SHORT, true, 0], [1, 2, gl.UNSIGNED_SHORT, true, 8], [2, 3, gl.BYTE, true, 12], [3, 1, gl.UNSIGNED_BYTE, false, 15]]) { gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l, s, t, nz, 16, of); } gl.bindVertexArray(null); me.n = n * 6; }); }).catch((e) => console.warn('corridor: geometry', e));
  const lm = (s) => [0, 1, 2, 3].map((i) => img('l' + i, `${D}lm${i}${s}.jpg`)), set = (s) => [['fa', 'webp'], ['wa', 'webp'], ['fn', 'jpg'], ['wn', 'jpg'], ['ca', 'webp'], ['gn', 'jpg'], ['cn', 'jpg']].map(([k, x]) => img(k, `${D}${k}${s}.${x}`, true)); const big = !phone || devicePixelRatio > 2.5;
  me.light = Promise.all([geom, ...lm('_s')]).then(() => { me.lit = true; return Promise.all(set('_s')); }).then(() => { me.ready = true; if (opt.light) return; return Promise.all([...lm(''), ...(big ? set('') : [])]).then(() => (me.full = true)); });
  { const N = phone ? 150 : 300, d = new Float32Array(N * 4); for (let i = 0; i < N; i++) d.set([(rnd(i * 3 + 1) - .5) * 2.5, rnd(i * 3 + 2) * 9, rnd(i * 3 + 3) * 2.6, rnd(i + .5)], i * 4); gl.bindVertexArray(dust); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, d, gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 4, gl.FLOAT, false, 0, 0); gl.vertexAttribDivisor(0, 1); gl.bindVertexArray(null); me.dust = N; }
  let B = null, W = 0, HH = 0; const rt = (w, h, mip) => { w = Math.max(2, w | 0); h = Math.max(2, h | 0); const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texStorage2D(gl.TEXTURE_2D, mip ? 1 + Math.floor(Math.log2(Math.max(w, h))) : 1, gl.R11F_G11F_B10F, w, h); par(mip ? gl.LINEAR_MIPMAP_LINEAR : gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); const b = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, b); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0); return { t, b, w, h }; };
  const rb = (w, h, n, f) => { const r = gl.createRenderbuffer(); gl.bindRenderbuffer(gl.RENDERBUFFER, r); n ? gl.renderbufferStorageMultisample(gl.RENDERBUFFER, n, f, w, h) : gl.renderbufferStorage(gl.RENDERBUFFER, f, w, h); return r; };
  const size = () => { const r = cv.getBoundingClientRect(), d = Math.min(devicePixelRatio || 1, 3), cap = opt.max || (phone ? 1440 * 3120 : 3840 * 2400); let w = Math.round((r.width || innerWidth) * d), h = Math.round((r.height || innerHeight) * d); const k = Math.min(1, Math.sqrt(cap / (w * h))); w = Math.max(2, Math.round(w * k)); h = Math.max(2, Math.round(h * k)); if (w === W && h === HH && B) return; W = cv.width = w; HH = cv.height = h; if (B) { for (const k in B) { const b = B[k]; if (b.t) gl.deleteTexture(b.t); if (b.b) gl.deleteFramebuffer(b.b); if (b.r) b.r.forEach((x) => gl.deleteRenderbuffer(x)); } }
    const S = { s: rt(w, h), r: rt(w >> 1, h >> 1, true), f: rt(w >> 3, h >> 3), a0: rt(w >> 2, h >> 2), a1: rt(w >> 2, h >> 2), b0: rt(w >> 4, h >> 4), b1: rt(w >> 4, h >> 4) }; const ms = Math.min(w * h > 5e6 ? 2 : 4, gl.getInternalformatParameter(gl.RENDERBUFFER, gl.R11F_G11F_B10F, gl.SAMPLES)[0] || 0); const b = gl.createFramebuffer(), c = rb(w, h, ms, gl.R11F_G11F_B10F), z = rb(w, h, ms, gl.DEPTH_COMPONENT24); gl.bindFramebuffer(gl.FRAMEBUFFER, b); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.RENDERBUFFER, c); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, z); S.m = { b, r: [c, z] }; const rz = rb(S.r.w, S.r.h, 0, gl.DEPTH_COMPONENT24); gl.bindFramebuffer(gl.FRAMEBUFFER, S.r.b); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, rz); S.rz = { r: [rz] }; B = S; };
  const persp = (E, X, Y, Z, fx, fy) => { const n = .04, f = 70, A = (f + n) / (n - f), C = 2 * f * n / (n - f), d = (a) => -(a[0] * E[0] + a[1] * E[1] + a[2] * E[2]); return new Float32Array([X[0] * fx, Y[0] * fy, -A * Z[0], Z[0], X[1] * fx, Y[1] * fy, -A * Z[1], Z[1], X[2] * fx, Y[2] * fy, -A * Z[2], Z[2], d(X) * fx, d(Y) * fy, -A * d(Z) + C, d(Z)]); };
  const full = (p, to, set, tex, sub) => { gl.bindFramebuffer(gl.FRAMEBUFFER, to ? to.b : null); const s = to && sub ? sub : 1; gl.viewport(0, 0, Math.round((to ? to.w : W) * s), Math.round((to ? to.h : HH) * s)); gl.bindVertexArray(quad); use(p, set, tex); gl.drawArrays(gl.TRIANGLES, 0, 3); };
  const END = 38.15, DR = [[.12, 6.35, 1.9, .2], [-.52, 11.3, 2.6, 1.1], [.40, 17.2, 2.2, .7], [-.28, 24.4, 1.7, .1]];
  const draw = (me.draw = (dt) => {
    size(); if (queue.length) queue.shift()(); const s = me; s.t += dt;
    // pace: never ahead of the real download, never faster than the eye, never a jump
    const rate = s.fast ? 3.2 : 1 / 1.5, gap = s.want - s.p, v = cl(gap * 5 + .02, 0, rate) * (gap > 0 ? 1 : 0); s.v = mix(s.v || 0, v, 1 - Math.exp(-dt * 9)); if (s.lit || s.t > 2.5 || s.fin) s.p = Math.min(s.want, s.p + s.v * dt); if (s.fin && s.want - s.p < .004) s.p = 1;
    if (s.fin && s.p >= 1 && s.e < 1) s.e = Math.min(1, s.e + dt / (calm ? .7 : s.fast ? .7 : 1.25)); else if (s.e >= 1 && s.land < 1) { s.land = Math.min(1, s.land + dt / (s.fast ? .4 : .52)); if (s.land >= 1) { s.done(); } }
    const e = s.e, go = calm ? 0 : e * e * e * (e * (6 * e - 15) + 10), y = calm ? 12.5 : mix(mix(.15, 13.2, Math.pow(s.p, 1.12)), END, go) + Math.min(s.t, 6) * .05 * (1 - go), sp = s.y == null ? 0 : (y - s.y) / Math.max(dt, .001); s.y = y; s.sp = mix(s.sp || 0, sp, .4);
    const tb = [], pre = [], AGE = [.92, .55, 1.06, .74, 1, .62, 1.08, .46, .9]; for (let i = 0; i < 9; i++) { const t0 = (s.p - (.015 + i * .098)) * 3.1; let b = strike(t0, i + 2, calm); if (!calm) { if (i === 5) b *= rnd(Math.floor(s.t * 17)) < .84 ? 1 : .55; b *= .985 + .015 * Math.sin(s.t * 91 + i); const ty = 3.2 + i * 4.55; if (e > 0) { const die = (y - (ty - 5.2 - e * 2)) / 1.1; if (die > 0) b *= die < .35 ? .25 : die < .6 ? .7 : 0; b *= e > .93 ? cl((1 - e) / .05) : 1; } } else if (e > 0) b *= 1 - sm(0, 1, e); tb.push(b * AGE[i]); pre.push(t0 > 0 && !calm ? cl(t0 * 5) * cl(1.4 - t0) : 0); }
    const A = W / HH, w0 = 24 / 36, vf = A >= 1.6 ? w0 * A / 1 : A > .95 ? w0 * 1.6 : mix(.78, w0 * 1.6, cl((A - .45) / .5)); /* half-height focal, zoom in width on wide screens */ const fy = A >= 1.6 ? 2 * w0 * A * 1 : 2 * vf, fx = fy / A;
    const sw = calm ? 0 : 1 - .55 * go, E = [.045 * Math.sin(s.t * 1.02) * sw * (1 - go), y, 1.46 + (.013 * Math.sin(s.t * 2.05) + .006 * Math.sin(s.t * 3.3)) * sw - .30 * go], yaw = .0065 * Math.sin(s.t * .73) * sw, pit = -.020 - .004 * Math.sin(s.t * .91) * sw + .009 * go, roll = .0035 * Math.sin(s.t * .61 + 1) * sw; const cy = Math.cos(yaw), sy = Math.sin(yaw), cp = Math.cos(pit), spt = Math.sin(pit), Z = [sy * cp, cy * cp, spt], X0 = [cy, -sy, 0], Y0 = [-sy * spt, -cy * spt, cp], cr = Math.cos(roll), sr = Math.sin(roll), X = X0.map((x, i) => x * cr + Y0[i] * sr), Y = Y0.map((x, i) => x * cr - X0[i] * sr); const VP = persp(E, X, Y, Z, fx, fy);
    const pr = (p) => { const d = p.map((x, i) => x - E[i]), q = (a) => a[0] * d[0] + a[1] * d[1] + a[2] * d[2], z = q(Z); return [.5 + q(X) / z * fx * .5, .5 - q(Y) / z * fy * .5, z]; }; const ca = (.42 + .58 * sm(0, .45, s.p)) * (1 - sm(0, .45, s.land)), dr = DR.map((d) => { const k = ((s.t + d[3]) % d[2]) / d[2] * (d[2] + .7) - .7; return [d[0], d[1], calm ? -9 : k]; }).flat();
    const room = 1 - sm(0, .5, s.land), sub = s.q, q = [sub, sub], common = { uTb: tb, uPre: pre, uSc: SC, uCa: ca, uE: E, uT: s.t, uDr: dr, uB: s.land > 0 ? 0 : 1 }; const bl = pr([-.15, 41.77, .21]), tr = pr([.15, 41.77, 1.83]); let bar = [(bl[0] + tr[0]) / 2, (bl[1] + tr[1]) / 2, (tr[0] - bl[0]) / 2, (bl[1] - tr[1]) / 2];
    if (room > .001 && s.n) {
      gl.enable(gl.DEPTH_TEST); gl.enable(gl.CULL_FACE); gl.cullFace(gl.BACK); gl.disable(gl.BLEND); const M = (a) => [a[0], a[1], -a[2]], EM = [E[0], E[1], -E[2]]; /* the room under the floor: same eye, mirrored world */
      const VM = new Float32Array(16); { const m = VP; const r = persp(E, X, Y, Z, fx, fy); /* VP * scale(1,1,-1) */ for (let i = 0; i < 16; i++) VM[i] = r[i]; for (let i = 8; i < 12; i++) VM[i] = -r[i]; }
      const geom = (vp, mir, w, h, eye) => { gl.bindVertexArray(geo); use(P.geo, { ...common, uCa: ca * mix(1, .42, go), uVP: vp, uMir: mir, uR: [w, h], uSub: q, uE: eye, uHi: 1 }, { ...T, rf: mir ? T.gn : B.r.t }); gl.drawElements(gl.TRIANGLES, s.n, gl.UNSIGNED_INT, 0); gl.disable(gl.CULL_FACE); gl.bindVertexArray(quad); use(P.lamp, { ...common, uVP: vp }, {}); gl.drawArrays(gl.TRIANGLES, 0, 756 + 30); gl.enable(gl.CULL_FACE); };
      let w = Math.round(B.r.w * sub), h = Math.round(B.r.h * sub); gl.bindFramebuffer(gl.FRAMEBUFFER, B.r.b); gl.viewport(0, 0, w, h); gl.clearColor(0, 0, 0, 1); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); gl.cullFace(gl.FRONT); geom(VM, 1, w, h, EM); gl.cullFace(gl.BACK); gl.bindTexture(gl.TEXTURE_2D, B.r.t); gl.generateMipmap(gl.TEXTURE_2D);
      w = Math.round(W * sub); h = Math.round(HH * sub); gl.bindFramebuffer(gl.FRAMEBUFFER, B.m.b); gl.viewport(0, 0, w, h); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); geom(VP, 0, w, h, E);
      gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE); gl.depthMask(false); gl.bindVertexArray(dust); use(P.dust, { ...common, uVP: VP, uPx: h * fy * .5 }, {}); gl.drawArraysInstanced(gl.POINTS, 0, 1, s.dust); gl.depthMask(true); gl.disable(gl.BLEND); gl.disable(gl.DEPTH_TEST); gl.disable(gl.CULL_FACE);
      gl.bindFramebuffer(gl.READ_FRAMEBUFFER, B.m.b); gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER, B.s.b); gl.blitFramebuffer(0, 0, w, h, 0, 0, w, h, gl.COLOR_BUFFER_BIT, gl.NEAREST); gl.invalidateFramebuffer(gl.READ_FRAMEBUFFER, [gl.COLOR_ATTACHMENT0, gl.DEPTH_ATTACHMENT]);
      full(P.fog, B.f, { ...common, uCa: ca * mix(1, .6, go), uX: X.map((x) => x / fx), uY: Y.map((x) => x / fy), uZ: Z, uSub: [1, 1] }, {});
      const bb = (a, b, c, d, k) => { full(P.down, b, { uSub: q, uD: [1 / a.w, 1 / a.h], uK: k }, { t0: a.t }, sub); full(P.blur, c, { uSub: q, uD: [1 / b.w, 0] }, { t0: b.t }, sub); full(P.blur, b, { uSub: q, uD: [0, 1 / b.h] }, { t0: c.t }, sub); }; bb(B.s, B.a0, B.a1, 0, 1); bb(B.a0, B.b0, B.b1, 0, 0);
    }
    if (s.land > 0) { const r = cv.getBoundingClientRect(); let g = LOADER.target; if (typeof g === 'function') g = g(); if (!g) { const k = A > 1.6 ? [1, 1.6 / A] : [A / 1.6, 1]; const c = A < 1 ? .3018 : .5; g = { x: (.5 + (.3018 - c) / k[0] - .0104 / k[0]) * r.width + r.left, y: (.5 + (.2085 - .5) / k[1] - .0995 / k[1]) * r.height + r.top, w: .0208 / k[0] * r.width, h: .199 / k[1] * r.height }; } const to = [(g.x - r.left + g.w / 2) / r.width, (g.y - r.top + g.h / 2) / r.height, g.w / 2 / r.width, g.h / 2 / r.height], k = sm(.08, 1, s.land), k2 = k * k * (3 - 2 * k) * .35 + k * .65; bar = bar.map((x, i) => mix(x, to[i], k2)); }
    s.bar = bar; const still = calm ? 0 : 1; full(P.out, null, { uR: [W, HH], uSub: q, uT: s.t, uEx: .86 * mix(1.35, 1, sm(0, .3, s.p)) * mix(1, .58, sm(.45, 1, go)) / mix(1, .58, sm(0, .5, s.land)), uRm: s.n ? room : 0, uRush: calm ? 0 : cl((s.sp - 9) / 26) * .030, uQ: sub < .98 ? 1 : .35, uStill: still, uBar: bar, uBp: s.n && s.land <= 0 ? 0 : 1, uVp: [0, 0], uTx: [1 / W, 1 / HH] }, { t0: B.s.t, t1: B.a0.t, t2: B.b0.t, t3: B.f.t });
  });
  const skip = (ev) => { if (ev.type === 'keydown' && (ev.metaKey || ev.ctrlKey || ev.altKey || ev.key === 'Tab' || ev.key === 'Shift')) return; me.fast = true; }; if (opt.skip !== false) { addEventListener('keydown', skip); addEventListener('pointerdown', skip); me.off = () => { removeEventListener('keydown', skip); removeEventListener('pointerdown', skip); }; }
  cv.addEventListener('webglcontextlost', (ev) => { ev.preventDefault(); me.lost = true; me.done(); });
  // full pixels when the card keeps up; gives up resolution, never smoothness
  let last = 0, slow = 0, quick = 0; const loop = (t) => { if (me.dead || me.lost) return; const raw = t - last, dt = Math.min(.05, raw / 1000 || .016); last = t; if (raw < 200) { if (raw > 22) { slow++; quick = 0; } else { slow = Math.max(0, slow - .34); quick++; } if (slow > 6) { me.q = Math.max(raw > 34 && me.q <= .76 ? .6 : .75, me.q * (raw > 34 ? .78 : .88)); slow = 0; me.cap = me.q; } else if (quick > 50 && me.q < 1 && !me.cap) { me.q = Math.min(1, me.q + .1); quick = 0; } } draw(dt); me.raf = requestAnimationFrame(loop); }; if (!opt.manual) me.raf = requestAnimationFrame((t) => { last = t; loop(t); });
  return LOADER;
}
const set = (p) => { if (L && !L.fin) L.want = Math.max(L.want, cl(p, 0, .97)); return LOADER; };
const finish = () => { if (!L) return Promise.resolve(); L.want = 1; L.fin = true; if (L.nogl || L.lost) L.done(); /* a hidden tab draws no frames: do not hold the site back */ else if (document.hidden) { const m = L; setTimeout(() => document.hidden && m.done(), 400); } return L.promise; };
function stop() { const m = L; if (!m) return; L = null; m.dead = true; cancelAnimationFrame(m.raf); m.off && m.off(); m.done(); if (m.own) { m.cv.remove(); const x = m.gl && m.gl.getExtension('WEBGL_lose_context'); x && x.loseContext(); } }
const here = (document.currentScript && document.currentScript.src) || location.href;
const LOADER = (window.LOADER = { start(h, o) { try { return start(h, o); } catch (e) { console.warn('corridor', e); if (L) L.nogl = true; return LOADER; } }, set, finish, stop, target: null, base: here.replace(/[^/]*$/, ''), get state() { return L; } });
})();
