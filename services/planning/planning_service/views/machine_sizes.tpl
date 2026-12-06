% rebase('layout', title='Machine sizes')
<div class="page-header"><div class="grow"><h1>Machine sizes</h1><div class="sub">Tick the nominal sizes each machine can run and, for the disc machines, the subcategories it makes (3X, 5X; none ticked = all). Then open its setup times to define the changeover between sizes. The automatic distribution only sends a material to a machine that takes its size and its subcategory.</div></div>
  <div class="actions"><button class="btn emphasized" type="submit" form="sizes-form">{{!icon('check')}} Save</button></div></div>
% if not machines:
<div class="card"><div class="empty">{{!icon('cpu')}}<div>No machines yet.</div><p><a class="btn emphasized" href="/machines/new">Create a machine</a></p></div></div>
% else:
<form method="post" id="sizes-form" class="card">
  <div class="table-wrap"><table class="data"><thead><tr><th>Machine</th><th>Description</th><th class="num">Loop</th>
    % for s in sizes:
    <th class="num" style="text-align:center">{{s}}</th>
    % end
    % for t in all_subcats:
    <th style="text-align:center" title="Subcategory">{{t}}</th>
    % end
    <th>Setup times</th></tr></thead><tbody>
  % for m in machines:
    % ok = allowed.get(m['id'], [])
    % used = in_use.get(m['id'], {})
    % n = len(ok)
    % pairs = n * (n - 1)
    % filled = counts.get(m['id'], 0)
    % blocked = [s for s in used if s not in ok]
    <tr><td><a href="/machines/{{m['id']}}/edit"><strong>{{m['code']}}</strong></a></td><td class="small">{{m['description']}}</td><td class="num">{{m['loop_num']}}</td>
      % for s in sizes:
      <td style="text-align:center"><input type="checkbox" name="can" value="{{m['id']}}:{{s}}" {{'checked' if s in ok else ''}} aria-label="Machine {{m['code']}} can run size {{s}}"></td>
      % end
      % mine = tags.get(m['id'], set())
      % for t in all_subcats:
      <td style="text-align:center">
        % if t in subcats.get(m['id'], ()) or t in mine:
        <input type="checkbox" name="tag" value="{{m['id']}}:{{t}}" {{'checked' if t in mine else ''}} aria-label="Machine {{m['code']}} makes subcategory {{t}}">
        % else:
        <span class="muted">—</span>
        % end
      </td>
      % end
      <td class="nowrap">
        % if n < 2:
        <span class="muted small">{{'select 2+ sizes' if n < 2 else ''}}</span>
        % else:
        <a class="btn sm" href="/machine-sizes/{{m['id']}}/setup">{{!icon('sliders')}} {{filled}}/{{pairs}}</a>
        % end
        % if blocked:
        <span class="status warning" title="Registered materials of these sizes are on this machine but the size is not allowed">{{!icon('alert')}} not allowed: {{', '.join(str(b) for b in sorted(blocked))}}</span>
        % end
      </td></tr>
  % end
  </tbody></table></div>
  <div class="card-body small muted">The setup column shows how many of the possible changeovers (from → to, between the ticked sizes) already have a time. Materials get their nominal size from the description (see the BoM page). Saving redistributes the materials of the current month over the machines at once.</div>
  <div class="card-body"><div class="form-actions"><button class="btn emphasized" type="submit">{{!icon('check')}} Save</button></div></div>
</form>
% end
