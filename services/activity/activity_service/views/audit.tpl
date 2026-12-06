% rebase('layout', title='Audit and retention')
<div class="page-header"><div class="grow"><h1>Audit and retention</h1><div class="sub">What was changed and when. The platform keeps no personal data: no name, sign-in, e-mail or IP address.</div></div>
  <div class="actions"><a class="btn" href="/audit/export.xlsx">{{!icon('download')}} Export to Excel</a></div></div>
<div class="card" style="margin-bottom:1rem">
  <div class="card-header"><h3>Data retention</h3></div>
  <div class="card-body">
    <p style="margin-top:0">The audit log (method, address and result of every change, refusal and download; no name, no sign-in, no IP address and no form content) is erased after <strong>{{audit_months}}</strong> months, the execution log of the terminal after <strong>{{log_days}}</strong> days. The job runs once a day; you can run it now.</p>
    <p class="muted small">The periods are set on Administration › Settings (or with the application setting RELOWISA_AUDIT_MONTHS). Stored audit rows: {{fmt_number(total)}}.</p>
    <form method="post" action="/audit/purge"><button class="btn emphasized" data-busy>Erase expired data now</button></form>
  </div>
</div>
<form method="get" class="card" style="margin-bottom:1rem"><div class="card-body" style="display:flex;gap:.75rem;flex-wrap:wrap;align-items:flex-end">
  <div class="field"><label for="a-q">Path</label><input id="a-q" type="search" name="q" value="{{q}}"></div>
  <button class="btn emphasized">Apply</button></div></form>
<div class="card">
  <div class="card-header"><h3>Audit log (last 500)</h3></div>
  <div class="table-wrap"><table class="data"><thead><tr><th>When</th><th>Method</th><th>Path</th><th class="num">Result</th></tr></thead><tbody>
    % for r in log:
    <tr><td class="nowrap">{{r['at']}}</td><td>{{r['method']}}</td><td class="small">{{r['path']}}</td>
      <td class="num"><span class="status {{'positive' if r['status'] < 400 else 'negative'}}">{{r['status']}}</span></td></tr>
    % end
    % if not log:
    <tr><td colspan="4"><div class="empty" style="padding:1.5rem">No entries.</div></td></tr>
    % end
  </tbody></table></div>
</div>
