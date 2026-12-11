/* Run with a static server at WRAPPER_TEST_URL (default http://127.0.0.1:8000).
 * Requires Playwright and a Chromium installation. EDGE_PATH can select a browser.
 */
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {chromium} = require('playwright');
const base = process.env.WRAPPER_TEST_URL || 'http://127.0.0.1:8000';
const out = path.resolve('.impeccable/review-wrapper');
fs.mkdirSync(out,{recursive:true});
const checks=[], errors=[];
const check=(value,label)=>{assert(value,label);checks.push(label);};

(async()=>{
  const browser=await chromium.launch({headless:true,executablePath:process.env.EDGE_PATH||'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'});
  try {
    const context=await browser.newContext({viewport:{width:1280,height:1050},deviceScaleFactor:1});
    const page=await context.newPage();
    page.on('pageerror',e=>{errors.push(e.message);console.error(e.stack);});
    await page.goto(base+'/制皮试玩.html');
    await page.waitForFunction(()=>window.demoMinigame?.getState().layout);
    const st=()=>page.evaluate(()=>window.demoMinigame.getState());
    const reset=async()=>{await page.evaluate(()=>document.getElementById('resetDemo').click());await page.waitForTimeout(80);};
    const box=()=>page.locator('.slx-wrapper canvas').boundingBox();
    const start=async()=>{const s=await st(),b=await box();await page.mouse.move(b.x+s.layout.cx,b.y+s.layout.rollerY);await page.mouse.down();return{s,b};};
    const pull=async(d,hold=0,release=true)=>{const {s,b}=await start();await page.mouse.move(b.x+s.layout.cx,b.y+s.layout.rollerY+s.layout.r*d,{steps:16});if(hold)await page.waitForTimeout(hold);if(release)await page.mouse.up();};

    await page.screenshot({path:path.join(out,'desktop.png'),fullPage:true});
    const first=await st(),b=await box();
    await page.mouse.click(b.x+first.layout.cx,b.y+first.layout.cy);
    check((await st()).metrics.rollCount===0&&(await st()).metrics.wrapperCenter===1,'center touch preserves thick base and does not roll');
    await pull(.10);
    check((await st()).metrics.rollCount===0,'short exploratory strokes are not committed');
    const p=await start();
    for(const d of [.36,.04,.36,.04,.36])await page.mouse.move(p.b.x+p.s.layout.cx,p.b.y+p.s.layout.rollerY+p.s.layout.r*d,{steps:12});
    await page.mouse.up();
    check(Math.abs((await st()).metrics.wrapperEdge[0]-.532)<.002,'backtracking cannot accumulate extra rolling distance');
    for(let i=1;i<8;i++)await pull(.36);
    check((await st()).metrics.wrapperSectors.every(Boolean),'eight real pointer strokes cover eight material sectors');
    await page.waitForFunction(()=>window.__lastCraftResult);
    let result=await page.evaluate(()=>window.__lastCraftResult);
    check(result.quality==='惊艳'&&result.metrics.wrapperEdge.every(x=>Math.abs(x-.532)<.002),'eight short strokes reach excellent with measured edge thickness');

    await reset();await pull(.90,80,false);
    check((await st()).metrics.wrapperHoles.length===0,'thin edge has a warning interval before tearing');
    await page.waitForTimeout(320);
    check((await st()).metrics.wrapperHoles.length===1,'holding beyond overroll threshold produces one local hole');
    await page.evaluate(()=>{const c=document.querySelector('.slx-wrapper canvas');c.dispatchEvent(new PointerEvent('pointercancel',{pointerId:1,bubbles:true}));});
    await page.mouse.up();
    check((await st()).metrics.wrapperHoles.length===0&&(await st()).metrics.wrapperEdge[0]===1,'cancellation rolls back the uncommitted stroke and hole');

    await pull(.90,420);
    check((await st()).metrics.wrapperHoles[0].angle===1.571,'hole angle is recorded in wrapper material coordinates');
    await page.screenshot({path:path.join(out,'desktop-hole.png'),fullPage:true});
    await page.getByRole('button',{name:'贴补这处小洞',exact:true}).click();
    let patched=(await st()).metrics;
    check(patched.wrapperHoles[0].patched&&patched.wrapperEdge[0]===.5&&!patched.torn,'patch restores final thickness and closes the actual hole');
    check(patched.events.find(e=>e.type==='wrapperHole').corrected,'repaired tear is marked corrected for basket story');
    for(let i=1;i<8;i++)await pull(.36);
    await page.waitForFunction(()=>window.__lastCraftResult);
    check((await page.evaluate(()=>window.__lastCraftResult)).quality==='惊艳','successful patch allows excellent quality');

    // The visible release line shares the real stroke coordinates, including grip offset.
    for(const width of [320,390,1280]){
      await page.setViewportSize({width,height:1050});
      for(const offset of [-25,0,25]){
        await reset();const s=await st(),bounds=await box();
        await page.mouse.move(bounds.x+s.layout.cx,bounds.y+s.layout.rollerY+offset);await page.mouse.down();
        const current=await st(),target=current.layout.guide;
        await page.mouse.move(bounds.x+s.layout.cx,bounds.y+target.targetY,{steps:14});
        await page.waitForTimeout(650);
        let held=await st();
        check(held.metrics.wrapperHoles.length===0&&Math.abs(held.pointer.preview-.532)<.003,`${width}px / grip ${offset}: following the release line stays at ideal thickness`);
        await page.mouse.move(bounds.x+s.layout.cx,bounds.y+target.maxY+8,{steps:8});await page.waitForTimeout(400);
        held=await st();
        check(held.metrics.wrapperHoles.length===0,`${width}px / grip ${offset}: small overshoot past the guide does not tear`);
        await page.mouse.up();
      }
    }
    await page.setViewportSize({width:1280,height:1050});

    await reset();await pull(.36,0,false);
    await page.evaluate(()=>window.dispatchEvent(new Event('blur')));
    await page.mouse.up();
    check((await st()).metrics.rollCount===0&&(await st()).metrics.wrapperEdge[0]===1,'blur stops and rolls back current gesture');
    await page.evaluate(()=>window.dispatchEvent(new Event('focus')));
    for(let i=0;i<8;i++)await page.getByRole('button',{name:'搭把手 · 轻擀一笔',exact:true}).click();
    await page.getByRole('button',{name:'翻开外公手账',exact:true}).click();
    await page.waitForTimeout(1800);
    check((await st()).paused&&!(await st()).finishing,'reading notebook pauses automatic handoff');
    await page.getByRole('button',{name:'合上手账，接着擀',exact:true}).click();
    await page.waitForFunction(()=>window.__lastCraftResult);
    check((await page.evaluate(()=>window.__lastCraftResult)).quality==='惊艳','tap assistance achieves the same final quality');

    const phone=await browser.newContext({viewport:{width:390,height:844},deviceScaleFactor:2,isMobile:true,hasTouch:true});
    const mobile=await phone.newPage();mobile.on('pageerror',e=>errors.push(e.message));
    await mobile.goto(base+'/制皮试玩.html');await mobile.waitForFunction(()=>window.demoMinigame?.getState().layout);
    await mobile.screenshot({path:path.join(out,'mobile.png'),fullPage:true});
    check(await mobile.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'phone layout fits without horizontal overflow');
    check(await mobile.evaluate(()=>document.querySelector('canvas').width===Math.round(document.querySelector('canvas').getBoundingClientRect().width*2)),'DPR2 canvas uses device pixels without changing gesture coordinates');
    await mobile.locator('canvas').scrollIntoViewIfNeeded();
    const ms=await mobile.evaluate(()=>demoMinigame.getState()),mb=await mobile.locator('canvas').boundingBox();
    check(mb.width-ms.layout.cx-ms.layout.rollerWidth/2>=24,'phone roller leaves safe horizontal gesture margins');
    const cdp=await phone.newCDPSession(mobile);
    const tx=mb.x+ms.layout.cx,ty=mb.y+ms.layout.rollerY;
    const touch=async(type,x,y)=>cdp.send('Input.dispatchTouchEvent',{type,touchPoints:type==='touchEnd'||type==='touchCancel'?[]:[{x,y,id:1,radiusX:8,radiusY:8}]});
    await touch('touchStart',tx,ty);
    for(let i=1;i<=16;i++)await touch('touchMove',tx,ty+ms.layout.r*.36*i/16);
    await touch('touchEnd');
    check((await mobile.evaluate(()=>demoMinigame.getState())).metrics.rollCount===1,'real phone touch completes a short pull and auto rotation');
    await touch('touchStart',tx,ty);
    for(let i=1;i<=16;i++)await touch('touchMove',tx,ty+ms.layout.r*.7*i/16);
    await touch('touchCancel');
    check((await mobile.evaluate(()=>demoMinigame.getState())).metrics.rollCount===1,'touch cancellation does not commit the next sector');
    await mobile.setViewportSize({width:320,height:740});
    check(await mobile.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'small 320px phone layout fits');
    await mobile.setViewportSize({width:390,height:844});
    await mobile.goto(base+'/docs/');await mobile.waitForFunction(()=>window.SLXMiniGames&&window.mountWrapperMinigame);
    await mobile.evaluate(()=>{document.querySelector('#start-overlay').classList.add('hidden');document.querySelector('#minigame-overlay').classList.remove('hidden');window.productionDestroy=SLXMiniGames.mount(document.querySelector('#minigame-box'),'wrapper');});
    check(await mobile.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'production chapter keeps wrapper inside the phone screen');
    await mobile.locator('.slx-wrapper').screenshot({path:path.join(out,'production-mobile.png')});
    await phone.close();

    await page.goto(base+'/docs/');await page.waitForFunction(()=>window.SLXMiniGames&&window.mountWrapperMinigame);
    await page.evaluate(()=>{document.querySelector('#start-overlay').classList.add('hidden');document.querySelector('#minigame-overlay').classList.remove('hidden');const host=document.querySelector('#minigame-box');window.__calls=0;window.demoMinigame=SLXMiniGames.mount(host,'wrapper',{onComplete(q,m){window.__calls++;window.__result={q,m};}});document.querySelector('#play').scrollIntoView({block:'start'});});
    check(await page.locator('.slx-wrapper').count()===1,'production chapter mounts the upgraded wrapper module');
    await page.locator('.slx-wrapper').screenshot({path:path.join(out,'production-desktop.png')});
    for(let i=0;i<8;i++)await page.getByRole('button',{name:'搭把手 · 轻擀一笔',exact:true}).click();
    await page.waitForFunction(()=>window.__calls===1);await page.waitForTimeout(600);
    check(await page.evaluate(()=>window.__calls)===1,'production completion callback fires exactly once');
    check(await page.evaluate(()=>{const b=SLXMiniGames.buildBasketState({wrapper:window.__result.m});return b.hero.wrapperEdge.length===8&&!b.wrapperBroken;}),'production basket consumes wrapper material output');
    await page.evaluate(()=>{window.demoMinigame();window.demoMinigame();});
    check(await page.evaluate(()=>SLXMiniGames.getActiveState())===null,'destroy is idempotent and clears active production instance');
    check(errors.length===0,'no browser runtime errors');
    const module=fs.readFileSync(path.resolve('docs/wrapper-minigame.js'),'utf8');
    check(fs.readFileSync(path.resolve('制皮试玩.html'),'utf8').includes(module),'standalone file contains exactly the production module');
    const {pathToFileURL}=require('node:url');
    await page.goto(pathToFileURL(path.resolve('制皮试玩.html')).href);
    await page.waitForFunction(()=>window.demoMinigame?.getState().layout);
    check(await page.locator('.slx-wrapper canvas').count()===1,'standalone game opens directly from local file without a server');
    fs.writeFileSync(path.join(out,'validation.json'),JSON.stringify({passed:true,checks,errors},null,2));
    console.log(JSON.stringify({passed:true,checks,errors},null,2));
  } finally { await browser.close(); }
})().catch(e=>{console.error(e);process.exitCode=1;});
