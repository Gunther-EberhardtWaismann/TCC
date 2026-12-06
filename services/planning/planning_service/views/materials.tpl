% rebase('layout', title='Materials')
% sel_size = filters['size']
<div class="page-header">
  <div class="grow"><h1>Materials</h1><div class="sub">Materials with demand come straight from the Requirements. The platform gives each one its machine and loop (Machine distribution).</div></div>
  <div class="actions">
    <a class="btn emphasized" href="/imports#card-material_attributes">{{!icon('upload')}} Imports</a>
    <a class="btn" href="/materials/missing-descriptions">{{!icon('alert')}} Without description</a>
    <a class="btn" href="/materials/export.xlsx">{{!icon('download')}} Export</a>
  </div>
</div>
% if done:
<div class="strip success">{{!icon('check')}}<div>{{done}} materials updated.{{(' ' + skipped + ' skipped because the machine does not run their nominal size (tick “ignore allowed sizes” to force).') if skipped and skipped != '0' else ''}}</div></div>
% end
<div class="card"><div class="card-body" style="display:flex;gap:1rem;align-items:flex-end;flex-wrap:wrap">
  <form method="post" action="/materials/sync-demand" style="display:flex;gap:.5rem;align-items:flex-end;flex-wrap:wrap">
    <div class="field"><label for="year">Demand year</label>
      <select id="year" name="year" style="width:auto">
        % for y, q in years:
        <option value="{{y}}" {{'selected' if y == (settings['year'] or str(today.year)) else ''}}>{{y}} · {{fmt_number(q)}} pcs</option>
        % end
        % if not years:
        <option value="">no demand in the requirements</option>
        % end
      </select></div>
    <button class="btn emphasized" type="submit" {{'disabled' if not years else ''}}>{{!icon('repeat')}} Update demand from requirements</button>
  </form>
  <div class="small muted" style="flex:1;min-width:16rem">Monthly demand = sum per month of the demand elements (ResOrd, NecDep, SolCnt, OrdCli, SolOpl, PrgRem) of the chosen year.
    % if settings['synced_at']:
    Last update {{settings['synced_at']}} · year {{settings['year']}} · {{settings['summary']}}.
    % else:
    Not updated yet.
    % end
    It is refreshed automatically every time the requirements are imported.</div>
</div></div>
<div class="kpis">
  <div class="kpi info"><div class="label">Materials with demand</div><div class="value">{{fmt_number(overall['with_demand'] or 0)}}</div></div>
  <div class="kpi {{'critical' if (overall['unassigned'] or 0) else 'positive'}}"><div class="label">Not associated yet</div><div class="value">{{fmt_number(overall['unassigned'] or 0)}}</div><div class="hint">with demand, no machine or loop</div></div>
  <div class="kpi"><div class="label">Shown</div><div class="value">{{fmt_number(total)}}</div><div class="hint">with the filters below</div></div>
</div>
<form method="get" class="card"><div class="filterbar">
  <div class="field" style="min-width:16rem;flex:1"><label for="q">Materials</label><textarea id="q" name="q" rows="1" style="min-height:2.4rem" placeholder="Codes or words, separated by space, comma or new line">{{filters['q']}}</textarea></div>
  <div class="field"><label for="size">Nominal size</label><select id="size" name="size"><option value="">All</option><option value="none" {{'selected' if sel_size == 'none' else ''}}>No size</option>
    % for s in sizes:
    <option value="{{s}}" {{'selected' if sel_size == str(s) else ''}}>{{s}}</option>
    % end
  </select></div>
  <div class="field"><label for="disc">Disc series</label><select id="disc" name="disc"><option value="">All</option><option value="5X" {{'selected' if filters['disc'] == '5X' else ''}}>Disc 5X</option><option value="3X" {{'selected' if filters['disc'] == '3X' else ''}}>Disc 3X</option><option value="any" {{'selected' if filters['disc'] == 'any' else ''}}>Any disc series</option></select></div>
  <div class="field"><label for="aap">AAP</label><select id="aap" name="aap"><option value="">All</option>
    % for code, name, n in aap_options:
    <option value="{{code}}" {{'selected' if filters['aap'] == code else ''}}>{{code}}{{' · ' + name if name else ''}} ({{n}})</option>
    % end
  </select></div>
  <div class="field"><label for="assign">Association</label><select id="assign" name="assign"><option value="">All</option><option value="unassigned" {{'selected' if filters['assign'] == 'unassigned' else ''}}>Not associated</option><option value="assigned" {{'selected' if filters['assign'] == 'assigned' else ''}}>Associated</option></select></div>
  <div class="field"><label for="machine">Machine</label><select id="machine" name="machine"><option value="">All</option>
    % for mc in machines:
    <option value="{{mc['id']}}" {{'selected' if filters['machine'] == str(mc['id']) else ''}}>{{mc['code']}}</option>
    % end
  </select></div>
  <div class="field"><label for="loop">Loop</label><select id="loop" name="loop"><option value="">All</option>
    % for l in loops:
    <option value="{{l['number']}}" {{'selected' if filters['loop'] == str(l['number']) else ''}}>{{l['number']}}</option>
    % end
  </select></div>
  <div class="field"><label for="mrp">MRP ctrl.</label><select id="mrp" name="mrp"><option value="">All</option>
    % for c in controllers:
    <option value="{{c}}" {{'selected' if filters['mrp'] == c else ''}}>{{c}}</option>
    % end
  </select></div>
  <div class="field"><label for="demand">Demand</label><select id="demand" name="demand"><option value="with" {{'selected' if filters['demand'] == 'with' else ''}}>With demand</option><option value="without" {{'selected' if filters['demand'] == 'without' else ''}}>Without demand</option><option value="all" {{'selected' if filters['demand'] == 'all' else ''}}>All</option></select></div>
  <button class="btn emphasized" type="submit">{{!icon('search')}} Filter</button><a class="btn transparent" href="/materials">Reset</a>
</div></form>

<form method="post" action="/materials/assign" id="bulk" class="card">
  <input type="hidden" name="back" value="{{back}}">
  % for key, value in filters.items():
  <input type="hidden" name="f_{{key}}" value="{{value}}">
  % end
  <div class="strip info" role="status">{{!icon('info')}}<div>The machine and the loop of each material are given by the platform: by family and MRP controller, leaving out unfinished, treated and pre-machined parts, respecting the nominal sizes and the capacity of each machine. See <a href="/allocation">Machine distribution</a>.</div></div>
  % if materials:
  <div class="table-wrap" style="max-height:68vh"><table class="data" id="materials-table">
    <thead><tr>
      <th style="width:2rem"><input type="checkbox" id="pick-all" aria-label="Tick all rows of this page"></th>
      <th>Material</th><th>Description</th><th>Size · AAP</th><th>MRP ctrl.</th><th>Family</th>
      <th class="num">Demand {{settings['year']}}</th><th class="num">Cycle time</th><th>Machine</th><th class="num">Loop</th>
      <th class="num">Pieces/cart</th><th class="num">Lot size</th><th></th>
    </tr></thead>
    <tbody>
    % for m in materials:
      <tr>
        <td><input type="checkbox" class="pick" name="ids" value="{{m['id']}}" aria-label="Tick {{m['material']}}"></td>
        <td><a href="/material/{{url_quote(m['material'])}}"><strong>{{m['material']}}</strong></a></td>
        <td class="small">{{m['description']}}{{!disc_badge(m['material'])}}</td>
        <td class="nowrap">{{!('<strong>%s</strong>%s' % (m['nominal_size'], ' <span class="muted small" title="inherited from the hierarchy">↑</span>' if m['nominal_source'] == 'inherited' else '')) if m['nominal_size'] else '<span class="muted">—</span>'}}{{!aap_badge(m['material'])}}</td>
        <td>{{m['mrp_controller']}}</td><td class="small">{{family_label(m['family'])}}</td>
        <td class="num">{{fmt_number(m['total_demand'])}}</td>
        <td class="num">{{!fmt_number(m['cycle_time'], 2) if m['cycle_time'] else '<span class="status warning" title="Needed by the kanban calculation">0</span>'}}</td>
        <td>{{m['machine_code'] or '—'}}</td><td class="num">{{m['loop_num'] or '—'}}</td>
        <td class="num">{{m['pieces_per_cart']}}</td><td class="num">{{m['lot_size'] or '—'}}</td>
        <td class="actions-cell">
          <a class="btn sm transparent icon-only" href="/materials/{{m['id']}}/edit" aria-label="Edit {{m['material']}}" title="Edit">{{!icon('edit')}}</a>
          <button class="btn sm transparent negative icon-only" type="submit" formaction="/materials/{{m['id']}}/delete" aria-label="Delete {{m['material']}}" title="Delete" data-confirm="Delete material {{m['material']}}? It comes back at the next demand update if it still has demand." data-confirm-ok="Delete" data-danger>{{!icon('trash')}}</button>
        </td>
      </tr>
    % end
    </tbody>
  </table></div>
  % include('partials/pagination', page=page, pages=pages, total=total, base=base, label=('material' if total == 1 else 'materials'))
  % else:
  <div class="empty">{{!icon('box')}}<div>No material matches the filters.</div><p class="muted small">Import the Requirements first if the list is empty.</p></div>
  % end
</form>
<script>
(function () {
  var all = document.getElementById("pick-all"), count = document.getElementById("sel-count");
  function update() { count.textContent = document.querySelectorAll(".pick:checked").length; }
  if (all) all.addEventListener("change", function () { document.querySelectorAll(".pick").forEach(function (c) { c.checked = all.checked; }); update(); });
  document.addEventListener("change", function (e) { if (e.target.classList && e.target.classList.contains("pick")) update(); });
  document.getElementById("bulk").addEventListener("submit", function (e) {
    var sub = e.submitter, f = this;
    if (sub && sub.formAction && sub.formAction.indexOf("/delete") > -1) return;
    var scope = f.querySelector("input[name=scope]:checked").value;
    if (scope === "selected" && !document.querySelectorAll(".pick:checked").length) { e.preventDefault(); window.relowisaAlert(T("Tick at least one material, or choose all materials of the filter.")); }
  });
})();
</script>
