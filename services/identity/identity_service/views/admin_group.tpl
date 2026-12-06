% rebase('layout', title=g['name'], active='/admin')
<div class="page-header"><div class="grow"><h1>{{g['name']}}</h1><div class="sub">{{g['description'] or ''}}</div></div>
  <div class="actions"><form method="post" action="/admin/simulate" class="inline"><input type="hidden" name="target" value="g:{{g['id']}}"><button class="btn" type="submit">{{!icon('search')}} See the platform as this group</button></form></div></div>
% include('partials/admin_tabs')
<form method="post" action="/admin/groups/{{g['id']}}" class="card">
  <input type="hidden" name="action" value="save">
  <div class="card-header"><strong>Group</strong>{{!' <span class="status info">Built-in</span>' if g['builtin'] else ''}}</div>
  <div class="card-body">
    <div class="form-grid">
      <div class="field"><label for="g-name">Name</label><input type="text" id="g-name" name="name" value="{{g['name']}}" maxlength="120" {{'readonly' if g['builtin'] else ''}}>
        % if g['builtin']:
        <div class="small muted">The name of a built-in group is the name of the security group and cannot change.</div>
        % end
      </div>
      <div class="field"><label for="g-desc">Description</label><input type="text" id="g-desc" name="description" value="{{g['description'] or ''}}" maxlength="300"></div>
      <div class="field"><label for="g-entra">Object ID of the group in the directory service</label><input type="text" id="g-entra" name="entra_id" value="{{g['entra_id'] or ''}}" maxlength="200" placeholder="Object ID">
        <div class="small muted">The cloud provider sign-in sends the Object ID of each AD group, not the name. Copy it in Example Identity Provider › Groups › the group › Overview › Object ID.</div>
        % if g['builtin']:
        <div class="small muted">A built-in group can also take it from the Web App setting RELOWISA_GROUP_IDS.</div>
        % end
      </div>
    </div>
    <div class="check-row">
      <label><input type="checkbox" name="active" value="1" {{'checked' if g['active'] else ''}}> Active</label>
      <label><input type="checkbox" name="superadmin" value="1" {{'checked' if g['superadmin'] else ''}}> Super administrator (everything, including this administration)</label>
      <label><input type="checkbox" name="operator" value="1" {{'checked' if g['operator'] else ''}}> Fills the OEE sheets</label>
    </div>
    % include('partials/group_departments', g=g, departments=departments, family_groups=family_groups, plant_codes=plant_codes)
    <fieldset class="admin-fieldset"><legend>Plants</legend>
      <div class="small muted">None ticked: every plant.</div>
      <div class="check-grid">
      % for p in plants:
        <label><input type="checkbox" name="plant" value="{{p['id']}}" {{'checked' if p['id'] in linked else ''}}> {{p['code']}} {{p['name'] or ''}}</label>
      % end
      </div></fieldset>
    <div class="form-actions">
      <button class="btn emphasized" type="submit">{{!icon('check')}} Save</button>
      % if not g['builtin']:
      <button class="btn negative" type="submit" name="action" value="delete" formnovalidate data-confirm="Delete this group and its rules?" data-confirm-ok="Delete group" data-danger>{{!icon('trash')}} Delete group</button>
      % end
    </div>
  </div>
</form>

% if not g['superadmin']:
<form method="post" action="/admin/groups/{{g['id']}}" class="card">
  <input type="hidden" name="action" value="screens">
  <div class="card-header"><strong>Screen access of the group</strong><span class="muted small">Standard rules: what the platform did before (see the documentation)</span></div>
  <div class="table-wrap"><table class="data"><thead><tr><th>Screen</th><th>Access</th></tr></thead><tbody>
    % for group, items in screens:
    <tr class="group-row"><th colspan="2">{{group}}</th></tr>
    % for label, key in items:
    <tr><td>{{label}} <span class="muted small mono">{{key}}</span></td><td>
      % include('partials/level_select', name='level:' + key, value=grants.get(key, ''), inherit='Standard rules')
    </td></tr>
    % end
    % end
  </tbody></table></div>
  <div class="card-body"><button class="btn emphasized" type="submit">{{!icon('check')}} Save screen access</button></div>
</form>
<div class="card"><div class="card-header"><strong>Filters of the group</strong><a class="small" href="/admin/filters?subject=g:{{g['id']}}">Add a filter restriction</a></div>
  <div class="table-wrap"><table class="data"><thead><tr><th>Field</th><th>Screen</th><th>Allowed values</th><th>Shown</th></tr></thead><tbody>
  % for field, screen, rule in filters:
    <tr><td>{{fields[field][0] if field in fields else field}}</td><td>{{screen or 'All screens'}}</td><td class="small">{{', '.join(sorted(rule[0])) if rule[0] else 'All'}}</td><td>{{'Yes' if rule[1] else 'No'}}</td></tr>
  % end
  % if not filters:
    <tr><td colspan="4" class="muted">No filter restriction for this group.</td></tr>
  % end
  </tbody></table></div></div>
% else:
<div class="strip info" role="status">{{!icon('info')}}<div>Super administrators see and change everything: screen access and filters do not apply to them.</div></div>
% end
