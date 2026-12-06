% rebase('layout', title='Parameters')
<div class="page-header"><div class="grow"><h1>Capacity parameters</h1><div class="sub">POT and replenishment-time inputs per machine, loop and month; the OEE and the maximum pull come from the OEE data of the last 3 months.</div></div>
  <div class="actions"><a class="btn emphasized" href="/parameters/new">{{!icon('plus')}} New parameters</a></div></div>
<div class="card">
  <div class="table-toolbar"><input type="search" placeholder="Search…" aria-label="Search parameters" data-table-filter="#params-table"><span class="grow"></span>
    <button class="btn sm transparent" data-export-csv="#params-table" data-filename="parameters">{{!icon('download')}} CSV</button></div>
  % if parameters:
  <div class="table-wrap"><table class="data" id="params-table" data-table><thead><tr>
    <th class="sortable">Machine<span class="sort-ind"></span></th><th class="sortable num" data-num>Loop<span class="sort-ind"></span></th><th class="sortable">Month<span class="sort-ind"></span></th>
    <th class="sortable num" data-num>POT days<span class="sort-ind"></span></th><th class="sortable num" data-num>POT total (min)<span class="sort-ind"></span></th>
    <th class="sortable num" data-num>OEE (%)<span class="sort-ind"></span></th><th class="sortable num wrap" data-num>Maximum pull 1st shift<span class="sort-ind"></span></th><th class="sortable num wrap" data-num>Maximum pull 2nd shift<span class="sort-ind"></span></th><th class="sortable num wrap" data-num>Maximum pull 3rd shift<span class="sort-ind"></span></th><th class="sortable num wrap" data-num>Maximum pull total<span class="sort-ind"></span></th><th data-no-export></th></tr></thead><tbody>
  % for p in parameters:
    % month_label = config.MONTH_NAMES[int(p['evaluation_month']) - 1] if (p['evaluation_month'] or '').isdigit() and 1 <= int(p['evaluation_month']) <= 12 else p['evaluation_month']
    <tr><td><a href="/parameters/{{p['id']}}/edit"><strong>{{p['machine_code']}}</strong></a></td><td class="num">{{p['loop_num']}}</td><td data-value="{{p['evaluation_month']}}">{{p['evaluation_month']}} · {{month_label}}</td>
      <td class="num">{{p['pot_days']}}</td><td class="num">{{fmt_number(p['pot_total'])}}</td><td class="num" title="{{'OEE data of the last 3 months' if p.get('oee_source') == 'history' else 'Base OEE of the machine (no OEE data)'}}">{{fmt_number((p['oee_without_setup'] or 0) * 100, 1)}} %</td><td class="num">{{fmt_number(p.get('max_pull_s1'), 0)}}</td><td class="num">{{fmt_number(p.get('max_pull_s2'), 0)}}</td><td class="num">{{fmt_number(p.get('max_pull_s3'), 0)}}</td><td class="num">{{fmt_number(p.get('max_pull_total'), 0)}}</td>
      <td class="actions-cell" data-no-export>
        <a class="btn sm" href="/pot-calendar/{{p['machine_id']}}/{{p['loop_num']}}/{{p['evaluation_month']}}">{{!icon('calendar')}} Calendar</a>
        <a class="btn sm transparent icon-only" href="/parameters/{{p['id']}}/edit" aria-label="Edit" title="Edit">{{!icon('edit')}}</a>
        <form class="inline" method="post" action="/parameters/{{p['id']}}/delete" data-confirm="Delete these parameters and the production calendar of that month?"><button class="btn sm transparent negative icon-only" aria-label="Delete" title="Delete">{{!icon('trash')}}</button></form></td></tr>
  % end
  </tbody></table></div>
  % else:
  <div class="empty">{{!icon('sliders')}}<div>No parameters yet.</div><p><a class="btn emphasized" href="/parameters/new">Create parameters</a></p></div>
  % end
</div>
