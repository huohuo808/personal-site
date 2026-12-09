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

  /* 图示：热力网格、点阵、分时柱状图（数据写在 data-* 属性里，这里只负责画） */
  function initViz() {
    function rnd(i) { var x = Math.sin(i * 12.9898 + 78.233) * 43758.5453; return x - Math.floor(x); }
    $$("[data-heat]").forEach(function (box, n) {
      var p = box.getAttribute("data-heat").split("x"), cols = +p[0], rows = +p[1], html = "";
      var blobs = [[0.62, 0.42, 0.22, 1], [0.22, 0.7, 0.16, 0.55], [0.85, 0.15, 0.12, 0.45], [0.38, 0.2, 0.1, 0.35]];
      box.style.gridTemplateColumns = "repeat(" + cols + ", 1fr)";
      box.style.gridTemplateRows = "repeat(" + rows + ", 1fr)";
      for (var r = 0; r < rows; r++) for (var c = 0; c < cols; c++) {
        var x = (c + 0.5) / cols, y = (r + 0.5) / rows, v = 0.04 + rnd(r * 31 + c * 7 + n * 101) * 0.1;
        blobs.forEach(function (b) { var d = ((x - b[0]) * (x - b[0]) + (y - b[1]) * (y - b[1])) / (b[2] * b[2]); v += b[3] * Math.exp(-d); });
        v = Math.min(0.92, v);
        var gap = box.classList.contains("mini-heat") && Math.abs(x - 0.62) < 0.1 && Math.abs(y - 0.42) < 0.25;
        html += '<i style="--a:' + v.toFixed(2) + '"' + (gap ? ' class="gap"' : "") + "></i>";
      }
      box.innerHTML = html;
    });
    $$("[data-dots]").forEach(function (box) {
      var total = +box.getAttribute("data-dots"), seed = +box.getAttribute("data-seed") || 0, html = "";
      for (var k = 0; k < total; k++) {
        html += k < seed ? '<i class="seed"></i>' : '<i class="lit" style="transition-delay:' + (0.3 + k * 0.012).toFixed(3) + 's"></i>';
      }
      box.innerHTML = html;
    });
    $$("[data-hours]").forEach(function (box) {
      var hs = box.getAttribute("data-hours").split(","), vs = box.getAttribute("data-vals").split(",");
      var hot = box.getAttribute("data-hot").split(","), html = "";
      hs.forEach(function (h, i) {
        var on = hot.indexOf(h) >= 0;
        html += '<span class="h' + (on ? " hot" : "") + '"><i style="--v:' + vs[i] + '%;transition-delay:' + (i * 0.04).toFixed(2) + 's"></i><span>' + h + "</span></span>";
      });
      box.innerHTML = html;
      var tags = [["早咖 8–9 点", "8", "9"], ["午后 14–16 点", "14", "16"]];
      tags.forEach(function (t) {
        var a = hs.indexOf(t[1]), b = hs.indexOf(t[2]);
        if (a < 0 || b < 0) return;
        var el = document.createElement("span");
        el.className = "tag"; el.textContent = t[0];
        el.style.left = ((a + b + 1) / 2 / hs.length * 100) + "%";
        box.appendChild(el);
      });
    });
  }

  function boot() {
    initViz();
    initReveal(); initScroll(); initTheme(); initCopy(); initGlow(); initFilter();
    var y = $("#year"); if (y) y.textContent = new Date().getFullYear();
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", boot); else boot();
})();
