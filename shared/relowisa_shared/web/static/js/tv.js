(function () {
  "use strict";
  var EVERY = 10000, RENEW = 300000, LONGEST = 60000, IDLE = 6000, RELOGIN_GAP = 600000;
  var TIMING = ["data-every", "data-renew", "data-offline", "data-relogin", "data-idle"];
  var RELOGIN_KEY = "relowisa-tv-relogin";
  var timer = null, idleTimer = null, busy = false, failures = 0, lastFull = Date.now(), filtersOpen = false, lock = null;
  var slideTimer = null, slideIndex = 0, paused = false;
  var root = document.documentElement;
  var api = { reload: function () { window.location.reload(); }, check: function () { schedule(0); } };
  window.RelowisaTv = api;

  function panel() { return document.getElementById("tv"); }
  function timing() {
    var box = panel();
    function read(name, fallback) {
      var value = box ? Number(box.getAttribute("data-" + name)) : 0;
      return value > 0 ? value : fallback;
    }
    EVERY = read("every", 10000);
    RENEW = read("renew", 300000);
    LONGEST = read("offline", 60000);
    RELOGIN_GAP = read("relogin", 600000);
    IDLE = read("idle", 6000);
  }
  function setState(state) {
    var live = document.getElementById("tv-live");
    if (live) live.setAttribute("data-state", state);
  }
  function wait() { return failures ? Math.min(LONGEST, EVERY * Math.pow(2, failures - 1)) : EVERY; }
  function schedule(ms) { clearTimeout(timer); timer = setTimeout(tick, ms); }

  function sessionEnded(r) { return r.type === "opaqueredirect" || r.status === 401; }
  function request(url, asJson) {
    var headers = asJson ? { "Accept": "application/json", "X-Requested-With": "XMLHttpRequest" } : { "X-Relowisa-Partial": "1" };
    return window.fetch(url, { credentials: "same-origin", cache: "no-store", redirect: "manual", headers: headers })
      .then(function (r) {
        if (sessionEnded(r)) { var err = new Error("session"); err.session = true; throw err; }
        if (!r.ok) throw new Error("status " + r.status);
        return asJson ? r.json() : r.text();
      });
  }
  function signInAgain() {
    var last = 0;
    try { last = Number(window.sessionStorage.getItem(RELOGIN_KEY) || 0); } catch (e) { last = 0; }
    if (Date.now() - last < RELOGIN_GAP) return false;
    try { window.sessionStorage.setItem(RELOGIN_KEY, String(Date.now())); } catch (e) { return false; }
    api.reload();
    return true;
  }

  function slides() {
    var box = panel();
    return box ? Array.prototype.slice.call(box.querySelectorAll("[data-slide]")) : [];
  }
  function paintSlides() {
    var box = panel();
    slides().forEach(function (slide, k) {
      slide.hidden = k !== slideIndex;
      slide.classList.toggle("is-active", k === slideIndex);
    });
    if (!box) return;
    Array.prototype.slice.call(box.querySelectorAll("[data-dot]")).forEach(function (dot) {
      var on = Number(dot.getAttribute("data-dot")) === slideIndex;
      dot.classList.toggle("is-on", on);
      dot.setAttribute("aria-selected", on ? "true" : "false");
    });
  }
  function showSlide(i) {
    var list = slides();
    if (!list.length) return;
    slideIndex = ((i % list.length) + list.length) % list.length;
    paintSlides();
    clearTimeout(slideTimer);
    var current = list[slideIndex], seconds = Number(current.getAttribute("data-seconds")) || 20;
    var bar = current.querySelector(".slide-timer i");
    if (bar) {
      bar.style.animation = "none";
      void bar.offsetWidth;
      bar.style.animation = "";
      bar.style.animationDuration = seconds + "s";
    }
    if (list.length > 1 && !paused) slideTimer = setTimeout(function () { showSlide(slideIndex + 1); }, seconds * 1000);
  }
  function pause(on) {
    var button = document.getElementById("slide-pause");
    paused = on;
    root.classList.toggle("slides-paused", on);
    if (button) button.setAttribute("aria-pressed", on ? "true" : "false");
    showSlide(slideIndex);
  }

  function swap(html) {
    var doc = new DOMParser().parseFromString(html, "text/html"), fresh = doc.getElementById("tv"), box = panel();
    if (!fresh || !box) throw new Error("no panel in the answer");
    if ((fresh.getAttribute("data-shape") || "") !== (box.getAttribute("data-shape") || "")) { api.reload(); return; }
    Array.prototype.slice.call(fresh.querySelectorAll("[data-live]")).forEach(function (node) {
      var here = box.querySelector("[data-live='" + node.getAttribute("data-live") + "']");
      if (here) here.parentNode.replaceChild(document.adoptNode(node), here);
    });
    box.setAttribute("data-stamp", fresh.getAttribute("data-stamp") || "");
    TIMING.forEach(function (name) { if (fresh.hasAttribute(name)) box.setAttribute(name, fresh.getAttribute(name)); });
    timing();
    document.dispatchEvent(new CustomEvent("relowisa:content", { detail: { root: box, url: location.pathname + location.search } }));
  }
  function renew() {
    return request(location.pathname + location.search, false).then(function (html) {
      swap(html);
      lastFull = Date.now();
    });
  }
  function tick() {
    var box = panel();
    if (!box) return;
    if (busy || document.visibilityState === "hidden") { schedule(EVERY); return; }
    busy = true;
    request(box.getAttribute("data-stamp-url"), true)
      .then(function (data) {
        var stamp = (data && data.stamp) || "", age = Date.now() - lastFull;
        if ((stamp && stamp !== box.getAttribute("data-stamp")) || age >= (stamp ? RENEW : LONGEST)) return renew();
        return null;
      })
      .then(function () { failures = 0; setState("ok"); })
      .catch(function (err) {
        failures += 1;
        if (err && err.session && signInAgain()) return;
        setState("off");
      })
      .then(function () { busy = false; schedule(wait()); });
  }

  function clock() {
    var node = document.getElementById("tv-clock");
    if (!node) return;
    var options = { hour: "2-digit", minute: "2-digit", hour12: false }, zone = node.getAttribute("data-zone");
    if (zone) options.timeZone = zone;
    try { node.textContent = new Intl.DateTimeFormat(root.lang || undefined, options).format(new Date()); }
    catch (e) { delete options.timeZone; node.textContent = new Intl.DateTimeFormat(root.lang || undefined, options).format(new Date()); }
  }

  function filters() { return document.getElementById("tv-filters"); }
  function showFilters(open) {
    var form = filters(), button = document.getElementById("tv-filter-btn");
    filtersOpen = open;
    if (form) form.hidden = !open;
    if (button) button.setAttribute("aria-expanded", open ? "true" : "false");
    if (open) awake();
  }

  function nextTheme() {
    var buttons = Array.prototype.slice.call(document.querySelectorAll("#theme-switch [data-theme-set]"));
    if (!buttons.length) return;
    var now = root.getAttribute("data-theme"), i = buttons.map(function (b) { return b.getAttribute("data-theme-set"); }).indexOf(now);
    buttons[(i + 1) % buttons.length].click();
  }

  function fullScreen() {
    if (document.fullscreenElement) { if (document.exitFullscreen) document.exitFullscreen().catch(function () {}); return; }
    if (root.requestFullscreen) root.requestFullscreen().catch(function () {});
  }

  function awake() {
    root.classList.remove("tv-idle");
    clearTimeout(idleTimer);
    idleTimer = setTimeout(function () {
      var form = filters();
      if (filtersOpen || (form && form.contains(document.activeElement)) || document.querySelector(".xs-open")) { awake(); return; }
      root.classList.add("tv-idle");
    }, IDLE);
  }

  function keepScreenOn() {
    if (!navigator.wakeLock || document.visibilityState !== "visible" || lock) return;
    navigator.wakeLock.request("screen").then(function (l) {
      lock = l;
      l.addEventListener("release", function () { lock = null; });
    }).catch(function () { lock = null; });
  }

  document.addEventListener("click", function (e) {
    var target = e.target.closest ? e.target.closest("#tv-filter-btn, #tv-theme, #tv-full, #slide-prev, #slide-next, #slide-pause, [data-dot]") : null;
    if (!target) return;
    if (target.id === "tv-filter-btn") showFilters(!filtersOpen);
    else if (target.id === "tv-theme") nextTheme();
    else if (target.id === "slide-prev") showSlide(slideIndex - 1);
    else if (target.id === "slide-next") showSlide(slideIndex + 1);
    else if (target.id === "slide-pause") pause(!paused);
    else if (target.hasAttribute("data-dot")) showSlide(Number(target.getAttribute("data-dot")) || 0);
    else fullScreen();
  });
  document.addEventListener("keydown", function (e) {
    awake();
    if (e.key === "Escape" && filtersOpen && !document.querySelector(".xs-open")) showFilters(false);
    if (slides().length > 1 && !(e.target.closest && e.target.closest("input, select, textarea"))) {
      if (e.key === "ArrowRight") showSlide(slideIndex + 1);
      else if (e.key === "ArrowLeft") showSlide(slideIndex - 1);
    }
  });
  ["pointermove", "pointerdown", "touchstart", "wheel"].forEach(function (name) {
    document.addEventListener(name, awake, { passive: true });
  });
  document.addEventListener("fullscreenchange", function () { root.classList.toggle("tv-full", !!document.fullscreenElement); });
  document.addEventListener("visibilitychange", function () {
    if (document.visibilityState !== "visible") return;
    keepScreenOn();
    schedule(0);
  });
  window.addEventListener("online", function () { schedule(0); });
  document.addEventListener("relowisa:content", function (e) {
    var box = panel();
    if (!box || (e.detail && e.detail.root === box)) return;
    lastFull = Date.now();
    showFilters(filtersOpen);
  });

  if (!panel() || typeof window.fetch !== "function" || typeof window.DOMParser !== "function") return;
  timing();
  clock();
  setInterval(clock, 1000);
  keepScreenOn();
  awake();
  showSlide(0);
  schedule(EVERY);
})();
