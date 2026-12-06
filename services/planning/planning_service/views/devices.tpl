% rebase('layout', title='Devices', active='/devices')
% me = current_user()
% mine = [f for f in families if me.can_family(f)]
% d = edit or {}
<div class="page-header"><div class="grow"><h1>Devices</h1>
  <div class="sub">The devices (fixtures) each nominal size needs. A machine can run a size only with a device of that size mounted, so when there are fewer devices than machines, the automatic distribution puts the size on at most as many machines as there are devices. A size without devices registered is not limited.</div></div>
  <div class="actions">
    <form method="get" action="/devices" class="inline"><label class="sr-only" for="d-family">Family</label><select id="d-family" name="family" onchange="this.form.submit()">
      <option value="">All families</option>
      % for f in families:
      <option value="{{f}}" {{'selected' if f == family else ''}}>{{family_label(f)}}</option>
      % end
    </select></form>
  </div></div>
% if error == 'fields':
<div class="strip negative" role="alert">{{!icon('alert')}}<div>Fill in the code, the nominal size and the quantity.</div></div>
% end

% if mine:
<form method="post" action="/devices" class="card">
  <div class="card-header"><strong>{{'Edit device ' + d['code'] if edit else 'New device'}}</strong></div>
  <div class="card-body">
  % if edit:
  <input type="hidden" name="id" value="{{d['id']}}">
  % end
  <div class="form-grid">
    <div class="field"><label for="v-code">Code</label><input type="text" id="v-code" name="code" maxlength="40" required value="{{d.get('code', '')}}"></div>
    <div class="field"><label for="v-desc">Description</label><input type="text" id="v-desc" name="description" maxlength="200" value="{{d.get('description') or ''}}"></div>
    <div class="field"><label for="v-family">Family</label><select id="v-family" name="family" required>
      % for f in mine:
      <option value="{{f}}" {{'selected' if f == (d.get('family') or family or mine[0]) else ''}}>{{family_label(f)}}</option>
      % end
    </select></div>
    <div class="field"><label for="v-size">Nominal size</label><select id="v-size" name="nominal_size" required>
      % for s in sizes:
      <option value="{{s}}" {{'selected' if s == d.get('nominal_size') else ''}}>{{s}}</option>
      % end
    </select></div>
    <div class="field"><label for="v-qty">Quantity</label><input type="number" min="0" id="v-qty" name="quantity" required value="{{d.get('quantity', 1)}}">
      <span class="hint">Identical units of this device.</span></div>
    <div class="field"><div class="check-row"><label><input type="checkbox" name="active" value="1" {{'checked' if d.get('active', 1) else ''}}> Active</label></div></div>
  </div>
  <div class="form-section">Machines it fits <span class="muted small">(none ticked: every machine of the family)</span></div>
  <div class="device-machines">
    % for m in machines:
    % if m['family'] in mine:
    <label data-family="{{m['family']}}"><input type="checkbox" name="machine" value="{{m['id']}}" {{'checked' if m['id'] in d.get('machines', ()) else ''}}> <strong>{{m['code']}}</strong> <span class="small muted">{{family_label(m['family'])}}</span></label>
    % end
    % end
  </div>
  <div class="form-actions"><button class="btn emphasized" type="submit">{{!icon('check')}} Save</button>
    % if edit:
    <a class="btn" href="/devices">Cancel</a>
    % end
  </div></div>
</form>
% end

<div class="card">
  <div class="card-header"><strong>Devices</strong> <span class="muted small">{{len(items)}}</span></div>
  % if not items:
  <div class="empty">{{!icon('box')}}<div>No device yet: the nominal sizes are not limited by devices.</div></div>
  % else:
  <div class="table-wrap"><table class="data"><thead><tr><th>Code</th><th>Description</th><th>Family</th><th class="num">Size</th><th class="num">Quantity</th><th>Fits the machines</th><th>Machines that run the size</th><th>Status</th><th></th></tr></thead><tbody>
  % for x in items:
  % own = me.can_family(x['family'])
  <tr><td><strong>{{x['code']}}</strong></td><td class="small">{{x['description'] or ''}}</td><td>{{family_label(x['family'])}}</td><td class="num">{{x['nominal_size']}}</td><td class="num">{{x['quantity']}}</td>
    <td class="small">{{', '.join(x['machine_codes']) or 'All of the family'}}</td>
    <td class="small">{{', '.join(x['runs_size']) or '—'}}</td>
    <td>{{!'<span class="status positive">Active</span>' if x['active'] else '<span class="status">Inactive</span>'}}</td>
    <td class="actions-cell nowrap">
      % if own:
      <a class="btn sm" href="/devices?edit={{x['id']}}{{('&family=' + family) if family else ''}}">{{!icon('sliders')}} Edit</a>
      <form class="inline" method="post" action="/devices" data-confirm="Delete this device?" data-confirm-ok="Delete" data-danger><input type="hidden" name="action" value="delete"><input type="hidden" name="id" value="{{x['id']}}"><input type="hidden" name="family" value="{{x['family']}}"><button class="btn sm transparent negative icon-only" aria-label="Delete" title="Delete">{{!icon('trash')}}</button></form>
      % end
    </td></tr>
  % end
  </tbody></table></div>
  % end
</div>
<style>
.device-machines { display: grid; grid-template-columns: repeat(auto-fill, minmax(12rem, 1fr)); gap: .35rem 1rem; padding: .25rem 0 1rem; }
</style>
<script>
(function () {
  var sel = document.getElementById('v-family');
  if (!sel) return;
  function show() { document.querySelectorAll('.device-machines label').forEach(function (l) { l.style.display = l.dataset.family === sel.value ? '' : 'none'; }); }
  sel.addEventListener('change', show); show();
})();
</script>
