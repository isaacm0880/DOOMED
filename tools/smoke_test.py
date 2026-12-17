"""Verify countdown arithmetic, hidden columns and real audio/silent exports."""
import json,subprocess,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import server
assert server.values(86400)==['00','01','00','00','00']
assert server.values(60)==['00','00','00','01','00']
assert server.values(-1)==['00']*5
assert server.values(31*86400,[False,True,True,True,True])==['','31','00','00','00']
assert server.values(90061,[False,False,True,True,True])==['','','25','01','01']
assert server.values(61,[False,False,False,False,True])==['','','','','61']
for flags in ([False]*5,[True,False,True,False,True],[False,False,False,False,True]):
 c=server.settings({'enabled':flags})
 server.overlay(server.Image.new('RGB',(720,720)),c,1.12)
for scene,audio,duration in [('window',True,7),('doom',True,4),('window',False,1)]:
 job=f'smoke-{scene}-{audio}'
 server.JOBS[job]={'state':'running','progress':0}
 server.render(job,server.settings({'scene':scene,'duration':duration,'size':720,'audio':audio,'volume':.5,'enabled':[False,False,True,True,True],'values':[0,0,0,1,0]}))
 assert server.JOBS[job]['state']=='done',server.JOBS[job]
 path=server.ROOT/'exports'/f'{job}.mp4'
 info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(path)]))
 tracks=[s for s in info['streams'] if s['codec_type']=='audio']
 assert bool(tracks)==audio,info
 assert abs(float(info['format']['duration'])-duration)<.15,info
 if audio:assert tracks[0]['codec_name']=='aac'
 print(f'Passed {scene}: audio={audio}, duration={duration}s',flush=True)
print('All checks passed. Test videos are in exports/.')
