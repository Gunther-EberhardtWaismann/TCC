% rebase('layout', title='OEE settings', active='/oee')
<div class="page-header"><div class="grow"><div class="breadcrumbs"><a href="/oee">OEE sheets</a> › Settings</div><h1>OEE settings</h1><div class="sub">Time slots of each shift and the lists of reasons the operators choose from.</div></div>
  <div class="actions"><a class="btn" href="/oee">Back</a></div></div>

<form method="post" action="/oee/settings" class="card">
  <input type="hidden" name="action" value="save_layout">
  <div class="card-header"><strong>Time slots</strong></div>
  <div class="card-body">
    <div class="field" style="max-width:24rem"><label for="machine_id">Layout for</label>
      <select data-search id="machine_id" name="machine_id" onchange="location.href='/oee/settings?machine=' + this.value">
        <option value="0" {{'selected' if machine_id == 0 else ''}}>Default (every machine without its own layout)</option>
        % for m in machines:
        <option value="{{m['id']}}" {{'selected' if machine_id == m['id'] else ''}}>{{m['code']}}</option>
        % end
      </select></div>
    % if machine_id and not own:
    <div class="strip info">{{!icon('info')}}<div>This machine uses the default layout. Saving creates its own layout.</div></div>
    % end
    <div class="form-grid" style="margin-top:.75rem">
      % for s in shift_order:
      <div class="field"><label for="layout_{{s}}">{{shift_names[s]}} — one slot per line: <code>label | minutes</code></label>
        <textarea id="layout_{{s}}" name="layout_{{s}}" rows="12" style="font-family:monospace">{{texts[s]}}</textarea></div>
      % end
    </div>
    <div class="small muted">The minutes of a slot are what the target is calculated from (minutes − programmed stop). Sheets already saved keep the slots they were created with.</div>
    <div class="form-actions"><button class="btn emphasized" type="submit">{{!icon('check')}} Save slots</button>
      % if machine_id and own:
      <button class="btn" type="submit" name="action" value="reset_layout" formnovalidate>Use the default layout</button>
      % end
    </div>
  </div>
</form>

<div class="card">
  <div class="card-header"><strong>Reasons</strong></div>
  <div class="card-body">
    <form method="post" action="/oee/settings" class="form-grid" style="align-items:flex-end">
      <input type="hidden" name="action" value="add_reason"><input type="hidden" name="machine_id" value="{{machine_id}}">
      <div class="field"><label for="category">List</label><select id="category" name="category">
        % for key, label in categories:
        <option value="{{key}}">{{label}}</option>
        % end
      </select></div>
      <div class="field"><label for="name">New reason</label><input type="text" id="name" name="name" required maxlength="120"></div>
      <div class="field"><button class="btn emphasized" type="submit">{{!icon('plus')}} Add</button></div>
    </form>
  </div>
  % for key, label in categories:
  <div class="card-body"><h3 style="margin:.2rem 0 .5rem">{{label}}</h3>
    % items = [r for r in reason_rows if r['category'] == key]
    % if not items:
    <div class="muted small">{{'Free text for now: the operator can type the tool. Add names here to turn it into a list.' if key == 'tool' else 'No reasons yet.'}}</div>
    % else:
    <div style="display:flex;flex-wrap:wrap;gap:.4rem">
      % for r in items:
      <form method="post" action="/oee/settings" style="display:inline-flex;gap:.25rem;align-items:center" class="status {{'neutral' if r['active'] else 'warning'}}">
        <input type="hidden" name="machine_id" value="{{machine_id}}"><input type="hidden" name="id" value="{{r['id']}}">
        <span>{{r['name']}}{{'' if r['active'] else ' (hidden)'}}</span>
        <button class="btn sm" name="action" value="toggle_reason" title="{{'Hide from the lists' if r['active'] else 'Show in the lists'}}" type="submit">{{'Hide' if r['active'] else 'Show'}}</button>
        <button class="btn sm" name="action" value="delete_reason" title="Delete" type="submit" data-confirm="Delete this reason? Sheets that used it keep the text." data-confirm-ok="Delete" data-danger>{{!icon('trash')}}</button>
      </form>
      % end
    </div>
    % end
  </div>
  % end
</div>
