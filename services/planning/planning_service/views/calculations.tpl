% rebase('layout', title='Calculations')
% months = [('%02d' % i, config.MONTH_NAMES[i - 1]) for i in range(1, 13)]
% default_month = selected_month or '%02d' % clock.now().month
<div class="page-header"><div class="grow"><h1>Kanban calculations</h1><div class="sub">Size the cards of a loop (or of a single machine) for a month.</div></div></div>
<form method="post" class="card"><div class="filterbar">
  <div class="field"><label for="loop">Loop</label><select id="loop" name="loop" required>
    <option value="">— select —</option>
    % for l in loops:
    <option value="{{l['number']}}" {{'selected' if l['number'] == selected_loop else ''}}>{{l['number']}}{{' — ' + l['description'] if l['description'] else ''}}</option>
    % end
    </select></div>
  <div class="field"><label for="machine_id">Machine</label><select id="machine_id" name="machine_id">
    <option value="0">All machines of the loop</option>
    % for m in machines:
    <option value="{{m['id']}}" data-loop="{{m['loop_num']}}" {{'selected' if m['id'] == selected_machine else ''}}>{{m['code']}} (loop {{m['loop_num']}})</option>
    % end
    </select></div>
  <div class="field"><label for="month">Month</label><select id="month" name="month">
    % for value, label in months:
    <option value="{{value}}" {{'selected' if value == default_month else ''}}>{{value}} · {{label}}</option>
    % end
    </select></div>
  <button class="btn emphasized" type="submit" data-busy>{{!icon('calculator')}} Calculate</button>
</div></form>
<details class="card" style="padding:.5rem 1rem">
  <summary><strong>Runner rule</strong> <span class="muted small">— {{'Pareto of the planned operating time, ' + str(int(rule['pareto_percent'])) + ' %' if rule['rule'] == 'pareto' else 'share of the demand, ' + str(int(rule['share_percent'])) + ' %'}}</span></summary>
  <form method="post" action="/calculations/rule" class="filterbar" style="margin-top:.75rem">
    <div class="field"><label for="runner_rule">Rule</label><select id="runner_rule" name="runner_rule">
      <option value="pareto" {{'selected' if rule['rule'] == 'pareto' else ''}}>Pareto of the POT (guide, step 3)</option>
      <option value="share" {{'selected' if rule['rule'] == 'share' else ''}}>Share of the demand</option></select></div>
    <div class="field"><label for="runner_pareto_percent">Pareto limit (70–90 %)</label><input type="number" id="runner_pareto_percent" name="runner_pareto_percent" min="70" max="90" value="{{int(rule['pareto_percent'])}}"></div>
    <div class="field"><label for="runner_share_percent">Minimum share (%)</label><input type="number" id="runner_share_percent" name="runner_share_percent" min="0" max="100" step="1" value="{{int(rule['share_percent'])}}"></div>
    <button class="btn" type="submit">Save rule</button>
  </form>
  <p class="muted small" style="margin:.5rem 0 0">The part numbers that together occupy the chosen share of the planned operating time (demand × cycle time) are runners and get the full formula K = RE + LO + WI + SA; the others are exotics (one card per NPK of demand).</p>
</details>
% if summary:
<p class="muted small" style="margin:.25rem 0 .75rem">The demand of the calculation is the net need: only the MRP elements ResOrd, NecDep, SolCnt, OrdCli and SolOpl (assembly) and PrgRem (export) count; the demand of the month plus the backlog (the open requirements due before the current week, without counting twice the lines of the month itself) is netted against the balance, which is the own stock plus the free stock of the treated and pre-machined materials below it in the bill of material (BoM down, shown under each material). The balance covers the needs in date order and only what it does not cover is produced.</p>
% end
% if summary and summary.get('capacity_limited'):
<div class="strip warning">{{!icon('alert')}}<div>The demand needs {{fmt_number(summary['capacity_required'], 1)}} % of the effective capacity (OEE and set-ups included). The calculation was limited to 100 %: the demands were reduced proportionally. Review the capacity or the demand.</div></div>
% end
% if summary:
<div class="kpis">
  <div class="kpi info"><div class="label">Materials</div><div class="value">{{summary['total_materials']}}</div><div class="hint">{{summary['runners']}} runners · {{summary['defines']}} define · {{summary['exotics']}} exotic · {{summary['no_demand']}} no demand</div></div>
  % series = {x: sum(1 for r in results if x in disc_label(r['material']).split('/')) for x in ('5X', '3X')}
  % if series['5X'] or series['3X']:
  <div class="kpi"><div class="label">Disc series</div><div class="value">{{sum(1 for r in results if disc_label(r['material']))}}</div><div class="hint">{{' · '.join('%s: %s' % (i18n.translate('Disc ' + x), n) for x, n in series.items() if n)}}</div></div>
  % end
  <div class="kpi positive"><div class="label">Total kanbans</div><div class="value">{{fmt_number(summary['total_kanbans'])}}</div></div>
  <div class="kpi positive"><div class="label">Pieces in kanbans</div><div class="value">{{fmt_number(summary['total_pieces'])}}</div></div>
  % if summary['scope'] == 'loop':
  <div class="kpi"><div class="label">Working days</div><div class="value">{{summary['pot_days']}}</div><div class="hint">POT {{fmt_number(summary['pot_total'])}} min</div></div>
  <div class="kpi"><div class="label">Applied OEE</div><div class="value">{{fmt_number(summary['applied_oee_percent'], 1)}} %</div></div>
  <div class="kpi {{'negative' if summary.get('capacity_limited') else ''}}"><div class="label">Capacity use</div><div class="value">{{fmt_number(summary['capacity_efficiency'], 1)}} %</div><div class="hint">Demand × TC + set-ups ÷ (POT × OEE)</div>
    % if summary.get('capacity_limited'):
    <div class="hint">Needs {{fmt_number(summary['capacity_required'], 1)}} %</div>
    % end
  </div>
  <div class="kpi"><div class="label">Weighted TC</div><div class="value">{{fmt_number(summary['weighted_tc'], 3)}}</div><div class="hint">min/piece</div></div>
  <div class="kpi"><div class="label">Average takt time</div><div class="value">{{fmt_number(summary['avg_takt_time'], 2)}}</div></div>
  % end
</div>
<div class="card">
  <div class="table-toolbar"><input type="search" placeholder="Search results…" aria-label="Search results" data-table-filter="#calc-table"><span class="grow"></span>
    <button class="btn sm transparent" data-export-csv="#calc-table" data-filename="kanban_loop_{{summary['loop']}}_{{summary['evaluation_month']}}">{{!icon('download')}} CSV</button></div>
  <div class="table-wrap" style="max-height:70vh"><table class="data" id="calc-table" data-table><thead><tr>
    <th class="sortable">Machine<span class="sort-ind"></span></th><th class="sortable" data-value="Material">Material<span class="sort-ind"></span><div class="small muted" style="font-weight:400">BoM down (free stock)</div></th><th>Description</th><th class="sortable">Class<span class="sort-ind"></span></th>
    % for key, label in [('share_percent', 'Share %'), ('month_demand', 'Month'), ('backlog', 'Backlog'), ('stock_total', 'Balance'), ('monthly_demand', 'Net demand'), ('material_tc', 'TC'), ('npk', 'NPK'), ('pieces_per_day', 'Pieces/day'), ('takt_time', 'Takt'), ('re', 'RE'), ('lo', 'LO'), ('wi', 'WI'), ('wa', 'WA'), ('sa1', 'SA1'), ('sa2', 'SA2'), ('sa_total', 'SA'), ('kanbans', 'Kanbans'), ('total_kanban_pieces', 'Pieces'), ('stock_own', 'Stock'), ('stock_wip', 'WIP'), ('stock_days', 'Stock days'), ('market_min', 'Min'), ('market_max', 'Max'), ('chute_max', 'Chute max')]:
    <th class="sortable num" data-num>{{label}}<span class="sort-ind"></span></th>
    % end
  </tr></thead><tbody>
  % for r in results:
    % cls = {'Runner': 'info', 'Define': 'warning', 'Exotic': 'critical'}.get(r['classification'], 'neutral')
    <tr><td>{{r.get('machine_code', '')}}</td><td class="nowrap sk-material" data-value="{{r['material']}}"><strong>{{r['material']}}</strong>
      % down = bom.get(r['material'])
      % if down:
      <ul class="bom-down calc-bom" aria-label="BoM down (free stock)">
        % for i in down['items']:
        <li style="--lv:{{i['level']}}" class="{{'counted' if i['counted'] else ''}}" title="{{i['description']}}{{(' · ' + i18n.translate('In the balance') + ': ' + fmt_number(i['pieces'])) if i['counted'] else ''}}"><span class="bom-down-pn"><a href="/bom?material={{url_quote(i['material'])}}">{{i['material']}}</a></span><span class="bom-down-d">{{i['description']}}</span><span class="bom-down-q">{{fmt_number(i['stock'])}}</span></li>
        % end
        % if down['more']:
        <li class="muted">+{{down['more']}} <span>more components</span></li>
        % end
      </ul>
      % end
      </td><td>{{r['description']}}{{!disc_badge(r['material'])}}{{!(' <span class="status info" title="This material is split over more than one machine: this machine makes this share of its demand.">%s%%</span>' % r['split_share']) if (r.get('split_share') or 100) < 100 else ''}}</td><td><span class="status {{cls}}"{{!' title="The net demand is below the NPK: it cannot fill a full card, so it is exotic (made to order)."' if r.get('below_npk') else ''}}>{{r['classification']}}</span></td>
      <td class="num">{{fmt_number(r['share_percent'], 2)}}</td><td class="num">{{fmt_number(r.get('month_demand', 0))}}</td><td class="num">{{fmt_number(r.get('backlog', 0))}}</td><td class="num" data-tip="Own stock + free stock of the treated and pre-machined materials below (BoM down).">{{fmt_number(r.get('stock_total', 0))}}</td><td class="num" data-tip="(Month + backlog) minus the balance; reduced when the capacity is not enough.">{{fmt_number(r['monthly_demand'])}}</td><td class="num">{{fmt_number(r['material_tc'], 3)}}</td><td class="num">{{fmt_number(r['npk'])}}</td>
      <td class="num">{{fmt_number(r['pieces_per_day'], 1)}}</td><td class="num">{{fmt_number(r['takt_time'], 2)}}</td><td class="num">{{fmt_number(r['re'], 2)}}</td><td class="num">{{fmt_number(r['lo'], 2)}}</td>
      <td class="num">{{fmt_number(r['wi'], 2)}}</td><td class="num" title="{{{'plan': 'WA from the planned demand', 'pull': 'WA from the maximum pull of the OEE data'}.get(r.get('wa_basis'), 'WA from the parameter Maximum pull')}}">{{fmt_number(r.get('wa', 0), 0)}}</td><td class="num" title="{{'RTloop-delta from the imported OEE history' if r.get('sa_basis') == 'history' else 'RTloop-delta from the average OEE of the last 3 months'}}">{{fmt_number(r.get('sa1', 0), 2)}}</td><td class="num">{{fmt_number(r.get('sa2', 0), 2)}}</td><td class="num">{{fmt_number(r['sa_total'], 2)}}</td><td class="num"><strong>{{fmt_number(r['kanbans'])}}</strong></td><td class="num">{{fmt_number(r['total_kanban_pieces'])}}</td>
      <td class="num">{{fmt_number(r.get('stock_own', 0))}}</td><td class="num" title="{{', '.join('%s: %s' % (c['material'], fmt_number(c['pieces'])) for c in r.get('stock_chain', []))}}">{{fmt_number(r.get('stock_wip', 0))}}</td><td class="num">{{fmt_number(r['stock_days'], 1)}}</td>
      % if r['classification'] == 'Exotic':
      <td class="num" data-tip="Make to order: nothing is kept in the supermarket, so there is no minimum.">MTO</td><td class="num" data-tip="Make to order: nothing is kept in the supermarket, so there is no maximum.">MTO</td>
      % else:
      <td class="num">{{fmt_number(r['market_min'])}}</td><td class="num">{{fmt_number(r['market_max'])}}</td>
      % end
      <td class="num">{{fmt_number(r.get('chute_max', 0))}}</td></tr>
  % end
  </tbody></table></div>
</div>
% else:
<div class="card"><div class="empty">{{!icon('calculator')}}<div>Choose a loop and a month, then press <strong>Calculate</strong>.</div></div></div>
% end
