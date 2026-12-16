import sys,json,time,http.server,threading,functools
from playwright.sync_api import sync_playwright
H=functools.partial(http.server.SimpleHTTPRequestHandler,directory='/home/claude/site4'); H.log_message=lambda *a:None
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory='/home/claude/site4',**k)
    def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),Q); threading.Thread(target=srv.serve_forever,daemon=True).start(); U=f'http://127.0.0.1:{srv.server_port}/'
INIT="""window.__still=1;const g=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(t,o){return g.call(this,t,t==='webgl2'?{...o,preserveDrawingBuffer:true}:o)};
window.requestAnimationFrame=f=>1;
window.__run=(sec,draw=true)=>{const gs=GL.sim;const d=GL.draw;GL.draw=()=>{};let n=Math.round(sec*30);const t0=performance.now();let i=0;return new Promise(ok=>{const go=()=>{for(let q=0;q<4&&i<n;q++,i++){GL.sim=i%8?()=>{}:gs;__v3.step(1/30,0)}if(i<n)setTimeout(go,0);else{GL.sim=gs;GL.draw=d;if(draw)__v3.step(.0001,0);ok(performance.now()-t0)}};go()})};"""
def session(size=(1440,900),touch=False):
    pw=sync_playwright().start(); b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox'])
    c=b.new_context(viewport=dict(width=size[0],height=size[1]),has_touch=touch,is_mobile=touch); p=c.new_page(); p.errs=[]
    p.on('console',lambda m:m.type=='error' and 'ERR_' not in m.text and p.errs.append(m.text)); p.on('pageerror',lambda e:p.errs.append(str(e))); p.add_init_script(INIT); p.U=U; return pw,b,p
def shot(p,n): p.screenshot(path=f'/home/claude/test/{n}.jpg',type='jpeg',quality=80,timeout=90000)
