"""monta.py <id> <toma.wav> a-b a-b …: corta la mejor toma de cada frase (segundos aproximados), aprieta pausas, mejora la voz y deja voz/<id>-frases/.
Une dos pedazos de una frase con «a-b+c-d»."""
import sys,subprocess,numpy as np,soundfile as sf
from pathlib import Path
R=Path(__file__).resolve().parent.parent; Q=R/'voz'; sr=48000; ident,toma,*S=sys.argv[1:]; x,_=sf.read(toma); h=480; niv=lambda y:20*np.log10(np.sqrt((y[:len(y)//h*h].reshape(-1,h)**2).mean(1))+1e-7); L=niv(x)
def aprieta(y,mx=.3):
    q=niv(y)<-40; o=[]; i=k=0; n=len(q); y=y.copy(); f=240
    while i<n:
        j=i
        while j<n and q[j]: j+=1
        if j-i>mx*100 and i>0 and j<n: c=int((i+mx*50)*h); d=int((j-mx*50)*h); a=y[k:c].copy(); a[-f:]*=np.linspace(1,0,f); o.append(a); k=d; y[d:d+f]*=np.linspace(0,1,f)
        i=max(j,i+1)
    return np.concatenate(o+[y[k:]])
P=[]; pos=[]; t=0
for n,s in enumerate(S):                                   # «a-b+c-d» une dos pedazos de la misma frase
    Y=[]; tp=0
    for z in s.split('+'):
        a,b=map(float,z.split('-')); q=np.where(L[int(a*100):int(b*100)]>-40)[0]; i=max(0,a+q[0]/100-.06); k=a+q[-1]/100+.14; y=x[int(i*sr):int(k*sr)].copy(); tp+=int((abs(y)>.985).sum()); f=480; y[:f]*=np.linspace(0,1,f); y[-4*f:]*=np.linspace(1,0,4*f); Y+=[y,np.zeros(int(.06*sr))]
    y=aprieta(np.concatenate(Y[:-1])); print(n+1,s,'dur',round(len(y)/sr,2),'topes',tp); pos.append((t,len(y))); P+=[y,np.zeros(int(.22*sr))]; t+=len(y)+int(.22*sr)
w=Q/'trabajo'; w.mkdir(parents=True,exist_ok=True); sf.write(w/f'{ident}-antes.wav',np.concatenate(P),sr,subtype='FLOAT'); subprocess.run([sys.executable,str(R/'herramientas/voz-real.py'),str(w/f'{ident}-antes.wav'),str(w/f'{ident}-despues.wav')],check=True); y,_=sf.read(w/f'{ident}-despues.wav'); D=Q/f'{ident}-frases'; D.mkdir(parents=True,exist_ok=True)
for n,(a,l) in enumerate(pos): sf.write(D/f'{ident}-{n+1:02d}.wav',y[a:a+l+int(.05*sr)],sr)
