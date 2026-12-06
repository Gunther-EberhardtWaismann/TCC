% rebase('layout', title='Imports', active='/imports')
<div class="page-header"><div class="grow"><h1>Imports</h1><div class="sub">The only place where data files are loaded: Excel sheets, and the SQLite file (.db) of each month of the OEE history. One card per file, one file at a time: download the template of the card, fill it in and load it.</div></div></div>
% if error:
<div class="strip error" role="alert">{{!icon('alert')}}<div>{{error}}</div></div>
% end
% if success:
<div class="strip success">{{!icon('check')}}<div>{{success}}</div></div>
% end
% for group_title, kinds in groups:
<h2 class="import-group">{{group_title}}</h2>
<div class="import-grid">
% for key, title, text, url, mode in kinds:
%   ok = last_ok.get(key)
%   bad = last.get(key) if last.get(key) and last[key]['status'] == 'error' else None
<section class="card import-card" id="card-{{key}}">
  <div class="card-body">
    <div class="import-head"><h3>{{title}}</h3>
      % if bad:
      <span class="status negative">Last load failed</span>
      % elif ok:
      <span class="status positive">Loaded</span>
      % else:
      <span class="status neutral">Never loaded here</span>
      % end
    </div>
    <p class="muted">{{text}}</p>
    <div class="small import-last">
      % if ok:
      <strong>{{ok['created_at'][:16]}}</strong> · {{ok['file_name'] or '—'}} · {{fmt_number(ok['rows'])}} rows
      % else:
      No load recorded yet.
      % end
      % if key in counts:
      <div class="muted">Stored now: {{fmt_number(counts[key])}} rows</div>
      % end
      % if bad:
      <div class="negative-text">{{bad['created_at'][:16]}}: {{bad['message']}}</div>
      % end
    </div>
    % if key == 'oee_history' and months:
    <details class="small import-months"><summary>Months loaded ({{len(months)}})</summary>
      <ul class="plain">
      % for m in months[:24]:
        <li><strong class="mono">{{datefmt.month_text(m['month'])}}</strong> · <span>{{fmt_number(m['rows'])}} rows</span> · <span>{{m['machines']}} machines</span> ·
        % if m['file_name']:
          <span class="mono">{{m['file_name']}}</span> · <span>{{m['imported_at'][:16]}}</span>
        % else:
          <span class="muted">loaded before the .db files (Excel)</span>
        % end
        </li>
      % end
      </ul>
    </details>
    % end
    <div class="import-template"><a class="btn" href="/imports/template/{{key}}.{{exts.get(key, 'xlsx')}}" download>{{!icon('download')}} Download template</a></div>
    % if mode == 'form':
    <%
      action = {'requirements': '/requirements/import', 'stock': '/stock/import', 'cycle_times': '/imports/cycle-times',
                'oee_history': '/imports/oee-history', 'process_goals': '/imports/process-goals',
                'stock_limits': '/imports/stock-limits', 'confirmations': '/imports/confirmations',
                'pkhd': '/imports/pkhd', 'pkps': '/imports/pkps'}[key]
    %>
    <form method="post" action="{{action}}" enctype="multipart/form-data" class="import-form">
      % if exts.get(key) == 'db':
      <input type="file" name="file" accept=".db,.sqlite,.sqlite3" required aria-label="SQLite file (.db)">
      % else:
      <input type="file" name="file" accept=".xlsx,.xlsm" required aria-label="Excel file (.xlsx)">
      % end
      <button class="btn emphasized" data-busy>{{!icon('upload')}} Import</button>
    </form>
    % elif mode == 'sap':
    <form class="import-form" data-sap="{{key[4:].upper()}}">
      <input type="file" name="file" accept=".xlsx,.xlsm" required aria-label="Excel file (.xlsx)">
      <button class="btn emphasized">{{!icon('upload')}} Import</button>
    </form>
    <div class="sap-progress small" hidden></div>
    % else:
    <div class="import-form"><button type="button" class="btn emphasized" data-open-dialog="attr-dialog">{{!icon('upload')}} Choose the sheet and review</button></div>
    % end
    <div class="small" style="margin-top:.5rem"><a href="{{url}}">Open the data</a></div>
  </div>
</section>
% end
</div>
% end
<div class="card" style="margin-top:1rem">
  <div class="card-header"><h3>Import log</h3></div>
  % if not log:
  <div class="empty">{{!icon('upload')}}<div>No import has been recorded yet.</div></div>
  % else:
  <div class="table-wrap"><table class="data"><thead><tr><th>When</th><th>Import</th><th>File</th><th class="num">Rows</th><th>Result</th></tr></thead><tbody>
    % for r in log:
    <tr><td class="nowrap">{{r['created_at']}}</td><td>{{titles.get(r['kind'], r['kind'])}}</td><td class="small">{{r['file_name'] or '—'}}</td>
      <td class="num">{{fmt_number(r['rows'])}}</td>
      <td><span class="status {{'positive' if r['status'] == 'ok' else 'negative'}}">{{'OK' if r['status'] == 'ok' else 'Error'}}</span> <span class="small muted">{{r['message'] or ''}}</span></td></tr>
    % end
  </tbody></table></div>
  % end
</div>

<dialog id="attr-dialog" class="wide" aria-labelledby="imp-title">
  <div class="dlg-head"><h3 id="imp-title">Import material attributes from Excel</h3><button class="btn transparent icon-only sm" data-close-dialog aria-label="Close">{{!icon('x')}}</button></div>
  <div class="dlg-body">
    <div id="imp-step1">
      <p style="margin-top:0">Choose an <strong>.xlsx</strong> file. Use it for what the requirements do not contain: cycle time, pieces per cart, lot size, family, TN, machine. Demand is never imported: it always comes from the Requirements. Existing materials (same code) are updated; new ones are created. You can review the rows before anything is saved.</p>
      <div class="field" style="max-width:28rem"><label for="imp-file">Excel file</label><input type="file" id="imp-file" accept=".xlsx,.xlsm"></div>
      <p class="muted small">Not sure about the layout? <a href="/imports/template/material_attributes.xlsx" download>Download the template</a>.</p>
      <div id="imp-error" class="strip error" role="alert" hidden>{{!icon('alert')}}<div></div></div>
    </div>
    <div id="imp-step2" hidden>
      <div class="kpis" style="margin-bottom:.75rem">
        <div class="kpi info"><div class="label">Rows read</div><div class="value" id="imp-total">0</div></div>
        <div class="kpi positive"><div class="label">New</div><div class="value" id="imp-new">0</div></div>
        <div class="kpi warning"><div class="label">Will update</div><div class="value" id="imp-upd">0</div></div>
        <div class="kpi critical"><div class="label">Unknown machine</div><div class="value" id="imp-mach">0</div></div>
      </div>
      <div class="table-wrap" style="max-height:45vh"><table class="data" id="imp-table">
        <thead><tr><th><input type="checkbox" id="imp-all" checked aria-label="Select all rows"></th><th>Line</th><th>Material</th><th>Description</th><th>Family</th><th class="num">Cycle time</th><th>Machine</th><th class="num">Pieces/cart</th><th class="num">Lot</th><th>Result</th></tr></thead>
        <tbody></tbody></table></div>
      <div id="imp-result" style="margin-top:.75rem"></div>
    </div>
  </div>
  <div class="dlg-foot">
    <button class="btn" data-close-dialog>Close</button>
    <button class="btn emphasized" id="imp-read">Read file</button>
    <button class="btn emphasized" id="imp-save" hidden>Import selected rows</button>
  </div>
</dialog>
<script>
(function () {
  var rows = [], $ = function (id) { return document.getElementById(id); };
  var T = window.T || function (s) { return s; };
  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"]/g, function (c) { return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]; }); }
  function showError(msg) { var b = $("imp-error"); b.hidden = !msg; b.lastElementChild.textContent = msg || ""; }
  $("imp-read").addEventListener("click", function () {
    var f = $("imp-file").files[0]; showError("");
    if (!f) { showError(T("Please choose an Excel file.")); return; }
    var btn = this; btn.disabled = true;
    var fd = new FormData(); fd.append("file", f);
    fetch("/materials/import/preview", { method: "POST", body: fd }).then(function (r) { return r.json(); }).then(function (d) {
      btn.disabled = false;
      if (!d.success) { showError(d.message); return; }
      rows = d.rows; render();
    }).catch(function (e) { btn.disabled = false; showError(T("Request failed:") + " " + e); });
  });
  function render() {
    var body = $("imp-table").tBodies[0], n = 0, u = 0, m = 0; body.innerHTML = "";
    rows.forEach(function (r, i) {
      if (r.exists) u++; else n++; if (!r.machine_known) m++;
      var tr = document.createElement("tr");
      tr.innerHTML = '<td><input type="checkbox" data-i="' + i + '" checked aria-label="' + T("Select line") + ' ' + r.line + '"></td><td>' + r.line + '</td><td><strong>' + esc(r.material) + '</strong></td><td>' + esc(r.description) +
        '</td><td>' + esc(r.family) + '</td><td class="num">' + r.cycle_time + '</td><td>' + esc(r.machine_code || "—") + '</td><td class="num">' + r.pieces_per_cart + '</td><td class="num">' + r.lot_size + '</td><td>' +
        (r.exists ? '<span class="status warning">' + T("Update") + '</span> ' : '<span class="status positive">' + T("New") + '</span> ') + (r.machine_known ? "" : '<span class="status critical">' + T("Machine?") + '</span>') + '</td>';
      body.appendChild(tr);
    });
    $("imp-total").textContent = rows.length; $("imp-new").textContent = n; $("imp-upd").textContent = u; $("imp-mach").textContent = m;
    $("imp-step1").hidden = true; $("imp-step2").hidden = false; $("imp-read").hidden = true; $("imp-save").hidden = false; $("imp-result").innerHTML = "";
  }
  $("imp-all").addEventListener("change", function () {
    var on = this.checked; Array.prototype.forEach.call($("imp-table").querySelectorAll("tbody input"), function (c) { c.checked = on; });
  });
  $("imp-save").addEventListener("click", function () {
    var picked = [];
    Array.prototype.forEach.call($("imp-table").querySelectorAll("tbody input:checked"), function (c) { picked.push(rows[+c.getAttribute("data-i")]); });
    if (!picked.length) { $("imp-result").innerHTML = '<div class="strip warning"><div>' + T("Select at least one row.") + '</div></div>'; return; }
    var btn = this; btn.disabled = true;
    fetch("/materials/import", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ materials: picked }) })
      .then(function (r) { return r.json(); }).then(function (d) {
        btn.disabled = false;
        var html = '<div class="strip ' + (d.success ? "success" : "error") + '"><div>' + esc(d.message);
        var extra = (d.error_details || []).concat(d.warning_details || []);
        if (extra.length) html += "<ul>" + extra.map(function (x) { return "<li>" + esc(x) + "</li>"; }).join("") + "</ul>";
        $("imp-result").innerHTML = html + "</div></div>";
        if (d.success) { btn.hidden = true; setTimeout(function () { location.reload(); }, 1800); }
      }).catch(function (e) { btn.disabled = false; $("imp-result").innerHTML = '<div class="strip error"><div>' + esc(e) + "</div></div>"; });
  });

  var LABEL = { waiting: T("Waiting"), reading: T("Reading…"), saving: T("Saving…"), done: T("Done"), error: T("Error") };
  function tmsg(m) {
    var x = /^This sheet is the table (\w+), not (\w+)\./.exec(m || "");
    return x ? T("This sheet is the table {a}, not {b}. Use the card of {a}.").replace("{a}", x[1]).replace("{c}", x[1]).replace("{b}", x[2]) : T(m);
  }
  function say(box, cls, html) { box.hidden = false; box.innerHTML = '<div class="strip ' + cls + '"><div>' + html + "</div></div>"; }
  Array.prototype.forEach.call(document.querySelectorAll("form[data-sap]"), function (form) {
    var box = form.parentNode.querySelector(".sap-progress"), btn = form.querySelector("button"), timer = null;
    function poll(id) {
      fetch("/bom/import/status?job=" + id).then(function (r) { return r.json(); }).then(function (job) {
        var item = (job.items || [])[0] || {}, busy = item.state === "reading" || item.state === "saving" || job.state === "building";
        if (job.state === "done" || job.state === "error") {
          clearInterval(timer);
          var failed = item.state === "error" || job.state === "error";
          say(box, failed ? "error" : "success", esc(failed ? tmsg(item.message || job.message) : (job.message || T("Finished.")) + " " + (item.rows || 0).toLocaleString("en-US") + " " + T("rows")));
          btn.disabled = false;
          if (!failed) setTimeout(function () { location.reload(); }, 1500);
        } else {
          say(box, "info", (busy ? '<span class="spinner"></span> ' : "") + esc(job.state === "building" ? T("Building the bill of materials…") : (LABEL[item.state] || "")));
        }
      });
    }
    form.addEventListener("submit", function (ev) {
      ev.preventDefault();
      var f = form.querySelector("input[type=file]").files[0];
      if (!f) { say(box, "error", T("Please choose an Excel file.")); return; }
      var fd = new FormData(); fd.append("files", f); fd.append("table", form.getAttribute("data-sap"));
      btn.disabled = true; say(box, "info", '<span class="spinner"></span> ' + T("Waiting"));
      fetch("/bom/import", { method: "POST", body: fd }).then(function (r) { return r.json(); }).then(function (d) {
        if (!d.success) { btn.disabled = false; say(box, "error", esc(T(d.message))); return; }
        timer = setInterval(function () { poll(d.job); }, 1500); poll(d.job);
      }).catch(function (e) { btn.disabled = false; say(box, "error", esc(T("Upload failed:") + " " + e)); });
    });
  });
})();
</script>
