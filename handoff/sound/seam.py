import numpy as np,subprocess,json
from scipy.signal import welch
M=json.load(open('/root/snd/out/man.json')); SR=48000
for n in('air','rain','crt','roots','insects'):
  for e in('webm','m4a'):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'/home/claude/site4/snd/{n}.{e}','-f','f32le','-ac','2','-ar','48000','-'],capture_output=True).stdout,'<f4').reshape(-1,2); a,b=[round(v*SR) for v in M[n]['loop']]; y=np.concatenate([x[a:b]]*2); s=b-a
    d=np.abs(np.diff(y,axis=0)).max(1); dd=np.abs(np.diff(y,2,axis=0)).max(1); med=np.percentile(dd,99.0); at=dd[s-4:s+3].max()
    rms=lambda q:10*np.log10((q**2).mean()); w=int(.05*SR); v=[rms(y[i:i+w]) for i in range(0,s-w,w)]; hi=lambda q:10*np.log10(np.square(np.diff(q,4,axis=0)).mean()) ; k=int(.002*SR); hv=[hi(y[i:i+k]) for i in range(0,s-k,k)]
    print(f'{n:8}{e:5} seam step {d[s-1]:.4f} (median {np.median(d):.4f}) 2nd diff {at:.4f} vs p99 {med:.4f}; level 50ms across {rms(y[s-w//2:s+w//2]):.1f} (range {min(v):.1f}..{max(v):.1f}); 2ms HF {hi(y[s-k//2:s+k//2]):.1f} (p99 {np.percentile(hv,99):.1f}) decoded {len(x)/SR:.3f}s of {M[n]["s"]}')
