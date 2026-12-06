% rebase('layout', title='OEE sheets', active='/oee')
<div class="page-header"><div class="grow"><h1>OEE sheets</h1><div class="sub">Shop-floor records per machine, day, shift and time slot. Pick a machine and open the day to fill in.</div></div>
  <div class="actions">
    % if machine:
    <a class="btn emphasized" href="/oee/{{machine['id']}}/{{today}}">{{!icon('edit')}} Today's sheet</a>
    <a class="btn" href="/oee/export/{{machine['id']}}/{{month}}">{{!icon('download')}} Export month</a>
    % end
    <a class="btn" href="/oee/settings">{{!icon('sliders')}} Settings</a>
  </div></div>
% if not machines:
<div class="card"><div class="empty">{{!icon('cpu')}}<div>No machines yet.</div><p><a class="btn emphasized" href="/machines/new">Create a machine</a></p></div></div>
% else:
<form method="get" class="card filterbar" style="padding:.75rem 1rem;display:flex;gap:.75rem;align-items:flex-end;flex-wrap:wrap">
  <div class="field"><label for="machine">Machine</label><select id="machine" name="machine" onchange="this.form.submit()">
    % for m in machines:
    <option value="{{m['id']}}" {{'selected' if machine and m['id'] == machine['id'] else ''}}>{{m['code']}}{{' — ' + m['description'] if m['description'] else ''}}</option>
    % end
  </select></div>
  <div class="field"><label for="month">Month</label><input type="month" id="month" name="month" value="{{month}}" onchange="this.form.submit()"></div>
  <div class="segmented"><a href="/oee?machine={{machine['id'] if machine else ''}}&month={{prev_month}}">‹ Previous</a><a href="/oee?machine={{machine['id'] if machine else ''}}&month={{next_month}}">Next ›</a></div>
</form>
% if machine:
<div class="kpis">
  <div class="kpi {{tone(totals['oee'])}}"><div class="label">OEE of {{month_title}}</div><div class="value">{{pct(totals['oee'])}}</div><div class="hint">good pieces ÷ target of the filled slots</div></div>
  <div class="kpi info"><div class="label">Sheets filled</div><div class="value">{{totals['sheets']}}</div></div>
  <div class="kpi"><div class="label">Good pieces</div><div class="value">{{num(totals['good'])}}</div></div>
  <div class="kpi {{'critical' if totals['scrap'] else ''}}"><div class="label">Non-conforming</div><div class="value">{{num(totals['scrap'])}}</div></div>
  <div class="kpi"><div class="label">Minutes lost</div><div class="value">{{num(totals['loss'])}}</div><div class="hint">setup + technical + organizational</div></div>
</div>
<div class="card"><div class="table-wrap"><table class="data">
  <thead><tr><th>Day</th><th></th>
    % for s in shift_order:
    <th class="num">{{'1st' if s == 1 else ('2nd' if s == 2 else '3rd')}} shift</th>
    % end
    <th class="num">Day OEE</th><th class="num">Good</th><th class="num">Non-conf.</th><th class="num">Lost (min)</th><th></th></tr></thead><tbody>
  % for d in days:
    <tr {{!'style="background:var(--surface-3)"' if d['date'] == today else ''}}>
      <td><strong>{{d['day']}}</strong></td><td class="muted small">{{d['weekday']}}</td>
      % for s in shift_order:
      <td class="num">{{!('<span class="status %s">%s</span>' % (tone(d['oee'].get(s)), pct(d['oee'].get(s)))) if d['oee'].get(s) is not None else '<span class="muted">—</span>'}}</td>
      % end
      <td class="num">{{!('<span class="status %s">%s</span>' % (tone(d['day_oee']), pct(d['day_oee']))) if d['day_oee'] is not None else '<span class="muted">—</span>'}}</td>
      <td class="num">{{num(d['good']) if d['saved'] else '—'}}</td>
      <td class="num">{{num(d['scrap']) if d['saved'] else '—'}}</td>
      <td class="num">{{num(d['loss']) if d['saved'] else '—'}}</td>
      <td class="nowrap"><a class="btn sm {{'' if d['saved'] else ('emphasized' if d['date'] == today else '')}}" href="/oee/{{machine['id']}}/{{d['date']}}">{{'Open' if d['saved'] else 'Fill in'}}</a></td></tr>
  % end
  </tbody></table></div>
  <div class="card-body small muted">Colors: green ≥ {{colours['good']}} %, amber ≥ {{colours['fair']}} %, red below. A slot without part numbers and pieces has no target and does not count in the OEE (as in the Excel workbook).</div></div>
% end
% end
