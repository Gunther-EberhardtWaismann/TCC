% rebase('layout', title='Areas', active='/areas')
<div class="page-header"><div class="grow"><h1>Areas</h1><div class="sub">An area groups machines (for example a process). The OEE sheet takes its process from here. No people are registered: the platform keeps no personal data.</div></div></div>

<form method="post" action="/areas" class="card"><div class="card-body">
  <div class="form-grid" style="align-items:flex-end">
    <input type="hidden" name="action" value="add_area">
    <div class="field"><label for="new-name">New area (process name)</label><input type="text" id="new-name" name="name" required maxlength="120" placeholder="e.g. Acabamento Disco A10"></div>
    <div class="field"><label for="new-pdcl">Product line (PDCL)</label><input type="text" id="new-pdcl" name="pdcl" maxlength="60" placeholder="Discs A10"></div>
    % departments = department_choices()
    <div class="field"><label for="new-family">Family</label>
      <select id="new-family" name="family" {{'required' if not current_user().admin and not departments else ''}}>
        % if current_user().admin or departments:
        <option value="">—</option>
        % end
        % for f in family_options:
        <option value="{{f}}">{{family_label(f)}}</option>
        % end
      </select></div>
    % if departments:
    <div class="field"><label for="new-department">Department</label>
      <select id="new-department" name="department_id">
        <option value="">— (department of the family)</option>
        % for d in departments:
        <option value="{{d['id']}}">{{d['name']}}</option>
        % end
      </select></div>
    % end
    <div class="field"><label for="new-desc">Description</label><input type="text" id="new-desc" name="description" maxlength="200"></div>
    <div class="field"><button class="btn emphasized" type="submit">{{!icon('plus')}} Add area</button></div>
  </div>
</div></form>

% if not areas:
<div class="card"><div class="empty">{{!icon('layers')}}<div>No areas yet. Create the first one above, then assign the machines.</div></div></div>
% end
% for a in areas:
<div class="card">
  <form method="post" action="/areas">
    <input type="hidden" name="area_id" value="{{a['id']}}">
    <div class="card-header"><strong>{{a['name']}}</strong><span class="muted small">{{department_label(a.get('department'))}} · {{len(a['machines'])}} machines</span></div>
    <div class="card-body">
      <div class="form-grid">
        <div class="field"><label for="name-{{a['id']}}">Area name (shown as Process on the OEE sheet)</label><input type="text" id="name-{{a['id']}}" name="name" value="{{a['name']}}" required maxlength="120"></div>
        <div class="field"><label for="pdcl-{{a['id']}}">Product line (PDCL)</label><input type="text" id="pdcl-{{a['id']}}" name="pdcl" value="{{a['pdcl'] or ''}}" maxlength="60"></div>
        <div class="field"><label for="family-{{a['id']}}">Family</label>
          <select id="family-{{a['id']}}" name="family">
            % if current_user().admin or not a.get('family'):
            <option value="">—</option>
            % end
            % for f in family_options:
            <option value="{{f}}" {{'selected' if (a.get('family') or '') == f else ''}}>{{family_label(f)}}</option>
            % end
            % if a.get('family') and a['family'] not in family_options:
            <option value="{{a['family']}}" selected>{{family_label(a['family'])}}</option>
            % end
          </select></div>
        % if departments:
        <div class="field"><label for="department-{{a['id']}}">Department</label>
          <select id="department-{{a['id']}}" name="department_id">
            <option value="">— (department of the family)</option>
            % for d in departments:
            <option value="{{d['id']}}" {{'selected' if a.get('department_id') == d['id'] else ''}}>{{d['name']}}</option>
            % end
            % if a.get('department_id') and a['department_id'] not in [d['id'] for d in departments]:
            <option value="{{a['department_id']}}" selected>{{department_label(a['department_id'])}}</option>
            % end
          </select></div>
        % else:
        <div class="field"><label>Department</label><div class="muted" style="padding:.45rem 0">{{department_label(a.get('department')) or '—'}}</div></div>
        % end
        <div class="field"><label for="desc-{{a['id']}}">Description</label><input type="text" id="desc-{{a['id']}}" name="description" value="{{a['description'] or ''}}" maxlength="200"></div>
      </div>
      <div class="field" style="margin-top:.75rem"><label>Machines of this area</label>
        <div style="display:flex;flex-wrap:wrap;gap:.35rem .9rem">
          % for m in machines:
          % mine = m['area_id'] == a['id']
          % if m['editable'] and (mine or not m['area_id']):
          <label style="display:flex;gap:.35rem;align-items:center;font-weight:400"><input type="checkbox" name="machine" value="{{m['id']}}" {{'checked' if mine else ''}}> {{m['code']}}</label>
          % end
          % end
        </div>
        <div class="small muted">Only machines that are not in another area are listed. A machine belongs to one area.</div>
      </div>
      <div class="form-actions">
        <button class="btn emphasized" type="submit" name="action" value="save_area">{{!icon('check')}} Save area</button>
        <button class="btn" type="submit" name="action" value="delete_area" formnovalidate data-confirm="Delete this area and the machine assignments?" data-confirm-ok="Delete area" data-danger>{{!icon('trash')}} Delete area</button>
      </div>
    </div>
  </form>
</div>
% end
