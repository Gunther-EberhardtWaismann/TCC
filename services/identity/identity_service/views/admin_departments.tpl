% rebase('layout', title='Departments and families', active='/admin')
<div class="page-header"><div class="grow"><h1>Departments and families</h1><div class="sub">Plant › Department › Family › Area › Machine. Each department belongs to a plant, each family to a department, and each MRP controller to a department. The members of a department see only what is tied to it. Records tied to nothing (unknown MRP controller, material without family) belong to the default department.</div></div></div>
% include('partials/admin_tabs')

<form method="post" action="/admin/departments" class="card"><div class="card-header"><strong>New department</strong></div><div class="card-body">
  <input type="hidden" name="action" value="add">
  <div class="form-grid" style="align-items:flex-end">
    <div class="field"><label for="d-plant">Plant site</label><select id="d-plant" name="plant_id">
      % for p in plants:
      <option value="{{p['id']}}">{{p['code']}}{{' · ' + p['name'] if p.get('name') else ''}}</option>
      % end
    </select></div>
    <div class="field"><label for="d-code">Code</label><input type="text" id="d-code" name="code" required maxlength="20" placeholder="e.g. MOE4" pattern="[A-Za-z0-9_\-]{1,20}"></div>
    <div class="field"><label for="d-name">Name</label><input type="text" id="d-name" name="name" maxlength="120"></div>
    <div class="field"><button class="btn emphasized" type="submit">{{!icon('plus')}} Add department</button></div>
  </div>
</div></form>

<div class="card" id="departments"><div class="card-header"><strong>Departments</strong><span class="muted small">Give a department to a group on Groups: its members then see the department. "Manages all families of its departments" makes the group manager of the department.</span></div>
<div class="table-wrap"><table class="data">
  <thead><tr><th>Plant site</th><th>Code</th><th>Name</th><th>Active</th><th>Families</th><th>MRP controllers</th><th>Groups</th><th></th></tr></thead><tbody>
  % for d in departments:
  <tr>
    <td><form id="df-{{d['id']}}" method="post" action="/admin/departments"><input type="hidden" name="id" value="{{d['id']}}"></form>
      <select form="df-{{d['id']}}" name="plant_id" aria-label="Plant site" style="width:7rem">
      % for p in plants:
      <option value="{{p['id']}}" {{'selected' if p['id'] == d['plant_id'] else ''}}>{{p['code']}}</option>
      % end
      </select></td>
    <td><input form="df-{{d['id']}}" type="text" name="code" value="{{d['code']}}" maxlength="20" aria-label="Code" style="width:7rem">
      % if d['id'] == default_department:
      <span class="status info" title="Records tied to no department belong to this one">Default</span>
      % end
    </td>
    <td><input form="df-{{d['id']}}" type="text" name="name" value="{{d['name']}}" maxlength="120" aria-label="Name" style="min-width:10rem"></td>
    <td><input form="df-{{d['id']}}" type="checkbox" name="active" value="1" {{'checked' if d['active'] else ''}} aria-label="Active"></td>
    <td class="small"><span class="org-tags">
      % for f in d['families']:
      <span class="org-tag">{{f['name']}}</span>
      % end
      </span>{{'' if d['families'] else '—'}}</td>
    <td class="small mono">{{', '.join(d['controllers']) or '—'}}</td>
    <td class="small">{{', '.join(d['groups']) or '—'}}</td>
    <td><div style="display:flex;flex-direction:column;gap:.35rem;align-items:flex-start">
      <button form="df-{{d['id']}}" class="btn sm" name="action" value="save" type="submit">{{!icon('check')}} Save</button>
      % if d['id'] != default_department:
      <button form="df-{{d['id']}}" class="btn sm" name="action" value="default" type="submit" title="Records tied to no department belong to the default department">Make default</button>
      <button form="df-{{d['id']}}" class="btn sm transparent negative icon-only" name="action" value="delete" type="submit" title="Delete" aria-label="Delete" data-confirm="Delete this department?" data-confirm-ok="Delete" data-danger>{{!icon('trash')}}</button>
      % else:
      <button form="df-{{d['id']}}" class="btn sm" name="action" value="no_default" type="submit" title="Records tied to no department are then seen only by the administrators">No default</button>
      % end
    </div></td>
  </tr>
  % end
  </tbody></table></div></div>

<div class="card" id="families"><div class="card-header"><strong>Families</strong><span class="muted small">The families offered on every screen come from here. A new family gets its code from the name. A family still in use cannot be deleted: deactivate it.</span></div>
<div class="card-body"><form method="post" action="/admin/departments/families"><input type="hidden" name="action" value="add">
  <div class="form-grid" style="align-items:flex-end">
    <div class="field"><label for="f-name">New family</label><input type="text" id="f-name" name="name" required maxlength="80" placeholder="e.g. Pistons"></div>
    <div class="field"><label for="f-dep">Department</label><select id="f-dep" name="department_id" required>
      % for d in departments:
      <option value="{{d['id']}}">{{d['name']}}</option>
      % end
    </select></div>
    <div class="field"><label for="f-order">Order</label><input type="number" id="f-order" name="sort_order" min="0" step="10" placeholder="auto"></div>
    <div class="field"><button class="btn emphasized" type="submit">{{!icon('plus')}} Add family</button></div>
  </div></form></div>
<div class="table-wrap"><table class="data">
  <thead><tr><th>Code</th><th>Name</th><th>Department</th><th class="num">Order</th><th>Active</th><th></th></tr></thead><tbody>
  % for f in families:
  <tr><td class="mono small"><form id="ff-{{f['code']}}" method="post" action="/admin/departments/families"><input type="hidden" name="code" value="{{f['code']}}"></form>{{f['code']}}</td>
    <td><input form="ff-{{f['code']}}" type="text" name="name" value="{{f['name']}}" maxlength="80" aria-label="Name"></td>
    <td><select form="ff-{{f['code']}}" name="department_id" aria-label="Department">
      % for d in departments:
      <option value="{{d['id']}}" {{'selected' if d['id'] == f['department_id'] else ''}}>{{d['name']}}</option>
      % end
    </select></td>
    <td class="num"><input form="ff-{{f['code']}}" type="number" name="sort_order" value="{{f['sort_order']}}" min="0" step="10" aria-label="Order" style="width:6rem"></td>
    <td><input form="ff-{{f['code']}}" type="checkbox" name="active" value="1" {{'checked' if f['active'] else ''}} aria-label="Active"></td>
    <td class="nowrap"><button form="ff-{{f['code']}}" class="btn sm" name="action" value="save" type="submit">{{!icon('check')}} Save</button>
      <button form="ff-{{f['code']}}" class="btn sm transparent negative icon-only" name="action" value="delete" type="submit" title="Delete" aria-label="Delete" data-confirm="Delete this family?" data-confirm-ok="Delete" data-danger>{{!icon('trash')}}</button></td></tr>
  % end
  % if not families:
  <tr><td colspan="6" class="muted">No family yet. Create the first one above.</td></tr>
  % end
  </tbody></table></div></div>

<div class="card" id="controllers"><div class="card-header"><strong>MRP controllers</strong><span class="muted small">The MRP controller ties the requirements (MD04), the stock (LQUA), the schedule and the materials without family to a department. Each department imports MD04 and LQUA only for its own controllers and materials.</span></div>
<div class="card-body"><form method="post" action="/admin/departments/controllers"><input type="hidden" name="action" value="assign">
  <div class="form-grid" style="align-items:flex-end">
    <div class="field"><label for="c-codes">MRP controllers (one or more, separated by spaces)</label><input type="text" id="c-codes" name="codes" required maxlength="400" placeholder="e.g. P01 P02 K15"></div>
    <div class="field"><label for="c-dep">Department</label><select id="c-dep" name="department_id" required>
      % for d in departments:
      <option value="{{d['id']}}">{{d['name']}}</option>
      % end
    </select></div>
    <div class="field"><button class="btn emphasized" type="submit">{{!icon('plus')}} Give to the department</button></div>
  </div></form></div>
<div class="table-wrap"><table class="data">
  <thead><tr><th>MRP controller</th><th>Department</th><th class="num">Materials</th><th class="num">Loops</th><th class="num">MD04 lines</th><th></th></tr></thead><tbody>
  % for c in assigned:
  <tr><td class="mono"><form id="cf-{{c['code']}}" method="post" action="/admin/departments/controllers"><input type="hidden" name="code" value="{{c['code']}}"></form>{{c['code']}}</td>
    <td><select form="cf-{{c['code']}}" name="department_id" aria-label="Department">
      % for d in departments:
      <option value="{{d['id']}}" {{'selected' if d['id'] == c['department_id'] else ''}}>{{d['name']}}</option>
      % end
    </select></td>
    <td class="num">{{c['counts'].get('materials', 0)}}</td><td class="num">{{c['counts'].get('loops', 0)}}</td><td class="num">{{c['counts'].get('md04', 0)}}</td>
    <td class="nowrap"><button form="cf-{{c['code']}}" class="btn sm" name="action" value="move" type="submit">{{!icon('check')}} Save</button>
      <button form="cf-{{c['code']}}" class="btn sm transparent negative icon-only" name="action" value="release" type="submit" title="Take out of the department" aria-label="Take out of the department" data-confirm="Take this MRP controller out of its department? Its data goes to the default department." data-confirm-ok="Take out" data-danger>{{!icon('trash')}}</button></td></tr>
  % end
  % if not assigned:
  <tr><td colspan="6" class="muted">No MRP controller given to a department yet: all of them belong to the default department.</td></tr>
  % end
  </tbody></table></div>
% if unassigned:
<form method="post" action="/admin/departments/controllers" class="card-body"><input type="hidden" name="action" value="bulk">
  <div class="small muted" style="margin-bottom:.5rem">In use in the data but given to no department (they belong to the default department):</div>
  <div class="check-row">
    % for code in unassigned:
    <label><input type="checkbox" name="pick" value="{{code}}"> <span class="mono">{{code}}</span> <span class="muted small">({{sum(in_use.get(code, {}).values())}})</span></label>
    % end
  </div>
  <div class="form-grid" style="align-items:flex-end">
    <div class="field"><label for="c-bulk">Department</label><select id="c-bulk" name="department_id" required>
      % for d in departments:
      <option value="{{d['id']}}">{{d['name']}}</option>
      % end
    </select></div>
    <div class="field"><button class="btn" type="submit">{{!icon('check')}} Give the chosen ones to the department</button></div>
  </div>
</form>
% end
</div>
