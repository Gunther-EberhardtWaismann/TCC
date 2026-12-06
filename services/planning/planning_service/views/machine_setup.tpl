% rebase('layout', title='Setup times ' + machine['code'], active='/machine-sizes')
<div class="page-header"><div class="grow"><div class="breadcrumbs"><a href="/machine-sizes">Machine sizes</a> › {{machine['code']}}</div>
  <h1>Setup times — machine {{machine['code']}}</h1><div class="sub">{{machine['description'] or ''}} Time in minutes to change the machine from the size in the row to the size in the column.</div></div>
  <div class="actions"><a class="btn" href="/machine-sizes">Back</a></div></div>
% if len(sizes) < 2:
<div class="strip warning">{{!icon('alert')}}<div>Tick at least two nominal sizes for this machine first. <a href="/machine-sizes">Choose sizes</a></div></div>
% else:
<div class="kpis">
  <div class="kpi info"><div class="label">Sizes allowed</div><div class="value" style="font-size:1.25rem">{{', '.join(str(s) for s in sizes)}}</div></div>
  % filled = len([1 for (a, b), v in times.items() if a in sizes and b in sizes and a != b])
  <div class="kpi {{'positive' if filled == len(sizes) * (len(sizes) - 1) else 'critical'}}"><div class="label">Changeovers defined</div><div class="value">{{filled}} / {{len(sizes) * (len(sizes) - 1)}}</div></div>
  % if in_use:
  <div class="kpi"><div class="label">Registered materials by size</div><div class="value" style="font-size:1.1rem">{{', '.join('%s: %s' % (s, n) for s, n in sorted(in_use.items()))}}</div></div>
  % end
</div>
<form method="post" class="card">
  <div class="table-wrap"><table class="data" style="width:auto"><thead><tr><th>From \ To</th>
    % for b in sizes:
    <th class="num" style="text-align:center">{{b}}</th>
    % end
    </tr></thead><tbody>
  % for a in sizes:
    <tr><th scope="row" class="num">{{a}}</th>
      % for b in sizes:
        % if a == b:
        <td style="text-align:center;background:var(--bg-subtle, rgba(128,128,128,.12))" class="muted">—</td>
        % else:
        <td><input type="number" step="any" min="0" style="width:6rem;text-align:right" name="t_{{a}}_{{b}}" value="{{'' if (a, b) not in times else (int(times[(a, b)]) if float(times[(a, b)]).is_integer() else times[(a, b)])}}" aria-label="Setup from {{a}} to {{b}} in minutes"></td>
        % end
      % end
    </tr>
  % end
  </tbody></table></div>
  <div class="card-body"><div class="form-grid">
    <div class="field"><label for="fill">Fill empty cells with (min)</label><input type="number" step="any" min="0" id="fill" name="fill" placeholder="leave empty to keep them blank"></div>
    <div class="field"><label>&nbsp;</label><label style="display:flex;gap:.5rem;align-items:center;font-weight:400"><input type="checkbox" name="symmetric" value="1"> Use the same time for the opposite direction when it is empty</label></div>
  </div>
  <div class="form-actions"><button class="btn emphasized" type="submit">{{!icon('check')}} Save</button><a class="btn" href="/machine-sizes">Cancel</a></div></div>
</form>
% if others:
<form method="post" class="card" data-confirm="Replace all setup times of this machine with the ones copied?"><div class="card-body"><div class="filterbar">
  <div class="field"><label for="copy_from">Copy the setup times of another machine</label>
    <select id="copy_from" name="copy_from">
      % for o in others:
      <option value="{{o['id']}}">{{o['code']}}</option>
      % end
    </select></div>
  <button class="btn" type="submit">Copy (only the sizes ticked here are kept)</button>
</div></div></form>
% end
% end
