(function () {
  var T = window.T || function (s) { return s; };
  var KEY = "relowisa-rex", MAX_KEEP = 40;
  var open = false, started = false, busy = false;
  var chat = [], history = [], state = {};
  var el = function (tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };

  function save() {
    try { sessionStorage.setItem(KEY, JSON.stringify({ chat: chat.slice(-MAX_KEEP), history: history.slice(-24), state: state, open: open, wide: panel.classList.contains("as-wide") })); } catch (e) {}
  }
  function load() {
    try { var d = JSON.parse(sessionStorage.getItem(KEY) || "null"); if (d && d.chat) { chat = d.chat; history = d.history || []; state = d.state || {}; return d; } } catch (e) {}
    return null;
  }

  var fab = el("button", "as-fab"); fab.type = "button"; fab.setAttribute("aria-label", T("Rex, help chatbot")); fab.title = T("Rex, help chatbot");
  fab.innerHTML = '<svg viewBox="0 0 24 24" width="28" height="28" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="4" y="8" width="16" height="12" rx="3.5"/><path d="M12 8V5"/><circle cx="12" cy="4" r="1.2"/><circle cx="9" cy="13.5" r="1.3" fill="currentColor"/><circle cx="15" cy="13.5" r="1.3" fill="currentColor"/><path d="M9.5 17h5M2 13v3M22 13v3"/></svg>';
  var panel = el("section", "as-panel"); panel.hidden = true; panel.setAttribute("role", "dialog"); panel.setAttribute("aria-label", T("Rex, help chatbot"));
  var head = el("div", "as-head");
  var who = el("div", "as-who"); who.appendChild(el("strong", "", "Rex")); var sub = el("span", "as-sub", T("Questions about the system")); who.appendChild(sub);
  head.appendChild(who);
  var wide = el("button", "as-icon", "⤢"); wide.type = "button"; wide.title = T("Expand"); wide.setAttribute("aria-label", T("Expand"));
  var fresh = el("button", "as-icon", "↺"); fresh.type = "button"; fresh.title = T("New conversation"); fresh.setAttribute("aria-label", T("New conversation"));
  var close = el("button", "as-icon", "×"); close.type = "button"; close.title = T("Close"); close.setAttribute("aria-label", T("Close"));
  head.appendChild(wide); head.appendChild(fresh); head.appendChild(close);
  var log = el("div", "as-log"); log.setAttribute("aria-live", "polite");
  var form = el("form", "as-form");
  var input = el("textarea"); input.rows = 1; input.maxLength = 1500; input.placeholder = T("Ask Rex…"); input.setAttribute("aria-label", T("Ask Rex…"));
  var send = el("button", "as-send", T("Send")); send.type = "submit";
  form.appendChild(input); form.appendChild(send);
  panel.appendChild(head); panel.appendChild(log); panel.appendChild(form);
  document.body.appendChild(fab); document.body.appendChild(panel);

  function scroll() { log.scrollTop = log.scrollHeight; }
  function grow() { input.style.height = "auto"; input.style.height = Math.min(input.scrollHeight, 120) + "px"; }

  function inline(parent, text) {
    var re = /(\*\*[^*]+\*\*|`[^`]+`|(?:^|[\s(])\/[a-z][a-z0-9\-\/]*(?:\?[^\s)]*)?)/g, last = 0, m;
    while ((m = re.exec(text))) {
      var tok = m[0];
      if (m.index > last) parent.appendChild(document.createTextNode(text.slice(last, m.index)));
      if (tok.charAt(0) === "*") { parent.appendChild(el("strong", "", tok.slice(2, -2))); }
      else if (tok.charAt(0) === "`") { parent.appendChild(el("code", "", tok.slice(1, -1))); }
      else {
        var lead = /^[\s(]/.test(tok) ? tok.charAt(0) : "", url = tok.slice(lead.length);
        if (lead) parent.appendChild(document.createTextNode(lead));
        var a = el("a", "as-inline", url.split("?")[0]); a.href = url; parent.appendChild(a);
      }
      last = m.index + tok.length;
    }
    if (last < text.length) parent.appendChild(document.createTextNode(text.slice(last)));
  }
  function md(text) {
    var box = el("div", "as-md"), lines = String(text || "").split("\n"), i = 0;
    while (i < lines.length) {
      var line = lines[i];
      if (!line.trim()) { i++; continue; }
      if (/^\s*[-*•]\s+/.test(line)) {
        var ul = el("ul");
        while (i < lines.length && /^\s*[-*•]\s+/.test(lines[i])) { var li = el("li"); inline(li, lines[i].replace(/^\s*[-*•]\s+/, "")); ul.appendChild(li); i++; }
        box.appendChild(ul);
      } else if (/^\s*\d+[.)]\s+/.test(line)) {
        var ol = el("ol");
        while (i < lines.length && /^\s*\d+[.)]\s+/.test(lines[i])) { var l2 = el("li"); inline(l2, lines[i].replace(/^\s*\d+[.)]\s+/, "")); ol.appendChild(l2); i++; }
        box.appendChild(ol);
      } else if (/^\s*\|.*\|\s*$/.test(line)) {
        var rows = [];
        while (i < lines.length && /^\s*\|.*\|\s*$/.test(lines[i])) { if (!/^\s*\|[\s:\-|]+\|\s*$/.test(lines[i])) rows.push(lines[i].trim().replace(/^\||\|$/g, "").split("|")); i++; }
        var tb = el("table", "as-table");
        rows.forEach(function (r, k) { var tr = el("tr"); r.forEach(function (c) { var td = el(k === 0 ? "th" : "td"); inline(td, c.trim()); tr.appendChild(td); }); tb.appendChild(tr); });
        box.appendChild(tb);
      } else {
        var p = el("p"), buf = [];
        while (i < lines.length && lines[i].trim() && !/^\s*([-*•]\s+|\d+[.)]\s+|\|)/.test(lines[i])) { buf.push(lines[i]); i++; }
        inline(p, buf.join(" ")); box.appendChild(p);
      }
    }
    return box;
  }

  function bubbleMe(text) { var b = el("div", "as-msg as-me"); b.textContent = text; log.appendChild(b); scroll(); }
  function chips(list, cls) {
    var box = el("div", "as-chips " + (cls || ""));
    list.forEach(function (s) { var c = el("button", "as-chip", s); c.type = "button"; c.addEventListener("click", function () { ask(s); }); box.appendChild(c); });
    log.appendChild(box); scroll(); return box;
  }
  function note(text) { var n = el("div", "as-note", text); log.appendChild(n); return n; }
  function body(b, d) {
    if (d.title) b.insertBefore(el("strong", "as-title", d.title), b.firstChild);
    if (d.steps && d.steps.length) { var ol = el("ol"); d.steps.forEach(function (s) { ol.appendChild(el("li", "", s)); }); b.appendChild(ol); }
    if (d.facts && d.facts.length) {
      var dl = el("dl", "as-facts");
      d.facts.forEach(function (f) { dl.appendChild(el("dt", "", String(f[0]))); dl.appendChild(el("dd", "", String(f[1]))); });
      b.appendChild(dl);
    }
    if (d.links && d.links.length) {
      var row = el("div", "as-links");
      d.links.forEach(function (l) { var a = el("a", "as-link", T("Open") + " " + l.label); a.href = l.url; row.appendChild(a); });
      b.appendChild(row);
    }
    var foot = el("div", "as-foot");
    var text = d.text || d.title || "";
    if (text) {
      var cp = el("button", "as-copy", T("Copy answer")); cp.type = "button";
      cp.addEventListener("click", function () {
        var done = function () { cp.textContent = T("Copied"); setTimeout(function () { cp.textContent = T("Copy answer"); }, 1500); };
        if (navigator.clipboard) navigator.clipboard.writeText(text).then(done, function () {});
      });
      foot.appendChild(cp);
    }
    b.appendChild(foot);
  }
  function renderBot(d, container) {
    var b = container || el("div", "as-msg as-bot");
    if (!container) log.appendChild(b);
    if (d.text) { var old = b.querySelector(".as-md"); if (old) old.remove(); b.insertBefore(md(d.text), b.firstChild); }
    body(b, d);
    if (d.note) note(d.note);
    if (d.related && d.related.length) {
      var rel = el("div", "as-chips"); rel.appendChild(el("span", "as-label", T("Related topics")));
      d.related.forEach(function (r) { var c = el("button", "as-chip", r.title); c.type = "button"; c.addEventListener("click", function () { topic(r.id, r.title); }); rel.appendChild(c); });
      log.appendChild(rel);
    }
    if (d.suggestions && d.suggestions.length) chips(d.suggestions, "as-next");
    return b;
  }

  function remember(d) {
    chat.push({ r: "bot", d: d }); history.push({ role: "assistant", content: d.text || d.title || "" });
    if (d.state) state = d.state; save();
  }
  function ask(q) {
    q = (q || input.value).trim(); if (!q || busy) return;
    input.value = ""; grow();
    log.querySelectorAll(".as-next, .as-chips:not(.as-page)").forEach(function (x) { x.remove(); });
    bubbleMe(q); chat.push({ r: "me", t: q }); history.push({ role: "user", content: q }); save();
    var b = el("div", "as-msg as-bot as-live"); var typing = el("div", "as-typing"); typing.innerHTML = "<i></i><i></i><i></i>"; b.appendChild(typing);
    log.appendChild(b); scroll(); busy = true;
    fetch("/assistant", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ message: q, path: location.pathname }) })
      .then(function (r) { return r.json(); })
      .then(function (d) { b.classList.remove("as-live"); typing.remove(); renderBot(d, b); remember(d); })
      .catch(function () { b.remove(); note(T("Could not reach the assistant. Try again.")); })
      .then(function () { busy = false; scroll(); });
  }
  function topic(id, title) {
    bubbleMe(title); chat.push({ r: "me", t: title }); history.push({ role: "user", content: title });
    fetch("/assistant/topic?id=" + encodeURIComponent(id)).then(function (r) { return r.json(); }).then(function (d) { renderBot(d); remember(d); scroll(); })
      .catch(function () { note(T("Could not reach the assistant. Try again.")); });
  }

  function welcome() {
    fetch("/assistant/start?path=" + encodeURIComponent(location.pathname)).then(function (r) { return r.json(); }).then(function (d) {
      var b = el("div", "as-msg as-bot"); b.appendChild(md(d.text)); log.appendChild(b);
      if (d.page_id) { var box = chips([d.page], "as-page"); box.firstChild.addEventListener("click", function (e) { e.stopImmediatePropagation(); topic(d.page_id, d.page); }, true); }
      chips(d.suggestions || [], "as-next"); chat = []; history = []; state = {}; save();
    }).catch(function () { note(T("Could not reach the assistant. Try again.")); });
  }
  function restore() {
    log.innerHTML = "";
    chat.forEach(function (m) { if (m.r === "me") bubbleMe(m.t); else renderBot(m.d); });
    var last = log.querySelectorAll(".as-next"); last.forEach(function (x, i) { if (i < last.length - 1) x.remove(); });
    scroll();
  }
  function begin() {
    if (chat.length) restore(); else welcome();
  }
  function toggle(force) {
    open = force == null ? !open : force; panel.hidden = !open; fab.classList.toggle("as-on", open); save();
    if (open) { if (!started) { started = true; begin(); } setTimeout(function () { input.focus(); }, 50); }
  }
  function reset() { log.innerHTML = ""; chat = []; history = []; state = {}; welcome(); }

  fab.addEventListener("click", function () { toggle(); });
  close.addEventListener("click", function () { toggle(false); fab.focus(); });
  fresh.addEventListener("click", reset);
  wide.addEventListener("click", function () { var on = panel.classList.toggle("as-wide"); wide.title = T(on ? "Reduce" : "Expand"); wide.textContent = on ? "⤡" : "⤢"; save(); });
  form.addEventListener("submit", function (e) { e.preventDefault(); ask(); });
  input.addEventListener("input", grow);
  input.addEventListener("keydown", function (e) { if (e.key === "Enter" && !e.shiftKey && !e.isComposing) { e.preventDefault(); ask(); } });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape" && open) toggle(false); });

  var saved = load();
  if (saved && saved.wide) { panel.classList.add("as-wide"); wide.textContent = "⤡"; }
  if (saved && saved.open) toggle(true);
})();
