% chosen = g['department_set'] if g else set()
% every = bool(g and g['all_departments'])
% fams = g['family_set'] if g else set()
<fieldset class="admin-fieldset"><legend>Departments</legend>
  <div class="small muted">The members see the data of these departments. The departments of the families ticked below are added on their own. Without any department the members see no data of the departments.</div>
  <div class="check-grid">
    <label><input type="checkbox" name="department" value="*" {{'checked' if every else ''}}> All departments</label>
    % for d in departments:
    <label><input type="checkbox" name="department" value="{{d['id']}}" {{'checked' if d['id'] in chosen else ''}}> {{d['name']}} <span class="muted small">{{plant_codes.get(d['plant_id'], '')}}{{'' if d['active'] else ' · inactive'}}</span></label>
    % end
  </div>
  <div class="check-row"><label><input type="checkbox" name="all_families" value="1" {{'checked' if g and g['all_families'] else ''}}> Manages all families of its departments (department manager: creates families and keeps the data of the whole department)</label></div>
</fieldset>
<fieldset class="admin-fieldset"><legend>Manages the product families</legend>
  % for d, rows in family_groups:
  <div class="small muted" style="margin-top:.35rem">{{d['name']}}</div>
  <div class="check-grid">
    % for f in rows:
    <label><input type="checkbox" name="family" value="{{f['code']}}" {{'checked' if f['code'] in fams else ''}}> {{f['name']}}{{'' if f['active'] else ' (inactive)'}}</label>
    % end
  </div>
  % end
  % if not family_groups:
  <div class="small muted">No family yet: create them on Departments and families.</div>
  % end
</fieldset>
