(function () {
  "use strict";
  var $ = function (sel, root) { return (root || document).querySelector(sel); };
  var $$ = function (sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); };
  var store = {
    get: function (k) { try { return localStorage.getItem(k); } catch (e) { return null; } },
    set: function (k, v) { try { localStorage.setItem(k, v); } catch (e) {  } }
  };

  var ICONS = { success: "#i-check", error: "#i-alert", info: "#i-info" };
  window.toast = function (kind, message) {
    var box = $("#toasts");
    if (!box) return;
    var el = document.createElement("div");
    el.className = "toast " + kind;
    el.setAttribute("role", kind === "error" ? "alert" : "status");
    el.innerHTML = '<svg class="icon" aria-hidden="true"><use href="' + (ICONS[kind] || ICONS.info) + '"></use></svg>';
    var span = document.createElement("span");
    span.textContent = message;
    el.appendChild(span);
    box.appendChild(el);
    setTimeout(function () { el.remove(); }, 4500);
  };
  var notice = document.body.getAttribute("data-notice");
  if (notice) {
    var parts = notice.split("|");
    window.toast(parts[0], parts.slice(1).join("|"));
    try {
      var url = new URL(window.location.href);
      url.searchParams.delete("notice");
      history.replaceState(null, "", url.pathname + (url.search || "") + url.hash);
    } catch (e) {  }
  }

  document.addEventListener("click", function (e) {
    var opener = e.target.closest("[data-open-dialog]");
    if (opener) {
      var dlg = document.getElementById(opener.getAttribute("data-open-dialog"));
      if (dlg && dlg.showModal) dlg.showModal();
      return;
    }
    var closer = e.target.closest("[data-close-dialog]");
    if (closer) { var d = closer.closest("dialog"); if (d) d.close(); return; }
    if (e.target.tagName === "DIALOG") {
      var r = e.target.getBoundingClientRect();
      if (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom) e.target.close();
    }
  });

  var say = function (s) { return typeof window.T === "function" ? window.T(s) : s; };
  var asking = Promise.resolve();
  function ask(message, opts, single) {
    function run() {
      return new Promise(function (resolve) {
        var dlg = $("#confirm-dialog");
        var ok = dlg && $("#confirm-ok", dlg);
        if (!ok || typeof dlg.showModal !== "function") {
          if (single && typeof window.toast === "function") window.toast("info", message);
          resolve(false);
          return;
        }
        var cancel = $("#confirm-cancel", dlg), title = $("#confirm-title", dlg), text = $("#confirm-text", dlg);
        var answer = false;
        if (title) title.textContent = opts.title || say(single ? "Notice" : "Please confirm");
        if (text) text.textContent = message;
        ok.textContent = opts.ok || say(single ? "OK" : "Confirm");
        ok.className = "btn emphasized" + (opts.danger ? " negative" : "");
        if (cancel) { cancel.hidden = single; cancel.textContent = opts.cancel || say("Cancel"); }
        function yes() { answer = true; dlg.close(); }
        function done() {
          dlg.removeEventListener("close", done);
          ok.removeEventListener("click", yes);
          resolve(answer);
        }
        ok.addEventListener("click", yes);
        dlg.addEventListener("close", done);
        dlg.showModal();
        (opts.danger && cancel && !single ? cancel : ok).focus();
      });
    }
    var turn = asking.then(run, run);
    asking = turn.then(null, function () {});
    return turn;
  }
  window.relowisaConfirm = function (message, opts) { return ask(String(message), opts || {}, false); };
  window.relowisaAlert = function (message, opts) {
    return ask(String(message), opts || {}, true).then(function () { return undefined; });
  };

  function resubmit(form, by) {
    if (by && typeof form.requestSubmit === "function") {
      try { form.requestSubmit(by); return; } catch (err) {  }
    }
    if (by && by.name) {
      var hidden = document.createElement("input");
      hidden.type = "hidden"; hidden.name = by.name; hidden.value = by.value;
      form.appendChild(hidden);
    }
    form.submit();
  }
  document.addEventListener("submit", function (e) {
    if (e.defaultPrevented) return;
    var form = e.target, by = e.submitter || null;
    var source = by && by.hasAttribute && by.hasAttribute("data-confirm") ? by : form;
    var message = source.getAttribute && source.getAttribute("data-confirm");
    if (message && !form.dataset.confirmed) {
      e.preventDefault();
      window.relowisaConfirm(message, { ok: source.getAttribute("data-confirm-ok") || "",
                                        danger: source.hasAttribute("data-danger") }).then(function (yes) {
        if (!yes) return;
        form.dataset.confirmed = "1";
        resubmit(form, by);
        delete form.dataset.confirmed;
      });
      return;
    }
    var busy = form.querySelector("[data-busy]");
    if (busy) { busy.disabled = true; busy.insertAdjacentHTML("afterbegin", '<span class="spinner"></span> '); }
  });

  window.relowisaSubmit = function (form) {
    if (!form) return;
    if (typeof form.requestSubmit === "function") form.requestSubmit(); else form.submit();
  };

  document.addEventListener("change", function (e) {
    var el = e.target.closest("[data-autosubmit]");
    if (el && el.form) el.form.submit();
  });

  var tr = function (s) { return typeof window.T === "function" ? window.T(s) : s; };
  var xsOpen = null;
  function xsEligible(sel) {
    return !(sel.hasAttribute("data-plain") || sel.dataset.xs === "1" || sel.disabled && !sel.multiple);
  }
  function clipped(el) {
    for (var p = el.parentElement; p && p !== document.body; p = p.parentElement) {
      var cs = window.getComputedStyle(p);
      if (/(auto|scroll|hidden|clip)/.test([cs.overflow, cs.overflowX, cs.overflowY].join(" ")) || p.tagName === "DIALOG") return true;
    }
    return false;
  }
  function placeUnder(panel, anchor, least) {
    panel.style.animation = "none";
    panel.style.left = "0px"; panel.style.top = "0px";
    var origin = panel.getBoundingClientRect(), r = anchor.getBoundingClientRect();
    panel.style.minWidth = Math.round(Math.max(r.width, least || 0)) + "px";
    var w = panel.offsetWidth, h = panel.offsetHeight;
    var left = Math.max(8, Math.min(r.left, window.innerWidth - w - 8));
    var below = window.innerHeight - r.bottom;
    var top = below < h + 8 && r.top > below ? Math.max(8, r.top - h - 2) : r.bottom + 2;
    panel.style.left = Math.round(left - origin.left) + "px";
    panel.style.top = Math.round(top - origin.top) + "px";
    panel.style.animation = "";
  }
  window.relowisaPlaceUnder = placeUnder;
  function xsBuild(sel) {
    sel.dataset.xs = "1";
    var multi = sel.multiple;
    var wrap = document.createElement("div");
    wrap.className = "xs" + (multi ? " xs-multi" : "") + (sel.className ? " " + sel.className : "");
    var btn = document.createElement("button");
    btn.type = "button"; btn.className = "xs-btn";
    btn.setAttribute("aria-haspopup", "listbox"); btn.setAttribute("aria-expanded", "false");
    var lab = document.createElement("span"); lab.className = "xs-label";
    var chev = document.createElement("span"); chev.className = "xs-chev"; chev.setAttribute("aria-hidden", "true");
    btn.appendChild(lab); btn.appendChild(chev);
    var panel = document.createElement("div");
    panel.className = "xs-panel"; panel.hidden = true;
    var opts = Array.prototype.slice.call(sel.options);
    var search = null;
    if (multi || opts.length > 7) {
      search = document.createElement("input");
      search.type = "search"; search.className = "xs-search"; search.placeholder = tr("Search…");
      search.setAttribute("aria-label", tr("Search…"));
      panel.appendChild(search);
    }
    var allBox = null, allRow = null;
    if (multi) {
      allRow = document.createElement("label"); allRow.className = "xs-row xs-all";
      allBox = document.createElement("input"); allBox.type = "checkbox";
      allRow.appendChild(allBox); allRow.appendChild(document.createTextNode(" " + tr("Select all")));
      panel.appendChild(allRow);
    }
    var list = document.createElement("div"); list.className = "xs-list"; list.setAttribute("role", "listbox");
    var empty = document.createElement("div"); empty.className = "xs-empty"; empty.textContent = tr("No results"); empty.hidden = true;
    var groups = [], group = null;
    function groupOf(o) {
      var og = o.parentNode && o.parentNode.tagName === "OPTGROUP" ? o.parentNode : null;
      if (!og) { group = null; return null; }
      if (!group || group.og !== og) {
        var el = document.createElement("div"); el.className = "xs-group";
        el.setAttribute("role", "group"); el.setAttribute("aria-label", og.label);
        var head = document.createElement("div"); head.className = "xs-group-label"; head.setAttribute("aria-hidden", "true");
        head.textContent = og.label;
        el.appendChild(head); list.appendChild(el);
        group = { og: og, el: el, rows: [] }; groups.push(group);
      }
      return group;
    }
    var rows = opts.map(function (o) {
      var row, box = null, g = groupOf(o);
      if (multi) {
        row = document.createElement("label"); row.className = "xs-row";
        box = document.createElement("input"); box.type = "checkbox"; box.value = o.value;
        row.appendChild(box); row.appendChild(document.createTextNode(" " + o.text));
      } else {
        row = document.createElement("button"); row.type = "button"; row.className = "xs-row xs-pick";
        row.setAttribute("role", "option"); row.textContent = o.text;
      }
      row.dataset.text = (g ? o.text + " " + g.og.label : o.text).toLowerCase();
      (g ? g.el : list).appendChild(row);
      var item = { opt: o, row: row, box: box };
      if (g) g.rows.push(item);
      return item;
    });
    list.appendChild(empty);
    panel.appendChild(list);
    var foot = null, okBtn = null, clearBtn = null;
    if (multi) {
      foot = document.createElement("div"); foot.className = "xs-foot";
      clearBtn = document.createElement("button"); clearBtn.type = "button"; clearBtn.className = "xs-link"; clearBtn.textContent = tr("Clear");
      okBtn = document.createElement("button"); okBtn.type = "button"; okBtn.className = "btn emphasized xs-ok"; okBtn.textContent = tr("OK");
      foot.appendChild(clearBtn); foot.appendChild(okBtn); panel.appendChild(foot);
    }
    wrap.appendChild(btn); wrap.appendChild(panel);
    wrap.addEventListener("change", function (e) { if (e.target !== sel) e.stopPropagation(); });
    wrap.addEventListener("input", function (e) { if (e.target !== sel) e.stopPropagation(); });
    sel.parentNode.insertBefore(wrap, sel);
    sel.classList.add("xs-native"); sel.tabIndex = -1; sel.setAttribute("aria-hidden", "true");
    if (sel.id) {
      btn.id = "xs-" + sel.id;
      $$("label[for='" + sel.id + "']").forEach(function (l) { l.addEventListener("click", function (e) { e.preventDefault(); btn.focus(); }); });
      var l0 = $("label[for='" + sel.id + "']"); if (l0) { if (!l0.id) l0.id = "xs-l-" + sel.id; btn.setAttribute("aria-labelledby", l0.id + " " + btn.id); }
    }
    var emptyText = sel.getAttribute("data-empty") || tr("All");

    function picked() { return rows.filter(function (r) { return r.opt.selected; }); }
    function label() {
      var n = picked();
      if (multi) {
        lab.textContent = n.length === 0 ? emptyText : (n.length === 1 ? n[0].opt.text : n.length + " " + tr("selected"));
        btn.classList.toggle("xs-active", n.length > 0);
      } else {
        var cur = sel.options[sel.selectedIndex];
        lab.textContent = cur ? cur.text : "";
        btn.classList.toggle("xs-active", !!cur && cur.value !== "" && cur.index > 0 && sel.options[0].value === "");
      }
    }
    function visible() { return rows.filter(function (r) { return !r.row.hidden; }); }
    function syncAll() {
      if (!allBox) return;
      var v = visible(), on = v.filter(function (r) { return r.box.checked; }).length;
      allBox.checked = v.length > 0 && on === v.length;
      allBox.indeterminate = on > 0 && on < v.length;
    }
    function fill() {
      rows.forEach(function (r) {
        if (multi) r.box.checked = r.opt.selected;
        else r.row.setAttribute("aria-selected", r.opt.selected ? "true" : "false"), r.row.classList.toggle("xs-on", r.opt.selected);
      });
      syncAll();
    }
    function filter() {
      var q = search ? search.value.trim().toLowerCase() : "", any = false;
      rows.forEach(function (r) { var ok = !q || r.row.dataset.text.indexOf(q) !== -1; r.row.hidden = !ok; any = any || ok; });
      groups.forEach(function (g) { g.el.hidden = !g.rows.some(function (r) { return !r.row.hidden; }); });
      empty.hidden = any; syncAll();
    }
    function open() {
      if (xsOpen && xsOpen !== api) xsOpen.close(true);
      if (search) search.value = "";
      filter(); fill();
      panel.hidden = false; btn.setAttribute("aria-expanded", "true"); wrap.classList.add("xs-open");
      var floating = clipped(wrap);
      panel.classList.toggle("xs-float", floating);
      if (floating) {
        panel.classList.remove("xs-right");
        placeUnder(panel, btn, 224);
      } else {
        panel.style.left = panel.style.top = panel.style.minWidth = "";
        var r = wrap.getBoundingClientRect();
        panel.classList.toggle("xs-right", r.left + Math.max(panel.offsetWidth, 240) > window.innerWidth - 8);
      }
      xsOpen = api;
      var first = search || $(".xs-row input, .xs-pick", panel);
      if (first) first.focus();
    }
    function close(apply) {
      if (panel.hidden) return;
      panel.hidden = true; btn.setAttribute("aria-expanded", "false"); wrap.classList.remove("xs-open");
      if (xsOpen === api) xsOpen = null;
      if (multi && apply) {
        var changed = false;
        rows.forEach(function (r) { if (r.opt.selected !== r.box.checked) { changed = true; r.opt.selected = r.box.checked; } });
        label();
        if (changed) sel.dispatchEvent(new Event("change", { bubbles: true }));
      }
    }
    var api = { close: close, refresh: function () { label(); }, wrap: wrap, panel: panel };
    btn.addEventListener("click", function () { panel.hidden ? open() : close(true); });
    btn.addEventListener("keydown", function (e) {
      if ((e.key === "ArrowDown" || e.key === "ArrowUp") && panel.hidden) { e.preventDefault(); open(); }
    });
    if (search) search.addEventListener("input", filter);
    if (allBox) allBox.addEventListener("change", function () {
      visible().forEach(function (r) { r.box.checked = allBox.checked; });
      syncAll();
    });
    rows.forEach(function (r) {
      if (multi) r.box.addEventListener("change", syncAll);
      else r.row.addEventListener("click", function () {
        var changed = sel.selectedIndex !== r.opt.index;
        sel.selectedIndex = r.opt.index; label(); close(false);
        btn.focus();
        if (changed) sel.dispatchEvent(new Event("change", { bubbles: true }));
      });
    });
    if (clearBtn) clearBtn.addEventListener("click", function () {
      rows.forEach(function (r) { r.box.checked = false; });
      syncAll();
    });
    if (okBtn) okBtn.addEventListener("click", function () { close(true); btn.focus(); });
    panel.addEventListener("keydown", function (e) {
      if (e.key === "Escape") { close(false); btn.focus(); return; }
      if (e.key === "Enter" && e.target === search) {
        e.preventDefault();
        var v = visible();
        if (multi) { if (v.length && search.value.trim()) { v.forEach(function (r) { r.box.checked = true; }); syncAll(); search.value = ""; filter(); } else { close(true); btn.focus(); } }
        else if (v.length) v[0].row.click();
        return;
      }
      if (e.key === "ArrowDown" || e.key === "ArrowUp") {
        e.preventDefault();
        var items = $$(".xs-search, .xs-all input, .xs-row:not([hidden]) input, .xs-pick:not([hidden]), .xs-link, .xs-ok", panel);
        var i = items.indexOf(document.activeElement);
        items[Math.max(0, Math.min(items.length - 1, i + (e.key === "ArrowDown" ? 1 : -1)))].focus();
      }
    });
    sel.addEventListener("xs-refresh", label);
    label();
  }
  function xsInit(root) { $$("select", root || document).forEach(function (s) { if (xsEligible(s)) xsBuild(s); }); }
  xsInit();
  document.addEventListener("click", function (e) {
    if (xsOpen && !e.target.closest(".xs")) xsOpen.close(true);
  });
  document.addEventListener("scroll", function (e) {
    if (xsOpen && xsOpen.panel.classList.contains("xs-float") && !(e.target.closest && e.target.closest(".xs-panel"))) xsOpen.close(true);
  }, true);
  window.addEventListener("resize", function () { if (xsOpen && xsOpen.panel.classList.contains("xs-float")) xsOpen.close(true); });
  document.addEventListener("reset", function (e) {
    var form = e.target;
    setTimeout(function () {
      $$("select", form).forEach(function (s) { if (s.dataset.xs === "1") s.dispatchEvent(new Event("xs-refresh")); });
    }, 0);
  });
  window.RelowisaFilters = { init: xsInit };

  var suggest = { panel: null, list: null, input: null, items: [], hot: -1, picking: false };
  function comboInit(root) {
    $$("input[list]", root || document).forEach(function (input) {
      var source = document.getElementById(input.getAttribute("list"));
      if (!source || source.tagName !== "DATALIST") return;
      input.dataset.combo = source.id;
      input.removeAttribute("list");
      input.classList.add("xs-combo-input");
      input.setAttribute("role", "combobox");
      input.setAttribute("aria-autocomplete", "list");
      input.setAttribute("aria-expanded", "false");
      input.setAttribute("aria-controls", "xs-suggest");
    });
  }
  function suggestPanel() {
    if (!suggest.panel) {
      suggest.panel = document.createElement("div");
      suggest.panel.className = "xs-panel xs-float xs-suggest";
      suggest.panel.id = "xs-suggest";
      suggest.panel.hidden = true;
      suggest.list = document.createElement("div");
      suggest.list.className = "xs-list";
      suggest.list.setAttribute("role", "listbox");
      suggest.panel.appendChild(suggest.list);
      suggest.panel.addEventListener("mousedown", function (e) { e.preventDefault(); });
      suggest.panel.addEventListener("click", function (e) {
        var row = e.target.closest(".xs-row");
        if (row) choose(parseInt(row.getAttribute("data-i"), 10));
      });
    }
    return suggest.panel;
  }
  function choices(input) {
    var source = document.getElementById(input.dataset.combo);
    if (!source) return [];
    var q = input.value.trim().toLowerCase(), first = [], rest = [];
    $$("option", source).forEach(function (o) {
      var value = o.value, text = (o.label && o.label !== value ? o.label : o.textContent || "").trim();
      if (!value) return;
      var v = value.toLowerCase();
      if (!q || v.indexOf(q) === 0) first.push({ value: value, text: text });
      else if (v.indexOf(q) !== -1 || text.toLowerCase().indexOf(q) !== -1) rest.push({ value: value, text: text });
    });
    return first.concat(rest);
  }
  function suggestClose() {
    if (!suggest.panel || suggest.panel.hidden) return;
    suggest.panel.hidden = true;
    if (suggest.input) {
      suggest.input.setAttribute("aria-expanded", "false");
      suggest.input.removeAttribute("aria-activedescendant");
    }
    suggest.input = null; suggest.hot = -1;
  }
  function paintHot() {
    $$(".xs-row", suggest.list).forEach(function (row, i) {
      var on = i === suggest.hot;
      row.classList.toggle("xs-hot", on);
      row.setAttribute("aria-selected", on ? "true" : "false");
      if (on) {
        suggest.input.setAttribute("aria-activedescendant", row.id);
        if (row.scrollIntoView) row.scrollIntoView({ block: "nearest" });
      }
    });
  }
  function suggestOpen(input) {
    var found = choices(input), limit = 80;
    if (!found.length) { suggestClose(); return; }
    var panel = suggestPanel(), host = input.closest("dialog[open]") || document.body;
    if (panel.parentNode !== host) host.appendChild(panel);
    suggest.input = input; suggest.items = found.slice(0, limit); suggest.hot = -1;
    suggest.list.innerHTML = "";
    suggest.items.forEach(function (item, i) {
      var row = document.createElement("div");
      row.className = "xs-row xs-pick";
      row.id = "xs-suggest-" + i;
      row.setAttribute("role", "option");
      row.setAttribute("data-i", String(i));
      var main = document.createElement("strong");
      main.textContent = item.value;
      row.appendChild(main);
      if (item.text) {
        var sub = document.createElement("span");
        sub.className = "xs-sub";
        sub.textContent = item.text;
        row.appendChild(sub);
      }
      suggest.list.appendChild(row);
    });
    if (found.length > limit) {
      var more = document.createElement("div");
      more.className = "xs-hint";
      more.textContent = tr("Type more to narrow the list.");
      suggest.list.appendChild(more);
    }
    panel.hidden = false;
    input.setAttribute("aria-expanded", "true");
    placeUnder(panel, input, 160);
  }
  function choose(i) {
    var input = suggest.input, item = suggest.items[i];
    if (!input || !item) return;
    suggestClose();
    input.value = item.value;
    suggest.picking = true;
    input.dispatchEvent(new Event("input", { bubbles: true }));
    input.dispatchEvent(new Event("change", { bubbles: true }));
    suggest.picking = false;
    input.focus();
  }
  function comboOf(target) { return target && target.classList && target.classList.contains("xs-combo-input") ? target : null; }
  document.addEventListener("input", function (e) {
    var input = comboOf(e.target);
    if (input && !suggest.picking) suggestOpen(input);
  });
  document.addEventListener("mousedown", function (e) {
    var input = comboOf(e.target);
    if (input) { if (suggest.input === input) suggestClose(); else suggestOpen(input); }
    else if (suggest.panel && !suggest.panel.contains(e.target)) suggestClose();
  });
  document.addEventListener("keydown", function (e) {
    var input = comboOf(e.target);
    if (!input) return;
    var open = suggest.input === input && !suggest.panel.hidden;
    if (e.key === "ArrowDown" || e.key === "ArrowUp") {
      e.preventDefault();
      if (!open) { suggestOpen(input); if (suggest.input !== input) return; }
      var n = suggest.items.length;
      suggest.hot = e.key === "ArrowDown" ? (suggest.hot + 1) % n : (suggest.hot <= 0 ? n - 1 : suggest.hot - 1);
      paintHot();
    } else if (e.key === "Enter" && open && suggest.hot >= 0) {
      e.preventDefault();
      choose(suggest.hot);
    } else if (e.key === "Escape" && open) {
      e.preventDefault();
      e.stopPropagation();
      suggestClose();
    } else if (e.key === "Tab") {
      suggestClose();
    }
  }, true);
  document.addEventListener("focusout", function (e) { if (comboOf(e.target) && suggest.input === e.target) suggestClose(); });
  document.addEventListener("scroll", function (e) {
    if (suggest.panel && !suggest.panel.hidden && !(e.target.closest && e.target.closest(".xs-suggest"))) suggestClose();
  }, true);
  window.addEventListener("resize", suggestClose);
  comboInit();
  window.RelowisaCombo = { init: comboInit };
  document.addEventListener("relowisa:content", function (e) {
    if (xsOpen && !xsOpen.wrap.isConnected) xsOpen = null;
    xsInit(e.detail && e.detail.root);
    comboInit(e.detail && e.detail.root);
  });

  function localNumber(text) {
    var t = String(text).replace(/[\s %]/g, "");
    t = /^(pt|es|de)/i.test(document.documentElement.lang || "") ? t.replace(/\./g, "").replace(",", ".") : t.replace(/,/g, "");
    var n = parseFloat(t.replace(/[^0-9.\-]/g, ""));
    return isNaN(n) ? 0 : n;
  }
  function sortKey(row, idx, numeric) {
    var c = row.children[idx], raw = c ? c.getAttribute("data-value") : null;
    if (raw !== null && raw !== "") return numeric ? (parseFloat(raw) || 0) : raw.trim();
    var text = c ? c.textContent.trim() : "";
    if (numeric) return localNumber(text);
    var day = window.relowisaDates && window.relowisaDates.toIso(text);
    return day || text;
  }
  function sortBy(th) {
    var table = th.closest("table"), idx = Array.prototype.indexOf.call(th.parentNode.children, th);
    var dir = th.getAttribute("data-dir") === "asc" ? "desc" : "asc", numeric = th.hasAttribute("data-num");
    $$("th.sortable", table).forEach(function (h) {
      h.removeAttribute("data-dir"); h.removeAttribute("aria-sort");
      var s = $(".sort-ind", h); if (s) s.textContent = "";
    });
    th.setAttribute("data-dir", dir);
    th.setAttribute("aria-sort", dir === "asc" ? "ascending" : "descending");
    var ind = $(".sort-ind", th); if (ind) ind.textContent = dir === "asc" ? "▲" : "▼";
    var body = table.tBodies[0], rows = $$("tr", body);
    rows.sort(function (a, b) {
      var x = sortKey(a, idx, numeric), y = sortKey(b, idx, numeric);
      if (numeric) return dir === "asc" ? x - y : y - x;
      return dir === "asc" ? x.localeCompare(y, undefined, { numeric: true }) : y.localeCompare(x, undefined, { numeric: true });
    });
    rows.forEach(function (r) { body.appendChild(r); });
  }
  function sortableInit(root) {
    $$("table[data-table] th.sortable", root || document).forEach(function (th) {
      if (!th.hasAttribute("tabindex")) th.setAttribute("tabindex", "0");
    });
  }
  sortableInit();
  document.addEventListener("relowisa:content", function (e) { sortableInit(e.detail && e.detail.root); });

  function stackHead(head) {
    var rows = Array.prototype.slice.call(head.rows);
    var heights = rows.map(function (row) { return row.getBoundingClientRect().height; });
    var key = heights.join(",");
    if (head.dataset.stacked === key) return;
    head.dataset.stacked = key;
    var offset = 0;
    rows.forEach(function (row, i) {
      Array.prototype.forEach.call(row.cells, function (cell) { if (i) cell.style.top = offset + "px"; });
      offset += heights[i];
    });
  }
  function stackHeads(root) {
    $$("table.data thead", root || document).forEach(function (head) { if (head.rows.length > 1) stackHead(head); });
  }
  stackHeads();
  window.addEventListener("resize", function () { stackHeads(); });
  document.addEventListener("relowisa:content", function (e) { stackHeads(e.detail && e.detail.root); });
  document.addEventListener("scroll", function (e) {
    if (!e.target || e.target.nodeType !== 1) return;
    var head = e.target.querySelector("table.data thead");
    if (head && head.rows.length > 1) stackHead(head);
  }, true);

  function ticks(root, name) {
    return $$('input[type="checkbox"]', root).filter(function (box) { return box.name === name; });
  }
  function tally(root, name) {
    var boxes = ticks(root, name);
    var on = boxes.filter(function (box) { return box.checked; }).length;
    $$("[data-check-all]", root).forEach(function (head) {
      if (head.getAttribute("data-check-all") !== name) return;
      head.checked = boxes.length > 0 && on === boxes.length;
      head.indeterminate = on > 0 && on < boxes.length;
    });
    $$("[data-check-count]", root).forEach(function (count) {
      if (count.getAttribute("data-check-count") === name) count.textContent = String(on);
    });
  }
  function talliesInit(root) {
    $$("[data-check-all]", root || document).forEach(function (head) {
      tally(head.form || document, head.getAttribute("data-check-all"));
    });
  }
  document.addEventListener("change", function (e) {
    var box = e.target;
    if (!box || box.type !== "checkbox") return;
    var root = box.form || document;
    var name = box.getAttribute("data-check-all");
    if (name) {
      ticks(root, name).forEach(function (one) { if (!one.disabled) one.checked = box.checked; });
      tally(root, name);
    } else if (box.name && $$("[data-check-all]", root).some(function (head) { return head.getAttribute("data-check-all") === box.name; })) {
      tally(root, box.name);
    }
  });
  talliesInit();
  document.addEventListener("relowisa:content", function (e) { talliesInit(e.detail && e.detail.root); });
  document.addEventListener("keydown", function (e) {
    if (e.key !== "Enter" && e.key !== " ") return;
    var th = e.target.closest && e.target.closest("table[data-table] th.sortable");
    if (!th) return;
    e.preventDefault();
    sortBy(th);
  });
  document.addEventListener("click", function (e) {
    var th = e.target.closest("table[data-table] th.sortable");
    if (th) {
      sortBy(th);
      return;
    }
    var exp = e.target.closest("[data-export-csv]");
    if (exp) {
      var tbl = document.querySelector(exp.getAttribute("data-export-csv"));
      if (!tbl) return;
      var lines = [];
      $$("tr", tbl).forEach(function (tr) {
        if (tr.style.display === "none" || tr.classList.contains("filter-row")) return;
        var cells = $$("th,td", tr).filter(function (c) { return !c.hasAttribute("data-no-export"); }).map(function (c) {
          return '"' + (c.getAttribute("data-value") || c.textContent).replace(/\s+/g, " ").trim().replace(/"/g, '""') + '"';
        });
        if (cells.length) lines.push(cells.join(";"));
      });
      var blob = new Blob(["﻿" + lines.join("\r\n")], { type: "text/csv;charset=utf-8" });
      var a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = (exp.getAttribute("data-filename") || "export") + ".csv";
      document.body.appendChild(a); a.click(); a.remove();
    }
  });
  document.addEventListener("input", function (e) {
    var box = e.target.closest("[data-table-filter]");
    if (!box) return;
    var table = document.querySelector(box.getAttribute("data-table-filter"));
    var q = box.value.toLowerCase(), shown = 0;
    $$("tbody tr", table).forEach(function (tr) {
      var ok = tr.textContent.toLowerCase().indexOf(q) !== -1;
      tr.style.display = ok ? "" : "none";
      if (ok) shown++;
    });
    var counter = document.querySelector(box.getAttribute("data-counter") || "#none");
    if (counter) counter.textContent = shown;
  });

  window.relowisa = { $: $, $$: $$ };
})();
