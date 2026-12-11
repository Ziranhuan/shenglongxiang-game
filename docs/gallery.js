/* Gallery inherits the site's ink, parchment and gold. Links still open images without JS. */
(() => {
  "use strict";

  // Keep the recorded handwork still unless the visitor can see it.
  const motionSources = Array.from(document.querySelectorAll('[data-motion-srcset]'));
  const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
  const visiblePictures = new Set();
  function syncMotion() {
    motionSources.forEach(source => {
      const active = visiblePictures.has(source.parentElement) && !document.hidden && !reducedMotion.matches;
      if (active) source.setAttribute('srcset', source.dataset.motionSrcset);
      else source.removeAttribute('srcset');
    });
  }
  if ('IntersectionObserver' in window) {
    const observer = new IntersectionObserver(entries => {
      entries.forEach(entry => {
        if (entry.isIntersecting) visiblePictures.add(entry.target);
        else visiblePictures.delete(entry.target);
      });
      syncMotion();
    });
    motionSources.forEach(source => observer.observe(source.parentElement));
    reducedMotion.addEventListener('change', syncMotion);
    document.addEventListener('visibilitychange', syncMotion);
  }

  const links = Array.from(document.querySelectorAll("[data-gallery]"));
  const viewer = document.getElementById("gallery-viewer");
  if (!links.length || !viewer || typeof viewer.showModal !== "function") return;

  const image = document.getElementById("viewer-image");
  const title = document.getElementById("viewer-title");
  const caption = document.getElementById("viewer-caption");
  const position = document.getElementById("viewer-position");
  const original = document.getElementById("viewer-original");
  const previous = document.getElementById("viewer-prev");
  const next = document.getElementById("viewer-next");
  const media = image.parentElement;
  const loadStatus = document.getElementById("viewer-load-status");
  image.addEventListener("load", () => {
    media.setAttribute("aria-busy", "false");
    loadStatus.hidden = true;
  });
  image.addEventListener("error", () => {
    media.setAttribute("aria-busy", "false");
    loadStatus.hidden = false;
    loadStatus.textContent = "这张画面暂未载入。可以切换下一张，或打开原尺寸图重试。";
  });
  let current = 0;
  let opener = null;
  let scrollTop = 0;
  let touchStart = null;

  function display(index) {
    current = (index + links.length) % links.length;
    const link = links[current];
    const figure = link.closest("figure");
    const thumbnail = link.querySelector("img");
    title.textContent = figure.querySelector("h3").textContent;
    const source = link.dataset.source || "游戏画面";
    const detail = link.dataset.caption || "";
    caption.textContent = detail ? `${source} · ${detail}` : source;
    position.textContent = `${current + 1} / ${links.length}`;
    original.href = link.href;
    image.alt = thumbnail.alt;
    image.width = Number(thumbnail.getAttribute("width"));
    image.height = Number(thumbnail.getAttribute("height"));
    image.loading = "eager";
    media.setAttribute("aria-busy", "true");
    loadStatus.hidden = false;
    loadStatus.textContent = "正在载入游戏画面…";
    image.src = link.href;
    if (image.complete && image.naturalWidth > 0) {
      media.setAttribute("aria-busy", "false");
      loadStatus.hidden = true;
    }
  }

  links.forEach((link, index) => {
    link.addEventListener("click", (event) => {
      if (event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      opener = link;
      display(index);
      scrollTop = window.scrollY;
      viewer.showModal();
      document.body.classList.add("is-viewing-gallery");
    });
  });

  previous.addEventListener("click", () => display(current - 1));
  next.addEventListener("click", () => display(current + 1));

  viewer.addEventListener("keydown", (event) => {
    // Keep the underlying chapter's global shortcuts out of image browsing.
    event.stopPropagation();
    if (event.key === "Tab") {
      const controls = Array.from(viewer.querySelectorAll("button, a[href]"));
      const first = controls[0];
      const last = controls[controls.length - 1];
      if (event.shiftKey && document.activeElement === first) {
        event.preventDefault();
        last.focus();
      } else if (!event.shiftKey && document.activeElement === last) {
        event.preventDefault();
        first.focus();
      }
      return;
    }
    if (event.key === "ArrowLeft" || event.key === "ArrowRight") {
      event.preventDefault();
      display(current + (event.key === "ArrowLeft" ? -1 : 1));
    }
  });

  viewer.addEventListener("click", (event) => {
    if (event.target === viewer) viewer.close();
  });

  image.addEventListener("touchstart", (event) => {
    touchStart = event.touches.length === 1 ? { x: event.touches[0].clientX, y: event.touches[0].clientY } : null;
  }, { passive: true });
  image.addEventListener("touchend", (event) => {
    if (!touchStart || !event.changedTouches.length) return;
    const dx = event.changedTouches[0].clientX - touchStart.x;
    const dy = event.changedTouches[0].clientY - touchStart.y;
    if (Math.abs(dx) > 60 && Math.abs(dx) > Math.abs(dy) * 1.5) display(current + (dx < 0 ? 1 : -1));
    touchStart = null;
  }, { passive: true });
  image.addEventListener("touchcancel", () => { touchStart = null; }, { passive: true });

  viewer.addEventListener("close", () => {
    document.body.classList.remove("is-viewing-gallery");
    window.scrollTo({ top: scrollTop, behavior: "instant" });
    opener?.focus({ preventScroll: true });
    touchStart = null;
  });
})();
