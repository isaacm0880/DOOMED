"""Check eased scene turns, encoded loop seams and a full-cycle export."""
import json,subprocess,sys
from pathlib import Path
from PIL import Image,ImageChops,ImageStat
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import server
from tools.build_scene_loops import source_position

def probe(path):
 return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(path)]))
def sample(path,indices,width=1080,height=1080):
 choose='+'.join(f'eq(n,{i})' for i in sorted(indices))
 raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(path),'-vf',f"select='{choose}'",'-fps_mode','passthrough','-pix_fmt','rgb24','-f','rawvideo','-'])
 size=width*height*3
 assert len(raw)==len(indices)*size,(len(raw),len(indices)*size)
 return {i:Image.frombytes('RGB',(width,height),raw[j*size:(j+1)*size]) for j,i in enumerate(sorted(indices))}
def difference(a,b):return max(ImageStat.Stat(ImageChops.difference(a,b)).mean)

for scene in ('window','doom'):
 source=server.ROOT/'assets'/f'{scene}.mp4';path=server.ROOT/'assets'/f'{scene}-loop.mp4'
 n=int(probe(source)['streams'][0]['nb_frames']);count=2*(n-1);turn=n-1
 info=probe(path)
 assert len(info['streams'])==1 and int(info['streams'][0]['nb_frames'])==count
 assert source_position(0,n)==0 and abs(source_position(turn,n)-(n-1))<1e-8
 assert abs(source_position(1,n)-source_position(count-1,n))<1e-8
 assert all(source_position(i,n)<=source_position(i+1,n) for i in range(turn))
 assert all(source_position(i,n)>=source_position(i+1,n) for i in range(turn,count-1))
 images=sample(path,{0,1,turn-1,turn,turn+1,count-1})
 seam=difference(images[0],images[count-1]);reverse=difference(images[turn-1],images[turn+1])
 assert seam<2.5 and reverse<2.5,(scene,seam,reverse)
 print(f'{scene}: encoded seam difference={seam:.3f}/255, reverse symmetry={reverse:.3f}/255',flush=True)

job='smoke-loop-export';server.JOBS[job]={'state':'running','progress':0}
server.render(job,server.settings({'scene':'window','duration':14,'size':720,'audio':True,'values':[0,0,0,0,20]}))
assert server.JOBS[job]['state']=='done',server.JOBS[job]
path=server.ROOT/'exports'/f'{job}.mp4'
images=sample(path,{304,305,306,307},720,720)
seam=difference(images[305],images[306]);adjacent=max(difference(images[304],images[305]),difference(images[306],images[307]))
assert seam<max(2.5,adjacent*2),(seam,adjacent)
assert any(s['codec_type']=='audio' for s in probe(path)['streams'])
print(f'14-second export passed across full loop: seam difference={seam:.3f}/255',flush=True)
