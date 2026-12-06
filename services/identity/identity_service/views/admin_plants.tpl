% rebase('layout', title='Plants', active='/admin')
<div class="page-header"><div class="grow"><h1>Plants</h1><div class="sub">Materials, machines, loops and areas belong to one plant. Groups see only the plants given to them (none given: every plant).</div></div></div>
% include('partials/admin_tabs')
<form method="post" action="/admin/plants" class="card"><div class="card-body">
  <input type="hidden" name="action" value="add">
  <div class="form-grid" style="align-items:flex-end">
    <div class="field"><label for="p-code">Plant code (SAP)</label><input type="text" id="p-code" name="code" required maxlength="10" placeholder="e.g. SAMPLE-01"></div>
    <div class="field"><label for="p-name">Name</label><input type="text" id="p-name" name="name" maxlength="120"></div>
    <div class="field"><button class="btn emphasized" type="submit">{{!icon('plus')}} Add plant</button></div>
  </div></div></form>
<div class="card"><div class="table-wrap"><table class="data">
  <thead><tr><th>Code</th><th>Name</th><th>Active</th><th>Time zone</th><th class="num">Materials</th><th class="num">Machines</th><th class="num">Loops</th><th class="num">Areas</th><th></th></tr></thead><tbody>
  % for p in plants:
  <tr>
    <td><form id="pf-{{p['id']}}" method="post" action="/admin/plants"><input type="hidden" name="id" value="{{p['id']}}"></form>
      <input form="pf-{{p['id']}}" type="text" name="code" value="{{p['code']}}" maxlength="10" aria-label="Plant code" style="width:7rem">
      % if p['id'] == default_plant:
      <span class="status info" title="Rows without a plant belong to this plant">Default</span>
      % end
    </td>
    <td><input form="pf-{{p['id']}}" type="text" name="name" value="{{p['name'] or ''}}" maxlength="120" aria-label="Name"></td>
    <td><input form="pf-{{p['id']}}" type="checkbox" name="active" value="1" {{'checked' if p['active'] else ''}} aria-label="Active"></td>
    <td class="small nowrap"><a href="/admin/settings#date-time" title="Change on Settings">{{p.get('timezone') or default_zone}}</a></td>
    % for t in ('materials', 'machines', 'loops', 'areas'):
    <td class="num"><a href="/admin/links?kind={{t}}&plant={{p['id']}}">{{p['counts'][t]}}</a></td>
    % end
    <td class="nowrap">
      <button form="pf-{{p['id']}}" class="btn sm" name="action" value="save" type="submit">{{!icon('check')}} Save</button>
      % if p['id'] != default_plant:
      <button form="pf-{{p['id']}}" class="btn sm" name="action" value="default" type="submit" title="Rows without a plant belong to the default plant">Make default</button>
      <button form="pf-{{p['id']}}" class="btn sm transparent negative icon-only" name="action" value="delete" type="submit" title="Delete" aria-label="Delete" data-confirm="Delete this plant?" data-confirm-ok="Delete" data-danger>{{!icon('trash')}}</button>
      % end
    </td>
  </tr>
  % end
  </tbody></table></div></div>
