% rebase('layout', title='Families of the requirements indicator', active='/admin')
<div class="page-header"><div class="grow"><h1>Families of the requirements indicator</h1><div class="sub">Each family is a page of Indicators · Requirements: the columns of a page, the materials of a family of the descriptions, the AAP whose materials are listed and the security groups of the directory service that see it.</div></div>
  <div class="actions"><a class="btn" href="/indicators/requirements">{{!icon('list')}} Open the indicator</a></div></div>
% include('partials/admin_tabs')
<div class="card"><div class="table-wrap"><table class="data">
  <thead><tr><th>Family</th><th>Columns</th><th>Materials</th><th>AAP</th><th>Groups (AD)</th><th class="num">Order</th><th>Status</th></tr></thead><tbody>
  % for f in families:
  <tr><td><a href="/admin/needs-families/{{f['id']}}"><strong>{{i18n.t(f['name'])}}</strong></a>{{!' <span class="status info">Built-in</span>' if f['builtin'] else ''}}<div class="small muted mono">?page={{f['page_key']}}</div></td>
    <td class="small">{{i18n.t(dict(layouts).get(f['layout'], f['layout']))}}</td>
    <td class="small">{{i18n.t(dict(material_families).get(f['material_family'], f['material_family']))}}{{(' · ' + i18n.t('Disc ' + f['disc_series'])) if f['disc_series'] else ''}}</td>
    <td class="small">
      % if f['supply_area']:
      <span class="aap">{{f['supply_area']}}</span> <span class="muted">{{counts.get(f['id'], 0)}} <span>materials</span></span>
      <div class="muted">{{i18n.t(dict(scopes).get(f['area_scope'], ''))}}</div>
      % else:
      <span class="muted">Every material of the family</span>
      % end
    </td>
    <td class="small">
      % for gid in sorted(f['groups']):
      <span class="status neutral">{{group_names.get(gid, gid)}}</span>
      % end
      % if not f['groups']:
      <span class="muted">Everybody</span>
      % end
    </td>
    <td class="num">{{f['sort_order']}}</td>
    <td>{{!'<span class="status positive">Active</span>' if f['active'] else '<span class="status neutral">Inactive</span>'}}</td></tr>
  % end
  </tbody></table></div></div>

<form method="post" action="/admin/needs-families" class="card"><div class="card-header"><strong>New family</strong></div><div class="card-body">
  % include('partials/needs_family_fields', f=None)
  <div class="form-actions"><button class="btn emphasized" type="submit">{{!icon('plus')}} Create family</button></div>
</div></form>
