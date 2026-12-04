import json,subprocess,os,sys,numpy as np,soundfile as sf,parselmouth
from parselmouth.praat import call
from kokoro_onnx import Kokoro
K=Kokoro('/tmp/kmodel/kokoro-v1.0.onnx','/tmp/kmodel/voices-v1.0.bin')
VOICE=sys.argv[1] if len(sys.argv)>1 else 'am_michael'
OUT='/home/claude/snowday/vox';os.makedirs(OUT,exist_ok=True)
SONGS=json.load(open('songs.json'))
mtof=lambda m:440*2**((m-69)/12)
def tts(text,speed=1.0):
  a,sr=K.create(text,voice=VOICE,speed=speed,lang='en-us');a=np.asarray(a,dtype=np.float32)
  # trim silence
  nz=np.where(np.abs(a)>0.01)[0]
  if len(nz):a=a[max(0,nz[0]-200):nz[-1]+800]
  return a,sr
def stretch(a,sr,target):
  d=len(a)/sr
  if d<=target:return a
  r=min(1.7,d/target);sf.write('/tmp/i.wav',a,sr)
  subprocess.run(['ffmpeg','-y','-loglevel','error','-i','/tmp/i.wav','-filter:a',f'atempo={r:.4f}','/tmp/o.wav'],check=True)
  b,_=sf.read('/tmp/o.wav',dtype='float32');return b
def tune(a,sr,notes,dur):
  """autotune: hold each beat on a note (midi list, one per beat)"""
  snd=parselmouth.Sound(a.astype(np.float64),sr)
  man=call(snd,'To Manipulation',0.01,60,400)
  pt=call('Create PitchTier','p',0,snd.duration)
  n=len(notes);T=snd.duration
  for i,m in enumerate(notes):
    t0=T*i/n;t1=T*(i+1)/n;f=mtof(m)
    call(pt,'Add point',t0+0.02,f);call(pt,'Add point',t1-0.02,f*1.004)
  call([pt,man],'Replace pitch tier')
  out=call(man,'Get resynthesis (overlap-add)')
  return np.array(out.values[0],dtype=np.float32)
def lower(a,sr,semi):
  snd=parselmouth.Sound(a.astype(np.float64),sr);man=call(snd,'To Manipulation',0.01,60,400)
  pt=call(man,'Extract pitch tier');call(pt,'Multiply frequencies',0,snd.duration,2**(semi/12))
  call([pt,man],'Replace pitch tier');return np.array(call(man,'Get resynthesis (overlap-add)').values[0],dtype=np.float32)
def save(a,sr,name):
  a=a/ max(1e-6,np.abs(a).max())*0.89
  sf.write('/tmp/s.wav',a,sr)
  subprocess.run(['ffmpeg','-y','-loglevel','error','-i','/tmp/s.wav','-af','acompressor=threshold=-18dB:ratio=3:attack=5:release=80,highpass=f=90','-ac','1','-b:a','48k',f'{OUT}/{name}.mp3'],check=True)
for key,sg in SONGS.items():
  bar=240/sg['bpm'];prog=sg['prog'];root=sg['root']
  a,sr=tts(sg['intro'],1.05);save(stretch(a,sr,bar*.92),sr,f'{key}_i')
  for i,l in enumerate(sg['verse']):
    a,sr=tts(l,1.15);save(stretch(a,sr,bar*.9),sr,f'{key}_v{i}')
  cAt=1+len(sg['verse'])
  for i,l in enumerate(sg.get('chorus',[])):
    a,sr=tts(l,1.0);a=stretch(a,sr,bar*.95)
    ch=prog[(cAt+i)%len(prog)];base=root+ch+12
    while base>58:base-=12
    while base<50:base+=12
    pat=[[0,4,7,4],[7,4,2,0]][i%2] if not sg.get('minor') else [[0,3,7,3],[7,3,2,0]][i%2]
    beats=max(2,round(len(a)/sr/(bar/4)));notes=[base+pat[j%4] for j in range(beats)]
    save(tune(a,sr,notes,bar),sr,f'{key}_c{i}')
  if sg.get('drip'):
    for j,d in enumerate(sg['drip']):
      a,sr=tts(d,0.85);save(lower(a,sr,-3),sr,f'{key}_d{j}')
  print(key,'done')
