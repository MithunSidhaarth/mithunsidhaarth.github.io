# python3 ldev.py name [T|F]  : EXR -> packed sqrt webp layers in loaders/a
import sys,os; sys.path.insert(0,'/root/ldr'); from film import *; from PIL import Image
n,T=sys.argv[1],sys.argv[2]; D='/home/claude/loaders/a/'; P=lambda k:f'/root/ldr/F_{k}.exr' if T=='F' else f'/root/ldr/{dict(c0="cor",c1="cor",c2="cor").get(k,k)}_t.exr'
def enc(c,name,q=78,size=None):
    q=92
    if c.ndim==2: c=c[...,None].repeat(3,-1)
    if size: c=cv2.resize(c,size,interpolation=cv2.INTER_AREA)
    e=(np.sqrt(np.clip(c/4.,0,1))*255+np.random.default_rng(1).uniform(-.4,.4,c.shape)).clip(0,255).round().astype(np.uint8); Image.fromarray(e).save(D+name+'.webp',quality=q,method=6); print(name,e.shape[1],e.shape[0],os.path.getsize(D+name+'.webp')//1024,'KB')
m=lambda a:a.mean(-1)
if n in('dr','dc'):
    A=load(P('dr'))[0]; C,zc,_=load(P('dc')); al=[np.asarray(p.channels['ViewLayer.Combined.A'].pixels,'f4') for p in OpenEXR.File(P('dc'),separate_channels=True).parts if 'ViewLayer.Combined.A' in p.channels][0]; H,W=zc.shape; al=al.reshape(H,W)
    enc(np.stack([m(A[f's{k}']) for k in(0,1,2)],-1)*4,'d0'); enc(np.stack([m(A[f's{k}']) for k in(3,4,5)],-1)*4,'d1'); enc(m(A['amb'])*8,'da',74)
    z=np.where(zc>1e4,99,zc); z=np.where(z<=0,99,z); k=max(3,W//60)|1; z=cv2.erode(z,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k))); z=np.where(z>90,20,z)
    enc(np.stack([m(sum(C[f's{k}'] for k in(0,1,2)))*12,m(sum(C[f's{k}'] for k in(3,4,5)))*12,al*4],-1),'dc',82); enc((z/20.)**2*4,'dz',80,(400,250))
if n in('c0','c1','c2'):
    L=load(P(n))[0]; t=lambda i:m(L[f't{i}'])*6; c=m(L['caret'])*4; z=c*0
    S={'c0':[(t(0),t(1),t(2)),(t(3),t(4),t(5)),(t(6),t(7)+t(8),c)],'c1':[(t(2),t(3),t(4)),(t(5),t(6),t(7)+t(8)),(c,)],'c2':[(t(5),t(6),c),(t(7)+t(8),)]}[n]
    for i,s in enumerate(S): enc(np.stack(s if len(s)==3 else s*3,-1),f'{n}{"abc"[i]}',76)
if n=='set': L=load(P('set'))[0]; enc(L['amb']*8,'sa',78); enc(L['scr']*12,'ss',78)
if n=='blk': L=load(P('blk'))[0]; enc(L['amb']*250,'ba',74); enc(L['lit']*40,'bl',76); H,W=L['red'].shape[:2]; enc(m(L['red'])[int(H*.40):int(H*.57),int(W*.44):int(W*.56)]*3,'br',82)
if n=='blc': L=load(P('blc'))[0]; enc(np.stack([m(L['red'])*3,m(L['amb'])*150,m(L['red'])*3],-1),'bc',80)
