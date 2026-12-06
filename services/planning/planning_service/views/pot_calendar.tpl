% rebase('layout', title='Production calendar', active='/parameters')
% import calendar as _cal
% month_label = config.MONTH_NAMES[int(month) - 1] if month.isdigit() and 1 <= int(month) <= 12 else month
<div class="page-header"><div class="grow"><div class="breadcrumbs"><a href="/parameters">Parameters</a> › Production calendar</div>
  <h1>Production calendar · {{machine['code']}}</h1><div class="sub">Loop {{loop_num}} · {{month_label}} — tick the days the machine produces and adjust the minutes.</div></div></div>
<form method="post" action="/pot-calendar/save">
  <input type="hidden" name="machine_id" value="{{machine['id']}}"><input type="hidden" name="loop_num" value="{{loop_num}}"><input type="hidden" name="month" value="{{month}}">
  <div class="kpis">
    <div class="kpi info"><div class="label">Working days</div><div class="value" id="k-days">0</div></div>
    <div class="kpi info"><div class="label">POT total (min)</div><div class="value" id="k-total">0</div></div>
    <div class="kpi"><div class="label">Average per day (min)</div><div class="value" id="k-avg">0</div></div>
  </div>
  <div class="card"><div class="table-wrap" style="max-height:68vh"><table class="data" id="cal-table"><thead><tr><th>Produce</th><th>Date</th><th>Weekday</th><th>Note</th><th class="num">POT (min)</th></tr></thead><tbody>
  % for d in days:
    % holiday = holidays.get(d['date'])
    <tr>
      <td><input type="checkbox" name="produce_{{d['date']}}" {{'checked' if d['produce'] else ''}} aria-label="Produce on {{d['date']}}"><input type="hidden" name="day_{{d['date']}}" value="1"><input type="hidden" name="weekday_{{d['date']}}" value="{{d['weekday']}}"></td>
      <td>{{fmt_date(d['date'])}}</td><td>{{d['weekday']}}</td>
      <td>{{!('<span class="status critical">' + holiday.replace('&', '&amp;').replace('<', '&lt;') + '</span>') if holiday else ''}}</td>
      <td class="num" style="width:9rem"><input type="number" step="any" min="0" name="pot_{{d['date']}}" value="{{d['pot_minutes']}}" aria-label="POT minutes on {{d['date']}}" style="text-align:right"></td>
    </tr>
  % end
  </tbody></table></div></div>
  <div class="form-actions"><button class="btn emphasized" type="submit">{{!icon('check')}} Save calendar</button><a class="btn" href="/parameters">Cancel</a></div>
</form>
<script>
  (function () {
    var rows = document.querySelectorAll('#cal-table tbody tr');
    function sum() { var n = 0, t = 0; rows.forEach(function (r) { var c = r.querySelector('input[type=checkbox]'), v = r.querySelector('input[type=number]'); if (c.checked) { n++; t += parseFloat(v.value) || 0; } });
      document.getElementById('k-days').textContent = n; document.getElementById('k-total').textContent = Math.round(t).toLocaleString('en-US'); document.getElementById('k-avg').textContent = n ? Math.round(t / n).toLocaleString('en-US') : 0; }
    document.getElementById('cal-table').addEventListener('input', sum); document.getElementById('cal-table').addEventListener('change', sum); sum();
  })();
</script>
