const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const {chromium}=require('playwright');
const base=process.env.WRAPPER_TEST_URL||'http://127.0.0.1:58323';
const out=path.resolve('.impeccable/review-wrapper-gallery');fs.mkdirSync(out,{recursive:true});
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.env.EDGE_PATH||'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'});
 const checks=[],errors=[];
 try{
  for(const width of [1280,390]){
   const page=await browser.newPage({viewport:{width,height:1000}});page.on('pageerror',e=>errors.push(e.message));
   await page.goto(base+'/docs/');
   const figure=page.locator('.gallery-shot-wrapper'),img=figure.locator('img');
   await figure.scrollIntoViewIfNeeded();await img.evaluate(el=>el.decode());
   assert((await img.evaluate(el=>el.currentSrc)).includes('wrapper-motion-640.webp'));
   assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
   checks.push(`${width}px: animated wrapper loads and gallery fits viewport`);
   await page.locator('#gallery').screenshot({path:path.join(out,`${width}-gallery.png`)});
   await figure.locator('a').click();
   await page.waitForFunction(()=>document.querySelector('#viewer-image').complete&&document.querySelector('#viewer-image').naturalWidth>0);
   assert((await page.locator('#viewer-image').getAttribute('src')).includes('wrapper-full.webp'));
   assert(await page.locator('#viewer-title').textContent()==='擀一张，托住馅');
   await page.keyboard.press('ArrowRight');assert(await page.locator('#viewer-title').textContent()==='捏出二十二褶');
   await page.keyboard.press('Escape');assert(!(await page.locator('#gallery-viewer').evaluate(el=>el.open)));
   checks.push(`${width}px: full image, arrow navigation and Escape work`);
   await page.emulateMedia({reducedMotion:'reduce'});await img.evaluate(el=>el.decode());
   assert(!(await img.evaluate(el=>el.currentSrc)).includes('motion'));
   checks.push(`${width}px: reduced motion uses static poster`);
   await page.close();
  }
  assert(errors.length===0,JSON.stringify(errors));
  fs.writeFileSync(path.join(out,'validation.json'),JSON.stringify({checks,errors},null,2));console.log(JSON.stringify({passed:true,checks,errors},null,2));
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
