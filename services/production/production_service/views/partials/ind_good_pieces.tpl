% if view != 'monthly':
% if get('per_process'):
<div class="card ind-good ind-good-process" id="good-pieces"><div class="card-header"><h3>Good pieces by process</h3></div>
  <div class="dial-list">
    % for g in process_gauges:
    <div class="dial"><div class="dial-name"><i class="sw s{{g['slot']}}"></i> {{g['name']}}</div>{{!g['svg']}}</div>
    % end
  </div>
  % if not get('tv'):
  <div class="card-body small muted">Each process against its own goal until yesterday. The pieces of different processes are not added up.</div>
  % end
</div>
% else:
<div class="card ind-good" id="good-pieces"><div class="card-header"><h3>Good pieces</h3></div><div class="card-body gauge-box">{{!gauge}}
  <dl class="gauge-nums">
    <div><dt>Good pieces</dt><dd>{{num(t['good'])}}</dd></div>
    <div><dt>Goal until yesterday</dt><dd>{{num(goal_until)}}</dd></div>
    <div><dt>Total goal</dt><dd>{{num(goal_total)}}</dd></div>
  </dl></div></div>
% end
% end
