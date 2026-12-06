(function () {
  var T = window.T || function (s) { return s; };
  var MAX_BOXES = Infinity;
  function num(v) { try { return Number(v).toLocaleString(document.documentElement.lang || undefined); } catch (e) { return String(v); } }
  function each(nodes, fn) { Array.prototype.forEach.call(nodes, fn); }
  function call(url, body) {
    return fetch(url, { method: "POST", credentials: "same-origin",
                        headers: { "Content-Type": "application/json", "Accept": "application/json" },
                        body: JSON.stringify(body || {}) })
      .then(function (r) {
        return r.json().catch(function () { return {}; }).then(function (j) {
          if (!r.ok) throw new Error((j && j.error) || (T("Request failed:") + " " + r.status));
          return j;
        });
      });
  }
  function go(notice, extra) {
    var url = new URL(window.location.href);
    url.searchParams.set("notice", notice);
    Object.keys(extra || {}).forEach(function (k) { url.searchParams.set(k, extra[k]); });
    window.location.href = url.pathname + url.search;
  }
  function failed(err) { window.relowisaAlert(err.message || T("Not saved: check the connection. Your entries are kept on the screen.")); }

  var maker = document.getElementById("box-maker");
  if (maker) {
    MAX_BOXES = Number(maker.getAttribute("data-max")) || Infinity;
    var create = maker.querySelector("[data-create]"), summary = maker.querySelector("[data-summary]");
    var mixBox = maker.querySelector("[data-mix]"), mixFields = maker.querySelector("[data-mix-fields]");
    var mixPer = maker.querySelector("[data-mix-per-box]"), mixPreview = maker.querySelector("[data-mix-preview]");
    var mixed = function () { return !!(mixBox && mixBox.checked); };
    each(maker.querySelectorAll("[data-per-box]"), function (f) { if (f.disabled) f.dataset.locked = "1"; });
    var groups = function () { return Array.prototype.slice.call(maker.querySelectorAll("tbody[data-material]")); };
    var plan = function (group) {
      var per = parseInt(group.querySelector("[data-per-box]").value, 10) || 0, lines = [], total = 0;
      each(group.querySelectorAll("tr[data-line]"), function (tr) {
        var pick = tr.querySelector("[data-pick]"), qty = tr.querySelector("[data-qty]");
        if (!pick || !pick.checked) return;
        var n = Math.max(0, Math.min(parseInt(qty.value, 10) || 0, parseInt(tr.dataset.left, 10) || 0));
        if (n > 0) { lines.push({ date: tr.dataset.date, type: tr.dataset.type, quantity: n }); total += n; }
      });
      return { material: group.dataset.material, per_box: per > 0 ? per : 0, lines: lines, total: total };
    };
    var preview = function (p) {
      if (!p.total) return "";
      if (!p.per_box) return T("Enter the pieces per box");
      var full = Math.floor(p.total / p.per_box), rest = p.total % p.per_box;
      var parts = (full ? num(full) + " × " + num(p.per_box) : "") + (rest ? (full ? " + " : "") + "1 × " + num(rest) : "");
      var count = full + (rest ? 1 : 0);
      return (count === 1 ? T("1 box") : T("{a} boxes").replace("{a}", num(count))) + " (" + parts + ")";
    };
    var together = function () {
      var plans = groups().map(plan).filter(function (p) { return p.total > 0; });
      var total = plans.reduce(function (sum, p) { return sum + p.total; }, 0);
      var per = parseInt(mixPer && mixPer.value, 10) || 0;
      var size = per > 0 ? per : total;
      return { plans: plans, total: total, per_box: per > 0 ? per : 0, count: total ? Math.ceil(total / size) : 0,
               preview: total ? preview({ total: total, per_box: size }) : "" };
    };
    var refreshMixed = function () {
      var t = together();
      groups().forEach(function (g) {
        var out = g.querySelector("[data-preview]"), per = g.querySelector("[data-per-box]");
        out.textContent = "";
        out.classList.remove("text-negative");
        if (per) per.disabled = true;
        var picks = g.querySelectorAll("[data-pick]:not(:disabled)"), on = g.querySelectorAll("[data-pick]:checked");
        var all = g.querySelector("[data-pick-material]");
        if (all) {
          all.checked = picks.length > 0 && on.length === picks.length;
          all.indeterminate = on.length > 0 && on.length < picks.length;
        }
      });
      if (mixPreview) mixPreview.textContent = t.preview;
      if (!create) return;
      var materials = t.plans.length;
      create.disabled = !t.count || t.count > MAX_BOXES;
      summary.textContent = !materials ? T("Choose the lines to put in boxes.")
        : t.count > MAX_BOXES ? T("At most {count} boxes at a time.").replace("{count}", num(MAX_BOXES))
        : t.count === 1 ? (materials > 1 ? T("1 box with {b} materials will be created.").replace("{b}", num(materials)) : T("1 box will be created."))
        : materials > 1 ? T("{a} boxes will be created, putting {b} materials together.").replace("{a}", num(t.count)).replace("{b}", num(materials))
        : T("{a} boxes will be created.").replace("{a}", num(t.count));
    };
    var refresh = function () {
      if (mixFields) mixFields.hidden = !mixed();
      if (mixed()) { refreshMixed(); return; }
      var boxes = 0, materials = 0, missing = false;
      groups().forEach(function (g) {
        var p = plan(g), out = g.querySelector("[data-preview]"), field = g.querySelector("[data-per-box]");
        if (field) field.disabled = !!field.dataset.locked;
        out.textContent = preview(p);
        out.classList.toggle("text-negative", p.total > 0 && !p.per_box);
        if (p.total) {
          materials += 1;
          if (p.per_box) boxes += Math.ceil(p.total / p.per_box); else missing = true;
        }
        var picks = g.querySelectorAll("[data-pick]:not(:disabled)"), on = g.querySelectorAll("[data-pick]:checked");
        var all = g.querySelector("[data-pick-material]");
        if (all) {
          all.checked = picks.length > 0 && on.length === picks.length;
          all.indeterminate = on.length > 0 && on.length < picks.length;
        }
      });
      if (!create) return;
      create.disabled = !boxes || missing || boxes > MAX_BOXES;
      summary.textContent = !materials ? T("Choose the lines and enter the pieces per box.")
        : missing ? T("Enter the pieces per box of every chosen material.") + (materials > 1 ? " " + T("To put them in the same box, tick Put different materials in the same box.") : "")
        : boxes > MAX_BOXES ? T("At most {count} boxes at a time.").replace("{count}", num(MAX_BOXES))
        : materials > 1 ? T("{a} boxes of {b} materials will be created.").replace("{a}", num(boxes)).replace("{b}", num(materials)) + " " + T("To put them in the same box, tick Put different materials in the same box.")
        : boxes === 1 ? T("1 box will be created.") : T("{a} boxes will be created.").replace("{a}", num(boxes));
    };
    var toggle = function (pick) {
      var qty = pick.closest("tr").querySelector("[data-qty]");
      qty.disabled = !pick.checked;
    };
    maker.addEventListener("change", function (e) {
      var t = e.target;
      if (t.matches("[data-pick-material]")) {
        each(t.closest("tbody").querySelectorAll("[data-pick]:not(:disabled)"), function (p) { p.checked = t.checked; toggle(p); });
        if (t.checked) { var per = t.closest("tbody").querySelector("[data-per-box]"); if (per && !per.value) per.focus(); }
      } else if (t.matches("[data-pick]")) {
        toggle(t);
      }
      refresh();
    });
    maker.addEventListener("input", function (e) { if (e.target.type !== "checkbox") refresh(); });
    if (create) {
      create.addEventListener("click", function () {
        var payload, count;
        if (mixed()) {
          var t = together();
          count = t.count;
          payload = { mrp: maker.dataset.mrp, mix: true, per_box: t.per_box, materials: t.plans.map(function (p) {
            return { material: p.material, lines: p.lines };
          }) };
        } else {
          var plans = groups().map(plan).filter(function (p) { return p.total > 0 && p.per_box > 0; });
          count = plans.reduce(function (sum, p) { return sum + Math.ceil(p.total / p.per_box); }, 0);
          payload = { mrp: maker.dataset.mrp, materials: plans.map(function (p) {
            return { material: p.material, per_box: p.per_box, lines: p.lines };
          }) };
        }
        var question = count === 1 ? T("Create 1 box with a new serial number?")
          : T("Create {a} boxes with new serial numbers?").replace("{a}", num(count));
        if (!count) return;
        window.relowisaConfirm(question, { ok: T("Create boxes") }).then(function (yes) {
          if (!yes) return;
          create.disabled = true;
          call("/schedule/boxes", payload).then(function (j) {
            go("boxes_created", { status: "open", "new": (j.boxes || []).map(function (b) { return b.id; }).join(",") });
          }).catch(function (err) { failed(err); create.disabled = false; });
        });
      });
    }
    refresh();
  }

  var table = document.getElementById("box-table");
  if (!table) return;
  var base = table.dataset.base;
  var dialog = document.getElementById("receive-dialog"), pending = [];
  var bulk = document.querySelector("[data-receive-selected]");
  var rowOf = function (el) { return el.closest("tr[data-box]"); };
  var visible = function (tr) { return tr.style.display !== "none"; };
  var selected = function () {
    return Array.prototype.filter.call(table.querySelectorAll("[data-pick-box]:checked"), function (b) { return visible(rowOf(b)); })
      .map(function (b) { return parseInt(rowOf(b).dataset.box, 10); });
  };
  var refreshBulk = function () { if (bulk) bulk.disabled = !selected().length; };
  var receive = function (ids, what) {
    if (!dialog) return;
    pending = ids;
    dialog.querySelector("[data-receive-what]").textContent = what;
    dialog.querySelector("#receive-note").value = "";
    dialog.showModal();
  };
  table.addEventListener("change", function (e) {
    if (e.target.matches("[data-pick-all]")) {
      each(table.querySelectorAll("[data-pick-box]:not(:disabled)"), function (b) { if (visible(rowOf(b))) b.checked = e.target.checked; });
    }
    refreshBulk();
  });
  if (bulk) {
    bulk.addEventListener("click", function () {
      var ids = selected();
      if (ids.length === 1) receive(ids, T("Confirm the receipt of box {a}?").replace("{a}", table.querySelector('tr[data-box="' + ids[0] + '"]').dataset.serial));
      else if (ids.length) receive(ids, T("Confirm the receipt of {a} boxes?").replace("{a}", num(ids.length)));
    });
  }
  if (dialog) {
    var confirmButton = dialog.querySelector("[data-receive-confirm]");
    confirmButton.addEventListener("click", function () {
      confirmButton.disabled = true;
      call("/schedule/receiving/confirm", { ids: pending, note: dialog.querySelector("#receive-note").value }).then(function (j) {
        if (!(j.skipped && j.skipped.length)) { go("boxes_received"); return; }
        window.relowisaAlert(T("Already received or cancelled:") + " " + j.skipped.join(", ")).then(function () { go("boxes_received"); });
      }).catch(function (err) { failed(err); confirmButton.disabled = false; });
    });
  }
  table.addEventListener("click", function (e) {
    var tr = rowOf(e.target);
    if (!tr) return;
    var id = tr.dataset.box, serial = tr.dataset.serial;
    var notes = e.target.closest("[data-box-notes]");
    if (notes) {
      var count = notes.querySelector("[data-note-count]");
      if (window.relowisaNotes) {
        window.relowisaNotes.open({
          base: base + "/" + id + "/notes", title: T("Notes") + " · " + serial, subtitle: tr.dataset.material,
          onCount: function (n) { count.textContent = n ? String(n) : ""; notes.classList.toggle("has-notes", n > 0); }
        });
      }
    } else if (e.target.closest("[data-cancel-box]")) {
      window.relowisaConfirm(T("Cancel box {a}? Its serial number is never used again.").replace("{a}", serial),
                             { ok: T("Cancel the box"), cancel: T("Keep the box"), danger: true }).then(function (yes) {
        if (yes) call(base + "/" + id + "/cancel").then(function () { go("box_cancelled"); }).catch(failed);
      });
    } else if (e.target.closest("[data-receive-box]")) {
      receive([parseInt(id, 10)], T("Confirm the receipt of box {a}?").replace("{a}", serial));
    } else if (e.target.closest("[data-undo-box]")) {
      window.relowisaConfirm(T("Undo the receipt of box {a}?").replace("{a}", serial), { ok: T("Undo the receipt") }).then(function (yes) {
        if (yes) call("/schedule/receiving/" + id + "/undo").then(function () { go("receipt_undone"); }).catch(failed);
      });
    }
  });
  var search = document.querySelector("[data-box-search]");
  if (search) {
    search.addEventListener("keydown", function (e) {
      if (e.key !== "Enter") return;
      e.preventDefault();
      var code = search.value.trim();
      var tr = Array.prototype.filter.call(table.querySelectorAll("tr[data-box]"), function (row) { return row.dataset.serial === code; })[0];
      if (!tr) { if (window.toast) window.toast("error", T("No box with this serial number in the list.")); return; }
      tr.scrollIntoView({ block: "center" });
      each(table.querySelectorAll("tr.found"), function (row) { row.classList.remove("found"); });
      tr.classList.add("found");
      if (tr.querySelector("[data-receive-box]")) receive([parseInt(tr.dataset.box, 10)], T("Confirm the receipt of box {a}?").replace("{a}", code));
    });
  }
  refreshBulk();
})();
