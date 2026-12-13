// Standalone HTML validation through headless Edge CDP. No third-party packages.
// Start Edge with --headless=new --remote-debugging-port=9271 before running.
import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
import {pathToFileURL} from 'node:url';
const out=path.resolve('tmp/steam-validation');fs.mkdirSync(out,{recursive:true});
const html=fs.readFileSync('蒸制试玩.html','utf8');
assert(!/<(?:script|link|img|audio|video)\b[^>]*(?:src|href)\s*=/i.test(html),'single file has no resource dependencies');
for(const m of html.matchAll(/<script[^>]*>([\s\S]*?)<\/script>/g))new Function(m[1]);
const tabs=await(await fetch('http://127.0.0.1:9271/json/list')).json(),socket=new WebSocket(tabs.find(t=>t.type==='page').webSocketDebuggerUrl);
await new Promise((r,j)=>{socket.addEventListener('open',r,{once:true});socket.addEventListener('error',j,{once:true})});
let seq=0;const pending=new Map(),checks=[],errors=[],requests=[];
socket.addEventListener('message',e=>{const m=JSON.parse(e.data);if(m.id){const p=pending.get(m.id);pending.delete(m.id);m.error?p.reject(Error(JSON.stringify(m.error))):p.resolve(m.result);}else if(m.method==='Runtime.exceptionThrown')errors.push(m.params.exceptionDetails.exception?.description||m.params.exceptionDetails.text);else if(m.method==='Network.requestWillBeSent')requests.push(m.params.request.url);});
const call=(method,params={})=>new Promise((resolve,reject)=>{const id=++seq;pending.set(id,{resolve,reject});socket.send(JSON.stringify({id,method,params}))});
const ev=async expression=>{const r=await call('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});if(r.exceptionDetails)throw Error(r.exceptionDetails.exception?.description||r.exceptionDetails.text);return r.result.value;};
const wait=ms=>new Promise(r=>setTimeout(r,ms));
const check=(value,label)=>{assert(value,label);checks.push(label);};
const state=()=>ev('steamDemo.getState()');
const click=selector=>ev(`document.querySelector(${JSON.stringify(selector)}).click()`);
const shot=async name=>{const r=await call('Page.captureScreenshot',{format:'jpeg',quality:78,captureBeyondViewport:false});fs.writeFileSync(path.join(out,name+'.jpg'),Buffer.from(r.data,'base64'));};
let pressed=false;
const mouse=async(type,x,y)=>{if(type==='mousePressed')pressed=true;if(type==='mouseReleased')pressed=false;return call('Input.dispatchMouseEvent',{type,x,y,button:type==='mouseMoved'?'none':'left',buttons:pressed?1:0,clickCount:type==='mouseMoved'?0:1});};
const stageBox=()=>ev(`(()=>{const b=document.querySelector('.smg-canvas').getBoundingClientRect();return{x:b.x,y:b.y,w:b.width,h:b.height}})()`);
const key=async(code,key=code)=>{await call('Input.dispatchKeyEvent',{type:'keyDown',code,key});await call('Input.dispatchKeyEvent',{type:'keyUp',code,key});};
// Use the actual RAF callbacks with a controlled monotonic clock, leaving production code unchanged.
const installClock=`window.__nativeRaf=requestAnimationFrame;window.__nativeCancel=cancelAnimationFrame;window.__clock=performance.now();Object.defineProperty(performance,'now',{value:()=>window.__clock});window.__rafQueue=new Map();window.__rafId=100000;window.requestAnimationFrame=fn=>{const id=++__rafId;__rafQueue.set(id,fn);return id};window.cancelAnimationFrame=id=>{__rafQueue.delete(id);__nativeCancel(id)};window.advance=seconds=>{const n=Math.ceil(seconds*5);for(let i=0;i<n;i++){__clock+=seconds*1000/n;const q=[...__rafQueue.values()];__rafQueue.clear();q.forEach(fn=>fn(__clock))}};window.mountTest=(metrics,extra={})=>{steamDemo.destroy();window.__callbackCount=0;window.steamDemo=mountSteamMinigame(document.getElementById('steam-game'),{metrics,...extra,onComplete(quality,metrics){window.__callbackCount++;window.__result={quality,metrics}}});window.__clock=performance.now()};`;
try{
 await call('Runtime.enable');await call('Page.enable');await call('Network.enable');
 await call('Emulation.setDeviceMetricsOverride',{width:1100,height:910,deviceScaleFactor:1,mobile:false});
 await call('Page.navigate',{url:pathToFileURL(path.resolve('蒸制试玩.html')).href});await wait(450);requests.length=0;
 await ev(installClock);await ev(`mountTest({})`);
 await ev('advance(24)');let z=await state();
 check(z.state.D===0&&z.state.steamActiveSeconds===0&&z.state.hotDose===0,'no maturity or exposure before first effective heat action');
 check(Math.abs(z.state.S-.55)<1e-8,'warm steam follows exact inertia before the first action');
 const B=await stageBox(),L=z.layout;
 await mouse('mouseMoved',B.x+L.cx,B.y+L.cy-L.ry*.30);await mouse('mousePressed',B.x+L.cx,B.y+L.cy-L.ry*.30);await mouse('mouseReleased',B.x+L.cx,B.y+L.cy-L.ry*.30);
 check((await state()).state.D===0&&await ev(`document.querySelector('.smg-message').textContent.includes('还没蒸熟')`),'immature lid attempt is harmless and explains waiting');
 await click('.smg-more');z=await state();check(Math.abs(z.state.H-.63)<1e-10&&z.active,'each heat button changes H by .08 and starts active time');
 await ev('advance(1.2)');z=await state();check(Math.abs(z.state.S-(.63+(.55-.63)*Math.exp(-1)))<.0001,'one time-constant steam inertia matches analytical formula');
 await ev('advance(15)');z=await state();check(z.phase==='mature'&&z.state.steamActiveSeconds>=15.99999&&z.state.steamActiveSeconds<16.02,'warm fire cooks in sixteen active seconds');
 const frozen=JSON.stringify(z.metrics.basketState),frozenSteam=JSON.stringify(z.metrics.steam);await ev('advance(5)');z=await state();
 check(JSON.stringify(z.metrics.basketState)===frozen&&JSON.stringify(z.metrics.steam)===frozenSteam,'all material results and heat exposure remain frozen after maturity');
 // Mature short drag springs back; click opens.
 await mouse('mousePressed',B.x+L.cx,B.y+L.cy-L.ry*.3);await mouse('mouseMoved',B.x+L.cx,B.y+L.cy-L.ry*.3-L.r*.2);await mouse('mouseReleased',B.x+L.cx,B.y+L.cy-L.ry*.3-L.r*.2);
 check((await state()).phase==='mature','short mature drag returns without opening');
 await click('.smg-primary');await ev('advance(.81)');z=await state();check(z.phase==='opening'&&z.state.lidSound,'lid opens in .8 seconds with landing sound cue');
 await ev('advance(1.21)');z=await state();check(z.phase==='rest'&&await ev(`document.querySelector('.smg-primary').hidden`),'whole basket appears before a quiet rest with no tasting prompt');
 await ev('advance(1.47)');check((await state()).phase==='rest','quiet attention continues for approximately 1.5 seconds');await ev('advance(.05)');check((await state()).phase==='serve','tasting prompt follows quiet rest');
 await shot('desktop-open');
 // Real pointer inspection for all six fixed positions.
 for(let i=0;i<6;i++){
  const p=i===0?{x:L.cx,y:L.cy+L.ry*.02}:i===1?{x:L.cx-L.r*.31,y:L.cy-L.ry*.51}:i===2?{x:L.cx+L.r*.31,y:L.cy-L.ry*.49}:i===3?{x:L.cx+L.r*.59,y:L.cy+L.ry*.03}:i===4?{x:L.cx+L.r*.33,y:L.cy+L.ry*.56}:{x:L.cx-L.r*.39,y:L.cy+L.ry*.52};
  await mouse('mousePressed',B.x+p.x,B.y+p.y);await mouse('mouseReleased',B.x+p.x,B.y+p.y);check((await state()).selected===i,'bun '+i+' opens a near view');await click('.smg-back');
 }
 await click('.smg-primary');await ev('advance(.8)');check((await state()).phase==='taste','tasting lifts and bites the hero');await shot('desktop-taste');
 await click('.smg-primary');await click('.smg-primary');check(await ev('__callbackCount===1'),'completion callback runs once per basket');
 // Low fire always finishes, and reductions multiply rather than add.
 await ev(`mountTest({knead:{doughBalance:.7,doughSmooth:.3}});document.querySelector('.smg-canvas').focus()`);for(let i=0;i<5;i++)await key('ArrowLeft');
 await ev('advance(20)');z=await state();check(z.phase==='mature'&&z.state.H===.25&&z.metrics.steamActiveSeconds<=18.001,'weak fire cannot stall and cooks within eighteen seconds');
 check(z.basketState.buns.every(b=>Math.abs(b.heightScale-(1-.12*b.lowRatio)*(1-.45*b.collapseAmount))<1e-12),'low steam and collapse scale height multiplicatively');
 // Max fire: no speed reward, only two deterministic collapse positions.
 await ev(`mountTest({batch:{doughBalance:1},hero:{wrapperHoles:[{angle:1,size:.12,patched:false}],seal:.1}});`);for(let i=0;i<6;i++)await click('.smg-more');await ev('advance(2.1)');z=await state();check(z.state.hotDose===0&&z.state.hotRun<.8,'hot exposure waits for .8 continuous seconds above strong-steam threshold');await ev('advance(14.9)');z=await state();
 check(z.phase==='mature'&&z.state.steamActiveSeconds>=15.99999&&z.state.steamActiveSeconds<16.02,'max fire gives no completion speed reward');
 check(z.metrics.steamHeatStress===1&&z.basketState.collapsedIndices.length===2&&z.basketState.collapsedIndices[0]===0&&z.basketState.collapsedIndices[1]===1,'maximum exposure collapses at most two, using fixed tie order');
 check(z.basketState.buns[0].collapseAmount===.70&&z.basketState.buns[2].collapseAmount===0,'collapse amount follows clamp and leaves the other buns intact');
 const m=JSON.stringify(z.basketState.buns);await ev('steamDemo.restart();');for(let i=0;i<6;i++)await click('.smg-more');await ev('advance(17)');check(JSON.stringify((await state()).basketState.buns)===m,'same materials and same heat path give the same seeded basket');
 // Patched holes contribute no local weakness; seal participates in collapse risk.
 await ev(`mountTest({batch:{soyDose:1.2,wineDose:1.2,fillingBind:.2},hero:{wrapperHoles:[{angle:1,size:.12,patched:true}],seal:1}})`);z=await state();
 check(z.metrics.basketState.buns[0].localWeak===0,'a patched hole contributes no collapse risk');
 check(z.metrics.basketState.fillingColor.toLowerCase()==='#654330'&&Math.abs(z.metrics.basketState.freeLiquid-1)<1e-10&&z.metrics.basketState.fillingLoose===.8,'soy, wine and binding derive the requested cooked filling');
 await ev(`mountTest({hero:{seal:.2}})`);check(Math.abs((await state()).metrics.basketState.buns[0].localWeak-.8)<1e-10,'loose seal contributes to hero weakness');
 // Off-threshold debounce resets, accrued hot dose remains.
 await ev(`mountTest({});for(let i=0;i<6;i++)document.querySelector('.smg-more').click();advance(5);`);const dose=(await state()).state.hotDose;for(let i=0;i<9;i++)await click('.smg-less');await ev('advance(2)');z=await state();check(z.state.hotRun===0&&z.state.hotDose>=dose,'leaving high steam resets the run and retains accumulated hot dose');
 // Real mobile single-finger drag over exactly 96 CSS px.
 await call('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true});await call('Emulation.setTouchEmulationEnabled',{enabled:true,maxTouchPoints:1});await ev(`mountTest({});`);await wait(50);
 const db=await ev(`(()=>{const b=document.querySelector('.smg-damper').getBoundingClientRect();return{x:b.x,y:b.y}})()`);
 const touch=(type,x,y)=>call('Input.dispatchTouchEvent',{type,touchPoints:type==='touchEnd'?[]:[{id:1,x,y,radiusX:5,radiusY:5,force:1}]});
 await touch('touchStart',db.x+18,db.y+24);await touch('touchMove',db.x+114,db.y+24);await touch('touchEnd');z=await state();check(z.state.H===.95,'96 CSS px touch travel reaches full damper span');
 await ev('steamDemo.restart()');await shot('mobile-closed');
 check(await ev('document.documentElement.scrollWidth<=innerWidth'),'mobile has no horizontal overflow');check(await ev(`['.smg-less','.smg-more'].every(s=>{const b=document.querySelector(s).getBoundingClientRect();return b.width>=48&&b.height>=48})`),'fire targets are at least 48 by 48 CSS px');
 await click('.smg-more');await ev('advance(17)');await click('.smg-primary');await ev('advance(3.6)');await shot('mobile-open');await click('.smg-primary');await ev('advance(.8)');await shot('mobile-taste');
 // Core extraction includes every required style and runs with an empty document.
 await ev(`steamDemo.destroy();document.head.querySelectorAll('style').forEach(s=>s.remove());document.querySelector('.demo-brand').remove();document.body.style.margin='0';mountTest({},{reducedMotion:true});`);
 check((await state()).reducedMotion&&await ev(`getComputedStyle(document.querySelector('.smg-scene')).height==='454px'`),'extracted module owns its styles and reduced-motion mode');
 await ev(`const saved=steamDemo.getState();steamDemo.destroy();steamDemo.destroy();window.steamDemo=mountSteamMinigame(document.getElementById('steam-game'),{initialState:saved,reducedMotion:true});`);
 check((await state()).metrics.steamD===0,'destroy is idempotent and serialized state can remount');
 check(errors.length===0,'no browser runtime errors');check(requests.every(u=>!/^https?:/.test(u)),'offline HTML makes no network requests');
 fs.writeFileSync(path.join(out,'results.json'),JSON.stringify({passed:checks.length,checks,errors},null,2));console.log(JSON.stringify({passed:checks.length,errors,output:out},null,2));
}catch(e){console.error(e);console.error(JSON.stringify(await state()));await shot('failure');process.exitCode=1;}finally{socket.close();}
