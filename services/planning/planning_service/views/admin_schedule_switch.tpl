% rebase('layout', title=heading, active='/admin')
<div class="page-header"><div class="grow"><h1>{{heading}}</h1><div class="sub">{{intro}}</div></div>
  <div class="actions"><a class="btn" href="/schedule">{{!icon('clipboard')}} Open the schedule</a></div></div>
% include('partials/admin_tabs')
% if not saved:
<div class="strip info">{{!icon('info')}}<div>Not saved yet: every MRP controller is released, as before. After saving, only the ticked controllers are.</div></div>
% end
<form method="post" action="{{path}}" class="card switch-card">
  <div class="card-header switch-head"><strong>MRP controllers</strong><span class="muted small"><span>Released:</span> <span data-check-count="controller">{{released}}</span> / {{len(rows)}}</span></div>
  <div class="card-body">
    % if rows:
    <div class="check-row switch-all"><label><input type="checkbox" data-check-all="controller" {{'checked' if released == len(rows) else ''}}> Tick all</label></div>
    <div class="check-grid switch-grid">
      % for r in rows:
      <label><input type="checkbox" name="controller" value="{{r['name']}}" {{'checked' if r['on'] else ''}}> <span class="mono">{{r['name']}}</span>{{!'' if r['demand'] else ' <span class="muted small">without demand now</span>'}}</label>
      % end
    </div>
    % else:
    <div class="empty">{{!icon('clipboard')}}<div>No MRP controller with assembly or export demand yet. Type the controllers below.</div></div>
    % end
    <div class="field switch-extra"><label for="extra">Other MRP controllers (optional)</label><input type="text" id="extra" name="extra" maxlength="400" placeholder="L12, L13" style="text-transform:uppercase"><span class="hint">Separate them with commas. They are released together with the ticked ones.</span></div>
  </div>
  <div class="dlg-foot switch-foot"><button class="btn emphasized" type="submit" data-busy>{{!icon('check')}} Save</button></div>
</form>
