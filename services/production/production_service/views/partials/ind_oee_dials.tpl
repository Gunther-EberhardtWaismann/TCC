% if oee_dials:
<div class="card ind-dials" id="oee-by-machine"><div class="card-header"><h3>OEE by machine</h3></div>
  <div class="dial-list">
    % for d in oee_dials:
    <div class="dial{{' dial-total' if d.get('total') else ''}}"><div class="dial-name">{{!('<i class="sw s%s"></i> ' % d['slot']) if d.get('slot') is not None else ''}}{{d['name']}}</div>{{!d['svg']}}</div>
    % end
  </div>
  % if not get('tv'):
  <div class="card-body small muted">OEE goal: the base OEE of the machine on Machines. The total of each process weighs the goals by the piece target of its machines; processes are never added up.</div>
  % end
</div>
% end
