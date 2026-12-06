% mode = get('mode', 'boxes')
% fresh = get('fresh', set())
% show_status = get('status', 'all') == 'all'
% base = '/schedule/boxes' if mode == 'boxes' else '/schedule/receiving'
% can_act = can('POST', base)
% if not boxes:
<div class="card-body"><div class="empty">{{!icon('box')}}<div>No box in this list.</div></div></div>
% else:
<div class="table-toolbar"><input type="search" class="box-search" placeholder="Search serial number or material…" aria-label="Search boxes" data-table-filter="#box-table" data-box-search><span class="grow"></span>
  % if mode == 'receiving' and can_act:
  <button type="button" class="btn emphasized sm" data-receive-selected disabled>{{!icon('check')}} Confirm receipt of the selected boxes</button>
  % end
  <button class="btn sm transparent" data-export-csv="#box-table" data-filename="boxes">{{!icon('download')}} CSV</button></div>
<div class="table-wrap" style="max-height:70vh"><table class="data box-table" id="box-table" data-base="{{base}}" data-mode="{{mode}}"><thead><tr>
  % if mode == 'receiving':
  <th style="width:2rem"><input type="checkbox" data-pick-all aria-label="Choose every box waiting for receipt"{{'' if can_act else ' disabled'}}></th>
  % end
  <th>Serial number</th>
  % if mode == 'receiving':
  <th>MRP ctrl.</th>
  % end
  <th>Material</th><th class="num">Pieces</th><th>Lines</th><th>{{'Status' if show_status else 'History'}}</th><th class="no-print">Notes</th><th class="no-print"></th></tr></thead><tbody>
  % for b in boxes:
  % is_open = b['status'] == 'open'
  <tr data-box="{{b['id']}}" data-serial="{{b['serial']}}" data-material="{{b['material']}}" data-status="{{b['status']}}" class="{{'fresh' if b['id'] in fresh else ''}}">
    % if mode == 'receiving':
    <td><input type="checkbox" data-pick-box aria-label="Choose this box"{{'' if can_act and is_open else ' disabled'}}></td>
    % end
    <td class="nowrap"><strong class="mono">{{b['serial']}}</strong></td>
    % if mode == 'receiving':
    <td>{{b['controller']}}</td>
    % end
    <td>
      % for m in b['materials']:
      <div class="box-material"><a class="nowrap" href="/material/{{url_quote(m['material'])}}">{{m['material']}}</a>{{!(' <span class="small muted">· %s</span>' % fmt_number(m['quantity'])) if b['mixed'] else ''}}<div class="small muted">{{m['description']}}</div></div>
      % end
    </td>
    <td class="num"><strong>{{fmt_number(b['quantity'])}}</strong></td>
    <td class="small">
      % for l in b['lines']:
      <div class="nowrap">{{(l['material'] + ' · ') if b['mixed'] else ''}}{{fmt_date(l['date'])}} · <span>{{type_labels.get(l['type'], l['type'])}}</span> · {{fmt_number(l['quantity'])}}</div>
      % end
    </td>
    <td class="small box-history">
      % if show_status:
      <span class="status {{b['tone']}}">{{b['status_label']}}</span>
      % end
      <div class="nowrap"><span class="muted">Created</span> {{b['created_at']}}</div>
      % if b['status'] == 'received':
      <div class="nowrap"><span class="muted">Received</span> {{b['received_at']}}</div>
      % elif b['status'] == 'cancelled':
      <div class="nowrap"><span class="muted">Cancelled</span> {{b['cancelled_at']}}</div>
      % end
    </td>
    <td class="no-print"><button type="button" class="btn sm transparent note-btn{{' has-notes' if b['notes'] else ''}}" data-box-notes title="Notes of the materials in this box" aria-label="Notes of the materials in this box">{{!icon('chat')}}<span class="note-count" data-note-count>{{b['notes'] or ''}}</span></button></td>
    <td class="no-print nowrap">
      % if mode == 'boxes':
      <a class="btn sm transparent icon-only" href="/schedule/boxes/{{b['id']}}/label" target="_blank" rel="noopener" title="Box label" aria-label="Box label">{{!icon('print')}}</a>
      % if can_act and is_open:
      <button type="button" class="btn sm transparent icon-only" data-cancel-box title="Cancel box" aria-label="Cancel box">{{!icon('x')}}</button>
      % end
      % elif can_act and is_open:
      <button type="button" class="btn sm" data-receive-box>{{!icon('check')}} Receive</button>
      % elif can_act and b['status'] == 'received':
      <button type="button" class="btn sm transparent icon-only" data-undo-box title="Undo receipt" aria-label="Undo receipt">{{!icon('back')}}</button>
      % end
    </td>
  </tr>
  % end
</tbody></table></div>
% end
