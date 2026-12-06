% rebase('layout', title=f['name'], active='/admin')
<div class="page-header"><div class="grow"><h1>{{i18n.t(f['name'])}}</h1><div class="sub">Family of the requirements indicator · <span class="mono">?page={{f['page_key']}}</span></div></div>
  <div class="actions"><a class="btn" href="/indicators/requirements?page={{f['page_key']}}">{{!icon('list')}} Open the page</a><a class="btn" href="/admin/needs-families">{{!icon('back')}} Families</a></div></div>
% include('partials/admin_tabs')
<form method="post" action="/admin/needs-families/{{f['id']}}" class="card">
  <input type="hidden" name="action" value="save">
  <div class="card-header"><strong>Family</strong>{{!' <span class="status info">Built-in</span>' if f['builtin'] else ''}}</div>
  <div class="card-body">
    % if f['supply_area'] and members is not None:
    <div class="strip {{'info' if members else 'warning'}}">{{!icon('info' if members else 'alert')}}<div>
      % if members:
      <span class="mono">{{f['supply_area']}}</span>: {{members}} <span>materials with a control cycle (PKHD) in this AAP.</span>
      % else:
      No material has a control cycle in the AAP <strong>{{f['supply_area']}}</strong>: check the AAP of the family or load the PKHD on <a href="/imports">Imports</a>.
      % end
    </div></div>
    % end
    % include('partials/needs_family_fields', f=f)
    <div class="form-actions"><button class="btn emphasized" type="submit">{{!icon('check')}} Save</button></div>
  </div>
</form>
% if not f['builtin']:
<form method="post" action="/admin/needs-families/{{f['id']}}" class="card" data-confirm="Delete this family? Its page leaves the indicator.">
  <input type="hidden" name="action" value="delete">
  <div class="card-body" style="display:flex;justify-content:space-between;align-items:center;gap:1rem;flex-wrap:wrap">
    <span class="muted small">The family and its links to the groups are deleted; the materials and the data of SAP stay.</span>
    <button class="btn negative" type="submit">{{!icon('trash')}} Delete family</button></div>
</form>
% else:
<div class="card"><div class="card-body muted small">A built-in family cannot be deleted; untick "Active" to take it out of the indicator.</div></div>
% end
