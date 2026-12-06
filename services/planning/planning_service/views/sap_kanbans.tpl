% rebase('layout', title='Kanbans in SAP')
% c = summary['count']
% qs = 'month=' + month
<div class="page-header"><div class="grow"><h1>Kanbans in SAP</h1><div class="sub">Kanbans calculated here against what is parametrized in SAP (tables PKHD and PKPS).</div></div>
  <div class="actions"><a class="btn" href="/sap-kanbans/export.xlsx?month={{month}}&verdict={{verdict}}&family={{family}}&loop={{loop}}&area={{area}}&q={{q}}">{{!icon('download')}} Export to Excel</a></div></div>
% include('partials/messages', error=error, success=success)
% for w in warnings:
<div class="strip warning" role="alert">{{!icon('alert')}}<div>{{w}}</div></div>
% end

% if upload_ok:
<div class="card" style="margin-bottom:1rem">
  <div class="card-header"><h3>Load the SAP tables</h3></div>
  <div class="card-body">
    <p class="muted small" style="margin-top:0">Each leader loads the extracts of SAP (SE16N) of the own area: only the materials of your product family are replaced, the other families stay as they are. Load PKHD first, then PKPS.</p>
    <div class="grid-2" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(20rem,1fr));gap:1rem">
      % for key, label, hint in (('pkhd', 'PKHD · control cycles', 'Number of kanbans (BEHAZ) and pieces per kanban (BEHMG).'), ('pkps', 'PKPS · kanban containers', 'Individual containers and their status (PKBST).')):
      <div>
        <strong>{{label}}</strong>
        <div class="small muted">{{hint}}</div>
        <div class="small import-last">
          % ok = last_ok.get(key)
          % if ok:
          <strong>{{ok['created_at'][:16]}}</strong> · {{ok['file_name'] or '—'}} · {{fmt_number(ok['rows'])}} rows
          % else:
          No load recorded yet.
          % end
          <div class="muted">Stored now: {{fmt_number(loaded[key])}} rows</div>
        </div>
        <form method="post" action="/imports/{{key}}" enctype="multipart/form-data" class="import-form">
          <input type="hidden" name="back" value="/sap-kanbans">
          <input type="file" name="file" accept=".xlsx,.xlsm" required aria-label="Excel file (.xlsx)">
          <button class="btn emphasized" data-busy>{{!icon('upload')}} Import</button>
        </form>
        <div class="small" style="margin-top:.4rem"><a href="/imports/template/{{key}}.xlsx" download>Download template</a></div>
      </div>
      % end
    </div>
  </div>
</div>
% end

% if not loaded['pkhd']:
<div class="card"><div class="empty">{{!icon('database')}}<div>The table PKHD has not been loaded yet. Load it above to compare the kanbans with SAP.</div></div></div>
% end

% if chosen:
<div class="kpis">
  <div class="kpi info"><div class="label">Kanbans calculated</div><div class="value">{{fmt_number(summary['calc_cards'])}}</div><div class="hint">{{fmt_number(summary['calc_pieces'])}} pieces</div></div>
  <div class="kpi info"><div class="label">Kanbans in SAP</div><div class="value">{{fmt_number(summary['sap_cards'])}}</div><div class="hint">{{fmt_number(summary['sap_pieces'])}} pieces</div></div>
  <div class="kpi positive"><div class="label">Same as SAP</div><div class="value">{{c.get('ok', 0)}}</div></div>
  <div class="kpi warning"><div class="label">Change the number of kanbans</div><div class="value">{{c.get('increase', 0) + c.get('decrease', 0)}}</div><div class="hint"><span>{{c.get('increase', 0)}}</span> <span>to add</span> · <span>{{c.get('decrease', 0)}}</span> <span>to remove</span></div></div>
  <div class="kpi warning"><div class="label">Change the pieces per kanban</div><div class="value">{{c.get('quantity', 0)}}</div></div>
  <div class="kpi negative"><div class="label">Not in SAP</div><div class="value">{{c.get('missing_sap', 0)}}</div></div>
  <div class="kpi"><div class="label">Not calculated</div><div class="value">{{c.get('missing_calc', 0)}}</div><div class="hint">in SAP, but no kanban here</div></div>
</div>

% end

<form method="get" class="card" style="margin-bottom:1rem">
  % if everything:
  <input type="hidden" name="all" value="1">
  % end
  <div class="card-body filters" style="display:flex;flex-wrap:wrap;gap:.75rem;align-items:flex-end">
    <div class="field"><label for="f-month">Month</label>
      <select id="f-month" name="month">
        % for m in range(1, 13):
        <option value="{{'%02d' % m}}" {{'selected' if month == '%02d' % m else ''}}>{{'%02d' % m}}</option>
        % end
      </select></div>
    <div class="field"><label for="f-verdict">Result</label>
      <select id="f-verdict" name="verdict"><option value="">All</option>
        % for key, label in verdicts:
        <option value="{{key}}" {{'selected' if verdict == key else ''}}>{{label}}</option>
        % end
      </select></div>
    <div class="field"><label for="f-family">Family</label>
      <select id="f-family" name="family"><option value="">All</option>
        % for f in families:
        <option value="{{f}}" {{'selected' if family == f else ''}}>{{family_label(f)}}</option>
        % end
      </select></div>
    <div class="field"><label for="f-loop">Loop</label>
      <select id="f-loop" name="loop"><option value="">All</option>
        % for n in loops:
        <option value="{{n}}" {{'selected' if loop == n else ''}}>{{n}}</option>
        % end
      </select></div>
    <div class="field"><label for="f-area">Supply area</label>
      <select id="f-area" name="area"><option value="">All</option>
        % for a in areas:
        <option value="{{a}}" {{'selected' if area == a else ''}}>{{a}}</option>
        % end
      </select></div>
    <div class="field"><label for="f-q">Search</label><input type="search" id="f-q" name="q" value="{{q}}" placeholder="Material, description or cycle"></div>
    <button class="btn emphasized" data-busy>Apply</button>
    <a class="btn transparent" href="/sap-kanbans?month={{month}}">Clear</a>
  </div>
</form>

% if not chosen:
<div class="card"><div class="empty">{{!icon('search')}}<div>Choose a family, a loop or a supply area, or search a material, to compare the kanbans with SAP.</div>
  <p class="muted small">Nothing is calculated before the choice, so the page opens fast; only the loops of the choice are calculated.</p>
  <p><a class="btn" href="/sap-kanbans?month={{month}}&all=1" data-busy>Compare everything (slower)</a></p></div></div>
% else:

<div class="card">
  <div class="table-wrap"><table class="data">
    <thead>
      <tr><th rowspan="2">Material<div class="small muted" style="font-weight:400">BoM down (with routing)</div></th><th rowspan="2">Description</th><th rowspan="2">Loop</th>
        <th colspan="3" class="num">Kanbans</th><th colspan="3" class="num">Pieces per kanban</th><th colspan="3" class="num">Total pieces</th>
        <th rowspan="2">SAP containers</th><th rowspan="2">Result</th></tr>
      <tr><th class="num">Calculated</th><th class="num">SAP</th><th class="num">Diff.</th>
        <th class="num">Calculated</th><th class="num">SAP</th><th class="num">Diff.</th>
        <th class="num">Calculated</th><th class="num">SAP</th><th class="num">Diff.</th></tr>
    </thead>
    <tbody>
    % names = dict(verdicts)
    % for r in rows:
      <tr>
        <td class="nowrap sk-material"><a href="/materials?q={{r['material']}}"><strong>{{r['material']}}</strong></a>
          % if r['pknums']:
          <div class="small muted">{{', '.join(r['pknums'][:3])}}{{' …' if len(r['pknums']) > 3 else ''}}{{' · ' + ', '.join(r['areas']) if r['areas'] else ''}}</div>
          % end
          % down = bom.get(r['material'])
          % if down:
          <ul class="bom-down" aria-label="BoM down (materials with routing)">
            % for i in down['items']:
            <li style="--lv:{{i['level']}}" title="{{i['description']}}"><span class="bom-down-pn"><a href="/bom?material={{url_quote(i['material'])}}">{{i['material']}}</a></span><span class="bom-down-d">{{i['description']}}</span></li>
            % end
            % if down['more']:
            <li class="muted">+{{down['more']}} <span>more components</span></li>
            % end
          </ul>
          % end
        </td>
        <td class="small">{{r['description']}}{{!disc_badge(r['material'])}}</td>
        <td>{{r['loop'] or '—'}}</td>
        <td class="num">{{fmt_number(r['calc_cards'])}}</td><td class="num">{{fmt_number(r['sap_cards'])}}</td>
        <td class="num">{{'' if r['d_cards'] is None else ('%+d' % r['d_cards'])}}</td>
        <td class="num">{{fmt_number(r['calc_qty'])}}</td><td class="num">{{fmt_number(r['sap_qty'])}}</td>
        <td class="num">{{'' if r['d_qty'] is None else ('%+d' % round(r['d_qty']))}}</td>
        <td class="num">{{fmt_number(r['calc_pieces'])}}</td><td class="num">{{fmt_number(r['sap_pieces'])}}</td>
        <td class="num">{{'' if r['d_pieces'] is None else ('%+d' % round(r['d_pieces']))}}</td>
        <td class="small">
          % if r['containers']:
          <span>{{r['containers']}}</span>:
          % for code, n in r['status']:
          <span class="nowrap">{{n}}× <span>{{status_names.get(code, code)}}</span></span>
          % end
          % else:
          —
          % end
        </td>
        <td><span class="status {{tones[r['verdict']]}}">{{names[r['verdict']]}}</span></td>
      </tr>
    % end
    % if not rows:
      <tr><td colspan="13"><div class="empty" style="padding:1.5rem">No materials match.</div></td></tr>
    % end
    </tbody></table></div>
  % if total > len(rows):
  <div class="small muted" style="padding:.5rem 1rem">Showing the first {{len(rows)}} of {{fmt_number(total)}} materials. Use the filters or export to Excel for the full list.</div>
  % end
</div>
% end
