% rebase('layout', title='Settings', active='/admin')
<div class="page-header"><div class="grow"><h1>Settings</h1><div class="sub">Settings that change without a restart. Empty fields keep the value of the server configuration.</div></div></div>
% include('partials/admin_tabs')
<form method="post" action="/admin/settings" class="card"><div class="card-body">
  % for key, label, kind, help in settings:
  <div class="field settings-field">
    % if kind in ('check', 'check_on'):
    <label><input type="checkbox" name="{{key}}" value="1" {{'checked' if values[key] == '1' or (kind == 'check_on' and values[key] == '') else ''}}> {{label}}</label>
    % else:
    <label for="s-{{key}}">{{label}}</label>
    % if kind == 'text':
    <textarea id="s-{{key}}" name="{{key}}" rows="3" maxlength="4000">{{values[key]}}</textarea>
    % elif kind == 'number':
    <input type="number" id="s-{{key}}" name="{{key}}" min="1" max="240" value="{{values[key]}}" style="max-width:8rem">
    % else:
    <input type="text" id="s-{{key}}" name="{{key}}" value="{{values[key]}}" maxlength="400" placeholder="{{config_footer if key == 'footer_text' else ''}}">
    % end
    % end
    % if help:
    <div class="small muted">{{help}}</div>
    % end
  </div>
  % end
  <h3 class="settings-title" id="date-time">Date and time</h3>
  <div class="field settings-field">
    <label for="s-date_format">Date format</label>
    <select id="s-date_format" name="date_format" style="max-width:18rem">
      % for key, label, example in date_formats:
      <option value="{{key}}"{{' selected' if key == date_format else ''}} translate="no">{{label}} · {{example}}</option>
      % end
    </select>
    <div class="small muted">Used on every page and in the date fields; the database and the files keep the dates as they are.</div>
  </div>
  <div class="field settings-field">
    <span class="lbl">Time zone of each plant</span>
    <div class="table-wrap"><table class="data plant-zones"><thead><tr><th>Plants</th><th>Time zone</th><th>Time now in the plant</th></tr></thead><tbody>
      % for p in plants:
      <tr><td><strong>{{p['code']}}</strong> <span class="muted">{{p['name'] or ''}}</span></td>
        <td><select name="tz_{{p['id']}}" aria-label="Time zone of {{p['code']}}" data-search>
          % for z in zones:
          <option value="{{z}}"{{' selected' if z == p['zone'] else ''}}>{{z}}</option>
          % end
        </select></td>
        <td class="nowrap">{{p['now']}}</td></tr>
      % end
    </tbody></table></div>
    <div class="small muted">Everything recorded for the plant (imports, audit, OEE sheets, parameters, calculations) is written in its local time, not in the time of the server. Without a zone: America/Sao_Paulo.</div>
  </div>
  <div class="form-actions"><button class="btn emphasized" type="submit">{{!icon('check')}} Save settings</button></div>
</div></form>

