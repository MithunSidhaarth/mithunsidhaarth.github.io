from s4 import *
from PIL import Image,ImageDraw
import sys
pw,b,p=session((1600,980)); p.goto(p.U+(sys.argv[1] if len(sys.argv)>1 else '')); p.wait_for_timeout(5000); p.evaluate("__run(7.5)"); p.wait_for_timeout(2500); p.evaluate("__run(.1)"); p.evaluate("__run(1)"); p.wait_for_timeout(4000); p.evaluate("__run(1)")
print([e for e in p.errs if '404' not in e][:3], p.evaluate("Object.values(GL.sets).filter(s=>s.ok).map(s=>s.name+!!s.h).join()"))
ims=[]
for x,y in((300,300),(1300,300)):
    p.mouse.move(x,y); p.evaluate("__run(.3)"); p.evaluate("__run(1.3)"); p.screenshot(path='hh.jpg',type='jpeg',quality=94); i=Image.open('hh.jpg').convert('RGB').crop((640,640,960,920)).resize((640,560),Image.LANCZOS); ImageDraw.Draw(i).text((8,8),f'{x},{y} look {p.evaluate("(GL.look=0,__v3.S.look)")}',fill='white'); ims.append(i)
S=Image.new('RGB',(640*4,560*2)); [S.paste(i,((k%4)*640,(k//4)*560)) for k,i in enumerate(ims)]; S.save('hd.jpg',quality=90); b.close()
