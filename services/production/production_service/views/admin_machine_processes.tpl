% rebase('layout', title='Machines and processes', active='/admin')
<div class="page-header"><div class="grow"><h1>Machines and processes</h1><div class="sub">The process and the product line (PDCL) under which each machine counts in the production indicators. Automatic: the area of the machine (Shop floor › Areas) or, for the loaded OEE history, the file. A process chosen here wins over both, in every month already loaded and in the next ones, also for a machine that is not registered on the platform.</div></div>
  <div class="actions"><a class="btn" href="/areas">{{!icon('layers')}} Areas</a><a class="btn" href="/indicators">{{!icon('bars')}} Open the indicators</a></div></div>
% include('partials/admin_tabs')
% if missing:
<div class="strip warning">{{!icon('alert')}}<div>{{('1 machine without process in the indicators: ' if len(missing) == 1 else '%d machines without process in the indicators: ' % len(missing)) + ', '.join(missing)}}</div></div>
% end
<form method="post" action="/admin/machine-processes" class="card">
  <div class="table-wrap"><table class="data machine-processes">
    <thead><tr><th>MAE</th><th>Machine</th><th>Area</th><th>Now in the indicators</th><th>Process</th><th>PDCL</th></tr></thead><tbody>
    % for m in machines:
    % chosen = m['chosen']
    % pick = chosen[0] if chosen else ''
    % line = chosen[1] if chosen and chosen[1] != pdcl_of.get(chosen[0], '') else ''
    % badge = {'chosen': 'info', 'none': 'critical'}.get(m['source'], 'neutral')
    <tr id="m-{{m['mae']}}"><td class="mono"><strong>{{m['mae']}}</strong><input type="hidden" name="mae" value="{{m['mae']}}"></td>
      <td class="small">
        % if m['registered']:
        {{m['description'] or '—'}}
        % else:
        <span class="muted">Not registered on the platform</span>
        % end
      </td>
      <td class="small">
        % if m['area']:
        {{m['area']}}<div class="muted">{{m['area_pdcl']}}</div>
        % else:
        <span class="muted">—</span>
        % end
      </td>
      <td class="small">
        % if m['process']:
        <strong>{{m['process']}}</strong>{{(' · ' + m['pdcl']) if m['pdcl'] else ''}}
        % end
        <div><span class="status {{badge}}">{{sources[m['source']]}}</span></div>
      </td>
      <td><select class="mp-process" name="process:{{m['mae']}}" aria-label="Process of the machine {{m['mae']}}">
        <option value="">Automatic (area or file)</option>
        % for group_line, names in groups:
        <optgroup label="{{group_line or i18n.t('Without product line')}}">
          % for name in names:
          <option value="{{name}}" {{'selected' if name == pick else ''}}>{{name}}</option>
          % end
        </optgroup>
        % end
      </select></td>
      <td><select class="mp-pdcl" name="pdcl:{{m['mae']}}" aria-label="Product line of the machine {{m['mae']}}">
        <option value="">From the process</option>
        % for l in lines:
        <option value="{{l}}" {{'selected' if l == line else ''}}>{{l}}</option>
        % end
      </select></td></tr>
    % end
    % if not machines:
    <tr><td colspan="6" class="muted">No machines yet: register them on Machines or load the OEE history on Imports.</td></tr>
    % end
  </tbody></table></div>
  <div class="card-body form-actions"><button class="btn emphasized" type="submit">{{!icon('check')}} Save machines and processes</button>
    <span class="small muted">Only the machines whose choice changed are saved. A new process is created as an area on Areas.</span></div>
</form>
