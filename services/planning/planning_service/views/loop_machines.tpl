% rebase('layout', title='Loop machines', active='/loops')
<div class="page-header"><div class="grow"><div class="breadcrumbs"><a href="/loops">Loops</a> › Loop {{loop['number']}}</div><h1>Machines · loop {{loop['number']}}</h1><div class="sub">{{loop['description'] or ''}}</div></div>
  <div class="actions"><a class="btn" href="/loops/{{loop['id']}}/materials">Materials</a></div></div>
<div class="card">
  % if machines:
  <div class="table-wrap"><table class="data"><thead><tr><th>Code</th><th>Description</th><th class="num">Capacity (min/day)</th><th class="num">Base OEE</th><th>Status</th></tr></thead><tbody>
  % for m in machines:
  <tr><td><a href="/machines/{{m['id']}}/edit"><strong>{{m['code']}}</strong></a></td><td>{{m['description']}}</td><td class="num">{{fmt_number(m['nominal_capacity_minutes'])}}</td><td class="num">{{fmt_number((m['oee_base'] or 0) * 100, 1)}} %</td>
    <td>{{!'<span class="status positive">Active</span>' if m['active'] else '<span class="status neutral">Inactive</span>'}}</td></tr>
  % end
  </tbody></table></div>
  % else:
  <div class="empty">{{!icon('cpu')}}<div>No machines in this loop.</div></div>
  % end
</div>
