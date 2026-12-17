#!/usr/bin/env python3
import io,json,math,subprocess,threading,time,uuid
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from urllib.parse import urlparse,parse_qs
from PIL import Image,ImageDraw,ImageFont,ImageColor
ROOT=Path(__file__).resolve().parent
APP_VERSION="2026-12-17.scene-loop.1"
JOBS={}

def settings(c):
 c=dict(c)
 c['scene']=c.get('scene','window') if c.get('scene','window') in ('window','doom') else 'window'
 c['title']=str(c.get('title','DOOMSDAY IS COMING'))[:100]
 c['labels']=[str(x)[:20] for x in c.get('labels',['MONTHS','DAYS','HOURS','MINUTES','SECONDS'])][:5]
 if len(c['labels'])!=5:raise ValueError('Five labels required')
 c['values']=[max(0,min(999,int(x))) for x in c.get('values',[4,3,15,0,5])]
 if len(c['values'])!=5:raise ValueError('Five timer values required')
 c['enabled']=c.get('enabled',[True]*5)
 if not isinstance(c['enabled'],list) or len(c['enabled'])!=5 or any(type(x) is not bool for x in c['enabled']):raise ValueError('Five column toggles required')
 c['audio']=bool(c.get('audio',True))
 c['volume']=max(0,min(1,float(c.get('volume',.7))))
 c['duration']=max(1,min(300,float(c.get('duration',10))))
 c['size']=int(c.get('size',1080))
 if c['size'] not in (720,1080,2160):raise ValueError('Invalid resolution')
 c['fps']=int(c.get('fps',24))
 if c['fps'] not in (24,30,60):raise ValueError('Invalid frame rate')
 c['y']=max(.1,min(.9,float(c.get('y',.62))))
 c['scale']=max(.4,min(1.5,float(c.get('scale',1))))
 c['color']=ImageColor.getrgb(c.get('color','#ffffff'))
 if c.get('target'):
  from datetime import datetime
  c['total']=max(0,int(datetime.fromisoformat(c['target']).timestamp()-time.time()))
 else:
  m,d,h,mi,s=c['values'];c['total']=(((m*30+d)*24+h)*60+mi)*60+s
 return c

def values(total,enabled=None):
 total=max(0,int(total)); vals=[]
 for unit,visible in zip((2592000,86400,3600,60,1),enabled if enabled is not None else [True]*5):
  if visible:
   v,total=divmod(total,unit);vals.append(f'{v:02}')
  else:vals.append('')
 return vals

def overlay(bg,c,t):
 w=bg.width;s=w/1080*c['scale']; y=int(c['y']*w);color=c['color']
 draw=ImageDraw.Draw(bg)
 def font(n,bold=False):return ImageFont.truetype(str(ROOT/'assets'/('bold.ttf' if bold else 'regular.ttf')),max(8,int(n*s)))
 def centered(txt,x,yy,f):draw.text((x,yy),txt,font=f,fill=color,anchor='mt')
 titlefont=font(42,True)
 while draw.textlength(c['title'],font=titlefont)>w*.9 and titlefont.size>10:titlefont=ImageFont.truetype(str(ROOT/'assets/bold.ttf'),titlefont.size-1)
 centered(c['title'],w/2,y-20*s,titlefont)
 nums=values(c['total']-math.floor(t),c['enabled']);prev=values(c['total']-max(0,math.floor(t)-1),c['enabled'])
 active=[i for i in range(5) if c['enabled'][i]]
 if not active:return bg
 # Keep columns centered; allow large accumulated values to fit each cell.
 s=min(s,w*.9/(len(active)*176))
 f=font(76); numy=int(y+46*s); height=int(84*s)
 while max(draw.textlength(txt,font=f) for i in active for txt in (nums[i],prev[i]))>150*s and f.size>8:
  f=ImageFont.truetype(str(ROOT/'assets/regular.ttf'),f.size-1)
 for col,i in enumerate(active):
  txt=nums[i]
  x=w/2+(col-(len(active)-1)/2)*176*s
  if c.get('rolling',True) and t>=1 and t%1<.24 and prev[i]!=txt:
   p=(t%1)/.24;p=p*p*(3-2*p)
   layer=Image.new('RGBA',(int(175*s),height));ld=ImageDraw.Draw(layer)
   ld.text((layer.width/2,-p*height),prev[i],font=f,fill=color,anchor='mt')
   ld.text((layer.width/2,(1-p)*height),txt,font=f,fill=color,anchor='mt')
   bg.paste(layer,(int(x-layer.width/2),numy),layer)
  else:centered(txt,x,numy,f)
  centered(c['labels'][i],x,y+137*s,font(15,True))
  if col<len(active)-1:centered(':',x+88*s,numy,f)
 return bg

def render(job,c):
 p=None;decoder=None
 try:
  out=ROOT/'exports'/f'{job}.mp4';out.parent.mkdir(exist_ok=True)
  n=int(c['duration']*c['fps']);w=c['size']
  decoder=subprocess.Popen(['ffmpeg','-v','error','-stream_loop','-1','-i',str(ROOT/'assets'/(c['scene']+'-loop.mp4')),'-vf',f'scale={w}:{w},fps={c["fps"]}','-frames:v',str(n),'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
  cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{w}','-r',str(c['fps']),'-i','-']
  if c['audio']:
   source=ROOT/'assets'/'clock-cycle.wav'
   # Tick impact matches the middle of the roll, or the instant digit change.
   delay=1000 if c.get('rolling',True) else 880
   trim=f'atrim=duration={c["total"]},apad' if c['total']>0 else 'volume=0'
   cmd+=['-stream_loop','-1','-i',str(source),'-map','0:v:0','-map','1:a:0','-af',f'{trim},volume={c["volume"]},adelay={delay}:all=1','-c:a','aac','-b:a','192k']
  else:cmd+=['-an']
  cmd+=['-t',str(n/c['fps']),'-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(out)]
  p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
  for i in range(n):
   if JOBS[job].get('cancel'):raise ValueError('Export cancelled')
   raw=decoder.stdout.read(w*w*3)
   if len(raw)!=w*w*3:raise RuntimeError('Background decoder stopped')
   frame=overlay(Image.frombytes('RGB',(w,w),raw),c,i/c['fps'])
   p.stdin.write(frame.tobytes());JOBS[job]['progress']=round((i+1)/n*100,1)
  p.stdin.close()
  if p.wait()!=0:raise RuntimeError('FFmpeg export failed')
  JOBS[job].update(state='done',url='/exports/'+out.name)
 except Exception as e:
  JOBS[job].update(state='error',error=str(e))
 finally:
  if decoder:decoder.terminate();decoder.wait()
  if p and p.poll() is None:p.terminate();p.wait()

class Handler(SimpleHTTPRequestHandler):
 def __init__(self,*a,**kw):super().__init__(*a,directory=str(ROOT),**kw)
 def reply(self,obj,status=200):
  b=json.dumps(obj).encode();self.send_response(status);self.send_header('Content-Type','application/json');self.end_headers();self.wfile.write(b)
 def end_headers(self):
  if self.path=='/' or self.path.startswith(('/web/','/api/')):
   self.send_header('Cache-Control','no-store')
  super().end_headers()
 def do_GET(self):
  u=urlparse(self.path)
  if u.path=='/api/version':return self.reply({'version':APP_VERSION,'capabilities':{'countdownColumns':True,'clockAudio':True,'alternatingClock':True,'seamlessScenes':True}})
  if u.path=='/':self.path='/web/index.html'
  if u.path=='/api/job':return self.reply(JOBS.get(parse_qs(u.query).get('id',[''])[0],{'state':'missing'}))
  return super().do_GET()
 def do_POST(self):
  try:
   data=json.loads(self.rfile.read(min(int(self.headers.get('Content-Length','0')),100000)))
   if self.path=='/api/cancel':
    if data.get('id') in JOBS:JOBS[data['id']]['cancel']=True
    return self.reply({'ok':True})
   c=settings(data)
   if self.path=='/api/preview':
    bg=Image.open(ROOT/'assets'/(c['scene']+'.jpg')).convert('RGB').resize((720,720));b=io.BytesIO();overlay(bg,c,float(data.get('time',0))).save(b,format='JPEG',quality=92)
    self.send_response(200);self.send_header('Content-Type','image/jpeg');self.end_headers();self.wfile.write(b.getvalue());return
   if self.path=='/api/export':
    if any(j['state']=='running' for j in JOBS.values()):return self.reply({'error':'An export is already running'},409)
    job=uuid.uuid4().hex;JOBS[job]={'state':'running','progress':0};threading.Thread(target=render,args=(job,c),daemon=True).start();return self.reply({'id':job})
   self.reply({'error':'Unknown endpoint'},404)
  except Exception as e:self.reply({'error':str(e)},400)

if __name__=='__main__':
 import argparse,shutil
 ap=argparse.ArgumentParser();ap.add_argument('--port',type=int,default=8765);args=ap.parse_args()
 if not shutil.which('ffmpeg'):raise SystemExit('Install FFmpeg first.')
 try:server=ThreadingHTTPServer(('127.0.0.1',args.port),Handler)
 except OSError as error:
  if error.errno==98:raise SystemExit(f'Port {args.port} is already in use. Stop the previous server, or choose another port with --port.')
  raise
 print(f'Open http://127.0.0.1:{args.port} ({APP_VERSION})',flush=True)
 server.serve_forever()
