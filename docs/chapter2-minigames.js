(function () {
  "use strict";
  const esc = text => String(text ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);
  const copy = value => JSON.parse(JSON.stringify(value));
  const names = ["猪肉", "笋丁", "豆腐", "虾仁", "香菇", "梅干菜", "青菜"];
  const serif = '"STKaiti","KaiTi","Songti SC","SimSun",serif';

  // All pictures and sounds are generated here. This file is shared by Pages and WebView2.
  function ingredientArt(name) {
    const paths = {
      猪肉: '<path d="M22 45Q51 21 84 39L81 74Q47 86 21 68Z" fill="#bc7161"/><path d="M22 45Q51 30 83 40L82 49Q49 45 22 57Z" fill="#f5d6b7"/><path d="M22 59Q48 50 82 52L81 62Q50 61 22 69Z" fill="#efc3a9"/><path d="M34 40Q43 51 35 73M59 35Q69 48 59 77" stroke="#e29d88" stroke-width="3" fill="none"/><path d="M25 44Q51 30 79 39" stroke="#ffe9c7" fill="none"/>',
      笋丁: '<path d="M26 62L47 48L66 57L45 73Z" fill="#f0d891"/><path d="M26 62V77L45 87V73M45 73L66 57V73L45 87" fill="#c9b474" stroke="#e6d49a"/><path d="M49 40L68 28L86 39L67 51Z" fill="#fff0b5"/><path d="M49 40V56L67 67V51M67 51L86 39V56L67 67" fill="#d6bc78" stroke="#f4df9d"/><path d="M24 23L42 28L39 51L19 44Z" fill="#f6e7b0"/><path d="M22 31L40 36M21 37L39 42M55 41L72 36M30 65L43 60" stroke="#bca46d" fill="none"/>',
      豆腐: '<ellipse cx="53" cy="80" rx="38" ry="8" fill="#a7bcb0" opacity=".55"/><path d="M18 37L61 25L86 39L43 53Z" fill="#fff9df"/><path d="M18 37L43 53V79L19 64Z" fill="#e1d9b8"/><path d="M43 53L86 39L85 67L43 79Z" fill="#f1eacd"/><path d="M23 39L42 48L79 38M46 58L78 47" stroke="#fffdf0" stroke-width="2" fill="none"/><g fill="#c6c6a9"><circle cx="53" cy="64" r="1"/><circle cx="68" cy="55" r="1"/><circle cx="34" cy="58" r="1"/><circle cx="75" cy="65" r="1"/></g><path d="M23 78Q18 84 24 85Q29 83 23 78" fill="#d6e2d4"/>',
      虾仁: '<path d="M73 26C39 10 14 43 28 67C39 88 71 78 74 59C76 42 55 35 48 46C40 57 58 68 61 55" fill="none" stroke="#df9276" stroke-width="18" stroke-linecap="round"/><path d="M70 24C40 15 21 42 33 61C42 75 58 71 63 61" fill="none" stroke="#f4b69a" stroke-width="10" stroke-linecap="round"/><path d="M42 24L47 37M28 39L41 44M29 57L41 55M43 72L48 60M60 69L57 58" stroke="#bd6e58" stroke-width="2"/><path d="M74 27L83 16L88 33L81 40" fill="#d88067"/>',
      香菇: '<path d="M47 49L43 82Q53 89 61 79L61 48" fill="#d4bc91"/><path d="M22 53Q17 21 52 18Q84 19 86 51Q56 70 22 53" fill="#76503a"/><path d="M23 51Q49 39 85 50Q60 69 23 51" fill="#d9bd8e"/><path d="M30 53L48 57M38 49L51 57M64 48L58 57M77 51L63 57" stroke="#aa8b63"/><path d="M50 25L57 36L67 32M56 35L49 44M56 35L68 44M35 31L39 38" fill="none" stroke="#dbba89" stroke-width="3"/><path d="M50 62L49 80" stroke="#f0dab3" stroke-width="3"/>',
      梅干菜: '<path d="M18 67Q11 46 32 42Q25 24 47 30Q68 17 76 38Q94 42 84 65Q78 86 47 79Q27 86 18 67" fill="#373a29"/><g fill="none" stroke-linecap="round">' + Array.from({ length: 32 }, (_, i) => { const x = 23 + (i * 17 % 59), y = 35 + (i * 13 % 39); return `<path d="M${x} ${y}q-11 -9 -7 3q14 12 17 -2" stroke="${['#56543a', '#22291f', '#777151', '#454934'][i % 4]}" stroke-width="${2 + i % 3}"/>`; }).join('') + '<path d="M27 47L39 42M55 60L68 55M36 71L44 69M70 39L76 44" stroke="#b2a472" opacity=".7" stroke-width="1.5"/></g>',
      青菜: '<path d="M50 82Q24 69 19 43Q18 24 35 27Q49 29 52 58Q54 22 72 19Q94 19 84 45Q77 64 58 79" fill="#55734a"/><path d="M51 79Q34 56 31 35M54 80Q66 45 77 28" stroke="#b0bc7c" stroke-width="3" fill="none"/><path d="M52 79Q37 59 44 43Q51 33 59 44Q63 62 56 82Z" fill="#ced5a6"/><path d="M52 81L53 48M34 53L24 45M67 50L81 39" stroke="#e6e3b9" fill="none" stroke-width="2"/>',
    };
    return `<svg viewBox="0 0 104 104" aria-hidden="true" class="c2-food-art"><ellipse cx="52" cy="84" rx="35" ry="5" fill="#554933" opacity=".13"/>${paths[name] || paths.青菜}</svg>`;
  }
  function flame(lit) {
    return `<svg viewBox="0 0 24 32" aria-hidden="true" class="${lit ? 'lit' : ''}"><path d="M13 2C16 12 23 13 21 23C19 33 3 33 3 22C2 15 10 12 9 7L12 13Z" fill="currentColor"/><path d="M12 17Q21 28 12 29Q5 27 12 17" fill="#f3ebd8" opacity=".6"/></svg>`;
  }
  function life(container) {
    let dead = false, audio, noise, gain, filter;
    const timers = new Set(), frames = new Set(), cleanups = [];
    const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
    function later(fn, ms) { const id = setTimeout(() => { timers.delete(id); if (!dead) fn(); }, ms); timers.add(id); return id; }
    function animate(duration, step, end) {
      if (reduced) { step(1); end?.(); return; }
      const start = performance.now();
      function tick(now) { if (dead) return; const t = Math.min(1, (now - start) / duration); step(t); if (t < 1) { const id = requestAnimationFrame(n => { frames.delete(id); tick(n); }); frames.add(id); } else end?.(); }
      tick(start);
    }
    function context() {
      try { audio ||= new (window.AudioContext || window.webkitAudioContext)(); if (audio.state === 'suspended') audio.resume().catch(() => {}); } catch (_) {}
      return audio;
    }
    let muted = false, frictionTimer;
    function tone(kind) {
      const a = context(); if (!a || muted) return;
      if (kind === 'paper') { friction(.5); later(() => friction(0), 160); return; }
      const oscillator = a.createOscillator(), volume = a.createGain();
      oscillator.type = 'sine'; oscillator.frequency.setValueAtTime(kind === 'hit' ? 840 : kind === 'pair' ? 550 : 270, a.currentTime);
      oscillator.frequency.exponentialRampToValueAtTime(kind === 'hit' ? 370 : 190, a.currentTime + .13);
      volume.gain.setValueAtTime(.0001, a.currentTime); volume.gain.exponentialRampToValueAtTime(.055, a.currentTime + .008); volume.gain.exponentialRampToValueAtTime(.0001, a.currentTime + .24);
      oscillator.connect(volume).connect(a.destination); oscillator.start(); oscillator.stop(a.currentTime + .25);
    }
    function friction(speed) {
      clearTimeout(frictionTimer);
      if (!speed) { if (audio && gain) gain.gain.setTargetAtTime(0, audio.currentTime, .025); return; }
      const a = context(); if (!a || muted) return;
      if (!noise) {
        const buffer = a.createBuffer(1, a.sampleRate, a.sampleRate), data = buffer.getChannelData(0);
        for (let i = 0; i < data.length; i++) data[i] = Math.random() * 2 - 1;
        noise = a.createBufferSource(); noise.buffer = buffer; noise.loop = true;
        filter = a.createBiquadFilter(); filter.type = 'lowpass'; gain = a.createGain(); gain.gain.value = 0;
        noise.connect(filter).connect(gain).connect(a.destination); noise.start();
      }
      filter.frequency.setTargetAtTime(450 + Math.min(speed, 2) * 1100, a.currentTime, .04);
      gain.gain.setTargetAtTime(.025 + Math.min(speed, 2) * .035, a.currentTime, .025);
      frictionTimer = setTimeout(() => friction(0), 100);
    }
    function soundButton() {
      const b = container.querySelector('[data-sound]');
      if (b) { b.textContent = muted ? '声音：关' : '声音：开'; b.setAttribute('aria-pressed', String(!muted)); }
      b?.addEventListener('click', () => { muted = !muted; b.textContent = muted ? '声音：关' : '声音：开'; b.setAttribute('aria-pressed', String(!muted)); if (muted) friction(0); });
    }
    const destroy = () => { dead = true; clearTimeout(frictionTimer); timers.forEach(clearTimeout); frames.forEach(cancelAnimationFrame); cleanups.forEach(fn => fn()); noise?.stop(); audio?.close().catch(() => {}); container.classList.remove('c2-host'); };
    container.classList.add('c2-host');
    return { later, animate, reduced, tone, friction, soundButton, cleanups, destroy, get dead() { return dead; } };
  }
  function header(title, instruction) {
    return `<header class="c2-heading"><h3>${esc(title)}</h3><button type="button" data-sound aria-pressed="true">声音：开</button></header><p class="chapter2-instruction">${esc(instruction)}</p>`;
  }
  function button(label, action, stamp = false) {
    const b = document.createElement('button'); b.type = 'button'; b.className = stamp ? 'c2-stamp' : 'c2-button'; b.textContent = label; b.addEventListener('click', action); return b;
  }
  function puzzle(data) {
    return `<div class="c2-puzzle" role="img" aria-label="嵊州七味拼图·融合画面，七种食材围成一桌家乡味"><div class="c2-puzzle-center">嵊州七味<small>一桌家乡味</small></div>${names.map((name, i) => `<div class="c2-puzzle-piece" style="--angle:${i * 360 / 7 - 90}deg;--counter:${90 - i * 360 / 7}deg">${ingredientArt(name)}<span>${name}</span></div>`).join('')}</div>`;
  }
  function mountMatch(container, node, options) {
    const fx = life(container), cfg = node.game_config, rounds = options.data.ingredient_rounds;
    const p = Object.assign({ round: 0, cards: [], matched: [], misses: 0, finished: false }, copy(options.progress || {}));
    let flipped = [], busy = false, story = p.lastIngredient || '', flying = '';
    function change() { options.onChange(copy(p)); }
    function collected() { return new Set([...rounds.slice(0, Math.min(p.round, rounds.length)).flat(), ...p.matched.map(i => p.cards[i])]); }
    function shelf() { const found = collected(); return `<div class="c2-book-heading">迟迟的七味食材册 <span>${found.size} / 7</span></div><div class="c2-collection">${names.map(name => `<button type="button" data-ingredient="${name}" class="${found.has(name) ? 'is-collected' : ''} ${flying === name ? 'just-collected' : ''}" ${found.has(name) ? '' : 'disabled'} aria-label="${name}${found.has(name) ? '，重看食材故事' : '，尚未收集'}">${ingredientArt(name)}<span>${name}</span></button>`).join('')}</div>`; }
    function storyText() { return story ? `<b>小满</b> ${esc(options.data.ingredients[story])}${story === '梅干菜' ? '<br><b>迟迟</b> 黑黑的是巧克力吗？原来是家乡的梅干菜呀。' : ''}` : '<b>小满</b> 迟迟，我们一起来认认家乡的七种味道吧。'; }
    function bindShelf() { container.querySelectorAll('[data-ingredient]:not(:disabled)').forEach(b => b.onclick = () => { story = b.dataset.ingredient; p.lastIngredient = story; change(); container.querySelector('.c2-dialogue').innerHTML = storyText(); }); }
    function render() {
      if (!p.finished && !p.cards.length) {
        p.cards = rounds[p.round].flatMap(name => [name, name]);
        for (let i = p.cards.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [p.cards[i], p.cards[j]] = [p.cards[j], p.cards[i]]; }
        p.matched = []; change();
      }
      container.innerHTML = `<section class="chapter2-game c2-match">${header(cfg.title, p.finished ? '七味在一桌相逢，家乡的味道也就有了模样。' : `第 ${p.round + 1} / 3 轮 · 找到相同的两张，不限时，也不扣命。`)}${shelf()}<div class="chapter2-workspace">${p.finished ? puzzle(options.data) : '<div class="ingredient-grid"></div>'}</div><p class="c2-dialogue" aria-live="polite">${storyText()}</p><p class="chapter2-feedback" role="status"></p><div class="chapter2-actions"></div></section>`;
      fx.soundButton(); bindShelf();
      if (p.finished) {
        container.querySelector('.chapter2-feedback').textContent = cfg.result_lines[quality()];
        container.querySelector('.chapter2-actions').append(button(cfg.button, () => { if (busy) return; busy = true; options.onComplete(quality()); }, true)); return;
      }
      const grid = container.querySelector('.ingredient-grid');
      p.cards.forEach((name, index) => {
        const b = button('', () => flip(index)); b.className = 'ingredient-card'; b.dataset.card = index;
        b.innerHTML = `<span class="c2-card-turn"><span class="c2-card-back"><span class="c2-weave"></span><span class="c2-seal">剡</span><span class="c2-back-label">故乡食记</span></span><span class="c2-card-front">${ingredientArt(name)}<span>${name}</span></span></span>`;
        grid.append(b);
      }); update();
    }
    function quality() { return p.misses === 0 ? '惊艳' : p.misses <= 6 ? '合格' : '普通'; }
    function update() {
      container.querySelectorAll('[data-card]').forEach(b => {
        const i = Number(b.dataset.card), matched = p.matched.includes(i), open = matched || flipped.includes(i);
        b.classList.toggle('is-open', open); b.classList.toggle('is-matched', matched); b.classList.toggle('is-wrong', busy && flipped.includes(i));
        b.disabled = matched || busy; b.setAttribute('aria-label', `第 ${i + 1} 张${open ? '：' + p.cards[i] + (matched ? '，已配对' : '') : '食材卡，未翻开'}`);
      });
      const status = container.querySelector('.chapter2-feedback'); status.textContent = busy ? '记住这一面，慢慢找就好。' : flipped.length ? '再翻一张，找同一种味道。' : '配成的味道会收进迟迟的食材册。';
      const actions = container.querySelector('.chapter2-actions'); actions.replaceChildren();
      if (p.matched.length === p.cards.length) actions.append(button(p.round === rounds.length - 1 ? '收齐七味食材' : '翻开下一组食材', () => {
        p.round++; if (p.round === rounds.length) p.finished = true; else { p.cards = []; p.matched = []; }
        flipped = []; change(); render(); fx.tone('pair');
      }));
    }
    function flip(i) {
      if (fx.dead || busy || flipped.includes(i) || p.matched.includes(i)) return;
      fx.tone('flip'); flipped.push(i);
      if (flipped.length === 2) {
        const [a, b] = flipped;
        if (p.cards[a] === p.cards[b]) {
          p.matched.push(a, b); story = p.lastIngredient = p.cards[a]; flying = story; flipped = []; change(); fx.tone('pair');
          container.querySelector('.c2-dialogue').innerHTML = storyText();
          container.querySelector('.c2-collection').outerHTML = new DOMParser().parseFromString(shelf(), 'text/html').querySelector('.c2-collection').outerHTML;
          container.querySelector('.c2-book-heading span').textContent = `${collected().size} / 7`; bindShelf();
          const card = container.querySelector(`[data-card="${a}"]`), slot = container.querySelector(`[data-ingredient="${story}"]`);
          if (!fx.reduced && card && slot) {
            const from = card.getBoundingClientRect(), to = slot.getBoundingClientRect(), ghost = document.createElement('div');
            ghost.className = 'c2-flying'; ghost.innerHTML = ingredientArt(story); document.body.append(ghost);
            const animation = ghost.animate([{ transform: `translate(${from.x}px,${from.y}px) scale(1)`, opacity: 1 }, { transform: `translate(${to.x}px,${to.y}px) scale(.5)`, opacity: 0 }], { duration: 650, easing: 'cubic-bezier(.16,1,.3,1)' });
            animation.onfinish = () => ghost.remove(); fx.cleanups.push(() => { animation.cancel(); ghost.remove(); });
          }
        } else { p.misses++; busy = true; change(); fx.later(() => { busy = false; flipped = []; update(); }, 750); }
      }
      update();
    }
    render(); return fx.destroy;
  }

  function mountRubbing(container, node, options) {
    const fx = life(container), cfg = node.game_config;
    const p = Object.assign({ stage: 0, rubbed: [], finished: false }, copy(options.progress || {}));
    const NX = 80, NY = 48;
    p.ink = Array.isArray(p.ink) && p.ink.length === NX * NY ? p.ink : Array(NX * NY).fill(0);
    // Old saves record fifteen statistics, never fifteen rectangular reveal clips.
    if (!p.ink.some(Boolean) && p.rubbed.length) p.rubbed.forEach(cell => { for (let y = 0; y < NY; y++) for (let x = 0; x < NX; x++) if (Math.floor(x / NX * 5) + 5 * Math.floor(y / NY * 3) === cell) p.ink[y * NX + x] = 3; });
    const inscription = cfg.result_lines['惊艳'].match(/「([^」]+)」/)?.[1] || cfg.result_lines['惊艳'];
    let canvas, ctx, mask, graphite, letters, composite, width = 600, height = 330, pointer = null, last = null, busy = false, peel = 0, draggedPaper = null, lastSaved = 0;
    function change() { options.onChange(copy(p)); }
    function stats() {
      const covered = Array(15).fill(0), totals = Array(15).fill(0); let count = 0;
      p.ink.forEach((v, i) => { const cell = Math.min(4, Math.floor(i % NX / NX * 5)) + 5 * Math.min(2, Math.floor(Math.floor(i / NX) / NY * 3)); totals[cell]++; if (v) { covered[cell]++; count++; } });
      p.rubbed = covered.flatMap((v, i) => v / totals[i] >= .08 ? [i] : []);
      const coverage = count / p.ink.length;
      if (coverage >= .92) { p.rubbed = Array.from({ length: 15 }, (_, i) => i); p.ink.fill(4); }
      return coverage;
    }
    function layer() { const c = document.createElement('canvas'); c.width = width; c.height = height; return c; }
    function makeLayers() {
      mask = layer(); graphite = layer(); letters = layer(); composite = layer(); const g = graphite.getContext('2d'), t = letters.getContext('2d');
      g.fillStyle = '#4f5146'; g.fillRect(0, 0, width, height); g.lineWidth = .7;
      for (let i = 0; i < width * height / 30; i++) {
        const x = (i * 73.137) % width, y = (i * 31.719) % height;
        g.strokeStyle = i % 3 ? '#222b2466' : '#c4c1a080'; g.beginPath(); g.moveTo(x - 4, y + 4); g.lineTo(x + 5 + i % 8, y - 4); g.stroke();
        if (i % 2) { g.fillStyle = '#1f242144'; g.fillRect(x, y, 1, 1); }
      }
      const size = width < 430 ? 18 : 24; canvas.dataset.fontSize = size;
      t.font = `${size}px ${serif}`; t.textAlign = 'center'; const lines = []; let line = '';
      for (const char of inscription) { if (t.measureText(line + char).width > width - 68 && line) { lines.push(line); line = char; } else line += char; } if (line) lines.push(line);
      const leading = size * 1.75, top = (height - lines.length * leading) / 2;
      t.shadowColor = '#fff6d4'; t.shadowOffsetY = 1; t.shadowBlur = 1; t.fillStyle = '#202820';
      lines.forEach((text, i) => t.fillText(text, width / 2, top + (i + .85) * leading));
      const m = mask.getContext('2d');
      p.ink.forEach((v, i) => { if (!v) return; const x = (i % NX + .5) / NX * width, y = (Math.floor(i / NX) + .5) / NY * height; brushMask(m, x, y, Math.max(width / NX, height / NY) * 1.8, v / 4); });
    }
    function brushMask(m, x, y, radius, alpha) {
      const grad = m.createRadialGradient(x, y, 0, x, y, radius); grad.addColorStop(0, `rgba(0,0,0,${alpha})`); grad.addColorStop(.65, `rgba(0,0,0,${alpha * .65})`); grad.addColorStop(1, 'transparent'); m.fillStyle = grad; m.fillRect(x - radius, y - radius, radius * 2, radius * 2);
    }
    function lid() {
      ctx.fillStyle = '#293027'; ctx.fillRect(0, 0, width, height);
      const x = width / 2, y = height / 2, radius = Math.min(width * .47, height * .48);
      ctx.save(); ctx.translate(x, y); ctx.scale(width < 430 ? 1 : 1.5, 1);
      const patina = ctx.createRadialGradient(-radius * .4, -radius * .4, 1, 0, 0, radius); patina.addColorStop(0, '#9e8552'); patina.addColorStop(.65, '#705e37'); patina.addColorStop(1, '#3d3927');
      ctx.fillStyle = patina; ctx.beginPath(); ctx.arc(0, 0, radius, 0, Math.PI * 2); ctx.fill();
      for (let r = 5; r < radius; r += 4) { ctx.strokeStyle = r % 3 ? '#c4a36b55' : '#302d2399'; ctx.lineWidth = r % 3 ? 1 : 2; ctx.beginPath(); ctx.arc(0, 0, r, 0, Math.PI * 2); ctx.stroke(); }
      for (let i = 0; i < 90; i++) { const a = i * 2.39996; ctx.strokeStyle = '#dfc18a22'; ctx.beginPath(); ctx.moveTo(Math.cos(a) * radius * .18, Math.sin(a) * radius * .18); ctx.lineTo(Math.cos(a) * radius, Math.sin(a) * radius); ctx.stroke(); }
      ctx.strokeStyle = '#bfa16a'; ctx.lineWidth = 7; ctx.beginPath(); ctx.arc(0, 0, radius - 4, 0, Math.PI * 2); ctx.stroke(); ctx.restore();
      ctx.save(); ctx.globalAlpha = p.finished ? 1 : .075; ctx.drawImage(letters, 0, 0); ctx.restore();
    }
    function draw() {
      if (!ctx) return; ctx.clearRect(0, 0, width, height); lid();
      if (p.stage === 0) {
        ctx.save(); ctx.translate(width * .76, height * .4); ctx.rotate(.1); ctx.fillStyle = '#f3ebd8c9'; ctx.shadowColor = '#101a1566'; ctx.shadowBlur = 12; ctx.fillRect(-width * .17, -height * .24, width * .34, height * .48); ctx.restore();
        ctx.fillStyle = '#f3ebd8'; ctx.font = `18px ${serif}`; ctx.textAlign = 'center'; ctx.fillText('薄纸在手边 · 点一下压好', width / 2, height - 12); return;
      }
      if (p.finished) return;
      ctx.save(); ctx.translate(0, -peel * height); ctx.globalAlpha = 1 - peel * .7;
      ctx.fillStyle = '#f3ebd8e8'; ctx.shadowColor = '#131d1666'; ctx.shadowBlur = 14; ctx.shadowOffsetY = 4; ctx.fillRect(12, 12, width - 24, height - 24); ctx.shadowBlur = 0; ctx.shadowOffsetY = 0;
      ctx.strokeStyle = '#a49a7624'; ctx.lineWidth = .5;
      for (let i = 0; i < 180; i++) { const x = 16 + i * 79.41 % (width - 32), y = 16 + i * 19.63 % (height - 32); ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + 4, y - 1); ctx.stroke(); }
      const reveal = composite, r = reveal.getContext('2d'); r.globalCompositeOperation = 'source-over'; r.clearRect(0, 0, width, height); r.drawImage(graphite, 0, 0); r.globalCompositeOperation = 'destination-in'; r.drawImage(mask, 0, 0);
      ctx.globalAlpha *= .43; ctx.drawImage(reveal, 0, 0); ctx.globalAlpha = 1 - peel * .7;
      r.clearRect(0, 0, width, height); r.globalCompositeOperation = 'source-over'; r.drawImage(letters, 0, 0); r.globalCompositeOperation = 'destination-in'; r.drawImage(mask, 0, 0); ctx.drawImage(reveal, 0, 0);
      if (p.stage === 2) { ctx.fillStyle = '#dbcfb0'; ctx.beginPath(); ctx.moveTo(width - 42, 12); ctx.lineTo(width - 12, 42); ctx.lineTo(width - 42, 42); ctx.closePath(); ctx.fill(); }
      ctx.restore();
      if (pointer && p.stage === 1) {
        ctx.save(); ctx.translate(pointer.x * width, pointer.y * height); ctx.rotate(-.68 + Math.sin(pointer.x * 22) * .04); ctx.shadowColor = '#101a1566'; ctx.shadowBlur = 4;
        ctx.fillStyle = '#b89358'; ctx.fillRect(5, -5, 102, 10); ctx.fillStyle = '#e0c899'; ctx.fillRect(5, -4, 102, 3); ctx.fillStyle = '#d4bc89'; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(17, -5); ctx.lineTo(17, 5); ctx.closePath(); ctx.fill(); ctx.fillStyle = '#293027'; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(5, -2); ctx.lineTo(5, 2); ctx.fill(); ctx.restore();
      }
    }
    function updateStatus() {
      const coverage = stats(); canvas.dataset.coverage = coverage.toFixed(3); canvas.dataset.brushSamples = p.ink.filter(Boolean).length;
      container.querySelector('.chapter2-feedback').textContent = p.finished ? '外公的分寸，原来一直在心里。' : p.stage === 0 ? '一张薄纸，接住四十年的手艺。' : p.rubbed.length === 15 ? '字迹已显，轻轻揭起纸角吧。' : `铅痕渐显 · ${p.rubbed.length} / 15 处刻痕已有回应`;
      container.querySelector('[data-ready]')?.toggleAttribute('disabled', p.rubbed.length < 15 || busy);
    }
    function resize() {
      width = Math.max(240, Math.round(canvas.getBoundingClientRect().width)); height = width < 430 ? 345 : 320;
      const dpr = Math.min(devicePixelRatio || 1, 2); canvas.width = width * dpr; canvas.height = height * dpr; canvas.style.aspectRatio = `${width}/${height}`;
      ctx = canvas.getContext('2d'); ctx.scale(dpr, dpr); makeLayers(); draw();
    }
    function placePaper() { if (p.stage !== 0) return; p.stage = 1; fx.tone('paper'); change(); render(); }
    function stroke(x, y) {
      if (p.stage !== 1) return;
      x = Math.max(.04, Math.min(.96, x)); y = Math.max(.04, Math.min(.96, y));
      const radius = .055;
      for (let iy = Math.max(0, Math.floor((y - radius) * NY)); iy < Math.min(NY, Math.ceil((y + radius) * NY)); iy++) for (let ix = Math.max(0, Math.floor((x - radius) * NX)); ix < Math.min(NX, Math.ceil((x + radius) * NX)); ix++) {
        const d = Math.hypot((ix + .5) / NX - x, (iy + .5) / NY - y); if (d < radius) p.ink[iy * NX + ix] = Math.min(4, p.ink[iy * NX + ix] + 1);
      }
      brushMask(mask.getContext('2d'), x * width, y * height, width * radius, .33);
      pointer = { x, y }; draw(); updateStatus();
      if (performance.now() - lastSaved > 120) { change(); lastSaved = performance.now(); }
    }
    function segment(a, b) { const n = Math.max(1, Math.ceil(Math.hypot(b.x - a.x, b.y - a.y) / .014)); for (let i = 1; i <= n; i++) stroke(a.x + (b.x - a.x) * i / n, a.y + (b.y - a.y) * i / n); }
    function autoStroke() {
      if (busy || p.stage !== 1) return; const cell = Array.from({ length: 15 }, (_, i) => i).find(i => !p.rubbed.includes(i)); if (cell === undefined) return;
      busy = true; const b = container.querySelector('[data-assist]'); b.disabled = true; let prev = null;
      fx.friction(.6);
      fx.animate(360, t => {
        fx.friction(.6);
        const x = (cell % 5 + .1 + t * .8) / 5, y = (Math.floor(cell / 5) + .5 + Math.sin(t * Math.PI * 6) * .32) / 3, point = { x, y };
        if (prev) segment(prev, point); else stroke(x, y); prev = point;
      }, () => {
        // Reduced motion executes the same smooth graphite path without its moving pencil.
        if (fx.reduced) { for (let i = 0; i <= 40; i++) { const point = { x: (cell % 5 + .1 + i / 40 * .8) / 5, y: (Math.floor(cell / 5) + .5 + Math.sin(i / 40 * Math.PI * 6) * .32) / 3 }; if (i) segment(prev, point); prev = point; } }
        busy = false; pointer = null; b.disabled = false; fx.friction(0); updateStatus(); change(); draw();
      });
    }
    function reveal() {
      if (busy) return; busy = true; fx.tone('paper');
      fx.animate(720, t => { peel = 1 - Math.pow(1 - t, 3); draw(); }, () => { p.finished = true; busy = false; change(); render(); });
    }
    function render() {
      container.innerHTML = `<section class="chapter2-game c2-rubbing">${header(cfg.title, p.finished ? '外公刻在笼盖里的话，现在交到了你手上。' : ['压纸 · 把薄纸轻轻覆在老竹蒸笼盖上。', '涂铅 · 按住纸面来回轻涂，字迹会一层层浮现。', '揭纸 · 向上轻拖纸角，读外公留下的话。'][p.stage])}<div class="chapter2-workspace"><canvas class="rubbing-canvas" tabindex="0" role="img" aria-label="老竹蒸笼盖铅笔拓印，可使用下方按钮完成全部动作"></canvas></div>${p.finished ? `<blockquote class="c2-inscription">「${esc(inscription)}」</blockquote>` : ''}<p class="chapter2-feedback" role="status" aria-live="polite"></p><div class="chapter2-actions"></div><p class="c2-dialogue"><b>外公的手艺</b> 纸要压稳，铅笔放轻；慢慢来，刻痕会告诉你。</p></section>`;
      fx.soundButton(); canvas = container.querySelector('canvas'); canvas.dataset.inscription = inscription;
      if (p.finished) canvas.setAttribute('aria-label', '外公的刻字：' + inscription);
      resize(); updateStatus();
      const actions = container.querySelector('.chapter2-actions');
      if (p.finished) actions.append(button(cfg.button, () => { if (busy) return; busy = true; options.onComplete('惊艳'); }, true));
      else if (p.stage === 0) actions.append(button('压好薄纸', placePaper));
      else if (p.stage === 1) {
        const assist = button('轻涂一笔', autoStroke); assist.dataset.assist = ''; const ready = button('铅印好了，准备揭纸', () => { if (p.rubbed.length < 15) return; p.stage = 2; p.ink.fill(4); change(); render(); }, true); ready.dataset.ready = ''; actions.append(assist, ready); updateStatus();
      } else actions.append(button('揭纸，读外公的字', reveal, true));
      function point(e) { const r = canvas.getBoundingClientRect(); return { x: (e.clientX - r.left) / r.width, y: (e.clientY - r.top) / r.height, time: performance.now() }; }
      canvas.onpointerdown = e => { if (busy || p.finished) return; canvas.setPointerCapture(e.pointerId); last = point(e); draggedPaper = last; if (p.stage === 1) { stroke(last.x, last.y); fx.friction(.2); } };
      canvas.onpointermove = e => {
        if (!last || busy || !canvas.hasPointerCapture(e.pointerId) || p.stage !== 1) return;
        const next = point(e), speed = Math.hypot(next.x - last.x, next.y - last.y) * 1000 / Math.max(8, next.time - last.time);
        segment(last, next); last = next; fx.friction(speed);
      };
      function release(e) {
        if (!last) return; const next = point(e); if (canvas.hasPointerCapture(e.pointerId)) canvas.releasePointerCapture(e.pointerId);
        if (p.stage === 0) placePaper(); else if (p.stage === 2 && draggedPaper && next.y < draggedPaper.y - .1) reveal(); else { pointer = null; fx.friction(0); change(); draw(); }
        last = draggedPaper = null;
      }
      canvas.onpointerup = release; canvas.onpointercancel = () => { last = pointer = null; fx.friction(0); change(); draw(); };
      canvas.onkeydown = e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); if (p.stage === 0) placePaper(); else if (p.stage === 1) autoStroke(); else if (!p.finished) reveal(); } };
    }
    render(); const observer = new ResizeObserver(() => { if (!fx.dead) resize(); }); observer.observe(container); fx.cleanups.push(() => observer.disconnect());
    // Flushing the latest stroke is essential when leaving during a captured pointer gesture.
    return () => { if (!fx.dead) change(); fx.destroy(); };
  }

  function mountConfrontation(container, node, options) {
    const fx = life(container), p = Object.assign({ selected: null, tried: [] }, copy(options.progress || {}));
    let misses = options.misses || 0, busy = false;
    const keyword = ['视觉吸引', '工艺缺陷', '量化标准'].find(word => node.statement.includes(word));
    const statement = esc(node.statement).replace(keyword, `<mark>${keyword}</mark>`);
    function change() { options.onChange?.(copy(p), misses); }
    function render() {
      container.innerHTML = `<section class="chapter2-game confrontation">${header(node.title, '看清一份证据，再亮出你的回应。')}<div class="c2-engineer"><div class="c2-statement-head"><span>${esc(node.speaker)}</span><div class="c2-patience" role="img" aria-label="情绪余量 ${Math.max(0, 3 - misses)} / 3">${[0, 1, 2].map(i => flame(i < 3 - misses)).join('')}</div></div><blockquote>${statement}</blockquote><span class="c2-hit-stamp">破绽击中</span><svg class="c2-crack" viewBox="0 0 600 180" preserveAspectRatio="none" aria-hidden="true"><path d="M330 0L300 42L326 67L280 112L305 140L270 180M300 42L245 52L220 78M326 67L385 90L420 86"/></svg><div class="c2-steam" aria-hidden="true"><i></i><i></i><i></i></div></div><p class="chapter2-feedback" role="status" aria-live="polite">${misses ? '工程师小满：这件证物，还没有回答我的问题。' : esc(node.prompt)}</p><h4 class="c2-evidence-heading">外公案边证据册</h4><div class="evidence-list">${node.evidence.map((item, i) => `<button type="button" class="evidence-item ${p.tried.includes(item.id) ? 'is-tried' : ''} ${p.selected === i ? 'is-selected' : ''}" data-evidence="${i}" aria-pressed="${p.selected === i}"><strong>${esc(item.label)}</strong><span>${esc(item.detail)}</span>${p.tried.includes(item.id) ? '<small>已试过 · 仍可重看</small>' : ''}</button>`).join('')}</div><div class="c2-evidence-preview" aria-live="polite"></div><div class="chapter2-actions"></div></section>`;
      fx.soundButton(); const submit = button('亮出此证', present, true); submit.dataset.present = ''; submit.disabled = p.selected === null; container.querySelector('.chapter2-actions').append(submit);
      function preview() { const item = node.evidence[p.selected]; container.querySelector('.c2-evidence-preview').textContent = item ? item.detail : '点选证物，细看迟迟的话。选中后可再次点按，或按回车亮证。'; }
      preview();
      container.querySelectorAll('[data-evidence]').forEach(b => {
        b.onclick = () => { if (busy) return; const i = Number(b.dataset.evidence); if (p.selected === i) { present(); return; } p.selected = i; change(); container.querySelectorAll('[data-evidence]').forEach(el => { el.classList.toggle('is-selected', el === b); el.setAttribute('aria-pressed', String(el === b)); }); submit.disabled = false; preview(); };
        b.onkeydown = e => { if (e.key === 'Enter') { e.preventDefault(); if (p.selected !== Number(b.dataset.evidence)) { p.selected = Number(b.dataset.evidence); change(); } present(); } };
      });
    }
    function present() {
      if (busy || p.selected === null) return; const item = node.evidence[p.selected]; if (!item) return;
      const accepted = [node.correct_evidence, ...(node.acceptable_evidence || [])].includes(item.id);
      if (accepted) {
        busy = true; fx.tone('hit'); container.querySelector('.c2-engineer').classList.add('is-hit'); container.querySelectorAll('button:not([data-sound])').forEach(b => b.disabled = true);
        fx.later(() => { options.onResolve(true, item.id); }, fx.reduced ? 0 : 450);
      } else {
        misses++; if (!p.tried.includes(item.id)) p.tried.push(item.id); p.selected = null; change(); fx.tone('flip');
        if (misses >= 3) { busy = true; options.onResolve(false, item.id); }
        else { render(); const stage = container.querySelector('.c2-engineer'); stage.classList.add('is-shaken'); fx.later(() => stage.classList.remove('is-shaken'), 300); }
      }
    }
    render(); return fx.destroy;
  }
  function mount(container, node, options) { return node.gameplay === 'ingredient_match' ? mountMatch(container, node, options) : mountRubbing(container, node, options); }
  window.SLXChapter2Games = Object.freeze({ mount, mountConfrontation });
})();
