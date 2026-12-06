% rebase('layout', title='Administration', active='/admin')
<div class="page-header"><div class="grow"><h1>Administration</h1><div class="sub">Groups, screen access, filters per field and plants of the platform. Access comes only from the groups of the directory service: the platform keeps no personal data.</div></div></div>
% include('partials/admin_tabs')
% if sign_in_mode == 'off':
<div class="strip warning" role="status">{{!icon('alert')}}<div>Sign-in is switched off on this server (RELOWISA_AUTH=off): everybody is administrator and the rules below are not applied. On cloud provider they are.</div></div>
% end
<div class="kpis">
  <a class="kpi info admin-kpi" href="/admin/groups"><div class="value">{{counts['groups']}}</div><div class="label">Groups</div></a>
  <a class="kpi info admin-kpi" href="/admin/plants"><div class="value">{{counts['plants']}}</div><div class="label">Plants</div></a>
  <a class="kpi info admin-kpi" href="/admin/screens"><div class="value">{{counts['screen_grants']}}</div><div class="label">Screen grants</div></a>
  <a class="kpi info admin-kpi" href="/admin/filters"><div class="value">{{counts['filter_grants']}}</div><div class="label">Filter restrictions</div></a>
</div>
<div class="card"><div class="card-header"><strong>Last changes</strong><a class="small" href="/audit">Audit log</a></div>
  <div class="table-wrap"><table class="data"><thead><tr><th>When</th><th>Address</th><th class="num">Answer</th></tr></thead><tbody>
  % for c in changes:
    <tr><td class="nowrap small">{{c['at']}}</td><td class="small mono">{{c['method']}} {{c['path']}}</td><td class="num">{{c['status']}}</td></tr>
  % end
  % if not changes:
    <tr><td colspan="3" class="muted">No changes recorded yet.</td></tr>
  % end
  </tbody></table></div></div>
<div class="card"><div class="card-header"><strong>Master data and tools</strong><span class="muted small">The pages that manage the rest of the platform</span></div>
  <div class="card-body admin-shortcuts">
  % for label, url, icon_name in shortcuts:
    <a class="btn" href="{{url}}">{{!icon(icon_name)}} {{label}}</a>
  % end
  </div></div>
