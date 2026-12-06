% rebase('layout', title='Database')
<div class="page-header"><div class="grow"><h1>Database</h1><div class="sub">The data of the application lives only in the MySQL server. Each service keeps its own database.</div></div></div>
<div class="strip info">{{!icon('info')}}<div>Copies of the data are the backups of the MySQL server (managed relational database keeps them automatically and restores any moment of the retention period). No database file is kept by the application.</div></div>
% tls = next((item['tls'] for item in databases if not item['error'] and item.get('tls')), None)
<div class="card"><div class="card-header"><h3>Encryption</h3></div><div class="card-body">
  <dl class="kv">
    <dt>Browser connection</dt><dd>
    % if scheme == 'https':
    <span class="status positive">HTTPS</span> Encrypted with TLS; plain HTTP is sent to HTTPS on cloud provider.
    % else:
    <span class="status warning">HTTP</span> Not encrypted: local test without cloud provider.
    % end
    </dd>
    <dt>Connection to the MySQL server</dt><dd>
    % if not tls:
    <span class="status warning">Unknown</span> No service answered.
    % elif tls.get('error'):
    <span class="status warning">Unknown</span> {{tls['error']}}
    % elif tls.get('version'):
    % if tls.get('wanted'):
    <span class="status positive">{{tls['version']}}</span> Encrypted ({{tls.get('cipher') or '—'}}){{', server certificate checked' if tls.get('verified') else ''}}. A connection without TLS is refused.
    % else:
    <span class="status positive">{{tls['version']}}</span> Encrypted ({{tls.get('cipher') or '—'}}). Local server with MYSQL_SSL=0: a connection without TLS would also be accepted, which never happens on cloud provider.
    % end
    % else:
    <span class="status warning">Not encrypted</span> Local server with MYSQL_SSL=0. On cloud provider this is never accepted.
    % end
    </dd>
    % if tls and not tls.get('error'):
    <dt>The MySQL server requires TLS</dt><dd>
    % if tls.get('required'):
    <span class="status positive">Yes</span> require_secure_transport = ON{{(' · ' + tls['offered']) if tls.get('offered') else ''}}
    % else:
    <span class="status warning">No</span> Turn require_secure_transport ON in Server parameters of the MySQL server in the cloud provider portal.
    % end
    </dd>
    % end
    <dt>Data at rest</dt><dd>managed relational database encrypts the data files, backups and logs on disk with AES-256 (keys managed by Microsoft). It is always on and needs no setting.</dd>
  </dl>
</div></div>
% for item in databases:
<div class="card"><div class="card-header"><h3>{{item['label']}}</h3><span class="muted small mono">{{item['name']}}</span></div>
  % if item['error']:
  <div class="card-body"><div class="strip warning" style="margin:0">{{!icon('alert')}}<div>The service did not answer: {{item['error']}}</div></div></div>
  % else:
  <div class="card-body"><div class="kpis">
    <div class="kpi info"><div class="label">Size</div><div class="value">{{'%.1f' % (item['size'] / 1048576)}} MB</div></div>
    <div class="kpi info"><div class="label">Tables</div><div class="value">{{len(item['tables'])}}</div></div>
  </div></div>
  <div class="table-wrap"><table class="data"><thead><tr><th>Table</th><th class="num">Rows</th></tr></thead><tbody>
    % for name, rows in item['tables']:
    <tr><td class="mono">{{name}}</td><td class="num">{{fmt_number(rows)}}</td></tr>
    % end
    </tbody></table></div>
  % end
</div>
% end
