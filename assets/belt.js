/* =========================================================================
   首屏扫描传送带：项目卡片从右往左移动，经过中线时溶解成橙色像素，
   左侧露出对应的「需求与验收」文本；计数器显示正在穿过的卡片的关键结果。
   纯原生 JS + 2D canvas，无依赖。
   ========================================================================= */
(function () {
  "use strict";
  var belt = document.getElementById("belt");
  if (!belt) return;

  var cards = Array.prototype.slice.call(belt.querySelectorAll(".card"));
  var codes = Array.prototype.slice.call(belt.querySelectorAll(".code"));
  var canvas = document.getElementById("fx");
  var ctx = canvas.getContext("2d");
  var badgeLabel = document.getElementById("badgeLabel");
  var badgeNum = document.getElementById("badgeNum");
  var badgeSub = document.getElementById("badgeSub");
  var N = cards.length;
  var TOP = 70;                       // 卡片在传送带内的上边距（与 CSS 一致）
  var PALETTE = ["#FF4A12", "#FF5A1F", "#FF6B2C", "#FF8A3D", "#FFB06A", "#FFD9B5", "#FFF3E6"];
  var reduce = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* 87 家医院的点阵，前 3 家是首发试点 */
  var dotsBox = document.getElementById("hospitalDots");
  if (dotsBox) {
    var html = "";
    for (var k = 0; k < 87; k++) html += '<i' + (k < 3 ? ' class="seed"' : "") + "></i>";
    dotsBox.innerHTML = html;
  }

  var data = cards.map(function (c) {
    return {
      label: c.getAttribute("data-label"), sub: c.getAttribute("data-sub"),
      from: +c.getAttribute("data-from"), to: +c.getAttribute("data-to"), unit: c.getAttribute("data-unit")
    };
  });

  /* ---------- 几何 ---------- */
  var W, H, cw, ch, gap, span, period, Lx, radius, dpr;
  var probe = document.createElement("div");
  probe.style.cssText = "position:absolute;visibility:hidden;width:var(--gap);height:1.6vw;";
  belt.appendChild(probe);

  function measure() {
    var oldW = W;
    W = belt.clientWidth; H = belt.clientHeight;
    cw = cards[0].offsetWidth; ch = cards[0].offsetHeight;
    gap = probe.offsetWidth; radius = probe.offsetHeight;
    span = cw + gap; period = span * N; Lx = W / 2;
    dpr = Math.min(2, window.devicePixelRatio || 1);
    canvas.width = Math.round(W * dpr); canvas.height = Math.round(H * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    if (oldW && off != null) off *= W / oldW;
  }

  /* ---------- 运动状态 ---------- */
  var off = null, vel = 0, hover = 0, hovering = false, dragging = false;
  var lastX = 0, lastT = 0, dragV = 0;
  var crossing = -1, shown = 0;
  var sparks = [];

  function autoSpeed() { return reduce ? 0 : -0.075 * window.innerWidth; }
  function mod(a, n) { return ((a % n) + n) % n; }
  function clamp(v, a, b) { return v < a ? a : v > b ? b : v; }

  function hash(a, b, c) {
    var h = (Math.imul(a, 374761393) + Math.imul(b, 668265263) + Math.imul(c, 2147483647)) | 0;
    h = Math.imul(h ^ (h >>> 13), 1274126177);
    return ((h ^ (h >>> 16)) >>> 0) / 4294967296;
  }

  /* ---------- 交互：悬停减速、拖动带惯性、横向滚轮 ---------- */
  belt.addEventListener("pointerenter", function (e) { if (e.pointerType === "mouse") hovering = true; });
  belt.addEventListener("pointerleave", function () { hovering = false; });
  belt.addEventListener("pointerdown", function (e) {
    dragging = true; dragV = 0; lastX = e.clientX; lastT = performance.now();
    belt.classList.add("dragging");
    try { belt.setPointerCapture(e.pointerId); } catch (err) {}
  });
  belt.addEventListener("pointermove", function (e) {
    if (!dragging) return;
    var now = performance.now(), dx = e.clientX - lastX, dt = Math.max(8, now - lastT);
    off += dx;
    dragV = dx / dt * 1000 * 0.8 + dragV * 0.2;
    lastX = e.clientX; lastT = now;
  });
  function release() {
    if (!dragging) return;
    dragging = false; vel = dragV; belt.classList.remove("dragging");
  }
  belt.addEventListener("pointerup", release);
  belt.addEventListener("pointercancel", release);
  belt.addEventListener("wheel", function (e) {
    if (Math.abs(e.deltaX) > Math.abs(e.deltaY)) { vel += -e.deltaX * 6; e.preventDefault(); }
  }, { passive: false });

  /* ---------- 计数器 ---------- */
  function fmt(v, unit) { return Math.round(v) + (unit === "%" ? "%" : " " + unit); }
  function setCrossing(i, progress) {
    var d = data[i], target = d.from + (d.to - d.from) * progress;
    if (i !== crossing) {
      crossing = i; shown = target;
      badgeLabel.textContent = d.label; badgeSub.textContent = d.sub;
    }
    return target;
  }

  /* ---------- 粒子溶解 ---------- */
  var buckets = PALETTE.map(function () { return []; });

  function drawFx(t, dt) {
    ctx.clearRect(0, 0, W, H);
    var R = 0.3 * cw, cols = Math.floor(cw / 3), rows = Math.ceil(ch / 3);
    var tick = Math.floor(t * 9) + 97;
    for (var b = 0; b < buckets.length; b++) buckets[b].length = 0;

    for (var i = 0; i < N; i++) {
      var x = cardX(i), cut = clamp(Lx - x, 0, cw);
      if (cut <= 0 || x + cw <= Lx) continue;

      /* 1. 光晕 */
      var hw = Math.min(150, x + cw - Lx);
      if (hw > 0) {
        var g = ctx.createLinearGradient(Lx, 0, Lx + 150, 0);
        g.addColorStop(0, "rgba(255,96,40,.42)"); g.addColorStop(1, "rgba(255,96,40,0)");
        ctx.fillStyle = g; ctx.fillRect(Lx, TOP, hw, ch);
      }

      /* 2. 附着在卡片表面的抖动像素 */
      var g0 = Math.max(0, Math.floor(cut / 3)), g1 = Math.min(cols, Math.ceil((cut + R) / 3));
      for (var gx = g0; gx <= g1; gx++) {
        var sx = x + gx * 3, d = sx - Lx;
        if (d < 0 || d > R) continue;
        var p = Math.pow(1 - d / R, 1.7);
        for (var row = -5; row < rows + 5; row++) {
          var inside = row >= 0 && row < rows;
          var th = inside ? p * 0.92 : p * 0.16 * (1 - (row < 0 ? -row : row - rows + 1) / 6);
          if (hash(gx, row, i) >= th) continue;
          if (!reduce && hash(gx, row, tick) < 0.22) continue;
          var h2 = hash(row, gx, i + 31);
          var idx = d < 10 ? 4 + Math.floor(h2 * 3) : Math.floor(h2 * h2 * 7);
          var sz = 1.1 + h2 * 1.7;
          var jx = reduce ? 0 : (hash(gx, row, i + 7) - 0.5) * 1.6;
          var jy = reduce ? 0 : (hash(row, gx, i + 13) - 0.5) * 1.6;
          buckets[idx].push(sx + jx, TOP + row * 3 + jy, sz);
        }
      }

      /* 3. 新的火星 */
      if (!reduce) {
        for (var s = 0; s < 3; s++) {
          if (Math.random() > 0.7 || sparks.length > 400) continue;
          sparks.push({
            x: Lx + Math.random() * 30, y: TOP - 10 + Math.random() * (ch + 20),
            vx: -30 + Math.random() * 70 + vel * 0.6, vy: (Math.random() * 2 - 1) * 25,
            s: 0.8 + Math.random() * 1.8, life: 0.3 + Math.random() * 0.8,
            c: PALETTE[Math.floor(Math.random() * PALETTE.length)]
          });
        }
      }
    }

    for (var bi = 0; bi < buckets.length; bi++) {
      var arr = buckets[bi]; if (!arr.length) continue;
      ctx.fillStyle = PALETTE[bi];
      for (var q = 0; q < arr.length; q += 3) ctx.fillRect(arr[q], arr[q + 1], arr[q + 2], arr[q + 2]);
    }

    for (var k = sparks.length - 1; k >= 0; k--) {
      var sp = sparks[k];
      sp.life -= dt;
      if (sp.life <= 0) { sparks.splice(k, 1); continue; }
      sp.x += sp.vx * dt; sp.y += sp.vy * dt;
      ctx.globalAlpha = Math.min(1, sp.life * 2.2);
      ctx.fillStyle = sp.c; ctx.fillRect(sp.x, sp.y, sp.s, sp.s);
    }
    ctx.globalAlpha = 1;
  }

  function cardX(i) { return mod(off + i * span + span, period) - span; }

  /* ---------- 每帧 ---------- */
  var running = false, prevT = 0;
  function frame(now) {
    if (!running) return;
    var t = now / 1000, dt = Math.min(0.05, prevT ? t - prevT : 0.016);
    prevT = t;

    hover += ((hovering ? 1 : 0) - hover) * Math.min(1, 4 * dt);
    if (!dragging) {
      var target = autoSpeed() * (1 - 0.65 * hover);
      vel += (target - vel) * (1 - Math.exp(-2.2 * dt));
      off += vel * dt;
    }

    var cross = -1, crossP = 0;
    for (var i = 0; i < N; i++) {
      var x = cardX(i), cut = clamp(Lx - x, 0, cw);
      var card = cards[i].style, code = codes[i].style;
      var tf = "translate3d(" + x.toFixed(2) + "px,0,0)";
      card.transform = tf; code.transform = tf;

      if (cut >= cw) {
        card.visibility = "hidden";
      } else {
        card.visibility = "";
        if (cut > 0) {
          card.clipPath = "inset(0 0 0 " + cut.toFixed(1) + "px round 0 " + radius + "px " + radius + "px 0)";
          var m = "linear-gradient(90deg, transparent " + cut.toFixed(1) + "px, #000 " + (cut + 26).toFixed(1) + "px)";
          card.webkitMaskImage = m; card.maskImage = m;
        } else {
          card.clipPath = ""; card.webkitMaskImage = ""; card.maskImage = "";
        }
      }
      if (cut > 0) {
        code.visibility = "visible";
        code.clipPath = "inset(0 " + (cw - cut).toFixed(1) + "px 0 0)";
      } else {
        code.visibility = "hidden";
      }
      if (cut > 0 && cut < cw) { cross = i; crossP = cut / cw; }
    }

    if (cross >= 0) {
      var tgt = setCrossing(cross, crossP);
      shown += (tgt - shown) * Math.min(1, dt * 14);
      badgeNum.textContent = fmt(shown, data[cross].unit);
    }

    drawFx(t, dt);
    requestAnimationFrame(frame);
  }

  function start() { if (!running) { running = true; prevT = 0; requestAnimationFrame(frame); } }
  function stop() { running = false; }

  measure();
  off = Lx - 0.12 * cw;
  vel = autoSpeed();
  window.addEventListener("resize", function () { measure(); });

  /* 首屏不在视口时暂停，省电 */
  if ("IntersectionObserver" in window) {
    new IntersectionObserver(function (es) { es[0].isIntersecting ? start() : stop(); }).observe(belt);
  } else { start(); }
})();
