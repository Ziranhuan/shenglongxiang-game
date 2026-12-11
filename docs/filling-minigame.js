/*
 * Integration: const game = mountMinigame(container, { craftBonus: 0, onComplete(quality, metrics) {} });
 * craftBonus: 0..100 (clamped). Widens interaction tolerance; never changes actual ingredient doses.
 * Returns { destroy(), getState(), setMuted(boolean) }. Destroy before replacing a mounted game.
 * The minigame injects only scoped styles and owns all listeners, animation, canvas and audio resources.
 */
(() => {
'use strict';
const TAU = Math.PI * 2;
const C = { ink:'#1f2421',paper:'#f3ebd8',bamboo:'#6f8f72',red:'#b84738',gold:'#d1a44e' };
const clamp = (v,a=0,b=1) => Math.max(a,Math.min(b,v));
const lerp = (a,b,t) => a+(b-a)*t;
const round = v => Math.round(v*1000)/1000;
const angularDelta = (a,b) => Math.atan2(Math.sin(a-b),Math.cos(a-b));
const serif = '"STKaiti","KaiTi","Songti SC",serif';
const sans = '"PingFang SC","Microsoft YaHei",sans-serif';
function colorMix(a,b,t) { const av=a.match(/\w\w/g).map(x=>parseInt(x,16)), bv=b.match(/\w\w/g).map(x=>parseInt(x,16)); return 'rgb('+av.map((x,i)=>Math.round(lerp(x,bv[i],clamp(t)))).join(',')+')'; }
function rng(seed) { return () => { seed |= 0; seed = seed+0x6D2B79F5|0; let t=Math.imul(seed^seed>>>15,1|seed); t=t+Math.imul(t^t>>>7,61|t)^t; return ((t^t>>>14)>>>0)/4294967296; }; }
function pathRound(ctx,x,y,w,h,r=10) { r=Math.min(r,w/2,h/2); ctx.beginPath(); ctx.moveTo(x+r,y);ctx.arcTo(x+w,y,x+w,y+h,r);ctx.arcTo(x+w,y+h,x,y+h,r);ctx.arcTo(x,y+h,x,y,r);ctx.arcTo(x,y,x+w,y,r);ctx.closePath(); }
function ellipse(ctx,x,y,rx,ry,fill,stroke=null,lw=1) {ctx.beginPath();ctx.ellipse(x,y,Math.max(.01,rx),Math.max(.01,ry),0,0,TAU);if(fill){ctx.fillStyle=fill;ctx.fill();}if(stroke){ctx.strokeStyle=stroke;ctx.lineWidth=lw;ctx.stroke();}}
function line(ctx,x1,y1,x2,y2,color,width=1) {ctx.beginPath();ctx.moveTo(x1,y1);ctx.lineTo(x2,y2);ctx.strokeStyle=color;ctx.lineWidth=width;ctx.stroke();}

class KitchenAudio {
  constructor() {this.ctx=null;this.muted=false;this.failed=false;this.closed=false;this.lastTone=0;}
  unlock() {
    if(this.closed||this.failed)return;
    try {
      if(!this.ctx){
        const AC=window.AudioContext||window.webkitAudioContext;if(!AC){this.failed=true;return;}
        const a=this.ctx=new AC();this.master=a.createGain();this.master.gain.value=this.muted?0:.34;this.master.connect(a.destination);
        const buffer=a.createBuffer(1,a.sampleRate,a.sampleRate);const data=buffer.getChannelData(0);for(let i=0;i<data.length;i++)data[i]=Math.random()*2-1;
        this.noise=a.createBufferSource();this.noise.buffer=buffer;this.noise.loop=true;
        this.filter=a.createBiquadFilter();this.filter.type='lowpass';this.filter.frequency.value=400;
        this.flow=a.createGain();this.flow.gain.value=0;this.noise.connect(this.filter);this.filter.connect(this.flow);this.flow.connect(this.master);this.noise.start();
      }
      if(this.ctx.state==='suspended')this.ctx.resume().catch(()=>{});
    } catch {this.failed=true;}
  }
  setMuted(value) {this.muted=!!value;if(this.ctx&&!this.closed)this.master.gain.setTargetAtTime(this.muted?0:.34,this.ctx.currentTime,.035);}
  setFlow(pouring,speed,paused=false,volume=1) {if(!this.ctx||this.closed||this.failed)return;const t=this.ctx.currentTime;const intensity=paused?0:(pouring?.13:Math.min(.17,speed*.025))*clamp(volume,.3,1);this.flow.gain.setTargetAtTime(intensity,t,.07);this.filter.frequency.setTargetAtTime(pouring?1350:330+speed*65,t,.08);}
  tone(freq=420,duration=.09,type='sine',gain=.15) {if(!this.ctx||this.closed||this.failed)return;try{const a=this.ctx,t=a.currentTime,o=a.createOscillator(),g=a.createGain();o.type=type;o.frequency.setValueAtTime(freq,t);o.frequency.exponentialRampToValueAtTime(freq*.7,t+duration);g.gain.setValueAtTime(.0001,t);g.gain.exponentialRampToValueAtTime(gain,t+.008);g.gain.exponentialRampToValueAtTime(.0001,t+duration);o.connect(g);g.connect(this.master);o.start(t);o.stop(t+duration+.02);}catch{}}
  finish() {this.tone(523,.22,'sine',.15);if(this.ctx&&!this.failed){const a=this.ctx,t=a.currentTime,o=a.createOscillator(),g=a.createGain();o.frequency.value=784;g.gain.setValueAtTime(0,t);g.gain.setValueAtTime(.0001,t+.11);g.gain.exponentialRampToValueAtTime(.12,t+.13);g.gain.exponentialRampToValueAtTime(.0001,t+.48);o.connect(g);g.connect(this.master);o.start(t+.1);o.stop(t+.5);}}
  destroy() {if(this.closed)return;this.closed=true;if(this.ctx){try{this.noise.stop();}catch{}this.ctx.close().catch(()=>{});}}
}

function mountMinigame(containerEl,options={}) {
  const {craftBonus=0,onComplete,finishDelay=0,metrics:hostMetrics={},stepLabel='',onPetReact}=options;
  if(!containerEl||typeof containerEl.appendChild!=='function')throw new TypeError('mountMinigame needs a DOM container.');
  const bonus=clamp(Number(craftBonus)||0,0,100), assist=bonus/100;
  const production=!!stepLabel;
  const root=document.createElement('div');root.className='slx-minigame'+(production?' slx-production':'');
  root.innerHTML=`<style>
.slx-minigame{position:relative;color:#f3ebd8;font-family:"PingFang SC","Microsoft YaHei",sans-serif;background:#293027;border-radius:8px;overflow:hidden;isolation:isolate}.slx-minigame *{box-sizing:border-box}.slx-minigame .slx-top{position:absolute;z-index:2;left:24px;right:18px;top:17px;display:flex;justify-content:space-between;align-items:center;pointer-events:none}.slx-minigame .slx-stage{font-size:12px;letter-spacing:.13em;color:#e5ddc6;display:flex;gap:12px;align-items:center}.slx-minigame .slx-dot{width:6px;height:6px;border-radius:50%;background:#d1a44e;box-shadow:0 0 0 4px #d1a44e18}.slx-minigame .slx-mute{pointer-events:auto;display:flex;align-items:center;justify-content:center;gap:7px;min-height:44px;min-width:74px;padding:0 10px;border:1px solid #b8b69755;border-radius:5px;color:#f3ebd8;background:#1f2421c9;font-size:11px;cursor:pointer}.slx-minigame .slx-mute:hover{background:#394335}.slx-minigame .slx-mute svg{width:17px;height:17px}.slx-minigame canvas{display:block;width:100%;height:clamp(510px,49vw,610px);touch-action:none;user-select:none;-webkit-user-select:none;-webkit-touch-callout:none;cursor:grab;outline-offset:-4px}.slx-minigame canvas:active{cursor:grabbing}.slx-minigame.slx-production canvas{height:560px}.slx-minigame :focus-visible{outline:2px solid #d1a44e;outline-offset:-4px}.slx-minigame .slx-story{display:flex;align-items:center;gap:12px;min-height:68px;padding:12px 24px;background:#242c23;border-top:1px solid #b3b28e28}.slx-minigame .slx-avatar{width:36px;height:36px;flex:none}.slx-minigame .slx-line{font-size:13px;line-height:1.7;color:#e7e1cd;transition:opacity .2s}.slx-minigame .slx-speaker{color:#c9ad6d;font-size:11px;margin-right:9px;white-space:nowrap}.slx-minigame .slx-result{position:absolute;z-index:3;top:64px;left:24px;max-width:270px;padding:16px 19px;background:#f3ebd8;color:#353c30;border-radius:4px;box-shadow:0 8px 28px #12190f33;animation:slx-appear .5s ease-out}.slx-minigame .slx-result[hidden]{display:none}.slx-minigame .slx-result small{font-size:11px;color:#715d36}.slx-minigame .slx-result h2{font:400 25px "STKaiti","KaiTi",serif;margin:5px 0}.slx-minigame .slx-result p{font-size:12px;margin:5px 0 0;line-height:1.8}.slx-minigame .slx-sr{position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0}@keyframes slx-appear{from{opacity:0;transform:translateY(7px)}to{opacity:1;transform:translateY(0)}}
@media(max-width:699px){.slx-minigame canvas{height:540px}.slx-minigame .slx-top{left:16px;right:12px;top:12px}.slx-minigame .slx-story{padding:12px 15px;gap:10px;min-height:76px}.slx-minigame .slx-line{font-size:12px}.slx-minigame .slx-result{top:auto;bottom:93px;left:15px;right:15px;max-width:none;padding:12px 15px}.slx-minigame .slx-result h2{font-size:22px}}
@media(prefers-reduced-motion:reduce){.slx-minigame *{animation:none!important;transition:none!important}}
.slx-minigame [hidden]{display:none!important}
.slx-minigame .slx-radio{position:absolute;z-index:2;top:62px;right:18px;display:flex;align-items:center;gap:8px;min-height:40px;padding:0 11px 0 9px;border:1px solid #c9bb8c55;border-radius:5px;color:#eee5cc;background:#252c22e8;box-shadow:0 5px 14px #17201166;font:11px "STKaiti","KaiTi","Songti SC",serif;letter-spacing:.06em;transition:background .2s,border-color .2s,transform .2s}
.slx-minigame .slx-radio{max-width:50%;min-height:34px;padding:0 9px;background:#273026db;font-size:10px;opacity:.88}
.slx-minigame .slx-radio:hover{background:#394335;border-color:#d1a44e99;transform:translateY(-1px)}
.slx-minigame .slx-radio svg{width:24px;height:20px;flex:none;color:#d9c28d}
.slx-minigame .slx-finish-stamp{z-index:4}
.slx-minigame .slx-radio[data-singing="true"] svg{animation:slx-radio-breathe 1.8s ease-in-out infinite}
@keyframes slx-radio-breathe{0%,100%{opacity:.75;filter:drop-shadow(0 0 0 #e6c98600)}50%{opacity:1;filter:drop-shadow(0 0 4px #e6c98688)}}
.slx-minigame .slx-finish-stamp{position:absolute;z-index:4;min-height:44px;padding:0 15px;border:1px solid #e8d7ae;border-radius:3px;color:#463a2a;background:#e9dfc7;box-shadow:0 5px 16px #15201055;font:14px "STKaiti","KaiTi","Songti SC",serif;letter-spacing:.08em;transform:translate(-50%,-50%);animation:slx-stamp-in .45s cubic-bezier(.18,.8,.22,1) both;transition:background .18s,box-shadow .18s,transform .18s}
.slx-minigame .slx-finish-stamp:hover{background:#f3ebd8;box-shadow:0 7px 20px #15201066;transform:translate(-50%,-52%)}
.slx-minigame .slx-finish-stamp:active{transform:translate(-50%,-49%) scale(.98)}
.slx-minigame .slx-result{position:relative;inset:auto;z-index:1;width:min(300px,calc(100% - 36px));max-width:none;margin:0 18px 14px auto;padding:16px 19px;background:#f3ebd8;color:#353c30;border-radius:4px;box-shadow:0 8px 28px #12190f33;animation:slx-appear .45s ease-out}
.slx-minigame .slx-yueju-backdrop{z-index:9}
.slx-minigame .slx-yueju-backdrop{position:absolute;inset:0;z-index:8;display:grid;place-items:center;padding:20px;background:#151c17c9;backdrop-filter:blur(2px);animation:slx-fade-in .24s ease-out both}
.slx-minigame .slx-yueju-card{position:relative;width:min(440px,100%);padding:28px 30px 24px;border:1px solid #c7b991;border-radius:3px;color:#433a2d;background:#eee4ce;box-shadow:0 18px 48px #0d140e88;font-family:"STKaiti","KaiTi","Songti SC",serif;animation:slx-card-in .36s cubic-bezier(.18,.8,.22,1) both}
.slx-minigame .slx-yueju-card:before{content:"";position:absolute;inset:7px;border:1px solid #a9987045;pointer-events:none}
.slx-minigame .slx-yueju-topline{display:flex;align-items:center;justify-content:space-between;gap:14px;color:#7b6845;font-size:11px;letter-spacing:.12em}
.slx-minigame .slx-yueju-close{position:relative;z-index:1;min-height:36px;padding:0 11px;border:1px solid #8b795b66;border-radius:3px;color:#574b3b;background:#eee4ce;font:12px "PingFang SC","Microsoft YaHei",sans-serif;letter-spacing:0}
.slx-minigame .slx-yueju-close:hover{background:#e1d5bc;border-color:#8b795b}
.slx-minigame .slx-yueju-card h2{position:relative;margin:19px 0 12px;color:#394334;font:400 27px/1.35 "STKaiti","KaiTi","Songti SC",serif;letter-spacing:.06em}
.slx-minigame .slx-yueju-rule{display:flex;align-items:center;gap:10px;margin:0 0 18px;color:#9b7847}
.slx-minigame .slx-yueju-rule:before,.slx-minigame .slx-yueju-rule:after{content:"";height:1px;flex:1;background:#a9956c66}
.slx-minigame .slx-yueju-rule svg{width:74px;height:18px;overflow:visible}
.slx-minigame .slx-yueju-copy{position:relative;margin:0;color:#4e493b;font-size:15px;line-height:1.9}
.slx-minigame .slx-yueju-copy strong{display:block;margin-bottom:8px;color:#665136;font-weight:600}
.slx-minigame .slx-yueju-foot{position:relative;margin:19px 0 0;padding-top:10px;border-top:1px solid #a9956c55;color:#8b7856;font-size:11px;letter-spacing:.08em;text-align:right}
@keyframes slx-stamp-in{from{opacity:0;transform:translate(-50%,-45%) scale(.96)}to{opacity:1;transform:translate(-50%,-50%) scale(1)}}
@keyframes slx-fade-in{from{opacity:0}to{opacity:1}}
@keyframes slx-card-in{from{opacity:0;transform:translateY(8px) scale(.985)}to{opacity:1;transform:translateY(0) scale(1)}}
@media(max-width:699px){.slx-minigame .slx-radio{top:59px;right:11px;max-width:54%;min-height:34px;padding:0 7px;font-size:9px}.slx-minigame .slx-result{width:calc(100% - 24px);margin:0 12px 12px;padding:13px 15px}.slx-minigame .slx-yueju-backdrop{padding:14px}.slx-minigame .slx-yueju-card{padding:23px 22px 20px}.slx-minigame .slx-yueju-card h2{font-size:24px}}
@media(prefers-reduced-motion:reduce){.slx-minigame .slx-finish-stamp,.slx-minigame .slx-yueju-backdrop,.slx-minigame .slx-yueju-card{animation:none!important}.slx-minigame .slx-radio:hover{transform:none}}
</style>
<div class="slx-top"><div class="slx-stage"><span class="slx-dot"></span>${production?'<span data-step>'+stepLabel+'</span>':''}<span data-stage>落一点酱香</span></div><button class="slx-mute" type="button" aria-label="静音" aria-pressed="false"><svg viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M11 4 6 8H3v8h3l5 4V4Z" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/><path data-sound d="M15 8c2 2 2 6 0 8m3-11c4 4 4 10 0 14" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg><span data-mute>声音开</span></button></div>
<button class="slx-radio" type="button" aria-expanded="false" aria-controls="slx-yueju-note"><svg viewBox="0 0 32 24" fill="none" aria-hidden="true"><path d="M8 7 13 3h9l4 4M4 8h24v13H4zM8 12h10v6H8zM23.5 15a2.5 2.5 0 1 0 0 .01M7 10h1m2 0h1" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/><path d="M27 5c1.7-1.4 3.1-.4 3.4.6" stroke="currentColor" stroke-width="1.1" stroke-linecap="round"/></svg><span>窗外的一段越音</span></button>
<canvas tabindex="0" role="application" aria-label="调馅：按住酱油、料酒瓶控量；在碗中顺时针画圈。键盘可用S加酱油、W加料酒、R加肉，右方向键搅拌、左方向键反搅。点击窗外的一段越音可查看厨房见闻。"></canvas>
<button class="slx-finish-stamp" type="button" hidden>收好这一碗</button>
<div class="slx-result" hidden><small data-quality></small><h2 data-result-title></h2><p data-result-copy></p></div>
<div class="slx-story"><svg class="slx-avatar" viewBox="0 0 48 48" fill="none" aria-hidden="true"><path d="M6 29c0-10 6-19 18-19s18 9 18 19c0 8-8 12-18 12S6 37 6 29Z" fill="#f3ebd8"/><path d="m17 13 5 10m3-12 1 12m6-9-3 10" stroke="#c2ad7b" stroke-width="1.5" stroke-linecap="round"/><circle cx="18" cy="29" r="1.8" fill="#354131"/><circle cx="31" cy="29" r="1.8" fill="#354131"/><path d="M22 33q3 3 6-1" stroke="#b84738" stroke-width="1.5" stroke-linecap="round"/><ellipse cx="12" cy="32" rx="3" ry="1.5" fill="#cf9c83"/><ellipse cx="36" cy="32" rx="3" ry="1.5" fill="#cf9c83"/></svg><div class="slx-line" aria-live="polite"><span class="slx-speaker">笼宝</span><span data-dialogue>先落一点酱香。多了也不怕，旁边还有肉馅呢。</span></div></div>
<div class="slx-yueju-backdrop" id="slx-yueju-note" hidden><article class="slx-yueju-card" role="dialog" aria-modal="true" aria-labelledby="slx-yueju-title"><div class="slx-yueju-topline"><span>厨房见闻 · 越音</span><button class="slx-yueju-close" type="button">收起</button></div><h2 id="slx-yueju-title">窗外的一段越音</h2><div class="slx-yueju-rule"><svg viewBox="0 0 74 18" fill="none" aria-hidden="true"><path d="M2 9h70M26 5c6 0 6 8 12 8s6-8 12-8 6 8 12 8" stroke="currentColor" stroke-width="1.2" stroke-linecap="round"/></svg></div><p class="slx-yueju-copy"><strong>收音机里，柔和的越音轻轻绕过窗棂。</strong>外公说，调馅也像唱越剧：气口要稳，手上才有余地。街口那声拖腔落下来，碗里的肉馅正好开始抱团。</p><p class="slx-yueju-foot">听见了，再把这一圈搅完。</p></article></div>
<div class="slx-sr" data-announcer aria-live="polite"></div>`;
  containerEl.appendChild(root);
  const canvas=root.querySelector('canvas'),ctx=canvas.getContext('2d',{alpha:false});
  if(!ctx){root.textContent='浏览器暂不支持 Canvas 2D，请换一个现代浏览器试试。';return {destroy:()=>root.remove(),getState:()=>({unsupported:true}),setMuted:()=>{}};}
  const stageEl=root.querySelector('[data-stage]'),dialogue=root.querySelector('[data-dialogue]'),announcer=root.querySelector('[data-announcer]'),mute=root.querySelector('.slx-mute'),radio=root.querySelector('.slx-radio'),finishStamp=root.querySelector('.slx-finish-stamp'),yuejuBackdrop=root.querySelector('.slx-yueju-backdrop'),yuejuClose=root.querySelector('.slx-yueju-close');
  const sound=new KitchenAudio(), cleanups=[], reduced=window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const random=rng(7281), grains=Array.from({length:165},(_,i)=>{const a=random()*TAU,r=Math.sqrt(random())*.84;return {a,r,size:7+random()*9,stretch:.7+random()*.65,tone:random(),phase:random()*TAU,id:i};});
  const fibers=Array.from({length:76},()=>({a:random()*TAU,r:Math.sqrt(random())*.80,len:.018+random()*.045,lean:(random()-.5)*.9,phase:random()*TAU,tone:random()}));
  const herbs=Array.from({length:29},()=>({a:random()*TAU,r:Math.sqrt(random())*.83,rot:random()*TAU,len:4+random()*5}));
  let W=1,H=1,L=null,back=null,raf=0,disposed=false,lastFrame=performance.now(),elapsed=0,realActive=0;
  const savedFilling=hostMetrics&&hostMetrics.filling&&typeof hostMetrics.filling==='object'?hostMetrics.filling:{};
  let phase='soy', soy=clamp(Number(savedFilling.soyDose)||0,0,1.2),wine=clamp(Number(savedFilling.wineDose)||0,0,1.2),bind=clamp(Number(savedFilling.fillingBind)||0),cwAngle=Math.max(0,Number(savedFilling.stirClockwiseTurns)||0)*TAU,reverseCount=Number(savedFilling.reverseMixCount)||0,rescueCount=Number(savedFilling.rescueCount)||0,settleAt=null,completed=false,completionSent=false,quality=null,completionTimer=null;
  let swirl=0,velocity=0,displayBind=0,squash=0,swash=0,liquidRipple=0,bottleTilt={soy:0,wine:0},bottleApproach={soy:0,wine:0},messageUntil=0,messageKey='',lastAction=0,lastGrainTone=0,reading=false,finishReady=false;
  let pointer=null,hover=null,keyboardAction=null,lastPointerSample=null,reverseTime=0,reverseAngle=0,reversePenalty=0,lastReverseClock=-10;
  const particles=[],events=JSON.parse(JSON.stringify(savedFilling.events||[]));let soyWarned=false,wineWarned=false,shownStir=!!savedFilling.cultureSeen?.length,shownBind=false,idleHint=false;
  function listen(target,type,fn,opts){target.addEventListener(type,fn,opts);cleanups.push(()=>target.removeEventListener(type,fn,opts));}
  function say(text,key='',hold=3){if(messageKey===key&&elapsed<messageUntil)return;dialogue.textContent=text;messageKey=key;messageUntil=elapsed+hold;}
  function record(type,corrected=false){events.push({step:2,type,corrected,at:round(elapsed)});}
  function reconcile(){for(const e of events){if(e.type==='soyOver'&&soy<=.78)e.corrected=true;if(e.type==='wineOver'&&wine<=.85)e.corrected=true;if(e.type==='reverseMix'&&bind>=.85)e.corrected=true;}}
  function geometry(){const mobile=W<700;const r=mobile?Math.min(W*.365,148):Math.min(H*.325,W*.245);return {mobile,cx:mobile?W*.5:W*.48,cy:mobile?H*.355:H*.485,r,soy:{x:mobile?W*.31:W*.82,y:mobile?H*.78:H*.34},wine:{x:mobile?W*.73:W*.84,y:mobile?H*.78:H*.69},rescue:{x:mobile?W*.13:W*.135,y:mobile?H*.595:H*.72},note:{x:W*.055,y:H*.155,w:Math.min(165,W*.17),h:150},radio:{x:mobile?W*.72:W*.89,y:mobile?H*.14:H*.13}};}
  function resize(){if(disposed)return;const rect=canvas.getBoundingClientRect();if(!rect.width||!rect.height)return;releaseInput(true);W=rect.width;H=rect.height;const dpr=window.devicePixelRatio||1;canvas.width=Math.round(W*dpr);canvas.height=Math.round(H*dpr);ctx.setTransform(dpr,0,0,dpr,0,0);L=geometry();paintBackground();finishStamp.style.left=L.cx+'px';finishStamp.style.top=(L.cy+L.r*1.16)+'px';lastFrame=performance.now();}
  function paintBackground(){back=document.createElement('canvas');back.width=canvas.width;back.height=canvas.height;const g=back.getContext('2d');g.scale(canvas.width/W,canvas.height/H);
    const base=g.createLinearGradient(0,0,W,H);base.addColorStop(0,'#424a37');base.addColorStop(.6,'#333d2f');base.addColorStop(1,'#283226');g.fillStyle=base;g.fillRect(0,0,W,H);
    // Old wooden worktop, softly lit from a lattice window.
    const wood=g.createLinearGradient(0,70,W,H);wood.addColorStop(0,'#5a6045');wood.addColorStop(.5,'#4b513a');wood.addColorStop(1,'#3b4431');g.fillStyle=wood;pathRound(g,12,70,W-24,H-82,8);g.fill();
    const wr=rng(112);g.save();pathRound(g,12,70,W-24,H-82,8);g.clip();for(let i=0;i<125;i++){const y=70+wr()*(H-80);g.beginPath();g.moveTo(12,y);g.bezierCurveTo(W*.3,y-7+wr()*14,W*.65,y+wr()*8,W-12,y-4+wr()*8);g.strokeStyle=i%3===0?'#d0c59a0c':'#101b1220';g.lineWidth=.5+wr()*.9;g.stroke();}for(let i=1;i<5;i++){const y=70+i*(H-80)/5;line(g,12,y,W-12,y-2,'#1c281a4a',1);line(g,12,y+2,W-12,y,'#c7bf8a0c',1);}g.restore();
    g.save();g.globalAlpha=.045;g.translate(W*.15,30);g.transform(1,.1,-.35,1,0,0);for(let i=0;i<4;i++)for(let j=0;j<4;j++){g.fillStyle='#fff5c4';g.fillRect(i*65,j*70,55,58);}g.restore();
    if(!L.mobile){const n=L.note;g.save();g.translate(n.x,n.y);g.rotate(-.07);g.shadowColor='#12200f55';g.shadowBlur=15;g.shadowOffsetY=6;g.fillStyle='#d6c79e';pathRound(g,0,0,n.w,n.h,2);g.fill();g.shadowColor='transparent';g.fillStyle='#766c4d';g.font='11px '+serif;g.fillText('外公的手账',16,23);line(g,15,33,n.w-15,33,'#9e8d6455');g.fillStyle='#4e5038';g.font='17px '+serif;g.fillText('酱油倒多了咸。',16,63);g.font='15px '+serif;g.fillText('顺着一个方向搅，',16,91);g.fillText('馅才不会散。',16,115);g.fillStyle='#b84738';g.fillRect(n.w-35,n.h-25,18,15);g.fillStyle='#f3ebd8';g.font='11px '+serif;g.fillText('林',n.w-32,n.h-13);g.restore();}
    // Two scallions and a folded kitchen towel, kept outside the play area.
    if(!L.mobile){g.save();g.translate(W*.77,H*.91);g.rotate(-.27);for(let j=0;j<3;j++){line(g,j*8,0,92+j*6,-11,'#9caa7370',5);line(g,j*8,0,j*8-23,2,'#e2d5ad88',4);}g.restore();}
    const light=g.createRadialGradient(W*.35,H*.32,5,W*.4,H*.4,W*.65);light.addColorStop(0,'#ffebbd0d');light.addColorStop(1,'#0c160e33');g.fillStyle=light;g.fillRect(0,70,W,H-70);
  }
  function addParticles(x,y,count,color,force=1){for(let i=0;i<count&&particles.length<85;i++){const a=random()*TAU,s=(10+random()*45)*force;particles.push({x,y,vx:Math.cos(a)*s,vy:Math.sin(a)*s-14,life:.3+random()*.6,max:.9,r:1+random()*2.7,color});}}
  function updatePhase(){if(completed)return;let next=soy<.20?'soy':wine<.20?'wine':'stir';if(cwAngle>=TAU*3)next='ready';phase=next;stageEl.textContent=next==='soy'?'落一点酱香':next==='wine'?'添一缕酒香':next==='ready'?'这一碗，快抱住了':'顺着一个方向搅';radio.dataset.singing=String(next==='stir'||next==='ready');
    if(next==='stir'&&!shownStir){shownStir=true;say('顺着一个方向搅，馅才不会散。','stir',4);}
  }
  function pourControl(kind){const amount=kind==='soy'?soy:wine,low=kind==='soy'?.42:.40,high=kind==='soy'?.58:.65;return amount<low?.58:amount<high?lerp(.58,.24,(amount-low)/(high-low)):.16;}
  function dose(kind,amount){if(completed)return;const before=kind==='soy'?soy:wine;if(kind==='soy')soy=clamp(soy+amount,0,1.2);else wine=clamp(wine+amount,0,1.2);const actual=(kind==='soy'?soy:wine)-before;if(actual>0){liquidRipple=Math.min(1,liquidRipple+.12);swash=.5;const a=kind==='soy'?-1.1:-.4;addParticles(L.cx+Math.cos(a)*L.r*.52,L.cy+Math.sin(a)*L.r*.52,2,kind==='soy'?'#7b482b':'#c9a24c',.6);}
    if(soy>.78&&!soyWarned){soyWarned=true;record('soyOver');say('酱油倒多了咸——加点肉馅，还救得回来。','soyOver',4);}
    if(wine>.85&&!wineWarned){wineWarned=true;record('wineOver');say('酒香有点热情了，添一勺肉馅吧。','wineOver',4);}
    updatePhase();reconcile();
  }
  function rescue(){if(completed)return;const hadOver=soy>.78||wine>.85;soy*=.8;wine*=.8;bind*=.94;rescueCount++;record('addFilling',true);squash=.8;swash=.9;addParticles(L.cx,L.cy-L.r*.1,20,'#cf9580',1.1);sound.tone(210,.14,'triangle',.20);say(hadOver?'这一勺添进去，深浅又回来了。':'多添一勺，咱们就多包一只。','rescue'+rescueCount,3);reconcile();updatePhase();finishReady=cwAngle>=TAU*3;settleAt=finishReady?elapsed+2.5:null;finishStamp.hidden=!finishReady||!!(pointer||keyboardAction);}
  function resetReverse(){reverseTime=0;reverseAngle=0;reversePenalty=0;}
  function applyAngle(delta,dt){if(completed||!Number.isFinite(delta)||dt<=0)return;const prev=cwAngle;lastAction=elapsed;idleHint=false;velocity=lerp(velocity,clamp(delta/dt,-12,12),.4);swirl+=delta*(.44+.28*bind);squash=Math.min(1,squash+Math.abs(delta)*.24);
    if(delta>0){cwAngle+=delta;bind=clamp(bind+delta/TAU/3);if(cwAngle>=TAU*3&&!completed){finishReady=true;finishStamp.hidden=!!(pointer||keyboardAction);settleAt=elapsed+2.5;}if(elapsed-lastReverseClock>.18)resetReverse();
      const k=Math.floor(cwAngle/(Math.PI/3));if(k>lastGrainTone){lastGrainTone=k;sound.tone(180+bind*220,.065,'sine',.09);if(!reduced)addParticles(L.cx+Math.cos(swirl)*L.r*.65,L.cy+Math.sin(swirl)*L.r*.55,2,'#a7b68a',.4);}
    }else if(delta<0){reverseTime+=Math.min(dt,.1);reverseAngle+=-delta;lastReverseClock=elapsed;
      if(reverseTime>=.3+assist*.15&&reverseAngle>=(35+assist*12)*Math.PI/180&&reversePenalty<.12){const penalty=Math.min(.06,.12-reversePenalty);bind=clamp(bind-penalty);reversePenalty+=penalty;reverseCount++;record('reverseMix');sound.tone(130,.12,'triangle',.11);swash=1;say('反着搅，馅松开啦。顺回来，它还肯抱团。','reverse',3);reverseTime=0;reverseAngle=0;}
    }
    if(bind>.65&&!shownBind){shownBind=true;say('看，散着的肉馅，开始抱住彼此了。','bind',3);}
    if(prev<TAU*3&&cwAngle>=TAU*3){announcer.textContent='搅打已完成，可以继续调整，或收好这一碗。';say('有劲儿了。再看一眼，收好这一碗。','ready',3);finishReady=true;}
    updatePhase();reconcile();
  }
  function sample(p,now){const dx=p.x-L.cx,dy=p.y-L.cy,r=Math.hypot(dx,dy)/L.r;const min=.25-assist*.07,max=.85+assist*.10;
    if(r<min||r>max){lastPointerSample=null;return;}
    const next={x:p.x,y:p.y,a:Math.atan2(dy,dx),at:now};if(!lastPointerSample){lastPointerSample=next;return;}
    const dist=Math.hypot(next.x-lastPointerSample.x,next.y-lastPointerSample.y),dt=(now-lastPointerSample.at)/1000;
    if(dt>.15||dist>L.r*.35){lastPointerSample=next;return;}if(dist<3)return;
    const delta=angularDelta(next.a,lastPointerSample.a);lastPointerSample=next;if(Math.abs(delta)>.48)return;applyAngle(delta,Math.max(.004,dt));
  }
  function hit(p){if(!L)return null;for(const kind of ['soy','wine']){const b=L[kind],ww=L.mobile?42:48,hh=L.mobile?66:77;if(Math.abs(p.x-b.x)<ww&&Math.abs(p.y-b.y)<hh)return kind;}
    if(Math.hypot((p.x-L.rescue.x)/1.15,p.y-L.rescue.y)<(L.mobile?29:47))return 'rescue';
    if(Math.hypot(p.x-L.cx,p.y-L.cy)<L.r*.95)return 'stir';return null;
  }
  function point(e){const b=canvas.getBoundingClientRect();return {x:(e.clientX-b.left)*W/b.width,y:(e.clientY-b.top)*H/b.height};}
  function down(e){if(disposed||completed||reading||pointer||keyboardAction||e.button>0)return;e.preventDefault();sound.unlock();const p=point(e),kind=hit(p);if(!kind)return;if(finishReady){finishReady=false;finishStamp.hidden=true;}canvas.focus({preventScroll:true});const at=performance.now();pointer={id:e.pointerId,kind,start:at,startElapsed:elapsed,x:p.x,y:p.y,startX:p.x,startY:p.y,held:false,poured:0};lastAction=elapsed;idleHint=false;settleAt=null;lastPointerSample=null;try{canvas.setPointerCapture(e.pointerId);}catch{}
    if(kind==='stir')sample(p,at);if(kind==='rescue')rescue();
  }
  function move(e){hover=point(e);if(!pointer||e.pointerId!==pointer.id)return;e.preventDefault();pointer.x=hover.x;pointer.y=hover.y;if(pointer.kind==='stir')sample(hover,performance.now());}
  function releaseInput(cancelled=false,event=null){if(event&&pointer&&event.pointerId!==pointer.id)return;const p=pointer;pointer=null;lastPointerSample=null;resetReverse();keyboardAction=null;velocity*=.65;
    if(p){if(!cancelled&&!completed&&(p.kind==='soy'||p.kind==='wine')&&!p.held&&elapsed-p.startElapsed<=.19&&Math.hypot(p.x-p.startX,p.y-p.startY)<=10){dose(p.kind,.08);sound.tone(p.kind==='soy'?410:610,.09,'sine',.16);}
      try{if(canvas.hasPointerCapture(p.id))canvas.releasePointerCapture(p.id);}catch{}
    }if(!completed&&cwAngle>=TAU*3){finishReady=true;finishStamp.hidden=false;settleAt=elapsed+2.5;} sound.setFlow(false,0,true);
  }
  function metrics(){return {version:2,step:'filling',craftBonus:bonus,quality:quality||grade(),cultureSeen:shownStir?['yueju']:[],soyDose:round(soy),wineDose:round(wine),fillingBind:round(bind),fillingColor:colorMix('CF8E7B','855D4B',clamp(soy/.9)),fillingLoose:round(1-bind),freeLiquid:round(clamp((wine-.65)/.55)),seasoningSalty:round(clamp((soy-.58)/.62)),salty:soy>.78,stirClockwiseTurns:round(cwAngle/TAU),reverseMixCount:reverseCount,rescueCount,activeSeconds:round(realActive),events:events.map(e=>({...e})),renderSeed:7281};}
  function grade(){const pad=assist*.06;if(soy>=.42-pad&&soy<=.58+pad&&wine>=.40-pad&&wine<=.65+pad&&bind>=.85-assist*.04)return '惊艳';if(soy>=.25-pad&&soy<=.78+pad&&wine>=.20-pad&&wine<=.85+pad&&bind>=.65-assist*.04)return '合格';return '普通';}
  function finish(){if(completed||disposed||reading)return;completed=true;finishReady=false;finishStamp.hidden=true;settleAt=null;quality=grade();phase='done';sound.setFlow(false,0,true);sound.finish();stageEl.textContent='馅香，留在这一碗里';root.querySelector('[data-quality]').textContent=quality+' · 这一碗调好了';root.querySelector('[data-result-title]').textContent=quality==='惊艳'?'这股劲儿，刚刚好。':quality==='合格'?'一碗馅，也有了脾气。':'做歪的，也会教人。';root.querySelector('[data-result-copy]').textContent=soy>.78?'酱油有点热情，下一笼让它少说两句。':wine>.85?'水光多了一点，下一回少添一口酒。':bind<.65?'还有些松散，下一回再顺着多搅一会儿。':'样子像了……可还差一点外公的味道。';root.querySelector('.slx-result').hidden=false;
    if(rescueCount&&soy<=.78&&wine<=.85)say('刚才添的那勺肉，真把这一碗救回来啦。','finish',999);else say(quality==='惊艳'?'这一碗，已经认得你的手了。':'第一回嘛，手记住的，比手账还多一点。','finish',999);
    announcer.textContent='调馅完成，品质：'+quality;
    if(!completionSent){completionSent=true;const result=metrics();const deliver=()=>{completionTimer=null;if(disposed)return;try{if(typeof onComplete==='function')onComplete(quality,result);}catch(err){console.error('onComplete callback failed:',err);}};if(finishDelay>0)completionTimer=window.setTimeout(deliver,finishDelay);else deliver();}
  }
  function setMuted(value){sound.setMuted(value);mute.setAttribute('aria-pressed',String(sound.muted));mute.setAttribute('aria-label',sound.muted?'开启声音':'静音');root.querySelector('[data-mute]').textContent=sound.muted?'声音关':'声音开';root.querySelector('[data-sound]').setAttribute('d',sound.muted?'m16 9 5 6m0-6-5 6':'M15 8c2 2 2 6 0 8m3-11c4 4 4 10 0 14');}
  listen(canvas,'pointerdown',down);listen(canvas,'pointermove',move);listen(canvas,'pointerup',e=>releaseInput(false,e));listen(canvas,'pointercancel',e=>releaseInput(true,e));listen(canvas,'lostpointercapture',e=>{if(pointer&&e.pointerId===pointer.id)releaseInput(true,e);});
  listen(canvas,'contextmenu',e=>e.preventDefault());listen(canvas,'pointerleave',()=>{hover=null;});
  listen(mute,'click',()=>{sound.unlock();setMuted(!sound.muted);});
  function closeYueju(){if(!reading)return;reading=false;yuejuBackdrop.hidden=true;radio.setAttribute('aria-expanded','false');canvas.focus({preventScroll:true});lastFrame=performance.now();}
  listen(radio,'click',()=>{if(reading)return;releaseInput(true);reading=true;settleAt=finishReady?elapsed+2.5:null;yuejuBackdrop.hidden=false;radio.setAttribute('aria-expanded','true');yuejuClose.focus({preventScroll:true});sound.setFlow(false,0,true);});
  listen(yuejuClose,'click',closeYueju);
  listen(yuejuBackdrop,'click',e=>{if(e.target===yuejuBackdrop)closeYueju();});
  listen(yuejuBackdrop,'keydown',e=>{if(e.key==='Escape'){e.preventDefault();e.stopPropagation();closeYueju();return;}if(e.key!=='Tab')return;const focusable=[yuejuClose],first=focusable[0];if(e.shiftKey&&document.activeElement===first){e.preventDefault();first.focus();}else if(!e.shiftKey&&document.activeElement===first){e.preventDefault();first.focus();}});
  listen(finishStamp,'click',finish);
  listen(window,'blur',()=>releaseInput(true));listen(document,'visibilitychange',()=>{if(document.hidden)releaseInput(true);lastFrame=performance.now();});
  listen(canvas,'blur',()=>releaseInput(true));
  listen(canvas,'keydown',e=>{const key=e.key.toLowerCase();if(!['s','w','r','arrowright','arrowleft'].includes(key)||completed||reading||pointer)return;e.preventDefault();sound.unlock();if(key==='r'){if(!e.repeat)rescue();return;}if(keyboardAction)return;finishReady=false;finishStamp.hidden=true;keyboardAction={kind:key==='s'?'soy':key==='w'?'wine':'stir',startElapsed:elapsed,key,dir:key==='arrowleft'?-1:1,held:false};settleAt=null;lastAction=elapsed;});
  listen(window,'keyup',e=>{if(!keyboardAction||e.key.toLowerCase()!==keyboardAction.key)return;const action=keyboardAction;keyboardAction=null;if((action.kind==='soy'||action.kind==='wine')&&!action.held&&elapsed-action.startElapsed<=.19)dose(action.kind,.08);if(cwAngle>=TAU*3){finishReady=true;finishStamp.hidden=false;settleAt=elapsed+2.5;}});
  const ro=typeof ResizeObserver!=='undefined'?new ResizeObserver(resize):null;if(ro)ro.observe(canvas);else listen(window,'resize',resize);

  function bottlePose(kind){
    const base=L[kind],scale=L.mobile?.77:1,isSoy=kind==='soy',tilt=isSoy?.9:.7;
    // Both bottles approach from the right: the neck must turn left, into the bowl.
    const angle=-bottleTilt[kind]*tilt,landing={x:L.cx+L.r*(L.mobile?.18:.68),y:L.cy+L.r*(isSoy?-.42:.64)};
    // At full tilt the mouth stays outside and above the landing point at every viewport size.
    const target={x:landing.x+scale*66*Math.sin(tilt)+L.r*.24,y:landing.y+scale*66*Math.cos(tilt)-L.r*.35},slide=bottleApproach[kind];
    const p={x:lerp(base.x,target.x,slide),y:lerp(base.y,target.y,slide)};
    return {p,base,scale,angle,slide,landing,point(x,y){const c=Math.cos(angle),s=Math.sin(angle);return{x:p.x+scale*(x*c-y*s),y:p.y+scale*(x*s+y*c)};}};
  }
  function drawBottle(kind,t){const pose=bottlePose(kind),{p,scale,angle:tilt}=pose,isSoy=kind==='soy',amount=isSoy?soy:wine;
    const hint=!completed&&!pointer&&((phase==='soy'&&isSoy)||(phase==='wine'&&!isSoy));
    ctx.save();ctx.translate(p.x,p.y);ctx.scale(scale,scale);ctx.rotate(tilt);
    if(hint){ctx.strokeStyle='#e6c678'+Math.round((.25+.20*Math.sin(t*2))*255).toString(16).padStart(2,'0');ctx.lineWidth=1.1;ctx.setLineDash([3,5]);ellipse(ctx,0,5,56,83,null,ctx.strokeStyle);ctx.setLineDash([]);}
    ctx.shadowColor='#17231277';ctx.shadowBlur=14;ctx.shadowOffsetY=7;
    const ceramic=ctx.createLinearGradient(-37,0,37,0);ceramic.addColorStop(0,isSoy?'#d5caa9':'#a8b391');ceramic.addColorStop(.3,isSoy?'#f0e6c9':'#d6d9b3');ceramic.addColorStop(1,isSoy?'#b8af91':'#809372');
    ctx.beginPath();ctx.moveTo(-15,-66);ctx.lineTo(15,-66);ctx.lineTo(17,-41);ctx.bezierCurveTo(18,-27,35,-25,36,-9);ctx.lineTo(35,49);ctx.quadraticCurveTo(33,62,20,63);ctx.lineTo(-20,63);ctx.quadraticCurveTo(-36,61,-36,49);ctx.lineTo(-36,-9);ctx.bezierCurveTo(-35,-27,-18,-27,-17,-41);ctx.closePath();ctx.fillStyle=ceramic;ctx.fill();ctx.shadowColor='transparent';
    ellipse(ctx,0,-65,14,3,isSoy?'#553b29':'#677150','#e8dfbb',1.2);
    ctx.save();ctx.globalAlpha=1-clamp(bottleTilt[kind]*4);ctx.fillStyle=isSoy?'#9e4534':'#7c6742';pathRound(ctx,-19,-77,38,18,4);ctx.fill();for(let i=0;i<5;i++)line(ctx,-13+i*6,-74,-13+i*6,-62,'#efc89733',1);ctx.restore();
    ctx.save();pathRound(ctx,-28,-17,56,61,3);ctx.clip();ctx.fillStyle=isSoy?'#ad4938':'#e7d4a0';ctx.fillRect(-28,-17,56,61);ctx.strokeStyle=isSoy?'#f2d2ab55':'#a38d5555';ctx.strokeRect(-24,-13,48,53);ctx.fillStyle=isSoy?'#f3ebd8':'#4c5437';ctx.font='23px '+serif;ctx.textAlign='center';ctx.fillText(isSoy?'酱':'料',0,9);ctx.fillText(isSoy?'油':'酒',0,33);ctx.restore();
    line(ctx,-22,-34,-25,-24,'#ffffff55',2);ctx.restore();
    // Keep dose marks upright at the bottle's resting place while it approaches the bowl.
    ctx.save();ctx.translate(p.x,p.y);ctx.scale(scale,scale);
    const bx=(L.mobile?42:53),by=-31,barH=L.mobile?59:75;ctx.fillStyle='#16211166';pathRound(ctx,bx-2,by,5,barH,2);ctx.fill();ctx.fillStyle=amount>(isSoy?.78:.85)?'#d29564':'#d1a44e';pathRound(ctx,bx-2,by+barH*(1-clamp(amount/1.2)),5,Math.max(1,barH*clamp(amount/1.2)),2);ctx.fill();
    const low=isSoy?.42:.40,high=isSoy?.58:.65;for(const v of [low,high])line(ctx,bx-7,by+barH*(1-v/1.2),bx+8,by+barH*(1-v/1.2),'#e9d3a1',1.2);
    ctx.textAlign='center';ctx.fillStyle='#e5dcc0';ctx.font=(L.mobile?'11px ':'12px ')+serif;ctx.fillText(isSoy?'酱香':'酒香',0,89);
    if(bottleTilt[kind]>.02){ctx.save();ctx.globalAlpha=clamp(bottleTilt[kind]*4);ctx.translate(29,55);ctx.rotate(-.2);ctx.fillStyle=isSoy?'#9e4534':'#7c6742';pathRound(ctx,-15,-6,30,12,3);ctx.fill();for(let i=0;i<5;i++)line(ctx,-10+i*5,-4,-10+i*5,4,'#efc89755',1);ctx.restore();}ctx.restore();
    if(hint&&!reduced){const k=.5+.5*Math.sin(t*2.5);ctx.beginPath();ctx.arc(p.x+21*scale,p.y+23*scale,7+k*4,0,TAU);ctx.strokeStyle='#f7ebc2aa';ctx.lineWidth=1;ctx.stroke();ellipse(ctx,p.x+21*scale,p.y+23*scale,3,3,'#f3ebd8bb');}
  }
  function drawRescue(t){const p=L.rescue,scale=L.mobile?.67:1,over=soy>.78||wine>.85;ctx.save();ctx.translate(p.x,p.y);ctx.rotate(-.12);ctx.scale(scale,scale);ctx.shadowColor='#15211088';ctx.shadowBlur=12;ctx.shadowOffsetY=6;ellipse(ctx,0,0,54,39,'#b3b698');ctx.shadowColor='transparent';ellipse(ctx,0,-3,51,36,'#e6dcc1');ellipse(ctx,0,-4,43,28,'#c6c4a4');
    for(let i=0;i<13;i++){const a=i*2.4,r=Math.sqrt((i+.5)/13)*29;ellipse(ctx,Math.cos(a)*r,Math.sin(a)*r*.65-4,11,7,i%3?'#c9957f':'#dbab8d');}
    ctx.restore();if(over&&!completed){ctx.save();ctx.setLineDash([3,5]);ellipse(ctx,p.x,p.y,scale*64,scale*47,null,'#d7b772aa',1.3);ctx.setLineDash([]);const a=t*2.5;ctx.fillStyle='#f0d6a2';ctx.beginPath();ctx.moveTo(p.x+scale*65+Math.sin(a)*4,p.y);ctx.lineTo(p.x+scale*74+Math.sin(a)*4,p.y-5);ctx.lineTo(p.x+scale*74+Math.sin(a)*4,p.y+5);ctx.fill();ctx.restore();}
    ctx.textAlign='center';ctx.fillStyle='#e3d8b9';ctx.font=(L.mobile?'11px ':'12px ')+serif;ctx.fillText('添一勺肉',p.x,p.y+scale*51+10);
  }
  function drawBowl(t){const {cx,cy,r}=L;const wobble=reduced?0:Math.sin(t*11)*squash*.008;ctx.save();ctx.translate(cx,cy);ctx.rotate(wobble);ctx.scale(1+squash*.012,1-squash*.01);
    ctx.shadowColor='#13201099';ctx.shadowBlur=r*.13;ctx.shadowOffsetY=r*.075;ellipse(ctx,0,r*.065,r*1.075,r*1.035,'#bcc4a4');ctx.shadowColor='transparent';
    const rim=ctx.createRadialGradient(-r*.2,-r*.5,r*.1,0,0,r*1.08);rim.addColorStop(0,'#faf2df');rim.addColorStop(.85,'#e9dfc5');rim.addColorStop(1,'#b8c3a3');ellipse(ctx,0,0,r*1.06,r*1.025,rim);
    ellipse(ctx,0,0,r*1.01,r*.977,null,'#5a7c68',r*.018);ellipse(ctx,0,0,r*.967,r*.937,null,'#6f8f7280',r*.005);
    for(let i=0;i<16;i++){const a=i*TAU/16;ctx.save();ctx.translate(Math.cos(a)*r*.995,Math.sin(a)*r*.964);ctx.rotate(a+Math.PI/2);ctx.strokeStyle='#5e806caa';ctx.lineWidth=r*.006;ctx.beginPath();ctx.moveTo(-r*.015,0);ctx.quadraticCurveTo(0,-r*.02,r*.015,0);ctx.stroke();ctx.restore();}
    const inside=ctx.createRadialGradient(-r*.23,-r*.3,r*.12,0,0,r*.9);inside.addColorStop(0,'#ded5b7');inside.addColorStop(.75,'#c5c4a4');inside.addColorStop(1,'#94a487');ellipse(ctx,0,0,r*.91,r*.88,inside);
    ctx.save();ellipse(ctx,0,0,r*.875,r*.846,'#afaf8c');ctx.clip();
    const fillingColor=colorMix('CF8E7B','855D4B',clamp(soy/.9));
    const water=clamp((wine-.35)/.85)*.6;const juice=ctx.createRadialGradient(0,0,0,0,0,r*.86);juice.addColorStop(0,fillingColor);juice.addColorStop(.78,colorMix('A86C54','795137',soy*.7));juice.addColorStop(1,water>.25?'#967d4e':'#9b8c5f');ctx.beginPath();for(let i=0;i<=72;i++){const a=i/72*TAU;const rr=r*(.81+(1-displayBind)*(.023*Math.sin(a*9+swirl)+.019*Math.sin(a*15-swirl)));const x=Math.cos(a)*rr,y=Math.sin(a)*rr*.94;if(i===0)ctx.moveTo(x,y);else ctx.lineTo(x,y);}ctx.closePath();ctx.shadowColor='#69462c55';ctx.shadowBlur=r*.035;ctx.shadowOffsetY=r*.02;ctx.fillStyle=juice;ctx.fill();ctx.shadowColor='transparent';
    const b=displayBind;
    const mound=ctx.createRadialGradient(-r*.12,-r*.24,r*.025,0,0,r*.77);mound.addColorStop(0,'rgba(245,202,175,.28)');mound.addColorStop(.46,'rgba(222,153,129,.16)');mound.addColorStop(1,'rgba(99,62,48,.09)');ellipse(ctx,-r*.015,-r*.035,r*.69,r*.59,mound);
    for(const fiber of fibers){const a=fiber.a+swirl*(.25+.65*b),rr=fiber.r*(1-b*.10),x=Math.cos(a)*rr*r,y=Math.sin(a)*rr*r*.94,span=fiber.len*r*(.76+b*.35),dx=-Math.sin(a+fiber.lean)*span,dy=Math.cos(a+fiber.lean)*span*.66,shade=fiber.tone>.63?'rgba(246,199,170,.17)':'rgba(96,59,48,.12)';ctx.beginPath();ctx.moveTo(x-dx*.56,y-dy*.56);ctx.quadraticCurveTo(x+dy*.24,y-dx*.23,x+dx*.50,y+dy*.50);ctx.strokeStyle=shade;ctx.lineWidth=.45+fiber.tone*.65;ctx.lineCap='round';ctx.stroke();}
    // Independent granules increasingly follow one elastic body as binding grows.
    for(const grain of grains){const freeA=grain.a+swirl*(.25+.7*grain.r),boundA=grain.a+swirl*.7;const a=lerp(freeA,boundA,b);const rr=grain.r*(1-b*.09);const jitter=(1-b)*Math.sin(t*2+grain.phase)*swash*2;const x=Math.cos(a)*rr*r+jitter,y=Math.sin(a)*rr*r*.94;const size=grain.size*r/180;
      ctx.save();ctx.translate(x,y);ctx.rotate(a+b*.8);ctx.scale(.75+grain.stretch*.25,.60+grain.stretch*.28);const v=grain.tone*.26;ctx.fillStyle=colorMix(grain.tone>.65?'E7B29B':'B97863',soy>.75?'77523D':'A66D58',clamp(soy*.55+v));ctx.beginPath();ctx.moveTo(-size*.90,-size*.12);ctx.bezierCurveTo(-size*1.04,-size*.53,-size*.57,-size*.78,-size*.23,-size*.58);ctx.bezierCurveTo(size*.08,-size*.94,size*.53,-size*.79,size*.57,-size*.43);ctx.bezierCurveTo(size*1.02,-size*.14,size*.80,size*.24,size*.43,size*.33);ctx.bezierCurveTo(size*.52,size*.72,size*.07,size*.84,-size*.18,size*.55);ctx.bezierCurveTo(-size*.52,size*.87,-size*.99,size*.45,-size*.90,-size*.12);ctx.fill();if(grain.tone>.58){line(ctx,-size*.36,-size*.31,size*.04,-size*.38,'#f6d8ba55',size*.15);line(ctx,size*.10,-size*.36,size*.36,-size*.29,'#f6d8ba30',size*.10);}ctx.restore();
    }
    if(b>.17){ctx.lineCap='round';for(let i=0;i<7;i++){const a=i*TAU/7+swirl*.42,inner=r*(.13+i*.045),outer=r*(.34+i*.048),sx=Math.cos(a)*inner,sy=Math.sin(a)*inner*.92,ex=Math.cos(a+.6)*outer,ey=Math.sin(a+.6)*outer*.92;ctx.beginPath();ctx.moveTo(sx,sy);ctx.bezierCurveTo(sx+Math.cos(a+1)*r*.12,sy+Math.sin(a+1)*r*.12,ex-Math.cos(a+.8)*r*.09,ey-Math.sin(a+.8)*r*.09,ex,ey);ctx.strokeStyle=i%3===0?'rgba(120,77,57,'+(.045+b*.12)+')':'rgba(243,192,159,'+(.035+b*.09)+')';ctx.lineWidth=r*(.003+b*.0035);ctx.stroke();}}
    if(b>.55){ctx.save();ctx.globalAlpha=(b-.5)*.37;ctx.strokeStyle='#f6d0ad';ctx.lineWidth=r*.0052;ctx.lineCap='round';for(let i=0;i<5;i++){const a=swirl*.5+i*1.17,s=r*(.16+i*.015),e=r*(.47+i*.025);ctx.beginPath();ctx.moveTo(Math.cos(a)*s,Math.sin(a)*s*.91);ctx.bezierCurveTo(Math.cos(a+.4)*e*.66,Math.sin(a+.4)*e*.60,Math.cos(a+.22)*e*.84,Math.sin(a+.22)*e*.88,Math.cos(a+.52)*e,Math.sin(a+.52)*e*.91);ctx.stroke();}ctx.restore();}
    for(const herb of herbs){const a=herb.a+swirl*(.3+.4*b);const x=Math.cos(a)*herb.r*r,y=Math.sin(a)*herb.r*r*.94;ctx.save();ctx.translate(x,y);ctx.rotate(a+herb.rot);ctx.fillStyle='#587447';pathRound(ctx,-herb.len*r/220,-r*.008,herb.len*r/110,r*.022,r*.006);ctx.fill();line(ctx,-2,-1,3,-1,'#a0ae6d',.8);ctx.restore();}
    if(water>.12){ctx.strokeStyle='rgba(237,207,140,'+water*.8+')';ctx.lineWidth=r*.014;for(let i=0;i<4;i++){ctx.beginPath();ctx.ellipse(0,0,r*.81,r*.78,0,i*1.4+swirl*.08,i*1.4+.7+swirl*.08);ctx.stroke();}}
    if(liquidRipple>.03){ctx.globalAlpha=liquidRipple*.4;ellipse(ctx,r*.2,-r*.25,r*(.15+(1-liquidRipple)*.25),r*(.13+(1-liquidRipple)*.23),null,'#e7c999',1.5);ctx.globalAlpha=1;}
    ctx.restore();
    // Three discreet curves on porcelain show the established direction and progress.
    for(let i=0;i<3;i++){const progress=clamp(cwAngle/TAU-i),a=-2.34+i*.37;ctx.beginPath();ctx.arc(0,0,r*.94,a,a+.23);ctx.strokeStyle=progress>=1?'#d1a44e':'#667e644a';ctx.lineWidth=r*.018;ctx.lineCap='round';ctx.stroke();}
    ctx.restore();
    const guiding=!completed&&!pointer&&(phase==='stir'||phase==='ready'||elapsed-lastAction>3&&soy>.1&&wine>.1);if(guiding)drawGuide(t);
    if(completed&&!L.mobile){ctx.save();ctx.textAlign='center';ctx.fillStyle='#e6d3a8';ctx.font='15px '+serif;ctx.fillText('馅香有了，下一步就能包了。',cx,cy+r*1.28);ctx.restore();}
  }
  function drawGuide(t){const {cx,cy,r}=L;const a=reduced?-.7:t*.85;ctx.save();ctx.translate(cx,cy);ctx.strokeStyle='#f0d494aa';ctx.lineWidth=1.5;ctx.setLineDash([4,7]);ctx.beginPath();ctx.arc(0,0,r*.65,a-1.6,a);ctx.stroke();ctx.setLineDash([]);const x=Math.cos(a)*r*.65,y=Math.sin(a)*r*.65;ctx.translate(x,y);ctx.rotate(a+Math.PI/2);ctx.beginPath();ctx.moveTo(-7,-4);ctx.lineTo(0,0);ctx.lineTo(-7,4);ctx.stroke();ctx.restore();if(!reduced){ellipse(ctx,cx+Math.cos(a-1)*r*.65,cy+Math.sin(a-1)*r*.65,5,5,'#f3ebd866');}}
  function drawRadioWaves(t){if(!(phase==='stir'||phase==='ready')||cwAngle<.35)return;const {x,y}=L.radio,pulse=reduced?.75:.68+.32*Math.sin(t*2.2);ctx.save();ctx.translate(x,y);ctx.strokeStyle='#e7cc8c';ctx.lineWidth=1.15;ctx.lineCap='round';for(let i=0;i<3;i++){const start=-.73-i*.04,end=.73+i*.04,rx=9+i*4+(!reduced?Math.sin(t*2.2+i*.3)*1.8:0);ctx.globalAlpha=(.28-i*.055)*pulse;ctx.beginPath();ctx.ellipse(-1,0,rx,8+i*2,0,start,end);ctx.stroke();}ctx.globalAlpha=.78;ellipse(ctx,-1,0,1.7,1.7,'#ead8af');ctx.restore();}
  function drawChopsticks(){if(!L)return;const active=pointer&&pointer.kind==='stir';let tx=active?pointer.x:L.cx+L.r*.22,ty=active?pointer.y:L.cy+L.r*.1;
    const dx=tx-L.cx,dy=ty-L.cy,dist=Math.hypot(dx,dy),max=L.r*.82;if(dist>max){tx=L.cx+dx/dist*max;ty=L.cy+dy/dist*max;}
    const endX=L.mobile?L.cx+L.r*.95:L.cx+L.r*1.29,endY=L.cy+L.r*1.37;ctx.save();ctx.lineCap='round';for(let i=0;i<2;i++){const off=(i-.5)*8;line(ctx,tx+off,ty+2,endX+off*1.3,endY,'#1a251c44',6);const grad=ctx.createLinearGradient(tx,ty,endX,endY);grad.addColorStop(0,'#c4a46a');grad.addColorStop(.55,'#a0804d');grad.addColorStop(1,'#d0b47d');line(ctx,tx+off,ty,endX+off*1.3,endY-2,grad,4.3);line(ctx,endX+off*1.3-3,endY-11,endX+off*1.3+1,endY-15,'#72523e',1.4);}ctx.restore();
  }
  function drawPour(t){const action=pointer||keyboardAction;if(!action||!['soy','wine'].includes(action.kind)||!action.held||bottleTilt[action.kind]<.85||bottleApproach[action.kind]<.9||completed||reading)return;const kind=action.kind,pose=bottlePose(kind),start=pose.point(0,-66),sx=start.x,sy=start.y,ex=pose.landing.x,ey=pose.landing.y,c1x=sx+(ex-sx)*.28,c1y=sy+(ey-sy)*.12,c2x=ex+(ex-sx)*.09,cy=ey-(sy-ey)*.18,ease=pourControl(kind),base=kind==='soy'?'#87613d':'#dfc385';ctx.save();ctx.beginPath();ctx.moveTo(sx,sy);ctx.bezierCurveTo(c1x,c1y,c2x,cy,ex,ey);ctx.strokeStyle=kind==='soy'?'#69452dcc':'#e3ca8acc';ctx.lineWidth=(kind==='soy'?2.9:3.3)*(.64+ease*.36);ctx.lineCap='round';ctx.shadowColor=base+'55';ctx.shadowBlur=2+ease*3;ctx.stroke();ctx.shadowBlur=0;for(let i=0;i<3;i++){const q=(t*(1.25+ease*.8)+i*.31)%1,u=1-q,x=u*u*u*sx+3*u*u*q*c1x+3*u*q*q*c2x+q*q*q*ex,y=u*u*u*sy+3*u*u*q*c1y+3*u*q*q*cy+q*q*q*ey;ellipse(ctx,x,y,1.35+ease*.55,2.1+ease*.7,base);}ellipse(ctx,ex,ey,3.5+ease*2,2,'#e5c09066');ctx.restore();}
  function drawHintText(){if(completed)return;ctx.save();ctx.textAlign='center';ctx.fillStyle='#ebe0be';ctx.font=(L.mobile?'12px ':'13px ')+serif;const text=pointer&&pointer.kind==='stir'?'顺着搅，馅慢慢有了劲。':phase==='soy'?'按住酱油瓶，落一点酱香。':phase==='wine'?'按住料酒瓶，添一缕酒香。':phase==='ready'?'松手歇一歇，这碗馅就好了。':'沿着碗里的弧线，顺时针搅一搅。';ctx.fillText(text,L.mobile?W*.5:L.cx,H-19);ctx.restore();}
  function tick(now){if(disposed)return;const rawDt=(now-lastFrame)/1000;lastFrame=now;const paused=document.hidden||reading||rawDt>.5;const dt=paused?0:Math.min(rawDt,.05);if(L&&dt){elapsed+=dt;if(!completed&&(pointer||keyboardAction))realActive+=dt;const action=pointer||keyboardAction;
      if(action&&!completed&&(action.kind==='soy'||action.kind==='wine')){const held=elapsed-action.startElapsed;if(held>.18)action.held=true;if(action.held&&bottleApproach[action.kind]>.9&&bottleTilt[action.kind]>.85){const ease=pourControl(action.kind);dose(action.kind,.32*dt*ease);if(Math.floor(held*7)!==Math.floor((held-dt)*7))sound.tone(action.kind==='soy'?370:540,.055,'sine',.07*(.45+ease*.55));}}
      if(keyboardAction&&keyboardAction.kind==='stir'&&!completed)applyAngle(keyboardAction.dir*1.9*dt,dt);
      if(!pointer&&!keyboardAction&&finishReady&&!completed&&settleAt===null){settleAt=elapsed+2.5;finishStamp.hidden=false;}
      if(settleAt!==null&&!pointer&&!keyboardAction&&elapsed>=settleAt)finish();
      if(!action){velocity*=Math.exp(-dt*5);swirl+=velocity*dt*.25;}else if(action.kind!=='stir')velocity*=Math.exp(-dt*5);
      displayBind=lerp(displayBind,bind,1-Math.exp(-dt*7));squash*=Math.exp(-dt*6);swash*=Math.exp(-dt*2);liquidRipple*=Math.exp(-dt*2.5);
      for(const kind of ['soy','wine']){const engaged=!!(action&&action.kind===kind&&action.held);bottleApproach[kind]=lerp(bottleApproach[kind],engaged?1:0,1-Math.exp(-dt*(engaged?8:7.2)));const tiltTarget=engaged?clamp((bottleApproach[kind]-.72)/.24):0;bottleTilt[kind]=lerp(bottleTilt[kind],tiltTarget,1-Math.exp(-dt*12));}
      for(let i=particles.length-1;i>=0;i--){const p=particles[i];p.life-=dt;p.x+=p.vx*dt;p.y+=p.vy*dt;p.vy+=45*dt;if(p.life<=0)particles.splice(i,1);}
      const pouring=!!(action&&action.held&&['soy','wine'].includes(action.kind)&&bottleApproach[action.kind]>.9&&bottleTilt[action.kind]>.85),pourVolume=pouring?(.45+pourControl(action.kind)*.55):1;sound.setFlow(pouring,Math.abs(velocity),completed||paused,pourVolume);
      if(!completed&&!action&&elapsed-lastAction>10&&!idleHint&&elapsed>messageUntil){idleHint=true;say(phase==='stir'?'跟着那道弧线走。手松开，也能接着搅。':'瓶子按久一点，就会慢慢往下倒。','idle',4);}
    }else if(paused)sound.setFlow(false,0,true);
    if(L&&back){ctx.drawImage(back,0,0,W,H);drawRescue(elapsed);drawBowl(elapsed);drawBottle('soy',elapsed);drawBottle('wine',elapsed);drawChopsticks();drawPour(elapsed);drawRadioWaves(elapsed);if(!reduced){for(const p of particles){ctx.globalAlpha=clamp(p.life/p.max);ellipse(ctx,p.x,p.y,p.r,p.r*.65,p.color);}ctx.globalAlpha=1;}drawHintText();}
    raf=requestAnimationFrame(tick);
  }
  resize();raf=requestAnimationFrame(tick);
  return {
    destroy(){if(disposed)return;disposed=true;if(completionTimer!==null)window.clearTimeout(completionTimer);cancelAnimationFrame(raf);releaseInput(true);if(ro)ro.disconnect();for(const off of cleanups)off();sound.destroy();particles.length=0;root.remove();},
    getState(){const m=metrics();return {...m,metrics:m,step:'filling',quality,completed,phase,progress:{clockwiseTurns:round(cwAngle/TAU),bind:round(bind)},paused:document.hidden||reading,layout:L?JSON.parse(JSON.stringify(L)):null,muted:sound.muted,audioAvailable:!sound.failed};},
    setMuted
  };
}
window.mountMinigame=mountMinigame;

// Standalone demo host. Embedding projects need only mountMinigame and its self-contained implementation.
if (document.getElementById("game")) {
const container=document.getElementById('game'),slider=document.getElementById('bonus'),out=document.getElementById('bonusValue'),log=document.getElementById('metricsOutput'),note=document.getElementById('bonusNote');
let instance=null;
function startDemo(){if(instance)instance.destroy();log.textContent='这一碗还在调。完成后，这里会收到 onComplete(quality, metrics)。';instance=mountMinigame(container,{craftBonus:Number(slider.value),onComplete(quality,metrics){log.textContent=JSON.stringify({quality,metrics},null,2);}});window.demoMinigame=instance;}
document.getElementById('resetDemo').addEventListener('click',startDemo);
slider.addEventListener('input',()=>{out.value=slider.value;note.textContent=Number(slider.value)===0?'原始手感 · 改动后重新起一碗':'容错 +'+slider.value+' · 保留真实用量，重新起一碗';});
slider.addEventListener('change',startDemo);window.addEventListener('pagehide',()=>{if(instance)instance.destroy();},{once:true});startDemo();
}
})();
