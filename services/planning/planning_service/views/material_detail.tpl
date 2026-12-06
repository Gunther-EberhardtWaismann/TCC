% rebase('layout', title='Material ' + code, active=active)
% reg = d['registered']
<div class="page-header"><div class="grow"><div class="breadcrumbs"><a href="/bom">Bill of materials</a> › {{code}}</div>
  <h1 class="mono">{{code}}</h1><div class="sub">{{title_text or 'No description found'}}{{!disc_badge(code)}}</div></div>
  <div class="actions">
    % if reg:
    <a class="btn" href="/materials/{{reg['id']}}/edit">{{!icon('edit')}} Edit material</a>
    % end
    <form method="get" action="/material" class="actions" style="flex-wrap:nowrap"><input type="search" name="code" placeholder="Another material…" aria-label="Material code" style="width:11rem"><button class="btn" type="submit">{{!icon('search')}}</button></form>
  </div></div>
% if not d['known']:
<div class="strip warning">{{!icon('alert')}}<div>Material <strong>{{code}}</strong> was not found in the registered materials, stock, requirements or the SAP routing data.</div></div>
% else:
<div class="kpis">
  % total_stock = sum(s['available_qty'] or 0 for s in d['stock'])
  <div class="kpi {{'positive' if total_stock > 0 else ''}}"><div class="label">Available stock</div><div class="value">{{fmt_number(total_stock)}}</div><div class="hint">{{len(d['stock'])}} storage locations</div></div>
  <div class="kpi info"><div class="label">Open demand</div><div class="value">{{fmt_number(sum(x['quantity'] or 0 for x in d['demand']))}}</div><div class="hint">{{sum(x['lines'] for x in d['demand'])}} requirement lines</div></div>
  <div class="kpi"><div class="label">Nominal size</div><div class="value">{{nominal['size'] if nominal else '—'}}</div><div class="hint">{{{'description': 'from the description', 'vno': 'VNO description rule', 'inherited': 'inherited from ' + (nominal['from'] if nominal else '')}.get(nominal['source'], '') if nominal else ('no routing: not classified' if not d['routings'] else 'not found in the description or above')}}</div></div>
  % if d['routings']:
  <div class="kpi"><div class="label">AAP</div><div class="value" style="font-size:1rem">{{!aap_badge(code).replace('class="aap', 'class="aap aap-first', 1) if aap_areas else '—'}}</div><div class="hint">{{((aap_areas[0]['name'] or aap_areas[0]['code']) + (' · +%d' % (len(aap_areas) - 1) if len(aap_areas) > 1 else '')) if aap_areas else 'no supply area (PKHD) found for this material'}}</div></div>
  % end
  % if disc_info:
  <div class="kpi"><div class="label">Disc series</div><div class="value">{{'/'.join(s for s in ('3X', '5X') if s in disc_info['types'])}}</div><div class="hint">{{{'description': i18n.translate('from the description'), 'down': i18n.translate('inherited from the disc %s above' % disc_info['from']), 'up': i18n.translate('inherited from the disc %s below' % disc_info['from'])}.get(disc_info['source'], '')}}</div></div>
  % end
  <div class="kpi"><div class="label">Routings</div><div class="value">{{len(d['routings'])}}</div></div>
  <div class="kpi"><div class="label">Operations</div><div class="value">{{len(d['operations'])}}</div></div>
  <div class="kpi"><div class="label">Components</div><div class="value">{{len(d['components'])}}</div><div class="hint">used in {{len(d['used_in'])}} materials</div></div>
</div>

% if reg:
<div class="card"><div class="card-header"><h3>Registered kanban data</h3></div><div class="card-body"><div class="form-grid">
  <dl class="kv"><dt>Family</dt><dd>{{family_label(reg['family']) or '—'}}</dd><dt>MRP controller</dt><dd>{{reg['mrp_controller'] or '—'}}</dd><dt>TN</dt><dd>{{reg['tn'] or '—'}}</dd></dl>
  <dl class="kv"><dt>Loop</dt><dd>{{reg['loop_num'] or '—'}}</dd><dt>Machine</dt><dd>{{reg['machine_code'] or '—'}}</dd><dt>Cycle time</dt><dd>{{fmt_number(reg['cycle_time'], 2)}} min</dd>
    <dt>Cycle time per MAE</dt><dd>
    % for c in d['cycle_times']:
    <span class="status neutral"><span translate="no">{{c['code']}}</span> · {{fmt_number(c['cycle_time'], 2)}} min</span>
    % end
    {{'' if d['cycle_times'] else '—'}}</dd></dl>
  <dl class="kv"><dt>Pieces per cart</dt><dd>{{reg['pieces_per_cart']}}</dd><dt>Lot size</dt><dd>{{reg['lot_size'] or '—'}}</dd><dt>Machined / treated stock</dt><dd>{{fmt_number(reg['machined_stock'])}} / {{fmt_number(reg['treated_stock'])}}</dd></dl>
</div></div></div>
% end

% if d['routings']:
<div class="card"><div class="card-header"><h3>Routings</h3></div><div class="table-wrap"><table class="data"><thead><tr><th>Group</th><th>Alternative</th><th>Description</th><th>Status</th><th>Usage</th><th class="num">Lot size</th><th>Unit</th><th>Valid from</th></tr></thead><tbody>
  % for r in d['routings']:
  <tr><td class="mono">{{r['group_no']}}</td><td>{{r['group_counter']}}</td><td>{{r['description']}}</td><td>{{status_labels.get(r['status'], r['status'])}}</td><td>{{r['usage']}}</td><td class="num">{{fmt_number(r['lot_size_from'])}} – {{fmt_number(r['lot_size_to'])}}</td><td>{{r['unit']}}</td><td>{{fmt_date(r['valid_from'])}}</td></tr>
  % end
  </tbody></table></div></div>
% end

% if d['operations']:
<div class="card"><div class="card-header"><h3>Operations</h3><span class="muted small">Standard values 1–3: the meaning (set-up, machine, labor) depends on the work center's standard value key.</span></div>
  <div class="table-wrap"><table class="data"><thead><tr><th>Alt.</th><th>Op.</th><th>Text</th><th>Work center</th><th>Control key</th><th class="num">Base qty</th><th class="num">Std 1</th><th class="num">Std 2</th><th class="num">Std 3</th></tr></thead><tbody>
  % for o in d['operations']:
  <tr><td>{{o['group_counter']}}</td><td>{{o['op_no']}}</td><td>{{o['description']}}{{!('<div class="small muted">%s</div>' % o['description2'].replace('<', '&lt;')) if o['description2'] else ''}}</td>
    <td>{{!('<a href="/work-centers/%s">%s</a>' % (url_quote(o['work_center']), o['work_center'])) if o['work_center'] else '—'}}</td><td>{{o['control_key']}}</td><td class="num">{{fmt_number(o['base_qty'])}} {{o['unit']}}</td>
    <td class="num">{{fmt_number(o['std_value_1'], 3)}} {{o['std_unit_1'] if o['std_value_1'] else ''}}</td><td class="num">{{fmt_number(o['std_value_2'], 3)}} {{o['std_unit_2'] if o['std_value_2'] else ''}}</td><td class="num">{{fmt_number(o['std_value_3'], 3)}} {{o['std_unit_3'] if o['std_value_3'] else ''}}</td></tr>
  % end
  </tbody></table></div></div>
% end

% if d['components']:
<div class="card"><div class="card-header"><h3>Components</h3></div><div class="table-wrap"><table class="data"><thead><tr><th>Alt.</th><th>Item</th><th>Component</th><th>Description</th><th class="num">Quantity</th><th>Unit</th><th>Operation</th><th>Work center</th><th class="num">Stock</th></tr></thead><tbody>
  % for c in d['components']:
  % ci = component_info.get(c['component'], {})
  <tr><td>{{!md04_badge(c)}}{{c['group_counter']}}</td><td>{{c['item_no']}}</td><td class="mono"><a href="/material/{{url_quote(c['component'])}}"><strong>{{c['component']}}</strong></a></td><td class="small">{{descriptions.get(c['component'], '')}}{{!disc_badge(c['component'])}}</td>
    <td class="num">{{fmt_number(c['quantity'], 3)}}</td><td>{{c['unit']}}</td><td>{{c['operation_no'] or '—'}}</td>
    <td>{{!('<a href="/work-centers/%s">%s</a>' % (url_quote(c['work_center']), c['work_center'])) if c['work_center'] else '—'}}</td><td class="num">{{fmt_number(ci.get('stock')) if ci.get('stock') is not None else '—'}}</td></tr>
  % end
  </tbody></table></div></div>
% end

% if d['used_in']:
<div class="card"><div class="card-header"><h3>Used in</h3></div><div class="table-wrap"><table class="data"><thead><tr><th>Parent material</th><th>Description</th><th class="num">Quantity</th><th>Unit</th><th>Operation</th><th>Work center</th></tr></thead><tbody>
  % for u in d['used_in'][:200]:
  <tr><td class="mono"><a href="/material/{{url_quote(u['parent_material'])}}"><strong>{{u['parent_material']}}</strong></a></td><td class="small">{{descriptions.get(u['parent_material'], '')}}{{!disc_badge(u['parent_material'])}}</td><td class="num">{{fmt_number(u['quantity'], 3)}}</td><td>{{u['unit']}}</td><td>{{!md04_badge(u)}}{{'' if u.get('source') == 'md04' else (u['operation_no'] or '—')}}</td>
    <td>{{!('<a href="/work-centers/%s">%s</a>' % (url_quote(u['work_center']), u['work_center'])) if u['work_center'] else '—'}}</td></tr>
  % end
  </tbody></table></div>
  % if len(d['used_in']) > 200:
  <div class="card-body small muted">Showing 200 of {{len(d['used_in'])}}.</div>
  % end
</div>
% end

% if d['stock']:
<div class="card"><div class="card-header"><h3>Warehouse stock</h3></div><div class="table-wrap"><table class="data"><thead><tr><th>Plant</th><th>Storage location</th><th class="num">Quants</th><th class="num">Total</th><th class="num">Available</th><th class="num" data-tip="Stock with a category (Q, S or R) is blocked balance: it does not count as available stock.">Blocked</th></tr></thead><tbody>
  % for s in d['stock']:
  <tr><td>{{s['plant']}}</td><td>{{!storage_cell(s['storage_location'])}}</td><td class="num">{{s['quants']}}</td><td class="num">{{fmt_number(s['total_qty'])}}</td><td class="num">{{fmt_number(s['available_qty'])}}</td><td class="num">{{fmt_number(s['blocked_qty'])}}</td></tr>
  % end
  </tbody></table></div></div>
% end

% if d['demand']:
<div class="card"><div class="card-header"><h3>Requirements by MRP element</h3></div><div class="table-wrap"><table class="data"><thead><tr><th>MRP element</th><th class="num">Lines</th><th class="num">Quantity</th><th>First date</th><th>Last date</th></tr></thead><tbody>
  % for x in d['demand']:
  <tr><td>{{x['mrp_element']}}</td><td class="num">{{x['lines']}}</td><td class="num">{{fmt_number(x['quantity'])}}</td><td>{{fmt_date(x['first_date'])}}</td><td>{{fmt_date(x['last_date'])}}</td></tr>
  % end
  </tbody></table></div></div>
% end
% end
