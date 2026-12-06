/* =========================================================================
   交互：滚动入场、导航高亮、主题切换、复制邮箱、卡片光效。纯原生 JS，无依赖。
   内容全部写在 index.html 里（利于搜索引擎和微信分享预览），这里只负责交互。
   ========================================================================= */
(function () {
  "use strict";
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  /* 滚动入场 */
  function initReveal() {
    var els = $$(".reveal");
    if (!("IntersectionObserver" in window)) { els.forEach(function (el) { el.classList.add("in"); }); return; }
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { en.target.classList.add("in"); io.unobserve(en.target); }
      });
    }, { threshold: 0.08, rootMargin: "0px 0px -40px 0px" });
    els.forEach(function (el) { io.observe(el); });
  }

  /* 导航滚动态 + 当前区块高亮 + 回到顶部 */
  function initScroll() {
    var nav = $("#nav"), toTop = $("#toTop");
    var links = $$(".nav-links a").filter(function (a) { return /^#[\w-]+$/.test(a.getAttribute("href")); });
    var sections = links.map(function (a) { return $(a.getAttribute("href")); });
    var ticking = false;
    function update() {
      ticking = false;
      var y = window.scrollY || window.pageYOffset;
      if (nav) nav.classList.toggle("scrolled", y > 24);
      if (toTop) toTop.classList.toggle("show", y > 600);
      var current = -1;
      sections.forEach(function (s, i) { if (s && s.getBoundingClientRect().top < 140) current = i; });
      links.forEach(function (a, i) { a.classList.toggle("active", i === current); });
    }
    window.addEventListener("scroll", function () {
      if (!ticking) { ticking = true; requestAnimationFrame(update); }
    }, { passive: true });
    update();
    if (toTop) toTop.addEventListener("click", function () { window.scrollTo({ top: 0, behavior: "smooth" }); });
  }

  /* 主题切换：默认浅色，手动切换后记住选择 */
  function initTheme() {
    var root = document.documentElement;
    var meta = $('meta[name="theme-color"]');
    function sync() { if (meta) meta.content = root.getAttribute("data-theme") === "dark" ? "#0E0F12" : "#EEF0F2"; }
    sync();
    var btn = $("#themeToggle"); if (!btn) return;
    btn.addEventListener("click", function () {
      var dark = root.getAttribute("data-theme") !== "dark";
      if (dark) root.setAttribute("data-theme", "dark"); else root.removeAttribute("data-theme");
      try { localStorage.setItem("gy-theme", dark ? "dark" : "light"); } catch (e) {}
      sync();
    });
  }

  /* 复制邮箱 */
  function initCopy() {
    $$(".copy-btn").forEach(function (btn) {
      var label = btn.textContent;
      btn.addEventListener("click", function () {
        var text = btn.getAttribute("data-copy");
        function ok() {
          btn.textContent = "已复制 ✓"; btn.classList.add("done");
          setTimeout(function () { btn.textContent = label; btn.classList.remove("done"); }, 1800);
        }
        if (navigator.clipboard && window.isSecureContext) {
          navigator.clipboard.writeText(text).then(ok, function () { fallback(text) && ok(); });
        } else if (fallback(text)) { ok(); }
      });
    });
    function fallback(text) {
      var ta = document.createElement("textarea");
      ta.value = text; ta.setAttribute("readonly", ""); ta.style.position = "fixed"; ta.style.opacity = "0";
      document.body.appendChild(ta); ta.select();
      var done = false; try { done = document.execCommand("copy"); } catch (e) {}
      document.body.removeChild(ta);
      return done;
    }
  }

  /* 项目卡片鼠标跟随光效（仅桌面） */
  function initGlow() {
    if (!window.matchMedia || !matchMedia("(hover: hover)").matches) return;
    $$(".proj-card").forEach(function (card) {
      card.addEventListener("mousemove", function (e) {
        var r = card.getBoundingClientRect();
        card.style.setProperty("--mx", (e.clientX - r.left) + "px");
        card.style.setProperty("--my", (e.clientY - r.top) + "px");
      });
    });
  }

  /* 文章列表：按体裁筛选 */
  function initFilter() {
    var chips = $$(".chip");
    if (!chips.length) return;
    chips.forEach(function (chip) {
      chip.addEventListener("click", function () {
        var g = chip.getAttribute("data-genre");
        chips.forEach(function (c) { c.classList.toggle("active", c === chip); });
        $$(".stage").forEach(function (stage) {
          var shown = 0;
          $$(".post-item", stage).forEach(function (it) {
            var ok = !g || it.getAttribute("data-genre") === g;
            it.hidden = !ok; if (ok) shown++;
          });
          stage.hidden = shown === 0;
        });
      });
    });
  }

  function boot() {
    initReveal(); initScroll(); initTheme(); initCopy(); initGlow(); initFilter();
    var y = $("#year"); if (y) y.textContent = new Date().getFullYear();
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", boot); else boot();
})();
