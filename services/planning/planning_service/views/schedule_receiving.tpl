% rebase('layout', title='Box receiving')
<div class="page-header"><div class="grow"><h1>Box receiving</h1><div class="sub">Confirm the virtual boxes that arrived. Scan or type the serial number in the search field and press Enter: when it is a box waiting for receipt, the confirmation opens at once.</div></div></div>
% include('partials/schedule_tabs', current='/schedule/receiving', controller=controller)
<form method="get" class="card"><div class="filterbar">
  <div class="field"><label for="mrp">MRP controller</label><select id="mrp" name="mrp"><option value="">All</option>{{!''.join('<option value="%s"%s>%s</option>' % (c, ' selected' if c == controller else '', c) for c in controllers)}}</select></div>
  <input type="hidden" name="status" value="{{status}}">
  <button class="btn emphasized" type="submit">{{!icon('search')}} Show</button>
</div></form>
% if not released:
<div class="strip warning">{{!icon('alert')}}<div><div>The virtual boxes are not released for the MRP controller {{controller}}.</div><div class="small">Ask an administrator to tick this MRP controller on the Boxes by MRP tab of the Administration page.</div>
  % if can('GET', '/admin/schedule-boxes'):
  <a class="btn sm" href="/admin/schedule-boxes">{{!icon('sliders')}} Release MRP controllers</a>
  % end
</div></div>
% else:
<div class="kpis">
  <div class="kpi warning"><div class="label">Waiting for receipt</div><div class="value">{{counts.get('open', 0)}}</div></div>
  <div class="kpi positive"><div class="label">Received</div><div class="value">{{counts.get('received', 0)}}</div></div>
  <div class="kpi"><div class="label">Cancelled</div><div class="value">{{counts.get('cancelled', 0)}}</div></div>
</div>
<div class="card">
  <div class="card-header box-list-head"><strong>Virtual boxes</strong>
    <div class="segmented">
    % for st in statuses:
      <a class="{{'active' if st == status else ''}}" href="/schedule/receiving?mrp={{url_quote(controller)}}&amp;status={{st}}">{{status_labels.get(st, 'All')}} <span class="count">{{sum(counts.values()) if st == 'all' else counts.get(st, 0)}}</span></a>
    % end
    </div></div>
  % include('partials/box_table', boxes=boxes, mode='receiving', fresh=set())
</div>
% end
% if can('POST', '/schedule/receiving'):
<dialog id="receive-dialog" class="narrow" aria-labelledby="receive-title">
  <div class="dlg-head"><h3 id="receive-title">Confirm receipt</h3><button type="button" class="btn transparent icon-only sm" data-close-dialog aria-label="Close">{{!icon('x')}}</button></div>
  <div class="dlg-body">
    <p data-receive-what></p>
    <div class="field"><label for="receive-note">Note (optional)</label><textarea id="receive-note" rows="3" maxlength="{{parameter('schedule.note_length')}}" placeholder="For example: 2 pieces missing, box damaged…"></textarea></div>
  </div>
  <div class="dlg-foot"><button type="button" class="btn" data-close-dialog>Cancel</button><button type="button" class="btn emphasized" data-receive-confirm>{{!icon('check')}} Confirm receipt</button></div>
</dialog>
% end
% include('partials/notes_dialog', reasons=reasons, can_write=False, read_hint='The notes of the materials come from their lines on the Schedule tab, where they are written; the receiving remark shows as Box note.')
<script src="{{asset('js/boxes.js')}}"></script>
