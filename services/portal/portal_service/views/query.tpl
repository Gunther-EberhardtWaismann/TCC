% rebase('layout', title='SQL query')
<div class="page-header"><div class="grow"><h1>SQL query</h1><div class="sub">Read-only access to the database. Only a single SELECT statement is allowed.</div></div></div>
% include('partials/messages', error=error)
<form method="post" class="card"><div class="card-body">
  <div class="field"><label for="service">Service</label><select id="service" name="service">
    % for name, label in services:
    <option value="{{name}}" {{'selected' if name == service else ''}}>{{label}}</option>
    % end
  </select></div>
  <div class="field"><label for="q">Statement</label><textarea id="q" name="query" spellcheck="false" placeholder="SELECT * FROM materials LIMIT 20">{{text}}</textarea></div>
  <div class="form-actions" style="margin-top:.75rem"><button class="btn emphasized" type="submit">{{!icon('terminal')}} Run</button>
    <a class="btn transparent" href="/query?service={{service}}">Clear</a></div>
</div></form>
% if columns:
<div class="card">
  <div class="card-header"><h3>Result · {{len(rows)}} rows</h3><button class="btn sm" data-export-csv="#result" data-filename="query">{{!icon('download')}} CSV</button></div>
  % if truncated:
  <div class="card-body"><div class="strip warning" style="margin:0">{{!icon('alert')}}<div>Only the first {{limit}} rows are shown.</div></div></div>
  % end
  <div class="table-wrap card-body flush"><table class="data" id="result" data-table>
    <thead><tr>{{!''.join('<th class="sortable">%s<span class="sort-ind"></span></th>' % c for c in map(lambda x: x.replace('&','&amp;').replace('<','&lt;'), columns))}}</tr></thead>
    <tbody>
      % for row in rows:
      <tr>
        % for value in row:
        <td>{{'' if value is None else value}}</td>
        % end
      </tr>
      % end
    </tbody></table></div>
</div>
% end
