(function () {
  var table = document.getElementById("sched-table");
  if (!table) return;
  var T = window.T || function (s) { return s; };
  function fmt(n) { try { return Number(n).toLocaleString(document.documentElement.lang || undefined); } catch (e) { return String(n); } }
  function day(iso) { return window.relowisaDates ? window.relowisaDates.format(iso) : iso; }
  function made(tr) { var box = tr.querySelector("[data-produced]"); return box ? parseInt(box.dataset.saved, 10) || 0 : 0; }
  function paint(tr, produced, used, missing, excess, from) {
    var need = parseInt(tr.dataset.qty, 10) || 0, cell = tr.querySelector("[data-missing]"), note = tr.querySelector("[data-cover]");
    tr.classList.toggle("done", produced > 0 && produced >= need);
    tr.classList.toggle("covered", used > 0 && missing === 0 && produced < need);
    tr.classList.toggle("partial", (produced > 0 || used > 0) && missing > 0);
    if (cell) cell.innerHTML = '<span class="status ' + (missing ? "negative" : "positive") + '">' + fmt(missing) + "</span>";
    if (note) {
      note.textContent = excess ? T("Excess: {a}").replace("{a}", fmt(excess))
        : !used ? "" : missing ? T("{a} from the excess of {b}").replace("{a}", fmt(used)).replace("{b}", day(from))
        : T("Covered by the excess of {a}").replace("{a}", day(from));
    }
  }
  function cover(material) {
    var carry = 0, source = null;
    Array.prototype.forEach.call(table.querySelectorAll("tr[data-material]"), function (tr) {
      if (tr.dataset.material !== material) return;
      var need = parseInt(tr.dataset.qty, 10) || 0, produced = made(tr), used = Math.min(carry, Math.max(0, need - produced));
      var excess = Math.max(0, produced - need), from = used ? source : null;
      carry -= used;
      if (excess) { if (!carry) source = tr.dataset.date; carry += excess; } else if (!carry) source = null;
      paint(tr, produced, used, Math.max(0, need - produced - used), excess, from);
    });
  }
  function save(box) {
    var tr = box.closest("tr"), stamp = tr.querySelector("[data-done-at]"), raw = String(box.value || "").trim();
    var produced = raw === "" ? 0 : Number(raw.replace(",", "."));
    if (!isFinite(produced) || produced < 0) { box.value = box.dataset.saved || ""; window.relowisaAlert(T("Enter a quantity of 0 or more.")); return; }
    produced = Math.round(produced);
    if (String(produced || "") === (box.dataset.saved || "")) return;
    box.disabled = true;
    fetch("/schedule/done", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({
      mrp: table.dataset.mrp, material: tr.dataset.material, date: tr.dataset.date, type: tr.dataset.type, produced: produced }) })
      .then(function (r) { return r.json().then(function (j) { return [r.ok, j]; }); })
      .then(function (res) {
        if (!res[0]) throw new Error((res[1] && res[1].error) || "");
        box.dataset.saved = res[1].produced ? String(res[1].produced) : "";
        box.value = box.dataset.saved;
        cover(tr.dataset.material);
        stamp.textContent = res[1].produced ? (window.relowisaDates ? window.relowisaDates.format(res[1].at) : res[1].at) : "";
      })
      .catch(function (err) { box.value = box.dataset.saved || ""; window.relowisaAlert(err.message || T("Not saved: check the connection. Your entries are kept on the screen.")); })
      .then(function () { box.disabled = false; });
  }
  Array.prototype.forEach.call(table.querySelectorAll("[data-produced]"), function (box) { box.dataset.saved = box.value || ""; });
  table.addEventListener("change", function (e) { var box = e.target.closest && e.target.closest("[data-produced]"); if (box) save(box); });
  table.addEventListener("click", function (e) {
    var button = e.target.closest && e.target.closest("[data-note-open]");
    if (!button || !window.relowisaNotes) return;
    var tr = button.closest("tr");
    var line = { material: tr.dataset.material, date: tr.dataset.date };
    window.relowisaNotes.open({
      base: "/schedule/notes", query: line,
      payload: { material: line.material, date: line.date, type: tr.dataset.type, mrp: table.dataset.mrp },
      title: T("Notes") + " · " + line.material, subtitle: day(line.date),
      onCount: function (n) {
        Array.prototype.forEach.call(table.querySelectorAll("tr[data-material]"), function (row) {
          if (row.dataset.material !== line.material || row.dataset.date !== line.date) return;
          var b = row.querySelector("[data-note-open]"), c = b && b.querySelector("[data-note-count]");
          if (!c) return;
          c.textContent = n ? String(n) : "";
          b.classList.toggle("has-notes", n > 0);
        });
      }
    });
  });
  table.addEventListener("keydown", function (e) {
    var box = e.target.closest && e.target.closest("[data-produced]");
    if (box && e.key === "Enter") { e.preventDefault(); box.blur(); }
  });
})();
