/* 嵊笼乡 · 第三步制皮。Canvas 2D / Pointer Events / Web Audio，无外部资源。
 * mountWrapperMinigame(container, {craftBonus, stepLabel, finishDelay,
 *   onComplete(quality, metrics), onPetReact(mood, text)})
 * Returns {destroy, getState, setMuted}. Material angles stay in wrapper coordinates.
 */
(() => {
  'use strict';
  const TAU = Math.PI * 2;
  const C = {ink:'#1f2421', paper:'#f3ebd8', bamboo:'#6f8f72', red:'#b84738', gold:'#d1a44e'};
  const serif = '"STKaiti","KaiTi","Songti SC",serif';
  const clamp = (v,a=0,b=1) => Math.max(a,Math.min(b,v));
  const lerp = (a,b,t) => a+(b-a)*t;
  const smooth = v => {v=clamp(v);return v*v*(3-2*v);};
  const ROLL={target:.36,min:.28,max:.43,softStart:.46,resistance:.55,tearThickness:.18,tearHold:.32};
  const rollAmount = d => d<=ROLL.softStart?d:ROLL.softStart+(d-ROLL.softStart)*ROLL.resistance;
  const round = n => Math.round(n*1000)/1000;
  const copy = v => JSON.parse(JSON.stringify(v));
  function rng(seed) { return () => { seed|=0; seed=seed+0x6D2B79F5|0; let t=Math.imul(seed^seed>>>15,1|seed); t=t+Math.imul(t^t>>>7,61|t)^t; return ((t^t>>>14)>>>0)/4294967296; }; }
  function oval(g,x,y,rx,ry,fill,stroke,width=1,angle=0) { g.beginPath();g.ellipse(x,y,Math.max(.01,rx),Math.max(.01,ry),angle,0,TAU);if(fill){g.fillStyle=fill;g.fill();}if(stroke){g.strokeStyle=stroke;g.lineWidth=width;g.stroke();} }
  function line(g,x,y,xx,yy,color,width=1) { g.beginPath();g.moveTo(x,y);g.lineTo(xx,yy);g.strokeStyle=color;g.lineWidth=width;g.stroke(); }
  function box(g,x,y,w,h,r,fill,stroke) { g.beginPath();g.roundRect(x,y,w,h,r);if(fill){g.fillStyle=fill;g.fill();}if(stroke){g.strokeStyle=stroke;g.lineWidth=1;g.stroke();} }
  function text(g,s,x,y,size=14,color=C.paper,align='center') { g.font=size+'px '+serif;g.fillStyle=color;g.textAlign=align;g.fillText(s,x,y); }

  class RollingSound {
    constructor(){this.muted=false;this.closed=false;this.failed=false;this.ctx=null;}
    unlock(){if(this.closed||this.failed)return;try{if(!this.ctx){const AC=window.AudioContext||window.webkitAudioContext;if(!AC){this.failed=true;return;}const a=this.ctx=new AC();this.master=a.createGain();this.master.gain.value=this.muted?0:.30;this.master.connect(a.destination);const b=a.createBuffer(1,a.sampleRate,a.sampleRate),v=b.getChannelData(0);for(let i=0;i<v.length;i++)v[i]=Math.random()*2-1;this.source=a.createBufferSource();this.source.buffer=b;this.source.loop=true;this.filter=a.createBiquadFilter();this.filter.type='lowpass';this.filter.frequency.value=700;this.flow=a.createGain();this.flow.gain.value=0;this.source.connect(this.filter).connect(this.flow).connect(this.master);this.source.start();}if(this.ctx.state==='suspended')this.ctx.resume().catch(()=>{});}catch{this.failed=true;}}
    roll(v,thin=false){if(!this.ctx||this.closed)return;const t=this.ctx.currentTime;this.flow.gain.setTargetAtTime(clamp(v)*.16,t,.045);this.filter.frequency.setTargetAtTime(thin?310:760,t,.07);}
    tap(f=260,d=.14){if(!this.ctx||this.closed)return;try{const a=this.ctx,t=a.currentTime,o=a.createOscillator(),v=a.createGain();o.type='sine';o.frequency.setValueAtTime(f,t);o.frequency.exponentialRampToValueAtTime(f*.72,t+d);v.gain.setValueAtTime(.001,t);v.gain.exponentialRampToValueAtTime(.16,t+.01);v.gain.exponentialRampToValueAtTime(.001,t+d);o.connect(v).connect(this.master);o.start(t);o.stop(t+d+.02);}catch{}}
    setMuted(v){this.muted=!!v;if(this.ctx&&!this.closed)this.master.gain.setTargetAtTime(this.muted?0:.30,this.ctx.currentTime,.035);}
    destroy(){if(this.closed)return;this.closed=true;try{this.source?.stop();}catch{}if(this.ctx)this.ctx.close().catch(()=>{});}
  }

  function mountWrapperMinigame(container,options={}) {
    if(!container?.appendChild)throw new TypeError('A DOM container is required.');
    const root=document.createElement('div');root.className='slx-wrapper';
    root.innerHTML=`<style>
.slx-wrapper{position:relative;isolation:isolate;overflow:hidden;border-radius:8px;background:#293027;color:#f3ebd8;font-family:"PingFang SC","Microsoft YaHei",sans-serif;container-type:inline-size}.slx-wrapper *{box-sizing:border-box}.slx-wrapper canvas{display:block;width:100%;height:570px;touch-action:none;user-select:none;-webkit-user-select:none;-webkit-touch-callout:none;cursor:grab}.slx-wrapper canvas:active{cursor:grabbing}.slx-wrapper .w-top{position:absolute;inset:16px 20px auto 24px;display:flex;align-items:flex-start;justify-content:space-between;gap:12px;pointer-events:none;z-index:2}.slx-wrapper .w-title{font:15px ${serif};letter-spacing:.06em}.slx-wrapper .w-phase{margin-top:5px;color:#d1d1b9;font-size:12px}.slx-wrapper button{min-height:48px;border:1px solid #aaa98a66;border-radius:4px;background:#293429;color:#f3ebd8;padding:0 14px;font:12px "PingFang SC","Microsoft YaHei",sans-serif;cursor:pointer}.slx-wrapper button:hover{background:#414b38;border-color:#d1a44e}.slx-wrapper button:disabled{opacity:.45;cursor:default}.slx-wrapper .w-mute{pointer-events:auto;display:flex;align-items:center;gap:7px;min-width:80px}.slx-wrapper .w-mute svg{width:17px;height:17px}.slx-wrapper :focus-visible{outline:2px solid #d1a44e;outline-offset:-4px}.slx-wrapper .w-actions{display:flex;align-items:center;gap:9px;padding:0 24px 18px;flex-wrap:wrap}.slx-wrapper .w-actions .w-note{margin-left:auto;color:#e1d3b2;background:transparent}.slx-wrapper .w-patch{background:#eadfc5;color:#3c382c;border-color:#e4d5b1}.slx-wrapper .w-finish{background:#a63e31;border-color:#d49970}.slx-wrapper .w-story{display:flex;align-items:center;gap:12px;min-height:76px;padding:13px 24px;background:#242c23;border-top:1px solid #b3b28e28}.slx-wrapper .w-avatar{width:38px;height:38px;flex:none}.slx-wrapper .w-line{font-size:13px;line-height:1.8;color:#e7e1cd}.slx-wrapper .w-speaker{color:#d6bb80;font-size:12px;margin-right:9px;white-space:nowrap}.slx-wrapper .w-reading{position:absolute;z-index:4;inset:76px 24px auto;padding:24px;background:#f3ebd8;color:#393b2e;border-radius:4px;box-shadow:0 12px 30px #101b1766;max-width:430px;max-height:calc(100% - 100px);overflow:auto}.slx-wrapper .w-reading h3{margin:0 0 16px;font:24px ${serif}}.slx-wrapper .w-reading p{font-size:14px;line-height:1.9;margin:10px 0 18px}.slx-wrapper .w-reading button{color:#f3ebd8}.slx-wrapper [hidden]{display:none!important}.slx-wrapper ::selection{color:#1f2421;background:#d1a44e}.slx-wrapper .w-reading{scrollbar-color:#a49a76 #e7ddc5;scrollbar-width:thin}
@container(max-width:599px){.slx-wrapper canvas{height:580px}.slx-wrapper .w-top{inset:13px 12px auto 16px}.slx-wrapper .w-actions{padding:0 14px 14px;gap:8px}.slx-wrapper button{padding:0 10px}.slx-wrapper .w-story{padding:12px 15px;gap:10px;min-height:84px}.slx-wrapper .w-line{font-size:12px}.slx-wrapper .w-reading{inset:76px 15px auto;padding:20px}.slx-wrapper .w-actions .w-note{margin-left:0}}
@media(prefers-reduced-motion:reduce){.slx-wrapper *{transition:none!important;animation:none!important}}
</style><div class="w-top"><div><div class="w-title"></div><div class="w-phase" aria-live="polite">握住擀杖，朝自己短拉</div></div><button type="button" class="w-mute" aria-label="静音" aria-pressed="false"><svg viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="m11 4-5 4H3v8h3l5 4V4Z" stroke="currentColor" stroke-width="1.5"/><path data-sound d="M15 8q4 4 0 8m3-11q8 7 0 14" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg><span>声音开</span></button></div><canvas tabindex="0" role="application" aria-label="制皮案板。握住面皮下方的擀杖，朝自己短拉后松手。空格轻擀一笔，P补皮，N翻手账，Enter收好面皮，M静音。"></canvas><div class="w-actions"><button type="button" class="w-assist">搭把手 · 轻擀一笔</button><button type="button" class="w-patch" hidden>贴补这处小洞</button><button type="button" class="w-finish" hidden>收好这张皮</button><button type="button" class="w-note">翻开外公手账</button></div><div class="w-story"><svg class="w-avatar" viewBox="0 0 48 48" fill="none" aria-hidden="true"><path d="M6 29c0-10 6-19 18-19s18 9 18 19c0 8-8 12-18 12S6 37 6 29Z" fill="#f3ebd8"/><path d="m17 13 5 10m3-12 1 12m6-9-3 10" stroke="#c2ad7b" stroke-width="1.5" stroke-linecap="round"/><circle cx="18" cy="29" r="1.8" fill="#354131"/><circle cx="31" cy="29" r="1.8" fill="#354131"/><path d="M22 33q3 3 6-1" stroke="#b84738" stroke-width="1.5" stroke-linecap="round"/></svg><div class="w-line" aria-live="polite"><span class="w-speaker">笼宝</span><span data-dialogue>擀杖在下面。朝自己拉一小段，松手，面皮就会转过来。</span></div></div><div class="w-reading" hidden role="dialog" aria-label="外公手账" aria-modal="false"><h3>缺角上的「留一块」</h3><p>老面，是从上一回发好的面里留的引子。</p><p>外公在页角写着：中间留骨，边上留路。擀杖只走边缘，给馅留一块稳稳的底。</p><p>老面有发酵微生物，不等同商品酵母粉。小满这次先用普通酵母试做，外公养面的经验，还藏在缺去的那一页里。</p><button type="button">合上手账，接着擀</button></div>`;
    container.appendChild(root);
    const canvas=root.querySelector('canvas'),g=canvas.getContext('2d');
    if(!g){root.textContent='浏览器暂不支持 Canvas 2D，请换一个现代浏览器继续。';return{destroy:()=>root.remove(),getState:()=>({unsupported:true}),setMuted:()=>{}};}
    const phase=root.querySelector('.w-phase'),dialogue=root.querySelector('[data-dialogue]'),assist=root.querySelector('.w-assist'),patch=root.querySelector('.w-patch'),finish=root.querySelector('.w-finish'),note=root.querySelector('.w-note'),reading=root.querySelector('.w-reading'),mute=root.querySelector('.w-mute');
    root.querySelector('.w-title').textContent=options.stepLabel||'第三步 · 制皮';
    const sound=new RollingSound(),offs=[],edge=Array(8).fill(1),visited=Array(8).fill(false),holes=[],events=[],particles=[];
    const reduced=window.matchMedia?.('(prefers-reduced-motion: reduce)').matches||false;
    let W=900,H=570,L,board,raf=0,observer,disposed=false,done=false,finishing=false,focused=true,readingOpen=false,input=null;
    let t=0,last=performance.now(),rolls=0,sector=0,rotation=0,displayRotation=0,settle=0,finishAge=0,delivered=false,lastAction=0,messageUntil=0;
    let rollerPull=0,visualPull=0,rollerTilt=0,dent=0,flash=0,cultureSeen=false,readyAnnounced=false,output=null;
    const saved=options.metrics?.wrapper;
    if(saved){
      if(saved.wrapperEdge?.length===8)edge.splice(0,8,...saved.wrapperEdge);
      if(saved.wrapperSectors?.length===8)visited.splice(0,8,...saved.wrapperSectors);
      holes.push(...copy(saved.wrapperHoles||[]));events.push(...copy(saved.events||[]));
      rolls=Number(saved.rollCount)||0;sector=visited.findIndex(v=>!v);if(sector<0)sector=0;
      rotation=displayRotation=-rolls*TAU/8;t=Number(saved.activeSeconds)||0;
      cultureSeen=!!saved.cultureSeen?.length;
    }
    const displayEdge=edge.slice(),tearVisual=edge.map((_,i)=>holes.some(h=>h.index===i&&!h.patched)?1:0);
    const skinCanvas=document.createElement('canvas'),skinG=skinCanvas.getContext('2d');
    let skinPad=0,skinDpr=1;
    const on=(el,name,fn,opts)=>{el.addEventListener(name,fn,opts);offs.push(()=>el.removeEventListener(name,fn,opts));};
    function say(s,hold=3){dialogue.textContent=s;messageUntil=t+hold;}
    function metrics(){return{version:3,step:'wrapper',quality:grade(),activeSeconds:round(t),wrapperCenter:1,wrapperEdge:edge.map(round),wrapperHoles:copy(holes),wrapperSectors:visited.slice(),torn:holes.some(h=>!h.patched),rollCount:rolls,cultureSeen:cultureSeen?['starter']:[],events:copy(events)};}
    function grade(){if(!visited.every(Boolean))return'普通';if(!holes.some(h=>!h.patched)&&edge.every(v=>v>=.40&&v<=.65))return'惊艳';if(holes.filter(h=>!h.patched).length<=1&&edge.filter(v=>v>=.25&&v<=.80).length>=6)return'合格';return'普通';}
    function buttons(){const busy=done||finishing||!!input;assist.disabled=busy;patch.disabled=busy;finish.disabled=busy;note.disabled=done||finishing;patch.hidden=!holes.some(h=>!h.patched)||done||finishing;finish.hidden=!visited.every(Boolean)||done||finishing;phase.textContent=done?'这张皮，带着你的手感':finishing?'收好面皮，准备落馅':input?.kind==='roll'?'朝自己短拉 · 松手就转皮':visited.every(Boolean)?'一圈擀好了 · 还可以补皮':`已擀 ${visited.filter(Boolean).length} / 8 处 · 松手后自动转皮`;}
    function pauseSettle(){settle=0;lastAction=t;}
    function schedule(){if(visited.every(Boolean)&&!input&&!done&&!finishing)settle=t+(holes.some(h=>!h.patched)?2.5:1.5);}
    function makeHole(i){if(holes.some(h=>h.index===i))return;const h={index:i,angle:round(Math.PI/2+i*TAU/8),size:.065,patched:false};holes.push(h);events.push({step:'wrapper',type:'wrapperHole',index:i,corrected:false,at:round(t)});say('这一处透光了，留了个小洞。案边的补皮，能把它接起来。',4);sound.tap(155,.22);buttons();}
    function patchHole(){if(disposed||done||finishing||input)return;const h=holes.find(h=>!h.patched);if(!h)return;sound.unlock();pauseSettle();h.patched=true;edge[h.index]=.5;for(const e of events)if(e.type==='wrapperHole'&&e.index===h.index)e.corrected=true;flash=1;say('接好了。浅浅的补丁，就当是这一只的记号。',3);sound.tap(440,.18);options.onPetReact?.('cheer','补过的皮也能稳稳托住馅。');buttons();schedule();}
    function emitFlour(){if(reduced)return;for(let i=0;i<9;i++)particles.push({x:L.cx+(Math.random()-.5)*L.r*1.5,y:L.rollerY+rollerPull,vx:(Math.random()-.5)*22,vy:-8-Math.random()*18,life:.45+Math.random()*.35});}
    function commit(p){if(p.d<.15){say('再朝自己多拉一点点，边缘才会擀开。',2);return;}edge[p.index]=p.preview;visited[p.index]=true;rolls++;sector=(p.index+1)%8;rotation=-rolls*TAU/8;displayRotation=rotation+TAU/8;if(reduced)displayRotation=rotation;emitFlour();sound.tap(210+sector*18,.10);cultureSeen=true;lastAction=t;
      if(visited.every(Boolean)){if(!readyAnnounced){readyAnnounced=true;say(holes.some(h=>!h.patched)?'一圈擀完了。小洞还可以贴补，也可以收好这一张。':'中间厚，边缘薄。这张皮，可以托住一勺馅了。',4);}schedule();}
      else if(t>messageUntil||rolls===1)say(edge[p.index]<.30?'这一边有点透光了。下一笔，短一些就好。':'面皮转过来了，再把手边这一处轻轻擀开。',2);
    }
    function releaseCapture(p){if(p?.id!=null)try{canvas.releasePointerCapture(p.id);}catch{}}
    function cancel(){const p=input;input=null;if(p?.kind==='roll'){edge[p.index]=p.startEdge;if(!p.hadHole){const hi=holes.findIndex(h=>h.index===p.index);if(hi>=0)holes.splice(hi,1);const ei=events.findIndex(e=>e.type==='wrapperHole'&&e.index===p.index);if(ei>=0)events.splice(ei,1);}}releaseCapture(p);rollerPull=0;rollerTilt=0;last=performance.now();buttons();schedule();sound.roll(0);}
    function begin(kind,p,id){if(disposed||done||finishing||readingOpen||input)return;pauseSettle();displayRotation=rotation;sound.unlock();input={kind,id,startedAt:performance.now(),startX:p.x,startY:p.y,lastX:p.x,lastY:p.y,lastTime:t,index:sector,startEdge:edge[sector],preview:edge[sector],d:0,thinTime:0,thinStarted:false,hadHole:holes.some(h=>h.index===sector),reanchor:false};if(kind==='dent'){dent=1;say('中间留着厚底，放心。握下面的擀杖就好。',3);}buttons();}
    function pos(e){const b=canvas.getBoundingClientRect();return{x:(e.clientX-b.left)*W/b.width,y:(e.clientY-b.top)*H/b.height};}
    function down(e){if((e.pointerType==='mouse'&&e.button!==0)||input)return;const p=pos(e);if(done||finishing||readingOpen)return;const hitRoll=Math.abs(p.x-L.cx)<=L.rollerWidth/2+16&&(Math.abs(p.y-L.rollerY-visualPull)<=32||Math.abs(p.y-L.rollerY)<=32);const center=Math.hypot(p.x-L.cx,(p.y-L.cy)/.88)<L.r*.5;if(!hitRoll&&!center)return;e.preventDefault();canvas.focus({preventScroll:true});begin(hitRoll?'roll':'dent',p,e.pointerId);if(input)try{canvas.setPointerCapture(e.pointerId);}catch{}}
    function move(e){
      if(!input||input.id!==e.pointerId||input.kind!=='roll')return;
      e.preventDefault();const p=pos(e),q=input,dist=Math.hypot(p.x-q.lastX,p.y-q.lastY);
      if(q.reanchor||dist>L.r*.50){
        // A delayed frame must not move the fixed release line or amplify a return stroke.
        if(dist>L.r*.50)q.startY+=p.y-q.lastY;
        q.reanchor=false;q.lastX=p.x;q.lastY=p.y;q.lastTime=t;q.thinTime=0;return;
      }
      q.lastX=p.x;q.lastY=p.y;q.lastTime=t;
      const d=Math.max(0,(p.y-q.startY)/L.r);q.d=Math.max(q.d,d);
      q.preview=Math.max(.10,q.startEdge-1.30*rollAmount(q.d));
      const travel=d<=ROLL.softStart?d:ROLL.softStart+.24*(1-Math.exp(-(d-ROLL.softStart)/.24));
      rollerPull=travel*L.r;rollerTilt=clamp((p.x-q.startX)/L.r,-1,1)*.09;
      phase.textContent=d>ROLL.max+.03?'已经过线 · 松手就好':d>=ROLL.min&&d<=ROLL.max?'这里就好 · 松手转皮':'朝自己短拉 · 到线松手';
      if(q.preview<.30&&!q.thinStarted){q.thinStarted=true;say('边缘开始透光了，松手就好。再拉太远，才会把它扯开。',3);}
      if(q.preview>=ROLL.tearThickness||d<q.d-.04)q.thinTime=0;
    }
    function up(e,cancelled=false){if(!input||input.id!==e.pointerId)return;e.preventDefault();if(cancelled){cancel();return;}const q=input;input=null;releaseCapture(q);if(q.kind==='roll')commit(q);rollerTilt=0;buttons();schedule();}
    function help(){if(disposed||done||finishing||readingOpen||input)return;sound.unlock();pauseSettle();displayRotation=rotation;const q={index:sector,startEdge:edge[sector],d:.36,preview:Math.max(.10,edge[sector]-1.30*.36)};commit(q);rollerPull=L.r*.30;buttons();schedule();}
    function startFinish(){if(disposed||done||finishing||readingOpen||input||!visited.every(Boolean))return;settle=0;finishing=true;finishAge=0;output=metrics();sound.tap(523,.30);say(holes.some(h=>!h.patched)?'这一张有薄有厚，照样能包。把它交到下一步吧。':'把这一张轻轻托起，接下来，该落馅了。',4);buttons();}
    function deliver(){if(delivered||disposed)return;delivered=true;done=true;finishing=false;buttons();options.onPetReact?.('happy','中间留骨，边上留路。这张是你擀的。');if(typeof options.onComplete==='function')options.onComplete(output.quality,copy(output));}
    function readNote(){if(done||finishing)return;cancel();readingOpen=true;settle=0;cultureSeen=true;reading.hidden=false;reading.querySelector('button').focus({preventScroll:true});sound.roll(0);}
    function closeNote(){readingOpen=false;reading.hidden=true;last=performance.now();lastAction=t;schedule();canvas.focus({preventScroll:true});}
    function setMuted(v){sound.setMuted(v);mute.setAttribute('aria-pressed',String(sound.muted));mute.setAttribute('aria-label',sound.muted?'打开声音':'静音');mute.querySelector('span').textContent=sound.muted?'声音关':'声音开';mute.querySelector('[data-sound]').style.opacity=sound.muted?'.2':'1';}

    function resize(){if(disposed)return;cancel();skinCanvas.width=0;const b=canvas.getBoundingClientRect();W=b.width||900;H=b.height||570;const dpr=window.devicePixelRatio||1;canvas.width=Math.round(W*dpr);canvas.height=Math.round(H*dpr);g.setTransform(dpr,0,0,dpr,0,0);const mobile=W<600,r=Math.min(mobile?W*.34:W*.23,mobile?132:159,H*.28);L={cx:W*.5,cy:H*(mobile?.47:.48),r,mobile,rollerY:H*(mobile?.47:.48)+r*.74,rollerWidth:Math.max(112,r*1.9),crossY:mobile?119:114};board=document.createElement('canvas');board.width=canvas.width;board.height=canvas.height;const bctx=board.getContext('2d');bctx.scale(dpr,dpr);const light=bctx.createLinearGradient(0,0,W,H);light.addColorStop(0,'#535a43');light.addColorStop(.53,'#414b36');light.addColorStop(1,'#2e3a2d');bctx.fillStyle=light;bctx.fillRect(0,0,W,H);const rand=rng(92);for(let i=0;i<160;i++){const y=rand()*H; bctx.beginPath();bctx.moveTo(0,y);bctx.bezierCurveTo(W*.25,y-2+rand()*5,W*.7,y-4+rand()*5,W,y-2+rand()*5);bctx.strokeStyle=i%3?'#15251b22':'#e3d6aa12';bctx.lineWidth=rand()*1.5+.3;bctx.stroke();}for(let i=1;i<5;i++)line(bctx,0,i*H/5,W,i*H/5,'#1d2b2055',1);for(let i=0;i<180;i++){const x=L.cx+(rand()-.5)*r*3.4,y=L.cy+(rand()-.5)*r*2.8;if(Math.hypot((x-L.cx)/1.1,y-L.cy)>r*.75)oval(bctx,x,y,.4+rand()*1.2,.4+rand()*.7,'#e9ddba28');}last=performance.now();}
    function thickness(i){return input?.kind==='roll'&&input.index===i?input.preview:edge[i];}
    function atAngle(a){const n=((a-Math.PI/2)/TAU*8+8)%8,i=Math.floor(n);return lerp(displayEdge[i],displayEdge[(i+1)%8],smooth(n-i));}
    function pathSkin(ctx,rad){
      ctx.beginPath();
      for(let i=0;i<=160;i++){
        const a=i/160*TAU,v=atAngle(a);
        const da=input?.kind==='roll'?Math.atan2(Math.sin(a-Math.PI/2-input.index*TAU/8),Math.cos(a-Math.PI/2-input.index*TAU/8)):TAU;
        const stretch=input?.kind==='roll'?Math.exp(-Math.pow(da/.43,2))*smooth(input.d/.8)*.045:0;
        const radius=rad*(.80+(1-v)*.20+.008*Math.sin(a*5)+stretch),x=Math.cos(a)*radius,y=Math.sin(a)*radius*.89;
        i?ctx.lineTo(x,y):ctx.moveTo(x,y);
      }
      ctx.closePath();
    }
    function drawTear(ctx,scale,amount,patched=false){
      ctx.save();
      if(patched){
        ctx.beginPath();ctx.moveTo(-scale*.98,-scale*.36);ctx.bezierCurveTo(-scale*.54,-scale*.70,scale*.52,-scale*.64,scale*.97,-scale*.18);ctx.bezierCurveTo(scale*1.14,scale*.25,scale*.42,scale*.62,-scale*.38,scale*.48);ctx.bezierCurveTo(-scale*.88,scale*.48,-scale*1.16,scale*.05,-scale*.98,-scale*.36);ctx.closePath();
        ctx.fillStyle='#f1e2c3';ctx.fill();ctx.strokeStyle='#c7ae7b77';ctx.lineWidth=.8;ctx.stroke();
      }else{
        const opening=smooth((amount-.25)/.75),w=scale*(.48+amount*.52),h=scale*.30*opening;
        ctx.beginPath();ctx.moveTo(-w,0);ctx.bezierCurveTo(-w*.65,-h*.24,-w*.49,-h*1.08,-w*.12,-h*.65);ctx.lineTo(w*.14,-h);ctx.bezierCurveTo(w*.52,-h*.66,w*.72,-h*.1,w,0);ctx.bezierCurveTo(w*.5,h*.15,w*.45,h*.93,w*.06,h*.76);ctx.lineTo(-w*.18,h*.47);ctx.bezierCurveTo(-w*.64,h*.69,-w*.70,h*.08,-w,0);ctx.closePath();
        ctx.fillStyle=`rgba(48,63,38,${.25+opening*.55})`;ctx.fill();
        ctx.strokeStyle=`rgba(169,147,104,${.2+opening*.5})`;ctx.lineWidth=.7;ctx.stroke();
        ctx.beginPath();ctx.moveTo(-w*.82,-h*.2-.6);ctx.bezierCurveTo(-w*.48,-h-1,w*.25,-h-1,w*.7,-h*.28-.6);ctx.strokeStyle=`rgba(255,242,205,${opening*.65})`;ctx.lineWidth=.9;ctx.stroke();
      }
      ctx.restore();
    }
    function drawSkin(){
      const {cx,cy,r}=L,m=skinG;
      if(!skinCanvas.width){skinDpr=window.devicePixelRatio||1;skinPad=Math.ceil(r*1.18);skinCanvas.width=Math.ceil(skinPad*2*skinDpr);skinCanvas.height=skinCanvas.width;}
      m.setTransform(skinDpr,0,0,skinDpr,skinPad*skinDpr,skinPad*skinDpr);m.clearRect(-skinPad,-skinPad,skinPad*2,skinPad*2);
      m.save();pathSkin(m,r);
      const skin=m.createRadialGradient(-r*.23,-r*.28,1,0,0,r);skin.addColorStop(0,'#fff8e4');skin.addColorStop(.40,'#f5e7ca');skin.addColorStop(.74,'#e9d6ad');skin.addColorStop(1,'#c6b088');m.fillStyle=skin;m.fill();m.clip();
      const rr=rng(118);for(let i=0;i<150;i++){const a=rr()*TAU,d=Math.sqrt(rr())*r*.95;oval(m,Math.cos(a)*d,Math.sin(a)*d*.89,.45+rr()*.85,.4+rr()*.6,i%4?'#a7895220':'#fff8de55');}
      // Feather transparency across the continuous rim; the board shows through the dough.
      // Erasing happens on the separate skin layer, so it never punches through the board.
      m.globalCompositeOperation='destination-out';
      for(let i=0;i<8;i++){
        const a=Math.PI/2+i*TAU/8,thin=smooth((.60-displayEdge[i])/.48);
        if(thin<.002)continue;
        m.save();m.translate(Math.cos(a)*r*.79,Math.sin(a)*r*.79*.89);m.rotate(a);m.scale(r*.40,r*.25);
        const feather=m.createRadialGradient(0,0,0,0,0,1);feather.addColorStop(0,`rgba(0,0,0,${thin*.67})`);feather.addColorStop(.40,`rgba(0,0,0,${thin*.52})`);feather.addColorStop(.72,`rgba(0,0,0,${thin*.19})`);feather.addColorStop(1,'rgba(0,0,0,0)');
        m.fillStyle=feather;m.fillRect(-1,-1,2,2);m.restore();
      }
      m.globalCompositeOperation='source-over';
      if(dent>0){m.globalAlpha=dent*.18;oval(m,0,0,r*.24,r*.18,'#bba77d');m.globalAlpha=1;}
      for(let i=0;i<8;i++){
        const a=Math.PI/2+i*TAU/8,v=displayEdge[i],h=holes.find(h=>h.index===i);
        if(v>=.30&&!h)continue;
        m.save();m.translate(Math.cos(a)*r*.80,Math.sin(a)*r*.80*.89);m.rotate(a+Math.PI/2);
        if(v<.30&&!h?.patched){
          m.globalAlpha=smooth((.30-v)/.2)*.28;
          for(let j=-1;j<=1;j++){m.beginPath();m.moveTo(-r*.10,j*r*.018-r*.035);m.bezierCurveTo(-r*.04,j*r*.021,r*.02,j*r*.017+r*.005,r*.09,j*r*.022-r*.025);m.strokeStyle='#9e946c';m.lineWidth=.7;m.stroke();}m.globalAlpha=1;
        }
        if(h?.patched)drawTear(m,r*.10,1,true);else if(tearVisual[i]>.015)drawTear(m,r*.09,tearVisual[i]);
        m.restore();
      }
      m.restore();
      const lift=finishing?smooth(finishAge/.8)*12:done?12:0;
      g.save();g.translate(cx,cy-lift);g.rotate(displayRotation);
      g.save();g.translate(3,7+lift*.3);pathSkin(g,r);g.fillStyle='#14211644';g.shadowColor='#14211644';g.shadowBlur=9;g.shadowOffsetY=4;g.fill();g.restore();
      g.drawImage(skinCanvas,-skinPad,-skinPad,skinPad*2,skinPad*2);
      pathSkin(g,r);g.strokeStyle='#fff1ceaa';g.lineWidth=1.15;g.stroke();g.restore();
      if(!done&&!finishing){const a0=displayRotation+Math.PI/2+sector*TAU/8;g.beginPath();g.ellipse(cx,cy,r*1.045,r*.94,0,a0-.27,a0+.27);g.strokeStyle='#d7b16b';g.lineWidth=2;g.stroke();}
    }
    function drawCross(){const {cx,crossY:y,r}=L,w=Math.min(160,r*1.25),v=thickness(sector),ends=4+v*10; text(g,'中间留骨 · 边上留路',cx,y-28,13,'#e4d8b8');g.save();g.translate(cx,y);g.beginPath();g.moveTo(-w/2,ends/2);g.bezierCurveTo(-w*.28,ends/2,-w*.2,-11,0,-11);g.bezierCurveTo(w*.2,-11,w*.28,ends/2,w/2,ends/2);g.lineTo(w/2,ends/2+ends);g.bezierCurveTo(w*.2,10,-w*.2,10,-w/2,ends/2+ends);g.closePath();g.fillStyle='#e9d9b5';g.fill();g.strokeStyle='#faebc7';g.lineWidth=1;g.stroke();line(g,w/2-13,ends*.75,w/2,ends*.75,C.gold,3);g.restore();}
    function guide(){const from=input?.kind==='roll'?input.startY:L.rollerY;return{startY:from,minY:from+L.r*ROLL.min,targetY:from+L.r*ROLL.target,maxY:from+L.r*ROLL.max};}
    function drawRoller(){
      const {cx,rollerY,rollerWidth:w}=L,y=rollerY+visualPull;
      g.save();g.translate(cx,y);g.rotate(rollerTilt);g.shadowColor='#15201477';g.shadowBlur=9;g.shadowOffsetY=7;
      box(g,-w*.57,-5,w*1.14,10,5,'#917043');
      const wood=g.createLinearGradient(0,-16,0,16);wood.addColorStop(0,'#d8b77b');wood.addColorStop(.24,'#ebce98');wood.addColorStop(.55,'#ba9157');wood.addColorStop(.91,'#876333');wood.addColorStop(1,'#a77d44');box(g,-w/2,-15,w,30,13,wood);g.shadowColor='transparent';
      g.save();g.beginPath();g.roundRect(-w/2,-15,w,30,13);g.clip();for(let i=0;i<8;i++)line(g,-w/2,-11+i*3.6,w/2,-10+i*3.6,'#79593220',.8);oval(g,-w*.3,-2,w*.09,6,null,'#92703d55',.8);g.restore();line(g,-w*.42,-9,w*.42,-9,'#fae2ad77',1);g.restore();
      if(done||finishing||input?.kind==='dent')return;
      const target=guide(),good=input?.d>=ROLL.min&&input?.d<=ROLL.max,active=input?.kind==='roll';
      g.globalAlpha=active?.85:.6;
      const band=g.createLinearGradient(0,target.minY,0,target.maxY);band.addColorStop(0,'#e3c68c00');band.addColorStop(.5,good?'#f5dd9e24':'#e3c68c15');band.addColorStop(1,'#e3c68c00');box(g,cx-w*.40,target.minY,w*.80,target.maxY-target.minY,2,band);
      const color=good?'#f5dd9e':'#d8bd86';line(g,cx-w*.37,target.targetY,cx+w*.37,target.targetY,color,good?1.6:1);
      for(const side of [-1,1])line(g,cx+side*w*.37,target.targetY-4,cx+side*w*.37,target.targetY+4,color,1);
      if(!active){const start=rollerY+20,end=target.targetY-5;line(g,cx,start,cx,end,color,1.2);line(g,cx,end,cx-4,end-5,color,1.2);line(g,cx,end,cx+4,end-5,color,1.2);}
      g.globalAlpha=1;
      const past=active&&input.d>ROLL.max+.03,captionY=Math.max(target.maxY+25,active?y+39:0);
      text(g,past?'已经过线，松手就好':good?'这里就好，松手':'到线松手',cx,captionY,13,good?'#f4dfa4':'#e1d3b2');
    }
    function drawNote(){const mobile=L.mobile,x=mobile?32:W*.14,y=mobile?174:202;g.save();g.translate(x,y);g.rotate(-.09);box(g,-18,-25,mobile?42:66,mobile?55:85,2,'#17221b55');box(g,-21,-31,mobile?42:66,mobile?55:85,2,'#d8c8a2');line(g,-12,-16,mobile?12:35,-16,'#a48d6366',1);line(g,-12,-7,mobile?9:30,-7,'#a48d6366',1);if(!mobile){text(g,'留',-5,16,21,'#73694f');text(g,'一块',8,39,16,'#73694f');}g.restore();if(!mobile){text(g,'外公手账 · 缺角',W*.14+10,282,12,'#d2ccb1');text(g,'擀开八处，托住一勺馅。',W*.16,389,15,'#e5d9b8');text(g,'一笔，一转，不急。',W*.16,416,12,'#c7c9aa');}
      const dx=mobile?W-36:W*.86,dy=mobile?185:355;oval(g,dx+2,dy+5,mobile?21:37,mobile?15:26,'#1d2d2055');oval(g,dx,dy,mobile?23:39,mobile?17:28,'#b7b99b','#dfd8b8',2);oval(g,dx,dy,mobile?18:32,mobile?12:22,'#dad5b7');oval(g,dx,dy,mobile?10:18,mobile?7:12,'#eee0c0','#bba777',1);if(!mobile)text(g,'留一块面 · 随时可补',dx,dy+53,12,'#d9cfac');}
    function drawHole(){const h=holes.find(h=>!h.patched);if(!h)return;const x=L.mobile?W-49:W*.84,y=L.mobile?104:190;g.save();g.translate(x,y);drawTear(g,25,1,true);drawTear(g,15,tearVisual[h.index]);g.restore();text(g,'裂口可补',x,y+37,12,'#f0d99e');}
    function draw(){g.clearRect(0,0,W,H);if(board)g.drawImage(board,0,0,W,H);drawNote();drawCross();drawSkin();if(!done&&!finishing)drawRoller();drawHole();for(const p of particles){g.globalAlpha=clamp(p.life*1.5);oval(g,p.x,p.y,1.2,.7,'#f4e7c4');}g.globalAlpha=1;if(input?.kind!=='roll'){const y=H-38;for(let i=0;i<8;i++){const x=L.cx+(i-3.5)*19;oval(g,x,y,3,3,visited[i]?'#d4af69':'#a0a48666');}text(g,done?'这一张，等着包进你的第一笼。':finishing?'轻轻托起，准备落馅。':visited.every(Boolean)?'一圈擀好了 · 稍歇片刻，接着包馅':'每松一次手，面皮转过四十五度。',L.cx,y-23,13,'#e3d7b6');}if(flash>0){g.globalAlpha=flash*.16;oval(g,L.cx,L.cy,L.r,L.r*.88,'#fff2c8');g.globalAlpha=1;}}
    function tick(dt){t+=dt;
      visualPull=lerp(visualPull,rollerPull,1-Math.exp(-dt*24));
      for(let i=0;i<8;i++){
        displayEdge[i]=lerp(displayEdge[i],thickness(i),1-Math.exp(-dt*20));
        const pending=input?.kind==='roll'&&input.index===i?clamp(input.thinTime/ROLL.tearHold)*.25:0;
        const tear=holes.some(h=>h.index===i&&!h.patched)?1:pending;
        tearVisual[i]=lerp(tearVisual[i],tear,1-Math.exp(-dt*10));
      }
      dent*=Math.exp(-dt*6);flash*=Math.exp(-dt*4);displayRotation=lerp(displayRotation,rotation,1-Math.exp(-dt*23));if(!input){rollerPull*=Math.exp(-dt*15);rollerTilt*=Math.exp(-dt*15);}if(input?.kind==='roll'){const p=input,atFar=(p.lastY-p.startY)/L.r>=p.d-.04;if(p.preview<ROLL.tearThickness&&atFar){p.thinTime+=dt;if(p.thinTime>ROLL.tearHold)makeHole(p.index);}else p.thinTime=0;}for(let i=particles.length-1;i>=0;i--){const p=particles[i];p.life-=dt;p.x+=p.vx*dt;p.y+=p.vy*dt;p.vy+=25*dt;if(p.life<=0)particles.splice(i,1);}if(settle&&t>=settle&&!input)startFinish();if(finishing){finishAge+=dt;if(finishAge>=.8+Math.max(0,Number(options.finishDelay)||0)/1000)deliver();}if(t-lastAction>8&&t>messageUntil&&!input&&!done&&!finishing){say('擀杖在面皮下面。也可以点「搭把手」，轻擀这一笔。',4);lastAction=t-3;}}
    function frame(now){if(disposed)return;const raw=(now-last)/1000;last=now;const paused=document.hidden||!focused||readingOpen;if(!paused&&raw>0&&raw<=.15)tick(Math.min(raw,.06));else if(raw>.15&&input?.kind==='roll'&&input.startedAt<now-raw*1000){input.thinTime=0;input.reanchor=true;}sound.roll(!paused&&input?.kind==='roll'?.25:0,input?.preview<.30);draw();raf=requestAnimationFrame(frame);}

    on(canvas,'pointerdown',down);on(canvas,'pointermove',move);on(canvas,'pointerup',e=>up(e));on(canvas,'pointercancel',e=>up(e,true));on(canvas,'lostpointercapture',e=>{if(input?.id===e.pointerId)cancel();});on(canvas,'contextmenu',e=>e.preventDefault());
    on(assist,'click',help);on(patch,'click',patchHole);on(finish,'click',startFinish);on(note,'click',readNote);on(reading.querySelector('button'),'click',closeNote);on(reading,'keydown',e=>{if(e.key==='Escape')closeNote();});on(mute,'click',()=>{sound.unlock();setMuted(!sound.muted);});
    on(canvas,'keydown',e=>{if(!['Space','KeyP','KeyN','KeyM','Enter'].includes(e.code))return;e.preventDefault();if(e.repeat)return;if(e.code==='Space')help();if(e.code==='KeyP')patchHole();if(e.code==='KeyN')readNote();if(e.code==='Enter')startFinish();if(e.code==='KeyM'){sound.unlock();setMuted(!sound.muted);}});
    on(window,'blur',()=>{focused=false;cancel();});on(window,'focus',()=>{focused=true;last=performance.now();});on(document,'visibilitychange',()=>{cancel();last=performance.now();});on(window,'resize',resize);
    if(window.ResizeObserver){observer=new ResizeObserver(resize);observer.observe(canvas);}resize();buttons();raf=requestAnimationFrame(frame);
    return {destroy(){if(disposed)return;disposed=true;cancelAnimationFrame(raf);cancel();observer?.disconnect();while(offs.length)offs.pop()();sound.destroy();root.remove();},setMuted,getState(){return{step:'wrapper',metrics:metrics(),quality:grade(),done,completed:done,finishing,phase:done?'done':finishing?'handoff':visited.every(Boolean)?'ready':'roll',paused:document.hidden||!focused||readingOpen,pointer:input?{kind:input.kind,index:input.index,d:round(input.d),preview:round(input.preview)}:null,layout:{...copy(L),guide:guide()},visual:{rollerY:round(L.rollerY+visualPull),edge:displayEdge.map(round),tear:tearVisual.map(round)},progress:{rolls,sectors:visited.filter(Boolean).length,sector,rotation:round(rotation)},muted:sound.muted};}};
  }
  window.mountWrapperMinigame=mountWrapperMinigame;
})();
