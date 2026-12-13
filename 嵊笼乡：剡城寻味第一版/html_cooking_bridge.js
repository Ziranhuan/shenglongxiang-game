/* Desktop shell around the original HTML. The craft scene owns all gameplay. */
(() => {
  'use strict';
  const config = window.desktopCraftConfig;
  const prior = window.steamDemo || window.demoMinigame;
  if (typeof prior === 'function') prior();
  else prior?.destroy();
  const host = document.querySelector('#game, #gameMount, #steam-game');
  const originalMain = document.querySelector('main');
  const scene = document.createElement('main');
  scene.id = 'desktop-scene';
  scene.append(host);
  originalMain.style.display = 'none';
  document.body.append(scene);
  const style = document.createElement('style');
  style.textContent = `
    html,body{width:100%;height:100%;margin:0;padding:0;overflow:hidden;background:#1f2421}
    body{display:flex;flex-direction:column}
    #desktop-scene{width:100%;max-width:none;margin:0;padding:0;flex:1;min-height:0;display:flex;flex-direction:column}
    #game,#gameMount{width:100%;height:100%;flex:1;min-height:0;margin:0;border:0;box-shadow:none;display:flex;flex-direction:column;border-radius:0}
    #game > .slx-knead,#game > .slx-wrapper,#game > .slx-minigame,#gameMount > .slx-pleat{height:100%;display:flex;flex-direction:column;border-radius:0;min-height:0}
    #gameMount .scene{flex:1;min-height:0;display:flex;flex-direction:column}
    #game canvas,#gameMount canvas{height:0!important;min-height:0!important;flex:1;flex-shrink:1}
    #gameMount .result{display:none!important}
    #steam-game{width:100%;height:100%;flex:1;min-height:0;display:flex;flex-direction:column}
    #steam-game>.smg{flex:1;min-height:0;display:flex;flex-direction:column;border:0;border-radius:0;box-shadow:none}
    #steam-game .smg-scene{flex:1;min-height:210px;height:auto!important}
    #steam-game .smg-canvas{width:100%;height:100%}
    #steam-game .smg-head{padding:10px 20px}
    #steam-game .smg-story{min-height:69px;padding:10px 20px}
    #steam-game .smg-actions{flex-shrink:0}
    #steam-game .smg-hint{padding-bottom:8px}
    #steam-game .smg.is-complete .smg-primary{display:none}
    #desktop-bar{display:flex;align-items:center;gap:12px;padding:6px 18px;min-height:44px;background:#1f2421;color:#d7c79e;font:13px 'Microsoft YaHei',sans-serif;border-bottom:1px solid #c8b18033}
    #desktop-bar strong{font-weight:400;flex:1}#desktop-bar button{font:inherit;min-height:32px;padding:0 14px;border:1px solid #c4b48b66;border-radius:4px;background:#293429;color:#f3ebd8;cursor:pointer}
    #desktop-bar button.primary{background:#a63e31;border-color:#d49970}#desktop-bar [hidden]{display:none!important}
  `;
  document.head.append(style);
  const bar = document.createElement('nav');
  bar.id = 'desktop-bar';
  bar.innerHTML = '<strong></strong><span id="desktop-quality"></span><button data-action="replay" hidden>再试一次</button><button data-action="continue" class="primary" hidden></button><button data-action="menu">返回主菜单</button>';
  bar.querySelector('strong').textContent = '第一章 · ' + config.stepLabel;
  bar.querySelector('[data-action="continue"]').textContent = config.resultButton;
  document.body.prepend(bar);
  let finished = false, lastSnapshot = '';
  const pending = [];
  let connected = false;
  function send(kind, data) {
    if (!connected) { pending.push([kind, data]); return; }
    return window.pywebview.api.event(kind, data ?? null);
  }
  function connect() {
    if (connected) return;
    connected = true;
    send('ready');
    pending.splice(0).forEach(([kind, data]) => send(kind, data));
  }
  window.addEventListener('pywebviewready', connect);
  if (window.pywebview?.api) connect();
  function snapshot() {
    const state = window.desktopMinigame?.getState?.() || {};
    const metrics = state.metrics || state;
    const serialized = JSON.stringify(metrics);
    if (!finished && serialized !== lastSnapshot) {
      lastSnapshot = serialized;
      send('snapshot', metrics);
    }
  }
  const mount = {knead: 'mountKneadMinigame', filling: 'mountMinigame',
                 wrapper: 'mountWrapperMinigame', pleat: 'mountMinigame',
                 steam: 'mountSteamMinigame'}[config.step];
  try {
    window.desktopMinigame = window[mount](host, {
      craftBonus: config.craftBonus, metrics: config.metrics,
      stepLabel: config.stepLabel, mode: config.step, finishDelay: 650,
      onComplete(quality, metrics) {
        if (finished) return;
        finished = true;
        window.__lastCraftResult = {quality, metrics};
        send('complete', {quality, metrics});
      },
      ...(config.step === 'steam' ? {onProgress(metrics) {
        if (!finished) { lastSnapshot = JSON.stringify(metrics); send('snapshot', metrics); }
      }} : {})
    });
  } catch (error) { send('error', String(error)); return; }
  window.desktopCraftResult = quality => {
    host.querySelector('.smg')?.classList.add('is-complete');
    bar.querySelector('#desktop-quality').textContent = quality + ' · 已收好';
    bar.querySelectorAll('[data-action="replay"],[data-action="continue"]').forEach(el => el.hidden = false);
  };
  bar.addEventListener('click', event => {
    const action = event.target.dataset.action;
    if (!action) return;
    snapshot();
    event.target.disabled = true;
    send(action);
  });
  window.addEventListener('keydown', event => {
    if (event.key === 'Escape' && !event.defaultPrevented) { snapshot(); send('menu'); }
  });
  setInterval(snapshot, 750);
  requestAnimationFrame(() => host.querySelector('canvas')?.focus());
})();
