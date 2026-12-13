/* WebView transport only. The game, drawings, audio and timing stay in the shared module. */
(() => {
  'use strict';
  const config = window.desktopCraftConfig, pending = [];
  let connected = false, sending = Promise.resolve();
  function send(kind, data) {
    if (!connected) { pending.push([kind, data]); return; }
    sending = sending.then(() => window.pywebview.api.event(kind, data ?? null));
    return sending;
  }
  function connect() {
    if (connected) return; connected = true;
    send('ready'); pending.splice(0).forEach(([kind, data]) => send(kind, data));
  }
  window.addEventListener('pywebviewready', connect);
  if (window.pywebview?.api) connect();
  const host = document.getElementById('chapter2-host');
  try {
    const options = {
      data: config.data, progress: config.progress, misses: config.misses,
      onChange(progress, misses) { send('snapshot', { progress, misses: misses ?? config.misses }); },
      onComplete(quality) { send('complete', { quality }); },
      onResolve(accepted, evidence) { send('complete', { accepted, evidence }); },
    };
    window.desktopChapter2Destroy = config.node.type === 'confrontation'
      ? SLXChapter2Games.mountConfrontation(host, config.node, options)
      : SLXChapter2Games.mount(host, config.node, options);
  } catch (error) { send('error', String(error)); }
  document.getElementById('desktop-menu').onclick = () => { window.desktopChapter2Destroy?.(); send('menu'); };
  window.addEventListener('keydown', event => { if (event.key === 'Escape') { window.desktopChapter2Destroy?.(); send('menu'); } });
})();
