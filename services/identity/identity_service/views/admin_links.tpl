% rebase('layout', title='Plant links', active='/admin')
<div class="page-header"><div class="grow"><h1>Plant links</h1><div class="sub">Put materials, machines, loops and areas in a plant, one by one or everything the filter finds.</div></div></div>
% include('partials/admin_tabs')
<div class="tabs sub-tabs">
  % for key, item in kinds.items():
  <a class="tab {{'active' if key == kind else ''}}" href="/admin/links?kind={{key}}">{{item[0]}}</a>
  % end
</div>
<form method="get" action="/admin/links" class="card"><div class="card-body form-grid" style="align-items:flex-end">
  <input type="hidden" name="kind" value="{{kind}}">
  <div class="field"><label for="l-q">Search</label><input type="search" id="l-q" name="q" value="{{filters['q']}}" placeholder="Code or description"></div>
  <div class="field"><label for="l-fam">Family</label><select id="l-fam" name="family"><option value="">All</option>
    % for f in families:
    <option value="{{f}}" {{'selected' if filters['family'] == f else ''}}>{{family_label(f)}}</option>
    % end
  </select></div>
  <div class="field"><label for="l-plant">Plant now</label><select id="l-plant" name="plant"><option value="">All</option>
    % for p in plants:
    <option value="{{p['id']}}" {{'selected' if filters['plant'] == str(p['id']) else ''}}>{{p['code']}}</option>
    % end
  </select></div>
  <div class="field"><button class="btn" type="submit">{{!icon('search')}} Filter</button></div>
</div></form>
<form method="post" action="/admin/links" class="card">
  <input type="hidden" name="kind" value="{{kind}}"><input type="hidden" name="back" value="{{back}}">
  <div class="table-toolbar">
    <label for="l-target">Put in the plant</label>
    <select id="l-target" name="plant_id" required>
      % for p in plants:
      <option value="{{p['id']}}">{{p['code']}} {{p['name'] or ''}}</option>
      % end
    </select>
    <button class="btn emphasized" type="submit" name="scope" value="selected">{{!icon('check')}} The ticked rows</button>
    <button class="btn" type="submit" name="scope" value="filtered" data-confirm="Put all {{total}} rows found in this plant?">All {{total}} rows found</button>
    % if kind == 'machines':
    <label><input type="checkbox" name="with_materials" value="1" checked> with their materials</label>
    % end
    <span class="grow"></span><span class="muted small">{{total}} found{{', first %d shown' % limit if total > limit else ''}}</span>
  </div>
  <div class="table-wrap"><table class="data">
    <thead><tr><th><input type="checkbox" aria-label="Select all" onclick="for (const b of this.closest('table').querySelectorAll('tbody input[type=checkbox]')) b.checked = this.checked"></th><th>Code</th><th>Description</th><th>Family</th><th>Plant now</th></tr></thead><tbody>
    % for r in rows:
    <tr><td><input type="checkbox" name="ids" value="{{r['id']}}" aria-label="Select {{r['code']}}"></td><td><strong>{{r['code']}}</strong></td><td>{{r['description'] or ''}}</td>
      <td>{{family_label(r['family'])}}</td><td>{{plant_codes.get(r['plant_id'] or default_plant, '—')}}</td></tr>
    % end
    % if not rows:
    <tr><td colspan="5" class="muted">Nothing found.</td></tr>
    % end
  </tbody></table></div>
</form>
