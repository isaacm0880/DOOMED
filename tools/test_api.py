"""Check export options through HTTP, encoded pixels/audio and server version."""
import io,json,subprocess,sys,threading,time,urllib.request
from pathlib import Path
from PIL import Image,ImageChops,ImageStat
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import server
http=server.ThreadingHTTPServer(('127.0.0.1',0),server.Handler)
threading.Thread(target=http.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{http.server_port}'
try:
 with urllib.request.urlopen(url+'/api/version') as response:
  info=json.load(response)
  assert info['version']==server.APP_VERSION
  assert info['capabilities']['alternatingClock']
  assert info['capabilities']['seamlessScenes']
  assert response.headers['Cache-Control']=='no-store'
 for audio in (True,False):
  config={'scene':'window','enabled':[False,False,True,True,True],'audio':audio,'duration':2,'size':720,'values':[1,1,1,1,3]}
  request=urllib.request.Request(url+'/api/export',json.dumps(config).encode(),{'Content-Type':'application/json'})
  with urllib.request.urlopen(request) as response:job=json.load(response)['id']
  deadline=time.monotonic()+60
  while time.monotonic()<deadline:
   with urllib.request.urlopen(url+'/api/job?id='+job) as response:result=json.load(response)
   if result['state']!='running':break
   time.sleep(.2)
  assert result['state']=='done',result
  path=server.ROOT/'exports'/f'{job}.mp4'
  info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(path)]))
  assert any(stream['codec_type']=='audio' for stream in info['streams'])==audio
  def frame(path,scale=False):
   args=['ffmpeg','-v','error','-i',str(path)]
   if scale:args+=['-vf','scale=720:720']
   args+=['-frames:v','1','-f','image2pipe','-c:v','png','-']
   return Image.open(io.BytesIO(subprocess.check_output(args))).convert('RGB')
  actual=frame(path);background=frame(server.ROOT/'assets/window-loop.mp4',True)
  expected=server.overlay(background,server.settings(config),0)
  difference=ImageChops.difference(actual,expected).crop((0,410,720,590))
  assert max(ImageStat.Stat(difference).mean)<3,ImageStat.Stat(difference).mean
  # Confirm this pixel comparison would reject an export with all columns on.
  wrong=server.overlay(background.copy(),server.settings({**config,'enabled':[True]*5}),0)
  assert max(ImageStat.Stat(ImageChops.difference(actual,wrong).crop((0,410,720,590))).mean)>3
  print(f'HTTP export passed: hidden columns, audio={audio}',flush=True)
finally:http.shutdown();http.server_close()
