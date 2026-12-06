% rebase('layout', title='Indicators', active='/indicators/requirements', partial=True, ind_tabs=views, ind_view=view)
% tone = {'below': 'negative', 'within': 'positive', 'above': 'critical', 'exotic': 'neutral'}
% label = {'below': 'Abaixo', 'within': 'Dentro', 'above': 'Acima', 'exotic': 'Exótico'}
% rank = {'below': 0, 'within': 1, 'above': 2, 'exotic': 3}
<div class="page-header"><div class="grow"><h1>Indicators · Requirements</h1></div>
  <div class="actions"><a class="btn" href="/imports">{{!icon('upload')}} Imports</a></div></div>
<div class="tabs sub-tabs" role="tablist">
  % for key, name in pages:
  <a class="tab {{'active' if key == page else ''}}" role="tab" href="/indicators/requirements?page={{key}}">{{i18n.t(name)}}</a>
  % end
</div>
% if page == 'premises':
<div class="card" style="margin-top:1rem"><div class="card-header"><h3>Stock and balance management</h3><span class="muted small">Version 26.09.2025</span></div>
  <div class="card-body prose">
    <h4>Premises</h4>
    <ul>
      <li>The indicator follows and manages the balances inside the production processes, and the "minimum and maximum" of each defined loop.</li>
      <li>"Total balance" is considered in all steps of the process. No distinction is made between "To store", "To pick", "Available" and so on.</li>
      <li>Raw material balance: premise of the raw material view. "Total balance" in {{rules['raw']}}; balances blocked with "S", "R" or "Q" are not considered.</li>
      <li>Minimum and maximum are considered only at the "control point", the column with a blue background. More than one control point per production loop is not considered. The area is responsible for recalculating the minimum and maximum from the defined premises.</li>
      <li>Backlog = deliveries before today, as in the report "ZUS_SREQ - Collective Requirements List".</li>
      <li>CW (current week) = deliveries of the current week without the backlog (for example, a delivery late since Monday goes to the backlog and leaves the CW column). The week goes from Monday to Sunday.</li>
      <li>CW+1, CW+2 = the following weeks.</li>
      <li>Pre-machined, treated and unfinished sub-groups are never listed.</li>
      <li>Click the header of a column to sort the table by it; a second click reverses the order.</li>
    </ul>
    <h4>Updates</h4>
    <ul>
      <li>Stock: load the warehouse stock (LQUA) on Imports.</li>
      <li>Demand: load the requirements (MD04) on Imports.</li>
      <li>Minimum and maximum: result of the kanban calculation (Calculations page) in the month of the last parameter configuration of each loop (Parameters), without choosing a month; the year and month filters only filter the requirements. A material without kanban cards in the month (an exotic, made to order, or a material outside a calculated loop) has no limits of the calculation: see the estimate below; a material split over more than one machine (Machine distribution) adds up the minimum and maximum of its parts. The chain of materials of each item (OSU1 to OSU4) comes from the bill of materials built from the imported SAP tables, completed with the MD04 (a reservation or dependent requirement shows the part that needs the material), the family from the description.</li>
      <li>Material without kanban cards in the month: minimum and maximum estimated from its demand, backlog + {{rules['months']}} months from the current one. The average of a month (that total ÷ {{rules['months']}}) ÷ {{rules['days']}} working days × {{rules['low']}} days is the minimum and × {{rules['high']}} days the maximum, both rounded up to an even number (marked ≈ in the table). A material with less than {{rules['share']}} % of that demand of its page stays Exotic. The filters do not change the estimate.</li>
    </ul>
  </div></div>
% elif not map_loaded and page not in ('paint', 'a2f', 'a10'):
<div class="card" style="margin-top:1rem"><div class="empty">{{!icon('list')}}<div>
  The bill of materials is not loaded yet. The chain of materials (OSU1 to OSU4) comes from the bill of materials: load the SAP tables on <a href="/imports#card-sap_stpo">Imports</a>.
</div></div></div>
% else:
% if page not in ('paint', 'a2f', 'a10'):
<div class="muted small" style="margin-top:.75rem">{{!icon('list')}}
  Chain of materials from the bill of materials of the imported SAP tables.
  <a href="/bom">Bill of materials</a></div>
% end
% if family and family['supply_area']:
<div class="muted small" style="margin-top:.35rem">{{!icon('layers')}}
  <span>Only the materials of the AAP</span> <span class="aap">{{family['supply_area']}}</span>
  <span>{{'(the material of the line or of its chain has a control cycle in it, PKHD).' if family['area_scope'] == 'chain' else '(the material of the line has a control cycle in it, PKHD).'}}</span>
  % if current_user().admin:
  <a href="/admin/needs-families">Families of the indicator</a>
  % end
</div>
% if data and data.get('area_empty'):
<div class="strip warning" style="margin-top:.5rem">{{!icon('alert')}}<div>No material has a control cycle in the AAP <strong>{{family['supply_area']}}</strong>: check the AAP of the family or load the PKHD on <a href="/imports">Imports</a>.</div></div>
% end
% end
<form method="get" action="/indicators/requirements" class="card filterbar" style="margin-top:1rem;padding:.75rem 1rem;display:flex;gap:.75rem;align-items:flex-end;flex-wrap:wrap">
  <input type="hidden" name="page" value="{{page}}">
  % if page == 'paint':
  <div class="field"><label for="q">Material</label><input type="search" id="q" name="q" value="{{q}}"></div>
  <div class="field"><label for="planner">Planner</label><select id="planner" name="planner" onchange="relowisaSubmit(this.form)">
    <option value="">All planners</option>
    % for pl in data['planners']:
    <option value="{{pl}}" {{'selected' if pl == planner else ''}}>{{pl}}</option>
    % end
  </select></div>
  % else:
  <div class="field"><label for="q">Material Number</label><input type="search" id="q" name="q" value="{{q}}" placeholder="R902…"></div>
  % if layout not in ('a2f', 'a10', 'valves'):
  <div class="field"><label for="mp">MP</label><input type="search" id="mp" name="mp" value="{{mp}}"></div>
  <div class="field"><label for="tn">Filter</label><select id="tn" name="tn" onchange="relowisaSubmit(this.form)">
    <option value="">All</option>
    % for v in (data['tns'] if data else []):
    <option value="{{v}}" {{'selected' if v == tn else ''}}>{{v}}</option>
    % end
  </select></div>
  % end
  <div class="field"><label for="year">Year</label><select id="year" name="year" onchange="relowisaSubmit(this.form)">
    <option value="">All</option>
    % for y in years:
    <option value="{{y}}" {{'selected' if y == year else ''}}>{{y}}</option>
    % end
  </select></div>
  <div class="field"><label for="month">Month</label><select id="month" name="month" onchange="relowisaSubmit(this.form)">
    <option value="">All</option>
    % for n in range(12):
    <option value="{{n + 1}}" {{'selected' if str(n + 1) == month else ''}}>{{month_labels[n]}}</option>
    % end
  </select></div>
  <div class="field"><label for="element">MRP element</label><select id="element" name="element" multiple size="3" onchange="relowisaSubmit(this.form)">
    % for e in elements:
    <option value="{{e}}" {{'selected' if e in sel_element else ''}}>{{e}}</option>
    % end
  </select></div>
  <div class="field"><label for="customer">Customer</label><select id="customer" name="customer" multiple size="3" onchange="relowisaSubmit(this.form)">
    % for c in customers:
    <option value="{{c}}" {{'selected' if c in sel_customer else ''}}>{{c}}</option>
    % end
  </select></div>
  % end
  <button class="btn emphasized">Apply</button><a class="btn" href="/indicators/requirements?page={{page}}">Clear filters</a>
  % if page != 'paint':
  <div class="kpi {{'negative' if data and data['backlog'] else 'positive'}}" style="margin-left:auto;min-width:8rem" data-tip="Deliveries dated before today (late), as in the report ZUS_SREQ."><div class="label">Backlog</div><div class="value">{{num(data['backlog']) if data else 0}}</div></div>
  % end
</form>
% if not data or not data['rows']:
<div class="card" style="margin-top:1rem"><div class="empty">{{!icon('list')}}<div>No requirements for this selection. Load them on <a href="/imports">Imports</a>.</div></div></div>
% elif page == 'paint':
% bins = len(data['totals'])
<div class="ind-row2" style="margin-top:1rem">
  <div class="card"><div class="card-header"><h3>Materials in painting</h3></div>
    <div class="table-wrap" style="max-height:36rem"><table class="data" data-table><thead><tr><th class="sortable">MATNR<span class="sort-ind"></span></th>
      % for c in data['cols']:
      <th class="sortable {{'num' if c[1] == 'paint_bin' else ''}}"{{!' data-num' if c[1] == 'paint_bin' else ''}}>{{c[0]}}<span class="sort-ind"></span></th>
      % end
    </tr></thead><tbody>
      % for r in data['rows']:
      <tr><td class="mono" data-value="{{r['key']}}"><a href="/material/{{r['key']}}">{{r['key']}}</a></td>
        % for k, cell in enumerate(r['cells']):
        <td class="{{'num' if 0 < k <= bins else 'small'}}" data-value="{{(cell or 0) if 0 < k <= bins else (cell or '')}}">{{(num(cell) if cell else '') if 0 < k <= bins else cell}}</td>
        % end
      </tr>
      % end
    </tbody><tfoot><tr><th>Total</th><th></th>
      % for v in data['totals']:
      <th class="num">{{num(v)}}</th>
      % end
      <th></th></tr></tfoot></table></div></div>
  <div class="card"><div class="card-header"><h3>Material by planner</h3><span class="muted small">Click a planner to filter</span></div><div class="card-body">{{!pie}}</div></div>
</div>
% else:
% ctl = data['control']
% status_note = status_notes
<div class="ind-row" style="margin-top:1rem;grid-template-columns:minmax(0,1fr) 20rem">
  <div class="card"><div class="card-header"><h3>{{i18n.t(dict(pages)[page])}}</h3><span class="muted small">{{num(len(data['rows']))}} · {{data['key_header']}}</span>
    % if limit_months and any(kind == 'min' for _h, kind, _a in data['cols']):
    <span class="muted small limit-months" data-tip="{{limit_tip}}">Minimum and maximum: calculation of {{', '.join(name for name, _loops in limit_months)}}</span>
    % end
    % if data.get('estimated'):
    <span class="muted small" data-tip="{{estimate_tip}}">≈ estimated from the demand: {{data['estimated']}}</span>
    % end
  </div>
  <div class="table-wrap" style="max-height:34rem"><table class="data needs" data-table><thead><tr><th class="sortable">{{data['key_header']}}<span class="sort-ind"></span></th>
    % for header, kind, arg in data['cols']:
    % numeric = kind not in ('desc', 'tn', 'osu', 'visual')
    <th class="sortable {{'num' if numeric else ''}} {{'ctl' if kind == 'pos' and ctl and arg == ctl else ''}}"{{!' data-num' if numeric or kind == 'visual' else ''}} data-tip="{{col_tip(header, kind, arg)}}">{{header}}<span class="sort-ind"></span></th>
    % end
  </tr></thead><tbody>
    % for r in data['rows']:
    % cv = {kind: cell for (header, kind, arg), cell in zip(data['cols'], r['cells']) if kind in ('min', 'max')}
    % ctlv = next((cell for (header, kind, arg), cell in zip(data['cols'], r['cells']) if kind == 'pos' and ctl and arg == ctl), None)
    % dash = lambda v: '—' if v in (None, '') else num(v)
    % est = r.get('estimate')
    <tr><td class="mono" data-value="{{r['key']}}">{{r['key']}}{{!disc_badge(r['key'], True) if disc_badges else ''}}</td>
      % for (header, kind, arg), cell in zip(data['cols'], r['cells']):
      %   if kind == 'visual':
      <td data-value="{{rank[cell]}}"><span class="status {{tone[cell]}}" data-tip="{{!tipjson(i18n.t(label[cell]), [(i18n.t('Stock at the control point'), dash(ctlv), None), (i18n.t('Estimated minimum' if est else 'Minimum'), dash(cv.get('min')), None), (i18n.t('Estimated maximum' if est else 'Maximum'), dash(cv.get('max')), None)], i18n.translate(status_note[cell]))}}">{{label[cell]}}</span></td>
      %   elif kind in ('min', 'max') and est:
      <td class="num est" data-value="{{cell or 0}}" data-tip="{{!tipjson(i18n.t('Estimated from the demand'), [(i18n.translate(window_label), num(est['total']), None), (i18n.t('Average per month'), num(est['average']), None), (i18n.t('Share of the page'), i18n.fmt_num(est['share'], 1) + ' %', None)], i18n.translate(estimate_note))}}">≈ {{num(cell)}}</td>
      %   elif kind in ('desc', 'tn', 'osu'):
      <td class="small" data-value="{{cell or ''}}">{{cell or ''}}{{!disc_badge(cell, True) if kind == 'osu' and cell and disc_badges else ''}}</td>
      %   else:
      <td class="num {{'ctl' if kind == 'pos' and ctl and arg == ctl else ''}} {{'num-neg' if kind == 'demand' and header == 'Backlog' and cell else ''}}" data-value="{{cell or 0}}">{{num(cell) if cell else ''}}</td>
      %   end
      % end
    </tr>
    % end
  </tbody></table></div></div>
  <div class="card"><div class="card-header"><h3>Demand by material and month</h3></div>
    <div class="table-wrap" style="max-height:34rem"><table class="data pivot" data-table><thead><tr><th class="sortable">{{data['key_header']}}<span class="sort-ind"></span></th>
      % for l in month_labels:
      <th class="sortable num" data-num>{{l}}<span class="sort-ind"></span></th>
      % end
    </tr></thead><tbody>
      % for key, tnv, vals in side:
      <tr><td class="mono small" title="{{tnv}}">{{key}}</td>
        % for v in vals:
        <td class="num" data-value="{{v or 0}}">{{num(v) if v else ''}}</td>
        % end
      </tr>
      % end
    </tbody></table></div></div>
</div>
<div class="ind-row2" style="margin-top:1rem">
  <div class="card"><div class="card-header"><h3>{{i18n.t('Demand by period' if page in ('a2f', 'a10') else 'Monthly demand')}}</h3><span class="legend">
    % for i, y in enumerate(legend_year):
    <span class="lg" data-f="year:{{y}}"><i class="sw s{{i % 8}}"></i>{{y}}</span>
    % end
  </span></div><div class="card-body">{{!chart_year}}</div></div>
  <div class="card"><div class="card-header"><h3>{{i18n.t('Demand by type' if page in ('a2f', 'a10') else 'Monthly demand by MRP element')}}</h3><span class="legend">
    % for i, e in enumerate(legend_elem):
    <span class="lg" data-f="element:{{e}}"><i class="sw s{{i % 8}}"></i>{{e}}</span>
    % end
  </span></div><div class="card-body">{{!chart_elem}}</div></div>
</div>
% if pie:
<div class="card" style="margin-top:1rem"><div class="card-header"><h3>Annual demand</h3><span class="muted small">Demand by material in the selected period · click a material to filter</span></div><div class="card-body">{{!pie}}</div></div>
% end
% end
% end
