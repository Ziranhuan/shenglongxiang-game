// Production webpage + real Python Tk/WebView2 integration. No npm dependencies.
import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
import readline from 'node:readline';
import {spawn} from 'node:child_process';
const out=path.resolve('tmp/steam-integration');fs.mkdirSync(out,{recursive:true});
const checks=[],errors=[];const check=(v,label)=>{assert(v,label);checks.push(label);console.log('PASS',label)};
const pause=ms=>new Promise(r=>setTimeout(r,ms));
async function until(fn,label,timeout=35000){const start=Date.now();while(Date.now()-start<timeout){const v=await fn();if(v)return v;await pause(120)}throw Error(label)}
async function connect(port,urlPart){
 const tabs=await(await fetch(`http://127.0.0.1:${port}/json/list`)).json(),tab=tabs.find(t=>t.type==='page'&&(!urlPart||t.url.includes(urlPart)));
 assert(tab,'CDP page on '+port);const socket=new WebSocket(tab.webSocketDebuggerUrl);await new Promise((r,j)=>{socket.addEventListener('open',r,{once:true});socket.addEventListener('error',j,{once:true})});let id=0;const pending=new Map();
 socket.addEventListener('message',e=>{const m=JSON.parse(e.data);if(m.id){const p=pending.get(m.id);if(p){pending.delete(m.id);clearTimeout(p.timer);m.error?p.j(Error(JSON.stringify(m.error))):p.r(m.result)}}else if(m.method==='Runtime.exceptionThrown')errors.push(m.params.exceptionDetails.exception?.description||m.params.exceptionDetails.text)});
 const call=(method,params={})=>new Promise((r,j)=>{const n=++id,timer=setTimeout(()=>j(Error('CDP timeout '+method)),45000);pending.set(n,{r,j,timer});socket.send(JSON.stringify({id:n,method,params}))});
 const ev=async expression=>{const v=await call('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});if(v.exceptionDetails)throw Error(v.exceptionDetails.exception?.description||v.exceptionDetails.text);return v.result.value};
 await call('Runtime.enable');await call('Page.enable');return{call,ev,close(){socket.close()},async shot(name){const r=await call('Page.captureScreenshot',{format:'jpeg',quality:70,captureBeyondViewport:false});fs.writeFileSync(path.join(out,name+'.jpg'),Buffer.from(r.data,'base64'));}};
}
const materials={knead:{doughBalance:-.12,doughSmooth:.91},filling:{soyDose:1,wineDose:.55,fillingBind:.88},wrapper:{wrapperEdge:Array(8).fill(.45),wrapperHoles:[{angle:.8,size:.06,patched:true}]},pleat:{pleatClosed:Array(22).fill(1),pleatEvenness:.87,seal:1}};
const clock=`window.__clock=performance.now();window.__realNow=performance.now.bind(performance);Object.defineProperty(performance,'now',{value:()=>__clock});window.__q=new Map();window.__rid=0;window.__cancel=cancelAnimationFrame;window.requestAnimationFrame=fn=>{const n=++__rid;__q.set(n,fn);return n};window.cancelAnimationFrame=id=>{__q.delete(id);__cancel(id)};window.advance=seconds=>{const n=Math.ceil(seconds*5);for(let i=0;i<n;i++){__clock+=seconds*1000/n;const q=[...__q.values()];__q.clear();q.forEach(fn=>fn(__clock))}};`;
let web,desktop,child;
try{
 const html=fs.readFileSync('蒸制试玩.html','utf8'),core=html.match(/<script id="steam-minigame-core">([\s\S]*?)<\/script>/)[1].trim();
 check(fs.readFileSync('docs/steam-minigame.js','utf8').endsWith(core+'\n'),'web module exactly matches standalone core');
 web=await connect(9271);
 for(const width of [1180,390]){
  await web.call('Emulation.setDeviceMetricsOverride',{width,height:980,deviceScaleFactor:1,mobile:width<600});
  await web.call('Page.navigate',{url:process.env.STEAM_TEST_URL||'http://127.0.0.1:8076/docs/'});await until(()=>web.ev(`!!window.SLXChapter?.getCurrentNode()`),'web ready');
  await web.ev(`localStorage.setItem('shenglongxiang_ch1_save_v2',JSON.stringify({state:{node:'s5_game__action',craft_metrics:${JSON.stringify(materials)}},historyStack:[]}))`);
  await web.call('Page.reload');await until(()=>web.ev(`!!window.SLXChapter?.getCurrentNode()`),'web reload');
  await web.ev(`document.querySelector('#btn-play-resume').click()`);await until(()=>web.ev(`!!document.querySelector('.smg')`),'new steam route');
  check(await web.ev(`typeof mountSteamMinigame==='function'&&SLXMiniGames.getActiveState().phase==='steam'`),'web chapter dispatches to upgraded steam '+width);
  check(await web.ev(`SLXMiniGames.getActiveState().metrics.hero.wrapperHoles[0].patched&&SLXMiniGames.getActiveState().metrics.batch.soyDose===1`),'web forwards all earlier materials '+width);
  await web.ev(clock);await pause(80);await web.ev(`document.querySelector('.smg-more').click();advance(3)`);
  let saved=await web.ev(`JSON.parse(localStorage.getItem('shenglongxiang_ch1_save_v2')).state.craft_metrics.steam.steamRuntime.state`);
  check(saved.D>.12&&saved.active&&saved.H>.62,'web saves active steam runtime '+width);
  await web.call('Page.reload');await until(()=>web.ev(`!!window.SLXChapter?.getCurrentNode()`),'web restore ready');await web.ev(`document.querySelector('#btn-play-resume').click()`);await until(()=>web.ev(`!!document.querySelector('.smg')`),'web restored mount');
  check(await web.ev(`SLXMiniGames.getActiveState().state.D>=${saved.D}&&SLXMiniGames.getActiveState().state.H===${saved.H}`),'web reload continues same heat and maturity '+width);
  await web.ev(clock);await pause(80);await web.ev(`advance(14);document.querySelector('.smg-primary').click();advance(3.7)`);
  check(await web.ev(`SLXMiniGames.getActiveState().phase==='serve'`),'web reaches six-bun reveal '+width);
  await web.ev(`document.querySelector('.smg-canvas').scrollIntoView({block:'center'})`);await web.shot('web-open-'+width);
  await web.ev(`document.querySelector('.smg-primary').click();advance(.8)`);
  check(await web.ev(`SLXMiniGames.getActiveState().phase==='taste'&&document.querySelector('.smg-primary').textContent==='收下这一笼'`),'web tastes before accepting basket '+width);
  await web.ev(`document.querySelector('.smg-primary').click()`);await until(()=>web.ev(`SLXChapter.getState().node==='s5_good'`),'web story handoff');
  check(await web.ev(`SLXChapter.getState().craft_metrics.steam.basketState.v===3&&SLXChapter.getState().craft_metrics.steam.completed`),'web saves finished v3 basket '+width);
  check(await web.ev(`JSON.stringify(SLXMiniGames.buildBasketState(SLXChapter.getState().craft_metrics))===JSON.stringify(SLXChapter.getState().craft_metrics.steam.basketState)`),'chapter product review retains exact frozen basket '+width);
  check(await web.ev(`document.documentElement.scrollWidth<=innerWidth`),'web has no horizontal overflow '+width);
 }
 web.close();web=null;
 child=spawn('python',['-u','tests/steam-desktop-runner.py'],{windowsHide:true,env:{...process.env,PYTHONIOENCODING:'utf-8',WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS:'--remote-debugging-port=58453'},stdio:['pipe','pipe','pipe']});
 let ready=false,seq=0,diagnostics='';const waiting=new Map();readline.createInterface({input:child.stdout}).on('line',line=>{if(!line.startsWith('{'))return;const m=JSON.parse(line);if(m.ready)ready=true;const p=waiting.get(m.id);if(p){waiting.delete(m.id);clearTimeout(p.timer);m.error?p.j(Error(m.error)):p.r(m.data)}});child.stderr.on('data',c=>{diagnostics+=c});
 const rpc=action=>new Promise((r,j)=>{const id=++seq,timer=setTimeout(()=>j(Error('Python '+action+' '+diagnostics)),35000);waiting.set(id,{r,j,timer});child.stdin.write(JSON.stringify({id,action})+'\n')});
 await until(()=>ready,'Python startup');await rpc('start');await until(async()=>(await rpc('status')).ready,'WebView2 ready');desktop=await connect(58453,'http://127.0.0.1');
 check((await rpc('status')).webview&&await desktop.ev(`!!document.querySelector('#steam-game .smg')`),'Python real scene embeds upgraded steam');
 check(await desktop.ev(`desktopMinigame.getMetrics().hero.wrapperHoles[0].patched&&desktopMinigame.getMetrics().batch.soyDose===1`),'Python batch/hero inputs retain prior work');
 await desktop.ev(clock);await pause(80);await desktop.ev(`document.querySelector('.smg-more').click();advance(3)`);
 const before=await until(async()=>{const v=(await rpc('status')).state.craft_metrics.steps.steam.html.steamRuntime;return v?.state?.D>.15?v:null},'Python runtime save');
 check(before.state.D>.15,'Python snapshots unfinished maturity');
 desktop.close();desktop=null;await rpc('restore');await until(async()=>(await rpc('status')).ready,'Python restored WebView2');desktop=await connect(58453,'http://127.0.0.1');
 check(await desktop.ev(`desktopMinigame.getState().state.D>=${before.state.D}&&desktopMinigame.getState().state.H===${before.state.H}`),'Python reload restores heat, progress and exposure');
 await desktop.ev(clock);await pause(80);await desktop.ev(`advance(14);document.querySelector('.smg-primary').click();advance(3.7)`);check(await desktop.ev(`desktopMinigame.getState().phase==='serve'`),'Python full reveal follows quiet rest');
 await desktop.shot('python-open');await desktop.ev(`document.querySelector('.smg-primary').click();advance(.8)`);await desktop.shot('python-taste');
 check(await desktop.ev(`document.querySelector('.smg-primary').getBoundingClientRect().bottom<innerHeight`),'Python accept action fits embedded viewport');
 await desktop.ev(`document.querySelector('.smg-primary').click()`);const completed=await until(async()=>{const v=await rpc('status');return v.completed?v:null},'Python complete');
 check(completed.state.craft_metrics.steam.completed&&completed.state.craft_metrics.basketState.v===3&&completed.state.craft_metrics.buns.length===6,'Python stores frozen basket and all six products');
 check(completed.state.craft_metrics.hero.wrapperHoles[0].patched&&completed.state.craft_metrics.buns[0].fillingColor.toLowerCase()==='#744f39','Python completion preserves patch and cooked filling');
 await until(()=>desktop.ev(`!document.querySelector('#desktop-bar [data-action=continue]').hidden`),'Python continue button');await desktop.ev(`document.querySelector('#desktop-bar [data-action=continue]').click()`);
 await until(async()=>(await rpc('status')).node==='s5_good','Python story handoff');check(true,'Python continues through original quality route');
 check(!/Traceback|Uncaught|ReferenceError/.test(diagnostics),'Python host emits no runtime errors');await rpc('close');child=null;desktop.close();desktop=null;
 check(errors.length===0,'no browser or WebView2 exceptions');
 fs.writeFileSync(path.join(out,'validation.json'),JSON.stringify({passed:checks.length,checks,errors},null,2));console.log(JSON.stringify({passed:checks.length,errors,output:out}));
}catch(e){console.error(e);fs.writeFileSync(path.join(out,'failure.json'),JSON.stringify({checks,errors,error:String(e)},null,2));process.exitCode=1;}finally{web?.close();desktop?.close();if(child){child.stdin.write(JSON.stringify({id:9999,action:'close'})+'\n');setTimeout(()=>child?.kill(),2000).unref();}}
