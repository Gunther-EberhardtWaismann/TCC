% rebase('layout', title='System parameters', active='/admin')
<div class="page-header"><div class="grow"><h1>System parameters</h1><div class="sub">Limits, lists, deadlines and values of the formulas used by the pages. A saved change reaches every page in a few seconds, without changing the code or publishing a new version.</div></div></div>
% include('partials/admin_tabs')
<div class="strip info">{{!icon('info')}}<div><span>Parameters with a value of their own:</span> <strong>{{changed}}</strong> <span>of</span> <strong>{{total}}</strong>. <span>The others keep the standard value. Passwords, certificates and the sign-in stay in the configuration of the server.</span></div></div>
<div class="param-sections">
  % for s in sections:
  <a class="card param-card" href="{{path}}/{{s['key']}}">
    <div class="card-header"><h3>{{s['title']}}</h3>
      % if s['changed']:
      <span class="status info"><span>Own values</span>: {{s['changed']}}</span>
      % end
    </div>
    <div class="card-body"><p>{{s['intro']}}</p><div class="small muted"><span>Parameters</span>: {{s['count']}}</div></div>
  </a>
  % end
</div>
