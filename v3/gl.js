/* MithunOS v3. One canvas, raw WebGL2. Five path-traced sets share one camera, one waterline and one person. */
(() => {
const cv = document.getElementById('gl'), RE = document.documentElement;
const gl = cv.getContext('webgl2', { antialias: false, alpha: false, powerPreference: 'high-performance' });
const ok = gl && gl.getExtension('EXT_color_buffer_float'); if (gl) gl.getExtension('OES_texture_float_linear');
if (!ok) { RE.classList.add('nogl'); window.GL = null; return; }
const PHONE = Math.min(innerWidth, innerHeight) < 560, N = PHONE ? 34000 : 110000, WG = PHONE ? 256 : 512, FW = 160, FH = 100;
let seed = 7; const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647), R = (a, b) => a + rnd() * (b - a), G = () => Math.sqrt(-2 * Math.log(rnd() + 1e-9)) * Math.cos(6.2832 * rnd());

/* ---- helpers ---- */
const HEAD = '#version 300 es\nprecision highp float;precision highp int;precision highp sampler2DArray;\n';
const COMMON = `
const vec3 CAM=vec3(0.,-34.,2.1);const float TW=.765957,TH=.478723,CT=.992115,ST=.125333;
vec3 project(vec3 P){vec3 d=P-CAM;float z=d.y*CT+d.z*ST,u=d.z*CT-d.y*ST;return vec3(.5+d.x/(z*2.*TW),.5-u/(z*2.*TH),z);}
vec3 ray(vec2 p){float nx=(p.x-.5)*2.*TW,ny=(.5-p.y)*2.*TH;return vec3(nx,CT-ny*ST,ST+ny*CT);}
float h1(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
uniform sampler2D uNz;
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return textureLod(uNz,(i+f+.5)/256.,0.).r;}
float va(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+vec2(1,1)),f.x),f.y);}
float fbm(vec2 p){float a=.5,s=0.;for(int i=0;i<4;i++){s+=a*vn(p);p=p*2.03+7.1;a*=.5;}return s;}
`;
function prog(vs, fs, tf) {
  const p = gl.createProgram(); for (const [t, s] of [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]]) { const o = gl.createShader(t); gl.shaderSource(o, HEAD + s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(o) + '\n' + s.split('\n').slice(0, 4).join('\n')); gl.attachShader(p, o); }
  ['a0', 'a1', 'a2', 'a3'].forEach((n, i) => gl.bindAttribLocation(p, i, n)); if (tf) gl.transformFeedbackVaryings(p, tf, gl.SEPARATE_ATTRIBS); gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p));
  const u = {}; for (let i = 0; i < gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i++) { const n = gl.getActiveUniform(p, i).name.replace('[0]', ''); u[n] = gl.getUniformLocation(p, n); } if (u.uNz) { gl.useProgram(p); gl.uniform1i(u.uNz, 7); } return { p, u };
}
const buf = (d, t = gl.ARRAY_BUFFER, m = gl.STATIC_DRAW) => { const b = gl.createBuffer(); gl.bindBuffer(t, b); gl.bufferData(t, d, m); return b; };
const F32 = [gl.R11F_G11F_B10F, gl.RGB, gl.HALF_FLOAT], R2 = [gl.RG16F, gl.RG, gl.HALF_FLOAT];
function target(w, h, f = F32, lin = true) { const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, f[0], w, h, 0, f[1], f[2], null); const m = lin ? gl.LINEAR : gl.NEAREST; gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, m); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, m); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); const b = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, b); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT); return { t, b, w, h }; }
const pair = (w, h, f, l) => { const p = { a: target(w, h, f, l), b: target(w, h, f, l), swap() { [p.a, p.b] = [p.b, p.a]; } }; return p; };
const free = (o) => { if (o) { gl.deleteTexture(o.t); gl.deleteFramebuffer(o.b); } };
const tri = buf(new Float32Array([-1, -1, 3, -1, -1, 3])); const VAO = gl.createVertexArray(); gl.bindVertexArray(VAO);
const on = (n) => { for (let i = 0; i < 4; i++) i < n ? gl.enableVertexAttribArray(i) : gl.disableVertexAttribArray(i); };
const into = (t, w, h) => { gl.bindFramebuffer(gl.FRAMEBUFFER, t ? t.b : null); gl.viewport(0, 0, t ? t.w : w, t ? t.h : h); };
const tx = (u, i, t, k = gl.TEXTURE_2D) => { if (!u) return; gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(k, t); gl.uniform1i(u, i); };
const full = (p, t, w, h) => { into(t, w, h); on(1); gl.bindBuffer(gl.ARRAY_BUFFER, tri); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0); gl.drawArrays(gl.TRIANGLES, 0, 3); };
const nz = gl.createTexture(); { const d = new Uint8Array(256 * 256 * 4); for (let i = 0; i < d.length; i++) d[i] = rnd() * 256; gl.activeTexture(gl.TEXTURE7); gl.bindTexture(gl.TEXTURE_2D, nz); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, 256, 256, 0, gl.RGBA, gl.UNSIGNED_BYTE, d); for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.REPEAT], [gl.TEXTURE_WRAP_T, gl.REPEAT]]) gl.texParameteri(gl.TEXTURE_2D, k, v); gl.activeTexture(gl.TEXTURE0); }
const FULL = `in vec2 a0;out vec2 v;void main(){v=a0*.5+.5;gl_Position=vec4(a0,0,1);}`;

/* ---- fluid: the air the cursor pushes ---- */
const adv = prog(FULL, `in vec2 v;out vec4 o;uniform sampler2D T,V;uniform vec2 px;uniform float dt,k;uniform vec4 sp;uniform vec2 sv;uniform float as;void main(){vec2 q=v-dt*texture(V,v).xy*px*60.;vec2 c=texture(T,q).xy*k;vec2 d=(v-sp.xy)*vec2(as,1.);c+=sv*exp(-dot(d,d)/sp.z);o=vec4(clamp(c,-9.,9.),0,1);}`);
const dvg = prog(FULL, `in vec2 v;out vec4 o;uniform sampler2D V;uniform vec2 px;void main(){float l=texture(V,v-vec2(px.x,0)).x,r=texture(V,v+vec2(px.x,0)).x,b=texture(V,v-vec2(0,px.y)).y,t=texture(V,v+vec2(0,px.y)).y;o=vec4(.5*(r-l+t-b),0,0,1);}`);
const jac = prog(FULL, `in vec2 v;out vec4 o;uniform sampler2D P,D;uniform vec2 px;void main(){o=vec4((texture(P,v-vec2(px.x,0)).x+texture(P,v+vec2(px.x,0)).x+texture(P,v-vec2(0,px.y)).x+texture(P,v+vec2(0,px.y)).x-texture(D,v).x)*.25,0,0,1);}`);
const grd = prog(FULL, `in vec2 v;out vec4 o;uniform sampler2D P,V;uniform vec2 px;void main(){vec2 c=texture(V,v).xy-.5*vec2(texture(P,v+vec2(px.x,0)).x-texture(P,v-vec2(px.x,0)).x,texture(P,v+vec2(0,px.y)).x-texture(P,v-vec2(0,px.y)).x);o=vec4(c,0,1);}`);
const vel = pair(FW, FH, R2), prs = pair(FW, FH, R2), div = target(FW, FH, R2);
/* ---- water: a real height field, in metres on the flooded floor ---- */
const wav = prog(FULL, `in vec2 v;out vec4 o;uniform sampler2D T;uniform vec2 px;uniform vec4 s[5];void main(){vec2 c=texture(T,v).xy;float n=(texture(T,v+vec2(px.x,0)).x+texture(T,v-vec2(px.x,0)).x+texture(T,v+vec2(0,px.y)).x+texture(T,v-vec2(0,px.y)).x)*.5-c.y;n*=.9905;for(int i=0;i<5;i++){if(s[i].z<=0.)continue;vec2 d=(v-s[i].xy)*vec2(1.,1.18);float r=min(dot(d,d)/(s[i].z*s[i].z),40.);n+=s[i].w*(1.-r)*exp(-r);}vec2 e=smoothstep(vec2(0),vec2(.05),v)*smoothstep(vec2(0),vec2(.05),1.-v);n*=mix(.9,1.,e.x*e.y);o=vec4(clamp(n,-1.5,1.5),c.x,0,1);}`);
const wat = pair(WG, WG, R2);
const GX = 44, GY = 52; // metres covered: x -22..22, y -32..20

/* ---- a set: light layers summed live, live pictures on the screens, then the water bends all of it ---- */
const world = prog(FULL, COMMON + `
in vec2 v;out vec4 o;
uniform sampler2DArray uL,uV;uniform sampler2D uM,uWa,uFl;uniform int uN,uQ;uniform float uI[10];uniform vec3 uLt[10];uniform int uPk;const vec3 RED=vec3(1.,.050,.018);uniform mat3 uH[6],uR[6];uniform vec4 uK[6];uniform vec2 uOff,uSize,uMs;uniform vec3 uTc;uniform float uPar;uniform float uT,uAsp,uRain,uFog,uTorch,uRise,uHim;uniform vec3 uTint;
vec3 dec(vec3 c){return c*c*4.;}
uniform sampler2DArray uFg;uniform sampler2D uFm;uniform float uFo;
// the same chair, photographed after he has left
uniform sampler2DArray uGf;uniform sampler2D uGm;uniform float uGk;
// he breathes, and his head follows you: twenty-five photographs of it, five degrees apart
uniform highp sampler2DArray uHd;uniform vec4 uHb;uniform vec2 uHy;uniform vec4 uAl;
vec2 alive(vec2 p){if(uFo<.5)return p;float x=p.x-.5,w=smoothstep(.858,.725,p.y)*smoothstep(.645,.69,p.y)*smoothstep(.066,.040,abs(x));return p+vec2(-x*.020*uAl.x-uAl.y*smoothstep(.86,.70,p.y),uAl.x*.00115)*w;}
vec2 headQ(vec2 p){vec2 h=(p-uHb.xy)/uHb.zw;h.y+=uAl.z*.055*smoothstep(.95,.1,h.y);return h;}
uniform vec3 uLod; // which copy of him, his head and the tall negative fits this screen: worked out once a frame, so a depth edge never drops to a blurrier one
float headA(vec2 h){return uHy.y*(1.-uGk)*smoothstep(0.,.10,min(h.x,1.-h.x))*smoothstep(0.,.07,h.y)*smoothstep(1.,.90,h.y);}
vec3 headT(vec2 h,float l){float f=floor(uHy.x),k=smoothstep(.15,.85,uHy.x-f);vec3 a=textureLod(uHd,vec3(h,l*25.+f),uLod.y).rgb;return k>.002?mix(a,textureLod(uHd,vec3(h,l*25.+min(f+1.,24.)),uLod.y).rgb,k):a;}
// he has his own photograph, four times as dense as the room around him
vec2 figQ(vec2 p){return(p-vec2(.41,.62))/vec2(.18,.38);}
// held upright, a phone sees far above and below the plate: that part comes from a second, taller negative
uniform sampler2DArray uEx;uniform sampler2D uEm;uniform float uEo;
vec2 tallQ(vec2 p){return(p-vec2(.10,-.55))/vec2(.80,2.5);}
float tallA(vec2 p){return uEo*max(smoothstep(.035,.005,p.y),smoothstep(.965,.995,p.y));}
// the same map out of focus: parallax must lean smoothly across an edge, or thin things break into dots
vec3 mkS(vec2 p){if(uEo>.0&&(p.y<.012||p.y>.988))return textureLod(uEm,tallQ(p),1.6).rgb;return textureLod(uM,p,2.).rgb;}
vec3 mk(vec2 p){if(uEo>.0&&(p.y<.012||p.y>.988))return textureLod(uEm,tallQ(p),0.).rgb;return textureLod(uM,p,0.).rgb;}
float figA(vec2 q){return uFo*smoothstep(.0,.16,min(q.x,1.-q.x))*smoothstep(.0,.09,q.y)*step(q.y,1.);}
vec3 lay(vec2 p,int i,vec2 q,float fa,vec2 h,float ha){vec3 t=vec3(0);if(fa<.997)t=textureLod(uL,vec3(p,float(i)),0.).rgb;if(fa>.003){vec3 ff=textureLod(uFg,vec3(q,float(i)),uLod.x).rgb;if(uGk>0.)ff=mix(ff,textureLod(uGf,vec3(q,float(i)),uLod.x).rgb,uGk);t=mix(t,ff,fa);}if(ha>.003)t=mix(t,headT(h,float(i)),ha*fa);float ta=tallA(p);if(ta>.003)t=mix(t,textureLod(uEx,vec3(tallQ(p),float(i)),uLod.z).rgb,ta);return t;}
vec3 plate(vec2 p){vec3 c=vec3(0);vec2 pa=alive(p),q=figQ(pa),h=headQ(pa);float fa=figA(q),ha=headA(h);for(int i=0;i<uN;i++){if(((uPk>>i)&1)==1){vec3 k=uLt[i];if(k.x+k.y+k.z>.004)c+=RED*dot(dec(lay(p,i,q,fa,h,ha)),k);continue;}if(uI[i]<.004)continue;c+=dec(lay(p,i,q,fa,h,ha))*uI[i];}return c;}
vec3 live(vec3 c,vec2 p,mat3 H,vec4 k,float occ,float md){vec3 q=H*vec3(p,1.);if(q.z==0.)return c;vec2 u=q.xy/q.z;if(u.x<0.||u.x>1.||u.y<0.||u.y>1.)return c;
  if(md>3.5){float i=texture(uV,vec3(u,k.x)).r;return mix(c,c*mix(1.,.03,i),occ*k.y);}
  if(md>2.5){vec3 t=pow(texture(uV,vec3(u,k.x)).rgb,vec3(2.2));return c*mix(vec3(1.),vec3(.35),occ)+t*k.y*occ;}
  float g=h1(vec2(floor(u.y*46.),floor(uT*9.)));float gl=step(.992,h1(vec2(floor(uT*3.),k.x)))*step(.8,g);u.x+=gl*(g-.9)*.35;
  vec3 t;float s=.0012+gl*.012;t.r=texture(uV,vec3(u+vec2(s,0),k.x)).r;t.g=texture(uV,vec3(u,k.x)).g;t.b=texture(uV,vec3(u-vec2(s,0),k.x)).b;t=pow(t,vec3(2.2));
  vec2 a=u*vec2(300.,188.),w=fwidth(a);vec2 f=fract(a)-.5;float led=mix(1.,1.55*smoothstep(.62,.18,length(f)),smoothstep(.55,.2,max(w.x,w.y)));t*=led*(.93+.07*sin(u.y*700.))*(1.+.16*smoothstep(.06,0.,abs(fract(u.y-uT*.11)-.5)));
  vec2 e=smoothstep(vec2(0),vec2(.006),u)*smoothstep(vec2(0),vec2(.006),1.-u);return mix(c,t*k.y,e.x*e.y*occ);}
void main(){
  vec2 s=vec2(v.x,1.-v.y);vec2 fl=texture(uFl,v).xy;vec2 p=(s-uOff)/uSize;p-=fl*vec2(1,-1)*.0016;
  vec2 hq=(p-vec2(.5,.80))*vec2(1.6,1.);vec2 hd=(uMs-.5)*vec2(-.030,-.012)*uPar*smoothstep(.13,.34,length(hq));vec2 p0=p;vec3 m=mkS(p);                                  // your head moves, so the place does: near things one way, far things the other, him not at all
  for(int i=0;i<3;i++){float zz=mix(max(m.g*160.,6.),34.,smoothstep(.2,.8,m.r));vec2 np=p0+hd*(1.-10./zz);vec3 m2=mkS(np);p=np;m=m2;}m=mk(p);
  vec2 pal=alive(p),fqq=figQ(pal),hq0=headQ(pal);float fa0=figA(fqq),ha0=headA(hq0),hal=0.;if(fa0>.5)m.rg=uGk>.5?textureLod(uGm,fqq,uLod.x).rg:textureLod(uFm,fqq,uLod.x).rg;if(ha0>.01){hal=headT(hq0,float(uN)).r*ha0;m.r*=1.-hal;m.g=mix(m.g,.062,hal);}float w=smoothstep(.35,.65,m.r),dz=m.g*160.;
  vec3 c;
  if(w>.01){
    vec3 d=ray(p);float tt=2.1/max(-d.z,.004);vec2 g=vec2(0.,-34.)+d.xy*tt;float far=tt;vec2 u=vec2(g.x/28.+.5,(g.y+33.)/28.);vec2 n=vec2(0);float hh=0.;
    if(u.x>0.&&u.x<1.&&u.y>0.&&u.y<1.){vec2 e=1./vec2(textureSize(uWa,0));hh=texture(uWa,u).x;n=vec2(texture(uWa,u+vec2(e.x,0)).x-texture(uWa,u-vec2(e.x,0)).x,texture(uWa,u+vec2(0,e.y)).x-texture(uWa,u-vec2(0,e.y)).x);}
    float q=1./(1.+far*.05);vec2 mi=vec2(vn(g*vec2(.9,.35)+uT*vec2(.25,.5))-.5,vn(g*vec2(1.1,.4)-uT*vec2(.2,.42)+9.)-.5)*.5+vec2(vn(g*3.1+uT*.8)-.5,vn(g*2.7-uT*.7)-.5)*.14;
    vec2 of=(n*vec2(.95,2.5)+mi*vec2(.010,.034)*(1.+uRise*5.))*q;vec2 p2=p+of;vec2 fq2=figQ(p2);float w2=smoothstep(.62,.96,figA(fq2)>.5?(uGk>.5?textureLod(uGm,fq2,uLod.x+1.).r:textureLod(uFm,fq2,uLod.x+1.).r):textureLod(uM,p2,1.).r);if(uEo>0.&&(p2.y<.012||p2.y>.988))w2=smoothstep(.35,.65,mk(p2).r);p2=mix(p,p2,w2);
    c=plate(p2);for(int i=0;i<uQ;i++)c=live(c,p2,uR[i],vec4(uK[i].x,uK[i].y*(uK[i].w>3.5?1.:.62),0,0),step(1.5,uK[i].w)*smoothstep(0.,.5,w),uK[i].w);
    c*=1.+clamp(hh*2.6,-.45,1.1);float gls=pow(clamp(abs(n.y)*9.+abs(n.x)*5.,0.,1.),2.);c+=(dot(c,vec3(.33))*1.6+.010)*vec3(1.,.62,.52)*gls;
    vec2 td=g-uTc.xy;float tr=length(td*vec2(1.,.8));float lit=uTc.z*(exp(-tr*tr*1.6)*.55+exp(-tr*1.1)*.10)*(1.+gls*5.+hh*3.);c+=RED*lit*1.5;
  }else{c=plate(p);for(int i=0;i<uQ;i++){float oc=smoothstep(uK[i].z-3.6,uK[i].z-2.2,dz);c=live(c,p,uH[i],uK[i],step(.5,uK[i].w)*oc,uK[i].w);}}
  if(uTorch>.01&&w<.5){vec2 lp=(uMs-uOff)/uSize;vec3 lm=texture(uM,clamp(lp,.002,.998)).rgb;float lz=min(lm.g*160.,90.)*.93;vec3 Lp=CAM+normalize(ray(lp))*lz,Pp=CAM+normalize(ray(p))*min(dz+(texture(uNz,gl_FragCoord.xy/256.).b-.5)*1.1,120.);vec3 dl=Pp-Lp;float rr=1.4+lz*.085,q2=dot(dl,dl)/(rr*rr),at_=exp(-q2*1.1)+.22/(1.+q2*q2*.7);float lc=dot(c,vec3(.33));c+=(c*2.6+RED*(lc*3.2+.016))*at_*uTorch*step(dz,158.);}
  c+=uTint*fbm(p*vec2(2.2,3.6)+vec2(uT*.03,0.)+fl*.02)*uFog*smoothstep(.9,.45,p.y);
  if(uRain>.0){float l=dot(c,vec3(.33));for(int k=0;k<2;k++){float z=1.+float(k)*.9,x=(s.x*uAsp+s.y*.05)*62.*z,ix=floor(x),r=h1(vec2(ix,3.+float(k)));float y=fract(s.y*(.55+r*.4)*z-uT*(1.5+r)*1.1+r*9.);c+=smoothstep(.90,1.,y)*smoothstep(.5,.1,abs(fract(x)-.5)*3.)*step(.55,r)*(.006+l*.22)*uRain/z;}}
  vec2 ch=(p-vec2(.5,.79))*vec2(2.1,1.);c*=1.+uHim*mix(1.,.16,uFo)*exp(-dot(ch,ch)*30.);
  if(uAl.w>0.&&uFo>.5&&abs(p.x-.5)<.05&&abs(p.y-.695)<.065){float tb=uAl.w,yw=(12.-uHy.x)*.0873;vec2 mo=vec2(.5+sin(yw)*.0135+sin(yw)*tb*.0035,.7045-tb*.0065-tb*tb*.0012),d=(p-mo)*vec2(1.6,1.);float rr=.0055+tb*.0085;vec2 nq=d/rr;float f=vn(nq*1.3+vec2(uT*.35,-uT*.5)+7.)*.62+vn(nq*3.1-vec2(uT*.2,uT*.7))*.38;float va=exp(-dot(nq,nq)*.9)*smoothstep(.22,.72,f)*smoothstep(0.,.35,tb)*exp(-tb*1.05)*(1.-hal)*smoothstep(.3,.7,m.r)*(.35+.65*abs(sin(yw)));vec3 bk=plate(vec2(.5+sign(p.x-.5+1e-4)*.075,.62))+plate(vec2(.5,.60));c+=va*(bk*.34+vec3(.010,.009,.010));}
  vec2 ou=min(p,1.-p);if(uEo>0.)ou.y=min(p.y+.55,1.95-p.y);c*=smoothstep(-.12,0.,min(ou.x,ou.y));
  o=vec4(max(c,0.),1.);}`);

/* ---- one way from world to world. Light leaves his chair and the new place is what it finds.
   Every pixel knows where it stands in the room, so the front crosses real water and climbs real walls ---- */
const door = prog(FULL, COMMON + `
in vec2 v;out vec4 o;uniform sampler2D A,B,uFl,MA,MB;uniform float uK,uT,uAsp,uDir;uniform vec2 uOff,uSize,uMs;uniform vec3 uC;uniform int uM;
const vec3 RED=vec3(1.,.050,.018);
vec3 at(vec2 p,sampler2D M,out float wt){vec3 m=texture(M,clamp(p,.001,.999)).rgb;vec3 d=ray(p);wt=smoothstep(.35,.65,m.r);float tw=2.1/max(-d.z,.004);float dz=max(m.g*160.,1.);vec3 n=normalize(d);vec3 s=CAM+n*dz,w=CAM+d*tw;return mix(s,w,step(.5,wt));}
void main(){
  vec2 s=vec2(v.x,1.-v.y);vec3 c;
  if(uM==1){ // between rooms there is no room to cross, so it leaves from the pointer
    float n=fbm(v*vec2(uAsp,1.)*4.+uT*.2)*.16,D=length((v-vec2(uMs.x,1.-uMs.y))*vec2(uAsp,1.))+n,R=uK*(uAsp+.75)*1.12,e=D-R,w=.03+.05*uK;vec2 dir=normalize(v-vec2(uMs.x,1.-uMs.y)+1e-5);float sh=exp(-e*e/(w*w))*.03*(1.-uK);vec3 a=texture(A,v-dir*sh).rgb*(1.+1.8*exp(-max(e,0.)/(w*3.))),b=texture(B,v+dir*sh).rgb;c=mix(b,a,smoothstep(-w*.4,w*.4,e));c+=RED*exp(-abs(e)/w)*.9*(1.-uK);o=vec4(c,1);return;}
  float k=clamp(uK,0.,1.);vec2 p=(s-uOff)/uSize;float wa,wb;vec3 Pa=at(p,MA,wa),Pb=at(p,MB,wb);vec3 d=normalize(ray(p));float asp=uAsp;
  float R=3.2*(exp(4.15*pow(k,.92))-1.),life=smoothstep(0.,.03,k)*(1.-smoothstep(.84,1.,k));
  float jit=(h1(v*917.+uT)-.5)*.5+(fbm(Pb.xy*.5+Pb.z*.4)-.47)*(.5+R*.05);
  float da=length(Pa.xy-uC.xy)+jit,db=length(Pb.xy-uC.xy)+jit;bool him=wb<.5&&length(Pb-vec3(uC.xy,.7))<1.5;
  vec2 rd=normalize((p-vec2(.5,.80))*vec2(asp,1.)+1e-5)*vec2(1.,-1.);
  // the old world, lit by what is coming; the new one, still wet and dark
  float ea=da-R,lead=exp(-max(ea,0.)/(1.5+R*.30))*life;vec3 a=texture(A,v-rd*lead*.004).rgb,b=texture(B,v).rgb;float la=dot(a,vec3(.33)),lb=dot(b,vec3(.33));
  vec3 A_=a*(1.-.35*smoothstep(0.,.3,k))+RED*(la*2.2+.006)*lead*1.6;
  float young=exp(-max(R-db,0.)/(2.+R*.5))*life*step(db,R);vec3 B_=b+RED*(lb*2.4+.006)*young*1.3;
  // the wave: a ring of water around him, taller as it goes
  vec2 oc=CAM.xy-uC.xy;float qa=dot(d.xy,d.xy),qb=dot(oc,d.xy),di=qb*qb-qa*(dot(oc,oc)-R*R);
  float z2=-9.,z1=-9.;vec2 n2=vec2(0),n1=vec2(0);if(di>0.){float sq=sqrt(di);float t2=(-qb+sq)/qa,t1=(-qb-sq)/qa;if(t2>0.){vec3 q=CAM+d*t2;z2=q.z;n2=(q.xy-uC.xy)/R;}if(t1>0.){vec3 q=CAM+d*t1;z1=q.z;n1=(q.xy-uC.xy)/R;}}
  float H=min((.35+R*.19)*smoothstep(0.,1.2,R)+1.1*exp(-pow((R-2.2)/1.6,2.)),15.);
  #define TOP(n) (H*(.55+.55*vn(n*(R*.085+1.1)+vec2(uT*.25,3.))+.16*vn(n*(R*.30+2.)+vec2(7.,uT*.5))))
  vec3 c_;bool inB=db<R||him;
  if(inB)c_=B_;else{bool skyB=da>R;vec3 far=skyB?A_:B_*.45;c_=mix(far,B_,smoothstep(.60,.96,k));}
  for(int f=0;f<2;f++){float z=f==0?z2:z1;vec2 n=f==0?n2:n1;if(z<-.05)continue;if(f==0&&inB)continue;float top=TOP(n);if(z>top*1.04)continue;
    float arc=(f==0?atan(n.x,n.y):atan(n.x,-n.y))*R,rel=clamp(z/max(top,.01),0.,1.);
    // one glassy swell. It does not need detail of its own: it bends the photograph behind it
    float wsc=1./(1.6+R*.11);vec2 q=vec2(arc,z*1.25-uT*(1.+R*.05))*wsc;vec2 e=vec2(.08,0.);
    #define HF(u) (va(u)+.34*va((u)*2.3+vec2(4.,uT*.35)))
    float h0=HF(q);vec2 nn=vec2(HF(q+e.xy)-h0,HF(q+e.yx)-h0)/.08;float bell=4.*rel*(1.-rel);float curl=smoothstep(.55,1.,rel);
    float px_=H/max(1.,length(CAM.xy-uC.xy)+(f==0?R:-R));                                                             // its height on screen
    vec2 bend=vec2(nn.x*.050,nn.y*.020)+vec2(0.,(.5-rel)*.95*px_*.55+curl*curl*px_*.35);bend*=f==0?1.:.6;
    vec3 thr;float ds=.0035+.010*curl;if(f==0){thr.r=texture(A,clamp(v+bend*(1.-ds*6.),.002,.998)).r;thr.g=texture(A,clamp(v+bend,.002,.998)).g;thr.b=texture(A,clamp(v+bend*(1.+ds*6.),.002,.998)).b;}else thr=mix(c_,texture(A,clamp(v+bend,.002,.998)).rgb,.25);
    float dep=1./(1.+R*.03);vec3 w=thr*mix(vec3(.96,.97,.98),vec3(.62,.60,.60),bell*.6+curl*.2);
    float fr=.03+.55*pow(curl,2.5)+.22*pow(clamp(length(nn)*.55,0.,1.),3.);vec2 rf=vec2(v.x-nn.x*.10,clamp(v.y+.30+nn.y*.05,.002,.998));vec3 env=texture(A,rf).rgb*.8+texture(B,clamp(vec2(1.-v.x,v.y+.2),.002,.998)).rgb*.5;w=mix(w,env,clamp(fr,0.,.85));
    w+=RED*(.006+.030*bell)*dep*1.5+RED*pow(smoothstep(.86,1.,rel),2.)*1.1*dep+vec3(1.,.62,.52)*pow(smoothstep(.945,.995,rel),2.)*.55*dep;      // the cursor's light gathers in the thin edge
    w+=RED*exp(-z/(.07+R*.004))*.85*dep;                                                                              // and where it meets the floor
    float al=smoothstep(1.03,.985,z/top)*(f==0?1.:.55+.45*curl)*life;c_=mix(c_,w,al);}
  // it goes over the lens
  float hit=exp(-pow((R-9.6)/2.1,2.))*step(.001,k);if(hit>.01){vec2 q=v*vec2(asp,1.)*1.7+vec2(0.,uT*2.6);vec2 bd=(vec2(vn(q)+.4*vn(q*2.2),vn(q+5.)+.4*vn(q*2.2+3.))-.7)*.46*hit;vec3 m=vec3(0);for(int i=0;i<6;i++){float g=float(i)/5.-.5;m+=texture(B,clamp(v+bd+rd*g*.07*hit,.002,.998)).rgb*.55+texture(A,clamp(v-bd*.8+rd*g*.05,.002,.998)).rgb*.45;}m/=6.;float s3=vn(q*1.3+bd*7.),s4=vn(q*2.1+s3*3.);m=m*vec3(.90,.93,.94)*(.80+.6*s3)+RED*.10*pow(s3,2.)+(m*2.+vec3(.05,.035,.032))*pow(s4,6.)*1.6;c_=mix(c_,m,smoothstep(.05,.75,hit)*.92);}
  o=vec4(mix(c_,b,smoothstep(.93,1.,k)),1);}`);

/* ---- particles with mass ---- */
const SIM = prog(COMMON + `
in vec4 a0,a1,a2,a3;out vec4 oP,oV;uniform float dt,uT,uGrip,uWild,uKick,uX,uW,uBurst,uTy;uniform sampler2D uFl;uniform vec2 uOff,uSize;uniform vec3 uC;
vec3 curl(vec3 p){float a=vn(p.xz*.35+uT*.11+3.),b=vn(p.yx*.31-uT*.09),c=vn(p.zy*.4+uT*.07+7.);return vec3(sin(a*12.6)+cos(b*9.),sin(c*12.6)+cos(a*9.),sin(b*12.6)+cos(c*9.));}
void main(){vec3 p=a0.xyz,ve=a1.xyz,tg=a2.xyz;float al=a0.w;vec4 r=a3;
  vec3 wa=curl(tg*.8+r.xyz*9.)*uWild*(.25+r.x*1.6);float fall=step(uTy,-.5);if(fall>.5){tg.z=mod(tg.z-uT*(.35+r.y*1.1),24.)-.4;tg.x+=sin(uT*.4+r.x*20.)*1.1;if(abs(tg.z-p.z)>9.){p=tg;ve*=.0;}}
  float k=mix(12.,46.,r.x)*uGrip;ve+=(k*(tg+wa-p)-1.55*sqrt(max(k,.01))*ve)*dt;ve+=curl(p*.6+r.w*3.)*(uKick*(14.+26.*r.y)+uBurst*30.)*dt;
  vec3 q=project(p);vec2 s=uOff+q.xy*uSize;float dist=max(q.z,1.);
  vec2 f=texture(uFl,vec2(s.x,1.-s.y)).xy;ve.xz+=f*vec2(1.,1.)*dist*.42*dt*(.6+r.z);
  float d=abs(s.x-uX)-uW;float e=exp(-d*d*260.)*step(.0005,uW);ve.x+=sign(s.x-uX)*e*dist*5.5*dt*(.5+r.w);ve.z+=e*dist*(r.y-.35)*4.*dt;ve.y-=e*dist*r.z*1.4*dt;
  if(uBurst>.01){vec3 b=p-uC;ve+=normalize(b+vec3(r.x-.5,r.y-.5,r.z-.5))*uBurst*(20.+60.*r.w)*dt;}
  p+=ve*dt;if(p.z<.02&&fall<.5&&tg.z>0.){p.z=.02;ve.z=abs(ve.z)*.3;}oP=vec4(p,a2.w);oV=vec4(ve,mix(a1.w,e,.12));gl_Position=vec4(0);}`, `out vec4 o;void main(){o=vec4(0);}`, ['oP', 'oV']);
const PART = prog(COMMON + `
in vec4 a0,a1,a3;out vec3 vC;flat out vec3 vG;uniform vec2 uOff,uSize,uLook;uniform float uPx,uT,uS,uGl,uMir,uA,uHeat;uniform vec3 uC1,uC2;uniform vec3 uPiv;uniform float uTurn,uFlick;
void main(){vec3 p=a0.xyz;if(uTurn>0.){vec3 d=p-uPiv;float a=uLook.x*uTurn,b=-uLook.y*uTurn*.5;d.xy=mat2(cos(a),sin(a),-sin(a),cos(a))*d.xy;d.yz=mat2(cos(b),sin(b),-sin(b),cos(b))*d.yz;p=uPiv+d;}
  float b=a0.w;vec4 r=a3;if(uMir>.5){if(p.z<.0){gl_Position=vec4(9);return;}p.z=-p.z;p.x+=sin(p.y*2.+uT*1.3+r.x)*.05;}
  vec3 q=project(p);vec2 s=uOff+q.xy*uSize;gl_Position=q.z<.6?vec4(9,9,9,1):vec4(s.x*2.-1.,1.-s.y*2.,0,1);
  float sp=length(a1.xyz);float g=step(1.-uGl,r.z);float fl=uFlick*step(.975,fract(r.y*57.+floor(uT*7.+r.x*40.)*.137))*step(.45,b);
  vec3 c=mix(uC1,uC2,smoothstep(.75,1.,b)*.9+fl);c*=(.10+b*1.25)*(1.+fl*1.4);c=mix(c,vec3(1.,.42,.16)*1.4,clamp(a1.w*1.5+sp*.012*uHeat,0.,.9));
  float sz=uPx*uS*(g>.5?1.:.62)*(.6+.8*min(b,1.))/q.z;vC=c*uA*min(1.,sz*sz*.6)*(uMir>.5?.42:1.);gl_PointSize=max(sz,1.);if(b<.004||sz<.12)gl_Position=vec4(9,9,9,1);
  float ch=floor(mod(r.z*311.+floor(uT*(.5+r.x*1.5)+r.y*9.),40.));vG=vec3(mod(ch,8.),floor(ch/8.),g*step(4.5,sz));}`, `
in vec3 vC;flat in vec3 vG;out vec4 o;uniform sampler2D uAt,uM;uniform float uMir;uniform vec2 uOff,uSize,uRes;
void main(){vec2 p=gl_PointCoord;float a;if(vG.z>.5){a=texture(uAt,(vG.xy+p)/vec2(8.,5.)).r*1.25+.13*step(max(abs(p.x-.5),abs(p.y-.5)),.46);}else{float d=length(p-.5);a=smoothstep(.5,.05,d);}
  if(uMir>.5){vec2 s=gl_FragCoord.xy/uRes;s.y=1.-s.y;a*=smoothstep(.4,.6,texture(uM,(s-uOff)/uSize).r);}o=vec4(vC*a,0.);}`);

/* ---- the cursor itself ---- */
const CAR = prog(COMMON + `in vec2 a0;out vec2 v;uniform vec4 uP;uniform vec2 uWH,uOff,uSize;uniform float uMir,uT;void main(){v=a0;vec3 p=uP.xyz+vec3(a0.x*uWH.x*3.,0.,a0.y*uWH.y*1.4);if(uMir>.5)p.z=-p.z;vec3 q=project(p);vec2 s=uOff+q.xy*uSize;gl_Position=q.z<.5?vec4(9):vec4(s.x*2.-1.,1.-s.y*2.,0,1);}`, COMMON + `
in vec2 v;out vec4 o;uniform float uMir,uT,uA,uHot;uniform sampler2D uM;uniform vec2 uOff,uSize,uRes,uWH;
void main(){vec2 p=v*vec2(3.,1.4);if(uMir>.5)p.x+=sin(v.y*22.+uT*3.)*.10+(vn(vec2(v.y*40.,uT*4.))-.5)*.22;vec2 d=abs(p)-.5;float in_=smoothstep(.03,-.03,max(d.x,d.y*uWH.y/uWH.x));float g=exp(-length(max(d*uWH/uWH.x,0.))*3.2);
  vec3 c=mix(vec3(1.,.045,.018),vec3(1.,.11,.05),in_*uHot)*(in_*3.4+g*.42*smoothstep(1.5,.6,max(abs(p.x),abs(p.y*1.6))));float a=uA;if(uMir>.5){vec2 s=gl_FragCoord.xy/uRes;s.y=1.-s.y;a*=.6*smoothstep(.4,.6,texture(uM,(s-uOff)/uSize).r);}o=vec4(c*a,0.);}`);

/* ---- a screen leaves the wall ---- */
const peel = prog(`in vec2 a0;out vec2 v;out float vE;out vec3 vN;uniform mat3 uH;uniform float uP,uT;uniform vec2 uO;
vec4 P(vec2 a,out float e){e=uP<.5?8.*uP*uP*uP*uP:1.-pow(-2.*uP+2.,4.)/2.;vec3 h=uH*vec3(a,1.);vec2 q=h.xy/h.z,f=vec2(a.x*2.-1.,1.-a.y*2.)*1.002;vec2 p=mix(q,f,e);float z=0.;return vec4(p,z,1.);}
void main(){v=a0;float e,k;vec4 c=P(a0,e);vec3 dx=P(a0+vec2(.02,0),k).xyz-c.xyz,dy=P(a0+vec2(0,.02),k).xyz-c.xyz;vN=normalize(cross(dy,dx));vE=e;gl_Position=vec4(c.xy,0,1);}`, COMMON + `
in vec2 v;in float vE;in vec3 vN;out vec4 o;uniform sampler2DArray uV;uniform sampler2D uS;uniform vec3 C1;uniform float uL1,uAsp,uDis,uT;uniform vec2 uO,uMs,uRes;
vec2 cov(vec2 u){float a=1.6;vec2 s=a>uAsp?vec2(uAsp/a,1.):vec2(1.,a/uAsp);return(u-.5)*s+.5;}
vec3 im(vec2 u,float l){return pow(textureLod(uV,vec3(u,uL1),l).rgb,vec3(2.2));}
uniform vec2 uOff,uSize;uniform float uRb;
// still the same place. Every other lamp is off, the wall has fallen out of focus, and he has not
vec3 room(){vec2 s=gl_FragCoord.xy/uRes;vec2 p=(vec2(s.x,1.-s.y)-uOff)/uSize;vec2 h=(p-vec2(.5,.80))*vec2(3.1,1.25);float near=smoothstep(.06,.30,dot(h,h)),water=smoothstep(.63,.70,p.y);float r=mix(.0,.030,near)*mix(1.,.45,water);
  vec3 b=vec3(0);float ws=0.;float j=texture(uNz,gl_FragCoord.xy/256.).g*6.283;for(int i=0;i<16;i++){float a=float(i)*2.39996+j,q=sqrt((float(i)+.5)/16.);vec3 t=min(textureLod(uS,clamp(s+vec2(cos(a)/uAsp,sin(a))*q*r*1.6,.001,.999),0.).rgb,vec3(6.));float w=1.+dot(t,vec3(.5));b+=t*w;ws+=w;}b/=ws;
  float l=dot(b,vec3(.33));vec2 q=(v-vec2(.5,.62))*vec2(uAsp,1.);b=mix(b,C1*l*1.5,.35)*.62+C1*.020*exp(-dot(q,q)*2.2)*(.7+.5*fbm(v*3.+uT*.04));
  float side=smoothstep(.75,.0,abs(v.x-.5)*1.3);return b*mix(.62,1.,side)*uRb;}
void main(){vec3 n=normalize(vN);float nz=abs(n.z),F=.04+.96*pow(1.-nz,4.);vec2 u=mix(v,cov(v),vE);float s=sin(vE*3.14159);vec3 c=vec3(im(u+vec2(.004*s,0),0.).r,im(u,0.).g,im(u-vec2(.004*s,0),0.).b)*(1.15-.5*s*(1.-nz));
  vec2 cell=v*vec2(300.,188.);vec2 lp=fract(cell)-.5;c*=mix(1.,1.5*smoothstep(.62,.2,length(lp)),(1.-vE)*smoothstep(.6,.2,fwidth(cell.x)));
  if(s>.01){vec3 bh=textureLod(uS,gl_FragCoord.xy/uRes+n.xy*.05,0.).rgb;c=mix(c,bh*1.4+vec3(.03),F*s*.8);c+=vec3(1.)*pow(nz,40.)*s*.10;}
  if(uDis>0.)c=mix(c,room(),smoothstep(0.,1.,uDis));o=vec4(c,1);}`);

/* ---- bloom and the final grade ---- */
const down = prog(FULL, `in vec2 v;out vec4 o;uniform sampler2D T;uniform vec2 px;uniform float uF;vec3 g(vec2 d){return min(texture(T,v+d*px).rgb,vec3(24.));}void main(){vec3 e=g(vec2(0)),a=g(vec2(-1,-1))+g(vec2(1,-1))+g(vec2(-1,1))+g(vec2(1,1)),b=g(vec2(-2,-2))+g(vec2(2,-2))+g(vec2(-2,2))+g(vec2(2,2)),c=g(vec2(0,-2))+g(vec2(0,2))+g(vec2(-2,0))+g(vec2(2,0));vec3 r=e*.125+a*.125+b*.03125+c*.0625;if(uF>.5)r=min(r,vec3(14.));o=vec4(r,1);}`);
const up = prog(FULL, `in vec2 v;out vec4 o;uniform sampler2D T,U;uniform vec2 px;uniform float k;vec3 g(vec2 d){return texture(T,v+d*px).rgb;}void main(){vec3 r=g(vec2(0))*4.+(g(vec2(1,0))+g(vec2(-1,0))+g(vec2(0,1))+g(vec2(0,-1)))*2.+g(vec2(1,1))+g(vec2(-1,1))+g(vec2(1,-1))+g(vec2(-1,-1));o=vec4(texture(U,v).rgb+r/16.*k,1);}`);
const post = prog(FULL, COMMON + `in vec2 v;out vec4 o;uniform sampler2D T,B,Hl,uFl;uniform float uT,uAsp,uE,uDim,uLeak,uWet,uUp;uniform vec2 uRes;uniform vec4 uDry;
float tone(float x){float l=clamp((log2(max(x,1e-6)/.18)+8.2)/13.4,0.,1.);return(1./(1.+exp(-(l-.615)*11.5))-.000846)/(.98820-.000846);}
vec3 beads(vec2 p,float n,float am){vec2 g=p*vec2(n,n*.62);float col=floor(g.x),r=h1(vec2(col,n));g.y+=uT*(.05+.55*step(.72,r)*r)*(.6+.8*vn(vec2(uT*1.3,col)))+r*13.;vec2 id=vec2(col,floor(g.y));float h=h1(id+n),s=(.05+.17*pow(h1(id+3.),2.2))*smoothstep(1.-am,1.-am+.12,h);if(s<.02)return vec3(0);vec2 q=fract(g)-vec2(.5+(h1(id+1.)-.5)*.5,.5+(h1(id+2.)-.5)*.4);q.x+=(vn(p*60.)-.5)*.10;q.y*=.78-.22*sign(q.y)*step(.72,r);float d=length(q);float in_=smoothstep(s,s*.82,d);return vec3(q/s*in_*sqrt(max(0.,1.-d*d/(s*s)))*-1.,in_);}
void main(){float tk=floor(uT*24.);vec2 wv=(vec2(h1(vec2(tk,1.)),h1(vec2(tk,2.)))-.5)*.00055+vec2(sin(uT*.9),cos(uT*.7))*.0003;vec2 u=v+wv;
  vec2 f=texture(uFl,v).xy,d=u-.5;float r2=dot(d*vec2(uAsp/1.6,1.),d*vec2(uAsp/1.6,1.));u=.5+d*(1.-.018*(.5-r2));vec3 bd=vec3(0);if(uWet>.01){vec2 wp=v*vec2(uAsp,1.);float bs=uAsp<.95?1.9:1.;vec3 b1=beads(wp,9.*bs,uWet*.30),b2=beads(wp+4.3,19.*bs,uWet*.42),b3=beads(wp+9.1,40.*bs,uWet*.5);bd=b1.z>.01?b1:b2.z>.01?b2:b3;bd*=smoothstep(.75,1.35,length((v-uDry.xy)/uDry.zw));u+=bd.xy*vec2(1./uAsp,1.)*.032;u=clamp(u,.002,.998);}vec2 k=normalize(d+1e-5)*(.0011*r2*4.+min(length(f)*.00035,.004))+f*.0002;
  vec3 c=vec3(texture(T,u+k).r,texture(T,u).g,texture(T,u-k).b);vec2 e1=1./uRes;vec3 n1=texture(T,u+vec2(0.,e1.y)).rgb,n2=texture(T,u-vec2(0.,e1.y)).rgb,n3=texture(T,u+vec2(e1.x,0.)).rgb,n4=texture(T,u-vec2(e1.x,0.)).rgb;vec3 mn=min(c,min(min(n1,n2),min(n3,n4))),mx=max(c,max(max(n1,n2),max(n3,n4)));float am=sqrt(clamp(min(mn.g,max(0.,2.5-mx.g))/max(mx.g,1e-3),0.,1.));float wg=-am*mix(.17,.225,uUp);c=max((c+(n1+n2+n3+n4)*wg)/(1.+4.*wg),0.);c=clamp(c,mn*.75,mx*1.25);vec3 b=texture(B,u).rgb,h=texture(Hl,u).rgb;
  c+=b*.055;c*=1.+bd.z*(-.10+.8*pow(max(0.,bd.x*.35-bd.y*.9),4.));float hm=max(dot(h,vec3(.333))-.42,0.);c+=min(hm,3.)*vec3(.26,.045,.010);
  c*=uE*(1.+.012*sin(tk*2.1)*sin(tk*.77));c+=uLeak*vec3(1.,.22,.06)*exp(-pow(abs(v.x-(.5+.6*sin(uT*1.7)))*2.2,2.))*.5;
  c=mat3(.90,.06,.04,.035,.885,.09,.02,.055,.87)*c;vec3 y=vec3(tone(c.r),tone(c.g),tone(c.b));float g=dot(y,vec3(.333));y=g+(y-g)*1.28;y+=vec3(-.006,.002,.010)*pow(1.-clamp(y,0.,1.),vec3(4.))+vec3(.012,.004,-.012)*y*(1.-y);
  y*=1.-.75*(d.x*d.x*1.5+d.y*d.y);y*=uDim;
  vec2 q=gl_FragCoord.xy/(256.*1.3)+vec2(h1(vec2(tk,5.)),h1(vec2(tk,6.)));vec3 n=texture(uNz,q).rgb+.5*texture(uNz,q*1.93+.37).gbr-.75;n=mix(vec3(dot(n,vec3(.333))),n,.45);vec3 yc=clamp(y,0.,1.);y+=n*.050*(.30+1.3*sqrt(yc)*(1.-yc))*mix(.5,1.,uDim);
  vec2 sp=vec2(h1(vec2(tk,8.)),h1(vec2(tk,9.)));y+=step(.93,h1(vec2(tk,10.)))*smoothstep(.0016,.0006,length((v-sp)*vec2(uAsp,1.)))*.5;o=vec4(y,1);}`);

/* ---- sizes ---- */
let W = 0, H = 0, CW = 0, CH = 0, rs = 1, sa, sb, sc, bl = [], SPT = 0; const DQ = Math.min(devicePixelRatio || 1, PHONE ? 1.8 : 2), sz = [null, null];
const build = (w, h) => { const o = { W: w, H: h, sa: target(w, h), sb: target(w, h), sc: target(w, h), bl: [] }; let a = w >> 1, b = h >> 1; for (let i = 0; i < 6 && b > 8; i++) { o.bl.push(target(a, b)); a >>= 1; b >>= 1; } o.bl.forEach((t) => { t.u = target(t.w, t.h); }); o.n = o.bl.length; return o; };
const scrap = (o) => { if (o) { [o.sa, o.sb, o.sc, ...o.bl, ...o.bl.map((t) => t.u)].forEach(free); } };
const use = (i) => { const o = sz[i]; W = o.W; H = o.H; sa = o.sa; sb = o.sb; sc = o.sc; bl = o.bl; SPT = o.n; };
let fastK = 1, moveK = .72; // moveK: how sharp the picture stays while two worlds are drawn at once
function size(force) { const cap = Math.min(1, Math.sqrt(4.6e6 / (innerWidth * innerHeight * DQ * DQ))), w = Math.round(innerWidth * DQ * cap), h = Math.round(innerHeight * DQ * cap); if (w === CW && h === CH && !force) return; if (w !== CW || h !== CH) { cv.width = CW = w; cv.height = CH = h; } sz.forEach(scrap); sz[0] = build(Math.round(w * rs), Math.round(h * rs)); fastK = quick ? 1 : moveK; sz[1] = fastK < 1 ? build(Math.round(w * rs * fastK), Math.round(h * rs * fastK)) : null; use(0); }
let quick = false, slow = 0, good = 0;
addEventListener('resize', () => size()); size();
const wait1 = new Uint8Array(4), flush = () => { gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, wait1); };
/* a quarter-second speed test while the hall is still dark, so every machine gets the sharpest picture it can hold at speed */
function calibrate(s) { const run = (n) => { flush(); const t = performance.now(); for (let i = 0; i < n; i++) draw(s); flush(); return (performance.now() - t) / n; }; run(4); let ms = 1e9; const t0 = performance.now(); for (let i = 0; i < 5 && performance.now() - t0 < 420; i++) ms = Math.min(ms, run(2)); quick = ms < 6; rs = ms > 17 ? Math.max(.72, Math.sqrt(17 / ms)) : 1; moveK = Math.min(.8, Math.max(.6, Math.sqrt(5.5 / (ms * rs * rs)))); size(true); return { ms, rs }; }
/* sharpness wins over speed: only give pixels up after a full second of real trouble, and take them back when there is room */
function pace(ms) { if (ms > 160 || document.hidden) { slow = 0; return; } slow = ms > 31 ? slow + 1 : Math.max(0, slow - 1); good = ms < 18.5 ? good + 1 : Math.max(0, good - 2); if (slow > 36 && rs > .66) { rs = Math.max(.66, rs * .9); slow = 0; good = -1200; size(true); } else if (good > 300 && rs < 1) { rs = Math.min(1, rs * 1.1); good = -200; size(true); } }

/* ---- pictures ---- */
let got = 0; const bytes = (u) => fetch(u).then((r) => { if (!r.ok) throw u; return r.blob(); }).then((b) => { got++; return b; }).then(createImageBitmap).catch(() => new Promise((y, n) => { const i = new Image(); i.onload = () => y(i); i.onerror = n; i.src = u; }));
function texArr(w, h, n, mip) { const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D_ARRAY, t); gl.texStorage3D(gl.TEXTURE_2D_ARRAY, mip ? Math.floor(Math.log2(Math.max(w, h))) + 1 : 1, gl.RGBA8, w, h, n); gl.texParameteri(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_MIN_FILTER, mip ? gl.LINEAR_MIPMAP_LINEAR : gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_MAG_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); return t; }
const LW = PHONE ? 1200 : 1600, LH = PHONE ? 752 : 1003, LN = 16, LIVE = texArr(LW, LH, LN, true), lc = document.createElement('canvas'); lc.width = LW; lc.height = LH; const lx = lc.getContext('2d');
function putLive(i, draw) { lx.setTransform(1, 0, 0, 1, 0, 0); lx.globalAlpha = 1; lx.fillStyle = '#000'; lx.fillRect(0, 0, LW, LH); lx.setTransform(LW / 1200, 0, 0, LH / 752, 0, 0); lx.imageSmoothingQuality = 'high'; draw(lx, 1200, 752); gl.bindTexture(gl.TEXTURE_2D_ARRAY, LIVE); gl.texSubImage3D(gl.TEXTURE_2D_ARRAY, 0, 0, 0, i, LW, LH, 1, gl.RGBA, gl.UNSIGNED_BYTE, lc); gl.generateMipmap(gl.TEXTURE_2D_ARRAY); }
const af = gl.getExtension('EXT_texture_filter_anisotropic'); if (af) { gl.bindTexture(gl.TEXTURE_2D_ARRAY, LIVE); gl.texParameterf(gl.TEXTURE_2D_ARRAY, af.TEXTURE_MAX_ANISOTROPY_EXT, Math.min(16, gl.getParameter(af.MAX_TEXTURE_MAX_ANISOTROPY_EXT))); }
const sets = {};
const HI = !PHONE && (navigator.deviceMemory || 8) >= 4 && true; const hiOK = () => CW * rs > 2050;
const tex2 = (m) => { const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, m); for (const [a, b] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, a, b); return t; };
const rest = () => new Promise((r) => setTimeout(r, 24));
async function bring(name, layers, dir) { const ps = [...layers, 'mask'].map((l) => bytes(`${dir}${name}_${l}.webp`)); const first = await ps[0], t = texArr(first.width, first.height, layers.length, false); for (let i = 0; i < layers.length; i++) { const b = await ps[i]; gl.bindTexture(gl.TEXTURE_2D_ARRAY, t); gl.texSubImage3D(gl.TEXTURE_2D_ARRAY, 0, 0, 0, i, b.width, b.height, 1, gl.RGBA, gl.UNSIGNED_BYTE, b); b.close && b.close(); if (first.width > 2000) await rest(); } const m = tex2(await ps[layers.length]); gl.bindTexture(gl.TEXTURE_2D, m); gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); return { t, m }; }
async function extra(name, dir, key, file = name) { const s = sets[name], bz = key + 'l'; if (!s || !s.ok || s[key]) return; if (s[bz]) return s[bz]; return s[bz] = (async () => { try { const ps = [...s.layers, 'mask'].map((l) => bytes(`/v3/img/${dir}/${file}_${l}.${l === 'mask' ? 'webp' : 'jpg'}`)); const b0 = await ps[0], w0 = b0.width, h0 = b0.height, t = texArr(w0, h0, s.layers.length, true); for (let i = 0; i < s.layers.length; i++) { const b = await ps[i]; gl.bindTexture(gl.TEXTURE_2D_ARRAY, t); gl.texSubImage3D(gl.TEXTURE_2D_ARRAY, 0, 0, 0, i, b.width, b.height, 1, gl.RGBA, gl.UNSIGNED_BYTE, b); b.close && b.close(); await rest(); } gl.bindTexture(gl.TEXTURE_2D_ARRAY, t); gl.generateMipmap(gl.TEXTURE_2D_ARRAY); const m = tex2(await ps[s.layers.length]); gl.bindTexture(gl.TEXTURE_2D, m); gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); if (sets[name] !== s) { gl.deleteTexture(t); gl.deleteTexture(m); return; } s[key] = { t, m, w: w0, h: h0 }; } catch (e) { } })(); }
let hc = null; async function heads(name) { const s = sets[name]; if (!s || !s.ok || s.h || s.hl) return; s.hl = true; try { const j = await fetch(`/v3/img/head/${name}.json`).then((r) => { if (!r.ok) throw 0; return r.json(); }), [w, h] = j.px, n = s.layers.length + 1; const ps = [...s.layers, 'a'].map((l) => bytes(`/v3/img/head/${name}_${l}.jpg`)); for (const p of ps) p.catch(() => {}); const t = gl.createTexture(); gl.activeTexture(gl.TEXTURE15); gl.bindTexture(gl.TEXTURE_2D_ARRAY, t); gl.texStorage3D(gl.TEXTURE_2D_ARRAY, 4, gl.RGBA8, w, h, n * 25);
    if (!hc) { hc = document.createElement('canvas').getContext('2d', { willReadFrequently: true }); } for (let i = 0; i < n; i++) { const b = await ps[i]; for (let k = 0; k < 5; k++) { hc.canvas.width = w; hc.canvas.height = h * 5; hc.drawImage(b, 0, -k * h * 5); const d = hc.getImageData(0, 0, w, h * 5).data; gl.activeTexture(gl.TEXTURE15); gl.bindTexture(gl.TEXTURE_2D_ARRAY, t); gl.texSubImage3D(gl.TEXTURE_2D_ARRAY, 0, 0, 0, i * 25 + k * 5, w, h, 5, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(d.buffer)); await rest(); } b.close && b.close(); }
    gl.activeTexture(gl.TEXTURE15); gl.bindTexture(gl.TEXTURE_2D_ARRAY, t); gl.generateMipmap(gl.TEXTURE_2D_ARRAY); for (const [a, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D_ARRAY, a, v); if (sets[name] !== s) { gl.deleteTexture(t); return; } s.h = { t, m: null, box: j.box, w, h }; } catch (e) { } }
const gone = (n) => Promise.all([extra(n, 'fig', 'g', 'gone'), W < H * .95 ? extra(n, 'tall', 'g2', 'gone') : 0]), figure = (n) => extra(n, 'fig', 'f'), tall = (n) => extra(n, 'tall', 'e');
function loadSet(name, layers) { if (sets[name]) return sets[name].ready; const s = sets[name] = { name, layers, ok: false, hi: false }; s.ready = bring(name, layers, '/v3/img/m/').then((o) => { if (sets[name] !== s) { gl.deleteTexture(o.t); gl.deleteTexture(o.m); return; } Object.assign(s, o); s.ok = true; figure(name); }); return s.ready; }
async function sharpen(name) { const s = sets[name]; if (!HI || !hiOK() || !s || s.hi) return; s.hi = true; await s.ready; const o = await bring(name, s.layers, '/v3/img/'); if (sets[name] !== s || !s.hi) { gl.deleteTexture(o.t); gl.deleteTexture(o.m); return; } gl.deleteTexture(s.t); gl.deleteTexture(s.m); Object.assign(s, o); }
async function soften(name) { const s = sets[name]; if (!s || !s.hi) return; s.hi = false; const o = await bring(name, s.layers, '/v3/img/m/'); if (sets[name] !== s || s.hi) { gl.deleteTexture(o.t); gl.deleteTexture(o.m); return; } gl.deleteTexture(s.t); gl.deleteTexture(s.m); Object.assign(s, o); }
const drop = (name) => { const s = sets[name]; if (s && s.ok) { for (const x of [s.f, s.e, s.h]) if (x) { gl.deleteTexture(x.t); x.m && gl.deleteTexture(x.m); } gl.deleteTexture(s.t); gl.deleteTexture(s.m); delete sets[name]; } };
const atlas = gl.createTexture();
function makeAtlas() { const c = document.createElement('canvas'), s = 48, x = c.getContext('2d'); c.width = 8 * s; c.height = 5 * s; x.fillStyle = '#000'; x.fillRect(0, 0, c.width, c.height); x.fillStyle = '#fff'; x.font = '700 38px "JetBrains Mono",Menlo,monospace'; x.textAlign = 'center'; x.textBaseline = 'middle';[...'01{}[]()<>/\\=+*#&%$;:!?_|~MITHUNSDAR^@x-'].slice(0, 40).forEach((ch, i) => x.fillText(ch, (i % 8 + .5) * s, (Math.floor(i / 8) + .54) * s)); gl.bindTexture(gl.TEXTURE_2D, atlas); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, c); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.generateMipmap(gl.TEXTURE_2D); }

/* ---- matrices ---- */
function homog(q) { const [[x0, y0], [x1, y1], [x2, y2], [x3, y3]] = q, a = x1 - x2, b = x3 - x2, c = x0 - x1 + x2 - x3, d = y1 - y2, e = y3 - y2, f = y0 - y1 + y2 - y3, D = a * e - b * d || 1e-9, g = (c * e - b * f) / D, h = (a * f - c * d) / D; return [x1 - x0 + g * x1, y1 - y0 + g * y1, g, x3 - x0 + h * x3, y3 - y0 + h * y3, h, x0, y0, 1]; }
function inv(m) { const [a, b, c, d, e, f, g, h, i] = m, A = e * i - f * h, B = c * h - b * i, C = b * f - c * e, D = a * A + d * B + g * C || 1e-12; return [A, B, C, f * g - d * i, a * i - c * g, c * d - a * f, d * h - e * g, b * g - a * h, a * e - b * d].map((v) => v / D); }
/* corners arrive BL BR TR TL; pictures want TL TR BR BL */
const H_of = (c) => inv(homog([c[3], c[2], c[1], c[0]]));

/* ---- particle store ---- */
const z4 = () => new Float32Array(N * 4); const rn = z4(); for (let i = 0; i < N * 4; i++) rn[i] = rnd(); const bR = buf(rn);
const st = [0, 1].map(() => { const a = z4(); for (let i = 0; i < N; i++) { const t = R(0, 6.283), r = R(3, 16); a[i * 4] = Math.cos(t) * r; a[i * 4 + 1] = -20 + Math.sin(t) * r * .7; a[i * 4 + 2] = R(0, 9); a[i * 4 + 3] = .0; } return { p: buf(a, gl.ARRAY_BUFFER, gl.DYNAMIC_COPY), v: buf(z4(), gl.ARRAY_BUFFER, gl.DYNAMIC_COPY) }; }); let cur = 0;
const tfb = gl.createTransformFeedback(), shapes = {};
const shape = (name, fn) => { const a = z4(); for (let i = 0; i < N; i++) a.set(fn(i, i / N), i * 4); if (shapes[name]) { gl.bindBuffer(gl.ARRAY_BUFFER, shapes[name]); gl.bufferData(gl.ARRAY_BUFFER, a, gl.DYNAMIC_DRAW); } else shapes[name] = buf(a, gl.ARRAY_BUFFER, gl.DYNAMIC_DRAW); };
const attr = (bs) => { on(bs.length); bs.forEach((b, i) => { gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.vertexAttribPointer(i, 4, gl.FLOAT, false, 0, 0); }); };

const GXn = 60, GYn = 38, gv = [], gi = []; for (let y = 0; y <= GYn; y++) for (let x = 0; x <= GXn; x++) gv.push(x / GXn, y / GYn); for (let y = 0; y < GYn; y++) for (let x = 0; x < GXn; x++) { const i = y * (GXn + 1) + x; gi.push(i, i + 1, i + GXn + 1, i + 1, i + GXn + 2, i + GXn + 1); } const grid = buf(new Float32Array(gv)), gridI = buf(new Uint16Array(gi), gl.ELEMENT_ARRAY_BUFFER), quad = buf(new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1].map((v) => v * .5 * 2)));

/* ---- simulate ---- */
const px = [1 / FW, 1 / FH]; let sid = 0;
function sim(s, dt) {
  gl.disable(gl.BLEND); let u = adv.u; gl.useProgram(adv.p); tx(u.T, 0, vel.a.t); tx(u.V, 1, vel.a.t); gl.uniform2fv(u.px, px); gl.uniform1f(u.dt, dt); gl.uniform1f(u.k, Math.exp(-dt * 1.5)); gl.uniform4f(u.sp, s.mx, 1 - s.my, .0022, 0); gl.uniform2f(u.sv, s.vx, -s.vy); gl.uniform1f(u.as, W / H); full(adv, vel.b); vel.swap();
  gl.useProgram(dvg.p); tx(dvg.u.V, 0, vel.a.t); gl.uniform2fv(dvg.u.px, px); full(dvg, div); gl.useProgram(jac.p); gl.uniform2fv(jac.u.px, px); for (let i = 0; i < (PHONE ? 6 : 12); i++) { tx(jac.u.P, 0, prs.a.t); tx(jac.u.D, 1, div.t); full(jac, prs.b); prs.swap(); }
  gl.useProgram(grd.p); tx(grd.u.P, 0, prs.a.t); tx(grd.u.V, 1, vel.a.t); gl.uniform2fv(grd.u.px, px); full(grd, vel.b); vel.swap();
  gl.useProgram(wav.p); gl.uniform2f(wav.u.px, 1 / WG, 1 / WG); for (let k = 0; k < 2; k++) { tx(wav.u.T, 0, wat.a.t); gl.uniform4fv(wav.u.s, k ? ZERO5 : s.drops); full(wav, wat.b); wat.swap(); }
  u = SIM.u; gl.useProgram(SIM.p); const A = st[cur], B = st[1 - cur]; attr([A.p, A.v, shapes[s.shape], bR]); tx(u.uFl, 0, vel.a.t);
  gl.uniform1f(u.dt, dt); gl.uniform1f(u.uT, s.t); for (const [k, v] of [['uGrip', s.grip], ['uWild', s.wild], ['uKick', s.kick], ['uX', s.dx], ['uW', s.dw], ['uBurst', s.burst], ['uTy', s.fall ? -1 : 0]]) gl.uniform1f(u[k], v); gl.uniform2fv(u.uOff, s.off); gl.uniform2fv(u.uSize, s.size); gl.uniform3fv(u.uC, s.piv);
  gl.bindBuffer(gl.ARRAY_BUFFER, null); gl.bindTransformFeedback(gl.TRANSFORM_FEEDBACK, tfb); gl.bindBufferBase(gl.TRANSFORM_FEEDBACK_BUFFER, 0, B.p); gl.bindBufferBase(gl.TRANSFORM_FEEDBACK_BUFFER, 1, B.v); gl.enable(gl.RASTERIZER_DISCARD); gl.beginTransformFeedback(gl.POINTS); gl.drawArrays(gl.POINTS, 0, N); gl.endTransformFeedback(); gl.disable(gl.RASTERIZER_DISCARD); gl.bindTransformFeedback(gl.TRANSFORM_FEEDBACK, null); cur = 1 - cur;
}
const ZERO5 = new Float32Array(20), iA = new Float32Array(10), lA = new Float32Array(30), hA = new Float32Array(54), rA = new Float32Array(54), kA = new Float32Array(24);
function drawWorld(w, s, t) {
  const S = sets[w.set]; if (!S || !S.ok) { into(t); gl.clearColor(0, 0, 0, 1); gl.clear(gl.COLOR_BUFFER_BIT); return; }
  const u = world.u; gl.useProgram(world.p); tx(u.uL, 0, S.t, gl.TEXTURE_2D_ARRAY); tx(u.uV, 1, LIVE, gl.TEXTURE_2D_ARRAY); tx(u.uM, 2, S.m); tx(u.uWa, 3, wat.a.t); tx(u.uFl, 4, vel.a.t);
  iA.fill(0); S.layers.forEach((l, i) => { iA[i] = w.I[l] || 0; }); gl.uniform1i(u.uN, S.layers.length); gl.uniform1fv(u.uI, iA); let pk = 0; if (w.P) { lA.fill(0); S.layers.forEach((l, i) => { const a = w.P[l]; if (a) { pk |= 1 << i; lA.set(a, i * 3); } }); gl.uniform3fv(u.uLt, lA); } gl.uniform1i(u.uPk, pk); const Q = w.quads; gl.uniform1i(u.uQ, Q.length); hA.fill(0); rA.fill(0); kA.fill(0); Q.forEach((o, i) => { hA.set(o.H, i * 9); rA.set(o.R, i * 9); kA.set([o.tex, o.gain, o.z, o.mode], i * 4); }); gl.uniformMatrix3fv(u.uH, false, hA); gl.uniformMatrix3fv(u.uR, false, rA); gl.uniform4fv(u.uK, kA);
  gl.uniform2fv(u.uOff, s.off); gl.uniform2fv(u.uSize, s.size); gl.uniform2f(u.uMs, s.mx, s.my); gl.uniform1f(u.uT, s.t); gl.uniform1f(u.uAsp, W / H); gl.uniform1f(u.uRain, w.rain); gl.uniform1f(u.uFog, w.fog); gl.uniform1f(u.uHim, w.him || 0); gl.uniform1f(u.uPar, s.par ?? 1); if (S.f) { tx(u.uFg, 5, S.f.t, gl.TEXTURE_2D_ARRAY); tx(u.uFm, 6, S.f.m); } else { gl.uniform1i(u.uFg, 5); gl.uniform1i(u.uFm, 6); gl.activeTexture(gl.TEXTURE5); gl.bindTexture(gl.TEXTURE_2D_ARRAY, S.t); gl.activeTexture(gl.TEXTURE6); gl.bindTexture(gl.TEXTURE_2D, S.m); } const gk = S.g ? s.gone || 0 : 0; gl.uniform1f(u.uGk, gk); const ld = (o, a, b) => o && o.w ? Math.max(0, Math.log2(Math.max(o.w / (W * s.size[0] * a), o.h / (H * s.size[1] * b))) - .15) : 0; gl.uniform3f(u.uLod, ld(S.f, .18, .38), S.h ? ld(S.h, S.h.box[2], S.h.box[3]) : 0, ld(S.e, .8, 2.5)); if (S.g) { tx(u.uGf, 11, S.g.t, gl.TEXTURE_2D_ARRAY); tx(u.uGm, 12, S.g.m); } else { gl.uniform1i(u.uGf, 11); gl.uniform1i(u.uGm, 12); gl.activeTexture(gl.TEXTURE11); gl.bindTexture(gl.TEXTURE_2D_ARRAY, S.t); gl.activeTexture(gl.TEXTURE12); gl.bindTexture(gl.TEXTURE_2D, S.m); } const SE = gk > .5 && S.g2 ? S.g2 : S.e; if (S.e) { tx(u.uEx, 8, SE.t, gl.TEXTURE_2D_ARRAY); tx(u.uEm, 9, SE.m); } else { gl.uniform1i(u.uEx, 8); gl.uniform1i(u.uEm, 9); gl.activeTexture(gl.TEXTURE8); gl.bindTexture(gl.TEXTURE_2D_ARRAY, S.t); gl.activeTexture(gl.TEXTURE9); gl.bindTexture(gl.TEXTURE_2D, S.m); if (W < H * .95) tall(S.name); } if (S.e) S.et ??= s.t; S.eo = S.e ? Math.min(1, Math.max(0, s.t - S.et) / .5) : 0; gl.uniform1f(u.uEo, W < H * .95 ? S.eo : 0); if (S.f) S.ft ??= s.t; S.fo = S.f ? Math.min(1, Math.max(0, s.t - S.ft) / .5) : 0; gl.uniform1f(u.uFo, S.fo); if (S.h) { tx(u.uHd, 10, S.h.t, gl.TEXTURE_2D_ARRAY); gl.uniform4fv(u.uHb, S.h.box); S.ht ??= s.t; } else { gl.uniform1i(u.uHd, 10); gl.activeTexture(gl.TEXTURE10); gl.bindTexture(gl.TEXTURE_2D_ARRAY, S.t); if (S.f && !window.__ldr) heads(S.name); } gl.uniform2f(u.uHy, s.look ?? 12, S.h && S.fo >= 1 ? Math.min(1, Math.max(0, s.t - S.ht) / .5) : 0); gl.uniform4f(u.uAl, s.breath || 0, s.sway || 0, s.nod || 0, s.vapour || 0); gl.uniform3fv(u.uTc, s.touch || [0, 0, 0]); gl.uniform1f(u.uTorch, s.torch); gl.uniform1f(u.uRise, s.slosh); gl.uniform3fv(u.uTint, w.tint); full(world, t);
}
function draw(s) {
  size(); use(s.fast && sz[1] ? 1 : 0); const asp = W / H; gl.disable(gl.BLEND); let scene = sa; const cov = false;
  if (!cov) { drawWorld(s.a, s, sa); if (s.b && s.k > 0) { if (s.k < .999) { drawWorld(s.b, s, sb); const u = door.u; gl.useProgram(door.p); tx(u.A, 0, sa.t); tx(u.B, 1, sb.t); tx(u.uFl, 2, vel.a.t); tx(u.MA, 3, sets[s.a.set].m); tx(u.MB, 4, sets[s.b.set].m); gl.uniform1i(u.uM, 0); gl.uniform1f(u.uK, s.k); gl.uniform1f(u.uT, s.t); gl.uniform1f(u.uAsp, asp); gl.uniform2fv(u.uOff, s.off); gl.uniform2fv(u.uSize, s.size); gl.uniform2f(u.uMs, s.mx, s.my); gl.uniform3fv(u.uC, s.src || [0, -24, 0]); full(door, sc); scene = sc; } else drawWorld(s.b, s, sa); } }
  if (s.peel) { const e = s.peel, u = peel.u; const snap = scene === sa ? sb : sa; if (!cov) { gl.bindFramebuffer(gl.READ_FRAMEBUFFER, scene.b); gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER, snap.b); gl.blitFramebuffer(0, 0, W, H, 0, 0, W, H, gl.COLOR_BUFFER_BIT, gl.NEAREST); } into(scene); gl.useProgram(peel.p); on(1); gl.bindBuffer(gl.ARRAY_BUFFER, grid); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gridI); const n = (p) => [(s.off[0] + p[0] * s.size[0]) * 2 - 1, 1 - (s.off[1] + p[1] * s.size[1]) * 2], k = e.quad.map(n);
    gl.uniformMatrix3fv(u.uH, false, homog([k[3], k[2], k[1], k[0]])); gl.uniform1f(u.uP, e.p); gl.uniform1f(u.uDis, e.dis); gl.uniform2fv(u.uOff, s.off); gl.uniform2fv(u.uSize, s.size); gl.uniform1f(u.uRb, s.rb ?? 1); gl.uniform1f(u.uAsp, asp); gl.uniform1f(u.uL1, e.tex); gl.uniform1f(u.uT, s.t); gl.uniform3fv(u.C1, e.c); gl.uniform2fv(u.uO, e.o); gl.uniform2f(u.uMs, s.mx, s.my); gl.uniform2f(u.uRes, W, H); tx(u.uV, 0, LIVE, gl.TEXTURE_2D_ARRAY); tx(u.uS, 1, snap.t); gl.drawElements(gl.TRIANGLES, gi.length, gl.UNSIGNED_SHORT, 0);
    if (e.next) { // room to room: the same door
      const o2 = scene === sa ? sb : sa, keep = e.tex; into(o2); gl.uniform1f(u.uL1, e.next.tex); gl.uniform3fv(u.C1, e.next.c); gl.drawElements(gl.TRIANGLES, gi.length, gl.UNSIGNED_SHORT, 0); const d = door.u; gl.useProgram(door.p); tx(d.A, 0, scene.t); tx(d.B, 1, o2.t); tx(d.MA, 3, scene.t); tx(d.MB, 4, scene.t); gl.uniform1i(d.uM, 1); gl.uniform1f(d.uK, e.next.k); gl.uniform1f(d.uT, s.t); gl.uniform1f(d.uAsp, asp); gl.uniform2f(d.uMs, s.mx, s.my); full(door, sc); scene = sc; } }
  into(scene); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE); const W0 = s.k > .5 && s.b ? s.b : s.a, M = sets[W0.set]; const B = st[cur]; let u = PART.u; gl.useProgram(PART.p); gl.disableVertexAttribArray(2); [[0, B.p], [1, B.v], [3, bR]].forEach(([i, b]) => { gl.enableVertexAttribArray(i); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.vertexAttribPointer(i, 4, gl.FLOAT, false, 0, 0); });
  tx(u.uAt, 0, atlas); if (M && M.ok) tx(u.uM, 1, M.m); gl.uniform2fv(u.uOff, s.off); gl.uniform2fv(u.uSize, s.size); gl.uniform2f(u.uRes, W, H); gl.uniform2f(u.uLook, s.lx, s.ly); gl.uniform1f(u.uPx, s.size[1] * H / .957446); gl.uniform1f(u.uT, s.t); gl.uniform1f(u.uS, s.psize); gl.uniform1f(u.uGl, s.glyph); gl.uniform1f(u.uHeat, s.heat); gl.uniform3fv(u.uC1, s.c1); gl.uniform3fv(u.uC2, s.c2); gl.uniform3fv(u.uPiv, s.piv); gl.uniform1f(u.uTurn, s.turn); gl.uniform1f(u.uFlick, s.flick); gl.uniform1f(u.uA, s.pa);
  for (const m of (cov || !(M && M.ok) ? [0] : [1, 0])) { gl.uniform1f(u.uMir, m); gl.drawArrays(gl.POINTS, 0, Math.max(1, Math.round(N * (s.count ?? 1)))); }
  if (s.ca > .01 && !cov) { u = CAR.u; gl.useProgram(CAR.p); on(1); gl.bindBuffer(gl.ARRAY_BUFFER, quad); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0); gl.uniform4f(u.uP, ...s.cp, 1); gl.uniform2fv(u.uWH, s.cw); gl.uniform2fv(u.uOff, s.off); gl.uniform2fv(u.uSize, s.size); gl.uniform2f(u.uRes, W, H); gl.uniform1f(u.uT, s.t); gl.uniform1f(u.uA, s.ca); gl.uniform1f(u.uHot, s.hot); if (M && M.ok) tx(u.uM, 1, M.m); for (const m of M && M.ok ? [1, 0] : [0]) { gl.uniform1f(u.uMir, m); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); } }
  gl.disable(gl.BLEND); let src = scene; gl.useProgram(down.p); for (let i = 0; i < SPT; i++) { tx(down.u.T, 0, src.t); gl.uniform2f(down.u.px, 1 / src.w, 1 / src.h); gl.uniform1f(down.u.uF, i ? 0 : 1); full(down, bl[i]); src = bl[i]; }
  gl.useProgram(up.p); let lo = bl[SPT - 1]; for (let i = SPT - 2; i >= 0; i--) { tx(up.u.T, 0, lo.t); tx(up.u.U, 1, bl[i].t); gl.uniform2f(up.u.px, 1 / lo.w, 1 / lo.h); gl.uniform1f(up.u.k, 1.); full(up, bl[i].u); lo = bl[i].u; }
  u = post.u; gl.useProgram(post.p); tx(u.T, 0, scene.t); tx(u.B, 1, lo.t); tx(u.uFl, 2, vel.a.t); tx(u.Hl, 3, (bl[1] || bl[0]).t); gl.uniform2f(u.uRes, W, H); gl.uniform1f(u.uLeak, 0); gl.uniform1f(u.uUp, W < CW ? 1 : .3); gl.uniform1f(u.uWet, s.wet || 0); gl.uniform4f(u.uDry, s.off[0] + .5 * s.size[0], 1 - (s.off[1] + .80 * s.size[1]), .085 * s.size[0], .155 * s.size[1]); gl.uniform1f(u.uT, s.t); gl.uniform1f(u.uAsp, asp); gl.uniform1f(u.uE, s.exp); gl.uniform1f(u.uDim, s.dim); full(post, null, CW, CH);
}
cv.addEventListener('webglcontextlost', (e) => { e.preventDefault(); RE.classList.add('nogl'); });
window.GL = { gone, figure, tall, get got() { return got; }, sim, draw, pace, calibrate, get info() { const e = gl.getExtension('WEBGL_debug_renderer_info'); return { CW, CH, W, H, rs, quick, fastK, gpu: e ? gl.getParameter(e.UNMASKED_RENDERER_WEBGL) : 'unknown' }; }, loadSet, sharpen, soften, drop, sets, putLive, bytes, makeAtlas, shape, shapes, H_of, homog, inv, N, R, G, rnd, PHONE, LW, LH };
})();
