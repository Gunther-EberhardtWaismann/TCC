(function () {
  var T = window.T || function (s) { return s; };
  var root = document.getElementById("seq");
  var raw = document.getElementById("seq-data");
  if (!root || !raw) return;
  var data = JSON.parse(raw.textContent);
  var cards = data.cards, fields = {}, selectedId = null, selectedField = null;
  data.fields.forEach(function (f) { fields[f.n] = f; });
  var pop = document.getElementById("vk-pop"), detail = document.getElementById("seq-detail"), clear = document.getElementById("seq-clear");
  var locale = window.LOCALE || "en-GB";
  var num = function (v, d) { return Number(v).toLocaleString(locale, { maximumFractionDigits: d == null ? 0 : d }); };
  var el = function (tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };
  var COLORS = { R: "#ffff00", E: "#ffb3d9", D: "#ffff00" };
  var UNSET = "–";

  function values(c) {
    return {
      1: c.pn, 2: c.d, 3: T("Loop") + " " + c.l + " · " + (c.m || UNSET), 4: c.cli || UNSET, 5: num(c.q), 6: "PC", 7: UNSET, 8: c.n + "/" + c.k,
      9: UNSET, 10: num(c.k), 11: UNSET, 12: c.cl === "E" ? "E" : "R", 14: window.relowisaDates ? window.relowisaDates.format(data.today) : data.today, 15: c.bc,
      16: T("Stock") + " " + num(c.st) + " · " + (c.ndf || UNSET), 17: c.ndf || UNSET
    };
  }

  function vda(c, interactive) {
    var v = values(c), box = el("div", "vda");
    box.style.setProperty("--vda-color", COLORS[c.cl] || COLORS.R);
    var main = el("div", "vda-main");
    function cell(n, width, colored, big) {
      var f = fields[n], d = el("div", "vda-cell" + (colored ? " col" : "")); d.style.width = width + "%"; d.dataset.field = n;
      d.appendChild(el("span", "vda-lab", "(" + n + ") " + (f ? f.label : "")));
      if (n === 15) { var bc = el("div", "vda-bc"); bc.appendChild(el("div", "vda-bars")); bc.appendChild(el("span", "vda-val", "*" + v[15] + "*")); d.appendChild(bc); }
      else d.appendChild(el("span", "vda-val" + (big ? " big" : ""), String(v[n])));
      if (interactive) { d.tabIndex = 0; d.setAttribute("role", "button"); if (selectedField === n) d.classList.add("sel"); }
      return d;
    }
    function row(h, parts) { var r = el("div", "vda-row"); r.style.height = h + "%"; parts.forEach(function (p) { r.appendChild(p); }); return r; }
    var head = el("div", "vda-cell col h1", "Flowboard"); head.style.width = "81.25%"; head.dataset.field = "";
    var head2 = el("div", "vda-cell h2", "Flowboard"); head2.style.width = "18.75%"; head2.dataset.field = "";
    main.appendChild(row(11.11, [head, head2]));
    main.appendChild(row(16.67, [cell(1, 37.5, true, true), cell(2, 43.75, true), cell(11, 18.75)]));
    main.appendChild(row(16.67, [cell(3, 37.5), cell(4, 43.75), cell(12, 18.75)]));
    main.appendChild(row(16.67, [cell(5, 25, false, true), cell(6, 12.5), cell(7, 43.75), cell(9, 18.75)]));
    var last = el("div", "vda-row"); last.style.height = "38.89%";
    var right = el("div"); right.style.cssText = "width:68.75%;display:flex;flex-direction:column;min-width:0";
    var top = el("div", "vda-row"); top.style.height = "57.14%"; top.appendChild(cell(15, 100));
    var bottom = el("div", "vda-row"); bottom.style.height = "42.86%";
    [cell(17, 36.36), cell(8, 18.18), cell(10, 18.18), cell(14, 27.28)].forEach(function (x) { bottom.appendChild(x); });
    right.appendChild(top); right.appendChild(bottom);
    last.appendChild(cell(16, 31.25)); last.appendChild(right);
    main.appendChild(last);
    box.appendChild(main);
    box.appendChild(el("div", "vda-vert", c.pn));
    return box;
  }

  root.querySelectorAll(".vk").forEach(function (b) {
    var c = cards[b.dataset.id], holder = b.querySelector(".vk-card"); if (c && holder) holder.appendChild(vda(c, false));
  });

  function same(pn, on) {
    root.querySelectorAll(".vk").forEach(function (b) { b.classList.toggle("same", on && b.dataset.pn === pn); });
    root.classList.toggle("has-focus", on);
  }
  function restoreFocus() { if (selectedId != null) same(cards[selectedId].pn, true); else same("", false); }

  function showPop(btn) {
    var c = cards[btn.dataset.id]; if (!c) return;
    pop.innerHTML = ""; pop.appendChild(vda(c, false));
    var line = el("div"); line.appendChild(el("strong", "", (data.status[c.s] || c.s))); line.appendChild(el("span", "", " · " + (c.ndf || UNSET) + (c.due && c.due !== "—" ? " (" + c.due + ")" : "") + " · " + T("Stock") + " " + num(c.st)));
    if (c.dt) line.appendChild(el("span", "", " · " + T("Disc") + " " + c.dt));
    pop.appendChild(line); pop.hidden = false;
    var r = btn.getBoundingClientRect(), w = pop.offsetWidth, h = pop.offsetHeight;
    var x = Math.min(Math.max(8, r.left + r.width / 2 - w / 2), window.innerWidth - w - 8);
    var y = r.bottom + 8; if (y + h > window.innerHeight - 8) y = Math.max(8, r.top - h - 8);
    pop.style.left = x + "px"; pop.style.top = y + "px";
  }
  function hidePop() { pop.hidden = true; }

  root.addEventListener("mouseover", function (e) { var b = e.target.closest(".vk"); if (b) { same(b.dataset.pn, true); showPop(b); } });
  root.addEventListener("mouseout", function (e) { var b = e.target.closest(".vk"); if (b && !b.contains(e.relatedTarget)) { hidePop(); restoreFocus(); } });
  root.addEventListener("focusin", function (e) { var b = e.target.closest(".vk"); if (b) { same(b.dataset.pn, true); showPop(b); } });
  root.addEventListener("focusout", function (e) { if (e.target.closest(".vk")) { hidePop(); restoreFocus(); } });
  root.addEventListener("click", function (e) { var b = e.target.closest(".vk"); if (b) select(b.dataset.id); });
  root.addEventListener("keydown", function (e) {
    var b = e.target.closest(".vk"); if (!b) return;
    var scope = b.closest(".chute") || b.closest(".rail"), rev = !!b.closest(".rail.rev"), all = Array.prototype.slice.call(scope.querySelectorAll(".vk")), i = all.indexOf(b), n = null;
    if (e.key === "ArrowRight") n = all[rev ? i - 1 : i + 1]; else if (e.key === "ArrowLeft") n = all[rev ? i + 1 : i - 1]; else if (e.key === "Home") n = all[0]; else if (e.key === "End") n = all[all.length - 1];
    if (n) { e.preventDefault(); n.focus(); }
  });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape") unselect(); });
  clear.addEventListener("click", unselect);

  var shape = data.shape || {};
  var dnd = !!data.dnd, ROW = shape.row || 12, MAX = shape.box || 5, msg = document.getElementById("seq-msg"), msgTimer = null, dragId = null;
  var SHARE_MSG = T("A box holds at most {count} cards.").replace("{count}", MAX);
  function say(text) { if (!msg) return; msg.textContent = text; msg.hidden = false; clearTimeout(msgTimer); msgTimer = setTimeout(function () { msg.hidden = true; }, 5000); }
  function areaEl(id) { var b = root.querySelector('.vk[data-id="' + id + '"]'); return b ? b.closest("[data-area]") : null; }
  function trays(area) { return Array.prototype.slice.call(area.querySelectorAll(".tray")); }
  function trayOf(area, zone) { return trays(area).filter(function (t) { return "r" + t.dataset.loop === zone; })[0] || null; }
  function boxIds(li) { return Array.prototype.map.call(li.querySelectorAll(".vk"), function (b) { return b.dataset.id; }); }
  function readState(area) {
    var st = { z: { mail: [] }, ramps: [] };
    trays(area).forEach(function (t) {
      var k = "r" + t.dataset.loop; st.ramps.push(k); st.z[k] = [];
      t.querySelectorAll("li.slot").forEach(function (li) { var ids = boxIds(li); if (ids.length) st.z[k].push(ids); });
    });
    area.querySelectorAll(".queue li.slot").forEach(function (li) { var ids = boxIds(li); if (ids.length) st.z.mail.push(ids); });
    return st;
  }
  function canJoin(box) { return box.length < MAX; }
  function render(area, st) {
    var nodes = {}; area.querySelectorAll(".vk").forEach(function (b) { nodes[b.dataset.id] = b; });
    var boardEl = root.querySelector(".board"); if (boardEl) boardEl.classList.add("settled");
    function slot(ids, extra) {
      var li = el("li", "slot" + extra); ids.forEach(function (id) { if (nodes[id]) li.appendChild(nodes[id]); });
      if (ids.length > 1) {
        li.classList.add("multi", "n" + ids.length);
        var cnt = el("span", "box-count", "×" + ids.length); cnt.title = T("Cards in this box"); li.appendChild(cnt);
      }
      return li;
    }
    trays(area).forEach(function (ol) {
      var boxes = st.z["r" + ol.dataset.loop] || [];
      ol.querySelectorAll("li.slot").forEach(function (li) { li.remove(); });
      for (var i = 0; i < ROW; i++) {
        var zone = " " + (i === 0 ? "zone-min" : (i === ROW - 1 ? "zone-max" : "zone-ok"));
        ol.appendChild(i < boxes.length ? slot(boxes[i], zone) : el("li", "slot empty" + zone));
      }
      var row = ol.closest(".board-row"), cnt = row && row.querySelector("[data-ramp-count]");
      if (cnt) cnt.textContent = boxes.reduce(function (n, b) { return n + b.length; }, 0) + " " + T("cards on the ramp");
    });
    var q = area.querySelector(".queue");
    q.innerHTML = "";
    st.z.mail.forEach(function (ids) { q.appendChild(slot(ids, "")); });
    if (!st.z.mail.length) q.appendChild(el("li", "mail-hint", T("Empty: drag cards here to park them.")));
    var mc = area.querySelector("[data-mail-count]"); if (mc) mc.textContent = st.z.mail.length + " " + T("in the mailbox");
    area.querySelectorAll(".vk").forEach(function (b) { b.draggable = dnd && !area.hasAttribute("data-readonly"); });
    refreshArea(area); refreshBox(); flagLanded();
  }
  var lastMoved = null;
  function flagLanded() {
    if (lastMoved == null) return;
    var li = boxOf(lastMoved); lastMoved = null;
    if (!li) return;
    li.classList.remove("landed"); void li.offsetWidth; li.classList.add("landed");
    setTimeout(function () { li.classList.remove("landed"); }, 700);
  }
  function commit(area, st) {
    if (area.hasAttribute("data-readonly")) { say(T("You cannot rearrange loops of other product families.")); return; }
    var prev = readState(area);
    render(area, st);
    var keys = function (list) { return list.map(function (box) { return box.map(function (id) { return cards[id].key; }); }); };
    var ramps = {}; st.ramps.forEach(function (k) { ramps[k.slice(1)] = keys(st.z[k]); });
    fetch("/sequencing/board", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({
      family: area.dataset.family, month: data.month, ramps: ramps, mailbox: keys(st.z.mail) }) })
      .then(function (r) { return r.json().then(function (j) { return [r.ok, j]; }); })
      .then(function (res) {
        if (res[0]) { var rb = area.querySelector("[data-reset]"); if (rb) rb.hidden = false; return; }
        render(area, prev); say((res[1] && res[1].error) || T("The arrangement could not be saved."));
      })
      .catch(function () { render(area, prev); say(T("The arrangement could not be saved.")); });
  }
  function without(st, sid) {
    Object.keys(st.z).forEach(function (z) { st.z[z] = st.z[z].map(function (b) { return b.filter(function (x) { return x !== sid; }); }).filter(function (b) { return b.length; }); });
  }
  function settle(st) {
    st.ramps.forEach(function (k) {
      if (st.z[k].length > ROW) { st.z.mail = st.z[k].splice(ROW).concat(st.z.mail); say(T("The ramp has {count} boxes; the last box moved to the kanban mailbox.").replace("{count}", ROW)); }
    });
    return st;
  }
  function locate(st, id) {
    var keys = Object.keys(st.z);
    for (var z = 0; z < keys.length; z++) for (var i = 0; i < st.z[keys[z]].length; i++) if (st.z[keys[z]][i].indexOf(String(id)) >= 0) return { z: keys[z], i: i };
    return null;
  }
  function homeRamp(st, id) {
    var at = locate(st, id); if (at && at.z !== "mail") return at.z;
    var own = "r" + cards[id].l; return st.ramps.indexOf(own) >= 0 ? own : st.ramps[0];
  }
  function fits(id, area, zone) {
    if (!zone || zone === "mail") return true;
    var r = (data.rules || {})[area.dataset.family], info = r && r[zone.slice(1)], c = cards[id];
    if (!info || !c) return true;
    var nom = Number(c.nom) || 0;
    if (nom && info.sizes.length && info.sizes.indexOf(nom) < 0)
      return T("Machine") + " " + info.code + " " + T("does not run the nominal size") + " " + nom + " (" + c.pn + ").";
    if (info.tags.length && c.sub && c.sub.length && !c.sub.some(function (t) { return info.tags.indexOf(t) >= 0; }))
      return T("Machine") + " " + info.code + " " + T("does not run the subcategory") + " " + c.sub.join("/") + " (" + c.pn + ").";
    return true;
  }
  function place(id, targetBox, mode, zone) {
    var area = areaEl(id); if (!area) return;
    var sid = String(id), st = readState(area); lastMoved = sid;
    var z = zone && st.z[zone] ? zone : (zone === "ramp" || !zone ? homeRamp(st, sid) : "mail");
    if (targetBox) { var at = locate(st, targetBox[0]); if (at) z = at.z; }
    if (!z || !st.z[z]) return;
    var ok = fits(sid, area, z); if (ok !== true) { lastMoved = null; say(ok); return; }
    without(st, sid);
    var list = st.z[z], target = targetBox ? list.filter(function (b) { return b.indexOf(targetBox[0]) >= 0; })[0] : null;
    if (mode === "join" && target) target.push(sid);
    else if (target) list.splice(list.indexOf(target) + (mode === "after" ? 1 : 0), 0, [sid]);
    else list.push([sid]);
    commit(area, settle(st));
  }
  function moveBy(id, delta) {
    var area = areaEl(id); if (!area) return;
    var st = readState(area), at = locate(st, id); if (!at) return; lastMoved = String(id);
    var list = st.z[at.z], box = list[at.i], sid = String(id);
    if (box.length > 1) { list[at.i] = box.filter(function (x) { return x !== sid; }); list.splice(delta < 0 ? at.i : at.i + 1, 0, [sid]); }
    else if (list[at.i + delta]) { var t = list[at.i]; list[at.i] = list[at.i + delta]; list[at.i + delta] = t; }
    else if (at.z !== "mail" && delta > 0) { list.splice(at.i, 1); st.z.mail.unshift([sid]); }
    else if (at.z === "mail" && delta < 0) {
      var hz = homeRamp(st, sid), r = st.z[hz]; if (!r) return;
      var why = fits(sid, area, hz); if (why !== true) { say(why); return; }
      if (r.length < ROW) { list.splice(at.i, 1); r.push([sid]); }
      else { var last = r.pop(); list.splice(at.i, 1, last); r.push([sid]); }
    } else return;
    commit(area, settle(st));
    var again = root.querySelector('.vk[data-id="' + id + '"]'); if (again) again.focus();
  }
  function sendTo(id, zone) { place(id, null, "end", zone); }
  function shareWithPrevious(id) {
    var area = areaEl(id), st = readState(area), at = locate(st, id);
    var prev = at && st.z[at.z][at.i - 1];
    if (!prev || !canJoin(prev, id)) { say(SHARE_MSG); return; }
    place(id, prev, "join");
  }
  function dropMode(li, e) {
    var ids = boxIds(li);
    if (!ids.length) return "end";
    if (ids.indexOf(dragId) >= 0) return "no";
    var r = li.getBoundingClientRect(), rev = !!li.closest(".rail.rev"), fx = (e.clientX - r.left) / r.width;
    var joinable = canJoin(ids, dragId);
    if (e.shiftKey) return joinable ? "join" : "no";
    if (joinable && fx > .3 && fx < .7) return "join";
    var exitSide = rev ? fx > .5 : fx < .5;
    return exitSide ? "before" : "after";
  }
  function zoneAt(target) {
    if (!target.closest) return null;
    if (target.closest(".queue-wrap") || target.closest(".mail-row")) return "mail";
    var row = target.closest(".board-row"), t = row && row.querySelector(".tray");
    return t ? "r" + t.dataset.loop : null;
  }
  function zoneEl(area, zone) { return zone === "mail" ? area.querySelector(".queue") : trayOf(area, zone); }
  function clearMarks() { root.querySelectorAll(".drop-before,.drop-after,.drop-join,.drop-no,.drop-end").forEach(function (x) { x.classList.remove("drop-before", "drop-after", "drop-join", "drop-no", "drop-end"); }); }
  if (dnd) {
    root.querySelectorAll("[data-area]:not([data-readonly]) .vk").forEach(function (b) { b.draggable = true; });
    root.addEventListener("dragstart", function (e) {
      var b = e.target.closest && e.target.closest(".vk"); if (!b || !b.closest("[data-area]")) return;
      if (b.closest("[data-readonly]")) { e.preventDefault(); return; }
      dragId = b.dataset.id; e.dataTransfer.effectAllowed = "move"; e.dataTransfer.setData("text/plain", dragId);
      b.classList.add("dragging"); hidePop();
      var area = b.closest("[data-area]");
      trays(area).forEach(function (t) { if (fits(dragId, area, "r" + t.dataset.loop) !== true) t.closest(".board-row").classList.add("cant-take"); });
    });
    root.addEventListener("dragend", function () {
      dragId = null; clearMarks();
      root.querySelectorAll(".dragging").forEach(function (x) { x.classList.remove("dragging"); });
      root.querySelectorAll(".cant-take").forEach(function (x) { x.classList.remove("cant-take"); });
    });
    root.addEventListener("dragover", function (e) {
      if (dragId == null) return;
      var area = e.target.closest && e.target.closest("[data-area]"); if (!area || area !== areaEl(dragId)) return;
      var zone = zoneAt(e.target); if (!zone) return;
      var li = e.target.closest("li.slot"); clearMarks();
      if (fits(dragId, area, zone) !== true) { var no = li || zoneEl(area, zone); if (no) no.classList.add("drop-no"); e.dataTransfer.dropEffect = "none"; return; }
      var mode = li ? dropMode(li, e) : "end";
      if (mode === "no") { if (li) li.classList.add("drop-no"); e.dataTransfer.dropEffect = "none"; return; }
      e.preventDefault(); e.dataTransfer.dropEffect = "move";
      if (mode === "end") { var ze = zoneEl(area, zone); if (ze) ze.classList.add("drop-end"); }
      else li.classList.add("drop-" + mode);
    });
    root.addEventListener("dragleave", function (e) { if (!root.contains(e.relatedTarget)) clearMarks(); });
    root.addEventListener("drop", function (e) {
      if (dragId == null) return;
      var area = e.target.closest && e.target.closest("[data-area]"); if (!area || area !== areaEl(dragId)) return;
      var zone = zoneAt(e.target); if (!zone) return;
      e.preventDefault();
      var why = fits(dragId, area, zone); if (why !== true) { clearMarks(); dragId = null; say(why); return; }
      var li = e.target.closest("li.slot"), mode = li ? dropMode(li, e) : "end", id = dragId;
      clearMarks(); dragId = null;
      if (mode === "no") { if (li && e.shiftKey) say(SHARE_MSG); return; }
      var ids = li ? boxIds(li) : [];
      place(id, ids.length ? ids : null, mode, zone);
    });
    root.querySelectorAll("[data-reset]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var area = btn.closest("[data-area]");
        window.relowisaConfirm(T("Send every card of this family back to the kanban mailbox?"), { ok: T("Send to the kanban mailbox") }).then(function (yes) {
          if (!yes) return;
          fetch("/sequencing/board/reset", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ family: area.dataset.family, month: data.month }) })
            .then(function () { window.location.reload(); });
        });
      });
    });
  } else { var help = document.getElementById("seq-dnd-help"); if (help) help.hidden = true; }

  root.querySelectorAll(".mail-row .queue").forEach(function (q) {
    q.addEventListener("wheel", function (e) {
      if (e.shiftKey || Math.abs(e.deltaX) > Math.abs(e.deltaY) || q.scrollWidth <= q.clientWidth) return;
      var max = q.scrollWidth - q.clientWidth;
      if ((e.deltaY < 0 && q.scrollLeft <= 0) || (e.deltaY > 0 && q.scrollLeft >= max)) return;
      q.scrollLeft += e.deltaY; e.preventDefault();
    }, { passive: false });
    q.addEventListener("dragover", function (e) {
      var r = q.getBoundingClientRect(), edge = Math.min(80, r.width / 5);
      if (e.clientX < r.left + edge) q.scrollLeft -= 18; else if (e.clientX > r.right - edge) q.scrollLeft += 18;
    });
  });

  function setupMinutes(machine, from, to) { var t = (data.setups || {})[machine]; return t && t[from + ">" + to] != null ? t[from + ">" + to] : null; }
  function setupPlan(scope) {
    var plan = [], list = scope.matches && scope.matches(".tray") ? [scope] : trays(scope);
    list.forEach(function (tray) {
      var last = 0, mc = tray.dataset.mc || "";
      tray.querySelectorAll("li.slot").forEach(function (li) {
        var items = [];
        Array.prototype.forEach.call(li.querySelectorAll(".vk"), function (b) {
          var c = cards[b.dataset.id], nom = Number(c.nom) || 0, m = mc || c.mc; if (!nom || !m) return;
          if (last && last !== nom) items.push({ id: b.dataset.id, mc: m, from: last, to: nom, min: setupMinutes(m, last, nom) });
          last = nom;
        });
        plan.push({ li: li, items: items });
      });
    });
    return plan;
  }
  function setupText(x) { return x.mc + ": " + x.from + " → " + x.to + (x.min != null ? " · " + num(x.min) + " min" : ""); }
  function decorate(area) {
    trays(area).concat(Array.prototype.slice.call(area.querySelectorAll(".queue"))).forEach(function (zone) {
      var n = 0;
      zone.querySelectorAll("li.slot:not(.empty)").forEach(function (li) {
        var bs = li.querySelectorAll(".vk"), first = n + 1; li.style.setProperty("--s", Math.min(n, 24));
        Array.prototype.forEach.call(bs, function (b, i) {
          n++; b.style.setProperty("--i", i); b.dataset.ord = n;
          var tag = b.querySelector(".vk-ord"); if (!tag) { tag = el("i", "vk-ord"); tag.setAttribute("aria-hidden", "true"); b.appendChild(tag); }
          tag.textContent = n;
        });
        var no = li.querySelector(".slot-no"); if (!no) { no = el("span", "slot-no"); li.appendChild(no); }
        no.textContent = bs.length > 1 ? "#" + first + "–" + n : "#" + n; no.title = T("Order of the card on the ramp");
      });
    });
  }
  function markSetups(area) {
    if (!area || area.dataset.area !== "chute") return;
    area.querySelectorAll(".setup-mark").forEach(function (m) { m.remove(); });
    var count = 0, minutes = 0;
    trays(area).forEach(function (tray) {
      var c2 = 0, m2 = 0;
      setupPlan(tray).forEach(function (p) {
        var notes = [], mins = 0;
        p.items.forEach(function (x) {
          if (notes.some(function (n) { return n.k === x.mc + x.from + x.to; })) return;
          notes.push({ k: x.mc + x.from + x.to, t: setupText(x) }); mins += x.min || 0;
        });
        if (!notes.length) return;
        c2 += notes.length; m2 += mins;
        var mk = el("i", "setup-mark", mins ? num(mins) + "′" : "S");
        var text = T("Set-up") + " — " + notes.map(function (x) { return x.t; }).join("; ");
        mk.title = text; mk.setAttribute("aria-label", text); p.li.appendChild(mk);
      });
      count += c2; minutes += m2;
      var row = tray.closest(".board-row"), chip = row && row.querySelector("[data-setups]");
      if (chip) { chip.hidden = !c2; chip.textContent = T("Set-ups") + " " + c2 + (m2 ? " · " + num(m2) + " min" : ""); }
    });
    area.dataset.setupCount = count; area.dataset.setupMin = minutes;
  }

  var bv = document.getElementById("box-view"), bvSeq = document.getElementById("box-seq"), bvTitle = document.getElementById("box-title"), boxCard = null;
  var STAGES = { pre_machined: "Pre-machined", treated: "Treated", raw: "Raw material", component: "Component", finished: "Finished" };
  function mini(c) { var w = el("div", "bv-card"); w.appendChild(vda(c, false)); return w; }
  function boxOf(id) { var b = root.querySelector('.vk[data-id="' + id + '"]'); return b ? b.closest("li.slot") : null; }
  function openBox(li) {
    if (!bv || !li || li.classList.contains("empty")) return;
    var first = li.querySelector(".vk"); if (!first) return;
    boxCard = first.dataset.id; refreshBox();
  }
  function closeBox() { boxCard = null; refreshBox(); }
  function nextTile(n, compact) {
    var t = el("div", "bv-next"), head = el("div", "bv-nhead");
    head.appendChild(el("span", "bv-tag", T(STAGES[n.stage] || "Component")));
    var a = el("a", "", n.pn); a.href = "/material/" + encodeURIComponent(n.pn); head.appendChild(a);
    t.appendChild(head);
    t.appendChild(el("span", "muted small bv-desc", n.d + (n.dt ? " · " + T("Disc") + " " + n.dt : "")));
    var has = n.ids && n.ids.length;
    t.appendChild(el("span", "small", T("Stock") + " " + num(n.st) + (n.loop ? " · " + T("Loop") + " " + n.loop : "") + (has && !compact ? "" : " · ")));
    if (has && !compact) {
      t.appendChild(mini(cards[n.ids[0]]));
      if (n.n > 1) t.appendChild(el("span", "bv-more muted small", "+" + (n.n - 1) + " " + T(n.n - 1 === 1 ? "card" : "cards")));
    } else if (has) t.lastChild.textContent += n.n + " " + T(n.n === 1 ? "card" : "cards");
    else t.lastChild.textContent += (n.loop ? T("No kanban card needed now.") : T("This material is not in a kanban loop."));
    return t;
  }
  function downBlock(c, compact) {
    var wrap = el("div", "bv-downs"), items = (data.down || {})[c.pn] || [], more = (data.downMore || {})[c.pn] || 0;
    var cap = el("div", "bv-dcap"); cap.appendChild(el("b", "", T("BoM down")));
    var all = el("a", "", T("Open the BoM")); all.href = "/bom?direction=down&material=" + encodeURIComponent(c.pn); cap.appendChild(all);
    wrap.appendChild(cap);
    if (!items.length) { wrap.appendChild(el("span", "muted small", T("No components under this material in the BoM."))); return wrap; }
    items.forEach(function (n) {
      wrap.appendChild(el("span", "bv-down", "↓"));
      var tile = nextTile(n, compact); tile.classList.add("bv-l" + Math.min(n.lv, 3)); wrap.appendChild(tile);
    });
    if (more) wrap.appendChild(el("span", "muted small", "+" + more + " " + T("more components")));
    return wrap;
  }
  function refreshBox() {
    if (!bv) return;
    root.querySelectorAll("li.slot.box-open").forEach(function (x) { x.classList.remove("box-open"); });
    var li = boxCard != null ? boxOf(boxCard) : null;
    if (!li) { boxCard = null; bv.hidden = true; return; }
    li.classList.add("box-open"); bv.hidden = false;
    var ids = boxIds(li), tray = li.closest(".tray"), inRamp = !!tray;
    var plan = inRamp ? setupPlan(tray) : [], mine = null;
    plan.forEach(function (p) { if (p.li === li) mine = p; });
    bvTitle.textContent = T("Box") + " · " + ids.length + " " + T(ids.length === 1 ? "card" : "cards") + (inRamp ? "" : " · " + T("Kanban mailbox"));
    bvSeq.innerHTML = "";
    ids.forEach(function (id, i) {
      var c = cards[id], x = null;
      (mine ? mine.items : []).forEach(function (it) { if (it.id === id) x = it; });
      var item = el("div", "bv-item");
      var head = el("div", "bv-head"); head.appendChild(el("b", "bv-no", String(i + 1))); var vb = root.querySelector('.vk[data-id="' + id + '"]'); head.appendChild(el("span", "", c.pn + (c.dt ? " · " + T("Disc") + " " + c.dt : "") + (c.nom ? " · " + T("Nominal size") + " " + c.nom : "") + (c.aap ? " · " + T("AAP") + " " + c.aap : "") + (vb && vb.dataset.ord ? " · " + T("Ramp order") + " #" + vb.dataset.ord : "")));
      var chip = el("div", "bv-setup" + (x ? " on" : ""), x ? T("Set-up") + " " + setupText(x) : (c.nom ? T("No set-up") : T("Nominal size not set")));
      if (!inRamp) chip.textContent = c.nom ? T("Nominal size") + " " + c.nom : T("Nominal size not set");
      var own = mini(c); own.addEventListener("click", function () { select(id); });
      item.appendChild(head); item.appendChild(chip); item.appendChild(own); item.appendChild(downBlock(c, false));
      bvSeq.appendChild(item);
    });
  }
  if (bv) {
    document.getElementById("box-close").addEventListener("click", closeBox);
    root.addEventListener("click", function (e) { if (e.target.closest(".setup-mark")) return; var li = e.target.closest("li.slot"); if (li && root.contains(li)) openBox(li); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape") closeBox(); });
  }

  var calm = !!(window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches);
  var NEXT_SHOWN = (data.shape && data.shape.next) || 4, SETUPS_SHOWN = 4;
  function refreshArea(area) { decorate(area); markSetups(area); renderSide(area); updateHero(); }

  function renderSide(area) { trays(area).forEach(renderRampSide); }
  function renderRampSide(tray) {
    var row = tray.closest(".board-row"), side = row && row.querySelector("[data-side]"); if (!side) return;
    side.innerHTML = "";
    var vks = Array.prototype.slice.call(tray.querySelectorAll("li.slot:not(.empty) .vk"));
    side.appendChild(el("h4", "", T("Next at the exit")));
    var ol = el("ol", "nx-list");
    vks.slice(0, NEXT_SHOWN).forEach(function (b, i) {
      var c = cards[b.dataset.id]; if (!c) return;
      var li = el("li"), nx = el("button", "nx st-" + c.s); nx.type = "button"; nx.style.setProperty("--n", i); nx.dataset.id = b.dataset.id;
      nx.appendChild(el("span", "nx-ord", b.dataset.ord || String(i + 1)));
      var main = el("span", "nx-main"); main.appendChild(el("b", "", c.pn)); main.appendChild(el("small", "", (c.d || (c.m || UNSET)) + (c.dt ? " · " + c.dt : ""))); nx.appendChild(main);
      var when = el("span", "nx-when", c.ndf || UNSET); when.appendChild(el("small", "", data.status[c.s] || c.s)); nx.appendChild(when);
      nx.addEventListener("click", function () { select(b.dataset.id); });
      nx.addEventListener("mouseenter", function () { same(c.pn, true); });
      nx.addEventListener("mouseleave", restoreFocus);
      li.appendChild(nx); ol.appendChild(li);
    });
    if (!vks.length) ol.appendChild(el("li", "none", T("No cards on the ramp.")));
    side.appendChild(ol);
    if (vks.length > NEXT_SHOWN) side.appendChild(el("p", "none", "+" + (vks.length - NEXT_SHOWN) + " " + T("cards") + " " + T("on the ramp")));
    var plan = setupPlan(tray), list = [];
    plan.forEach(function (p, bi) { p.items.forEach(function (x) { list.push({ x: x, box: bi + 1 }); }); });
    side.appendChild(el("h4", "", T("Set-ups in this sequence")));
    var ul = el("ul", "su-list");
    list.slice(0, SETUPS_SHOWN).forEach(function (r, i) {
      var li = el("li", "su"); li.style.setProperty("--n", i);
      li.appendChild(el("b", "", T("Box") + " " + r.box)); li.appendChild(el("em", "", r.x.mc + " · " + r.x.from + " → " + r.x.to));
      if (r.x.min != null) li.appendChild(el("span", "", num(r.x.min) + " min"));
      ul.appendChild(li);
    });
    if (!list.length) ul.appendChild(el("li", "none", T("No set-ups: the nominal size does not change along the ramp.")));
    side.appendChild(ul);
    if (list.length > SETUPS_SHOWN) side.appendChild(el("p", "none", "+" + (list.length - SETUPS_SHOWN) + " " + T("Set-ups")));
  }

  function updateHero() {
    var out = document.querySelector("[data-hero-setups]"); if (!out) return;
    var count = 0, minutes = 0;
    root.querySelectorAll("[data-area]").forEach(function (a) { count += Number(a.dataset.setupCount) || 0; minutes += Number(a.dataset.setupMin) || 0; });
    out.textContent = num(count);
    if (minutes) out.appendChild(el("small", "", num(minutes) + " min"));
  }

  var filt = { q: "", st: {} }, qInput = document.getElementById("seq-q"), hitsEl = document.getElementById("seq-hits"), resetBtn = document.getElementById("seq-reset");
  function plain(v) { return String(v == null ? "" : v).toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, ""); }
  function applyFilter() {
    var q = plain(filt.q).trim(), sts = Object.keys(filt.st).filter(function (k) { return filt.st[k]; }), active = !!q || sts.length > 0, hits = 0, total = 0;
    root.classList.toggle("filtering", active);
    root.querySelectorAll(".vk").forEach(function (b) {
      var c = cards[b.dataset.id]; if (!c) return; total++;
      var ok = (!sts.length || sts.indexOf(c.s) >= 0) && (!q || plain(c.pn + " " + c.d + " " + (c.m || "") + " " + (c.cli || "") + " " + (c.dt || "") + " " + (c.aap || "")).indexOf(q) >= 0);
      b.classList.toggle("dim", active && !ok); b.classList.toggle("hit", !!q && ok); if (active && ok) hits++;
    });
    root.querySelectorAll(".board-row").forEach(function (r) {
      r.classList.toggle("empty-hit", active && !r.querySelector(".vk:not(.dim)"));
      if (q) r.querySelectorAll(".lane-more").forEach(function (d) { if (d.querySelector(".vk.hit")) d.open = true; });
    });
    document.querySelectorAll("[data-st]").forEach(function (b) { b.setAttribute("aria-pressed", filt.st[b.dataset.st] ? "true" : "false"); });
    var bar = document.querySelector(".hbar"); if (bar) bar.classList.toggle("filtering", sts.length > 0);
    if (hitsEl) { hitsEl.hidden = !active; hitsEl.textContent = T("Matches") + " " + num(hits) + " / " + num(total); }
    if (resetBtn) resetBtn.hidden = !active;
  }
  document.addEventListener("click", function (e) {
    var b = e.target.closest && e.target.closest("[data-st]"); if (!b || b.disabled) return;
    filt.st[b.dataset.st] = !filt.st[b.dataset.st]; applyFilter();
  });
  if (qInput) {
    qInput.addEventListener("input", function () { filt.q = qInput.value; applyFilter(); });
    qInput.addEventListener("keydown", function (e) { if (e.key === "Escape") { if (qInput.value) { qInput.value = ""; filt.q = ""; applyFilter(); } qInput.blur(); e.stopPropagation(); } });
    document.addEventListener("keydown", function (e) {
      if (e.key !== "/" || e.ctrlKey || e.metaKey || e.altKey) return;
      var t = e.target; if (t && (/^(input|textarea|select)$/i.test(t.tagName) || t.isContentEditable)) return;
      e.preventDefault(); qInput.focus(); qInput.select();
    });
  }
  if (resetBtn) resetBtn.addEventListener("click", function () { filt = { q: "", st: {} }; if (qInput) qInput.value = ""; applyFilter(); });

  root.querySelectorAll("[data-area]").forEach(function (a) { refreshArea(a); });
  root.querySelectorAll(".board-row").forEach(function (r, i) { r.style.setProperty("--lane", Math.min(i, 6)); });

  var pills = Array.prototype.slice.call(document.querySelectorAll(".lpill")), rows = Array.prototype.slice.call(root.querySelectorAll(".board-row")), spyBusy = false;
  function spy() {
    spyBusy = false;
    var line = window.innerHeight * .34, cur = null;
    rows.forEach(function (r) { var b = r.getBoundingClientRect(); if (b.top <= line && b.bottom > line) cur = r; });
    if (!cur) cur = rows.filter(function (r) { return r.getBoundingClientRect().top > line; })[0] || rows[rows.length - 1];
    rows.forEach(function (r) { r.classList.toggle("in-view", rows.length > 1 && r === cur); });
    var fam = cur && cur.closest(".family-board");
    pills.forEach(function (p) {
      var on = !!fam && p.dataset.lane === fam.id;
      if (on && !p.classList.contains("active")) { var nav = p.parentNode; nav.scrollLeft = p.offsetLeft - nav.clientWidth / 2 + p.offsetWidth / 2; }
      p.classList.toggle("active", on);
      if (on) p.setAttribute("aria-current", "true"); else p.removeAttribute("aria-current");
    });
  }
  if (rows.length) {
    var kick = function () { if (!spyBusy) { spyBusy = true; requestAnimationFrame(spy); } };
    window.addEventListener("scroll", kick, { passive: true }); window.addEventListener("resize", kick); spy();
  }
  pills.forEach(function (p) {
    p.addEventListener("click", function (e) {
      var r = document.getElementById(p.dataset.lane); if (!r) return;
      e.preventDefault(); r.scrollIntoView({ behavior: calm ? "auto" : "smooth", block: "start" });
    });
  });

  function fact(dl, k, v) { dl.appendChild(el("dt", "", k)); dl.appendChild(el("dd", "", v)); }

  function renderDetail() {
    var c = cards[selectedId]; detail.innerHTML = ""; detail.className = "card-body seq-detail";
    var card = vda(c, true); detail.appendChild(card);
    card.addEventListener("click", function (e) {
      var cellEl = e.target.closest(".vda-cell"); if (!cellEl || !cellEl.dataset.field) return;
      selectedField = Number(cellEl.dataset.field); renderDetail();
    });
    card.addEventListener("keydown", function (e) { if ((e.key === "Enter" || e.key === " ") && e.target.dataset && e.target.dataset.field) { e.preventDefault(); e.target.click(); } });
    var note = el("div", "field-note");
    if (selectedField && fields[selectedField]) {
      var f = fields[selectedField];
      note.appendChild(el("strong", "", "(" + f.n + ") " + f.label)); note.appendChild(el("div", "", f.text));
      note.appendChild(el("div", "muted small", f.req + " · " + T("Characters") + ": " + f.chars));
    } else note.textContent = T("Click a field of the card to read its guideline.");
    detail.appendChild(note);
    var dl = el("dl", "facts");
    fact(dl, T("Status"), data.status[c.s] || c.s);
    fact(dl, T("Need date"), (c.ndf || UNSET) + (c.due && c.due !== "—" ? " · " + c.due : ""));
    fact(dl, T("Quantity on date"), c.nd ? num(c.qd) : UNSET);
    fact(dl, T("Stock"), num(c.st));
    if (c.sw > 0) {
      fact(dl, T("Own stock"), num(c.so));
      fact(dl, T("WIP (next levels)"), num(c.sw) + " (" + c.sc.filter(function (x) { return x.p > 0; }).map(function (x) { return x.m + " " + num(x.p); }).join(" + ") + ")");
    }
    fact(dl, T("Nominal size"), c.nom || UNSET);
    if (c.aap) fact(dl, T("AAP"), c.aap);
    if (c.dt) fact(dl, T("Disc series"), c.dt);
    var vkb = root.querySelector('.vk[data-id="' + selectedId + '"]'); fact(dl, T("Position on the ramp"), "#" + (vkb && vkb.dataset.ord ? vkb.dataset.ord : c.pos));
    fact(dl, T("Takt time (min/pc)"), num(c.tk, 1));
    fact(dl, T("RTloop (min)"), num(c.rt, 0));
    detail.appendChild(dl);
    var fm = el("div", "formula"); fm.setAttribute("aria-label", "K = RE + LO + WI + SA");
    [["RE", c.re], ["LO", c.lo], ["WI", c.wi], ["SA", c.sa]].forEach(function (p) { var s = el("span"); s.appendChild(document.createTextNode(p[0] + " ")); s.appendChild(el("b", "", num(p[1], 2))); fm.appendChild(s); });
    var k = el("span"); k.appendChild(document.createTextNode("K ")); k.appendChild(el("b", "", String(c.k))); fm.appendChild(k);
    detail.appendChild(fm);
    detail.appendChild(downBlock(c, true));
    var actions = el("div"); actions.style.cssText = "display:flex;gap:.5rem;flex-wrap:wrap";
    var copy = el("button", "btn sm", T("Copy barcode")); copy.type = "button";
    copy.addEventListener("click", function () {
      var done = function () { copy.textContent = T("Copied"); setTimeout(function () { copy.textContent = T("Copy barcode"); }, 1500); };
      if (navigator.clipboard) navigator.clipboard.writeText(c.bc).then(done, function () {}); else { var t = el("textarea"); t.value = c.bc; document.body.appendChild(t); t.select(); try { document.execCommand("copy"); done(); } catch (x) {} t.remove(); }
    });
    var mat = el("a", "btn sm", T("Open material")); mat.href = "/material/" + encodeURIComponent(c.pn);
    actions.appendChild(copy); actions.appendChild(mat);
    if (dnd && areaEl(selectedId)) {
      var box = root.querySelector('.vk[data-id="' + selectedId + '"]').closest("li.slot"), mates = box.querySelectorAll(".vk").length;
      if (mates > 1) { var sp = el("button", "btn sm", T("Separate into its own box")); sp.type = "button"; sp.addEventListener("click", function () { moveBy(selectedId, 1); }); actions.appendChild(sp); }
      var sh = el("button", "btn sm", T("Share the box of the previous card")); sh.type = "button"; sh.addEventListener("click", function () { shareWithPrevious(selectedId); }); actions.appendChild(sh);
      var onTray = box.closest(".tray"), fam = areaEl(selectedId);
      if (onTray) { var sd = el("button", "btn sm", T("Send to the kanban mailbox")); sd.type = "button"; sd.addEventListener("click", function () { sendTo(selectedId, "mail"); }); actions.appendChild(sd); }
      trays(fam).forEach(function (t) {
        if (t === onTray || fits(selectedId, fam, "r" + t.dataset.loop) !== true) return;
        var go = el("button", "btn sm", T("Send to the ramp of") + " " + (t.dataset.mc || t.dataset.loop)); go.type = "button";
        go.addEventListener("click", function () { sendTo(selectedId, "r" + t.dataset.loop); }); actions.appendChild(go);
      });
      [["Move toward the exit", -1], ["Move away from the exit", 1]].forEach(function (m) {
        var mb = el("button", "btn sm", T(m[0])); mb.type = "button"; mb.addEventListener("click", function () { moveBy(selectedId, m[1]); }); actions.appendChild(mb);
      });
    }
    detail.appendChild(actions);
  }

  function select(id) {
    selectedId = id; selectedField = null;
    root.querySelectorAll(".vk").forEach(function (b) { b.classList.toggle("selected", b.dataset.id === String(id)); });
    clear.hidden = false; root.classList.add("drawer-open"); renderDetail(); restoreFocus(); hidePop();
  }
  function unselect() {
    if (selectedId == null) return;
    selectedId = null; selectedField = null; clear.hidden = true; root.classList.remove("drawer-open");
    root.querySelectorAll(".vk.selected").forEach(function (b) { b.classList.remove("selected"); });
    detail.className = "card-body"; detail.innerHTML = ""; detail.appendChild(el("p", "muted", T("Select a card on a chute to see the kanban card and how its number of cards was calculated.")));
    restoreFocus();
  }
})();
