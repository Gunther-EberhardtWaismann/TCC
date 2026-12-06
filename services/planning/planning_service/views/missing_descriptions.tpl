% rebase('layout', title='Materials without description', active='/bom')
% base = query_string(material=filters['material'])
% base = (base[1:] + '&') if base else ''
<div class="page-header"><div class="grow"><div class="breadcrumbs"><a href="/bom">Bill of materials</a> › Without description</div>
  <h1>Materials without description</h1><div class="sub">Materials of the BoM, stock, requirements and registered materials that have no text in the registered materials, the requirements or the loaded MAKT.</div></div>
  <div class="actions">
    <a class="btn" href="/materials/missing-descriptions?{{base}}format=xlsx">{{!icon('download')}} Export Excel</a>
    <a class="btn emphasized" href="/imports#card-sap_makt">{{!icon('upload')}} Load MAKT</a>
  </div></div>
<div class="kpis">
  <div class="kpi {{'critical' if total else 'positive'}}"><div class="label">Without description</div><div class="value">{{fmt_number(total)}}</div></div>
  <div class="kpi"><div class="label">Last MAKT load</div><div class="value" style="font-size:1.1rem">{{mara_log['imported_at'] if mara_log else 'never'}}</div><div class="hint">{{(fmt_number(mara_log['rows']) + ' rows · ' + mara_log['file_name']) if mara_log else 'Load MAKT to fill the texts'}}</div></div>
</div>
<form method="get" class="card"><div class="filterbar">
  <div class="field" style="min-width:22rem;flex:1"><label for="material">Filter by material</label><textarea id="material" name="material" rows="2" style="min-height:3.2rem" placeholder="One or more codes (or the start of a code), separated by space, comma or new line">{{filters['material']}}</textarea></div>
  <button class="btn emphasized" type="submit">{{!icon('search')}} Filter</button><a class="btn transparent" href="/materials/missing-descriptions">Reset</a>
</div></form>
<div class="card"><div class="table-wrap"><table class="data"><thead><tr><th>Material</th><th>Used as</th><th>Routing text (hint)</th></tr></thead><tbody>
% for r in rows:
  <tr><td class="mono"><a href="/material/{{url_quote(r['material'])}}"><strong>{{r['material']}}</strong></a></td><td class="small">{{r['used_as']}}</td><td class="small">{{r['routing_text'] or '—'}}</td></tr>
% end
% if not rows:
  <tr><td colspan="3"><div class="empty" style="padding:1.5rem">{{'All materials have a description.' if not total else 'No material matches the filter.'}}</div></td></tr>
% end
</tbody></table></div>
% include('partials/pagination', page=page, pages=pages, total=total, base=base, label=('material' if total == 1 else 'materials'))
</div>
