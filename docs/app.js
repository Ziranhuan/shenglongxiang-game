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
    evidence: [],
    recipes: [],
    confrontation_misses: {},
    chapter2_progress: {},
  };

  const SKIP_PRE_MINIGAME_NODES = new Set([
    "s1_game",
    "s2_game",
    "s3_game",
    "s4_game",
    "s5_game",
  ]);

  const LEGACY_QUIZ_NODE = /^s([1-5])_qa(?:__feedback_\d+)?$/;

  function normalizeChapterNode(nodeId) {
    const oldQuiz = LEGACY_QUIZ_NODE.exec(String(nodeId || ""));
    if (oldQuiz) return `s${oldQuiz[1]}_game__action`;
    if (SKIP_PRE_MINIGAME_NODES.has(nodeId)) return `${nodeId}__action`;
    if (nodeId === "q_grade") return "q_grade__action";
    return gameData?.legacy_redirects?.[nodeId] || nodeId;
  }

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
  let minigameSession = 0;
  let pendingMinigameAdvance = null;
  let completedMinigameSession = null;
  const portraitPreloads = new Map();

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
    btnChapter2: document.getElementById("btn-chapter2"),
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
      node: normalizeChapterNode(saved.node || base.node),
      craft_metrics: Object.assign(
        clone(DEFAULT_STATE.craft_metrics),
        saved.craft_metrics || {}
      ),
      flags: Array.isArray(saved.flags) ? saved.flags.filter((flag) => !/^文化通/.test(flag)) : [],
      applied_nodes: Array.isArray(saved.applied_nodes) ? saved.applied_nodes : [],
      evidence: Array.isArray(saved.evidence) ? saved.evidence : [],
      recipes: Array.isArray(saved.recipes) ? saved.recipes : [],
      confrontation_misses: saved.confrontation_misses || {},
      chapter2_progress: saved.chapter2_progress || {},
      minigame_results:
        saved.minigame_results && typeof saved.minigame_results === "object"
          ? saved.minigame_results
          : {},
    });
  }

  function stopActiveMinigame() {
    minigameSession += 1;
    if (pendingMinigameAdvance !== null) {
      clearTimeout(pendingMinigameAdvance);
      pendingMinigameAdvance = null;
    }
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
    document.getElementById("hud-chapter").textContent = isChapter2()
      ? "第二章 · 会打招呼的包子" : "第一章 · 第一笼包子";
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
      } else if (["evidence_add", "evidence_add_list", "recipe_add"].includes(k)) {
        const list = k === "recipe_add" ? state.recipes : state.evidence;
        for (const item of Array.isArray(v) ? v : [v]) {
          if (!list.includes(item)) list.push(item);
        }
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
    if (isChapter2()) warmUpcomingPortraits(node);
  }

  function warmUpcomingPortraits(node) {
    // Warm a few nearby story steps while their dialogue is being read.
    // The same cache serves direct entry, save/resume and choice branches.
    const visited = new Set();
    function visit(current, depth) {
      if (!current || depth > 3 || visited.has(current)) return;
      visited.add(current);
      const src = current.portrait_src;
      if (src && !portraitPreloads.has(src)) {
        const image = new Image();
        image.decoding = "async";
        image.src = src;
        portraitPreloads.set(src, image);
      }
      const targets = [current.next, current.success_next, current.fail_next,
        ...(current.options || []).map((option) => option.next),
        ...Object.values(current.quality_routes || {}).map((route) => route.next)];
      for (const target of targets) visit(gameData.nodes[target], depth + 1);
    }
    visit(node, 0);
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
    // Compatibility for old grade nodes: the chapter now closes as a memory,
    // without a score threshold or a relationship reward for perfect answers.
    state.chapter1_grade = "memory";
    return node.grade_routes?.mid || node.grade_routes?.low || node.grade_routes?.high;
  }

  function gotoNode(nodeId, pushHist = true) {
    stopAnimLoop();
    if (!gameData) return;

    const targetId = normalizeChapterNode(nodeId);

    if (!gameData.nodes[targetId]) return;
    if (pushHist) pushSnapshot();
    isPlayingStage = true;
    state.node = targetId;
    saveProgress();
    renderCurrentNode();
  }

  function renderCurrentNode() {
    state.node = normalizeChapterNode(state.node);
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
    els.minigameOverlay.scrollTop = 0;
    els.endingOverlay.scrollTop = 0;
    if (node.effects && node.type !== "ending") {
      applyEffects(node.effects, state.node);
      saveProgress();
    }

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
      startTypewriter(resolveChapterText(state.node, node.text || ""));
      return;
    }

    if (node.type === "title_card" || node.type === "card") {
      els.tcChap.textContent = node.chapter || "第一章";
      els.tcTitle.textContent = node.title || "第一笼包子";
      els.tcSub.textContent = node.subtitle || "嵊笼乡 · 剡城寻味";
      els.btnTcNext.textContent = isChapter2() ? "继续故事" : "推开厨房门";
      els.titlecardOverlay.classList.remove("hidden");
      return;
    }

    if (node.type === "choice") {
      if (els.choicesBadge) els.choicesBadge.textContent = "这一刻的选择";
      els.choicesPrompt.textContent = node.prompt || "按自己的心意选择";
      els.choicesContext.textContent = node.context || "按自己的心意选择，故事会继续。";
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
      if (isChapter2()) renderChapter2Minigame(node);
      else renderCookingMinigame(node);
      return;
    }

    if (node.type === "confrontation") {
      renderConfrontation(node);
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

  function isChapter2() {
    return /^(z2_|chapter2|chapter3_teaser)/.test(state.node);
  }

  function startChapter2(carryProgress = false) {
    stopAnimLoop();
    if (!carryProgress) state = clone(DEFAULT_STATE);
    state.express_mode = false;
    historyStack = [];
    gotoNode("chapter2_teaser", false);
  }

  function renderChapter2Minigame(node) {
    stopActiveMinigame();
    const session = minigameSession;
    const nodeId = state.node;
    activeMinigameDestroy = window.SLXChapter2Games.mount(els.minigameBox, node, {
      data: gameData,
      progress: state.chapter2_progress[nodeId],
      onChange(progress) {
        if (session !== minigameSession || state.node !== nodeId) return;
        state.chapter2_progress[nodeId] = clone(progress);
        saveProgress();
      },
      onComplete(quality) {
        if (session !== minigameSession || state.node !== nodeId) return;
        const route = node.quality_routes[quality] || node.quality_routes["合格"];
        state.minigame_results[node.order_key] = quality;
        applyEffects(route.effects, `${nodeId}:completed`);
        gotoNode(route.next, true);
      },
    });
  }

  function renderConfrontation(node) {
    els.minigameOverlay.classList.remove("hidden");
    const nodeId = state.node;
    const misses = state.confrontation_misses[nodeId] || 0;
    // Match the desktop chapter: all evidence offered in this round enters the notebook.
    for (const item of node.evidence || []) {
      if (!state.evidence.includes(item.id)) state.evidence.push(item.id);
    }
    saveProgress();
    els.minigameBox.innerHTML = `
      <section class="chapter2-game confrontation">
        <h3>${escapeHtml(node.title)}</h3>
        <p class="confrontation-speaker">${escapeHtml(node.speaker)}</p>
        <blockquote>${escapeHtml(node.statement)}</blockquote>
        <p>${escapeHtml(node.prompt)}</p>
        <p class="chapter2-feedback" role="status">${misses ? "这件证物压不住这句证词，再看看迟迟真正说了什么。" : "翻开证据册，选择一条证词回应。"}</p>
        <p class="confrontation-patience">情绪余量 ${3 - misses} / 3 · 说错后可以重新举证</p>
        <div class="evidence-list">${(node.evidence || []).map((item, i) => `
          <button type="button" class="choice-btn evidence-item" data-evidence="${i}">
            <strong>${escapeHtml(item.label)}</strong><span>${escapeHtml(item.detail)}</span>
          </button>`).join("")}</div>
      </section>`;
    els.minigameBox.querySelectorAll("[data-evidence]").forEach((button) => {
      button.addEventListener("click", () => {
        if (state.node !== nodeId) return;
        pushSnapshot();
        const evidence = node.evidence[Number(button.dataset.evidence)].id;
        if ([node.correct_evidence, ...(node.acceptable_evidence || [])].includes(evidence)) {
          applyEffects(node.success_effects, `${nodeId}:success`);
          state.confrontation_misses[nodeId] = 0;
          gotoNode(node.success_next, false);
        } else {
          state.confrontation_misses[nodeId] = misses + 1;
          if (misses + 1 >= 3) {
            state.confrontation_misses[nodeId] = 0;
            gotoNode(node.fail_next, false);
          } else {
            saveProgress();
            renderConfrontation(node);
          }
        }
      });
    });
  }

  /* =====================================================
     5 TACTILE CANVAS COOKING MINI-GAMES
     ===================================================== */
  function completeMinigame(node, quality, stepMetrics, session, completedNodeId) {
    // The producer is still inside onComplete: capture values first and leave its
    // call stack before gotoNode tears down the canvas, audio and final particles.
    if (session !== minigameSession || completedNodeId !== state.node || completedMinigameSession === session) return;
    completedMinigameSession = session;
    const safeQuality = ["惊艳", "合格", "普通"].includes(quality) ? quality : "普通";
    const step = node.game_config?.step || "knead";
    const route = node.quality_routes?.[safeQuality] || node.quality_routes?.["合格"] || {};
    const result = stepMetrics && typeof stepMetrics === "object" ? clone(stepMetrics) : {};
    state.minigame_results[node.order_key || completedNodeId] = safeQuality;
    state.craft_metrics[step] = Object.assign(result, { quality: safeQuality });
    applyEffects(route.effects, `${completedNodeId}:completed`);
    saveProgress();
    const nextId = state.express_mode && EXPRESS_CHAIN[completedNodeId]
      ? EXPRESS_CHAIN[completedNodeId]
      : route.next;
    pendingMinigameAdvance = setTimeout(() => {
      pendingMinigameAdvance = null;
      if (session !== minigameSession || state.node !== completedNodeId) return;
      if (state.express_mode && step === "steam") {
        stopActiveMinigame();
        renderExpressSummary();
      } else if (nextId) {
        gotoNode(nextId, true);
      }
    }, 0);
  }

  function basketState() {
    return window.SLXMiniGames?.buildBasketState?.(state.craft_metrics) || null;
  }

  function resolveChapterText(nodeId, fallback) {
    const basket = basketState();
    const batch = basket?.batch || {};
    const hero = basket?.hero || {};
    const missing = Array.isArray(hero.pleatClosed) ? hero.pleatClosed.filter((v) => !v).length : 0;
    const broken = (hero.wrapperHoles || []).some((hole) => !hole.patched);
    if (nodeId === "t001" && basket) {
      if (missing || broken) return "这里漏了点馅……下次得把皮补好，褶口也捏紧些。";
      if ((batch.soyDose || 0) > 0.78) return "酱油好像放多了，下一回得少倒点。";
      return "……好像没有外公做的好吃。";
    }
    return fallback;
  }

  function cultureReviewMarkup() {
    const notes = window.SLXMiniGames?.cultureNotes || gameData.kitchen_observations || [];
    if (!notes.length) return "";
    return `<details class="kitchen-observations"><summary>翻翻手账 · 五件厨房见闻</summary>${notes.map((note) =>
      `<p><strong>${escapeHtml(note.title || "厨房见闻")}</strong><br>${escapeHtml(note.detail || note.text || "")}</p>`
    ).join("")}</details>`;
  }

  function escapeHtml(value) {
    return String(value ?? "").replace(/[&<>"']/g, (char) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[char]));
  }

  function renderExpressSummary() {
    const review = window.SLXMiniGames?.getBasketReview(state.craft_metrics) || { mood: "happy", comment: "蒸好了，趁热尝尝吧。" };
    setPetMood(review.mood);
    appendPetMsg(review.comment, "bot");
    els.minigameBox.innerHTML = `
      <div class="mg-head"><span class="mg-title">第一笼 · 六只手作包子</span><span class="mg-progress">五步制作完成</span></div>
      <div class="basket-showcase"><canvas class="basket-canvas" id="express-basket-canvas" data-size="300"></canvas>
        <p class="basket-review-note">笼宝：「${escapeHtml(review.comment)}」</p></div>
      ${cultureReviewMarkup()}
      <div class="mg-actions">
        <button type="button" class="btn btn-primary" id="express-story-btn">尝尝这一笼，继续故事</button>
        <button type="button" class="btn btn-ghost" id="express-retry-btn">再做一笼包子</button>
      </div>`;
    window.SLXMiniGames?.renderBasketCanvas(document.getElementById("express-basket-canvas"), state.craft_metrics);
    document.getElementById("express-story-btn").addEventListener("click", () => gotoNode("t001", true));
    document.getElementById("express-retry-btn").addEventListener("click", startExpressCooking);
  }

  function renderCookingMinigame(node) {
    const cfg = node.game_config || {};
    const step = cfg.step || "knead";
    const craftBonus = Math.min(10, state.craft * 1.2);

    stopActiveMinigame();
    const session = minigameSession;
    const completedNodeId = state.node;
    completedMinigameSession = null;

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
            completeMinigame(node, quality, stepMetrics, session, completedNodeId);
          },
        }
      );
    }
  }

  function renderEnding(node) {
    if (isChapter2()) {
      els.endingBox.innerHTML = `
        <h3>第二章完成 · 会打招呼的包子</h3>
        <p class="chapter2-ending-quote">${escapeHtml(node.quote)}</p>
        <p>七味食材、迟迟的三句童言，还有蒸笼盖上的刻痕，都已收进手账。</p>
        <details class="kitchen-observations"><summary>翻看这一章的证据与配方</summary>
          ${state.evidence.map((item) => `<p>${escapeHtml(item)}</p>`).join("")}
          ${state.recipes.map((item) => `<p>配方 · ${escapeHtml(item)}</p>`).join("")}
        </details>
        <p class="basket-review-note">网页试玩已开放前两章。第三章起的故事可在桌面完整版中继续。</p>
        <div class="overlay-actions">
          <button type="button" class="btn btn-primary" id="btn-replay-ch2">再见一次迟迟</button>
          <button type="button" class="btn btn-ghost" id="btn-chapter-cover">返回章节选择</button>
          <a href="https://github.com/Ziranhuan/shenglongxiang-game" target="_blank" rel="noopener" class="btn btn-ghost">获取桌面完整版</a>
        </div>`;
      document.getElementById("btn-replay-ch2").addEventListener("click", () => startChapter2());
      document.getElementById("btn-chapter-cover").addEventListener("click", returnToCover);
      return;
    }
    const gradeLabel =
      { high: "第一笼包子", mid: "第一笼包子", low: "第一笼包子" }[
        state.chapter1_grade
      ] || "第一笼包子";

    const hasCooked = STEP_LABELS.some(([k]) => !!state.craft_metrics[k]);
    const review =
      hasCooked && window.SLXMiniGames
        ? window.SLXMiniGames.getBasketReview(state.craft_metrics)
        : null;

    const flagsHtml = state.flags.length
      ? state.flags.map((f) => `<span class="stat-pill">${f}</span>`).join(" ")
      : `<span class="stat-pill">初入灶台</span>`;

    els.endingBox.innerHTML = `
      <span class="ending-badge">已收好外公的油纸便签</span>
      <h3>第一章完成 · ${gradeLabel}</h3>
      ${
        hasCooked
          ? `<div class="basket-showcase">
               <canvas class="basket-canvas" id="ending-basket-canvas" data-size="300"></canvas>
               ${
                 review
                   ? `<p class="basket-review-note">笼宝：「${review.comment}」</p>`
                   : ""
               }
             </div>`
          : ""
      }
      <p style="color:var(--paper-dim);font-size:14.5px;margin-bottom:12px;">
        「小满，这不是林叔的包子吧？」<br>手账上能照着做的，小满已经试了一遍。偏偏缺了那页老面配方。
      </p>
      <div style="display:flex;justify-content:center;gap:8px;flex-wrap:wrap;margin-bottom:8px;">${flagsHtml}</div>
      ${cultureReviewMarkup()}
      <p class="basket-review-note">第二天清晨，迟迟推开了包子铺的门。继续看看，什么样的包子会打招呼。</p>
      <div class="overlay-actions">
        <button type="button" class="btn btn-primary" id="btn-next-chapter">继续第二章 · 会打招呼的包子</button>
        <button type="button" class="btn btn-primary" id="btn-replay-end">重新体验第一章</button>
        <a href="https://github.com/Ziranhuan/shenglongxiang-game" target="_blank" rel="noopener" class="btn btn-ghost">GitHub 完整 6 章源码</a>
      </div>
    `;
    document.getElementById("btn-next-chapter").addEventListener("click", () => startChapter2(true));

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
          "点一下对话框就能接着看。做包子时，可以试试画面下方的按钮。",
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
    const chapters = await Promise.all(["chapter1", "chapter2"].map(async (chapter) => {
      const resp = await fetch(`data/${chapter}.json?v=chapter2-portraits-20261212`);
      if (!resp.ok) throw new Error(`Chapter data could not load (${resp.status})`);
      return resp.json();
    }));
    gameData = Object.assign({}, chapters[0], {
      nodes: Object.assign({}, chapters[0].nodes, chapters[1].nodes),
      hints: Object.assign({}, chapters[0].hints, chapters[1].hints),
      ingredients: chapters[1].ingredients,
      ingredient_rounds: chapters[1].ingredient_rounds,
    });
    // Chapter one presents materials and memories, not a culture-score examination.
    document.getElementById("hud-stats")?.classList.add("hidden");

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
        historyStack = (Array.isArray(s.historyStack) ? s.historyStack : []).map(mergeState);
        renderCurrentNode();
        saveProgress();
      }
    });

    els.btnExpressCook.addEventListener("click", startExpressCooking);
    els.btnChapter2.addEventListener("click", () => startChapter2());
    document.getElementById("hero-chapter2-btn")?.addEventListener("click", () => startChapter2());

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
      if (
        e.defaultPrevented ||
        e.isComposing ||
        e.target?.closest?.("button, input, textarea, select, option, a, details, summary, [contenteditable]")
      ) return;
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
            document.getElementById("express-story-btn");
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

    els.btnRestart.addEventListener("click", returnToCover);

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

  // Read-only snapshots for integration checks; no skip or state mutation API.
  window.SLXChapter = Object.freeze({
    getState: () => clone(state),
    getCurrentNode: () => gameData?.nodes[state.node] ? clone(gameData.nodes[state.node]) : null,
    getKitchenObservations: () => clone(window.SLXMiniGames?.cultureNotes || gameData?.kitchen_observations || []),
  });

  init().catch((err) => {
    console.error("Failed to initialize web demo:", err);
    const message = document.createElement("p");
    message.textContent = "章节暂时未能载入，请刷新页面重试。";
    els.startOverlay.querySelector(".start-card")?.appendChild(message);
  });
})();
