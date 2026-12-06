(function () {
  "use strict";
  var calm = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
  var locale = window.LOCALE || document.documentElement.lang || "en-GB";
  var ease = function (t) { return 1 - Math.pow(1 - t, 3); };

  var parts = new Intl.NumberFormat(locale).formatToParts(12345.6);
  var group = (parts.filter(function (p) { return p.type === "group"; })[0] || { value: "," }).value;
  var decimal = (parts.filter(function (p) { return p.type === "decimal"; })[0] || { value: "." }).value;
  function parse(text) {
    var t = text.trim();
    if (!/^[\d\s.,  ']+$/.test(t) || !/\d/.test(t)) return null;
    var d = t.indexOf(decimal) >= 0 ? t.length - t.lastIndexOf(decimal) - 1 : 0;
    var plain = t.split(group).join("").replace(/[\s  ']/g, "").replace(decimal, ".");
    var v = Number(plain);
    if (!isFinite(v)) return null;
    var fmt = function (x) { return x.toLocaleString(locale, { minimumFractionDigits: d, maximumFractionDigits: d }); };
    return fmt(v) === t ? { value: v, fmt: fmt } : null;
  }
  function countUp(node, delay) {
    if (calm || node.dataset.counted) return;
    var info = parse(node.textContent);
    node.dataset.counted = "1";
    if (!info || info.value === 0 || Math.abs(info.value) > 1e9) return;
    var final = node.textContent, start = null, dur = Math.min(1100, 450 + Math.log10(Math.abs(info.value) + 1) * 170);
    node.style.fontVariantNumeric = "tabular-nums";
    node.textContent = info.fmt(0);
    function frame(ts) {
      if (start === null) start = ts;
      var p = Math.min(1, (ts - start) / dur);
      node.textContent = p < 1 ? info.fmt(info.value * ease(p)) : final;
      if (p < 1) requestAnimationFrame(frame);
    }
    setTimeout(function () { requestAnimationFrame(frame); }, delay || 0);
  }
  window.RelowisaMotion = { countUp: countUp };

  function init(root) {
    var scope = root || document;
    var tiles = scope.querySelectorAll("main .kpi, main [data-count]");
    tiles.forEach(function (tile, i) {
      var target = tile.classList.contains("kpi") ? tile.querySelector(".value") : tile;
      if (tile.classList.contains("kpi")) tile.style.setProperty("--k", i % 8);
      if (target) countUp(target, 120 + (i % 8) * 55);
    });
    scope.querySelectorAll("table tbody").forEach(function (body) {
      var rows = body.rows; if (rows.length > 250) return;
      for (var i = 0; i < Math.min(rows.length, 18); i++) rows[i].style.setProperty("--r", i);
    });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", function () { init(); }); else init();
  document.addEventListener("relowisa:content", function (e) { init(e.detail && e.detail.root); });

  document.addEventListener("pointerdown", function (e) {
    if (calm || e.button) return;
    var btn = e.target.closest && e.target.closest(".btn:not([disabled])"); if (!btn) return;
    var box = btn.getBoundingClientRect(), r = document.createElement("span");
    r.className = "m-ripple"; r.style.left = (e.clientX - box.left) + "px"; r.style.top = (e.clientY - box.top) + "px";
    btn.appendChild(r); setTimeout(function () { r.remove(); }, 600);
  });

  var bar = document.createElement("div"); bar.id = "m-progress"; bar.setAttribute("aria-hidden", "true");
  document.body.appendChild(bar);
  var on = function () { bar.classList.add("on"); };
  document.addEventListener("submit", function (e) { if (!e.defaultPrevented) on(); });
  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest("a[href]");
    if (!a || e.defaultPrevented || e.metaKey || e.ctrlKey || e.shiftKey || a.target === "_blank" || a.hasAttribute("download")) return;
    var u = new URL(a.href, location.href);
    if (u.origin === location.origin && (u.pathname !== location.pathname || u.search !== location.search)) on();
  });
  window.addEventListener("pageshow", function () { bar.classList.remove("on"); });
})();
