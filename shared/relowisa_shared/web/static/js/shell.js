(function () {
  "use strict";
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var tr = function (s) { return typeof window.T === "function" ? window.T(s) : s; };
  var store = {
    get: function (k) { try { return localStorage.getItem(k); } catch (e) { return null; } },
    set: function (k, v) { try { localStorage.setItem(k, v); } catch (e) {  } }
  };
  var root = document.documentElement, body = document.body;
  var narrow = function () { return window.matchMedia && matchMedia("(max-width: 960px)").matches; };

  var THEMES = ["light", "dark", "contrast"];
  var group = $("#theme-switch");
  var buttons = group ? $$("[data-theme-set]", group) : [];
  function applyTheme(theme, focus) {
    if (THEMES.indexOf(theme) < 0) theme = "light";
    root.setAttribute("data-theme", theme);
    buttons.forEach(function (b) {
      var on = b.getAttribute("data-theme-set") === theme;
      b.setAttribute("aria-checked", on ? "true" : "false");
      b.tabIndex = on ? 0 : -1;
      if (on && focus) b.focus();
    });
    document.dispatchEvent(new CustomEvent("relowisa:theme", { detail: theme }));
  }
  applyTheme(root.getAttribute("data-theme") || "light", false);
  buttons.forEach(function (b, i) {
    b.addEventListener("click", function () {
      var t = b.getAttribute("data-theme-set");
      store.set("relowisa-theme", t);
      applyTheme(t, false);
    });
    b.addEventListener("keydown", function (e) {
      var d = e.key === "ArrowRight" || e.key === "ArrowDown" ? 1 : (e.key === "ArrowLeft" || e.key === "ArrowUp" ? -1 : 0);
      if (!d) return;
      e.preventDefault();
      var t = buttons[(i + d + buttons.length) % buttons.length].getAttribute("data-theme-set");
      store.set("relowisa-theme", t);
      applyTheme(t, true);
    });
  });

  var closed = {};
  try { closed = JSON.parse(store.get("relowisa-tree") || "{}") || {}; } catch (e) { closed = {}; }
  $$(".nav-group").forEach(function (g) {
    var t = $(".nav-title", g);
    if (!t) return;
    var key = (t.textContent || "").trim();
    var hasActive = !!$(".nav-item.active", g);
    if (closed[key] && !hasActive) g.classList.add("closed");
    t.setAttribute("role", "button");
    t.setAttribute("tabindex", "0");
    t.setAttribute("aria-expanded", g.classList.contains("closed") ? "false" : "true");
    var flip = function () {
      var c = g.classList.toggle("closed");
      t.setAttribute("aria-expanded", c ? "false" : "true");
      if (c) closed[key] = 1; else delete closed[key];
      store.set("relowisa-tree", JSON.stringify(closed));
    };
    t.addEventListener("click", flip);
    t.addEventListener("keydown", function (e) { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); flip(); } });
  });

  var toggles = $$("#nav-toggle, #nav-menu");
  function sync() {
    var rail = body.classList.contains("nav-collapsed") && !narrow();
    $$(".nav-item").forEach(function (a) {
      var l = $(".nav-label", a);
      if (rail && l) a.setAttribute("title", (l.textContent || "").trim()); else a.removeAttribute("title");
    });
    var open = narrow() ? body.classList.contains("nav-open") : !rail;
    toggles.forEach(function (b) { b.setAttribute("aria-expanded", open ? "true" : "false"); });
  }
  if (store.get("relowisa-nav") === "0") body.classList.add("nav-collapsed");
  toggles.forEach(function (b) {
    b.addEventListener("click", function (e) {
      e.stopPropagation();
      if (narrow()) body.classList.toggle("nav-open");
      else { var c = body.classList.toggle("nav-collapsed"); store.set("relowisa-nav", c ? "0" : "1"); }
      sync();
    });
  });
  document.addEventListener("click", function (e) {
    if (!body.classList.contains("nav-open")) return;
    if (!e.target.closest(".sidenav") || e.target.closest(".nav-item")) { body.classList.remove("nav-open"); sync(); }
  });
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape" && body.classList.contains("nav-open")) { body.classList.remove("nav-open"); sync(); var m = $("#nav-menu"); if (m && m.offsetParent) m.focus(); }
  });
  window.addEventListener("resize", function () { if (!narrow()) body.classList.remove("nav-open"); sync(); });
  sync();

  function dupTitle() {
    var tt = $("#top-title"), h1 = $("main .page-header h1");
    if (tt && h1 && (h1.textContent || "").trim() === (tt.textContent || "").trim()) h1.classList.add("h1-dup");
  }
  dupTitle();
  document.addEventListener("relowisa:content", dupTitle);
  void tr;
})();
