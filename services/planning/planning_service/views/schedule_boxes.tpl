% rebase('layout', title='Virtual boxes')
<div class="page-header"><div class="grow"><h1>Virtual boxes</h1><div class="sub">Put the pieces produced on the schedule, or covered by the excess of another line, into boxes with a unique serial number. Another person confirms the receipt on the Box receiving tab.</div></div></div>
% include('partials/schedule_tabs', current='/schedule/boxes', controller=controller)
<form method="get" class="card"><div class="filterbar">
  <div class="field"><label for="mrp">MRP controller</label><input type="text" id="mrp" name="mrp" value="{{controller}}" list="mrp-list" placeholder="e.g. L09" style="text-transform:uppercase" required>
    <datalist id="mrp-list">{{!''.join('<option value="%s">' % c for c in controllers)}}</datalist></div>
  <button class="btn emphasized" type="submit">{{!icon('box')}} Show</button>
</div></form>
% if not controller:
<div class="card"><div class="empty">{{!icon('box')}}<div>Enter the MRP controller of your area to put its production into boxes.</div></div></div>
% elif not released:
<div class="strip warning">{{!icon('alert')}}<div><div>The virtual boxes are not released for the MRP controller {{controller}}.</div><div class="small">Ask an administrator to tick this MRP controller on the Boxes by MRP tab of the Administration page.</div>
  % if can('GET', '/admin/schedule-boxes'):
  <a class="btn sm" href="/admin/schedule-boxes">{{!icon('sliders')}} Release MRP controllers</a>
  % end
</div></div>
% else:
% can_create = can('POST', '/schedule/boxes')
<div class="card" id="box-maker" data-mrp="{{controller}}" data-max="{{parameter('schedule.box_batch')}}">
  <div class="card-header"><strong>Pieces to put in boxes</strong> <span class="muted small">Lines with a quantity produced or covered by the excess of another line.</span></div>
  % if not groups:
  <div class="card-body"><div class="empty">{{!icon('box')}}<div>No line of this MRP controller has pieces to put in boxes. Enter the quantity produced on the Schedule tab first.</div></div></div>
  % else:
  <div class="table-wrap" style="max-height:60vh"><table class="data box-lines" id="box-lines"><thead><tr><th style="width:2rem"></th><th>Date</th><th>Type</th><th class="num">Produced on the line</th><th class="num">Covered by the excess</th><th class="num">Pieces of the line</th><th class="num">Already in boxes</th><th class="num">Left</th><th class="num">To put in boxes</th></tr></thead>
  % for g in groups:
    <tbody data-material="{{g['material']}}">
      <tr class="box-group"><td><input type="checkbox" data-pick-material aria-label="Choose every line of this material"{{'' if can_create and g['available'] else ' disabled'}}></td>
        <td colspan="4"><strong>{{g['material']}}</strong> <span class="muted small">{{g['description']}}</span></td>
        <td class="num" colspan="2"><span class="muted small">Left</span> <strong>{{fmt_number(g['available'])}}</strong></td>
        <td colspan="2" class="nowrap per-box-cell"><label class="small" for="per-{{g['material']}}">Pieces per box</label> <input type="number" class="per-box" id="per-{{g['material']}}" data-per-box min="1" step="1" inputmode="numeric"{{'' if can_create and g['available'] else ' disabled'}}> <span class="small" data-preview></span></td></tr>
      % for l in g['lines']:
      <tr data-line data-date="{{l['date']}}" data-type="{{l['type']}}" data-left="{{l['available']}}" class="{{'muted' if not l['available'] else ''}}">
        <td><input type="checkbox" data-pick aria-label="Choose this line"{{'' if can_create and l['available'] else ' disabled'}}></td>
        <td class="nowrap">{{fmt_date(l['date'])}}</td><td><span class="status {{'info' if l['type'] == 'A' else 'warning'}}">{{type_labels.get(l['type'], l['type'])}}</span></td>
        <td class="num">{{fmt_number(l['produced'])}}</td><td class="num">{{fmt_number(l['covered'])}}</td>
        <td class="num">{{fmt_number(l['total'])}}{{!(' <span class="muted small" title="Pieces produced above all the demand of the material">(+%s)</span>' % fmt_number(l['extra'])) if l['extra'] else ''}}</td>
        <td class="num">{{fmt_number(l['boxed'])}}</td><td class="num"><strong>{{fmt_number(l['available'])}}</strong></td>
        <td class="num"><input type="number" class="box-qty" data-qty min="1" max="{{l['available']}}" step="1" value="{{l['available']}}" inputmode="numeric" disabled aria-label="Pieces of this line to put in boxes"></td></tr>
      % end
    </tbody>
  % end
  </table></div>
  % if can_create:
  <div class="card-body box-actions">
    <label class="box-mix nowrap"><input type="checkbox" data-mix> Put different materials in the same box</label>
    <span class="box-mix-per nowrap" data-mix-fields hidden><label class="small" for="mix-per-box">Pieces per box</label> <input type="number" class="per-box" id="mix-per-box" data-mix-per-box min="1" step="1" inputmode="numeric" placeholder="All in one box" aria-label="Pieces per box of the materials put together"> <span class="small" data-mix-preview></span></span>
    <span class="grow small" data-summary>Choose the lines and enter the pieces per box.</span><button type="button" class="btn emphasized" data-create disabled>{{!icon('box')}} Create boxes</button></div>
  % end
  % end
</div>
<div class="card">
  <div class="card-header box-list-head"><div><strong>Virtual boxes</strong> <span class="muted">{{controller}}</span></div>
    <div class="segmented">
    % for st in statuses:
      <a class="{{'active' if st == status else ''}}" href="/schedule/boxes?mrp={{url_quote(controller)}}&amp;status={{st}}">{{status_labels.get(st, 'All')}} <span class="count">{{sum(counts.values()) if st == 'all' else counts.get(st, 0)}}</span></a>
    % end
    </div></div>
  % include('partials/box_table', boxes=boxes, mode='boxes', fresh=fresh)
</div>
% include('partials/notes_dialog', reasons=reasons, can_write=False, read_hint='The notes of the materials come from their lines on the Schedule tab, where they are written; the receiving remark shows as Box note.')
% end
<script src="{{asset('js/boxes.js')}}"></script>
