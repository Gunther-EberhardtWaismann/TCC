<div class="card"><div class="card-header"><h3>Part number</h3></div>
  <div class="table-wrap wrap-mid"><table class="data"><thead><tr><th>Part number</th><th class="num">Good pieces</th><th class="num">NC pieces</th></tr></thead><tbody>
    % for pn_, good, nc in pn:
    <tr><td class="mono">{{pn_}}</td><td class="num">{{num(good)}}</td><td class="num">{{num(nc)}}</td></tr>
    % end
    % if not pn:
    <tr><td colspan="3" class="muted">No part numbers recorded.</td></tr>
    % end
  </tbody></table></div></div>
