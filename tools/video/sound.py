import numpy as np
from scipy.signal import butter,sosfilt
from scipy.io import wavfile
sr=44100;T=28.5;N=int(sr*T);rng=np.random.default_rng(3);mix=np.zeros(N+sr*2)
def add(x,t,g=1):
    i=int(t*sr);n=min(len(x),len(mix)-i)
    if n>0:mix[i:i+n]+=x[:n]*g
tt=lambda d:np.arange(int(sr*d))/sr
flt=lambda x,f,k:sosfilt(butter(2,f,k,fs=sr,output='sos'),x)
def kick():t=tt(.32);return np.sin(2*np.pi*(48*t+28*(1-np.exp(-t*32))/6))*np.exp(-t*11)
def hat(d=.05):t=tt(.12);return flt(rng.normal(size=len(t)),7500,'high')*np.exp(-t/d*1.6)
def clap():t=tt(.25);return flt(rng.normal(size=len(t)),[900,4200],'band')*np.exp(-t*20)
def pluck(f,d=.5):t=tt(d);return sum(np.sin(2*np.pi*f*k*t)/k**1.6*np.exp(-t*(5+3*k)) for k in range(1,7))
def bass(f,d=.24):t=tt(d);return np.tanh(1.6*np.sin(2*np.pi*f*t)+.5*np.sin(4*np.pi*f*t))*np.minimum(1,(d-t)*30)*np.minimum(1,t*200)
def whoosh(d=.8):
    t=tt(d);x=rng.normal(size=len(t));lo=flt(x,[300,1200],'band');hi=flt(x,[1800,6000],'band');p=t/d;return (lo*(1-p)+hi*p)*np.sin(np.pi*p)**2
def click():t=tt(.05);return flt(rng.normal(size=len(t)),2500,'high')*np.exp(-t*160)+.6*np.sin(2*np.pi*1700*t)*np.exp(-t*120)
K,H,Cl=kick(),hat(),clap()
hz=lambda m:440*2**((m-69)/12)
ch=[(45,[57,60,64,67]),(41,[57,60,65,69]),(48,[55,60,64,67]),(43,[55,59,62,67])]
b=.5
for i in range(int(25.5/b)):
    t=i*b
    if t<2: 
        add(K,t,.75);continue
    add(K,t,.8);add(H,t+b/2,.10)
    if i%2:add(Cl,t,.17)
    if t>=6:add(H,t+b/4,.045);add(H,t+3*b/4,.045)
    root,c=ch[int(t//2)%4]
    for j,(o,l) in enumerate([(0,.2),(.25,.12)]):add(bass(hz(root-12+(12 if (i+j)%4==3 else 0)),l+.02),t+o,.2)
    for j,o in enumerate([0,.125,.375] if i%2 else [0,.25]):add(pluck(hz(c[(i*2+j)%4]+12),.45),t+o,.075)
for m in(57,60,64,69,72):add(pluck(hz(m),2.6)*1.0,25.5,.13)
add(K,25.5,1);add(bass(hz(33),1.2),25.5,.2)
for m,t in((76,26),(79,26.25),(84,26.5)):add(pluck(hz(m),1.4),t,.11)
for t in(.0,2.0,4.1,6.0,8.3,11.75,12.5,15.95,16.7,17.3,19.2,20.8,25.0):add(whoosh(),t,.16)
add(whoosh(.9),22.65,.3)
for i in range(22):add(click(),2.45+i*.9/22,.07)
for i in range(29):add(pluck(hz(60+[0,2,4,7,9][i%5]+12*(i//10)),.18),8.9+i*.022,.035)

for q in(11.7,15.9,22.5):add(click(),q+.02,.5);add(click(),q+.1,.3)
x=mix[:N];x=x/np.abs(x).max()*.0+np.tanh(x*1.25);x*=.86/np.abs(x).max();f=int(.7*sr);x[-f:]*=np.linspace(1,0,f)
wavfile.write(__import__('pathlib').Path(__file__).resolve().parent.parent/'out/a.wav',sr,(np.stack([x,np.roll(x,190)*.96+x*.04],1)*32767).astype(np.int16))
