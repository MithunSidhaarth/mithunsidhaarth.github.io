# python3 fr.py loader t1,t2,... out [w h] : contact sheet
import sys,http.server,threading,io
from playwright.sync_api import sync_playwright
from PIL import Image
n=int(sys.argv[1]); ts=[float(x) for x in sys.argv[2].split(',')]; out=sys.argv[3]; w,h=(int(sys.argv[4]),int(sys.argv[5])) if len(sys.argv)>5 else (960,600); cols=int(sys.argv[6]) if len(sys.argv)>6 else 2
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory='/home/claude/loaders',**k)
    def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),Q); threading.Thread(target=srv.serve_forever,daemon=True).start()
pw=sync_playwright().start(); b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox'])
p=b.new_context(viewport=dict(width=w,height=h)).new_page(); p.on('console',lambda m:m.type=='error' and print('ERR',m.text[:600])); p.on('pageerror',lambda e:print('PE',str(e)[:600])); p.add_init_script('window.__keep=1'); p.goto(f'http://127.0.0.1:{srv.server_port}/#{n}'); p.wait_for_function('__L.live',timeout=60000)
import base64; ims=[]; c=0.; ST=1/15 if n==5 else .2
p.set_default_timeout(120000)
for t in ts:
    k=max(1,round((t-c)/ST)) if n==5 else max(1,round((t-c)/.1)); d=(t-c)/k; 
    p.evaluate("""([k,d,wipe])=>{if(wipe&&__L.S.clk>.9)for(let i=0;i<14;i++)__L.ptr.segs.push([.60+i*.018,.62-.12*Math.sin(i*.45),.60+(i+1)*.018,.62-.12*Math.sin((i+1)*.45)]);for(let i=0;i<k;i++)__L.frame(d)}""",[k,d,n==5 and 1.0<t<2.2]); c=t
    ims.append(Image.open(io.BytesIO(base64.b64decode(p.evaluate("document.querySelector('canvas').toDataURL('image/jpeg',.93).split(',')[1]")))).convert('RGB'))
W,H=ims[0].size; S=Image.new('RGB',(W*cols,H*((len(ims)+cols-1)//cols)))
for i,m in enumerate(ims): S.paste(m,((i%cols)*W,(i//cols)*H))
S.save(out,quality=88); b.close(); pw.stop()
