import assert from 'node:assert/strict';
import {tickStarts,TICK_IMPACT,ROLL_SECONDS} from '../web/timing.mjs';
assert.equal(TICK_IMPACT,ROLL_SECONDS/2);
for (const rolling of [true,false]) {
  const shift=rolling?TICK_IMPACT:0;
  const ticks=tickStarts(20,0,rolling);
  assert.deepEqual(ticks.slice(0,6).map(t=>t.phase),[0,1,0,1,0,1]);
  for(let i=0;i<19;i++)assert.ok(Math.abs(ticks[i].at+TICK_IMPACT-(i+1+shift))<1e-8);
  // Seek during a tick plays its remaining tail; future beats keep their phase.
  const seek=3.15,tails=tickStarts(20,seek,rolling);
  assert.equal(tails[0].at,0);assert.ok(tails[0].offset>0);
  const next=tails.find(t=>t.at>0);
  assert.ok(Math.abs(seek+next.at+TICK_IMPACT-(4+shift))<1e-8);
}
assert.deepEqual(tickStarts(1,0,true),[]);
assert.ok(tickStarts(1,0,false).every(t=>t.at+t.remaining<=1));
assert.deepEqual(tickStarts(10,10,true),[]);
assert.deepEqual(tickStarts(20,0,true,0),[]);
assert.equal(tickStarts(20,0,true,2).length,2);
assert.deepEqual(tickStarts(20,3,true,2),[]);
assert.equal(tickStarts(20,1.1,true,2)[0].phase,0);
assert.equal(tickStarts(20,2.1,true,2)[0].phase,1);
console.log('Tick schedule passed: exact seconds, rolling phase, seek and end trimming.');
