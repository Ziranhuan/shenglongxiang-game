(function () {
  "use strict";

  const escape = (text) => String(text || "").replace(/[&<>"']/g, (char) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
  })[char]);

  function mount(container, node, options) {
    let destroyed = false;
    let timer = null;
    const cfg = node.game_config;
    const matching = node.gameplay === "ingredient_match";
    const rounds = options.data.ingredient_rounds;
    let progress = options.progress ? JSON.parse(JSON.stringify(options.progress)) :
      matching ? { round: 0, cards: [], matched: [], misses: 0, finished: false } :
        { stage: 0, rubbed: [], finished: false };
    // Unmatched cards turn face down on reload; collected pairs stay collected.
    let flipped = [];
    let feedback = "";
    let busy = false;

    function changed() { options.onChange(progress); }
    function button(label, action, className = "btn btn-primary") {
      const element = document.createElement("button");
      element.type = "button";
      element.className = className;
      element.textContent = label;
      element.addEventListener("click", () => { if (!destroyed) action(); });
      return element;
    }
    function shell(instruction) {
      container.innerHTML = `<section class="chapter2-game">
        <h3>${escape(cfg.title)}</h3><p class="chapter2-instruction">${escape(instruction)}</p>
        <div class="chapter2-workspace"></div>
        <p class="chapter2-feedback" role="status" aria-live="polite">${escape(feedback)}</p>
        <div class="chapter2-actions"></div></section>`;
      return container.querySelector(".chapter2-workspace");
    }
    function quality() {
      return matching ? progress.misses === 0 ? "惊艳" : progress.misses <= 6 ? "合格" : "普通" : "惊艳";
    }
    function result() {
      const work = shell("把今天找到的味道与记忆收好。");
      work.innerHTML = `<h4>${escape(cfg.result_title)}</h4><p class="chapter2-result">${escape(cfg.result_lines[quality()])}</p>`;
      if (matching) {
        const list = document.createElement("dl");
        list.className = "ingredient-notebook";
        list.innerHTML = Object.entries(options.data.ingredients).map(([name, text]) =>
          `<div><dt>${escape(name)}</dt><dd>${escape(text)}</dd></div>`).join("");
        work.append(list);
      }
      container.querySelector(".chapter2-actions").append(button(cfg.button, () => {
        destroyed = true;
        options.onComplete(quality());
      }));
    }
    function prepareRound() {
      if (!progress.cards.length) {
        progress.cards = rounds[progress.round].flatMap((name) => [name, name]);
        for (let i = progress.cards.length - 1; i > 0; i--) {
          const j = Math.floor(Math.random() * (i + 1));
          [progress.cards[i], progress.cards[j]] = [progress.cards[j], progress.cards[i]];
        }
        progress.matched = [];
        changed();
      }
    }
    function renderMatch() {
      if (progress.finished) return result();
      prepareRound();
      const allMatched = progress.matched.length === progress.cards.length;
      const work = shell(`第 ${progress.round + 1} / 3 轮 · 翻开两张相同的食材卡，已配对 ${progress.matched.length / 2} / ${progress.cards.length / 2}`);
      work.classList.add("ingredient-grid");
      progress.cards.forEach((name, index) => {
        const matched = progress.matched.includes(index);
        const open = matched || flipped.includes(index);
        const card = button(open ? name : "食", () => flip(index), "ingredient-card");
        card.dataset.card = index;
        card.classList.toggle("is-open", open);
        card.classList.toggle("is-matched", matched);
        card.setAttribute("aria-label", `第 ${index + 1} 张${open ? "：" + name + (matched ? "，已配对" : "") : "食材卡，未翻开"}`);
        card.disabled = matched || busy;
        work.append(card);
      });
      if (allMatched) {
        const actions = container.querySelector(".chapter2-actions");
        actions.append(button(progress.round === rounds.length - 1 ? "收齐七味食材" : "翻开下一组食材", () => {
          progress.round += 1;
          if (progress.round === rounds.length) progress.finished = true;
          else { progress.cards = []; progress.matched = []; }
          flipped = [];
          feedback = "";
          changed();
          renderMatch();
        }));
      }
    }
    function flip(index) {
      if (busy || flipped.includes(index) || progress.matched.includes(index)) return;
      flipped.push(index);
      feedback = "再翻一张，找找同一种食材。";
      if (flipped.length === 2) {
        const [a, b] = flipped;
        if (progress.cards[a] === progress.cards[b]) {
          progress.matched.push(a, b);
          feedback = options.data.ingredients[progress.cards[a]];
          flipped = [];
          changed();
        } else {
          progress.misses += 1;
          feedback = "不是同一种。记住位置，再找找看。";
          busy = true;
          changed();
          timer = setTimeout(() => {
            if (destroyed) return;
            busy = false;
            flipped = [];
            renderMatch();
          }, 800);
        }
      }
      renderMatch();
    }

    function renderRubbing() {
      if (progress.finished) return result();
      const instructions = ["把薄纸压在蒸笼盖的刻痕上。", "按住纸面来回涂铅，让刻痕慢慢显现；也可点按「轻涂一笔」。", "字迹显出来了。揭开薄纸，读读外公留下的话。"];
      const work = shell(`${cfg.stage_names[progress.stage]} · ${instructions[progress.stage]}`);
      work.innerHTML = '<canvas class="rubbing-canvas" aria-label="蒸笼盖上的刻痕拓印"></canvas>';
      const canvas = work.querySelector("canvas");
      const ctx = canvas.getContext("2d");
      const inscription = cfg.result_lines["惊艳"].match(/「([^」]+)」/)?.[1] || cfg.result_lines["惊艳"];
      const width = Math.max(240, Math.round(work.getBoundingClientRect().width));
      const fontSize = width < 400 ? 18 : 24;
      const font = `${fontSize}px "KaiTi", "STKaiti", serif`;
      ctx.font = font;
      const lines = [];
      let line = "";
      for (const char of inscription) {
        if (ctx.measureText(line + char).width > width - 48 && line) {
          lines.push(line);
          line = char;
        } else line += char;
      }
      if (line) lines.push(line);
      const lineHeight = fontSize * 1.7;
      const height = Math.max(240, Math.ceil(lines.length * lineHeight + 64));
      const scale = window.devicePixelRatio || 1;
      canvas.width = Math.round(width * scale);
      canvas.height = Math.round(height * scale);
      canvas.style.aspectRatio = `${width} / ${height}`;
      canvas.dataset.inscription = inscription;
      canvas.dataset.fontSize = fontSize;
      ctx.scale(scale, scale);
      const status = container.querySelector(".chapter2-feedback");
      function draw() {
        ctx.fillStyle = "#eadfc5";
        ctx.fillRect(0, 0, width, height);
        ctx.strokeStyle = "#bfa065";
        ctx.lineWidth = 2;
        ctx.strokeRect(10, 10, width - 20, height - 20);
        ctx.textAlign = "center";
        ctx.font = font;
        ctx.fillStyle = "#261e16";
        if (progress.stage === 0) {
          ctx.fillText("蒸笼盖 · 外公的刻痕", width / 2, height / 2);
        } else {
          ctx.save();
          ctx.beginPath();
          for (const cell of progress.rubbed) ctx.rect((cell % 5) * width / 5, Math.floor(cell / 5) * height / 3, width / 5, height / 3);
          ctx.clip();
          lines.forEach((text, i) => ctx.fillText(text, width / 2, (height - lines.length * lineHeight) / 2 + (i + .8) * lineHeight));
          ctx.restore();
          status.textContent = progress.rubbed.length === 15 ? "字迹清楚了，揭开纸看看。" : `刻痕渐显 · ${progress.rubbed.length} / 15`;
        }
      }
      const actions = container.querySelector(".chapter2-actions");
      if (progress.stage === 0) {
        actions.append(button("压好薄纸", () => { progress.stage = 1; changed(); renderRubbing(); }));
      } else if (progress.stage === 1) {
        const next = button("铅印好了，准备揭纸", () => { progress.stage = 2; changed(); renderRubbing(); });
        next.disabled = progress.rubbed.length < 15;
        function rub(cell) {
          if (destroyed || !Number.isInteger(cell) || progress.rubbed.includes(cell)) return;
          progress.rubbed.push(cell);
          changed();
          draw();
          next.disabled = progress.rubbed.length < 15;
        }
        actions.append(button("轻涂一笔", () => rub(Array.from({ length: 15 }, (_, i) => i).find((i) => !progress.rubbed.includes(i))), "btn btn-ghost"), next);
        const rubPointer = (event) => {
          const rect = canvas.getBoundingClientRect();
          const x = Math.min(4, Math.max(0, Math.floor((event.clientX - rect.left) / rect.width * 5)));
          const y = Math.min(2, Math.max(0, Math.floor((event.clientY - rect.top) / rect.height * 3)));
          rub(y * 5 + x);
        };
        canvas.addEventListener("pointerdown", (event) => { canvas.setPointerCapture(event.pointerId); rubPointer(event); });
        canvas.addEventListener("pointermove", (event) => { if (canvas.hasPointerCapture(event.pointerId)) rubPointer(event); });
        canvas.addEventListener("pointerup", (event) => { if (canvas.hasPointerCapture(event.pointerId)) canvas.releasePointerCapture(event.pointerId); });
      } else {
        actions.append(button("揭纸，读外公的字", () => { progress.finished = true; changed(); result(); }));
      }
      draw();
    }
    if (matching) renderMatch();
    else renderRubbing();
    return () => { destroyed = true; clearTimeout(timer); };
  }

  window.SLXChapter2Games = Object.freeze({ mount });
})();
