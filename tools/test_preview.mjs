// Exercise the real preview handlers with a deterministic audio clock.
import assert from 'node:assert/strict';
const elements={},drawn=[],created=[];let frame;
const drawing=new Proxy({measureText:s=>({width:String(s).length*30}),fillText:(...args)=>drawn.push(args)},{get:(obj,key)=>key in obj?obj[key]:(()=>{})});
function element(id){return elements[id]??={dataset:{},value:({title:'COUNTDOWN',mode:'manual',duration:20,size:1080,fps:24,color:'#ffffff',scale:1,y:.62,volume:.7,scrub:0})[id]??'',checked:['audio','rolling'].includes(id),classList:{add(){},remove(){},toggle(){}},getContext:()=>drawing,insertAdjacentHTML(pos,html){for(const match of html.matchAll(/<input\b([^>]*)>/g)){const id=match[1].match(/id="([^"]+)"/)?.[1];if(id){const e=element(id);e.value=match[1].match(/value="([^"]*)"/)?.[1]??'';e.checked=/\bchecked\b/.test(match[1]);}}},replaceChildren(){},append(){},click(){}};}
class Media{constructor(){this.readyState=2;this.duration=6.4167;this.currentTime=0;}async play(){}pause(){}}
class Clock{constructor(){this.currentTime=0;Clock.instance=this;}async resume(){}createGain(){return {connect(){},gain:{setValueAtTime(){}}};}async decodeAudioData(){return {duration:2};}createBufferSource(){const node={connect(){},disconnect(){},stop(){this.stopped=true;},start(...args){this.args=args;}};created.push(node);return node;}}
globalThis.location={origin:'http://127.0.0.1:8766'};
globalThis.document={getElementById:element,querySelectorAll:()=>[],createElement:()=>new Media(),fonts:{add(){}}};
globalThis.Image=class{constructor(){this.complete=true;this.naturalWidth=1080;}};
globalThis.FontFace=class{async load(){return this;}};
globalThis.AudioContext=Clock;globalThis.requestAnimationFrame=callback=>frame=callback;
globalThis.fetch=async()=>({ok:true,async json(){return {version:'2026-12-17.scene-loop.1',capabilities:{countdownColumns:true,clockAudio:true,alternatingClock:true,seamlessScenes:true}};},async arrayBuffer(){return new ArrayBuffer(1);}});
await import('../web/app.mjs');await Promise.resolve();
await element('play').onclick();assert.equal(created.length,19);
assert.equal(created[0].args[0],1);assert.equal(created[1].args[0],2);
assert.equal(created[0].args[1],0);assert.equal(created[1].args[1],1);
Clock.instance.currentTime=1.12;drawn.length=0;frame();assert.equal(element('time').textContent,'1.12s');
// Freezing the audio clock freezes the visual timeline as well.
frame();assert.equal(element('time').textContent,'1.12s');
await element('play').onclick();assert(created.every(node=>node.stopped));
Clock.instance.currentTime=50;frame();assert.equal(element('time').textContent,'1.12s');
await element('play').onclick();Clock.instance.currentTime=51;frame();assert.equal(element('time').textContent,'2.12s');
element('scrub').value=4.2;element('scrub').oninput();frame();assert.equal(element('time').textContent,'4.20s');
const current=created.filter(n=>!n.stopped);assert.equal(current[0].args[0],51);assert.ok(Math.abs(current[0].args[1]-1.2)<1e-8);
// Muting removes scheduled ticks; unmuting preserves the current phase.
element('audio').checked=false;element('audio').onchange();assert(created.every(n=>n.stopped));
element('audio').checked=true;element('audio').onchange();assert.ok(created.some(n=>!n.stopped));
Clock.instance.currentTime=100;frame();
assert.equal(element('time').textContent,'20.00s');assert.equal(element('play').textContent,'▶');
assert(created.every(n=>n.stopped));
await element('play').onclick();frame();assert.equal(element('time').textContent,'0.00s');
// A zero countdown must not schedule either sound.
for(let i=0;i<5;i++)element('v'+i).value=0;
element('v4').oninput();assert(created.every(n=>n.stopped));
await element('play').onclick();
assert.equal(element('export').disabled,false);
globalThis.fetch=async()=>({ok:false});
await import('../web/app.mjs?stale-server');await Promise.resolve();await Promise.resolve();
assert.equal(element('export').disabled,true);
assert.match(element('status').textContent,/Version check/);
await element('export').onclick();assert.equal(element('export').disabled,true);
globalThis.fetch=async()=>({ok:true,async json(){return {version:'newer-compatible-version',capabilities:{countdownColumns:true,clockAudio:true,alternatingClock:true,seamlessScenes:true}};}});
await element('retryserver').onclick();assert.equal(element('export').disabled,false);
console.log('Preview passed: shared clock, pause/resume, seek, mute and phase recovery.');
