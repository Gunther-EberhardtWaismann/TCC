(function () {
  "use strict";
  var api = {
    load: load,
    navigate: function (url) { window.location.href = url; }
  };
  window.RelowisaPartial = api;
  var shown = location.pathname + location.search;
  var pending = null;

  function root() { return document.querySelector("[data-partial]"); }
  function able() { return typeof window.fetch === "function" && typeof window.DOMParser === "function" && !!(window.history && history.pushState); }
  function samePage(u) { return u.origin === location.origin && u.pathname === location.pathname; }
  function busy(box, on) {
    var bar = document.getElementById("m-progress");
    if (bar) bar.classList.toggle("on", on);
    if (on) box.setAttribute("aria-busy", "true"); else box.removeAttribute("aria-busy");
  }

  function formUrl(form, submitter) {
    var u = new URL(form.getAttribute("action") || location.href, location.href), data = new FormData(form), q = new URLSearchParams();
    if (submitter && submitter.name && !submitter.disabled) data.append(submitter.name, submitter.value || "");
    data.forEach(function (v, k) { if (typeof v === "string") q.append(k, v); });
    u.search = q.toString();
    return u;
  }

  function focusOf(box) {
    var a = document.activeElement;
    if (!a || a === document.body || !box.contains(a)) return null;
    return a.id ? { id: a.id } : (a.getAttribute("data-f") ? { mark: a.getAttribute("data-f") } : null);
  }
  function refocus(box, was) {
    if (!was) return;
    var el = was.id ? document.getElementById(was.id)
      : Array.prototype.filter.call(box.querySelectorAll("[data-f]"), function (n) { return n.getAttribute("data-f") === was.mark; })[0];
    if (el && el.focus) { try { el.focus({ preventScroll: true }); } catch (e) { el.focus(); } }
  }
  function swap(box, fresh, doc, url, push) {
    var was = focusOf(box), x = window.scrollX || 0, y = window.scrollY || 0;
    box.classList.add("m-inplace");
    while (box.firstChild) box.removeChild(box.firstChild);
    while (fresh.firstChild) box.appendChild(document.adoptNode(fresh.firstChild));
    if (doc.title) document.title = doc.title;
    var u = new URL(url, location.href), now = u.pathname + u.search + u.hash;
    if (push && now !== location.pathname + location.search + location.hash) history.pushState({ partial: 1 }, "", now);
    else if (push) history.replaceState(history.state, "", now);
    shown = u.pathname + u.search;
    if ((window.scrollX || 0) !== x || (window.scrollY || 0) !== y) window.scrollTo(x, y);
    document.dispatchEvent(new CustomEvent("relowisa:content", { detail: { root: box, url: now } }));
    refocus(box, was);
  }

  function load(url, push) {
    var box = root();
    if (!box || !able()) { api.navigate(url); return Promise.resolve(); }
    if (pending) pending.abort();
    var ctl = typeof AbortController === "function" ? new AbortController() : { abort: function () {}, signal: undefined };
    pending = ctl;
    busy(box, true);
    var wanted = new URL(url, location.href), landed = wanted.href;
    return window.fetch(wanted.href, { credentials: "same-origin", headers: { "X-Relowisa-Partial": "1" }, signal: ctl.signal })
      .then(function (r) {
        var type = (r.headers && r.headers.get && r.headers.get("content-type")) || "";
        if (r.url) landed = r.url;
        if (!r.ok || type.indexOf("text/html") === -1 || new URL(landed, location.href).pathname !== wanted.pathname) throw new Error("not this page");
        return r.text();
      })
      .then(function (html) {
        if (pending !== ctl) return;
        var doc = new DOMParser().parseFromString(html, "text/html"), fresh = doc.querySelector("[data-partial]");
        if (!fresh) throw new Error("no indicator in the answer");
        busy(box, false);
        swap(box, fresh, doc, landed, push);
        pending = null;
      })
      .catch(function (err) {
        if (pending !== ctl || (err && err.name === "AbortError")) return;
        pending = null;
        api.navigate(wanted.href);
      });
  }

  document.addEventListener("submit", function (e) {
    var form = e.target, box = root(), submitter = e.submitter || null;
    if (e.defaultPrevented || !box || !able() || !form || !box.contains(form)) return;
    if ((form.getAttribute("method") || "get").toLowerCase() !== "get" || form.getAttribute("target") || form.hasAttribute("data-no-partial")) return;
    if (submitter && (submitter.hasAttribute("formaction") || submitter.hasAttribute("formmethod") || submitter.hasAttribute("formtarget"))) return;
    var u = formUrl(form, submitter);
    if (!samePage(u)) return;
    e.preventDefault();
    load(u.href, true);
  });
  document.addEventListener("click", function (e) {
    if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    var a = e.target.closest ? e.target.closest("a[href]") : null, box = root();
    if (!a || !box || !able() || !box.contains(a) || a.getAttribute("target") || a.hasAttribute("download") || a.hasAttribute("data-no-partial")) return;
    var u = new URL(a.getAttribute("href"), location.href);
    if (!samePage(u) || (u.hash && u.search === location.search)) return;
    e.preventDefault();
    load(u.href, true);
  });
  window.addEventListener("popstate", function () {
    var now = location.pathname + location.search;
    if (now === shown || !root()) return;
    load(location.href, false);
  });
})();
