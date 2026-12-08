(function () {
  "use strict";

  /* =========================================================
     PROCEDURAL WEB AUDIO SYNTHESIZER (NO EXTERNAL ASSETS)
     ========================================================= */
  let audioCtx = null;
  let sfxMuted = false;
  let lastStirSoundAt = 0;
  let lastPourSoundAt = 0;

  function ensureAudio() {
    if (sfxMuted) return null;
    try {
      if (!audioCtx) {
        const AC = window.AudioContext || window.webkitAudioContext;
        if (!AC) return null;
        audioCtx = new AC();
      }
      if (audioCtx.state === "suspended") {
        audioCtx.resume().catch(() => {});
      }
      return audioCtx;
    } catch (_) {
      return null;
    }
  }

  function makeNoiseBuffer(ctx, durationSec) {
    const len = Math.max(1, Math.floor(ctx.sampleRate * durationSec));
    const buf = ctx.createBuffer(1, len, ctx.sampleRate);
    const data = buf.getChannelData(0);
    for (let i = 0; i < len; i += 1) {
      data[i] = Math.random() * 2 - 1;
    }
    return buf;
  }

  const SFX = {
    waterDrop() {
      const ctx = ensureAudio();
      if (!ctx) return;
      try {
        const now = ctx.currentTime;
        const osc = ctx.createOscillator();
        const gain = ctx.createGain();
        osc.type = "sine";
        osc.frequency.setValueAtTime(520, now);
        osc.frequency.exponentialRampToValueAtTime(980, now + 0.08);
        gain.gain.setValueAtTime(0.001, now);
        gain.gain.exponentialRampToValueAtTime(0.14, now + 0.015);
        gain.gain.exponentialRampToValueAtTime(0.001, now + 0.11);
        osc.connect(gain).connect(ctx.destination);
        osc.start(now);
        osc.stop(now + 0.12);
      } catch (_) {}
    },

    flourPuff() {
      const ctx = ensureAudio();
      if (!ctx) return;
      try {
        const now = ctx.currentTime;
        const src = ctx.createBufferSource();
        src.buffer = makeNoiseBuffer(ctx, 0.09);
        const filter = ctx.createBiquadFilter();
        filter.type = "bandpass";
        filter.frequency.setValueAtTime(1600, now);
        filter.Q.setValueAtTime(0.8, now);
        const gain = ctx.createGain();
        gain.gain.setValueAtTime(0.12, now);
        gain.gain.exponentialRampToValueAtTime(0.001, now + 0.085);
        src.connect(filter).connect(gain).connect(ctx.destination);
        src.start(now);
      } catch (_) {}
    },

    doughSquish(good) {
      const ctx = ensureAudio();
      if (!ctx) return;
      try {
        const now = ctx.currentTime;
        const osc = ctx.createOscillator();
        const gain = ctx.createGain();
        osc.type = "triangle";
        osc.frequency.setValueAtTime(good ? 140 : 110, now);
        osc.frequency.exponentialRampToValueAtTime(62, now + 0.14);
        gain.gain.setValueAtTime(0.22, now);
        gain.gain.exponentialRampToValueAtTime(0.001, now + 0.16);
        osc.connect(gain).connect(ctx.destination);
        osc.start(now);
        osc.stop(now + 0.17);

        if (good) {
          const chime = ctx.createOscillator();
          const cGain = ctx.createGain();
          chime.type = "sine";
          chime.frequency.setValueAtTime(587.33, now + 0.04);
          cGain.gain.setValueAtTime(0.08, now + 0.04);
          cGain.gain.exponentialRampToValueAtTime(0.001, now + 0.24);
          chime.connect(cGain).connect(ctx.destination);
          chime.start(now + 0.04);
          chime.stop(now + 0.25);
        }
      } catch (_) {}
    },

    pourTick() {
      const nowMs = performance.now();
      if (nowMs - lastPourSoundAt < 110) return;
      lastPourSoundAt = nowMs;
      const ctx = ensureAudio();
      if (!ctx) return;
      try {
        const now = ctx.currentTime;
        const osc = ctx.createOscillator();
        const gain = ctx.createGain();
        osc.type = "sine";
        const f = 320 + Math.random() * 110;
        osc.frequency.setValueAtTime(f, now);
        osc.frequency.exponentialRampToValueAtTime(f * 1.25, now + 0.05);
        gain.gain.setValueAtTime(0.05, now);
        gain.gain.exponentialRampToValueAtTime(0.001, now + 0.06);
        osc.connect(gain).connect(ctx.destination);
        osc.start(now);
        osc.stop(now + 0.07);
      } catch (_) {}
    },

    stirTick() {
      const nowMs = performance.now();
      if (nowMs - lastStirSoundAt < 140) return;
      lastStirSoundAt = nowMs;
      const ctx = ensureAudio();
      if (!ctx) return;
      try {
        const now = ctx.currentTime;
        const src = ctx.createBufferSource();
        src.buffer = makeNoiseBuffer(ctx, 0.07);
        const filter = ctx.createBiquadFilter();
        filter.type = "lowpass";
        filter.frequency.setValueAtTime(650, now);
        const gain = ctx.createGain();
        gain.gain.setValueAtTime(0.07, now);
        gain.gain.exponentialRampToValueAtTime(0.001, now + 0.065);
        src.connect(filter).connect(gain).connect(ctx.destination);
        src.start(now);
      } catch (_) {}
    },

    rollSweep() {
      const ctx = ensureAudio();
      if (!ctx) return;
      try {
        const now = ctx.currentTime;
        const src = ctx.createBufferSource();
        src.buffer = makeNoiseBuffer(ctx, 0.14);
        const filter = ctx.createBiquadFilter();
        filter.type = "bandpass";
        filter.frequency.setValueAtTime(750, now);
        filter.frequency.linearRampToValueAtTime(1200, now + 0.12);
        const gain = ctx.createGain();
        gain.gain.setValueAtTime(0.11, now);
        gain.gain.exponentialRampToValueAtTime(0.001, now + 0.14);
        src.connect(filter).connect(gain).connect(ctx.destination);
        src.start(now);
      } catch (_) {}
    },

    pleatPinch(index) {
      const ctx = ensureAudio();
      if (!ctx) return;
      try {
        const scale = [523.25, 587.33, 659.25, 783.99, 880.0];
        const freq = scale[index % scale.length];
        const now = ctx.currentTime;
        const osc = ctx.createOscillator();
        const gain = ctx.createGain();
        osc.type = "sine";
        osc.frequency.setValueAtTime(freq, now);
        gain.gain.setValueAtTime(0.001, now);
        gain.gain.exponentialRampToValueAtTime(0.11, now + 0.01);
        gain.gain.exponentialRampToValueAtTime(0.001, now + 0.16);
        osc.connect(gain).connect(ctx.destination);
        osc.start(now);
        osc.stop(now + 0.17);
      } catch (_) {}
    },

    pleatMiss() {
      const ctx = ensureAudio();
      if (!ctx) return;
      try {
        const now = ctx.currentTime;
        const osc = ctx.createOscillator();
        const gain = ctx.createGain();
        osc.type = "sine";
        osc.frequency.setValueAtTime(150, now);
        osc.frequency.exponentialRampToValueAtTime(92, now + 0.11);
        gain.gain.setValueAtTime(0.12, now);
        gain.gain.exponentialRampToValueAtTime(0.001, now + 0.12);
        osc.connect(gain).connect(ctx.destination);
        osc.start(now);
        osc.stop(now + 0.13);
      } catch (_) {}
    },

    bellowsPuff() {
      const ctx = ensureAudio();
      if (!ctx) return;
      try {
        const now = ctx.currentTime;
        const src = ctx.createBufferSource();
        src.buffer = makeNoiseBuffer(ctx, 0.18);
        const filter = ctx.createBiquadFilter();
        filter.type = "lowpass";
        filter.frequency.setValueAtTime(420, now);
        filter.frequency.exponentialRampToValueAtTime(900, now + 0.16);
        const gain = ctx.createGain();
        gain.gain.setValueAtTime(0.16, now);
        gain.gain.exponentialRampToValueAtTime(0.001, now + 0.18);
        src.connect(filter).connect(gain).connect(ctx.destination);
        src.start(now);
      } catch (_) {}
    },

    lidReveal() {
      const ctx = ensureAudio();
      if (!ctx) return;
      try {
        const now = ctx.currentTime;
        const src = ctx.createBufferSource();
        src.buffer = makeNoiseBuffer(ctx, 0.55);
        const filter = ctx.createBiquadFilter();
        filter.type = "highpass";
        filter.frequency.setValueAtTime(1400, now);
        const nGain = ctx.createGain();
        nGain.gain.setValueAtTime(0.12, now);
        nGain.gain.exponentialRampToValueAtTime(0.001, now + 0.54);
        src.connect(filter).connect(nGain).connect(ctx.destination);
        src.start(now);

        [523.25, 659.25, 783.99].forEach((freq, i) => {
          const osc = ctx.createOscillator();
          const gain = ctx.createGain();
          osc.type = "sine";
          osc.frequency.setValueAtTime(freq, now + i * 0.08);
          gain.gain.setValueAtTime(0.09, now + i * 0.08);
          gain.gain.exponentialRampToValueAtTime(0.001, now + i * 0.08 + 0.45);
          osc.connect(gain).connect(ctx.destination);
          osc.start(now + i * 0.08);
          osc.stop(now + i * 0.08 + 0.46);
        });
      } catch (_) {}
    },
  };

  /* =========================================================
     CANVAS SETUP & SHARED DRAWING UTILITIES
     ========================================================= */
  const PAL = {
    board: "#2c231b",
    boardEdge: "#463728",
    parchment: "#f6efe0",
    dough: "#f5ead3",
    doughShadow: "#dcc8a3",
    gold: "#d19a3e",
    goldBright: "#ecc16b",
    vermilion: "#b54234",
    bamboo: "#5e7f63",
    ink: "#2b221a",
    steam: "rgba(252, 248, 238, 0.85)",
  };

  function setupCanvas(canvas, cssW, cssH) {
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    canvas.width = Math.round(cssW * dpr);
    canvas.height = Math.round(cssH * dpr);
    const ctx = canvas.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    return {
      ctx,
      w: cssW,
      h: cssH,
      getPos(e) {
        const rect = canvas.getBoundingClientRect();
        const scaleX = cssW / Math.max(1, rect.width);
        const scaleY = cssH / Math.max(1, rect.height);
        return {
          x: (e.clientX - rect.left) * scaleX,
          y: (e.clientY - rect.top) * scaleY,
        };
      },
    };
  }

  function drawBoardBackground(ctx, w, h) {
    const grad = ctx.createLinearGradient(0, 0, 0, h);
    grad.addColorStop(0, "#352a20");
    grad.addColorStop(1, "#241c15");
    ctx.fillStyle = grad;
    ctx.fillRect(0, 0, w, h);

    // Subtle wood grain planks
    ctx.strokeStyle = "rgba(246, 239, 224, 0.04)";
    ctx.lineWidth = 1;
    for (let y = 36; y < h; y += 44) {
      ctx.beginPath();
      ctx.moveTo(0, y);
      ctx.lineTo(w, y);
      ctx.stroke();
    }
  }

  function spawnParticleBurst(list, x, y, count, color, speed, sizeMin, sizeMax) {
    for (let i = 0; i < count; i += 1) {
      const a = Math.random() * Math.PI * 2;
      const v = (0.35 + Math.random() * 0.65) * speed;
      list.push({
        x,
        y,
        vx: Math.cos(a) * v,
        vy: Math.sin(a) * v - 0.5,
        r: sizeMin + Math.random() * (sizeMax - sizeMin),
        life: 1,
        decay: 0.025 + Math.random() * 0.02,
        color,
      });
    }
  }

  function updateAndDrawParticles(ctx, list) {
    for (let i = list.length - 1; i >= 0; i -= 1) {
      const p = list[i];
      p.x += p.vx;
      p.y += p.vy;
      p.vy += 0.03;
      p.life -= p.decay;
      if (p.life <= 0) {
        list.splice(i, 1);
        continue;
      }
      ctx.save();
      ctx.globalAlpha = Math.max(0, p.life);
      ctx.fillStyle = p.color;
      ctx.beginPath();
      ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();
    }
  }

  function clamp(v, lo, hi) {
    return Math.max(lo, Math.min(hi, v));
  }

  function buildShell(containerEl, title, progressText, quoteText) {
    containerEl.innerHTML = `
      <div class="mg-head">
        <span class="mg-title">${title}</span>
        <span class="mg-progress" id="mg-prog-el">${progressText}</span>
      </div>
      <p class="mg-inst" id="mg-inst-el">${quoteText}</p>
      <div class="mg-canvas-wrap">
        <canvas class="mg-canvas" id="mg-canvas"></canvas>
      </div>
      <div class="mg-feedback" id="mg-fb-el"></div>
      <div class="mg-actions" id="mg-actions-el"></div>
    `;
    return {
      progEl: containerEl.querySelector("#mg-prog-el"),
      instEl: containerEl.querySelector("#mg-inst-el"),
      canvas: containerEl.querySelector("#mg-canvas"),
      fbEl: containerEl.querySelector("#mg-fb-el"),
      actionsEl: containerEl.querySelector("#mg-actions-el"),
    };
  }

  /* =========================================================
     STEP 1: KNEAD (调水粉 + 按压回弹)
     ========================================================= */
  function mountKnead(containerEl, opts, registerCleanup) {
    const craftBonus = opts.craftBonus || 0;
    const ui = buildShell(
      containerEl,
      (opts.node && opts.node.order_label) || "第一步 · 和面",
      "阶段 1 / 2 · 调水粉",
      "外公批注：「水多了加面，面多了加水；轻重有度，感受面的脾气。」"
    );

    const { ctx, w, h, getPos } = setupCanvas(ui.canvas, 600, 270);
    const particles = [];

    let phase = "hydrate"; // 'hydrate' | 'knead'
    let hydration = 22; // 0..100
    const zoneMin = Math.max(40, 46 - craftBonus * 0.5);
    const zoneMax = Math.min(70, 64 + craftBonus * 0.5);
    let steadyTimer = 0;
    let overWet = false;
    let hadExtreme = false;

    let pressRound = 1;
    let pressHits = 0;
    let isHolding = false;
    let pressure = 0;
    let bounce = 0;
    let bounceVel = 0;
    let smoothness = 0.25;
    let rippleAlpha = 0;
    let finished = false;

    ui.fbEl.textContent = "盆里偏干散，试着「舀一勺水」或「撒一把粉」调到金色恰当区";
    ui.actionsEl.innerHTML = `
      <button type="button" class="btn btn-ghost" id="kn-water">舀一勺水</button>
      <button type="button" class="btn btn-ghost" id="kn-flour">撒一把粉</button>
      <button type="button" class="btn btn-primary hidden" id="kn-next">成团开揉</button>
    `;

    const btnWater = ui.actionsEl.querySelector("#kn-water");
    const btnFlour = ui.actionsEl.querySelector("#kn-flour");
    const btnNext = ui.actionsEl.querySelector("#kn-next");

    function updateHydrateBtns() {
      const inZone = hydration >= zoneMin && hydration <= zoneMax;
      btnNext.classList.toggle("hidden", !inZone);
      if (hydration > 74) {
        overWet = true;
        hadExtreme = true;
        ui.fbEl.textContent = "水多粘手啦！快「撒一把粉」救救场";
      } else if (hydration < 30) {
        ui.fbEl.textContent = "干粉结块了，再来一勺清水";
      } else if (inZone) {
        ui.fbEl.textContent = "干湿刚刚好！稳住即可成团开揉";
      } else if (hydration < zoneMin) {
        ui.fbEl.textContent = "差一点湿润，再点一滴水试试";
      } else {
        ui.fbEl.textContent = "稍微偏软了些，撒少许面粉";
      }
    }

    function enterKneadPhase() {
      if (phase !== "hydrate") return;
      phase = "knead";
      steadyTimer = 0;
      ui.progEl.textContent = "第 1 / 3 次揉压";
      ui.fbEl.textContent = "按住面团往下压（或按住空格），金环亮起时松手看回弹！";
      ui.actionsEl.innerHTML = `
        <button type="button" class="btn btn-primary" id="kn-press-btn">按住揉压面团</button>
      `;
      const pBtn = ui.actionsEl.querySelector("#kn-press-btn");
      pBtn.addEventListener("pointerdown", (e) => {
        e.preventDefault();
        startPress();
      });
      pBtn.addEventListener("pointerup", endPress);
      pBtn.addEventListener("pointercancel", endPress);
      pBtn.addEventListener("pointerleave", () => {
        if (isHolding) endPress();
      });
    }

    btnWater.addEventListener("click", () => {
      if (phase !== "hydrate") return;
      hydration = clamp(hydration + 14, 0, 100);
      steadyTimer = 0;
      SFX.waterDrop();
      spawnParticleBurst(particles, w / 2, h / 2 - 15, 14, "#b8dcf2", 2.4, 2, 4.5);
      updateHydrateBtns();
    });

    btnFlour.addEventListener("click", () => {
      if (phase !== "hydrate") return;
      hydration = clamp(hydration - 12, 0, 100);
      steadyTimer = 0;
      SFX.flourPuff();
      spawnParticleBurst(particles, w / 2, h / 2 - 15, 16, "#fbf5e8", 2.6, 2, 5);
      updateHydrateBtns();
    });

    btnNext.addEventListener("click", enterKneadPhase);

    function startPress() {
      if (phase !== "knead" || finished || isHolding) return;
      isHolding = true;
      pressure = 0.04;
    }

    function endPress() {
      if (phase !== "knead" || !isHolding || finished) return;
      isHolding = false;
      const pMin = Math.max(0.42, 0.5 - craftBonus * 0.008);
      const pMax = Math.min(0.88, 0.8 + craftBonus * 0.008);
      const ok = pressure >= pMin && pressure <= pMax;
      bounceVel = 0.16;
      rippleAlpha = 1;
      SFX.doughSquish(ok);

      if (ok) {
        pressHits += 1;
        smoothness = Math.min(1, smoothness + 0.25);
        spawnParticleBurst(particles, w / 2, h / 2 + 12, 16, "#f7ebd0", 2.8, 2, 4.5);
        ui.fbEl.textContent = "力道恰好，面团慢慢回弹，表皮光滑多了！";
      } else if (pressure < pMin) {
        smoothness = Math.min(1, smoothness + 0.08);
        ui.fbEl.textContent = "力度轻了些，面团还没揉透呢";
      } else {
        smoothness = Math.min(1, smoothness + 0.12);
        ui.fbEl.textContent = "按得太死啦，面筋收紧了些";
      }
      pressure = 0;

      if (pressRound >= 3) {
        finished = true;
        const quality =
          pressHits === 3 || (pressHits >= 2 && !hadExtreme)
            ? "惊艳"
            : pressHits >= 1
            ? "合格"
            : "普通";
        if (opts.onPetReact) {
          opts.onPetReact(
            quality === "惊艳" ? "cheer" : "happy",
            quality === "惊艳"
              ? "这面团揉得像剥壳鸡蛋，按下去呼呼回弹！"
              : "面团成团啦，带着手上余温继续往下走~"
          );
        }
        const tid = setTimeout(() => {
          opts.onComplete(quality, {
            smooth: Number(smoothness.toFixed(2)),
            overWet,
            quality,
          });
        }, 560);
        registerCleanup(() => clearTimeout(tid));
      } else {
        pressRound += 1;
        ui.progEl.textContent = `第 ${pressRound} / 3 次揉压`;
      }
    }

    function onPointerDown(e) {
      if (phase !== "knead") return;
      const pos = getPos(e);
      if (Math.hypot(pos.x - w / 2, pos.y - h / 2) <= 130) {
        e.preventDefault();
        startPress();
      }
    }

    function onKeyDown(e) {
      if (e.code === "Space" && !e.repeat && phase === "knead" && !finished) {
        e.preventDefault();
        startPress();
      }
    }

    function onKeyUp(e) {
      if (e.code === "Space" && phase === "knead" && isHolding) {
        e.preventDefault();
        endPress();
      }
    }

    ui.canvas.addEventListener("pointerdown", onPointerDown);
    window.addEventListener("pointerup", endPress);
    window.addEventListener("pointercancel", endPress);
    window.addEventListener("keydown", onKeyDown);
    window.addEventListener("keyup", onKeyUp);
    registerCleanup(() => {
      ui.canvas.removeEventListener("pointerdown", onPointerDown);
      window.removeEventListener("pointerup", endPress);
      window.removeEventListener("pointercancel", endPress);
      window.removeEventListener("keydown", onKeyDown);
      window.removeEventListener("keyup", onKeyUp);
    });

    let lastTs = performance.now();
    let rafId = 0;

    function frame(now) {
      const dt = Math.min(0.05, (now - lastTs) / 1000);
      lastTs = now;

      if (phase === "hydrate") {
        if (hydration >= zoneMin && hydration <= zoneMax) {
          steadyTimer += dt;
          if (steadyTimer >= 1.15) {
            enterKneadPhase();
          }
        } else {
          steadyTimer = 0;
        }
      } else if (phase === "knead") {
        if (isHolding) {
          pressure = Math.min(1, pressure + dt * 0.85);
          if (Math.random() < 0.25) {
            spawnParticleBurst(particles, w / 2 + (Math.random() - 0.5) * 90, h / 2 + 24, 1, "#f7eedb", 1.1, 1.5, 3);
          }
        }
        bounce += bounceVel;
        bounceVel = (bounceVel - bounce * 0.26) * 0.78;
        rippleAlpha = Math.max(0, rippleAlpha - dt * 2.2);
      }

      drawBoardBackground(ctx, w, h);

      // Wooden basin rim
      const cx = w / 2;
      const cy = h / 2 - 4;
      ctx.save();
      ctx.fillStyle = "#5c432c";
      ctx.strokeStyle = "#9c7850";
      ctx.lineWidth = 4;
      ctx.beginPath();
      ctx.ellipse(cx, cy + 6, 136, 90, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();

      ctx.fillStyle = "#412f1f";
      ctx.beginPath();
      ctx.ellipse(cx, cy + 4, 120, 76, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();

      if (phase === "hydrate") {
        // Draw dry lumps vs smooth vs sticky wet dough
        const wetRatio = hydration / 100;
        ctx.save();
        if (hydration < zoneMin) {
          // Crumbly lumps
          ctx.fillStyle = "#efe2c6";
          const lumps = [
            [-34, -8, 22], [18, -14, 24], [-10, 14, 26], [36, 12, 18], [-44, 14, 16], [2, -2, 28],
          ];
          lumps.forEach(([ox, oy, r]) => {
            ctx.beginPath();
            ctx.arc(cx + ox, cy + oy, r * (0.8 + wetRatio * 0.4), 0, Math.PI * 2);
            ctx.fill();
          });
        } else if (hydration > zoneMax) {
          // Sticky wet glossy dough
          ctx.fillStyle = "#eadab8";
          ctx.beginPath();
          ctx.ellipse(cx, cy + 6, 86, 52, 0, 0, Math.PI * 2);
          ctx.fill();
          ctx.fillStyle = "rgba(255, 255, 255, 0.32)";
          ctx.beginPath();
          ctx.ellipse(cx - 24, cy - 8, 28, 12, -0.3, 0, Math.PI * 2);
          ctx.fill();
        } else {
          // Golden smooth ball
          ctx.fillStyle = PAL.dough;
          ctx.beginPath();
          ctx.ellipse(cx, cy + 4, 72, 54, 0, 0, Math.PI * 2);
          ctx.fill();
        }
        ctx.restore();

        // Hydration bar at bottom of canvas
        const bx = 130;
        const bw = w - 260;
        const by = h - 32;
        ctx.fillStyle = "rgba(20, 16, 12, 0.78)";
        ctx.fillRect(bx, by, bw, 12);
        const zx = bx + (zoneMin / 100) * bw;
        const zw = ((zoneMax - zoneMin) / 100) * bw;
        ctx.fillStyle = "rgba(209, 154, 62, 0.48)";
        ctx.fillRect(zx, by, zw, 12);
        ctx.strokeStyle = PAL.gold;
        ctx.lineWidth = 1.5;
        ctx.strokeRect(zx, by, zw, 12);

        const px = bx + (hydration / 100) * bw;
        ctx.fillStyle = PAL.parchment;
        ctx.beginPath();
        ctx.arc(px, by + 6, 7, 0, Math.PI * 2);
        ctx.fill();

        ctx.fillStyle = PAL.parchment;
        ctx.font = "12px sans-serif";
        ctx.textAlign = "left";
        ctx.fillText("干粉", bx - 34, by + 10);
        ctx.textAlign = "right";
        ctx.fillText("太湿", bx + bw + 34, by + 10);
      } else {
        // Kneading squash & stretch dough
        const squash = isHolding ? pressure * 0.28 : -bounce * 0.45;
        const sx = 1 + squash;
        const sy = 1 - squash * 0.8;

        if (rippleAlpha > 0) {
          ctx.save();
          ctx.strokeStyle = `rgba(236, 193, 107, ${rippleAlpha})`;
          ctx.lineWidth = 3;
          ctx.beginPath();
          ctx.ellipse(cx, cy + 4, 78 + (1 - rippleAlpha) * 35, 58 + (1 - rippleAlpha) * 26, 0, 0, Math.PI * 2);
          ctx.stroke();
          ctx.restore();
        }

        ctx.save();
        ctx.translate(cx, cy + 4);
        ctx.scale(sx, sy);

        const dGrad = ctx.createRadialGradient(-18, -16, 8, 0, 0, 74);
        dGrad.addColorStop(0, "#fff8eb");
        dGrad.addColorStop(1, PAL.doughShadow);
        ctx.fillStyle = dGrad;
        ctx.beginPath();
        ctx.ellipse(0, 0, 72, 54, 0, 0, Math.PI * 2);
        ctx.fill();

        // Rough speckles disappear as smoothness rises
        const speckleAlpha = Math.max(0, 0.45 - smoothness * 0.45);
        if (speckleAlpha > 0.03) {
          ctx.fillStyle = `rgba(140, 112, 74, ${speckleAlpha})`;
          [[-24, -10], [18, -16], [28, 12], [-14, 18], [4, -4]].forEach(([dx, dy]) => {
            ctx.beginPath();
            ctx.arc(dx, dy, 3.2, 0, Math.PI * 2);
            ctx.fill();
          });
        }
        ctx.restore();

        // Pressure ring indicator
        const pMin = Math.max(0.42, 0.5 - craftBonus * 0.008);
        const pMax = Math.min(0.88, 0.8 + craftBonus * 0.008);
        const inGolden = pressure >= pMin && pressure <= pMax;
        ctx.save();
        ctx.strokeStyle = inGolden ? PAL.goldBright : "rgba(246, 239, 224, 0.25)";
        ctx.lineWidth = inGolden ? 4 : 2;
        ctx.beginPath();
        ctx.arc(cx, cy + 4, 92, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * (isHolding ? pressure : 1));
        ctx.stroke();
        ctx.restore();

        ctx.fillStyle = inGolden ? PAL.goldBright : PAL.parchment;
        ctx.font = "bold 13px sans-serif";
        ctx.textAlign = "center";
        ctx.fillText(
          isHolding ? (inGolden ? "金圈亮了！松手！" : pressure > pMax ? "太用力啦，快松手！" : "继续按压…") : "按住面团或空格揉压",
          cx,
          h - 18
        );
      }

      updateAndDrawParticles(ctx, particles);
      rafId = requestAnimationFrame(frame);
    }

    rafId = requestAnimationFrame(frame);
    registerCleanup(() => cancelAnimationFrame(rafId));
  }

  /* =========================================================
     STEP 2: FILLING (长按控量倒料 + 顺时针画圈上劲)
     ========================================================= */
  function mountFilling(containerEl, opts, registerCleanup) {
    const craftBonus = opts.craftBonus || 0;
    const ui = buildShell(
      containerEl,
      (opts.node && opts.node.order_label) || "第二步 · 调馅",
      "阶段 1 / 2 · 下料",
      "外公批注：「酱油别贪多，顺着一个方向搅，馅才不会散。」"
    );

    const { ctx, w, h, getPos } = setupCanvas(ui.canvas, 600, 270);
    const particles = [];

    let phase = "season"; // 'season' | 'stir'
    let soyLevel = 0; // 0..1; golden 0.36..0.76; >0.82 = salty
    let pouringSoy = false;
    let soyLocked = false;
    let wineAdded = false;
    let scallionAdded = false;
    const scallions = [];

    let bindProgress = 0; // 0..1
    let reversePenalty = 0;
    let isStirring = false;
    let lastAngle = null;
    let swirlAngle = 0;
    let pointerPos = { x: w / 2, y: h / 2 };
    let warnFlash = 0;
    let finished = false;

    ui.fbEl.textContent = "先长按倒酱油（别倒过头），再加料酒与葱花";
    ui.actionsEl.innerHTML = `
      <button type="button" class="btn btn-primary" id="fl-soy">按住倒酱油</button>
      <button type="button" class="btn btn-ghost" id="fl-wine">加一勺料酒</button>
      <button type="button" class="btn btn-ghost" id="fl-scallion">撒一把葱花</button>
    `;

    const btnSoy = ui.actionsEl.querySelector("#fl-soy");
    const btnWine = ui.actionsEl.querySelector("#fl-wine");
    const btnScallion = ui.actionsEl.querySelector("#fl-scallion");

    function checkSeasonReady() {
      if (soyLocked && wineAdded && scallionAdded && phase === "season") {
        phase = "stir";
        ui.progEl.textContent = "阶段 2 / 2 · 顺时针搅打";
        ui.fbEl.textContent = "按住碗里顺时针画圈搅打上劲（也可用空格辅助）！";
        ui.actionsEl.innerHTML = `
          <button type="button" class="btn btn-primary" id="fl-stir-btn">点按顺时针搅一下</button>
        `;
        ui.actionsEl.querySelector("#fl-stir-btn").addEventListener("click", () => {
          nudgeStir(0.11);
        });
      }
    }

    function stopSoyPour() {
      if (!pouringSoy) return;
      pouringSoy = false;
      if (soyLevel > 0.08) {
        soyLocked = true;
        btnSoy.disabled = true;
        btnSoy.textContent = soyLevel > 0.82 ? "酱油（偏多）" : "酱油已落";
        checkSeasonReady();
      }
    }

    btnSoy.addEventListener("pointerdown", (e) => {
      if (soyLocked) return;
      e.preventDefault();
      pouringSoy = true;
    });
    window.addEventListener("pointerup", stopSoyPour);
    window.addEventListener("pointercancel", stopSoyPour);

    btnWine.addEventListener("click", () => {
      if (wineAdded) return;
      wineAdded = true;
      btnWine.disabled = true;
      btnWine.textContent = "料酒已入";
      SFX.waterDrop();
      spawnParticleBurst(particles, w / 2, h / 2, 14, "#f4dd99", 2.3, 2, 4);
      checkSeasonReady();
    });

    btnScallion.addEventListener("click", () => {
      if (scallionAdded) return;
      scallionAdded = true;
      btnScallion.disabled = true;
      btnScallion.textContent = "葱花已撒";
      SFX.flourPuff();
      for (let i = 0; i < 20; i += 1) {
        const a = Math.random() * Math.PI * 2;
        const r = Math.random() * 58;
        scallions.push({ a, r, rot: Math.random() * Math.PI });
      }
      checkSeasonReady();
    });

    function finishFilling() {
      if (finished) return;
      finished = true;
      const salty = soyLevel > 0.82;
      const lightSoy = soyLevel < 0.34;
      const quality =
        !salty && !lightSoy && reversePenalty <= 2
          ? "惊艳"
          : salty && reversePenalty >= 4
          ? "普通"
          : "合格";

      if (opts.onPetReact) {
        opts.onPetReact(
          quality === "惊艳" ? "cheer" : "happy",
          salty
            ? "酱油稍微厚了点，不过葱花香气已经把肉馅兜住啦~"
            : "顺着一个方向搅出亮泽了，肉馅真抱团！"
        );
      }

      const tid = setTimeout(() => {
        opts.onComplete(quality, {
          salty,
          reverseCount: reversePenalty,
          gloss: Number(bindProgress.toFixed(2)),
          quality,
        });
      }, 450);
      registerCleanup(() => clearTimeout(tid));
    }

    const turnsNeeded = Math.max(2.4, 3.3 - craftBonus * 0.08);
    const radNeeded = turnsNeeded * Math.PI * 2;

    function nudgeStir(progressDelta) {
      if (phase !== "stir" || finished) return;
      bindProgress = clamp(bindProgress + progressDelta, 0, 1);
      swirlAngle += 0.42;
      SFX.stirTick();
      spawnParticleBurst(particles, w / 2 + (Math.random() - 0.5) * 40, h / 2 + (Math.random() - 0.5) * 30, 3, "#f7ebd0", 1.2, 1.5, 2.5);
      if (bindProgress >= 1) finishFilling();
    }

    function onPointerDown(e) {
      if (phase !== "stir" || finished) return;
      e.preventDefault();
      isStirring = true;
      pointerPos = getPos(e);
      lastAngle = Math.atan2(pointerPos.y - h / 2, pointerPos.x - w / 2);
    }

    function onPointerMove(e) {
      if (phase !== "stir" || !isStirring || finished) return;
      pointerPos = getPos(e);
      const ang = Math.atan2(pointerPos.y - h / 2, pointerPos.x - w / 2);
      if (lastAngle !== null) {
        let d = ang - lastAngle;
        while (d > Math.PI) d -= Math.PI * 2;
        while (d < -Math.PI) d += Math.PI * 2;
        if (d > 0.025) {
          bindProgress = clamp(bindProgress + d / radNeeded, 0, 1);
          swirlAngle += d * 0.7;
          SFX.stirTick();
          ui.fbEl.textContent =
            bindProgress < 0.5 ? "顺时针搅动中，肉馅开始抱团…" : "快上劲啦，葱香和肉香融在一起！";
          if (bindProgress >= 1) finishFilling();
        } else if (d < -0.06) {
          bindProgress = clamp(bindProgress - Math.abs(d) / (radNeeded * 1.6), 0, 1);
          reversePenalty += 1;
          warnFlash = 0.8;
          ui.fbEl.textContent = "搅反啦！顺时针画圈，馅才不会散~";
        }
      }
      lastAngle = ang;
    }

    function onPointerUp() {
      isStirring = false;
      lastAngle = null;
    }

    function onKeyDown(e) {
      if (e.code === "Space" && phase === "stir" && !finished) {
        e.preventDefault();
        nudgeStir(0.11);
      }
    }

    ui.canvas.addEventListener("pointerdown", onPointerDown);
    ui.canvas.addEventListener("pointermove", onPointerMove);
    window.addEventListener("pointerup", onPointerUp);
    window.addEventListener("pointercancel", onPointerUp);
    window.addEventListener("keydown", onKeyDown);
    registerCleanup(() => {
      ui.canvas.removeEventListener("pointerdown", onPointerDown);
      ui.canvas.removeEventListener("pointermove", onPointerMove);
      window.removeEventListener("pointerup", stopSoyPour);
      window.removeEventListener("pointercancel", stopSoyPour);
      window.removeEventListener("pointerup", onPointerUp);
      window.removeEventListener("pointercancel", onPointerUp);
      window.removeEventListener("keydown", onKeyDown);
    });

    let lastTs = performance.now();
    let rafId = 0;

    function frame(now) {
      const dt = Math.min(0.05, (now - lastTs) / 1000);
      lastTs = now;

      if (pouringSoy && !soyLocked) {
        soyLevel = clamp(soyLevel + dt * 0.68, 0, 1);
        SFX.pourTick();
        if (Math.random() < 0.4) {
          spawnParticleBurst(particles, w / 2, h / 2 - 20, 1, "#5c2f18", 1.2, 2, 3.5);
        }
        if (soyLevel > 0.82) {
          ui.fbEl.textContent = "哎呀，酱油倒多啦！快松手";
        } else if (soyLevel >= 0.36) {
          ui.fbEl.textContent = "色泽红润恰到好处，可以松手了";
        }
        if (soyLevel >= 1) stopSoyPour();
      }
      warnFlash = Math.max(0, warnFlash - dt * 1.8);

      drawBoardBackground(ctx, w, h);

      const cx = w / 2;
      const cy = h / 2;

      // Ceramic bowl
      ctx.save();
      ctx.fillStyle = "#e8dfd0";
      ctx.strokeStyle = "#b59b73";
      ctx.lineWidth = 4;
      ctx.beginPath();
      ctx.arc(cx, cy, 98, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();

      ctx.fillStyle = "#cfc3ae";
      ctx.beginPath();
      ctx.arc(cx, cy, 86, 0, Math.PI * 2);
      ctx.fill();

      // Meat filling tinted by soyLevel
      const r = Math.round(218 - soyLevel * 92);
      const g = Math.round(145 - soyLevel * 76);
      const b = Math.round(126 - soyLevel * 74);
      const meatColor = `rgb(${r},${g},${b})`;
      const meatRadius = 76 - bindProgress * 9;

      ctx.fillStyle = meatColor;
      ctx.beginPath();
      ctx.arc(cx, cy, meatRadius, 0, Math.PI * 2);
      ctx.fill();

      // Gloss highlight increases with bindProgress
      if (bindProgress > 0.1) {
        ctx.fillStyle = `rgba(255, 240, 210, ${bindProgress * 0.28})`;
        ctx.beginPath();
        ctx.ellipse(cx - 22, cy - 22, 28, 12, -0.5, 0, Math.PI * 2);
        ctx.fill();
      }

      // Scallions rotating with swirlAngle
      scallions.forEach((sc) => {
        const ang = sc.a + swirlAngle;
        const rr = sc.r * (1 - bindProgress * 0.25);
        const sx = cx + Math.cos(ang) * rr;
        const sy = cy + Math.sin(ang) * rr;
        ctx.save();
        ctx.translate(sx, sy);
        ctx.rotate(sc.rot + swirlAngle);
        ctx.fillStyle = "#6aa063";
        ctx.fillRect(-5, -2.5, 10, 5);
        ctx.restore();
      });

      // Soy pouring stream
      if (pouringSoy) {
        ctx.strokeStyle = "#45210f";
        ctx.lineWidth = 6;
        ctx.beginPath();
        ctx.moveTo(cx + 35, 18);
        ctx.quadraticCurveTo(cx + 12, 60, cx, cy - 8);
        ctx.stroke();
      }

      // Season soy arc meter
      if (phase === "season") {
        ctx.strokeStyle = "rgba(255,255,255,0.16)";
        ctx.lineWidth = 6;
        ctx.beginPath();
        ctx.arc(cx, cy, 112, -Math.PI * 0.8, -Math.PI * 0.2);
        ctx.stroke();

        ctx.strokeStyle = soyLevel > 0.82 ? PAL.vermilion : soyLevel >= 0.36 ? PAL.goldBright : "#9e6b3f";
        ctx.beginPath();
        ctx.arc(cx, cy, 112, -Math.PI * 0.8, -Math.PI * 0.8 + Math.PI * 0.6 * soyLevel);
        ctx.stroke();
      }

      // Stir phase guide + chopsticks + progress bar
      if (phase === "stir") {
        ctx.strokeStyle = warnFlash > 0 ? PAL.vermilion : "rgba(236, 193, 107, 0.55)";
        ctx.lineWidth = 2.5;
        ctx.setLineDash([6, 6]);
        ctx.beginPath();
        ctx.arc(cx, cy, 52, 0, Math.PI * 1.65);
        ctx.stroke();
        ctx.setLineDash([]);

        // Arrowhead for clockwise
        ctx.fillStyle = PAL.goldBright;
        ctx.beginPath();
        ctx.moveTo(cx + 26, cy - 44);
        ctx.lineTo(cx + 18, cy - 55);
        ctx.lineTo(cx + 34, cy - 53);
        ctx.closePath();
        ctx.fill();

        // Chopsticks
        const tipX = isStirring ? clamp(pointerPos.x, cx - 80, cx + 80) : cx + Math.cos(swirlAngle) * 28;
        const tipY = isStirring ? clamp(pointerPos.y, cy - 80, cy + 80) : cy + Math.sin(swirlAngle) * 28;
        ctx.strokeStyle = "#cfa76e";
        ctx.lineWidth = 4;
        ctx.lineCap = "round";
        ctx.beginPath();
        ctx.moveTo(tipX - 4, tipY);
        ctx.lineTo(tipX + 66, tipY - 88);
        ctx.moveTo(tipX + 6, tipY + 4);
        ctx.lineTo(tipX + 82, tipY - 82);
        ctx.stroke();

        // Cohesive progress bar
        ctx.fillStyle = "rgba(20, 16, 12, 0.78)";
        ctx.fillRect(150, h - 28, w - 300, 10);
        ctx.fillStyle = PAL.goldBright;
        ctx.fillRect(150, h - 28, (w - 300) * bindProgress, 10);
      }
      ctx.restore();

      updateAndDrawParticles(ctx, particles);
      rafId = requestAnimationFrame(frame);
    }

    rafId = requestAnimationFrame(frame);
    registerCleanup(() => cancelAnimationFrame(rafId));
  }

  /* =========================================================
     STEP 3: WRAPPER (转皮推边擀压 + 实时截面厚薄)
     ========================================================= */
  function mountWrapper(containerEl, opts, registerCleanup) {
    const craftBonus = opts.craftBonus || 0;
    const ui = buildShell(
      containerEl,
      (opts.node && opts.node.order_label) || "第三步 · 制皮",
      "0 / 6 边",
      "外公批注：「中间留骨，边上留路——顺着光环把边缘往外推薄。」"
    );

    const { ctx, w, h, getPos } = setupCanvas(ui.canvas, 600, 270);
    const particles = [];

    const SECTORS = 8;
    const rimThin = new Array(SECTORS).fill(0.15);
    let activeSector = 0;
    let rolledCount = 0;
    let centerThick = 1.0;
    let torn = false;
    let boardRot = 0;
    let targetRot = 0;
    let dragStart = null;
    let dragCurr = null;
    let finished = false;

    const cx = w / 2;
    const cy = h / 2 + 22;
    const R = 74;

    ui.fbEl.textContent = "从面皮发光处向外拖推（或按空格推擀一圈）";
    ui.actionsEl.innerHTML = `
      <button type="button" class="btn btn-primary" id="wr-roll-btn">转皮推薄一侧</button>
    `;
    ui.actionsEl.querySelector("#wr-roll-btn").addEventListener("click", () => {
      performGoodRoll();
    });

    function performGoodRoll() {
      if (finished) return;
      rimThin[activeSector] = clamp(rimThin[activeSector] + 0.85, 0, 1);
      rolledCount += 1;
      activeSector = (activeSector + 1) % SECTORS;
      targetRot += Math.PI / 4;
      SFX.rollSweep();
      spawnParticleBurst(particles, cx, cy, 10, "#fbf5e8", 2.0, 1.5, 3.5);
      ui.progEl.textContent = `${Math.min(6, rolledCount)} / 6 边`;
      ui.fbEl.textContent =
        rolledCount < 4 ? "边缘变薄啦，左手转皮再推下一边！" : "外圈匀称透光，中间还留着厚骨！";

      if (rolledCount >= 6) {
        finishWrapper();
      }
    }

    function punishCenter() {
      if (finished) return;
      centerThick = clamp(centerThick - 0.24, 0.15, 1.0);
      SFX.pleatMiss();
      if (centerThick < 0.42) {
        torn = true;
        ui.fbEl.textContent = "哎呀，正中心擀太薄差点破掉啦！";
      } else {
        ui.fbEl.textContent = "别压正中间！中心要留骨兜汤，往外边推~";
      }
    }

    function finishWrapper() {
      if (finished) return;
      finished = true;
      const rimAvg = rimThin.reduce((a, b) => a + b, 0) / SECTORS;
      const quality =
        !torn && centerThick >= 0.65 && rimAvg >= 0.6
          ? "惊艳"
          : !torn && centerThick >= 0.45
          ? "合格"
          : "普通";

      if (opts.onPetReact) {
        opts.onPetReact(
          quality === "惊艳" ? "cheer" : "happy",
          torn
            ? "中心压薄了些，包的时候小心露汤哦~"
            : "中间厚、四周薄，这张皮最会兜住热汤啦！"
        );
      }

      const tid = setTimeout(() => {
        opts.onComplete(quality, {
          centerThick: Number(centerThick.toFixed(2)),
          rimAvg: Number(rimAvg.toFixed(2)),
          torn,
          quality,
        });
      }, 450);
      registerCleanup(() => clearTimeout(tid));
    }

    function onPointerDown(e) {
      if (finished) return;
      e.preventDefault();
      dragStart = getPos(e);
      dragCurr = dragStart;
    }

    function onPointerMove(e) {
      if (!dragStart || finished) return;
      dragCurr = getPos(e);
    }

    function onPointerUp() {
      if (!dragStart || !dragCurr || finished) return;
      const d0 = Math.hypot(dragStart.x - cx, dragStart.y - cy);
      const d1 = Math.hypot(dragCurr.x - cx, dragCurr.y - cy);
      const swipeLen = Math.hypot(dragCurr.x - dragStart.x, dragCurr.y - dragStart.y);

      if (swipeLen < 12) {
        // Gentle tap on outer rim counts as light roll
        if (d0 >= R * 0.35 && d0 <= R * 1.45) {
          performGoodRoll();
        } else if (d0 < R * 0.32) {
          punishCenter();
        }
      } else if (d0 < R * 0.28 && d1 < R * 0.42) {
        punishCenter();
      } else if (d1 > d0 + 8 || d1 >= R * 0.55) {
        performGoodRoll();
      } else {
        performGoodRoll();
      }

      dragStart = null;
      dragCurr = null;
    }

    function onKeyDown(e) {
      if (e.code === "Space" && !e.repeat && !finished) {
        e.preventDefault();
        performGoodRoll();
      }
    }

    ui.canvas.addEventListener("pointerdown", onPointerDown);
    ui.canvas.addEventListener("pointermove", onPointerMove);
    window.addEventListener("pointerup", onPointerUp);
    window.addEventListener("pointercancel", onPointerUp);
    window.addEventListener("keydown", onKeyDown);
    registerCleanup(() => {
      ui.canvas.removeEventListener("pointerdown", onPointerDown);
      ui.canvas.removeEventListener("pointermove", onPointerMove);
      window.removeEventListener("pointerup", onPointerUp);
      window.removeEventListener("pointercancel", onPointerUp);
      window.removeEventListener("keydown", onKeyDown);
    });

    let rafId = 0;

    function frame() {
      boardRot += (targetRot - boardRot) * 0.16;
      drawBoardBackground(ctx, w, h);

      // Top real-time cross section diagram
      const csX = cx;
      const csY = 38;
      const avgRim = rimThin.reduce((a, b) => a + b, 0) / SECTORS;
      const edgeH = Math.max(3, 14 - avgRim * 10);
      const midH = Math.max(4, 18 * centerThick);
      ctx.save();
      ctx.fillStyle = "rgba(20, 16, 12, 0.55)";
      ctx.fillRect(cx - 135, 10, 270, 52);
      ctx.fillStyle = PAL.dough;
      ctx.strokeStyle = PAL.gold;
      ctx.lineWidth = 1.5;
      ctx.beginPath();
      ctx.moveTo(csX - 90, csY - edgeH);
      ctx.quadraticCurveTo(csX, csY - midH * 1.4, csX + 90, csY - edgeH);
      ctx.lineTo(csX + 90, csY + edgeH);
      ctx.quadraticCurveTo(csX, csY + midH * 0.8, csX - 90, csY + edgeH);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();

      ctx.fillStyle = PAL.parchment;
      ctx.font = "11px sans-serif";
      ctx.textAlign = "center";
      ctx.fillText("实时截面：中间留骨 · 边缘留路", csX, 56);
      ctx.restore();

      // Dough disc with 8 sectors
      ctx.save();
      ctx.translate(cx, cy);
      ctx.rotate(boardRot);

      const radiusBonus = (rimThin.filter((v) => v > 0.6).length / SECTORS) * 16;
      const currR = R + radiusBonus;

      ctx.fillStyle = PAL.dough;
      ctx.strokeStyle = "#fff8e8";
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.arc(0, 0, currR, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();

      // Center thicker mound
      const cGrad = ctx.createRadialGradient(0, 0, 2, 0, 0, 34);
      cGrad.addColorStop(0, torn ? "rgba(181, 66, 52, 0.45)" : "rgba(255, 250, 238, 0.9)");
      cGrad.addColorStop(1, "rgba(245, 234, 211, 0)");
      ctx.fillStyle = cGrad;
      ctx.beginPath();
      ctx.arc(0, 0, 34, 0, Math.PI * 2);
      ctx.fill();

      if (torn) {
        ctx.strokeStyle = PAL.vermilion;
        ctx.lineWidth = 2;
        ctx.beginPath();
        ctx.moveTo(-7, -4);
        ctx.lineTo(6, 5);
        ctx.moveTo(5, -5);
        ctx.lineTo(-4, 6);
        ctx.stroke();
      }
      ctx.restore();

      // Active target arc highlight (unrotated screen-space at top-right/top)
      const targetAngle = -Math.PI / 2;
      ctx.save();
      ctx.strokeStyle = PAL.goldBright;
      ctx.lineWidth = 4;
      ctx.beginPath();
      ctx.arc(cx, cy, currR + 6, targetAngle - 0.35, targetAngle + 0.35);
      ctx.stroke();

      // Outward push arrow
      ctx.strokeStyle = PAL.goldBright;
      ctx.lineWidth = 2.5;
      ctx.beginPath();
      ctx.moveTo(cx, cy - 38);
      ctx.lineTo(cx, cy - currR - 18);
      ctx.lineTo(cx - 7, cy - currR - 10);
      ctx.moveTo(cx, cy - currR - 18);
      ctx.lineTo(cx + 7, cy - currR - 10);
      ctx.stroke();
      ctx.restore();

      // Drag trace rolling pin
      if (dragStart && dragCurr) {
        ctx.save();
        ctx.strokeStyle = "rgba(236, 193, 107, 0.7)";
        ctx.lineWidth = 5;
        ctx.lineCap = "round";
        ctx.beginPath();
        ctx.moveTo(dragStart.x, dragStart.y);
        ctx.lineTo(dragCurr.x, dragCurr.y);
        ctx.stroke();
        ctx.restore();
      }

      updateAndDrawParticles(ctx, particles);
      rafId = requestAnimationFrame(frame);
    }

    rafId = requestAnimationFrame(frame);
    registerCleanup(() => cancelAnimationFrame(rafId));
  }

  /* =========================================================
     STEP 4: PLEAT (沿圆周滑动/节拍收 22 褶 + 拧顶封口)
     ========================================================= */
  function mountPleat(containerEl, opts, registerCleanup) {
    const craftBonus = opts.craftBonus || 0;
    const saltyFilling = !!(opts.metrics && opts.metrics.filling && opts.metrics.filling.salty);
    const ui = buildShell(
      containerEl,
      (opts.node && opts.node.order_label) || "第四步 · 包馅",
      "0 / 22 褶",
      "外公批注：「褶是给汤走的路，不多不少。沿边顺时针轻滑或踩点轻捏。」"
    );

    const { ctx, w, h, getPos } = setupCanvas(ui.canvas, 600, 270);
    const particles = [];

    const cx = w / 2;
    const cy = h / 2 + 4;
    const R = 94;

    let pleatIdx = 0; // 0..21
    let hits = 0;
    let leakCount = 0;
    const pleatStates = []; // { angle, hit }
    let ringStarted = performance.now();
    let sealingPhase = false;
    let sealHold = 0;
    let isPointerDown = false;
    let finished = false;

    ui.fbEl.textContent = "沿金圈顺时针轻滑过亮点，或直接点捏 / 按空格！";
    ui.actionsEl.innerHTML = `
      <button type="button" class="btn btn-primary" id="pl-hit-btn">捏下这一褶</button>
    `;
    const hitBtn = ui.actionsEl.querySelector("#pl-hit-btn");
    hitBtn.addEventListener("click", () => {
      if (sealingPhase) {
        completeSeal();
      } else {
        pinchCurrent(true);
      }
    });

    function getNodePos(idx) {
      const slot = idx % 11;
      const angle = -Math.PI / 2 + (slot / 11) * Math.PI * 2;
      return {
        angle,
        x: cx + Math.cos(angle) * R,
        y: cy + Math.sin(angle) * R,
      };
    }

    function pinchCurrent(byAction) {
      if (finished || sealingPhase) return;
      const { angle, x, y } = getNodePos(pleatIdx);
      const isHit = !!byAction;
      pleatStates.push({ angle, hit: isHit });

      if (isHit) {
        hits += 1;
        SFX.pleatPinch(pleatIdx);
        spawnParticleBurst(particles, x, y, 7, "#ecc16b", 2.0, 1.5, 3);
        ui.fbEl.textContent =
          pleatIdx < 10
            ? "这一褶匀称利落！"
            : pleatIdx === 10
            ? "上半 11 褶收好，顺势接下半圈！"
            : "褶子一圈圈合拢了！";
      } else {
        leakCount += 1;
        SFX.pleatMiss();
        ui.fbEl.textContent = "这一褶稍慢了一拍，略微露出一丁点馅";
      }

      pleatIdx += 1;
      ringStarted = performance.now();
      ui.progEl.textContent = `${pleatIdx} / 22 褶`;

      if (pleatIdx >= 22) {
        sealingPhase = true;
        ui.progEl.textContent = "最后一步 · 收口";
        ui.fbEl.textContent = "22 褶到位！按住包子中央（或点击封口）一拧封顶！";
        hitBtn.textContent = "一拧封口";
      }
    }

    function completeSeal() {
      if (finished) return;
      finished = true;
      sealHold = 1;
      SFX.pleatPinch(4);
      spawnParticleBurst(particles, cx, cy, 18, "#f7ebd0", 2.6, 2, 4);
      const quality = hits >= 17 ? "惊艳" : hits >= 10 ? "合格" : "普通";

      if (opts.onPetReact) {
        opts.onPetReact(
          quality === "惊艳" ? "cheer" : "happy",
          leakCount >= 4
            ? "嘿嘿，有几褶没捏紧露了点肉馅，待会儿进笼看着可可爱爱~"
            : "廿二个褶齐齐整整，像一朵含苞的小白花！"
        );
      }

      const tid = setTimeout(() => {
        opts.onComplete(quality, {
          hits,
          leakCount,
          quality,
        });
      }, 450);
      registerCleanup(() => clearTimeout(tid));
    }

    function onPointerDown(e) {
      if (finished) return;
      e.preventDefault();
      isPointerDown = true;
      if (sealingPhase) {
        completeSeal();
        return;
      }
      const pos = getPos(e);
      if (Math.hypot(pos.x - cx, pos.y - cy) <= R + 45) {
        pinchCurrent(true);
      }
    }

    function onPointerMove(e) {
      if (!isPointerDown || finished || sealingPhase) return;
      const pos = getPos(e);
      const target = getNodePos(pleatIdx);
      if (Math.hypot(pos.x - target.x, pos.y - target.y) <= 36) {
        pinchCurrent(true);
      }
    }

    function onPointerUp() {
      isPointerDown = false;
    }

    function onKeyDown(e) {
      if (e.code === "Space" && !e.repeat && !finished) {
        e.preventDefault();
        if (sealingPhase) completeSeal();
        else pinchCurrent(true);
      }
    }

    ui.canvas.addEventListener("pointerdown", onPointerDown);
    ui.canvas.addEventListener("pointermove", onPointerMove);
    window.addEventListener("pointerup", onPointerUp);
    window.addEventListener("pointercancel", onPointerUp);
    window.addEventListener("keydown", onKeyDown);
    registerCleanup(() => {
      ui.canvas.removeEventListener("pointerdown", onPointerDown);
      ui.canvas.removeEventListener("pointermove", onPointerMove);
      window.removeEventListener("pointerup", onPointerUp);
      window.removeEventListener("pointercancel", onPointerUp);
      window.removeEventListener("keydown", onKeyDown);
    });

    let rafId = 0;

    function frame(now) {
      const periodMs = (pleatIdx < 11 ? 1550 : 1320) + craftBonus * 60;
      if (!sealingPhase && !finished) {
        if (now - ringStarted >= periodMs) {
          pinchCurrent(false);
        }
      }

      drawBoardBackground(ctx, w, h);

      // Wrapper outer circle shrinks subtly as pleats close
      const closeRatio = sealingPhase ? 0.96 : pleatIdx / 24;
      const bunR = R * (1 - closeRatio * 0.14);

      ctx.save();
      ctx.fillStyle = PAL.dough;
      ctx.strokeStyle = "#fff6e3";
      ctx.lineWidth = 3;
      ctx.beginPath();
      ctx.arc(cx, cy, bunR, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();

      // Open filling center shrinks as pleats finish
      const openR = sealingPhase ? (sealHold >= 1 ? 0 : 12) : Math.max(14, 52 * (1 - pleatIdx / 22));
      if (openR > 1) {
        ctx.fillStyle = saltyFilling ? "#925c42" : "#cf8370";
        ctx.beginPath();
        ctx.arc(cx, cy, openR, 0, Math.PI * 2);
        ctx.fill();
      }

      // Draw completed pleat creases
      pleatStates.forEach((p) => {
        const inner = Math.max(8, openR + 2);
        ctx.strokeStyle = p.hit ? "#cbb286" : "#b54234";
        ctx.lineWidth = p.hit ? 2.2 : 2.6;
        ctx.beginPath();
        ctx.moveTo(cx + Math.cos(p.angle) * (bunR - 4), cy + Math.sin(p.angle) * (bunR - 4));
        ctx.lineTo(cx + Math.cos(p.angle) * inner, cy + Math.sin(p.angle) * inner);
        ctx.stroke();

        if (!p.hit) {
          ctx.fillStyle = saltyFilling ? "#7f4830" : "#cf7d6a";
          ctx.beginPath();
          ctx.arc(cx + Math.cos(p.angle) * (bunR - 10), cy + Math.sin(p.angle) * (bunR - 10), 4, 0, Math.PI * 2);
          ctx.fill();
        }
      });

      // Active target node & shrinking ring
      if (!sealingPhase && !finished) {
        const { x, y } = getNodePos(pleatIdx);
        const phase = clamp((now - ringStarted) / periodMs, 0, 1);
        const ringR = 30 - 18 * phase;

        ctx.fillStyle = PAL.goldBright;
        ctx.beginPath();
        ctx.arc(x, y, 7, 0, Math.PI * 2);
        ctx.fill();

        ctx.strokeStyle = PAL.goldBright;
        ctx.lineWidth = 2.5;
        ctx.beginPath();
        ctx.arc(x, y, ringR, 0, Math.PI * 2);
        ctx.stroke();
      } else {
        ctx.strokeStyle = PAL.goldBright;
        ctx.lineWidth = 3;
        ctx.beginPath();
        ctx.arc(cx, cy, 16, 0, Math.PI * 2);
        ctx.stroke();
      }

      ctx.restore();
      updateAndDrawParticles(ctx, particles);
      rafId = requestAnimationFrame(frame);
    }

    rafId = requestAnimationFrame(frame);
    registerCleanup(() => cancelAnimationFrame(rafId));
  }

  /* =========================================================
     STEP 5: STEAM (拉风箱稳火 + 拂雾开笼见真笼)
     ========================================================= */
  function mountSteam(containerEl, opts, registerCleanup) {
    const craftBonus = opts.craftBonus || 0;
    const ui = buildShell(
      containerEl,
      (opts.node && opts.node.order_label) || "第五步 · 蒸制",
      "起汽蒸制中",
      "外公批注：「火候是包子的最后一道手艺，急不得。」"
    );

    const { ctx, w, h, getPos } = setupCanvas(ui.canvas, 600, 270);
    const steamClouds = [];

    let phase = "fire"; // 'fire' | 'ready_lid' | 'reveal'
    let heat = 34; // 0..100
    const zLow = Math.max(36, 46 - craftBonus * 0.6);
    const zHigh = Math.min(84, 76 + craftBonus * 0.6);
    let ripeness = 0; // 0..1
    let overheatSec = 0;
    let lidOffset = 0;
    let veilAlpha = 0;
    let finished = false;
    let dragStartY = null;

    ui.fbEl.textContent = "轻点「拉风箱」或按空格，把蒸汽稳在温润金区直到蒸熟";
    ui.actionsEl.innerHTML = `
      <button type="button" class="btn btn-primary" id="st-action-btn">拉风箱添火</button>
    `;
    const actBtn = ui.actionsEl.querySelector("#st-action-btn");

    function pumpBellows() {
      if (phase !== "fire") return;
      heat = clamp(heat + 18, 0, 100);
      SFX.bellowsPuff();
      for (let i = 0; i < 4; i += 1) {
        steamClouds.push({
          x: 245 + Math.random() * 110,
          y: 120,
          vx: (Math.random() - 0.5) * 0.7,
          vy: -0.9 - Math.random() * 0.8,
          r: 12 + Math.random() * 14,
          alpha: 0.45,
        });
      }
    }

    function openLid() {
      if (phase !== "ready_lid") return;
      phase = "reveal";
      veilAlpha = 0.96;
      SFX.lidReveal();
      ui.progEl.textContent = "出笼啦！";
      ui.fbEl.textContent = "白气散开——看看你亲手做的第一笼嵊州小笼包！";
      actBtn.textContent = "收下这一笼";
      actBtn.disabled = false;

      // Spawn thick burst of steam across steamer
      for (let i = 0; i < 24; i += 1) {
        steamClouds.push({
          x: 210 + Math.random() * 180,
          y: 90 + Math.random() * 100,
          vx: (Math.random() - 0.5) * 2.2,
          vy: -0.8 - Math.random() * 1.4,
          r: 22 + Math.random() * 24,
          alpha: 0.78,
        });
      }
    }

    function finishSteam() {
      if (finished) return;
      finished = true;
      const collapsedCount = overheatSec > 2.2 ? 2 : overheatSec > 1.0 ? 1 : 0;
      const quality =
        collapsedCount === 0 ? "惊艳" : collapsedCount === 1 ? "合格" : "普通";

      const allWithSteam = Object.assign({}, opts.metrics, {
        steam: { collapsedCount, overheatSec: Number(overheatSec.toFixed(1)), quality },
      });
      if (opts.onPetReact) {
        const rev = getBasketReview(allWithSteam);
        opts.onPetReact(rev.mood, rev.comment);
      }

      opts.onComplete(quality, allWithSteam.steam);
    }

    actBtn.addEventListener("click", () => {
      if (phase === "fire") pumpBellows();
      else if (phase === "ready_lid") openLid();
      else if (phase === "reveal") finishSteam();
    });

    function onPointerDown(e) {
      e.preventDefault();
      const pos = getPos(e);
      if (phase === "fire") pumpBellows();
      else if (phase === "ready_lid") dragStartY = pos.y;
    }

    function onPointerMove(e) {
      if (phase === "ready_lid" && dragStartY !== null) {
        const pos = getPos(e);
        if (dragStartY - pos.y > 24) {
          dragStartY = null;
          openLid();
        }
      } else if (phase === "reveal") {
        // Waving pointer clears mist faster
        veilAlpha = Math.max(0, veilAlpha - 0.04);
      }
    }

    function onPointerUp() {
      if (phase === "ready_lid" && dragStartY !== null) {
        dragStartY = null;
        openLid();
      }
    }

    function onKeyDown(e) {
      if (e.code === "Space" && !e.repeat) {
        e.preventDefault();
        if (phase === "fire") pumpBellows();
        else if (phase === "ready_lid") openLid();
        else if (phase === "reveal") finishSteam();
      }
    }

    ui.canvas.addEventListener("pointerdown", onPointerDown);
    ui.canvas.addEventListener("pointermove", onPointerMove);
    window.addEventListener("pointerup", onPointerUp);
    window.addEventListener("keydown", onKeyDown);
    registerCleanup(() => {
      ui.canvas.removeEventListener("pointerdown", onPointerDown);
      ui.canvas.removeEventListener("pointermove", onPointerMove);
      window.removeEventListener("pointerup", onPointerUp);
      window.removeEventListener("keydown", onKeyDown);
    });

    // Offscreen canvas to render live steamer buns once revealed
    const basketOff = document.createElement("canvas");
    basketOff.width = 400;
    basketOff.height = 400;
    let basketRendered = false;

    let lastTs = performance.now();
    let rafId = 0;

    function frame(now) {
      const dt = Math.min(0.05, (now - lastTs) / 1000);
      lastTs = now;

      if (phase === "fire") {
        heat = clamp(heat - dt * 13.5, 8, 100);
        if (heat >= zLow && heat <= zHigh) {
          ripeness = clamp(ripeness + dt * 0.14, 0, 1);
          ui.fbEl.textContent = "白汽温润稳住了，包子正在慢慢醒透！";
        } else if (heat > zHigh) {
          ripeness = clamp(ripeness + dt * 0.11, 0, 1);
          overheatSec += dt;
          ui.fbEl.textContent = "火太旺啦，蒸汽顶着盖子直跳，放一放风箱！";
        } else {
          ripeness = clamp(ripeness + dt * 0.03, 0, 1);
          ui.fbEl.textContent = "火候还差一口气，再拉两下风箱！";
        }

        ui.progEl.textContent = `熟度 ${Math.round(ripeness * 100)}%`;

        if (Math.random() < 0.12 + (heat / 100) * 0.25) {
          steamClouds.push({
            x: 225 + Math.random() * 150,
            y: 120,
            vx: (Math.random() - 0.5) * 0.5,
            vy: -0.7 - (heat / 100) * 1.1,
            r: 9 + Math.random() * 10,
            alpha: 0.3,
          });
        }

        if (ripeness >= 1) {
          phase = "ready_lid";
          ui.progEl.textContent = "蒸熟了 · 可开笼";
          ui.fbEl.textContent = "香味飘出来了！上滑或点击「揭盖开笼」";
          actBtn.textContent = "揭盖开笼";
        }
      } else if (phase === "reveal") {
        lidOffset = Math.min(180, lidOffset + dt * 260);
        veilAlpha = Math.max(0, veilAlpha - dt * 0.55);
        if (!basketRendered) {
          const collapsedCount = overheatSec > 2.2 ? 2 : overheatSec > 1.0 ? 1 : 0;
          const previewMetrics = Object.assign({}, opts.metrics, {
            steam: { collapsedCount },
          });
          drawBasketToContext(basketOff.getContext("2d"), 400, 400, previewMetrics);
          basketRendered = true;
        }
      }

      drawBoardBackground(ctx, w, h);

      const cx = w / 2 - 20;
      const cy = h / 2 + 10;

      if (phase === "reveal") {
        // Draw revealed basket in center
        ctx.drawImage(basketOff, cx - 108, cy - 108, 216, 216);
      } else {
        // Brick stove glow
        const ember = 0.35 + (heat / 100) * 0.55;
        ctx.fillStyle = `rgba(214, 86, 40, ${ember})`;
        ctx.beginPath();
        ctx.ellipse(cx, cy + 72, 110, 18, 0, 0, Math.PI * 2);
        ctx.fill();

        // Steamer body
        ctx.fillStyle = "#8a663e";
        ctx.strokeStyle = "#cfa76e";
        ctx.lineWidth = 3;
        ctx.beginPath();
        ctx.roundRect(cx - 110, cy - 6, 220, 62, 12);
        ctx.fill();
        ctx.stroke();

        // Bamboo lid (jiggles if overheat)
        const jiggle = heat > zHigh ? Math.sin(now * 0.04) * 3 : 0;
        ctx.save();
        ctx.translate(0, -lidOffset + jiggle);
        ctx.fillStyle = "#b88f58";
        ctx.strokeStyle = "#e2c18a";
        ctx.lineWidth = 3;
        ctx.beginPath();
        ctx.ellipse(cx, cy - 10, 112, 34, 0, Math.PI, Math.PI * 2);
        ctx.closePath();
        ctx.fill();
        ctx.stroke();

        // Lid handle
        ctx.strokeStyle = "#6c4d2b";
        ctx.lineWidth = 5;
        ctx.beginPath();
        ctx.arc(cx, cy - 44, 14, Math.PI, Math.PI * 2);
        ctx.stroke();
        ctx.restore();
      }

      // Draw rising steam clouds
      for (let i = steamClouds.length - 1; i >= 0; i -= 1) {
        const s = steamClouds[i];
        s.x += s.vx;
        s.y += s.vy;
        s.r += 0.25;
        s.alpha -= 0.008;
        if (s.alpha <= 0) {
          steamClouds.splice(i, 1);
          continue;
        }
        ctx.save();
        ctx.fillStyle = `rgba(252, 248, 238, ${s.alpha})`;
        ctx.beginPath();
        ctx.arc(s.x, s.y, s.r, 0, Math.PI * 2);
        ctx.fill();
        ctx.restore();
      }

      if (phase === "reveal" && veilAlpha > 0.01) {
        ctx.fillStyle = `rgba(248, 243, 232, ${veilAlpha * 0.72})`;
        ctx.fillRect(cx - 120, cy - 120, 240, 240);
      }

      // Vertical heat gauge on right
      const gx = w - 68;
      const gy = 34;
      const gh = h - 78;
      ctx.fillStyle = "rgba(20, 16, 12, 0.78)";
      ctx.fillRect(gx, gy, 18, gh);
      const zy1 = gy + gh * (1 - zHigh / 100);
      const zy2 = gy + gh * (1 - zLow / 100);
      ctx.fillStyle = "rgba(209, 154, 62, 0.45)";
      ctx.fillRect(gx, zy1, 18, zy2 - zy1);
      ctx.strokeStyle = PAL.gold;
      ctx.strokeRect(gx, zy1, 18, zy2 - zy1);

      const hy = gy + gh * (1 - heat / 100);
      ctx.fillStyle = heat > zHigh ? PAL.vermilion : PAL.parchment;
      ctx.fillRect(gx - 4, hy - 3, 26, 6);

      ctx.fillStyle = PAL.parchment;
      ctx.font = "11px sans-serif";
      ctx.textAlign = "center";
      ctx.fillText("火候", gx + 9, gy - 8);

      // Ripeness horizontal bar at bottom
      ctx.fillStyle = "rgba(20, 16, 12, 0.78)";
      ctx.fillRect(90, h - 24, w - 180, 9);
      ctx.fillStyle = PAL.goldBright;
      ctx.fillRect(90, h - 24, (w - 180) * ripeness, 9);

      rafId = requestAnimationFrame(frame);
    }

    rafId = requestAnimationFrame(frame);
    registerCleanup(() => cancelAnimationFrame(rafId));
  }

  /* =========================================================
     DYNAMIC STEAMED BUN BASKET RENDERER & LINGBAO REVIEW
     ========================================================= */
  function drawBasketToContext(ctx, w, h, allMetrics) {
    const cx = w / 2;
    const cy = h / 2;
    const R = Math.min(w, h) * 0.43;

    ctx.clearRect(0, 0, w, h);

    // Outer bamboo steamer rim
    ctx.save();
    ctx.fillStyle = "#8a653d";
    ctx.strokeStyle = "#d9b578";
    ctx.lineWidth = Math.max(4, R * 0.08);
    ctx.beginPath();
    ctx.arc(cx, cy, R, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();

    // Inner bamboo slats
    ctx.fillStyle = "#5c4227";
    ctx.beginPath();
    ctx.arc(cx, cy, R * 0.87, 0, Math.PI * 2);
    ctx.fill();

    ctx.strokeStyle = "rgba(224, 192, 138, 0.22)";
    ctx.lineWidth = 2;
    for (let offset = -R * 0.7; offset <= R * 0.7; offset += R * 0.22) {
      ctx.beginPath();
      ctx.moveTo(cx - R * 0.8, cy + offset);
      ctx.lineTo(cx + R * 0.8, cy + offset);
      ctx.stroke();
    }

    const knead = (allMetrics && allMetrics.knead) || {};
    const filling = (allMetrics && allMetrics.filling) || {};
    const wrapper = (allMetrics && allMetrics.wrapper) || {};
    const pleat = (allMetrics && allMetrics.pleat) || {};
    const steam = (allMetrics && allMetrics.steam) || {};

    const rough = typeof knead.smooth === "number" && knead.smooth < 0.6;
    const salty = !!filling.salty;
    const torn = !!wrapper.torn;
    const leaks = typeof pleat.leakCount === "number" ? pleat.leakCount : 0;
    const collapsed = typeof steam.collapsedCount === "number" ? steam.collapsedCount : 0;

    // 6 buns: 1 center + 5 outer
    const buns = [{ x: cx, y: cy, rot: 0 }];
    for (let i = 0; i < 5; i += 1) {
      const a = -Math.PI / 2 + (i * Math.PI * 2) / 5;
      buns.push({
        x: cx + Math.cos(a) * R * 0.49,
        y: cy + Math.sin(a) * R * 0.49,
        rot: i * 0.7,
      });
    }

    const bunR = R * 0.245;

    buns.forEach((b, idx) => {
      const isCollapsed = idx < collapsed;
      const isLeaking = leaks >= 4 && idx < (leaks >= 8 ? 2 : 1);
      const isTorn = torn && idx === buns.length - 1;

      ctx.save();
      ctx.translate(b.x, b.y);
      ctx.rotate(b.rot);

      // Soft shadow
      ctx.fillStyle = "rgba(18, 12, 6, 0.4)";
      ctx.beginPath();
      ctx.ellipse(2, 4, bunR * 1.03, bunR * (isCollapsed ? 0.88 : 1.02), 0, 0, Math.PI * 2);
      ctx.fill();

      // Bun dough body
      const grad = ctx.createRadialGradient(-bunR * 0.22, -bunR * 0.22, 2, 0, 0, bunR);
      grad.addColorStop(0, isCollapsed ? "#e9dec7" : "#fff9ec");
      grad.addColorStop(1, rough ? "#d4bf98" : "#e3d1af");
      ctx.fillStyle = grad;
      ctx.beginPath();
      ctx.ellipse(0, 0, bunR * (isCollapsed ? 1.08 : 1), bunR * (isCollapsed ? 0.84 : 1), 0, 0, Math.PI * 2);
      ctx.fill();

      // Radial pleats
      const numPleats = isLeaking ? 10 : 14;
      ctx.strokeStyle = "rgba(176, 150, 108, 0.65)";
      ctx.lineWidth = Math.max(1, bunR * 0.045);
      for (let p = 0; p < numPleats; p += 1) {
        const pa = (p / numPleats) * Math.PI * 2 + (isLeaking ? Math.sin(p) * 0.14 : 0);
        ctx.beginPath();
        ctx.moveTo(Math.cos(pa) * bunR * 0.22, Math.sin(pa) * bunR * 0.22);
        ctx.lineTo(Math.cos(pa) * bunR * 0.78, Math.sin(pa) * bunR * 0.78);
        ctx.stroke();
      }

      // Crown center or leaking meat peek
      if (isLeaking) {
        ctx.fillStyle = salty ? "#7f4830" : "#cf7d6a";
        ctx.beginPath();
        ctx.arc(0, 0, bunR * 0.24, 0, Math.PI * 2);
        ctx.fill();
      } else if (isCollapsed) {
        ctx.fillStyle = "rgba(140, 114, 78, 0.35)";
        ctx.beginPath();
        ctx.arc(0, 0, bunR * 0.26, 0, Math.PI * 2);
        ctx.fill();
      } else {
        ctx.fillStyle = "#f2e5cb";
        ctx.beginPath();
        ctx.arc(0, 0, bunR * 0.14, 0, Math.PI * 2);
        ctx.fill();
      }

      if (isTorn) {
        ctx.fillStyle = salty ? "rgba(130, 74, 42, 0.55)" : "rgba(212, 162, 92, 0.5)";
        ctx.beginPath();
        ctx.ellipse(bunR * 0.38, bunR * 0.25, bunR * 0.22, bunR * 0.14, 0.4, 0, Math.PI * 2);
        ctx.fill();
      }

      if (rough) {
        ctx.fillStyle = "rgba(140, 112, 74, 0.35)";
        ctx.beginPath();
        ctx.arc(-bunR * 0.35, bunR * 0.2, 2, 0, Math.PI * 2);
        ctx.arc(bunR * 0.3, -bunR * 0.35, 2, 0, Math.PI * 2);
        ctx.fill();
      }

      ctx.restore();
    });

    ctx.restore();
  }

  function renderBasketCanvas(canvas, allMetrics) {
    if (!canvas) return;
    const size = Number(canvas.dataset.size || 200);
    const { ctx, w, h } = setupCanvas(canvas, size, size);
    drawBasketToContext(ctx, w, h, allMetrics);
  }

  function getBasketReview(allMetrics) {
    const m = allMetrics || {};
    const collapsed = m.steam && m.steam.collapsedCount > 0;
    const leaks = m.pleat && m.pleat.leakCount >= 4;
    const torn = m.wrapper && m.wrapper.torn;
    const salty = m.filling && m.filling.salty;
    const rough = m.knead && m.knead.smooth < 0.6;

    if (!collapsed && !leaks && !torn && !salty && !rough) {
      return {
        mood: "cheer",
        comment: "哇——白胖胖六只全站稳了！廿二褶透着热汤光，简直像外公亲手出的一笼！",
      };
    }
    if (leaks) {
      return {
        mood: "happy",
        comment: "哈哈，有只小笼包嘴没闭紧偷偷露馅啦，不过香味正从缝里往外飘呢！",
      };
    }
    if (collapsed) {
      return {
        mood: "think",
        comment: "刚刚火旺冲塌了一点点，但别泄气——做坏的那只最会教人嘛！",
      };
    }
    if (salty) {
      return {
        mood: "talk",
        comment: "酱油下手略豪爽了点，待会儿配一口热清茶吃刚刚好~",
      };
    }
    return {
      mood: "happy",
      comment: "热乎乎出笼啦！虽然模样还有点青涩，但这是你亲手揉出来的第一笼温度。",
    };
  }

  /* =========================================================
     PUBLIC API
     ========================================================= */
  const STEP_MOUNTERS = {
    knead: mountKnead,
    filling: mountFilling,
    wrapper: mountWrapper,
    pleat: mountPleat,
    steam: mountSteam,
  };

  window.SLXMiniGames = {
    mount(containerEl, step, opts) {
      const cleanups = [];
      const registerCleanup = (fn) => cleanups.push(fn);
      const mounter = STEP_MOUNTERS[step] || mountKnead;
      mounter(containerEl, opts || {}, registerCleanup);
      return function destroy() {
        while (cleanups.length) {
          const fn = cleanups.pop();
          try {
            fn();
          } catch (_) {}
        }
      };
    },
    renderBasketCanvas,
    getBasketReview,
    setMuted(muted) {
      sfxMuted = !!muted;
    },
    isMuted() {
      return sfxMuted;
    },
  };
})();
