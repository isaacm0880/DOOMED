"""Build seamless forward/reverse scene loops. Requires Pillow and FFmpeg."""
import math,subprocess
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]

def source_position(frame,count):
 """Cosine easing gives zero speed at both turns and across the loop seam."""
 period=2*(count-1)
 return (count-1)*(1-math.cos(2*math.pi*(frame%period)/period))/2

def build(scene):
 width=height=1080;rate=24
 source=ROOT/'assets'/f'{scene}.mp4'
 decoder=subprocess.Popen(['ffmpeg','-v','error','-i',str(source),'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
 frames=[]
 try:
  while True:
   data=decoder.stdout.read(width*height*3)
   if not data:break
   if len(data)!=width*height*3:raise RuntimeError('Incomplete source frame')
   frames.append(Image.frombytes('RGB',(width,height),data))
 finally:
  decoder.stdout.close();code=decoder.wait()
 if code:raise RuntimeError('Source decode failed')
 if len(frames)<2:raise ValueError('At least two frames required')
 period=2*(len(frames)-1)
 out=ROOT/'assets'/f'{scene}-loop.mp4'
 encoder=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{width}x{height}','-r',str(rate),'-i','-','-an','-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(out)],stdin=subprocess.PIPE)
 try:
  for frame in range(period):
   pos=source_position(frame,len(frames));lo=int(pos);hi=min(lo+1,len(frames)-1)
   encoder.stdin.write(Image.blend(frames[lo],frames[hi],pos-lo).tobytes())
 finally:encoder.stdin.close()
 if encoder.wait():raise RuntimeError('Loop encode failed')
 print(f'{scene}: {len(frames)} source frames → {period} loop frames ({period/rate:.3f}s)',flush=True)

if __name__=='__main__':
 for scene in ('window','doom'):build(scene)
