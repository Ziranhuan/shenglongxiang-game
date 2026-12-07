(function () {
  "use strict";

  const STORAGE_KEY = "shenglongxiang_ch1_save_v1";

  const DEFAULT_STATE = {
    node: "c001",
    craft: 0,
    city_taste: 0,
    reputation: 0,
    steam: 68,
    bond_qiu: 0,
    flags: [],
    applied_nodes: [],
    minigame_results: {},
    chapter1_grade: "unset",
  };

  let gameData = null;
  let state = clone(DEFAULT_STATE);
  let historyStack = [];
  let typingTimer = null;
  let fullLineText = "";
  let isTyping = false;
  let bgmPlaying = false;
  let activeLoopId = null;

  const els = {
    shell: document.getElementById("game-shell"),
    hudChapter: document.getElementById("hud-chapter"),
    statCraft: document.getElementById("stat-craft"),
    statTaste: document.getElementById("stat-taste"),
    statRep: document.getElementById("stat-rep"),
    statSteam: document.getElementById("stat-steam"),
    btnBgm: document.getElementById("btn-bgm"),
    btnBack: document.getElementById("btn-back"),
    btnRestart: document.getElementById("btn-restart"),
    btnFullscreen: document.getElementById("btn-fullscreen"),
    stageBg: document.getElementById("stage-bg"),
    stagePortrait: document.getElementById("stage-portrait"),
    portraitWrap: document.getElementById("portrait-wrap"),
    startOverlay: document.getElementById("start-overlay"),
    btnPlayStart: document.getElementById("btn-play-start"),
    btnPlayResume: document.getElementById("btn-play-resume"),
    heroStartBtn: document.getElementById("hero-start-btn"),
    titlecardOverlay: document.getElementById("titlecard-overlay"),
    tcChap: document.getElementById("tc-chap"),
    tcTitle: document.getElementById("tc-title"),
    tcSub: document.getElementById("tc-sub"),
    btnTcNext: document.getElementById("btn-tc-next"),
    choicesOverlay: document.getElementById("choices-overlay"),
    choicesPrompt: document.getElementById("choices-prompt"),
    choicesContext: document.getElementById("choices-context"),
    choicesList: document.getElementById("choices-list"),
    minigameOverlay: document.getElementById("minigame-overlay"),
    minigameBox: document.getElementById("minigame-box"),
    endingOverlay: document.getElementById("ending-overlay"),
    endingBox: document.getElementById("ending-box"),
    dialogueBar: document.getElementById("dialogue-bar"),
    speakerTag: document.getElementById("speaker-tag"),
    dialogueText: document.getElementById("dialogue-text"),
    bgmAudio: document.getElementById("bgm-audio"),
    petFab: document.getElementById("pet-fab"),
    petFabImg: document.getElementById("pet-fab-img"),
    petPanel: document.getElementById("pet-panel"),
    petPanelAvatar: document.getElementById("pet-panel-avatar"),
    petClose: document.getElementById("pet-close"),
    petMessages: document.getElementById("pet-messages"),
    petForm: document.getElementById("pet-form"),
    petInput: document.getElementById("pet-input"),
  };

  function clone(obj) {
    return JSON.parse(JSON.stringify(obj));
  }

  function stopAnimLoop() {
    if (activeLoopId !== null) {
      cancelAnimationFrame(activeLoopId);
      activeLoopId = null;
    }
  }

  function saveProgress() {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify({ state, historyStack: historyStack.slice(-60) }));
    } catch (_) {}
  }

  function loadSavedProgress() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      if (!raw) return null;
      const parsed = JSON.parse(raw);
      if (parsed && parsed.state && parsed.state.node) return parsed;
    } catch (_) {}
    return null;
  }

  function updateHud() {
    els.statCraft.textContent = state.craft;
    els.statTaste.textContent = state.city_taste;
    els.statRep.textContent = state.reputation;
    els.statSteam.textContent = state.steam;
    els.btnBack.disabled = historyStack.length === 0;
  }

  function applyEffects(effects, key) {
    if (!effects) return;
    if (key && state.applied_nodes.includes(key)) return;
    if (key) state.applied_nodes.push(key);

    for (const [k, v] of Object.entries(effects)) {
      if (k === "flag_add") {
        if (!state.flags.includes(v)) state.flags.push(v);
      } else if (typeof v === "number" && typeof state[k] === "number") {
        state[k] += v;
      } else {
        state[k] = v;
      }
    }
    updateHud();
  }

  function pushSnapshot() {
    historyStack.push(clone(state));
    if (historyStack.length > 60) historyStack.shift();
    updateHud();
  }

  function hideAllOverlays() {
    els.startOverlay.classList.add("hidden");
    els.titlecardOverlay.classList.add("hidden");
    els.choicesOverlay.classList.add("hidden");
    els.minigameOverlay.classList.add("hidden");
    els.endingOverlay.classList.add("hidden");
    els.dialogueBar.classList.add("hidden");
  }

  function setVisuals(node) {
    if (node.bg_src && els.stageBg.getAttribute("src") !== node.bg_src) {
      els.stageBg.setAttribute("src", node.bg_src);
    }
    const br = typeof node.brightness === "number" ? node.brightness : 1.0;
    els.stageBg.style.filter = `brightness(${br})`;

    if (node.portrait_src) {
      els.stagePortrait.setAttribute("src", node.portrait_src);
      els.stagePortrait.setAttribute("alt", node.portrait || "角色立绘");
      els.portraitWrap.classList.remove("hidden");
    } else {
      els.portraitWrap.classList.add("hidden");
    }
  }

  function startTypewriter(text) {
    clearInterval(typingTimer);
    fullLineText = text || "";
    if (!fullLineText) {
      els.dialogueText.textContent = "";
      isTyping = false;
      return;
    }
    isTyping = true;
    let idx = 0;
    els.dialogueText.textContent = "";
    typingTimer = setInterval(() => {
      idx += 2;
      if (idx >= fullLineText.length) {
        els.dialogueText.textContent = fullLineText;
        clearInterval(typingTimer);
        isTyping = false;
      } else {
        els.dialogueText.textContent = fullLineText.slice(0, idx);
      }
    }, 20);
  }

  function finishTypewriter() {
    clearInterval(typingTimer);
    els.dialogueText.textContent = fullLineText;
    isTyping = false;
  }

  function evalGrade(node) {
    if (state.craft >= 6 && state.city_taste >= 3) {
      applyEffects(node.grade_effects.high, state.node + ":high");
      return node.grade_routes.high;
    }
    if (state.craft >= 3 || state.city_taste >= 1) {
      applyEffects(node.grade_effects.mid, state.node + ":mid");
      return node.grade_routes.mid;
    }
    applyEffects(node.grade_effects.low, state.node + ":low");
    return node.grade_routes.low;
  }

  function gotoNode(nodeId, pushHist = true) {
    stopAnimLoop();
    if (!gameData || !gameData.nodes[nodeId]) return;
    if (pushHist) pushSnapshot();
    state.node = nodeId;
    saveProgress();
    renderCurrentNode();
  }

  function renderCurrentNode() {
    const node = gameData.nodes[state.node];
    if (!node) return;
    updateHud();

    if (node.type === "grade_check") {
      const nextId = evalGrade(node);
      gotoNode(nextId, false);
      return;
    }

    hideAllOverlays();
    setVisuals(node);

    if (node.type === "line") {
      if (node.effects) applyEffects(node.effects, state.node);
      els.dialogueBar.classList.remove("hidden");
      if (node.speaker) {
        els.speakerTag.textContent = node.speaker;
        els.speakerTag.classList.remove("hidden");
      } else {
        els.speakerTag.classList.add("hidden");
      }
      startTypewriter(node.text || "");
      return;
    }

    if (node.type === "title_card") {
      els.tcChap.textContent = node.chapter || "第一章";
      els.tcTitle.textContent = node.title || "第一笼包子";
      els.tcSub.textContent = node.subtitle || "嵊笼乡 · 剡城寻味";
      els.titlecardOverlay.classList.remove("hidden");
      return;
    }

    if (node.type === "choice") {
      els.choicesPrompt.textContent = node.prompt || "请做出选择";
      els.choicesContext.textContent = node.context || "";
      els.choicesList.innerHTML = "";
      (node.options || []).forEach((opt) => {
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "choice-btn";
        btn.textContent = opt.label;
        btn.addEventListener("click", () => {
          pushSnapshot();
          applyEffects(opt.effects, `${state.node}:opt:${opt.id}`);
          gotoNode(opt.next, false);
        });
        els.choicesList.appendChild(btn);
      });
      els.choicesOverlay.classList.remove("hidden");
      return;
    }

    if (node.type === "minigame") {
      els.minigameOverlay.classList.remove("hidden");
      renderCookingMinigame(node);
      return;
    }

    if (node.type === "ending") {
      applyEffects(node.effects, state.node);
      renderEnding(node);
      els.endingOverlay.classList.remove("hidden");
    }
  }

  function advanceDialogue() {
    const node = gameData.nodes[state.node];
    if (!node || node.type !== "line") return;
    if (isTyping) {
      finishTypewriter();
      return;
    }
    if (node.next) {
      gotoNode(node.next, true);
    }
  }

  /* =====================================================
     5 COOKING MINI-GAMES
     ===================================================== */
  function completeMinigame(node, quality) {
    stopAnimLoop();
    const route = (node.quality_routes && (node.quality_routes[quality] || node.quality_routes["合格"] || node.quality_routes["普通"])) || {};
    state.minigame_results[node.order_key || state.node] = quality;
    setPetMood(quality === "惊艳" ? "cheer" : "happy");
    els.minigameBox.innerHTML = `
      <div class="mg-head">
        <span class="mg-title">${node.order_label || "手作完成"}</span>
        <span class="mg-progress">评价：${quality}</span>
      </div>
      <div class="mg-feedback">本步手艺判定：<strong>${quality}</strong></div>
      <p class="mg-inst" style="text-align:center;">${
        quality === "惊艳" ? "手感恰到好处，像外公手把手教过一般。" :
        quality === "合格" ? "稳稳做成了这一步，继续往下走吧。" :
        "虽然手忙脚乱了些，但做坏的一笼最会教人。"
      }</p>
      <div class="mg-actions">
        <button type="button" class="btn btn-primary" id="mg-continue-btn">继续剧情</button>
      </div>
    `;
    document.getElementById("mg-continue-btn").addEventListener("click", () => {
      pushSnapshot();
      applyEffects(route.effects, `${state.node}:${quality}`);
      gotoNode(route.next, false);
    });
  }

  function renderCookingMinigame(node) {
    const cfg = node.game_config || {};
    const step = cfg.step || "knead";
    const craftBonus = Math.min(10, state.craft * 1.2);

    if (step === "knead") {
      let round = 1;
      let hits = 0;
      let pos = 10;
      let dir = 1;
      const zoneStart = 38 - craftBonus * 0.4;
      const zoneWidth = 24 + craftBonus * 0.8;

      els.minigameBox.innerHTML = `
        <div class="mg-head">
          <span class="mg-title">${node.order_label || "第一步 · 和面"}</span>
          <span class="mg-progress" id="knead-prog">第 1 / 3 次揉压</span>
        </div>
        <p class="mg-inst">${cfg.instruction || "指针进入金色区域时点击揉压（或按空格）。"}</p>
        <div class="mg-track">
          <div class="mg-zone" style="left:${zoneStart}%;width:${zoneWidth}%;"></div>
          <div class="mg-pointer" id="knead-ptr" style="left:10%;"></div>
        </div>
        <div class="mg-feedback" id="knead-fb">看准金色力度区！</div>
        <div class="mg-actions">
          <button type="button" class="btn btn-primary" id="knead-hit">揉压面团</button>
        </div>
      `;

      const ptr = document.getElementById("knead-ptr");
      const fb = document.getElementById("knead-fb");
      const prog = document.getElementById("knead-prog");

      function tick() {
        pos += dir * 1.35;
        if (pos >= 96) { pos = 96; dir = -1; }
        if (pos <= 4) { pos = 4; dir = 1; }
        ptr.style.left = `${pos}%`;
        activeLoopId = requestAnimationFrame(tick);
      }
      activeLoopId = requestAnimationFrame(tick);

      function trigger() {
        const ok = pos >= zoneStart && pos <= zoneStart + zoneWidth;
        if (ok) { hits += 1; fb.textContent = "力度刚刚好！"; }
        else { fb.textContent = "稍微偏了一点~"; }
        if (round >= 3) {
          const quality = hits === 3 ? "惊艳" : hits >= 1 ? "合格" : "普通";
          completeMinigame(node, quality);
          return;
        }
        round += 1;
        prog.textContent = `第 ${round} / 3 次揉压`;
      }
      document.getElementById("knead-hit").addEventListener("click", trigger);
      return;
    }

    if (step === "filling") {
      const order = ["猪肉", "葱花", "酱油", "料酒"];
      let nextIdx = 0;
      let mistakes = 0;
      let stirs = 0;

      els.minigameBox.innerHTML = `
        <div class="mg-head">
          <span class="mg-title">${node.order_label || "第二步 · 调馅"}</span>
          <span class="mg-progress" id="fill-prog">顺序：猪肉 → 葱花 → 酱油 → 料酒</span>
        </div>
        <p class="mg-inst">${cfg.instruction || "按顺序加入食材，再顺时针搅拌 6 次。"}</p>
        <div class="mg-btn-grid" id="fill-grid">
          ${order.map((item) => `<button type="button" class="mg-item-btn" data-item="${item}">${item}</button>`).join("")}
        </div>
        <div class="mg-feedback" id="fill-fb">先点击「猪肉」下盆</div>
        <div class="mg-actions">
          <button type="button" class="btn btn-primary hidden" id="fill-stir">顺时针搅拌 (0 / 6)</button>
        </div>
      `;

      const fb = document.getElementById("fill-fb");
      const stirBtn = document.getElementById("fill-stir");
      const buttons = els.minigameBox.querySelectorAll(".mg-item-btn");

      buttons.forEach((b) => {
        b.addEventListener("click", () => {
          const name = b.dataset.item;
          if (name === order[nextIdx]) {
            b.classList.add("done");
            b.disabled = true;
            nextIdx += 1;
            if (nextIdx >= order.length) {
              fb.textContent = "食材齐了！现在顺时针搅拌 6 下。";
              stirBtn.classList.remove("hidden");
            } else {
              fb.textContent = `已加入 ${name}，下一步：${order[nextIdx]}`;
            }
          } else {
            mistakes += 1;
            b.classList.add("wrong");
            fb.textContent = `顺序不对哦，现在需要「${order[nextIdx]}」`;
          }
        });
      });

      stirBtn.addEventListener("click", () => {
        stirs += 1;
        stirBtn.textContent = `顺时针搅拌 (${stirs} / 6)`;
        if (stirs >= 6) {
          const quality = mistakes === 0 ? "惊艳" : mistakes <= 2 ? "合格" : "普通";
          completeMinigame(node, quality);
        }
      });
      return;
    }

    if (step === "wrapper") {
      let round = 1;
      let hits = 0;
      let size = 44;
      let dir = 1;

      els.minigameBox.innerHTML = `
        <div class="mg-head">
          <span class="mg-title">${node.order_label || "第三步 · 制皮"}</span>
          <span class="mg-progress" id="wrap-prog">第 1 / 3 张面皮</span>
        </div>
        <p class="mg-inst">${cfg.instruction || "白圈贴近金色圆环（82px–110px）时点击定型，控制中间厚、边缘薄。"}</p>
        <div class="wrapper-ring-stage">
          <div class="wrapper-target-ring"></div>
          <div class="wrapper-active-ring" id="wrap-ring" style="width:44px;height:44px;"></div>
        </div>
        <div class="mg-feedback" id="wrap-fb">圆圈重合金色环时落手！</div>
        <div class="mg-actions">
          <button type="button" class="btn btn-primary" id="wrap-hit">擀好这一张</button>
        </div>
      `;

      const ring = document.getElementById("wrap-ring");
      const fb = document.getElementById("wrap-fb");
      const prog = document.getElementById("wrap-prog");

      function tick() {
        size += dir * 1.45;
        if (size >= 134) { size = 134; dir = -1; }
        if (size <= 40) { size = 40; dir = 1; }
        ring.style.width = `${size}px`;
        ring.style.height = `${size}px`;
        activeLoopId = requestAnimationFrame(tick);
      }
      activeLoopId = requestAnimationFrame(tick);

      document.getElementById("wrap-hit").addEventListener("click", () => {
        const minOk = 82 - craftBonus * 0.5;
        const maxOk = 110 + craftBonus * 0.5;
        if (size >= minOk && size <= maxOk) {
          hits += 1;
          fb.textContent = "中间留骨、边上留路，匀称！";
        } else {
          fb.textContent = "稍厚或稍薄了一点";
        }
        if (round >= 3) {
          const quality = hits === 3 ? "惊艳" : hits >= 1 ? "合格" : "普通";
          completeMinigame(node, quality);
          return;
        }
        round += 1;
        prog.textContent = `第 ${round} / 3 张面皮`;
      });
      return;
    }

    if (step === "pleat") {
      let pleats = 0;
      let startTime = null;
      const total = cfg.pleats || 22;

      els.minigameBox.innerHTML = `
        <div class="mg-head">
          <span class="mg-title">${node.order_label || "第四步 · 包馅"}</span>
          <span class="mg-progress" id="pleat-prog">0 / ${total} 褶</span>
        </div>
        <p class="mg-inst">${cfg.instruction || "快速点击「捏一褶」完成 22 个褶子，最后收紧顶部！"}</p>
        <div class="pleat-stage">
          <div class="pleat-dots" id="pleat-dots">
            ${Array.from({ length: total }, () => `<span class="pleat-dot"></span>`).join("")}
          </div>
        </div>
        <div class="mg-feedback" id="pleat-fb">顺时针捏出均匀的褶子</div>
        <div class="mg-actions">
          <button type="button" class="btn btn-primary" id="pleat-hit">捏一褶</button>
          <button type="button" class="btn btn-primary hidden" id="pleat-seal">收紧顶部封口</button>
        </div>
      `;

      const dots = els.minigameBox.querySelectorAll(".pleat-dot");
      const prog = document.getElementById("pleat-prog");
      const fb = document.getElementById("pleat-fb");
      const hitBtn = document.getElementById("pleat-hit");
      const sealBtn = document.getElementById("pleat-seal");

      hitBtn.addEventListener("click", () => {
        if (!startTime) startTime = Date.now();
        if (pleats < total) {
          dots[pleats].classList.add("filled");
          pleats += 1;
          prog.textContent = `${pleats} / ${total} 褶`;
          if (pleats === 11) fb.textContent = "第一轮 11 褶完成，继续顺时针捏完！";
          if (pleats >= total) {
            hitBtn.classList.add("hidden");
            sealBtn.classList.remove("hidden");
            fb.textContent = "22 褶到位！点击收紧顶部封口。";
          }
        }
      });

      sealBtn.addEventListener("click", () => {
        const elapsed = (Date.now() - (startTime || Date.now())) / 1000;
        const quality = elapsed <= 12 ? "惊艳" : elapsed <= 22 ? "合格" : "普通";
        completeMinigame(node, quality);
      });
      return;
    }

    // steam step
    let temp = 15;
    let dir = 1;
    const zStart = 58 - craftBonus * 0.4;
    const zWidth = 22 + craftBonus * 0.8;

    els.minigameBox.innerHTML = `
      <div class="mg-head">
        <span class="mg-title">${node.order_label || "第五步 · 蒸制"}</span>
        <span class="mg-progress">控火开笼</span>
      </div>
      <p class="mg-inst">${cfg.instruction || "等待蒸汽温度到达金色最佳窗口，按下「揭盖开笼」！"}</p>
      <div class="mg-track">
        <div class="mg-zone" style="left:${zStart}%;width:${zWidth}%;"></div>
        <div class="mg-pointer" id="steam-ptr" style="left:15%;"></div>
      </div>
      <div class="mg-feedback" id="steam-fb">白气正在升腾……</div>
      <div class="mg-actions">
        <button type="button" class="btn btn-primary" id="steam-hit">揭盖开笼</button>
      </div>
    `;

    const ptr = document.getElementById("steam-ptr");
    function tick() {
      temp += dir * 1.15;
      if (temp >= 96) { temp = 96; dir = -1; }
      if (temp <= 8) { temp = 8; dir = 1; }
      ptr.style.left = `${temp}%`;
      activeLoopId = requestAnimationFrame(tick);
    }
    activeLoopId = requestAnimationFrame(tick);

    document.getElementById("steam-hit").addEventListener("click", () => {
      const dist = Math.abs(temp - (zStart + zWidth / 2));
      const quality = temp >= zStart && temp <= zStart + zWidth ? "惊艳" : dist <= 22 ? "合格" : "普通";
      completeMinigame(node, quality);
    });
  }

  function renderEnding(node) {
    const gradeLabel = { high: "烟火入心", mid: "守灶有声", low: "第一笼起步" }[state.chapter1_grade] || "第一笼完成";
    const flagsHtml = state.flags.length
      ? state.flags.map((f) => `<span class="stat-pill">${f}</span>`).join(" ")
      : `<span class="stat-pill">初入灶台</span>`;

    els.endingBox.innerHTML = `
      <span class="ending-badge">获得关键残页：失传老面配方 · 残页一</span>
      <h3>第一章完成 · ${gradeLabel}</h3>
      <p style="color:var(--paper-dim);font-size:14.5px;margin-bottom:12px;">
        「这不是林叔的包子。」张思铭的话留在门外。明天清晨，店门还要继续开——更多街坊、四项非遗与其余五片老面配方在完整版 PC 端等你解锁。
      </p>
      <div style="display:flex;justify-content:center;gap:8px;flex-wrap:wrap;margin-bottom:8px;">${flagsHtml}</div>
      <div class="ending-stats-grid">
        <div class="ending-stat"><strong>${state.craft}</strong><span>手艺</span></div>
        <div class="ending-stat"><strong>${state.city_taste}</strong><span>城味</span></div>
        <div class="ending-stat"><strong>${state.reputation}</strong><span>口碑</span></div>
        <div class="ending-stat"><strong>${state.steam}</strong><span>蒸汽值</span></div>
      </div>
      <div class="overlay-actions">
        <button type="button" class="btn btn-primary" id="btn-replay-end">重新体验第一章</button>
        <a href="https://github.com/Ziranhuan/shenglongxiang-game" target="_blank" rel="noopener" class="btn btn-ghost">GitHub 完整 6 章源码</a>
      </div>
    `;
    document.getElementById("btn-replay-end").addEventListener("click", restartChapter);
  }

  function restartChapter() {
    stopAnimLoop();
    state = clone(DEFAULT_STATE);
    historyStack = [];
    localStorage.removeItem(STORAGE_KEY);
    gotoNode(gameData.start || "c001", false);
  }

  /* =====================================================
     PET 「笼宝」 LOCAL KB + HINTS
     ===================================================== */
  function setPetMood(mood) {
    const map = {
      happy: "assets/pet_happy.webp",
      cheer: "assets/pet_cheer.webp",
      think: "assets/pet_think.webp",
      talk: "assets/pet_talk.webp",
    };
    const src = map[mood] || map.happy;
    els.petFabImg.setAttribute("src", src);
    els.petPanelAvatar.setAttribute("src", src);
  }

  function appendPetMsg(text, who) {
    const div = document.createElement("div");
    div.className = `pet-msg ${who}`;
    div.textContent = text;
    els.petMessages.appendChild(div);
    els.petMessages.scrollTop = els.petMessages.scrollHeight;
  }

  function charBigrams(str) {
    const cleaned = (str || "").replace(/[\s？?。，、！!]/g, "");
    const set = new Set();
    if (cleaned.length < 2) {
      if (cleaned) set.add(cleaned);
      return set;
    }
    for (let i = 0; i < cleaned.length - 1; i += 1) {
      set.add(cleaned.slice(i, i + 2));
    }
    return set;
  }

  function answerPetQuery(rawQuery) {
    const q = (rawQuery || "").trim();
    if (!q || !gameData) return;

    if (q === "__HINT__") {
      setPetMood("think");
      const hint = gameData.hints[state.node];
      if (hint) {
        appendPetMsg(hint, "bot");
      } else {
        appendPetMsg("先跟着小满的步子慢慢来，不急着追求满分，每一笼都会教人东西的~", "bot");
      }
      return;
    }

    setPetMood("talk");
    const kb = gameData.kb || [];
    for (const item of kb) {
      if (item.name === q || (item.aliases || []).includes(q)) {
        const bg = item.cultural_bg.length > 80 ? `${item.cultural_bg.slice(0, 80)}……` : item.cultural_bg;
        appendPetMsg(`嘿嘿！你问的是【${item.name}】吧？${item.intro} ${item.features} ${bg}`, "bot");
        return;
      }
    }

    const qBi = charBigrams(q);
    let best = null;
    let bestScore = 0;
    for (const item of kb) {
      const text = item.name + (item.aliases || []).join("") + item.intro + item.features + item.cultural_bg;
      const tBi = charBigrams(text);
      let overlap = 0;
      qBi.forEach((g) => { if (tBi.has(g)) overlap += 1; });
      if (overlap > bestScore) {
        bestScore = overlap;
        best = item;
      }
    }

    if (best && bestScore > 0) {
      const bg = best.cultural_bg.length > 80 ? `${best.cultural_bg.slice(0, 80)}……` : best.cultural_bg;
      appendPetMsg(`嘿嘿！你问的是【${best.name}】吧？${best.intro} ${best.features} ${bg}`, "bot");
      return;
    }

    const fallbacks = gameData.fallbacks || ["嘿嘿，俺笼宝就知道吃的，你问问嵊州小笼包、榨面、豆腐包试试？"];
    appendPetMsg(fallbacks[Math.floor(Math.random() * fallbacks.length)], "bot");
  }

  /* =====================================================
     INIT & EVENTS
     ===================================================== */
  async function init() {
    const resp = await fetch("data/chapter1.json");
    gameData = await resp.json();

    const saved = loadSavedProgress();
    if (saved) {
      els.btnPlayResume.classList.remove("hidden");
    }

    els.btnPlayStart.addEventListener("click", () => {
      state = clone(DEFAULT_STATE);
      historyStack = [];
      gotoNode(gameData.start || "c001", false);
    });

    els.btnPlayResume.addEventListener("click", () => {
      const s = loadSavedProgress();
      if (s) {
        state = s.state;
        historyStack = s.historyStack || [];
        renderCurrentNode();
      }
    });

    els.heroStartBtn?.addEventListener("click", () => {
      if (!els.startOverlay.classList.contains("hidden")) {
        els.btnPlayStart.click();
      }
    });

    els.btnTcNext.addEventListener("click", () => {
      const node = gameData.nodes[state.node];
      if (node && node.next) gotoNode(node.next, true);
    });

    els.dialogueBar.addEventListener("click", advanceDialogue);

    document.addEventListener("keydown", (e) => {
      if (document.activeElement === els.petInput) return;
      if (e.code === "Space" || e.code === "Enter") {
        const node = gameData?.nodes[state.node];
        if (!els.dialogueBar.classList.contains("hidden") && node?.type === "line") {
          e.preventDefault();
          advanceDialogue();
          return;
        }
        if (!els.minigameOverlay.classList.contains("hidden")) {
          const hitBtn = document.getElementById("knead-hit") || document.getElementById("wrap-hit") || document.getElementById("steam-hit") || document.getElementById("pleat-hit") || document.getElementById("mg-continue-btn");
          if (hitBtn && !hitBtn.classList.contains("hidden")) {
            e.preventDefault();
            hitBtn.click();
          }
        }
      }
    });

    els.btnBack.addEventListener("click", () => {
      if (historyStack.length === 0) return;
      stopAnimLoop();
      state = historyStack.pop();
      saveProgress();
      renderCurrentNode();
    });

    els.btnRestart.addEventListener("click", restartChapter);

    els.btnBgm.addEventListener("click", () => {
      if (bgmPlaying) {
        els.bgmAudio.pause();
        bgmPlaying = false;
        els.btnBgm.textContent = "BGM: 关";
      } else {
        els.bgmAudio.volume = 0.45;
        els.bgmAudio.play().catch(() => {});
        bgmPlaying = true;
        els.btnBgm.textContent = "BGM: 开";
      }
    });

    els.btnFullscreen.addEventListener("click", () => {
      if (!document.fullscreenElement) {
        els.shell.requestFullscreen?.().catch(() => {});
      } else {
        document.exitFullscreen?.().catch(() => {});
      }
    });

    // Pet widget
    appendPetMsg("热乎着呢！俺是「笼宝」，关于嵊州小吃或者当前步骤卡壳了，随时问俺~", "bot");

    els.petFab.addEventListener("click", () => {
      els.petPanel.classList.toggle("hidden");
    });

    els.petClose.addEventListener("click", () => {
      els.petPanel.classList.add("hidden");
    });

    document.querySelectorAll(".pet-chip").forEach((chip) => {
      chip.addEventListener("click", () => {
        const q = chip.dataset.q;
        appendPetMsg(q === "__HINT__" ? "给我一点当前提示" : q, "user");
        answerPetQuery(q);
      });
    });

    els.petForm.addEventListener("submit", (e) => {
      e.preventDefault();
      const val = els.petInput.value.trim();
      if (!val) return;
      els.petInput.value = "";
      appendPetMsg(val, "user");
      answerPetQuery(val);
    });
  }

  init().catch((err) => {
    console.error("Failed to initialize web demo:", err);
  });
})();
