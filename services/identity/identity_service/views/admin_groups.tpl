% rebase('layout', title='Groups', active='/admin')
<div class="page-header"><div class="grow"><h1>Groups</h1><div class="sub">A person belongs to a group only through the security groups of the directory service. The cloud provider sign-in sends the Object ID of each AD group, and the group here with that Object ID gives the access. Nobody is added by hand.</div></div></div>
% include('partials/admin_tabs')
<form method="post" action="/admin/groups" class="card"><div class="card-header"><strong>New group</strong></div><div class="card-body">
  <div class="form-grid" style="align-items:flex-end">
    <div class="field"><label for="g-name">Name</label><input type="text" id="g-name" name="name" required maxlength="120" placeholder="e.g. Planners Housings"></div>
    <div class="field"><label for="g-desc">Description</label><input type="text" id="g-desc" name="description" maxlength="300"></div>
    <div class="field"><label for="g-entra">Object ID of the group in the directory service (optional)</label><input type="text" id="g-entra" name="entra_id" maxlength="200" placeholder="Object ID"></div>
  </div>
  <div class="small muted">Copy the Object ID in the cloud provider portal: Example Identity Provider › Groups › the group › Overview › Object ID. You can also link it later, below, after a member of the AD group signs in.</div>
  <div class="check-row"><label><input type="checkbox" name="operator" value="1"> Fills the OEE sheets</label></div>
  % include('partials/group_departments', g=None, departments=departments, family_groups=family_groups, plant_codes=plant_codes)
  <div class="form-actions"><button class="btn emphasized" type="submit">{{!icon('plus')}} Create group</button></div>
</div></form>
<div class="card" id="unlinked"><div class="card-header"><strong>AD groups without a link</strong><span class="muted small">Codes that came in a sign-in and belong to no group here. Choose the group and link it: the members of the AD group get the access in up to 15 seconds, without signing in again. Only the code and the last day are kept, never who signed in.</span></div>
% if unlinked:
<div class="table-wrap"><table class="data">
  <thead><tr><th>Code of the AD group (Object ID)</th><th>Last seen</th><th>Group</th></tr></thead><tbody>
  % for item in unlinked:
  <tr data-code="{{item['code']}}"><td class="small mono">{{item['code']}}</td>
    <td class="small nowrap">{{fmt_date(item['seen_on']) if item['seen_on'] else ''}}</td>
    <td><form method="post" action="/admin/groups/link" class="inline"><input type="hidden" name="code" value="{{item['code']}}">
      <select name="group" required aria-label="Group that receives the AD group"><option value="">Choose the group</option>
      % for c in choices:
      <option value="{{c['id']}}">{{c['name']}}</option>
      % end
      </select> <button class="btn" type="submit">{{!icon('check')}} Link to the group</button></form></td></tr>
  % end
  </tbody></table></div>
% else:
<div class="card-body small muted">No AD group without a link: every group that came in the sign-ins belongs to a group here.</div>
% end
</div>
<div class="card"><div class="table-wrap"><table class="data">
  <thead><tr><th>Group</th><th>Powers</th><th>AD group</th><th>Last sign-in</th><th>Plants</th><th>Status</th></tr></thead><tbody>
  % for g in groups:
  <tr><td><a href="/admin/groups/{{g['id']}}"><strong>{{g['name']}}</strong></a>{{!' <span class="status info">Built-in</span>' if g['builtin'] else ''}}<div class="small muted">{{g['description'] or ''}}</div></td>
    <td class="small">
      % if g['superadmin']:
      <span class="status critical">Super administrator</span>
      % end
      % if not g['superadmin']:
      % if g['all_departments']:
      <span class="status info">All departments</span>
      % else:
      % for d in departments:
      % if d['id'] in g['department_set']:
      <span class="status info">{{d['name']}}</span>
      % end
      % end
      % end
      % if g['all_families']:
      <span class="status positive">Manages the department</span>
      % end
      % for f in sorted(g['family_set']):
      <span class="status neutral">{{family_label(f)}}</span>
      % end
      % if not g['all_departments'] and not g['department_set'] and not g['family_set']:
      <span class="status warning" title="Give a department to the group: without one its members see no data of the departments.">Without department</span>
      % end
      % end
      % if g['operator']:
      <span class="status neutral">OEE sheets</span>
      % end
    </td>
    <td class="small">
      % if g['recognized'] == 'code':
      <span class="mono">{{g['written']}}</span>
      % elif g['recognized'] == 'setting':
      Web App setting <span class="mono">RELOWISA_GROUP_IDS</span>
      % else:
      <span class="mono">{{g['written'] or '—'}}</span>
      % end
      % if g['warn']:
      <div><span class="status warning" title="The cloud provider sign-in sends the Object ID of the group: paste it in the group or link it in AD groups without a link.">Without Object ID: not recognized at sign-in</span></div>
      % end
    </td>
    <td class="small nowrap">{{fmt_date(g['seen_on']) if g['seen_on'] else '—'}}</td>
    <td class="small">{{', '.join(g['plants']) or 'All'}}</td>
    <td>{{!'<span class="status positive">Active</span>' if g['active'] else '<span class="status neutral">Inactive</span>'}}</td></tr>
  % end
  </tbody></table></div></div>
