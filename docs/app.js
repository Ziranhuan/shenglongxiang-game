(function () {
  "use strict";

  const STORAGE_KEY = "shenglongxiang_ch1_save_v2";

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
    craft_metrics: {
      knead: null,
      filling: null,
      wrapper: null,
      pleat: null,
      steam: null,
    },
    chapter1_grade: "unset",
    express_mode: false,
  };

  const SKIP_PRE_MINIGAME_NODES = new Set([
    "s1_game",
    "s2_game",
    "s3_game",
    "s4_game",
    "s5_game",
  ]);

  const EXPRESS_CHAIN = {
    s1_game__action: "s2_game__action",
    s2_game__action: "s3_game__action",
    s3_game__action: "s4_game__action",
    s4_game__action: "s5_game__action",
  };

  const STEP_LABELS = [
    ["knead", "和面"],
    ["filling", "调馅"],
    ["wrapper", "制皮"],
    ["pleat", "包馅"],
    ["steam", "蒸制"],
  ];

  let gameData = null;
  let state = clone(DEFAULT_STATE);
  let historyStack = [];
  let typingTimer = null;
  let fullLineText = "";
  let isTyping = false;
  let bgmPlaying = false;
  let activeLoopId = null;
  let activeMinigameDestroy = null;
  let isPlayingStage = false;

  const els = {
    shell: document.getElementById("game-shell"),
    heroStartBtn: document.getElementById("hero-start-btn"),
    heroExpressBtn: document.getElementById("hero-express-btn"),
    demoVideo: document.getElementById("demo-video"),
    statCraft: document.getElementById("stat-craft"),
    statTaste: document.getElementById("stat-taste"),
    statRep: document.getElementById("stat-rep"),
    statSteam: document.getElementById("stat-steam"),
    btnBgm: document.getElementById("btn-bgm"),
    btnSfx: document.getElementById("btn-sfx"),
    btnBack: document.getElementById("btn-back"),
    btnRestart: document.getElementById("btn-restart"),
    btnFullscreen: document.getElementById("btn-fullscreen"),
    stageBg: document.getElementById("stage-bg"),
    stagePortrait: document.getElementById("stage-portrait"),
    portraitWrap: document.getElementById("portrait-wrap"),
    startOverlay: document.getElementById("start-overlay"),
    btnPlayStart: document.getElementById("btn-play-start"),
    btnPlayResume: document.getElementById("btn-play-resume"),
    btnExpressCook: document.getElementById("btn-express-cook"),
    titlecardOverlay: document.getElementById("titlecard-overlay"),
    tcChap: document.getElementById("tc-chap"),
    tcTitle: document.getElementById("tc-title"),
    tcSub: document.getElementById("tc-sub"),
    btnTcNext: document.getElementById("btn-tc-next"),
    choicesOverlay: document.getElementById("choices-overlay"),
    choicesBadge: document.getElementById("choices-badge"),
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

  function mergeState(saved) {
    const base = clone(DEFAULT_STATE);
    if (!saved || typeof saved !== "object") return base;
    return Object.assign(base, saved, {
      craft_metrics: Object.assign(
        clone(DEFAULT_STATE.craft_metrics),
        saved.craft_metrics || {}
      ),
      flags: Array.isArray(saved.flags) ? saved.flags : [],
      applied_nodes: Array.isArray(saved.applied_nodes) ? saved.applied_nodes : [],
      minigame_results:
        saved.minigame_results && typeof saved.minigame_results === "object"
          ? saved.minigame_results
          : {},
    });
  }

  function stopActiveMinigame() {
    if (typeof activeMinigameDestroy === "function") {
      try {
        activeMinigameDestroy();
      } catch (_) {}
      activeMinigameDestroy = null;
    }
  }

  function stopAnimLoop() {
    if (activeLoopId !== null) {
      cancelAnimationFrame(activeLoopId);
      activeLoopId = null;
    }
    stopActiveMinigame();
  }

  function saveProgress() {
    if (!isPlayingStage || state.express_mode) return;
    try {
      localStorage.setItem(
        STORAGE_KEY,
        JSON.stringify({ state, historyStack: historyStack.slice(-60) })
      );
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
    els.btnBack.disabled = !isPlayingStage || historyStack.length === 0;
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
    if (!gameData) return;

    let targetId = nodeId;
    if (
      SKIP_PRE_MINIGAME_NODES.has(targetId) &&
      gameData.nodes[targetId] &&
      gameData.nodes[targetId].next
    ) {
      targetId = gameData.nodes[targetId].next;
    }

    if (!gameData.nodes[targetId]) return;
    if (pushHist) pushSnapshot();
    isPlayingStage = true;
    state.node = targetId;
    saveProgress();
    renderCurrentNode();
  }

  function renderCurrentNode() {
    const node = gameData.nodes[state.node];
    if (!node) return;
    isPlayingStage = true;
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
        els.speakerTag.textContent =
          node.speaker === "文化札记" ? "外公手账札记" : node.speaker;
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
      const rawPrompt = node.prompt || "请做出选择";
      const isCultureQuiz = /^嵊州文化问答/.test(rawPrompt);
      const cleanPrompt = rawPrompt.replace(/^嵊州文化问答[①②③④⑤][：:]\s*/, "");
      if (els.choicesBadge) {
        els.choicesBadge.textContent = isCultureQuiz
          ? "外公手账边注 · 嵊州风物"
          : "这一刻的选择";
      }
      els.choicesPrompt.textContent = cleanPrompt;
      els.choicesContext.textContent = isCultureQuiz
        ? "答错不扣分，随口聊聊剡城里的老讲究。"
        : node.context || "按自己的心意选择，故事会继续。";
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
     EXPRESS MODE & COVER RESET
     ===================================================== */
  function returnToCover() {
    stopAnimLoop();
    clearInterval(typingTimer);
    isTyping = false;
    isPlayingStage = false;
    state = clone(DEFAULT_STATE);
    historyStack = [];
    hideAllOverlays();
    els.portraitWrap.classList.add("hidden");
    els.stageBg.setAttribute("src", "assets/bg_shop_exterior.webp");
    els.stageBg.style.filter = "brightness(1)";
    els.startOverlay.classList.remove("hidden");
    const saved = loadSavedProgress();
    els.btnPlayResume.classList.toggle("hidden", !saved);
    updateHud();
  }

  function startExpressCooking() {
    stopAnimLoop();
    state = clone(DEFAULT_STATE);
    state.express_mode = true;
    historyStack = [];
    gotoNode("s1_game__action", false);
  }

  /* =====================================================
     5 TACTILE CANVAS COOKING MINI-GAMES
     ===================================================== */
  function completeMinigame(node, quality, stepMetrics) {
    stopAnimLoop();
    const cfg = node.game_config || {};
    const step = cfg.step || "knead";
    const route =
      (node.quality_routes &&
        (node.quality_routes[quality] ||
          node.quality_routes["合格"] ||
          node.quality_routes["普通"])) ||
      {};

    state.minigame_results[node.order_key || state.node] = quality;
    state.craft_metrics[step] = stepMetrics || { quality };

    if (!state.express_mode) {
      setPetMood(quality === "惊艳" ? "cheer" : "happy");
    }

    if (state.express_mode && step === "steam") {
      applyEffects(route.effects, `${state.node}:${quality}`);
      renderExpressSummary();
      return;
    }

    const isSteamStep = step === "steam";
    const nextExpressId = EXPRESS_CHAIN[state.node];
    const nextBtnLabel =
      state.express_mode && nextExpressId ? "下一步工序" : "继续剧情";

    const review =
      isSteamStep && window.SLXMiniGames
        ? window.SLXMiniGames.getBasketReview(state.craft_metrics)
        : null;

    if (review) {
      setPetMood(review.mood);
      appendPetMsg(review.comment, "bot");
    }

    els.minigameBox.innerHTML = `
      <div class="mg-head">
        <span class="mg-title">${node.order_label || "手作完成"}</span>
        <span class="mg-progress">手艺判定：${quality}</span>
      </div>
      ${
        isSteamStep
          ? `<div class="basket-showcase">
               <canvas class="basket-canvas" id="mg-basket-canvas" data-size="180"></canvas>
               <p class="basket-review-note">笼宝：「${review ? review.comment : "热乎乎出笼啦！"}」</p>
             </div>`
          : `<div class="mg-feedback">本步手艺判定：<strong>${quality}</strong></div>
             <p class="mg-inst" style="text-align:center;">${
               quality === "惊艳"
                 ? "手感恰到好处，像外公手把手教过一般。"
                 : quality === "合格"
                 ? "稳稳做成了这一步，继续往下走吧。"
                 : "虽然手忙脚乱了些，但做坏的一笼最会教人。"
             }</p>`
      }
      <div class="mg-actions">
        <button type="button" class="btn btn-primary" id="mg-continue-btn">${nextBtnLabel}</button>
      </div>
    `;

    if (isSteamStep && window.SLXMiniGames) {
      window.SLXMiniGames.renderBasketCanvas(
        document.getElementById("mg-basket-canvas"),
        state.craft_metrics
      );
    }

    document
      .getElementById("mg-continue-btn")
      .addEventListener("click", () => {
        if (state.express_mode && nextExpressId) {
          applyEffects(route.effects, `${state.node}:${quality}`);
          gotoNode(nextExpressId, false);
        } else {
          pushSnapshot();
          applyEffects(route.effects, `${state.node}:${quality}`);
          gotoNode(route.next, false);
        }
      });
  }

  function renderExpressSummary() {
    const review = window.SLXMiniGames
      ? window.SLXMiniGames.getBasketReview(state.craft_metrics)
      : { mood: "cheer", comment: "第一笼热气腾腾出锅啦！" };

    setPetMood(review.mood);
    appendPetMsg(review.comment, "bot");

    const tagsHtml = STEP_LABELS.map(([key, label]) => {
      const q = (state.craft_metrics[key] && state.craft_metrics[key].quality) || "完成";
      return `<span class="stat-pill">${label} <strong>${q}</strong></span>`;
    }).join("");

    els.minigameBox.innerHTML = `
      <div class="mg-head">
        <span class="mg-title">五步手作体验完成 · 第一笼出锅</span>
        <span class="mg-progress">直奔厨房模式</span>
      </div>
      <div class="basket-showcase">
        <canvas class="basket-canvas" id="express-basket-canvas" data-size="180"></canvas>
        <p class="basket-review-note">笼宝：「${review.comment}」</p>
      </div>
      <div style="display:flex;justify-content:center;gap:8px;flex-wrap:wrap;margin-bottom:14px;">
        ${tagsHtml}
      </div>
      <div class="mg-actions">
        <button type="button" class="btn btn-primary" id="express-full-btn">从头体验第一章完整剧情</button>
        <button type="button" class="btn btn-ghost" id="express-retry-btn">再做一笼包子</button>
      </div>
    `;

    if (window.SLXMiniGames) {
      window.SLXMiniGames.renderBasketCanvas(
        document.getElementById("express-basket-canvas"),
        state.craft_metrics
      );
    }

    document
      .getElementById("express-full-btn")
      .addEventListener("click", () => {
        state = clone(DEFAULT_STATE);
        historyStack = [];
        gotoNode(gameData.start || "c001", false);
      });

    document
      .getElementById("express-retry-btn")
      .addEventListener("click", startExpressCooking);
  }

  function renderCookingMinigame(node) {
    const cfg = node.game_config || {};
    const step = cfg.step || "knead";
    const craftBonus = Math.min(10, state.craft * 1.2);

    stopActiveMinigame();

    if (window.SLXMiniGames) {
      activeMinigameDestroy = window.SLXMiniGames.mount(
        els.minigameBox,
        step,
        {
          craftBonus,
          node,
          metrics: state.craft_metrics,
          onPetReact(mood, msg) {
            if (mood) setPetMood(mood);
            if (msg) appendPetMsg(msg, "bot");
          },
          onComplete(quality, stepMetrics) {
            completeMinigame(node, quality, stepMetrics);
          },
        }
      );
    }
  }

  function renderEnding(node) {
    const gradeLabel =
      { high: "烟火入心", mid: "守灶有声", low: "第一笼起步" }[
        state.chapter1_grade
      ] || "第一笼完成";

    const hasCooked = STEP_LABELS.some(([k]) => !!state.craft_metrics[k]);
    const review =
      hasCooked && window.SLXMiniGames
        ? window.SLXMiniGames.getBasketReview(state.craft_metrics)
        : null;

    const flagsHtml = state.flags.length
      ? state.flags.map((f) => `<span class="stat-pill">${f}</span>`).join(" ")
      : `<span class="stat-pill">初入灶台</span>`;

    els.endingBox.innerHTML = `
      <span class="ending-badge">获得关键残页：失传老面配方 · 残页一</span>
      <h3>第一章完成 · ${gradeLabel}</h3>
      ${
        hasCooked
          ? `<div class="basket-showcase">
               <canvas class="basket-canvas" id="ending-basket-canvas" data-size="168"></canvas>
               ${
                 review
                   ? `<p class="basket-review-note">笼宝：「${review.comment}」</p>`
                   : ""
               }
             </div>`
          : ""
      }
      <p style="color:var(--paper-dim);font-size:14.5px;margin-bottom:12px;">
        「这不是林叔的包子。」张思铭的话留在门外。明天清晨，店门还要继续开——更多街坊、非遗手艺与其余五片老面配方在完整版 PC 端等你解锁。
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

    if (hasCooked && window.SLXMiniGames) {
      window.SLXMiniGames.renderBasketCanvas(
        document.getElementById("ending-basket-canvas"),
        state.craft_metrics
      );
    }

    document
      .getElementById("btn-replay-end")
      .addEventListener("click", restartChapter);
  }

  function restartChapter() {
    stopAnimLoop();
    state = clone(DEFAULT_STATE);
    historyStack = [];
    localStorage.removeItem(STORAGE_KEY);
    returnToCover();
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
        appendPetMsg(
          "先跟着小满的步子慢慢来，不急着追求满分，每一笼都会教人东西的~",
          "bot"
        );
      }
      return;
    }

    setPetMood("talk");
    const kb = gameData.kb || [];
    for (const item of kb) {
      if (item.name === q || (item.aliases || []).includes(q)) {
        const bg =
          item.cultural_bg.length > 80
            ? `${item.cultural_bg.slice(0, 80)}……`
            : item.cultural_bg;
        appendPetMsg(
          `嘿嘿！你问的是【${item.name}】吧？${item.intro} ${item.features} ${bg}`,
          "bot"
        );
        return;
      }
    }

    const qBi = charBigrams(q);
    let best = null;
    let bestScore = 0;
    for (const item of kb) {
      const text =
        item.name +
        (item.aliases || []).join("") +
        item.intro +
        item.features +
        item.cultural_bg;
      const tBi = charBigrams(text);
      let overlap = 0;
      qBi.forEach((g) => {
        if (tBi.has(g)) overlap += 1;
      });
      if (overlap > bestScore) {
        bestScore = overlap;
        best = item;
      }
    }

    if (best && bestScore > 0) {
      const bg =
        best.cultural_bg.length > 80
          ? `${best.cultural_bg.slice(0, 80)}……`
          : best.cultural_bg;
      appendPetMsg(
        `嘿嘿！你问的是【${best.name}】吧？${best.intro} ${best.features} ${bg}`,
        "bot"
      );
      return;
    }

    const fallbacks = gameData.fallbacks || [
      "嘿嘿，俺笼宝就知道吃的，你问问嵊州小笼包、榨面、豆腐包试试？",
    ];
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
    updateHud();

    els.btnPlayStart.addEventListener("click", () => {
      state = clone(DEFAULT_STATE);
      historyStack = [];
      gotoNode(gameData.start || "c001", false);
    });

    els.btnPlayResume.addEventListener("click", () => {
      const s = loadSavedProgress();
      if (s) {
        state = mergeState(s.state);
        historyStack = s.historyStack || [];
        renderCurrentNode();
      }
    });

    els.btnExpressCook.addEventListener("click", startExpressCooking);

    els.heroStartBtn?.addEventListener("click", () => {
      if (!els.startOverlay.classList.contains("hidden")) {
        els.btnPlayStart.click();
      }
    });

    els.heroExpressBtn?.addEventListener("click", () => {
      startExpressCooking();
    });

    els.demoVideo?.addEventListener("play", () => {
      if (bgmPlaying) {
        els.bgmAudio.pause();
        bgmPlaying = false;
        els.btnBgm.textContent = "音乐: 关";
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
        if (
          isPlayingStage &&
          !els.dialogueBar.classList.contains("hidden") &&
          node?.type === "line"
        ) {
          e.preventDefault();
          advanceDialogue();
          return;
        }
        if (
          isPlayingStage &&
          !els.minigameOverlay.classList.contains("hidden")
        ) {
          const contBtn =
            document.getElementById("mg-continue-btn") ||
            document.getElementById("express-full-btn");
          if (contBtn && !contBtn.classList.contains("hidden")) {
            e.preventDefault();
            contBtn.click();
          }
        }
      }
    });

    els.btnBack.addEventListener("click", () => {
      if (!isPlayingStage || historyStack.length === 0) return;
      stopAnimLoop();
      state = mergeState(historyStack.pop());
      saveProgress();
      renderCurrentNode();
    });

    els.btnRestart.addEventListener("click", restartChapter);

    els.btnBgm.addEventListener("click", () => {
      if (bgmPlaying) {
        els.bgmAudio.pause();
        bgmPlaying = false;
        els.btnBgm.textContent = "音乐: 关";
      } else {
        els.bgmAudio.volume = 0.45;
        els.bgmAudio.play().catch(() => {});
        bgmPlaying = true;
        els.btnBgm.textContent = "音乐: 开";
      }
    });

    els.btnSfx?.addEventListener("click", () => {
      if (!window.SLXMiniGames) return;
      const nextMuted = !window.SLXMiniGames.isMuted();
      window.SLXMiniGames.setMuted(nextMuted);
      els.btnSfx.textContent = nextMuted ? "音效: 关" : "音效: 开";
    });

    els.btnFullscreen.addEventListener("click", () => {
      if (!document.fullscreenElement) {
        els.shell.requestFullscreen?.().catch(() => {});
      } else {
        document.exitFullscreen?.().catch(() => {});
      }
    });

    // Pet widget
    appendPetMsg(
      "热乎着呢！俺是「笼宝」，想了解嵊州小吃或者做包子卡壳了，随时问俺~",
      "bot"
    );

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
