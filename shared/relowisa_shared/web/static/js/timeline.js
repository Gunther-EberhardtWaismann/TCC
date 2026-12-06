(function () {
  var table = document.getElementById("timeline-table");
  if (!table) return;
  var T = window.T || function (s) { return s; };
  var data = {};
  try { data = JSON.parse(document.getElementById("timeline-data").textContent || "{}"); } catch (e) { data = {}; }
  var word = document.querySelector("[data-overdue-word]");
  var overdue = word ? word.textContent : "overdue";
  var strip = document.querySelector("[data-day-filter]");
  var chosen = null;

  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }
  function num(v) { try { return Number(v).toLocaleString(document.documentElement.lang || undefined); } catch (e) { return String(v); } }
  function day(iso) { return window.relowisaDates ? window.relowisaDates.format(iso) : iso; }
  function rows(demands) {
    return demands.map(function (d) {
      return "<tr" + (d.overdue ? ' style="opacity:.85"' : "") + "><td>" + esc(day(d.date)) +
        (d.overdue ? ' <span class="status negative">' + esc(overdue) + "</span>" : "") + "</td><td>" + esc(d.customer) +
        '</td><td class="num">' + num(d.demand) + '</td><td class="num">' + num(d.stock) + '</td><td class="num"><span class="status ' +
        (d.balance >= 0 ? "positive" : "negative") + '">' + num(d.balance) + "</span></td></tr>";
    }).join("");
  }
  function filter(iso) {
    chosen = chosen === iso ? null : iso;
    var shown = 0;
    Array.prototype.forEach.call(table.tBodies[0].rows, function (tr) {
      var hit = !chosen || !!tr.querySelector('td.cell[data-date="' + chosen + '"]');
      tr.hidden = !hit;
      if (hit) shown += 1;
    });
    Array.prototype.forEach.call(table.querySelectorAll("[data-day]"), function (button) {
      var on = button.getAttribute("data-day") === chosen;
      button.setAttribute("aria-pressed", on ? "true" : "false");
      button.closest("th").classList.toggle("day-on", on);
    });
    Array.prototype.forEach.call(table.querySelectorAll("td[data-date]"), function (cell) {
      cell.classList.toggle("day-on", cell.getAttribute("data-date") === chosen);
    });
    if (!strip) return;
    strip.hidden = !chosen;
    strip.querySelector("[data-day-label]").textContent = chosen ? day(chosen) : "";
    strip.querySelector("[data-day-count]").textContent = T(shown === 1 ? "{a} material" : "{a} materials").replace("{a}", num(shown));
  }
  function detail(material) {
    var m = data[material];
    if (!m) return;
    document.getElementById("det-title").textContent = material;
    document.getElementById("det-sub").textContent = m.description;
    document.getElementById("det-body").innerHTML = rows(m.demands);
    document.getElementById("detail-dialog").showModal();
  }
  function dayNotes(cell) {
    var material = cell.getAttribute("data-mat"), iso = cell.getAttribute("data-date");
    var m = data[material] || { description: "", demands: [] };
    var part = document.getElementById("day-detail").content.cloneNode(true);
    part.querySelector("tbody").innerHTML = rows(m.demands.filter(function (d) { return d.date === iso; }));
    window.relowisaNotes.open({
      base: "/schedule/notes", query: { material: material, date: iso },
      payload: { material: material, date: iso, mrp: table.getAttribute("data-mrp") },
      title: material + " · " + day(iso), subtitle: m.description, extra: part,
      onCount: function (count) {
        cell.classList.toggle("has-notes", count > 0);
        if (count) cell.setAttribute("data-note-count", String(count)); else cell.removeAttribute("data-note-count");
      }
    });
  }
  table.addEventListener("click", function (e) {
    var pick = e.target.closest("[data-day]");
    if (pick) { filter(pick.getAttribute("data-day")); return; }
    var cell = e.target.closest("td.cell[data-mat]");
    if (cell) {
      if (table.getAttribute("data-notes") === "1" && window.relowisaNotes) dayNotes(cell); else detail(cell.getAttribute("data-mat"));
      return;
    }
    var name = e.target.closest(".mat-link[data-mat]");
    if (name) detail(name.getAttribute("data-mat"));
  });
  var clear = strip ? strip.querySelector("[data-day-clear]") : null;
  if (clear) clear.addEventListener("click", function () { if (chosen) filter(chosen); });
})();
