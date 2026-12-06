% rebase('layout', title=('Edit machine' if edit_mode else 'New machine'), active='/machines')
% m = machine
<div class="page-header"><div class="grow"><div class="breadcrumbs"><a href="/machines">Machines</a> › {{'Edit' if edit_mode else 'New'}}</div><h1>{{'Edit machine' if edit_mode else 'New machine'}}</h1></div></div>
% include('partials/messages', error=error)
<form method="post" class="card"><div class="card-body"><div class="form-grid">
  <div class="field"><label for="code">Code *</label><input type="text" id="code" name="code" value="{{m.get('code', '')}}" required maxlength="40"></div>
  <div class="field"><label for="description">Description</label><input type="text" id="description" name="description" value="{{m.get('description', '')}}" maxlength="200"></div>
  <div class="field"><label for="loop_num">Loop</label>
    <select data-search id="loop_num" name="loop_num"><option value="0">— none —</option>
      % for l in loops:
      <option value="{{l['number']}}" {{'selected' if m.get('loop_num') == l['number'] else ''}}>{{l['number']}}{{' — ' + l['description'] if l['description'] else ''}}</option>
      % end
    </select></div>
  <div class="field"><label for="nominal_capacity_minutes">Nominal capacity (min/day)</label><input type="number" step="any" min="1" id="nominal_capacity_minutes" name="nominal_capacity_minutes" value="{{m.get('nominal_capacity_minutes', parameter('kanban.nominal_minutes'))}}"></div>
  <div class="field"><label for="oee_base">Base OEE (%)</label><input type="number" step="any" min="1" max="100" id="oee_base" name="oee_base" value="{{round(m.get('oee_base') or parameter('kanban.oee_percent'), 2)}}"></div>
  % departments = department_choices()
  % if departments:
  <div class="field"><label for="department_id">Department</label>
    <select id="department_id" name="department_id"><option value="">— (department of the area or of the loop)</option>
      % for d in departments:
      <option value="{{d['id']}}" {{'selected' if m.get('department_id') == d['id'] else ''}}>{{d['name']}}</option>
      % end
      % if m.get('department_id') and m['department_id'] not in [d['id'] for d in departments]:
      <option value="{{m['department_id']}}" selected>{{department_label(m['department_id'])}}</option>
      % end
    </select>
    <span class="hint">Empty: the machine belongs to the department of its area, else of its loop.</span></div>
  % end
</div>
<div class="form-actions"><button class="btn emphasized" type="submit">{{!icon('check')}} Save</button><a class="btn" href="/machines">Cancel</a></div></div></form>
