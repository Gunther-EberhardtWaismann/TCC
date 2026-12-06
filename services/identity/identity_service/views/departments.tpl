% rebase('layout', title='Departments', active='/departments')
<div class="page-header"><div class="grow"><h1>Departments</h1><div class="sub">Plant › Department › Family › Area › Machine. You see the departments of your groups; what is tied to another department stays hidden. Records tied to nothing belong to the default department.</div></div>
% if current_user().admin:
<div><a class="btn" href="/admin/departments">{{!icon('sliders')}} Departments and families</a></div>
% end
</div>
% if not plants:
<div class="card"><div class="empty">{{!icon('factory')}}<div>No department to show. Ask an administrator to give a department to your group.</div></div></div>
% end
% for plant in plants:
<div class="card org-plant"><div class="card-header"><strong>{{!icon('factory')}} {{plant['code']}}</strong><span class="muted small">{{plant['name']}}</span></div><div class="card-body">
  % for d in plant['departments']:
  % n_areas = sum(len(f['areas']) for f in d['families']) + len(d['areas'])
  % n_machines = sum(len(a['machines']) for f in d['families'] for a in f['areas']) + sum(len(a['machines']) for a in d['areas']) + len(d['machines'])
  <details class="org-node department" open><summary>{{d['name']}} <span class="org-meta mono">{{d['code']}}</span>
    % if d['is_default']:
    <span class="status info" title="Records tied to no department belong to this one">Default</span>
    % end
    % if not d['active']:
    <span class="status neutral">Inactive</span>
    % end
    <span class="org-meta"><span>{{len(d['families'])}} {{'family' if len(d['families']) == 1 else 'families'}}</span> · <span>{{n_areas}} {{'area' if n_areas == 1 else 'areas'}}</span> · <span>{{n_machines}} {{'machine' if n_machines == 1 else 'machines'}}</span></span></summary>
    % for f in d['families']:
    <details class="org-node family" {{'open' if f['areas'] else ''}}><summary>{{f['name']}} <span class="org-meta mono">{{f['code']}}</span>
      % if not f['active']:
      <span class="status neutral">Inactive</span>
      % end
      <span class="org-meta"><span>{{f['materials']}} {{'material' if f['materials'] == 1 else 'materials'}}</span> · <span>{{len(f['loops'])}} {{'loop' if len(f['loops']) == 1 else 'loops'}}</span> · <span>{{len(f['areas'])}} {{'area' if len(f['areas']) == 1 else 'areas'}}</span></span></summary>
      % if f['loops']:
      <div class="org-leaf"><span class="label">Loops</span><span class="org-tags">
        % for n in f['loops']:
        <span class="org-tag">{{n}}</span>
        % end
      </span></div>
      % end
      % for a in f['areas']:
      <div class="org-leaf"><span class="label">{{!icon('layers')}} {{a['name']}}{{' · ' + a['pdcl'] if a['pdcl'] else ''}}</span><span class="org-tags">
        % for m in a['machines']:
        <span class="org-tag {{'' if m['active'] else 'off'}}" title="{{m['description']}}">{{m['code']}}</span>
        % end
        % if not a['machines']:
        <span class="muted small">No machine</span>
        % end
      </span></div>
      % end
    </details>
    % end
    % if d['areas']:
    <details class="org-node family" open><summary>Areas without family <span class="org-meta">{{len(d['areas'])}}</span></summary>
      % for a in d['areas']:
      <div class="org-leaf"><span class="label">{{!icon('layers')}} {{a['name']}}{{' · ' + a['pdcl'] if a['pdcl'] else ''}}</span><span class="org-tags">
        % for m in a['machines']:
        <span class="org-tag {{'' if m['active'] else 'off'}}" title="{{m['description']}}">{{m['code']}}</span>
        % end
      </span></div>
      % end
    </details>
    % end
    % if d['machines']:
    <div class="org-leaf"><span class="label">{{!icon('cpu')}} Machines without area</span><span class="org-tags">
      % for m in d['machines']:
      <span class="org-tag {{'' if m['active'] else 'off'}}" title="{{m['description']}}">{{m['code']}}</span>
      % end
    </span></div>
    % end
    <div class="org-leaf"><span class="label">MRP controllers</span><span class="org-tags">
      % for c in d['controllers']:
      <span class="org-tag mono">{{c}}</span>
      % end
      % if not d['controllers']:
      <span class="muted small">{{'All that belong to no department' if d['is_default'] else 'None'}}</span>
      % end
    </span></div>
    % if current_user().can_department(d['id']):
    <div class="org-manage">
      <form method="post" action="/departments/families" class="form-grid" style="align-items:flex-end">
        <input type="hidden" name="action" value="add"><input type="hidden" name="department_id" value="{{d['id']}}">
        <div class="field"><label for="nf-{{d['id']}}">New family in {{d['name']}}</label><input type="text" id="nf-{{d['id']}}" name="name" required maxlength="80" placeholder="e.g. Pistons"></div>
        <div class="field"><button class="btn" type="submit">{{!icon('plus')}} Add family</button></div>
      </form>
      % if d['families']:
      <details class="org-node"><summary class="small">Rename or deactivate families</summary>
        <div class="table-wrap"><table class="data">
          <thead><tr><th>Code</th><th>Name</th><th>Active</th><th></th></tr></thead><tbody>
          % for f in d['families']:
          <tr><td class="mono small"><form id="mf-{{f['code']}}" method="post" action="/departments/families"><input type="hidden" name="action" value="save"><input type="hidden" name="code" value="{{f['code']}}"><input type="hidden" name="department_id" value="{{d['id']}}"></form>{{f['code']}}</td>
            <td><input form="mf-{{f['code']}}" type="text" name="name" value="{{f['name']}}" maxlength="80" aria-label="Name"></td>
            <td><input form="mf-{{f['code']}}" type="checkbox" name="active" value="1" {{'checked' if f['active'] else ''}} aria-label="Active"></td>
            <td><button form="mf-{{f['code']}}" class="btn sm" type="submit">{{!icon('check')}} Save</button></td></tr>
          % end
          </tbody></table></div>
      </details>
      % end
    </div>
    % end
  </details>
  % end
</div></div>
% end
