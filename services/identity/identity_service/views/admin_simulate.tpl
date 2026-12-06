% rebase('layout', title='Simulate a group', active='/admin')
<div class="page-header"><div class="grow"><h1>Simulate a group</h1><div class="sub">See the platform exactly as the members of a group see it: menu, pages, greyed-out buttons, filters and plants. Nothing can be changed during the simulation; a bar at the top stops it.</div></div></div>
% include('partials/admin_tabs')
<form method="post" action="/admin/simulate" class="card"><div class="card-header"><strong>A group</strong></div><div class="card-body form-grid" style="align-items:flex-end">
  <div class="field"><label for="s-group">Group</label><select id="s-group" name="target" required>
    % for g in groups:
    <option value="g:{{g['id']}}">{{g['name']}}</option>
    % end
  </select></div>
  <div class="field"><button class="btn emphasized" type="submit">{{!icon('search')}} Simulate</button></div>
</div></form>
