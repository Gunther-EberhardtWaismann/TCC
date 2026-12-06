% rebase('layout', title='Loops')
<div class="page-header"><div class="grow"><h1>Loops</h1><div class="sub">Production loops with their machines and materials.</div></div>
  <div class="actions"><a class="btn emphasized" href="/loops/new">{{!icon('plus')}} New loop</a></div></div>
% include('partials/messages', error=error)
<div class="card">
  % if loops:
  <div class="table-wrap"><table class="data"><thead><tr><th class="num">Loop</th><th>Description</th><th>Family</th><th>MRP controller</th><th>Owner</th><th class="num">Machines</th><th class="num">Materials</th><th></th></tr></thead><tbody>
  % for l in loops:
    <tr><td class="num"><strong>{{l['number']}}</strong></td><td>{{l['description']}}</td><td>{{family_label(l['family']) or '—'}}</td><td>{{l.get('mrp_controller') or '—'}}</td><td>{{l['owner']}}</td>
      <td class="num"><a href="/loops/{{l['id']}}/machines">{{l['machine_count']}}</a></td><td class="num"><a href="/loops/{{l['id']}}/materials">{{l['material_count']}}</a></td>
      <td class="actions-cell">
        <a class="btn sm transparent icon-only" href="/loops/{{l['id']}}/edit" aria-label="Edit loop {{l['number']}}" title="Edit">{{!icon('edit')}}</a>
        <form class="inline" method="post" action="/loops/{{l['id']}}/delete" {{!('data-confirm="Delete loop %s?"' % l['number']) if not l['machine_count'] else ''}}><button class="btn sm transparent negative icon-only" aria-label="Delete loop {{l['number']}}" title="Delete">{{!icon('trash')}}</button></form></td></tr>
  % end
  </tbody></table></div>
  % else:
  <div class="empty">{{!icon('repeat')}}<div>No loops yet.</div><p><a class="btn emphasized" href="/loops/new">Create a loop</a></p></div>
  % end
</div>
