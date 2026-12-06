% rebase('layout', title='Machine distribution', active='/allocation')
<div class="page-header"><div class="grow"><h1>Machine distribution</h1>
  <div class="sub">Nobody links materials to machines by hand: the platform distributes the materials of each product family and MRP controller over the machines of its loops, leaving out unfinished, treated and pre-machined parts, respecting the nominal sizes, the subcategory tags (3X / 5X) and the devices of each size, and the capacity of each machine in the month (POT × OEE of the parameters the leaders keep). A material stays on one machine when one machine has room for it; otherwise it is split over several machines in whole kanban cards. No machine is planned above 100 %. The calculation and the sequencing use this distribution.</div></div>
  <div class="actions">
    <form method="get" action="/allocation" class="inline"><label class="sr-only" for="a-month">Month</label><select id="a-month" name="month" onchange="this.form.submit()">
      % for m in months:
      <option value="{{m}}" {{'selected' if m == month else ''}}>{{m}}</option>
      % end
    </select></form>
    % if current_user().manager:
    <form method="post" action="/allocation" class="inline"><input type="hidden" name="month" value="{{month}}"><button class="btn emphasized" type="submit">{{!icon('repeat')}} Distribute again</button></form>
    % end
    <a class="btn" href="/sequencing?month={{month}}">{{!icon('bars')}} Sequencing</a>
  </div></div>
<div class="strip info" role="status">{{!icon('info')}}<div>Month {{month}} · distributed {{at or '—'}}. It is distributed again by itself whenever materials, demand, stock, nominal sizes, parameters or the POT calendar change. Work in progress left out: descriptions with {{', '.join(wip_words)}}.</div></div>
<p class="muted small alloc-net">The need of each material is the net demand of the Calculations screen: the demand of the month plus the backlog minus the balance (own stock + WIP of the next levels of the flow). Only the net demand loads the machines; a material the balance covers keeps its machine for its cards, without load or set-up.</p>
% if not result['pools']:
<div class="card"><div class="empty">{{!icon('cpu')}}<div>No pool yet: give the loops a family and an MRP controller (Loops › Edit).</div></div></div>
% end
% for p in result['pools']:
% problems = [i for i in p['items'] if i['reason']]
<div class="card">
  <div class="card-header"><strong>{{family_label(p['family'])}} · MRP controller {{p['controller']}}</strong>
    <span class="muted small">{{len(p['machines'])}} machines · {{len(p['items'])}} materials with need · {{sum(1 for i in p['items'] if i.get('parts'))}} split · {{len(p['wip'])}} WIP left out</span></div>
  <div class="table-wrap"><table class="data"><thead><tr><th>Machine</th><th>Loop</th><th>Nominal sizes</th><th>Subcategories</th><th class="num">Capacity (min)</th><th class="num">Load (min)</th><th style="min-width:12rem">Capacity use</th><th class="num">Set-ups</th><th class="num">Materials</th><th>Capacity from</th></tr></thead><tbody>
  % for m in p['machines']:
  % use = m['use'] or 0
  <tr><td><strong>{{m['code']}}</strong></td><td>{{m['loop']}}</td><td>{{', '.join(str(s) for s in m['sizes']) or 'All'}}</td><td>{{', '.join(m.get('tags') or []) or 'All'}}</td>
    <td class="num">{{fmt_number(m['capacity'])}}</td><td class="num">{{fmt_number(m['load'])}}</td>
    <td><div class="alloc-bar"><span class="{{'over' if use > 100 else ('high' if use > 85 else '')}}" style="width:{{min(100, use)}}%"></span></div>
      <span class="small">{{fmt_number(use, 1)}} %</span>
      % if m.get('short_minutes'):
      <div class="small negative-text" title="The demand on this machine needs {{fmt_number(m['required'], 1)}} % of its capacity: the materials are planned in proportion (at least one card each).">{{fmt_number(m['short_minutes'])}} min not planned</div>
      % end
    </td>
    <td class="num">{{m['setups']}}</td><td class="num">{{len(m['materials'])}}</td>
    <td class="small">{{ {'calendar': 'POT calendar', 'parameters': 'Parameters', 'machine': 'Machine (no parameters)'}.get(m['pot_source'], m['pot_source']) }} · OEE {{fmt_number(m['oee'] * 100, 1)}} %</td></tr>
  % end
  </tbody></table></div>
  % if p.get('short_pieces'):
  <div class="strip warning" role="status">{{!icon('alert')}}<div>The need of this pool is above the capacity of its machines: {{fmt_number(p['short_pieces'])}} pieces are not planned in the month. No machine is planned above 100 % and every material with need keeps at least one card.</div></div>
  % end
  % if p.get('devices'):
  <details class="alloc-details"><summary>Devices ({{len(p['devices'])}})</summary>
  <div class="table-wrap"><table class="data"><thead><tr><th>Device</th><th class="num">Size</th><th class="num">Quantity</th><th>On the machines</th></tr></thead><tbody>
  % for d in p['devices']:
  <tr><td><strong>{{d['code']}}</strong></td><td class="num">{{d['size']}}</td><td class="num">{{d['quantity']}}</td><td>{{', '.join(d['machines']) or '—'}}</td></tr>
  % end
  </tbody></table></div></details>
  % end
  % if problems:
  <div class="strip negative" role="alert">{{!icon('alert')}}<div><strong>{{len(problems)}} without machine:</strong>
    % for i in problems:
    <div class="small">{{i['material']}} · {{i['description']}} — {{i['reason']}}</div>
    % end
  </div></div>
  % end
  <details class="alloc-details"><summary>Materials of the pool ({{len(p['items'])}})</summary>
  <div class="table-wrap"><table class="data"><thead><tr><th>Material</th><th>Description</th><th class="num">Size</th><th>Subcategory</th><th class="num">Month</th><th class="num">Backlog</th><th class="num">Balance</th><th class="num">Net demand</th><th class="num">Planned</th><th class="num">Load (min)</th><th>Machine</th><th>Machines that take it</th></tr></thead><tbody>
  % for i in p['items']:
  <tr><td><strong>{{i['material']}}</strong></td><td class="small">{{i['description']}}</td><td class="num">{{i['size'] or '—'}}</td><td>{{i.get('subcategory') or '—'}}</td>
    <td class="num">{{fmt_number(i.get('month', i['need']))}}</td><td class="num">{{fmt_number(i.get('backlog', 0))}}</td><td class="num" data-tip="Own stock + WIP of the next levels of the flow (bill of material).">{{fmt_number(i.get('balance', 0))}}</td>
    <td class="num" data-tip="(Month + backlog) minus the balance, as on the Calculations screen: only this loads the machine."><strong>{{fmt_number(i['need'])}}</strong>{{!' <span class="status positive" title="The balance covers all of the need of the month: the material keeps its machine for its cards, without load or set-up.">Covered by the balance</span>' if i.get('covered') else ''}}</td><td class="num">{{fmt_number(i.get('planned', 0))}}{{!(' <span class="status warning" title="Not all of the need fits in the capacity of the month: at least one card is planned.">%s</span>' % fmt_number(i['need'] - i.get('planned', 0))) if i['machine'] and i.get('planned', 0) < i['need'] - 0.05 else ''}}</td><td class="num">{{fmt_number(i['minutes'])}}{{!' <span class="status warning" title="No cycle time: average of the pool">≈</span>' if i.get('no_cycle') else ''}}</td>
    <td>
    % if i.get('parts'):
    % for q in i['parts']:
    <div><strong>{{q['machine']}}</strong> <span class="small muted">{{fmt_number(q['share'], 1)}} % · {{fmt_number(q['need'])}} pcs</span></div>
    % end
    <span class="status info small">Split</span>
    % elif i['machine']:
    <strong>{{i['machine']}}</strong>
    % else:
    <span class="status negative">None</span>
    % end
    </td><td class="small">{{', '.join(i['fits']) or '—'}}</td></tr>
  % end
  </tbody></table></div></details>
  % if p['wip']:
  <details class="alloc-details"><summary>Work in progress left out ({{len(p['wip'])}})</summary><div class="card-body small mono">{{', '.join(p['wip'])}}</div></details>
  % end
</div>
% end
<style>
.alloc-bar { height: .5rem; background: var(--surface-2, #eef0f2); border-radius: .25rem; overflow: hidden; margin-bottom: .15rem; }
.alloc-bar span { display: block; height: 100%; background: var(--positive, #00884a); }
.alloc-bar span.high { background: var(--warning, #ffcf00); } .alloc-bar span.over { background: var(--negative, #ed0007); }
.negative-text { color: var(--negative, #ed0007); font-weight: 600; }
.alloc-details { border-top: 1px solid var(--hairline, #e0e2e5); } .alloc-details summary { cursor: pointer; padding: .6rem 1rem; font-weight: 600; }
</style>
