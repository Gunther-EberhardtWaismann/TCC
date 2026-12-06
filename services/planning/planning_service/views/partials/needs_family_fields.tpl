% f = f or {}
% builtin = bool(f.get('builtin'))
<div class="form-grid">
  <div class="field"><label for="nf-name">Name</label><input type="text" id="nf-name" name="name" value="{{f.get('name', '')}}" required maxlength="80" placeholder="e.g. Discs A20">
    <div class="small muted">Name of the tab on Indicators · Requirements.</div></div>
  <div class="field"><label for="nf-layout">Columns of the page</label>
    <select id="nf-layout" name="layout" {{'disabled' if builtin else ''}}>
    % for key, label in layouts:
      <option value="{{key}}" {{'selected' if f.get('layout') == key else ''}}>{{i18n.t(label)}}</option>
    % end
    </select>
    <div class="small muted">{{'The columns of a built-in family do not change.' if builtin else 'The family uses the columns (stock positions, chain OSU1 to OSU4, control point) of this page.'}}</div></div>
  <div class="field"><label for="nf-family">Family of the materials</label>
    <select id="nf-family" name="material_family">
    % for code, label in material_families:
      <option value="{{code}}" {{'selected' if f.get('material_family') == code else ''}}>{{i18n.t(label)}} ({{code}})</option>
    % end
    </select>
    <div class="small muted">The materials whose description starts with this word. The columns of the valves always take the valves.</div></div>
  <div class="field"><label for="nf-series">Disc series</label>
    <select id="nf-series" name="disc_series">
    % for s in series:
      <option value="{{s}}" {{'selected' if (f.get('disc_series') or '') == s else ''}}>{{('Disc ' + s) if s else 'Any series'}}</option>
    % end
    </select>
    <div class="small muted">Only for the discs.</div></div>
  <div class="field"><label for="nf-area">AAP (supply area)</label>
    <input type="text" id="nf-area" name="supply_area" value="{{f.get('supply_area', '')}}" maxlength="40" list="nf-areas" placeholder="e.g. PSA_G3B">
    <datalist id="nf-areas">
    % for code, name, n in areas:
      <option value="{{code}}">{{name}} · {{n}}</option>
    % end
    </datalist>
    <div class="small muted">Only the materials with a control cycle (PKHD) in this AAP are listed. Empty: every material of the family.</div></div>
  <div class="field"><label for="nf-scope">Material that must be in the AAP</label>
    <select id="nf-scope" name="area_scope">
    % for key, label in scopes:
      <option value="{{key}}" {{'selected' if (f.get('area_scope') or 'row') == key else ''}}>{{i18n.t(label)}}</option>
    % end
    </select></div>
  <div class="field"><label for="nf-order">Order of the tab</label><input type="number" id="nf-order" name="sort_order" value="{{f.get('sort_order', '')}}" min="0" step="1" placeholder="After the others"></div>
</div>
<div class="check-row"><label><input type="checkbox" name="active" value="1" {{'checked' if f.get('active', 1) else ''}}> Active (shown on the indicator)</label></div>
<fieldset class="admin-fieldset"><legend>Security groups of the directory service that see the family</legend>
  <div class="small muted">None ticked: everybody who opens the indicator sees the family. Super administrators see every family.</div>
  <div class="check-grid">
  % for g in groups:
    <label><input type="checkbox" name="group" value="{{g['id']}}" {{'checked' if g['id'] in f.get('groups', ()) else ''}}> {{g['name']}}</label>
  % end
  % if not groups:
    <span class="muted small">No group yet: create them on <a href="/admin/groups">Groups</a>.</span>
  % end
  </div></fieldset>
