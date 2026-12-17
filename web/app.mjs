import {tickStarts, ROLL_SECONDS} from './timing.mjs?v=2026-12-17.scene-loop.1';
const $ = id => document.getElementById(id);
const names = ['MONTHS','DAYS','HOURS','MINUTES','SECONDS'];
let scene='window', t=0, playing=false, job=null, targetKey=null, targetTotal=0;
let context=null, gain=null, tickBuffer=null, audioPromise=null;
let epoch=0, origin=0, sources=[], playVersion=0;
const APP_VERSION='2026-12-17.scene-loop.1';
let serverReady=false;
$('export').disabled=true;
async function checkServer() {
  $('export').disabled=true;
  try {
    const response=await fetch('/api/version',{cache:'no-store'});
    if(!response.ok)throw Error(`Version check at ${location.origin}/api/version returned HTTP ${response.status}. Check that this is the updated project and the same port printed by start.sh.`);
    const info=await response.json();
    const features=info.capabilities;
    if(!features?.countdownColumns||!features?.clockAudio||!features?.alternatingClock||!features?.seamlessScenes)
      throw Error(`This page needs the seamless-scene update, but ${location.origin} reports server ${info.version||'unknown'}. Update and restart the project serving this URL, then reload.`);
    serverReady=true;$('export').disabled=false;$('retryserver').classList.add('hidden');
    if($('status').dataset.connectionError){$('status').textContent='';delete $('status').dataset.connectionError;}
    return true;
  } catch(error) {
    serverReady=false;$('status').dataset.connectionError='true';
    $('status').textContent=error.message==='Failed to fetch'?`Cannot contact ${location.origin}. Check the server is running, then retry.`:error.message;
    $('retryserver').classList.remove('hidden');return false;
  }
}
let serverCheck=checkServer();
$('retryserver').onclick=()=>serverCheck=checkServer();

names.forEach((name,i) => {
  $('columns').insertAdjacentHTML('beforeend',`<label class="check"><input id="e${i}" type="checkbox" checked>${name.toLowerCase()}</label>`);
  $('values').insertAdjacentHTML('beforeend',`<div><label for="v${i}">${name}</label><input id="v${i}" type="number" min="0" max="999" value="${[4,3,15,0,5][i]}"></div>`);
  $('labels').insertAdjacentHTML('beforeend',`<label for="l${i}">${name.toLowerCase()} label</label><input id="l${i}" value="${name}" maxlength="20">`);
});
const video=document.createElement('video');
video.src='/assets/window-loop.mp4';video.loop=true;video.muted=true;video.playsInline=true;video.preload='auto';
const image=new Image();image.src='/assets/window.jpg';
const ctx=$('canvas').getContext('2d');
const fonts=Promise.all([
  new FontFace('Clock','url(/assets/regular.ttf)').load(),
  new FontFace('ClockBold','url(/assets/bold.ttf)').load()
]).then(fonts=>fonts.forEach(font=>document.fonts.add(font)));

function config() {
  return {scene,enabled:names.map((_,i)=>$('e'+i).checked),audio:$('audio').checked,
    volume:+$('volume').value,title:$('title').value,values:names.map((_,i)=>+$('v'+i).value),
    labels:names.map((_,i)=>$('l'+i).value),
    target:$('mode').value==='target'&&$('target').value?new Date($('target').value).toISOString():null,
    duration:+$('duration').value,size:+$('size').value,fps:+$('fps').value,
    color:$('color').value,scale:+$('scale').value,y:+$('y').value,rolling:$('rolling').checked};
}
function total(c) {
  if(c.target) {
    if(targetKey!==c.target) {targetKey=c.target;targetTotal=Math.max(0,Math.floor((new Date(c.target)-Date.now())/1000));}
    return targetTotal;
  }
  const [m,d,h,mi,s]=c.values;return (((m*30+d)*24+h)*60+mi)*60+s;
}
function digits(n,enabled) {
  n=Math.max(0,Math.floor(n));
  return [2592000,86400,3600,60,1].map((unit,i)=>{
    if(!enabled[i])return '';const value=Math.floor(n/unit);n%=unit;return String(value).padStart(2,'0');
  });
}
function text(value,x,y,size,bold=false) {ctx.font=`${size}px ${bold?'ClockBold':'Clock'}`;ctx.fillText(value,x,y);}
function draw() {
  const c=config(),active=c.enabled.map((on,i)=>on?i:-1).filter(i=>i>=0);
  let s=c.scale;const y=c.y*1080;
  ctx.clearRect(0,0,1080,1080);
  if(video.readyState>=2)ctx.drawImage(video,0,0,1080,1080);
  else if(image.complete&&image.naturalWidth)ctx.drawImage(image,0,0,1080,1080);
  ctx.fillStyle=c.color;ctx.textAlign='center';ctx.textBaseline='top';
  let fs=42*s;ctx.font=`${fs}px ClockBold`;
  while(ctx.measureText(c.title).width>972&&fs>10){fs--;ctx.font=`${fs}px ClockBold`;}
  ctx.fillText(c.title,540,y-20*s);
  const n=total(c),a=digits(n-Math.floor(t),c.enabled),b=digits(n-Math.max(0,Math.floor(t)-1),c.enabled);
  s=Math.min(s,972/(Math.max(1,active.length)*176));let nf=76*s;ctx.font=`${nf}px Clock`;
  while(active.some(i=>Math.max(ctx.measureText(a[i]).width,ctx.measureText(b[i]).width)>150*s)&&nf>8){nf--;ctx.font=`${nf}px Clock`;}
  active.forEach((i,col)=>{
    const x=540+(col-(active.length-1)/2)*176*s,ny=y+46*s,h=84*s;
    if(c.rolling&&t>=1&&t%1<ROLL_SECONDS&&a[i]!==b[i]) {
      let p=(t%1)/ROLL_SECONDS;p=p*p*(3-2*p);
      ctx.save();ctx.beginPath();ctx.rect(x-87.5*s,ny,175*s,h);ctx.clip();
      text(b[i],x,ny-p*h,nf);text(a[i],x,ny+(1-p)*h,nf);ctx.restore();
    } else text(a[i],x,ny,nf);
    text(c.labels[i],x,y+137*s,15*s,true);
    if(col<active.length-1)text(':',x+88*s,ny,nf);
  });
  $('time').textContent=t.toFixed(2)+'s';$('scrub').value=t;
}
function clearTicks() {
  for(const node of sources){try{node.stop();}catch{}node.disconnect();}
  sources=[];
}
async function prepareAudio() {
  if(!context) {
    context=new AudioContext();gain=context.createGain();gain.connect(context.destination);
  }
  await context.resume();
  if(!audioPromise)audioPromise=fetch('/assets/clock-cycle.wav').then(r=>{
    if(!r.ok)throw Error('Could not load clock ticking');return r.arrayBuffer();
  }).then(data=>context.decodeAudioData(data)).then(buffer=>tickBuffer=buffer).catch(error=>{audioPromise=null;throw error;});
  await audioPromise;
}
function currentTime() {return playing?origin+context.currentTime-epoch:t;}
function scheduleTicks() {
  clearTicks();
  if(!playing||!tickBuffer||!$('audio').checked)return;
  const position=currentTime(),now=context.currentTime,c=config();
  gain.gain.setValueAtTime(c.volume,now);
  for(const tick of tickStarts(c.duration,position,c.rolling,total(c))) {
    const source=context.createBufferSource();source.buffer=tickBuffer;source.connect(gain);
    source.start(now+tick.at,tick.phase+tick.offset,Math.min(1-tick.offset,tick.remaining));
    sources.push(source);
  }
}
function seekVideo() {
  if(Number.isFinite(video.duration)&&video.duration>0)video.currentTime=t%video.duration;
}
function setPosition(position) {
  t=position;
  if(playing){origin=t;epoch=context.currentTime;}
  seekVideo();scheduleTicks();
}
function pause() {
  playVersion++;
  if(playing)t=currentTime();
  playing=false;video.pause();clearTicks();$('play').textContent='▶';
}
async function play() {
  const version=++playVersion;
  try {
    await prepareAudio();
    if(version!==playVersion)return;
    if(t>=+$('duration').value)t=0;
    seekVideo();await video.play();
    if(version!==playVersion){video.pause();return;}
    // Rendering reads the same AudioContext clock used for scheduled ticks.
    origin=t;epoch=context.currentTime;playing=true;$('play').textContent='Ⅱ';scheduleTicks();
  } catch(error) {
    if(version!==playVersion)return;
    pause();$('status').textContent=error.message;
  }
}
function loop() {
  if(playing) {
    t=currentTime();
    if(t>=+$('duration').value){pause();t=+$('duration').value;seekVideo();}
    if(video.readyState>=2&&video.duration>0) {
      const wanted=t%video.duration;
      if(Math.abs(video.currentTime-wanted)>.15)video.currentTime=wanted;
    }
  }
  draw();requestAnimationFrame(loop);
}
fonts.then(()=>requestAnimationFrame(loop));
$('play').onclick=()=>playing?pause():play();
$('scrub').oninput=()=>setPosition(+$('scrub').value);
document.querySelectorAll('[data-scene]').forEach(button=>button.onclick=()=>{
  const resume=playing;pause();scene=button.dataset.scene;
  document.querySelectorAll('[data-scene]').forEach(b=>b.classList.toggle('active',b===button));
  video.src='/assets/'+scene+'-loop.mp4';image.src='/assets/'+scene+'.jpg';t=0;
  if(resume)play();
});
$('mode').onchange=()=>{
  $('manual').classList.toggle('hidden',$('mode').value==='target');
  $('targetwrap').classList.toggle('hidden',$('mode').value!=='target');
  scheduleTicks();
};
$('duration').oninput=()=>{$('scrub').max=$('duration').value;if(playing)scheduleTicks();};
$('rolling').onchange=scheduleTicks;
names.forEach((_,i)=>$('v'+i).oninput=scheduleTicks);
$('target').oninput=scheduleTicks;
$('audio').onchange=scheduleTicks;
$('volume').oninput=()=>{if(gain)gain.gain.setValueAtTime(+$('volume').value,context.currentTime);};
async function post(path,data) {
  const response=await fetch(path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)});
  const result=await response.json();if(!response.ok)throw Error(result.error||'Request failed');return result;
}
$('export').onclick=async()=>{
  if(!await checkServer())return;
  try {
    if($('mode').value==='target'&&!$('target').value)throw Error('Choose a target date first.');
    pause();targetKey=null;setPosition(0);
    $('export').disabled=true;$('status').textContent='Starting export…';
    const result=await post('/api/export',config());job=result.id;
    $('progress').classList.remove('hidden');$('cancel').classList.remove('hidden');poll();
  } catch(error){$('status').textContent=error.message;$('export').disabled=false;}
};
async function poll() {
  try {
    const result=await(await fetch('/api/job?id='+job)).json();$('progress').value=result.progress||0;
    if(result.state==='running'){$('status').textContent=`Rendering ${result.progress}%`;setTimeout(poll,800);}
    else {
      $('export').disabled=false;$('cancel').classList.add('hidden');$('status').replaceChildren();
      if(result.state==='done'){
        const link=document.createElement('a');link.href=result.url;link.download='doomsday-countdown.mp4';link.textContent='Download MP4 ↗';$('status').append(link);
      } else $('status').textContent=result.error||'Export unavailable';
    }
  } catch{$('status').textContent='Connection lost. Reload to reconnect.';$('export').disabled=false;}
}
$('cancel').onclick=()=>post('/api/cancel',{id:job});
$('save').onclick=()=>{
  const blob=new Blob([JSON.stringify(config(),null,2)],{type:'application/json'}),url=URL.createObjectURL(blob),link=document.createElement('a');
  link.href=url;link.download='countdown-preset.json';link.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
};
$('load').onclick=()=>$('presetfile').click();
$('presetfile').onchange=async()=>{
  try {
    pause();const c=JSON.parse(await $('presetfile').files[0].text());
    for(const key of ['title','duration','size','fps','color','scale','y','volume'])if(c[key]!=null)$(key).value=c[key];
    (c.values||[]).slice(0,5).forEach((value,i)=>$('v'+i).value=value);
    (c.labels||[]).slice(0,5).forEach((value,i)=>$('l'+i).value=value);
    $('rolling').checked=c.rolling!==false;names.forEach((_,i)=>$('e'+i).checked=c.enabled?.[i]!==false);
    $('audio').checked=c.audio!==false;
    if(c.target){const date=new Date(c.target);$('target').value=new Date(date-date.getTimezoneOffset()*60000).toISOString().slice(0,16);$('mode').value='target';}
    else $('mode').value='manual';
    $('mode').onchange();$('duration').oninput();
    document.querySelector(`[data-scene="${c.scene==='doom'?'doom':'window'}"]`).click();
  } catch{$('status').textContent='Could not load this preset.';}
};
