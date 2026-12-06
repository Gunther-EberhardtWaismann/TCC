(function () {
  "use strict";
  var html = document.documentElement;
  var FORMATS = { "dd.mm.yyyy": ["dmy", "."], "dd/mm/yyyy": ["dmy", "/"], "yyyy-mm-dd": ["ymd", "-"], "mm/dd/yyyy": ["mdy", "/"] };
  var KEY = FORMATS[html.getAttribute("data-date-format")] ? html.getAttribute("data-date-format") : "dd.mm.yyyy";
  var ORDER = FORMATS[KEY][0], SEP = FORMATS[KEY][1];
  var LANG = html.getAttribute("lang") || "en-GB";
  var ISO = /^(\d{4})-(\d{2})-(\d{2})(?:[ T](\d{2}:\d{2}(?::\d{2}(?:\.\d+)?)?))?$/;
  var ISO_MONTH = /^(\d{4})-(\d{2})$/;
  var tr = function (s) { return typeof window.T === "function" ? window.T(s) : s; };
  var esc = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); };

  function pad(n) { return (n < 10 ? "0" : "") + n; }
  function exists(y, m, d) {
    return y >= 1000 && y <= 9999 && m >= 1 && m <= 12 && d >= 1 && d <= new Date(Date.UTC(y, m, 0)).getUTCDate();
  }
  function isoOf(y, m, d) { return exists(y, m, d) ? y + "-" + pad(m) + "-" + pad(d) : null; }
  function join(parts, noDay) {
    return ORDER.split("").filter(function (c) { return !(noDay && c === "d"); }).map(function (c) { return parts[c]; }).join(SEP);
  }
  function localIso(day) { return day.getFullYear() + "-" + pad(day.getMonth() + 1) + "-" + pad(day.getDate()); }
  function format(value) {
    if (value instanceof Date) return isNaN(value) ? "" : format(localIso(value));
    var text = value == null ? "" : String(value), t = text.trim(), m = ISO.exec(t);
    if (m && exists(+m[1], +m[2], +m[3])) return join({ y: m[1], m: m[2], d: m[3] }) + (m[4] ? " " + m[4] : "");
    m = ISO_MONTH.exec(t);
    if (m && +m[2] >= 1 && +m[2] <= 12) return join({ y: m[1], m: m[2] }, true);
    return text;
  }
  function year(text) { return text.length === 2 ? 2000 + Number(text) : text.length === 4 ? Number(text) : NaN; }
  function pieces(text, count) {
    var t = String(text == null ? "" : text).trim();
    if (/^\d+$/.test(t)) {
      var cuts = count === 3 ? { 8: ORDER === "ymd" ? [4, 6] : [2, 4], 6: [2, 4] } : { 6: ORDER === "ymd" ? [4] : [2], 4: [2] };
      var at = cuts[t.length];
      if (!at) return null;
      return count === 3 ? [t.slice(0, at[0]), t.slice(at[0], at[1]), t.slice(at[1])] : [t.slice(0, at[0]), t.slice(at[0])];
    }
    var parts = t.split(/\s*[.\/\-\s]\s*/);
    return parts.length === count && parts.every(function (p) { return /^\d{1,4}$/.test(p); }) ? parts : null;
  }
  function parse(text) {
    var p = pieces(text, 3);
    if (!p) return null;
    var order = p[0].length === 4 ? "ymd" : ORDER, v = {};
    order.split("").forEach(function (c, i) { v[c] = p[i]; });
    if (v.d.length > 2 || v.m.length > 2) return null;
    return isoOf(year(v.y), Number(v.m), Number(v.d));
  }
  function parseMonth(text) {
    var p = pieces(text, 2);
    if (!p) return null;
    var yearFirst = p[0].length === 4 || (p[1].length !== 4 && ORDER === "ymd");
    var y = year(yearFirst ? p[0] : p[1]), m = Number(yearFirst ? p[1] : p[0]);
    return y >= 1000 && y <= 9999 && m >= 1 && m <= 12 && (yearFirst ? p[1] : p[0]).length <= 2 ? y + "-" + pad(m) : null;
  }
  var group = { d: "(\\d{2})", m: "(\\d{2})", y: "(\\d{4})" }, sep = SEP.replace(/[.\/]/g, "\\$&");
  var SHOWN = new RegExp("^" + ORDER.split("").map(function (c) { return group[c]; }).join(sep) +
                         "(?:\\s+(\\d{2}:\\d{2}(?::\\d{2}(?:\\.\\d+)?)?))?$");
  var SHOWN_MONTH = new RegExp("^" + ORDER.replace("d", "").split("").map(function (c) { return group[c]; }).join(sep) + "$");
  function toIso(text) {
    var t = String(text == null ? "" : text).trim(), m = SHOWN.exec(t), v = {};
    if (m) {
      ORDER.split("").forEach(function (c, i) { v[c] = m[i + 1]; });
      return exists(+v.y, +v.m, +v.d) ? v.y + "-" + v.m + "-" + v.d + (m[4] ? " " + m[4] : "") : null;
    }
    m = SHOWN_MONTH.exec(t);
    if (!m) return null;
    ORDER.replace("d", "").split("").forEach(function (c, i) { v[c] = m[i + 1]; });
    return +v.m >= 1 && +v.m <= 12 ? v.y + "-" + v.m : null;
  }
  function today() { return localIso(new Date()); }

  function names(options, dates) {
    try {
      var f = new Intl.DateTimeFormat(LANG, options);
      return dates.map(function (d) { return f.format(d); });
    } catch (e) {
      return null;
    }
  }
  function capital(s) { s = String(s).replace(/\.$/, ""); return s.charAt(0).toUpperCase() + s.slice(1); }
  var WEEK = [0, 1, 2, 3, 4, 5, 6].map(function (i) { return new Date(2024, 0, 1 + i); });
  var YEAR = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11].map(function (i) { return new Date(2024, i, 1); });
  var DAYS = (names({ weekday: "short" }, WEEK) || ["Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"]).map(capital);
  var DAYS_LONG = names({ weekday: "long" }, WEEK) || DAYS;
  var MONTHS = (names({ month: "short" }, YEAR) || YEAR.map(function (d, i) { return pad(i + 1); })).map(capital);
  var MONTHS_LONG = names({ month: "long" }, YEAR) || MONTHS;
  function title(y, m) { return (names({ month: "long", year: "numeric" }, [new Date(y, m - 1, 1)]) || [MONTHS_LONG[m - 1] + " " + y]).map(capital)[0]; }
  var spoken = (function () {
    try {
      var f = new Intl.DateTimeFormat(LANG, { weekday: "long", day: "numeric", month: "long", year: "numeric" });
      return function (iso) { return f.format(new Date(+iso.slice(0, 4), +iso.slice(5, 7) - 1, +iso.slice(8, 10))); };
    } catch (e) {
      return format;
    }
  })();

  var PLACEHOLDER = html.getAttribute("data-date-placeholder") || join({ d: "DD", m: "MM", y: "YYYY" });
  var MONTH_PLACEHOLDER = (function () {
    var p = PLACEHOLDER.split(SEP), v = {};
    ORDER.split("").forEach(function (c, i) { v[c] = p[i] || ""; });
    return join(v, true);
  })();

  var VALUE = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, "value");
  var raw = function (input) { return VALUE.get.call(input); };
  var put = function (input, value) { VALUE.set.call(input, value); };
  var ICON = function (name) { return '<svg class="icon" aria-hidden="true" focusable="false"><use href="#i-' + name + '"></use></svg>'; };
  var opened = null, count = 0;

  function el(tag, cls) { var e = document.createElement(tag); if (cls) e.className = cls; return e; }
  function fire(input) {
    input.dispatchEvent(new Event("input", { bubbles: true }));
    input.dispatchEvent(new Event("change", { bubbles: true }));
  }
  function invalid(f, on) {
    if (on) {
      f.shown.setAttribute("aria-invalid", "true");
      f.shown.setCustomValidity(tr("Invalid date: write it as {a}").replace("{a}", f.shown.placeholder));
    } else {
      f.shown.removeAttribute("aria-invalid");
      f.shown.setCustomValidity("");
    }
  }
  function show(f) {
    invalid(f, false);
    f.shown.value = format(raw(f.input));
  }
  function commit(f) {
    var text = f.shown.value.trim(), value = text === "" ? "" : (f.month ? parseMonth(text) : parse(text));
    if (value === null) { invalid(f, true); return false; }
    invalid(f, false);
    f.shown.value = format(value);
    if (raw(f.input) !== value) { put(f.input, value); fire(f.input); }
    return true;
  }
  function choose(f, value) {
    var before = raw(f.input);
    put(f.input, value);
    show(f);
    close(f, true);
    if (before !== value) fire(f.input);
  }

  function step(iso, months, days) {
    var y = +iso.slice(0, 4), m = +iso.slice(5, 7) - 1 + months, d = dayOf(iso);
    if (days) return localIso(new Date(y, m, d + days));
    var last = new Date(y, m + 1, 0).getDate();
    return localIso(new Date(y, m, Math.min(d, last)));
  }
  function dayOf(iso) { return iso.length > 7 ? +iso.slice(8, 10) : 1; }

  function render(f) {
    var cur = f.cursor, y = +cur.slice(0, 4), h;
    if (f.month) {
      var chosenMonth = raw(f.input).slice(0, 7), thisMonth = today().slice(0, 7);
      h = head("Previous year", String(y), "Next year") + '<div class="date-months" role="grid" aria-label="' + y + '">';
      MONTHS.forEach(function (name, i) {
        var iso = y + "-" + pad(i + 1), cls = (iso === chosenMonth ? " selected" : "") + (iso === thisMonth ? " today" : "");
        h += '<button type="button" data-month="' + iso + '" tabindex="' + (iso === cur.slice(0, 7) ? "0" : "-1") + '"' +
             (cls ? ' class="' + cls.slice(1) + '"' : "") + (iso === chosenMonth ? ' aria-pressed="true"' : "") +
             ' aria-label="' + esc(capital(MONTHS_LONG[i]) + " " + y) + '">' + esc(name) + "</button>";
      });
      h += "</div>" + foot("This month");
    } else {
      var m = +cur.slice(5, 7), chosen = raw(f.input).slice(0, 10), now = today();
      var lead = (new Date(y, m - 1, 1).getDay() + 6) % 7, days = new Date(y, m, 0).getDate(), cell = 0;
      h = head("Previous month", title(y, m), "Next month") + '<table class="date-grid" role="grid"><thead><tr>' +
          DAYS.map(function (d, i) { return '<th scope="col" abbr="' + esc(DAYS_LONG[i]) + '">' + esc(d) + "</th>"; }).join("") +
          "</tr></thead><tbody><tr>";
      for (; cell < lead; cell++) h += "<td></td>";
      for (var d = 1; d <= days; d++, cell++) {
        if (cell && cell % 7 === 0) h += "</tr><tr>";
        var iso = y + "-" + pad(m) + "-" + pad(d), cls = (iso === chosen ? " selected" : "") + (iso === now ? " today" : "");
        h += '<td><button type="button" data-day="' + iso + '" tabindex="' + (iso === cur ? "0" : "-1") + '"' +
             (cls ? ' class="' + cls.slice(1) + '"' : "") + (iso === chosen ? ' aria-pressed="true"' : "") +
             ' aria-label="' + esc(spoken(iso)) + '">' + d + "</button></td>";
      }
      for (; cell % 7; cell++) h += "<td></td>";
      h += "</tr></tbody></table>" + foot("Today");
    }
    f.pop.innerHTML = h;
  }
  function head(prev, text, next) {
    return '<div class="date-head"><button type="button" class="btn transparent icon-only sm date-prev" aria-label="' + esc(tr(prev)) +
      '" title="' + esc(tr(prev)) + '">' + ICON("chevron") + '</button><span class="date-title" aria-live="polite">' + esc(text) +
      '</span><button type="button" class="btn transparent icon-only sm date-next" aria-label="' + esc(tr(next)) + '" title="' +
      esc(tr(next)) + '">' + ICON("chevron") + "</button></div>";
  }
  function foot(now) {
    return '<div class="date-foot"><button type="button" class="btn sm date-today">' + esc(tr(now)) +
      '</button><button type="button" class="btn transparent sm date-clear">' + esc(tr("Clear")) + "</button></div>";
  }
  function focusCursor(f) {
    var b = f.pop.querySelector(f.month ? '[data-month="' + f.cursor.slice(0, 7) + '"]' : '[data-day="' + f.cursor + '"]');
    if (b) b.focus();
  }
  function place(f) {
    f.pop.classList.remove("up", "end");
    var box = f.pop.getBoundingClientRect(), room = window.innerHeight || 0;
    if (box.right > (window.innerWidth || 0) && box.width) f.pop.classList.add("end");
    if (box.bottom > room && box.height && f.wrap.getBoundingClientRect().top > box.height) f.pop.classList.add("up");
  }
  function open(f) {
    if (opened && opened !== f) close(opened);
    var value = raw(f.input);
    f.cursor = f.month ? (ISO_MONTH.test(value) ? value + "-01" : today().slice(0, 7) + "-01") : (ISO.test(value) ? value.slice(0, 10) : today());
    render(f);
    f.pop.hidden = false;
    f.button.setAttribute("aria-expanded", "true");
    opened = f;
    place(f);
    focusCursor(f);
  }
  function close(f, back) {
    f.pop.hidden = true;
    f.button.setAttribute("aria-expanded", "false");
    if (opened === f) opened = null;
    if (back) f.shown.focus();
  }
  function move(f, cursor, focusSel) {
    f.cursor = cursor;
    render(f);
    if (focusSel) { var b = f.pop.querySelector(focusSel); if (b) b.focus(); } else focusCursor(f);
  }
  var KEYS = {
    day: { ArrowLeft: [0, -1], ArrowRight: [0, 1], ArrowUp: [0, -7], ArrowDown: [0, 7], PageUp: [-1, 0], PageDown: [1, 0] },
    month: { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [-3, 0], ArrowDown: [3, 0], PageUp: [-12, 0], PageDown: [12, 0] }
  };
  function popKey(f, e) {
    if (e.key === "Escape") { e.preventDefault(); e.stopPropagation(); close(f, true); return; }
    var onItem = e.target.hasAttribute && (e.target.hasAttribute("data-day") || e.target.hasAttribute("data-month"));
    if (!onItem) return;
    var k = KEYS[f.month ? "month" : "day"][e.key], cur = f.cursor;
    if (k) {
      var months = k[0] * (e.shiftKey && /^Page/.test(e.key) && !f.month ? 12 : 1);
      move(f, step(cur, months, k[1]));
    } else if (e.key === "Home" || e.key === "End") {
      var wd = (new Date(+cur.slice(0, 4), +cur.slice(5, 7) - 1, dayOf(cur)).getDay() + 6) % 7;
      move(f, f.month ? cur.slice(0, 5) + (e.key === "Home" ? "01" : "12") + "-01" : step(cur, 0, e.key === "Home" ? -wd : 6 - wd));
    } else {
      return;
    }
    e.preventDefault();
  }
  function popClick(f, e) {
    var b = e.target.closest("button");
    if (!b || !f.pop.contains(b)) return;
    if (b.hasAttribute("data-day")) choose(f, b.getAttribute("data-day"));
    else if (b.hasAttribute("data-month")) choose(f, b.getAttribute("data-month"));
    else if (b.classList.contains("date-today")) choose(f, f.month ? today().slice(0, 7) : today());
    else if (b.classList.contains("date-clear")) choose(f, "");
    else if (b.classList.contains("date-prev")) move(f, step(f.cursor, f.month ? -12 : -1, 0), ".date-prev");
    else if (b.classList.contains("date-next")) move(f, step(f.cursor, f.month ? 12 : 1, 0), ".date-next");
  }

  function build(input) {
    var month = input.type === "month", label = tr(month ? "Choose a month" : "Choose a date");
    var wrap = el("span", "date-field" + (month ? " date-month" : ""));
    var shown = el("input", ("date-text " + input.className).trim());
    var button = el("button", "date-open"), pop = el("div", "date-pop");
    shown.type = "text";
    shown.autocomplete = "off";
    shown.setAttribute("inputmode", "numeric");
    shown.placeholder = month ? MONTH_PLACEHOLDER : PLACEHOLDER;
    ["aria-label", "aria-describedby", "title"].forEach(function (a) { if (input.hasAttribute(a)) shown.setAttribute(a, input.getAttribute(a)); });
    if (input.hasAttribute("style")) wrap.setAttribute("style", input.getAttribute("style"));
    if (input.id) { shown.id = input.id; input.removeAttribute("id"); }
    shown.disabled = button.disabled = input.disabled;
    shown.readOnly = input.readOnly;
    if (input.readOnly) button.disabled = true;
    if (input.required) { shown.required = true; input.required = false; }
    button.type = "button";
    button.title = label;
    button.setAttribute("aria-label", label);
    button.setAttribute("aria-haspopup", "dialog");
    button.setAttribute("aria-expanded", "false");
    button.innerHTML = ICON("calendar");
    pop.id = "date-pop-" + (++count);
    pop.hidden = true;
    pop.setAttribute("role", "dialog");
    pop.setAttribute("aria-label", label);
    button.setAttribute("aria-controls", pop.id);
    input.type = "text";
    input.hidden = true;
    input.tabIndex = -1;
    input.setAttribute("data-date-done", month ? "month" : "date");
    input.parentNode.insertBefore(wrap, input);
    wrap.appendChild(shown);
    wrap.appendChild(button);
    wrap.appendChild(input);
    wrap.appendChild(pop);
    var f = { input: input, shown: shown, button: button, pop: pop, wrap: wrap, month: month, cursor: null };
    Object.defineProperty(input, "value", {
      configurable: true,
      get: function () { return raw(input); },
      set: function (v) { put(input, v); show(f); }
    });
    wrap.relowisaDate = f;
    show(f);
    shown.addEventListener("change", function () { commit(f); });
    shown.addEventListener("input", function () {
      if (shown.hasAttribute("aria-invalid") && (shown.value.trim() === "" || (month ? parseMonth(shown.value) : parse(shown.value)))) invalid(f, false);
    });
    shown.addEventListener("keydown", function (e) {
      if (e.key === "Enter" && !commit(f)) e.preventDefault();
      else if (e.key === "ArrowDown" && e.altKey) { e.preventDefault(); open(f); }
      else if (e.key === "Escape" && opened === f) { e.preventDefault(); close(f); }
    });
    button.addEventListener("click", function () { if (opened === f) close(f, true); else open(f); });
    pop.addEventListener("click", function (e) { popClick(f, e); });
    pop.addEventListener("keydown", function (e) { popKey(f, e); });
  }
  function enhance(scope) {
    var root = scope && scope.querySelectorAll ? scope : document;
    Array.prototype.forEach.call(root.querySelectorAll('input[type="date"], input[type="month"]'), build);
  }

  document.addEventListener("mousedown", function (e) { if (opened && !opened.wrap.contains(e.target)) close(opened); });
  document.addEventListener("focusin", function (e) { if (opened && !opened.wrap.contains(e.target)) close(opened); });
  document.addEventListener("reset", function (e) {
    var form = e.target;
    setTimeout(function () {
      Array.prototype.forEach.call(form.querySelectorAll(".date-field"), function (w) { if (w.relowisaDate) show(w.relowisaDate); });
    }, 0);
  }, true);
  document.addEventListener("relowisa:content", function (e) { enhance(e.detail && e.detail.root); });
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", function () { enhance(); });
  enhance();

  window.relowisaDates = {
    key: KEY, placeholder: PLACEHOLDER, monthPlaceholder: MONTH_PLACEHOLDER,
    format: format, parse: parse, parseMonth: parseMonth, toIso: toIso, today: today, enhance: enhance
  };
})();
