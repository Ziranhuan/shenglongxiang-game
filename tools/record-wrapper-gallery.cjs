/* Record real canvas gameplay. Requires Playwright, Edge, ffmpeg and Pillow.
 * Serve the project, then run with WRAPPER_TEST_URL=http://127.0.0.1:<port>.
 * Intermediate recording stays local under .capture-wrapper-gallery/.
 */
const {chromium}=require('playwright');
const fs=require('node:fs');
const path=require('node:path');
const out=path.resolve('.capture-wrapper-gallery');
fs.mkdirSync(out,{recursive:true});
(async()=>{
  const browser=await chromium.launch({headless:true,executablePath:process.env.EDGE_PATH||'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'});
  try{
    const page=await browser.newPage({viewport:{width:1280,height:1050},deviceScaleFactor:1});
    const errors=[];page.on('pageerror',e=>errors.push(e.message));
    await page.goto((process.env.WRAPPER_TEST_URL||'http://127.0.0.1:58323')+'/'+encodeURIComponent('制皮试玩.html'));
    await page.waitForFunction(()=>window.demoMinigame?.getState().layout);
    await page.evaluate(()=>demoMinigame.setMuted(true));
    const canvas=page.locator('.slx-wrapper canvas');
    await page.exposeFunction('saveRecording',data=>fs.writeFileSync(path.join(out,'wrapper.webm'),Buffer.from(data,'base64')));
    await page.evaluate(()=>{
      const chunks=[],stream=document.querySelector('.slx-wrapper canvas').captureStream(12);
      const recorder=window.recording=new MediaRecorder(stream,{mimeType:'video/webm;codecs=vp9',videoBitsPerSecond:2500000});
      window.recordingDone=new Promise(resolve=>recorder.onstop=async()=>{
        const reader=new FileReader();reader.onload=async()=>{await window.saveRecording(reader.result.split(',')[1]);stream.getTracks().forEach(t=>t.stop());resolve();};reader.readAsDataURL(new Blob(chunks,{type:'video/webm'}));
      });recorder.ondataavailable=e=>{if(e.data.size)chunks.push(e.data);};recorder.start();
    });
    await page.waitForTimeout(750);
    async function stroke(amount,duration=650,hold=140){
      const s=await page.evaluate(()=>demoMinigame.getState()),b=await canvas.boundingBox();
      const x=b.x+s.layout.cx,y=b.y+s.layout.rollerY;
      await page.mouse.move(x,y);await page.mouse.down();
      for(let i=1;i<=20;i++){await page.mouse.move(x,y+s.layout.r*amount*i/20);await page.waitForTimeout(duration/20);}
      await page.waitForTimeout(hold);
      await page.mouse.up();await page.waitForTimeout(400);
    }
    await stroke(.36);await stroke(.36);
    await canvas.screenshot({path:path.join(out,'wrapper-poster.png')});
    await stroke(.90,1050,540);
    await page.getByRole('button',{name:'贴补这处小洞',exact:true}).click();
    await page.waitForTimeout(600);
    for(let i=0;i<5;i++)await stroke(.36,600);
    await page.waitForFunction(()=>window.__lastCraftResult);
    await page.waitForTimeout(700);
    await page.evaluate(async()=>{window.recording.stop();await window.recordingDone;});
    const result=await page.evaluate(()=>window.__lastCraftResult);
    if(result.quality!=='惊艳'||!result.metrics.wrapperHoles[0]?.patched||errors.length)throw new Error(JSON.stringify({result,errors}));
    fs.writeFileSync(path.join(out,'result.json'),JSON.stringify({result,errors},null,2));
    console.log('Recorded eight real pulls, translucence, a tear, repair and completed wrapper.');
  }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
