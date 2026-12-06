% rebase('layout', title='Machines')
<div class="page-header"><div class="grow"><h1>Machines</h1><div class="sub">Capacity and base OEE of each machine, grouped by loop.</div></div>
  <div class="actions"><a class="btn emphasized" href="/machines/new">{{!icon('plus')}} New machine</a></div></div>
<div class="card">
  % if machines:
  <div class="table-wrap"><table class="data"><thead><tr><th>Code</th><th>Description</th><th class="num">Loop</th><th>Department</th><th class="num">Capacity (min/day)</th><th class="num">Base OEE</th><th>Status</th><th></th></tr></thead><tbody>
  % for m in machines:
    <tr><td><a href="/machines/{{m['id']}}/edit"><strong>{{m['code']}}</strong></a></td><td>{{m['description']}}</td><td class="num">{{m['loop_num']}}</td>
      <td class="small">{{department_label(m.get('department'))}}</td>
      <td class="num">{{fmt_number(m['nominal_capacity_minutes'])}}</td><td class="num">{{fmt_number((m['oee_base'] or 0) * 100, 1)}} %</td>
      <td>{{!'<span class="status positive">Active</span>' if m['active'] else '<span class="status neutral">Inactive</span>'}}</td>
      <td class="actions-cell">
        <a class="btn sm transparent icon-only" href="/machine-sizes/{{m['id']}}/setup" aria-label="Sizes and setup of {{m['code']}}" title="Nominal sizes and setup times">{{!icon('sliders')}}</a>
        <a class="btn sm transparent icon-only" href="/machines/{{m['id']}}/edit" aria-label="Edit {{m['code']}}" title="Edit">{{!icon('edit')}}</a>
        <form class="inline" method="post" action="/machines/{{m['id']}}/delete" data-confirm="Delete machine {{m['code']}}?" data-confirm-ok="Delete" data-danger><button class="btn sm transparent negative icon-only" aria-label="Delete {{m['code']}}" title="Delete">{{!icon('trash')}}</button></form></td></tr>
  % end
  </tbody></table></div>
  % else:
  <div class="empty">{{!icon('cpu')}}<div>No machines yet.</div><p><a class="btn emphasized" href="/machines/new">Create a machine</a></p></div>
  % end
</div>
