% rebase('layout', title='Screen access', active='/admin')
<div class="page-header"><div class="grow"><h1>Screen access</h1><div class="sub">For every screen and group: no access (hidden from the menu and refused), view (read only) or edit. Standard rules = what the platform does without a grant: everybody reads, the managers change the data of their families, the administrators everything. Between several groups the highest level wins.</div></div></div>
% include('partials/admin_tabs')
<form method="post" action="/admin/screens" class="card">
  <div class="table-wrap screens-matrix"><table class="data">
    <thead><tr><th>Screen</th>
      % for g in groups:
      <th class="small"><a href="/admin/groups/{{g['id']}}">{{g['name']}}</a></th>
      % end
    </tr></thead><tbody>
    % for group, items in screens:
    <tr class="group-row"><th colspan="{{len(groups) + 1}}">{{group}}</th></tr>
    % for label, key in items:
    <tr><td class="nowrap">{{label}}</td>
      % for g in groups:
      <td>
        % include('partials/level_select', name='g:%d|%s' % (g['id'], key), value=grants.get('g:%d' % g['id'], {}).get(key, ''), inherit='Standard')
      </td>
      % end
    </tr>
    % end
    % end
  </tbody></table></div>
  <div class="card-body form-actions"><button class="btn emphasized" type="submit">{{!icon('check')}} Save screen access</button></div>
</form>
