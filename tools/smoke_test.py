"""Run with the project's Python environment; writes a 1-second test export."""
import sys,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import server
assert server.values(86400)==['00','01','00','00','00']
assert server.values(60)==['00','00','00','01','00']
assert server.values(-1)==['00']*5
job='smoke-test'
server.JOBS[job]={'state':'running','progress':0}
server.render(job,server.settings({'scene':'doom','duration':1,'size':720,'values':[0,0,0,1,0]}))
assert server.JOBS[job]['state']=='done',server.JOBS[job]
print('Passed. Output: exports/smoke-test.mp4')
