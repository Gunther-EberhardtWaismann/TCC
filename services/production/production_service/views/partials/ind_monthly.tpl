<div class="card"><div class="card-header"><h3>Production by process and machine</h3><span class="legend"><span class="lg"><i class="sw ch-good"></i>Good pieces</span> <span class="lg"><i class="sw ch-nc"></i>Non-conforming</span></span></div>
  <div class="card-body">{{!combo}}</div></div>
<div class="card"><div class="card-header"><h3>Product line, process and machine by month</h3></div>
  <div class="table-wrap wrap-mid"><table class="data pivot"><thead>
    <tr><th rowspan="2">PDCL</th><th rowspan="2">Process</th><th rowspan="2">MAE</th>
      % for l in mlabels:
      <th colspan="2" class="num" style="text-align:center">{{l}}</th>
      % end
      <th colspan="2" class="num" style="text-align:center">Total</th></tr>
    <tr>
      % for l in mlabels + ['']:
      <th class="num">Good</th><th class="num">NC</th>
      % end
    </tr></thead><tbody>
    % for k in keys:
    <tr><td>{{k[0]}}</td><td>{{k[1]}}</td><td><strong>{{k[2]}}</strong></td>
      % tg = tn = 0
      % for m in month_list:
      %   g, n = mcells.get((k, m), (0, 0))
      %   tg += g
      %   tn += n
      <td class="num">{{num(g) if g else ''}}</td><td class="num">{{num(n) if n else ''}}</td>
      % end
      <td class="num"><strong>{{num(tg)}}</strong></td><td class="num">{{num(tn)}}</td></tr>
    % end
  </tbody></table></div></div>
