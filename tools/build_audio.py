"""Render every sound and extract stroke paths. Needs vendor/ (see README)."""
import pyopenjtalk,numpy as np,json,re,subprocess,wave
from pyopenjtalk.htsengine import HTSEngine
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent; D=str(ROOT/'vendor')+'/'
eng=HTSEngine((D+'htsvoice-tohoku-f01/tohoku-f01-neutral.htsvoice').encode()); SR=eng.get_sampling_frequency()
base='あいうえおかきくけこさしすせそたちつてとなにぬねのはひふへほまみむめもやゆよらりるれろわをん'
voiced='がぎぐげござじずぜぞだぢづでどばびぶべぼぱぴぷぺぽ'
yo=[c+s for c in 'きしちにひみりぎじびぴ' for s in 'ゃゅょ']
kata=lambda s:''.join(chr(ord(c)+96) if 'ぁ'<=c<='ゖ' else c for c in s)
FIX={'を':'オ','ぢ':'ジ','づ':'ズ'}
def syn(feat,speed):
    eng.set_speed(speed); eng.add_half_tone(0)
    x=eng.synthesize(pyopenjtalk.make_label(feat)); x=np.asarray(x,float)
    a=np.abs(x); th=a.max()*0.012; i=np.where(a>th)[0]; p=int(.03*SR)
    x=x[max(0,i[0]-p):i[-1]+2*p]; f=int(.012*SR); x[:f]*=np.linspace(0,1,f); x[-f:]*=np.linspace(1,0,f)
    fr=x[:len(x)//480*480].reshape(-1,480); r=np.sqrt((fr**2).mean(1)); r=np.sort(r)[-max(5,len(r)//2):].mean()
    x=x*(0.16/r); m=np.abs(x).max(); return x*min(1,.95/m)
items={}; rep=[]
def feat(text,acc=None,pron=None):
    f=pyopenjtalk.run_frontend(text)
    if acc is not None: f[0]['acc']=acc
    return f
for k in list(base+voiced)+yo:
    t=FIX.get(k,kata(k)); f=feat(t); items[k]=syn(f,.62); rep.append((k,pyopenjtalk.g2p(t)))
words=[]
for l in open(ROOT/'src/words.txt'):
    k,j,e=l.strip().split('|')
    if len(k)<2: continue
    if k=='にほん': f=feat('ニホン',2)
    else: f=feat(j)
    items['w:'+k]=syn(f,.85); words.append([k,j if j!=k else '',e])
for k,j in [('きて','来て'),('きって','切手'),('おばさん','おばさん'),('おばあさん','おばあさん')]:
    f=feat(j); print(k,pyopenjtalk.g2p(j),[(x['pron'],x['acc']) for x in f]); items['w:'+k]=syn(f,.85)
gap=np.zeros(int(.25*SR)); out=[gap]; t=len(gap); idx={}
for k,x in items.items(): idx[k]=[round(t/SR,3),round(len(x)/SR,3)]; out+=[x,gap]; t+=len(x)+len(gap)
y=(np.concatenate(out)*32767).astype('<i2')
w=wave.open(D+'a.wav','wb'); w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes(y.tobytes());w.close()
subprocess.run(['ffmpeg','-y','-loglevel','error','-i',D+'a.wav','-ar','44100','-b:a','64k',str(ROOT/'site/sounds.mp3')],check=True)
S={}
for k in base+voiced:
    s=open(D+'kanjivg/kanji/%05x.svg'%ord(k)).read(); S[k]=re.findall(r'<path[^>]* d="([^"]+)"',s)
json.dump(dict(idx=idx,strokes=S,words=words),open(ROOT/'src/data.json','w'),ensure_ascii=False)
print(' '.join(f'{k}={p.replace(" ","")}' for k,p in rep)); print({k:len(v) for k,v in S.items()}); print(t/SR,SR)
import parselmouth
for k in 'あいうえおん':
    a,d=idx[k]; s=parselmouth.Sound(y[int(a*SR):int((a+d)*SR)].astype(float),SR).to_formant_burg(maximum_formant=5500); m=d/2
    print(k,d,[round(s.get_value_at_time(n,m)) for n in(1,2)])
