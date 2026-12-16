# films the walk: python3 film.py W H frames_from to step(for parallel halves)
import http.server,threading,sys,base64,time
from playwright.sync_api import sync_playwright
W,H,part,parts,N=map(int,sys.argv[1:6]); only=[int(x) for x in sys.argv[6].split(',')] if len(sys.argv)>6 else None
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory='/home/claude/loaders',**k)
    def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),Q); threading.Thread(target=srv.serve_forever,daemon=True).start()
pw=sync_playwright().start(); b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox'])
p=b.new_page(viewport=dict(width=W//2,height=H//2),device_scale_factor=2); p.on('console',lambda m:m.type=='error' and print(m.text[:300])); p.set_default_timeout(300000)
p.route('**/hostpage',lambda r:r.fulfill(body='<body style="margin:0;background:#000"><script src="/corridor.js"></script>',content_type='text/html')); p.goto(f'http://127.0.0.1:{srv.server_port}/hostpage')
p.evaluate("()=>{LOADER.start(document.body,{base:'/',manual:true,keep:true,film:true});LOADER.set(1);LOADER.finish();const s=LOADER.state;s.small=.02;s.q=1}")
for i in range(200):
    p.evaluate("LOADER.state.draw(0)"); p.wait_for_timeout(60)
    if p.evaluate("!!LOADER.state.full"): break
p.evaluate("()=>{const s=LOADER.state;for(let i=0;i<30;i++)s.draw(0);s.small=1;s.q=1;s.p=1;s.go=true}"); t0=time.time()
for f in (only or range(part,N,parts)):
    d=p.evaluate("([f,N])=>{const s=LOADER.state;s.at(f/(N-1));return s.cv.toDataURL('image/jpeg',.985)}",[f,N]); open(f'/root/ldr/walk/{f:04d}.jpg','wb').write(base64.b64decode(d.split(',')[1]))
    if f<6*parts: print(f,round(time.time()-t0,1),p.evaluate("[LOADER.state.cv.width,LOADER.state.cv.height]"),flush=True)
b.close()
