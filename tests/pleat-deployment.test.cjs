const assert = require('node:assert/strict');
const fs = require('node:fs'), path = require('node:path'), readline = require('node:readline');
const {spawn} = require('node:child_process');
const {chromium} = require('playwright');
const base = process.env.PLEAT_TEST_URL || 'http://127.0.0.1:58327/docs/';
const out = path.resolve('.impeccable/review-pleat-deployment');fs.mkdirSync(out,{recursive:true});
const checks=[],errors=[];const check=(ok,label)=>{assert(ok,label);checks.push(label)};
const pause=ms=>new Promise(r=>setTimeout(r,ms));
async function until(fn,label,timeout=35000){const start=Date.now();while(Date.now()-start<timeout){const v=await fn();if(v)return v;await pause(120)}throw Error(label)}
async function pleatRing(page,api){const canvas=page.locator('.slx-pleat canvas');await canvas.scrollIntoViewIfNeeded();const b=await canvas.boundingBox(),s=await page.evaluate(api=>(window[api].getActiveState?.()||window[api].getState()),api),L=s.layout,A=-Math.PI/2;const p=a=>({x:b.x+L.cx+Math.cos(a)*L.ringR,y:b.y+L.cy+Math.sin(a)*L.ringR});let q=p(A);await page.mouse.move(q.x,q.y);await page.mouse.down();for(let i=1;i<=110;i++){q=p(A+Math.PI*2*i/110);await page.mouse.move(q.x,q.y)}await page.mouse.up();return{b,L}}
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'});
 try{
  for(const width of [1180,390]){
   const page=await browser.newPage({viewport:{width,height:1000}});page.on('pageerror',e=>errors.push(e.message));
   await page.goto(base);await page.waitForFunction(()=>window.SLXChapter?.getCurrentNode());
   await page.evaluate(()=>localStorage.setItem('shenglongxiang_ch1_save_v2',JSON.stringify({state:{node:'s4_game__action',craft_metrics:{wrapper:{wrapperEdge:Array(8).fill(.46),wrapperHoles:[{angle:.7,size:.03,patched:true}]}}},historyStack:[]})));
   await page.reload();await page.click('#btn-play-resume');await page.waitForSelector('.slx-pleat canvas');
   check(await page.evaluate(()=>typeof mountPleatMinigame==='function'&&typeof mountMinigame==='function'),'web exports preserve separate filling and pleating factories '+width);
   await page.click('[data-action=fill]');await page.waitForTimeout(450);const {b,L}=await pleatRing(page,'SLXMiniGames');
   let s=await page.evaluate(()=>SLXMiniGames.getActiveState());check(s.metrics.pleatMissingCount===0&&s.metrics.v===3,'web real ring closes 22 v3 pleats '+width);
   await page.mouse.move(b.x+L.cx,b.y+L.cy);await page.mouse.down();await page.waitForTimeout(520);await page.mouse.up();
   await until(()=>page.evaluate(()=>SLXChapter.getState().node==='s4_good'),'web did not return to story');
   s=await page.evaluate(()=>SLXChapter.getState());check(s.craft_metrics.pleat.v===3&&s.craft_metrics.pleat.seal===1&&s.craft_metrics.pleat.wrapperHoles[0].patched,'web story persists v3 results and wrapper '+width);
   check(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'web fits viewport '+width);await page.close();
  }
 }finally{await browser.close()}
 if(process.env.PLEAT_SKIP_DESKTOP!=='1'){
  const child=spawn(process.env.PYTHON||'python',['-u','tests/pleat-desktop-runner.py'],{windowsHide:true,env:{...process.env,PYTHONIOENCODING:'utf-8',WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS:'--remote-debugging-port=58449'},stdio:['pipe','pipe','pipe']});let seq=0,ready=false,diagnostics='',desktop;
  const pending=new Map();readline.createInterface({input:child.stdout}).on('line',line=>{if(!line.startsWith('{'))return;const m=JSON.parse(line);if(m.ready)ready=true;const p=pending.get(m.id);if(p){pending.delete(m.id);clearTimeout(p.timer);m.error?p.reject(Error(m.error)):p.resolve(m.data)}});child.stderr.on('data',c=>diagnostics+=c);
  const rpc=(action)=>new Promise((resolve,reject)=>{const id=++seq,timer=setTimeout(()=>reject(Error('desktop RPC '+action+' '+diagnostics)),35000);pending.set(id,{resolve,reject,timer});child.stdin.write(JSON.stringify({id,action})+'\n')});
  try{
   await until(()=>ready,'desktop launch '+diagnostics);await rpc('start');await until(async()=>(await rpc('status')).ready,'embedded WebView2 readiness');
   desktop=await chromium.connectOverCDP('http://127.0.0.1:58449');const page=desktop.contexts()[0].pages().find(p=>p.url().startsWith('http://127.0.0.1'));assert(page);page.on('pageerror',e=>errors.push(e.message));await page.waitForSelector('.slx-pleat canvas');
   check((await rpc('status')).webview,'desktop uses the real embedded HTML engine');
   await page.click('[data-action=fill]');await page.waitForTimeout(450);const {b,L}=await pleatRing(page,'desktopMinigame');
   await until(async()=>{const s=await rpc('status');return s.state.craft_metrics.steps.pleat.html.pleatRuntime?.frontier>6.28},'runtime snapshot');check(true,'desktop snapshots v3 in-progress material');
   await page.locator('.slx-pleat canvas').screenshot({path:path.join(out,'desktop-unsealed.jpg'),type:'jpeg',quality:75});
   await page.mouse.move(b.x+L.cx,b.y+L.cy);await page.mouse.down();await page.waitForTimeout(520);await page.mouse.up();
   const completed=await until(async()=>{const s=await rpc('status');return s.completed?s:null},'desktop completion');check(completed.state.craft_metrics.pleat.v===3&&completed.state.craft_metrics.hero.pleatClosed.every(Boolean)&&completed.state.craft_metrics.pleat.seal===1,'desktop stores completed 22 pleats and v3 seal');
   await page.waitForSelector('#desktop-bar [data-action=continue]:not([hidden])');await page.locator('.slx-pleat canvas').screenshot({path:path.join(out,'desktop-complete.jpg'),type:'jpeg',quality:75});await page.click('#desktop-bar [data-action=continue]');await until(async()=>(await rpc('status')).node==='s4_good','desktop story handoff');check(true,'desktop continues through the original excellent route');
   assert(!/Traceback|Uncaught|TypeError|ReferenceError/.test(diagnostics),diagnostics);checks.push('desktop process has no Python or JavaScript errors');
  }finally{if(desktop)await desktop.close().catch(()=>{});await rpc('close').catch(()=>{});child.kill()}
 }
 check(errors.length===0,'no browser or WebView2 exceptions');fs.writeFileSync(path.join(out,'validation.json'),JSON.stringify({checks,errors},null,2));console.log(JSON.stringify({passed:checks.length,checks,errors}));
})().catch(e=>{console.error(e);process.exit(1)});
