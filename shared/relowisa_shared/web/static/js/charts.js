(function () {
  "use strict";
  var tr = function (s) { return typeof window.T === "function" ? window.T(s) : s; };
  var $$ = function (sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); };

  var tip = document.createElement("div");
  tip.id = "chart-tip"; tip.hidden = true; tip.setAttribute("role", "tooltip");
  document.body.appendChild(tip);
  var current = null;

  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text !== undefined) e.textContent = text;
    return e;
  }
  function render(node) {
    var raw = node.getAttribute("data-tip") || "", data = null;
    tip.textContent = "";
    if (raw.charAt(0) === "{") { try { data = JSON.parse(raw); } catch (e) { data = null; } }
    if (!data) { tip.appendChild(el("div", "tip-p", raw)); return; }
    if (data.t) tip.appendChild(el("div", "tip-t", data.t));
    (data.r || []).forEach(function (row) {
      var r = el("div", "tip-r"), k = el("i", "tip-k");
      if (typeof row[2] === "number") k.style.background = "var(--c" + (row[2] % 8) + ")";
      else if (row[2] === "line") k.className = "tip-k tip-line";
      else if (typeof row[2] === "string" && row[2].indexOf("line:") === 0) {
        k.className = "tip-k tip-line";
        k.style.borderTopColor = "var(--c" + ((parseInt(row[2].slice(5), 10) || 0) % 8) + ")";
      }
      else k.style.visibility = "hidden";
      r.appendChild(k);
      r.appendChild(el("span", row[2] === null ? "tip-n2" : "", row[0]));
      r.appendChild(el("span", "tip-v", row[1]));
      tip.appendChild(r);
    });
    if (data.n) tip.appendChild(el("div", "tip-n", data.n));
    if (node.hasAttribute("data-f")) {
      tip.appendChild(el("div", "tip-hint", tr(node.classList.contains("is-on") ? "Click again to clear the filter" : "Click to filter")));
    }
  }
  function place(x, y) {
    var w = tip.offsetWidth, h = tip.offsetHeight, vw = window.innerWidth, vh = window.innerHeight;
    var left = x + 16, top = y + 16;
    if (left + w > vw - 8) left = Math.max(8, x - w - 16);
    if (top + h > vh - 8) top = Math.max(8, y - h - 16);
    tip.style.left = left + "px"; tip.style.top = top + "px";
  }
  function show(node, x, y) {
    if (current !== node) { current = node; render(node); }
    tip.hidden = false; place(x, y);
  }
  function hide() { current = null; tip.hidden = true; }

  document.addEventListener("pointermove", function (e) {
    if (e.pointerType === "touch") return;
    var node = e.target.closest ? e.target.closest("[data-tip]") : null;
    if (node) show(node, e.clientX, e.clientY); else if (current) hide();
  });
  document.addEventListener("pointerleave", hide, true);
  document.addEventListener("scroll", hide, true);
  document.addEventListener("focusin", function (e) {
    var node = e.target.closest && e.target.closest("[data-tip]");
    if (!node || !node.matches(":focus-visible")) return;
    var r = node.getBoundingClientRect();
    show(node, r.left + r.width / 2, r.top + Math.min(r.height / 2, 40));
  });
  document.addEventListener("focusout", hide);
  document.addEventListener("keydown", function (e) { if (e.key === "Escape") hide(); });

  document.addEventListener("pointerover", function (e) {
    var k = e.target.closest ? e.target.closest("[data-k]") : null;
    if (!k) return;
    var box = k.closest(".donut-box");
    if (!box) return;
    $$("[data-k]", box).forEach(function (n) { n.classList.toggle("hl", n.getAttribute("data-k") === k.getAttribute("data-k")); });
  });
  document.addEventListener("pointerout", function (e) {
    var k = e.target.closest ? e.target.closest("[data-k]") : null;
    if (k && k.closest(".donut-box")) $$(".hl", k.closest(".donut-box")).forEach(function (n) { n.classList.remove("hl"); });
  });

  function pairsOf(node) {
    return (node.getAttribute("data-f") || "").split("|").filter(function (p) { return p.indexOf(":") > 0; }).map(function (p) {
      var i = p.indexOf(":"); return [p.slice(0, i), p.slice(i + 1)];
    });
  }
  function controls(field) {
    return $$("[name='" + field + "']").filter(function (c) { return /^(select|input)$/i.test(c.tagName) && c.type !== "hidden" && c.type !== "checkbox"; });
  }
  function isRange(field) { return field === "from" || field === "to"; }
  function selection(field) {
    if (isRange(field)) {
      var f = controls("from")[0], t = controls("to")[0];
      return f && t && f.value && f.value === t.value ? [f.value] : [];
    }
    var c = controls(field)[0];
    if (!c) return null;
    if (c.tagName === "SELECT") {
      if (c.multiple) return $$("option", c).filter(function (o) { return o.selected; }).map(function (o) { return o.value; });
      return c.options.length && c.options[0].value === "" && c.value !== "" ? [c.value] : [];
    }
    return c.value ? [c.value] : [];
  }
  function refreshState() {
    var boxes = [], chosen = [];
    $$("[data-f]").forEach(function (n) {
      var pairs = pairsOf(n), active = false, on = true;
      pairs.forEach(function (p) {
        var sel = selection(p[0]);
        if (sel && sel.length) { active = true; if (sel.indexOf(p[1]) === -1) on = false; }
      });
      n.classList.toggle("is-on", active && on);
      [n.closest(".donut-box, .chart, .legend, svg") || n.parentNode, n.closest(".card")].forEach(function (b) {
        if (!b) return;
        if (boxes.indexOf(b) === -1) boxes.push(b);
        if (active && chosen.indexOf(b) === -1) chosen.push(b);
      });
    });
    boxes.forEach(function (b) { b.classList.toggle("has-sel", chosen.indexOf(b) !== -1); });
  }
  function setField(field, values, additive) {
    var cs = controls(field);
    if (!cs.length) return false;
    var c = cs[0];
    if (c.tagName === "SELECT") {
      var wanted = values;
      if (c.multiple) {
        var cur = additive ? selection(field) : [];
        wanted = additive ? cur.slice() : [];
        values.forEach(function (v) {
          var i = wanted.indexOf(v);
          if (additive && i !== -1) wanted.splice(i, 1); else if (i === -1) wanted.push(v);
        });
        $$("option", c).forEach(function (o) { o.selected = wanted.indexOf(o.value) !== -1; });
      } else {
        var opt = $$("option", c).filter(function (o) { return o.value === values[0]; })[0];
        if (values[0] === "" && c.options.length && c.options[0].value !== "") return true;
        if (!opt && values[0] !== "") return false;
        c.value = values[0];
      }
      c.dispatchEvent(new Event("xs-refresh"));
    } else {
      c.value = values[0];
    }
    return true;
  }
  document.addEventListener("click", function (e) {
    var node = e.target.closest && e.target.closest("[data-f]");
    if (!node || e.target.closest("a, button, input, select, label")) return;
    var pairs = pairsOf(node);
    if (!pairs.length) return;
    var additive = e.ctrlKey || e.metaKey || e.shiftKey;
    var already = pairs.every(function (p) { var s = selection(p[0]); return s && s.length === 1 && s[0] === p[1]; });
    var form = null, changed = false;
    pairs.forEach(function (p) {
      var cs = controls(p[0]);
      if (!cs.length) return;
      form = form || cs[0].form;
      if (already) changed = setField(p[0], [""], false) || changed;
      else changed = setField(p[0], [p[1]], additive && !isRange(p[0]) && cs[0].multiple) || changed;
    });
    if (!changed || !form) return;
    hide();
    refreshState();
    if (form.requestSubmit) form.requestSubmit(); else form.submit();
  });
  document.addEventListener("keydown", function (e) {
    if ((e.key === "Enter" || e.key === " ") && e.target.matches && e.target.matches("[data-f]") && !e.target.matches("a, button, input, select")) {
      e.preventDefault(); e.target.dispatchEvent(new MouseEvent("click", { bubbles: true, ctrlKey: e.ctrlKey, shiftKey: e.shiftKey }));
    }
  });
  function init(root) {
    $$("[data-f]", root).forEach(function (n) {
      var pairs = pairsOf(n);
      if (!pairs.length) return;
      if (!pairs.some(function (p) { return controls(p[0]).length; })) n.removeAttribute("data-f");
      else if (!n.hasAttribute("tabindex") && !/^(a|button|input)$/i.test(n.tagName)) n.setAttribute("tabindex", "0");
    });
    refreshState();
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", function () { init(); }); else init();
  document.addEventListener("relowisa:content", function (e) { hide(); init(e.detail && e.detail.root); });
})();
