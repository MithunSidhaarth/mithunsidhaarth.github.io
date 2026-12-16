import http.server,threading,time
from playwright.sync_api import sync_playwright
from PIL import Image
import io
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory='/home/claude/loaders',**k)
    def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),Q); threading.Thread(target=srv.serve_forever,daemon=True).start()
pw=sync_playwright().start(); b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox'])
p=b.new_page(viewport=dict(width=1280,height=720)); p.on('console',lambda m:'GL Driver' in m.text or print('C',m.text[:200])); p.on('pageerror',lambda m:print('PE',str(m)[:200]))
p.add_init_script("navigator.mediaCapabilities.decodingInfo=async(q)=>({supported:true,smooth:q.video.width<3000,powerEfficient:true})")
p.route('**/hostpage',lambda r:r.fulfill(body='<body style="margin:0;background:#000"><script src="/corridor.js"></script>',content_type='text/html')); p.goto(f'http://127.0.0.1:{srv.server_port}/hostpage')
p.evaluate("()=>{LOADER.start(document.body,{base:'/',movie:true,keep:true,max:160000,skip:false});LOADER.set(1);window.P=LOADER.finish().then(()=>window.DONE=1);window.LOG=[];const S=LOADER.state;const t0=performance.now();(function q(){LOG.push([Math.round(performance.now()-t0),S.film.on,+S.e.toFixed(3),+S.land.toFixed(2),S.film.v?+S.film.v.currentTime.toFixed(2):-1,S.film.v?S.film.v.style.opacity:'']);if(!window.DONE)setTimeout(q,120)})()}")
p.wait_for_timeout(1500); print(p.evaluate("(()=>{const f=LOADER.state.film;return [f.want,f.file,f.ready,!!f.v,LOADER.state.lit,LOADER.state.calm,navigator.connection&&navigator.connection.downlink,navigator.connection.saveData,innerWidth,innerHeight]})()"))
t0=time.time(); sh={}
while time.time()-t0<60:
    st=p.evaluate("[LOADER.state.film.on,LOADER.state.e,LOADER.state.land,LOADER.state.film.ready,LOADER.state.film.file,!!window.DONE]")
    k=('hold' if st[0]==0 and st[1]==0 else 'f1' if st[0]==1 else 'play' if st[0]==2 else 'end')
    if k=='hold' or k not in sh or k=='play' or k=='end' and 'end2' not in sh:
        i=Image.open(io.BytesIO(p.screenshot())); k=k if k!='play' else 'play%d'%min(2,round(st[1]*2)); sh[k if k!='end' or 'end' not in sh else 'end2']=i
    if st[5]: break
print(st); L=p.evaluate("LOG"); print(len(L),L[::max(1,len(L)//25)]); ks=list(sh); S=Image.new('RGB',(3840,2160)); [S.paste(sh[k],((i%3)*1280,(i//3)*720)) for i,k in enumerate(ks)]; print(ks); S.resize((1920,1080)).save('fm.jpg',quality=90)
b.close()
