import cv2,numpy as np,subprocess,os
from pathlib import Path
base=Path(__file__).resolve().parents[1]
root=str(base/'assets')
for name,src in [('window','clock.mp4'),('doom','clock-2.mp4')]:
 cap=cv2.VideoCapture(str(base/'originals'/src))
 frames=[]
 while True:
  ok,f=cap.read()
  if not ok:break
  frames.append(cv2.resize(f,(1080,1080)))
 mask=np.zeros((1080,1080),np.uint8)
 for f in frames:
  bright=(np.min(f,axis=2)>185) & ((np.max(f,axis=2).astype(int)-np.min(f,axis=2))<28)
  allowed=np.zeros_like(mask);allowed[648:695,232:838]=255;allowed[710:797,120:949]=255;allowed[801:829,135:935]=255
  mask |= (bright*allowed).astype(np.uint8)
  labelbright=(np.min(f,axis=2)>110) & ((np.max(f,axis=2).astype(int)-np.min(f,axis=2))<65)
  mask[800:831,135:935] |= (labelbright[800:831,135:935]*255).astype(np.uint8)
 mask=cv2.dilate(mask,np.ones((7,7),np.uint8))
 cv2.imwrite(root+'/'+name+'-mask.png',mask)
 out=cv2.VideoWriter(root+'/'+name+'-tmp.mp4',cv2.VideoWriter_fourcc(*'mp4v'),24,(1080,1080))
 for i,f in enumerate(frames):
  clean=cv2.inpaint(f,mask,5,cv2.INPAINT_TELEA)
  if i==0:cv2.imwrite(root+'/'+name+'.jpg',clean)
  out.write(clean)
 out.release()
 subprocess.run(['ffmpeg','-v','error','-y','-i',root+'/'+name+'-tmp.mp4','-c:v','libx264','-crf','18','-pix_fmt','yuv420p',root+'/'+name+'.mp4'],check=True)
 os.remove(root+'/'+name+'-tmp.mp4')
 print(name,len(frames),flush=True)
