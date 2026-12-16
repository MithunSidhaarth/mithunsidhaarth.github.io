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
p=b.new_context(viewport=dict(width=w,height=h)).new_page(); p.on('console',lambda m:m.type=='error' and print('ERR',m.text[:600])); p.on('pageerror',lambda e:print('PE',str(e)[:600])); p.goto(f'http://127.0.0.1:{srv.server_port}/#{n}'); p.wait_for_function('__L.live',timeout=60000)

for k in '12345':
    p.keyboard.press(k); p.wait_for_timeout(3500); print(k,p.evaluate("[__L.S.n,__L.S.clk.toFixed(1),__L.live]"))
p.mouse.move(200,200); p.mouse.move(500,300); p.wait_for_timeout(500); print('done'); b.close(); pw.stop()
