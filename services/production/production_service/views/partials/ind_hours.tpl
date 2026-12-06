<div class="card"><div class="card-header"><h3>Time slot by machine</h3></div>
  <div class="table-wrap wrap-tall"><table class="data pivot hours"><thead>
    <tr><th rowspan="2">Hour</th>
      % for m in maes:
      <th colspan="5" style="text-align:center">{{m}}</th>
      % end
      <th colspan="5" style="text-align:center">Total</th></tr>
    <tr>
      % for m in maes + ['']:
      <th class="num">Good pieces</th><th class="num">Average OEE %</th><th class="num">Setup</th><th class="num">Technical</th><th class="num">Organizational</th>
      % end
    </tr></thead><tbody>
    % for s in slots:
    <tr><td class="nowrap">{{s}}</td>
      % for m in maes:
      %   c = cells.get((s, m))
      %   if c:
      <td class="num">{{num(c[0])}}</td><td class="num">{{pct(c[1])}}</td><td class="num">{{num(c[2])}}</td><td class="num">{{num(c[3])}}</td><td class="num">{{num(c[4])}}</td>
      %   else:
      <td></td><td></td><td></td><td></td><td></td>
      %   end
      % end
      % c = slot_totals[s]
      <td class="num"><strong>{{num(c[0])}}</strong></td><td class="num">{{pct(c[1])}}</td><td class="num">{{num(c[2])}}</td><td class="num">{{num(c[3])}}</td><td class="num">{{num(c[4])}}</td></tr>
    % end
    </tbody><tfoot><tr><th>Total</th>
      % for m in maes:
      % c = mae_totals[m]
      <th class="num">{{num(c[0])}}</th><th class="num">{{pct(c[1])}}</th><th class="num">{{num(c[2])}}</th><th class="num">{{num(c[3])}}</th><th class="num">{{num(c[4])}}</th>
      % end
      <th class="num">{{num(grand[0])}}</th><th class="num">{{pct(grand[1])}}</th><th class="num">{{num(grand[2])}}</th><th class="num">{{num(grand[3])}}</th><th class="num">{{num(grand[4])}}</th></tr></tfoot></table></div>
  % if not get('tv'):
  <div class="card-body small muted">Select the machines in the list on the left to narrow the matrix.</div>
  % end
</div>
