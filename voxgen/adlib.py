import numpy as np,soundfile as sf,subprocess
from kokoro_onnx import Kokoro
K=Kokoro('/tmp/kmodel/kokoro-v1.0.onnx','/tmp/kmodel/voices-v1.0.bin')
L=[('a0','Yeah!','am_michael'),('a1',"Let's go!",'am_michael'),('a2','Uh huh!','am_michael'),('a3','Snow day!','am_michael'),('a4','Boop!','am_michael'),('a5','Oh yeah!','am_michael'),('a6','Ice ice!','am_michael'),('a7','No school!','am_michael')]
for n,t,v in L:
  a,sr=K.create(t,voice=v,speed=1.15,lang='en-us');a=np.asarray(a,np.float32);nz=np.where(np.abs(a)>0.01)[0];a=a[max(0,nz[0]-100):nz[-1]+600];a=a/np.abs(a).max()*.85
  sf.write('/tmp/a.wav',a,sr);subprocess.run(['ffmpeg','-y','-loglevel','error','-i','/tmp/a.wav','-af','highpass=f=120','-ac','1','-b:a','48k',f'/home/claude/snowday/vox/{n}.mp3'],check=True)
print('ok')
