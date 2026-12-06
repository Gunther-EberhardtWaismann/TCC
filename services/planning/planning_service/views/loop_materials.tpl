% rebase('layout', title='Loop materials', active='/loops')
<div class="page-header"><div class="grow"><div class="breadcrumbs"><a href="/loops">Loops</a> › Loop {{loop['number']}}</div><h1>Materials · loop {{loop['number']}}</h1><div class="sub">{{loop['description'] or ''}}</div></div>
  <div class="actions"><a class="btn" href="/loops/{{loop['id']}}/machines">Machines</a></div></div>
<div class="card">
  % if materials:
  <div class="table-wrap"><table class="data"><thead><tr><th>Material</th><th>Description</th><th>Family</th><th>TN</th><th>Machine</th><th class="num">Cycle time</th><th class="num">Pieces/cart</th></tr></thead><tbody>
  % for m in materials:
  <tr><td><a href="/materials/{{m['id']}}/edit"><strong>{{m['material']}}</strong></a></td><td>{{m['description']}}{{!disc_badge(m['material'])}}</td><td>{{family_label(m['family'])}}</td><td>{{m['tn']}}</td><td>{{m['machine_code'] or '—'}}</td><td class="num">{{fmt_number(m['cycle_time'], 2)}}</td><td class="num">{{m['pieces_per_cart']}}</td></tr>
  % end
  </tbody></table></div>
  % else:
  <div class="empty">{{!icon('box')}}<div>No materials in this loop.</div></div>
  % end
</div>
