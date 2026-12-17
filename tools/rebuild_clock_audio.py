"""Rebuild original alternating tick/tock; requires NumPy and FFmpeg."""
import subprocess,numpy as np,wave
from pathlib import Path
r=Path(__file__).resolve().parents[1];rate=48000
raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(r/'originals/clock.mp4'),'-vn','-ac','2','-ar',str(rate),'-f','f32le','-'])
x=np.frombuffer(raw,dtype='<f4').reshape(-1,2);out=np.zeros((rate*2,2),dtype=np.float32)
for i,(a,b) in enumerate(((.47,1.10),(1.49,2.12))):
 clip=x[int(a*rate):int(b*rate)].copy();hop=240
 peaks=[np.mean(clip[j:j+hop]**2) for j in range(0,len(clip)-hop,hop)]
 peak=int(np.argmax(peaks))*hop;start=int(.12*rate)-peak
 clip[:240]*=np.linspace(0,1,240)[:,None];clip[-4800:]*=np.linspace(1,0,4800)[:,None]
 out[i*rate+start:i*rate+start+len(clip)]=clip
 print('Recorded beat',i+1,'impact',i+(start+peak)/rate)
with wave.open(str(r/'assets/clock-cycle.wav'),'wb') as f:
 f.setnchannels(2);f.setsampwidth(2);f.setframerate(rate);f.writeframes((np.clip(out,-1,1)*32767).astype('<i2').tobytes())
