% rebase('layout', title='Schedule')
<div class="page-header"><div class="grow"><h1>Production schedule</h1><div class="sub">Shop-floor view: only what has to be produced for an MRP controller (after the stock), nearest delivery first. Only finished materials are listed.</div></div>
  <div class="actions"><button class="btn" onclick="window.print()">{{!icon('print')}} Print</button></div></div>
% include('partials/schedule_tabs', current='/schedule', controller=controller)
<form method="get" class="card"><div class="filterbar">
  <div class="field"><label for="mrp">MRP controller</label><input type="text" id="mrp" name="mrp" value="{{controller}}" list="mrp-list" placeholder="e.g. L09" style="text-transform:uppercase" required>
    <datalist id="mrp-list">{{!''.join('<option value="%s">' % c for c in controllers)}}</datalist></div>
  <div class="field"><label for="horizon">Horizon</label><select id="horizon" name="horizon">
    % for h in horizons:
    <option value="{{h}}" {{'selected' if h == horizon else ''}}>Next {{h}} days</option>
    % end
    <option value="0" {{'selected' if horizon == 0 else ''}}>Everything</option></select></div>
  <button class="btn emphasized" type="submit">{{!icon('clipboard')}} Show</button>
</div></form>
% if not controller:
<div class="card"><div class="empty">{{!icon('clipboard')}}<div>Enter the MRP controller of your area to see its schedule.</div>
  <p class="muted small">Assembly: {{', '.join(assembly_elements)}} · Export: {{', '.join(export_elements)}}</p></div></div>
% elif not data['summary']['exists_in_database']:
<div class="strip warning">{{!icon('alert')}}<div>No assembly or export demand was found for controller <strong>{{controller}}</strong>.</div></div>
% else:
% s = data['summary']
% notes_on = can('GET', '/schedule/notes')
<div class="kpis">
  <div class="kpi info"><div class="label">Lines</div><div class="value">{{s['rows']}}</div><div class="hint">{{s['materials']}} materials</div></div>
  <div class="kpi negative"><div class="label">Overdue lines</div><div class="value">{{s['overdue']}}</div></div>
  % if type_on:
  <div class="kpi"><div class="label">Assembly to produce</div><div class="value">{{fmt_number(s['assembly_qty'])}}</div><div class="hint">{{s['assembly_rows']}} lines</div></div>
  <div class="kpi"><div class="label">Export to produce</div><div class="value">{{fmt_number(s['export_qty'])}}</div><div class="hint">{{s['export_rows']}} lines</div></div>
  % end
  <div class="kpi positive"><div class="label">To produce</div><div class="value">{{fmt_number(s['to_produce_qty'])}}</div><div class="hint">after stock</div></div>
</div>
% if s['done_rows']:
<div class="strip success">{{!icon('check')}}<div>{{s['done_rows']}} lines completely produced (crossed out below, not in the totals).</div></div>
% end
% if s['partial_rows']:
<div class="strip info">{{!icon('info')}}<div>{{s['partial_rows']}} lines partly produced: only what is still missing counts in the totals.</div></div>
% end
% if s['excess_rows']:
<div class="strip success">{{!icon('check')}}<div>{{s['excess_rows']}} lines covered by the excess of lines produced above what they needed ({{s['excess_full_rows']}} completely: they leave the totals).</div></div>
% end
% if s['covered_rows']:
<div class="strip info">{{!icon('info')}}<div>{{s['covered_rows']}} lines already covered by the stock are not shown.</div></div>
% end
% if s['hidden_materials']:
<div class="strip info">{{!icon('info')}}<div>{{s['hidden_materials']}} pre-machined or treated materials are not shown.</div></div>
% end
<div class="card">
  <div class="table-toolbar"><input type="search" placeholder="Filter…" aria-label="Filter schedule" data-table-filter="#sched-table"><span class="grow"></span>
    <button class="btn sm transparent" data-export-csv="#sched-table" data-filename="schedule_{{controller}}">{{!icon('download')}} CSV</button></div>
  <div class="table-wrap" style="max-height:72vh"><table class="data" id="sched-table" data-mrp="{{controller}}"><thead><tr><th>Produced</th><th>Date</th><th>Due</th>{{!'<th>Type</th>' if type_on else ''}}<th>Material</th><th>Description</th><th class="num">Quantity</th><th class="num">Stock</th><th class="num">To produce</th><th class="num">Missing</th><th>Customers</th>{{!'<th class="no-print">Notes</th>' if notes_on else ''}}</tr></thead><tbody>
  % can_mark = can('POST', '/schedule/done')
  % for r in data['rows']:
    % d = r['done']
    % state = 'done' if r['finished'] else ('covered' if r['covered_full'] else ('partial ' if r['produced'] or r['covered'] else '') + ('st-overdue' if r['days'] < 0 else ('st-urgent' if r['days'] <= 3 else '')))
    <tr class="{{state}}" data-material="{{r['material']}}" data-date="{{r['date']}}" data-type="{{r['type']}}" data-qty="{{r['to_produce']}}">
      <td class="nowrap"><div class="produced-cell"><input type="number" class="produced-qty" data-produced min="0" step="1" inputmode="numeric" value="{{r['produced'] or ''}}" placeholder="0"{{'' if can_mark else ' disabled'}} aria-label="Quantity produced"><span data-done-at>{{d['at'] if d else ''}}</span><span data-cover>{{('Excess: ' + fmt_number(r['excess'])) if r['excess'] else (('Covered by the excess of ' + fmt_date(r['covered_from'])) if r['covered_full'] else ((fmt_number(r['covered']) + ' from the excess of ' + fmt_date(r['covered_from'])) if r['covered'] else ''))}}</span></div></td><td class="nowrap">{{i18n.weekday_abbr(date.fromisoformat(str(r['date'])[:10]))}} {{fmt_date(r['date'])}}</td><td>{{fmt_due(r['days'])}}</td>
      % if type_on:
      <td><span class="status {{'info' if r['type'] == TYPE_ASSEMBLY else 'warning'}}">{{type_labels[r['type']]}}</span></td>
      % end
      <td><a href="/material/{{url_quote(r['material'])}}"><strong>{{r['material']}}</strong></a></td><td>{{r['description']}}{{!disc_badge(r['material'])}}</td>
      <td class="num">{{fmt_number(r['quantity'])}}</td><td class="num">{{fmt_number(r['stock'])}}</td>
      <td class="num">{{fmt_number(r['to_produce'])}}</td>
      <td class="num" data-missing>{{!('<span class="status negative">%s</span>' % fmt_number(r['remaining'])) if r['remaining'] else '<span class="status positive">0</span>'}}</td><td class="small">{{', '.join(r['customers'])}}</td>
      % if notes_on:
      % n = note_counts.get(note_key(r['material'], r['date']), 0)
      <td class="no-print"><button type="button" class="btn sm transparent note-btn{{' has-notes' if n else ''}}" data-note-open title="Notes of this line" aria-label="Notes of this line">{{!icon('chat')}}<span class="note-count" data-note-count>{{n or ''}}</span></button></td>
      % end
    </tr>
  % end
  % if not data['rows']:
    <tr><td colspan="{{10 + (1 if type_on else 0) + (1 if notes_on else 0)}}"><div class="empty" style="padding:1.5rem">Nothing to produce in this horizon.</div></td></tr>
  % end
  </tbody></table></div>
</div>
% if notes_on:
% include('partials/notes_dialog', reasons=reasons, can_write=can('POST', '/schedule/notes'))
% end
% end
<script src="{{asset('js/schedule.js')}}"></script>
