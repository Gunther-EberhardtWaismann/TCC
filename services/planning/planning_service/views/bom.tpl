% rebase('layout', title='Bill of materials')
<div class="page-header">
  <div class="grow"><h1>Bill of materials</h1><div class="sub">General material hierarchy built from the SAP routing tables; each link between materials is a link between their processes.</div></div>
  <div class="actions">
    <form method="get" action="/material" class="actions" style="flex-wrap:nowrap"><input type="search" name="code" placeholder="Material code…" aria-label="Material code" style="width:11rem"><button class="btn" type="submit">{{!icon('search')}} Details</button></form>
    <a class="btn" href="/materials/missing-descriptions">{{!icon('alert')}} Without description</a>
    <a class="btn" href="/work-centers">{{!icon('tool')}} Work centers</a>
    <a class="btn emphasized" href="/imports#card-sap_stpo">{{!icon('upload')}} Imports</a>
  </div>
</div>

<div class="card">
  <div class="card-header"><h3>SAP tables</h3>
    % if build:
    <span class="status positive">BoM valid on {{fmt_date(build['as_of'])}}</span>
    <form class="inline" method="post" action="/bom/rebuild" style="display:flex;gap:.4rem;align-items:center">
      <input type="date" name="as_of" value="{{build['as_of']}}" aria-label="Valid on" style="width:auto"><button class="btn sm">{{!icon('repeat')}} Rebuild</button></form>
    % else:
    <span class="status neutral">BoM not built yet</span>
    % end
  </div>
  <div class="table-wrap"><table class="data"><thead><tr><th>SAP table</th><th>Content</th><th>Needed for</th><th>Status</th><th class="num">Rows</th><th>File</th><th>Loaded</th></tr></thead><tbody>
  % for t in sap_tables:
    % row = log.get(t)
    <tr><td class="mono"><strong>{{t}}</strong></td><td>{{labels[t]}}</td><td>{{'BoM' if t in required else ('BoM of materials without routing' if t == 'MAST' else ('Descriptions of materials' if t == 'MAKT' else ('Supply areas (AAP)' if t in ('T001L', 'PVBE') else 'Details (work centers, operations)')))}}</td>
      <td>{{!'<span class="status positive">Loaded</span>' if row else ('<span class="status critical">Missing</span>' if t in required else '<span class="status neutral">Not loaded</span>')}}</td>
      <td class="num">{{fmt_number(row['rows']) if row else '—'}}</td><td class="small">{{row['file_name'] if row else ''}}</td><td class="small nowrap">{{row['imported_at'] if row else ''}}</td></tr>
  % end
  </tbody></table></div>
  % if build:
  <div class="card-body small muted">Built {{build['built_at']}} · {{fmt_number(build['links'])}} component lines · {{fmt_number(build['operations'])}} operations · {{fmt_number(build['materials'])}} routed materials. SAP keeps every change as a new version; only the versions valid on the chosen date are used.</div>
  % end
  % if mast:
  <div class="card-body small muted">MAST: {{fmt_number(mast['materials'])}} materials without routing have their BoM through the MAST ({{fmt_number(mast['links'])}} component lines).</div>
  %   if mast['without_items']:
  <div class="card-body small muted">{{fmt_number(mast['without_items'])}} materials of the MAST still have no item: the STPO loaded does not have their BoM numbers, load the complete STPO.</div>
  %   end
  % end
</div>

% if not ready:
<div class="card"><div class="empty">{{!icon('layers')}}<div>Load the SAP tables to build the bill of materials.</div>
  <p class="muted small">Tables: MAPL, PLKO, PLAS, PLMZ and STPO. CRHD and PLPO add work centers and operations.</p>
  <p><a class="btn emphasized" href="/imports#card-sap_stpo">Go to Imports</a></p></div></div>
% else:
<div class="kpis">
  <div class="kpi info"><div class="label">Parent materials</div><div class="value">{{fmt_number(summary['parents'])}}</div></div>
  <div class="kpi info"><div class="label">Components</div><div class="value">{{fmt_number(summary['components'])}}</div></div>
  <div class="kpi info"><div class="label">Relations</div><div class="value">{{fmt_number(summary['relations'])}}</div></div>
  <div class="kpi"><div class="label">Work centers</div><div class="value">{{summary['work_centers']}}</div></div>
  <div class="kpi positive"><div class="label">Nominal size known</div><div class="value">{{fmt_number(nominal_summary['with_size'])}}</div><div class="hint">of {{fmt_number(nominal_summary['routed'])}} routed materials · {{', '.join('%s: %s' % (s, n) for s, n in nominal_summary['per_size'])}}</div></div>
</div>
<div style="margin-bottom:1rem" class="segmented">
  % for key, label in [('tree', 'Hierarchy'), ('relations', 'Relations')]:
  <a href="?view={{key}}&amp;direction={{direction}}&amp;material={{url_quote(filters['material'])}}&amp;disc={{filters['disc']}}" class="{{'active' if view == key else ''}}" {{!'aria-current="page"' if view == key else ''}}>{{label}}</a>
  % end
</div>
<form method="get" class="card"><input type="hidden" name="view" value="{{view}}"><div class="filterbar">
  <div class="field" style="min-width:22rem;flex:1"><label for="material">Materials</label><textarea id="material" name="material" rows="2" style="min-height:3.2rem" placeholder="One or more material codes or words, separated by space, comma or new line">{{filters['material']}}</textarea></div>
  <div class="field"><label for="disc">Disc series</label><select id="disc" name="disc"><option value="">All materials</option><option value="5X" {{'selected' if filters['disc'] == '5X' else ''}}>Disc 5X</option><option value="3X" {{'selected' if filters['disc'] == '3X' else ''}}>Disc 3X</option><option value="any" {{'selected' if filters['disc'] == 'any' else ''}}>Any disc series</option></select></div>
  % if view == 'tree':
  <div class="field"><label for="direction">Order</label><select id="direction" name="direction"><option value="down" {{'selected' if direction == 'down' else ''}}>Descending (parent → components)</option><option value="up" {{'selected' if direction == 'up' else ''}}>Ascending (component → where used)</option></select></div>
  % end
  <button class="btn emphasized" type="submit">{{!icon('search')}} Search</button><a class="btn transparent" href="?view={{view}}">Reset</a>
</div></form>

% def proc(code):
%   p = processes.get(code)
%   if not p:
%     return '<span class="muted">no routing</span>'
%   end
%   alt = ' <span class="muted small">+%d alt.</span>' % (p['alternatives'] - 1) if p['alternatives'] > 1 else ''
%   wcs = ' '.join('<a href="/work-centers/%s" class="status neutral">%s</a>' % (url_quote(w), w) for w in p['work_centers'][:6]) or '<span class="muted">no operations</span>'
%   return '<span class="mono small">%s/%s</span>%s <span class="muted small">%d ops</span><div class="small">%s%s</div>' % (p['group_no'], p['group_counter'], alt, p['operations'], wcs, ' …' if len(p['work_centers']) > 6 else '')
% end

% if not searched:
<div class="card"><div class="empty">{{!icon('search')}}<div>Search for one or more materials (code or words of the description) to see their bill of materials.</div>
  <p class="muted small">The page does not read the whole bill of materials when it opens: only the materials you search are read, so it opens fast.</p></div></div>
% else:
% if disc_summary:
<div class="strip info">{{!icon('info')}}<div>{{', '.join('%s: %s' % (i18n.translate('Disc ' + s), fmt_number(n)) for s, n in disc_summary['per_series'])}} · {{i18n.translate('%s taken from the BoM' % fmt_number(disc_summary['inherited']))}}</div></div>
% end
% if not_found:
<div class="strip warning">{{!icon('alert')}}<div>Not found in the BoM: <span class="mono">{{', '.join(not_found)}}</span></div></div>
% end
% if view == 'tree':
  % if not trees:
  <div class="card"><div class="empty">{{!icon('layers')}}<div>No materials match the search.</div></div></div>
  % end
  % for t in trees:
  <div class="card">
    <div class="card-header"><h3><a class="mono" href="/material/{{url_quote(t['root'])}}">{{t['root']}}</a> <span class="muted" style="font-weight:400">{{descriptions.get(t['root'], '')}}</span>{{!disc_badge(t['root'])}}</h3>
      <span class="status info">{{len(t['paths'])}} {{'path' if len(t['paths']) == 1 else 'paths'}}</span></div>
    <div class="card-body" style="padding-bottom:0">
      % for p in t['paths'][:8]:
      <div class="mono small" style="margin-bottom:.35rem">{{' → '.join(p)}}</div>
      % end
      % if len(t['paths']) > 8:
      <div class="small muted">+ {{len(t['paths']) - 8}} more paths</div>
      % end
    </div>
    <div class="table-wrap"><table class="data"><thead><tr><th>Material</th><th>Description</th><th>Nominal size · AAP</th><th class="num">Qty per parent</th><th>Process of the material</th><th>Link between processes</th></tr></thead><tbody>
    % for row in t['rows']:
      % e = row['edge']
      <tr><td class="mono nowrap" style="padding-left:{{0.75 + row['depth'] * 1.5}}rem">{{!'<span class="muted">↳</span> ' if row['depth'] else ''}}<a href="/material/{{url_quote(row['code'])}}"><strong>{{row['code']}}</strong></a></td>
        <td class="small">{{descriptions.get(row['code'], '')}}{{!disc_badge(row['code'])}}</td>
        % ns = nominal_sizes.get(row['code'])
        <td>{{!(('<strong>%s</strong>' % ns['size']) + (' <span class="muted small" title="Taken from the material above in the hierarchy (%s)">↑ %s</span>' % (ns['from'], ns['from']) if ns['source'] == 'inherited' else (' <span class="muted small">VNO</span>' if ns['source'] == 'vno' else ''))) if ns else '<span class="muted">—</span>'}}{{!aap_badge(row['code'])}}</td>
        <td class="num">{{(fmt_number(e['quantity'], 3) + ' ' + (e['unit'] or '')).strip() if e else '—'}}</td>
        <td>{{!proc(row['code'])}}</td>
        <td class="small">
        % if e:
          % pp = processes.get(e['parent_material']); cp = processes.get(e['component'])
          Process <span class="mono">{{pp['group_no'] if pp else e['parent_material']}}</span> ({{e['parent_material']}}) uses the output of process <span class="mono">{{cp['group_no'] if cp else '—'}}</span> ({{e['component']}})
          % if e['operation_no']:
          <span>at operation</span> <span class="mono">{{e['operation_no']}}</span>
          % end
          {{!md04_badge(e)}}
        % else:
          <span class="muted">start of the hierarchy</span>
        % end
        </td></tr>
    % end
    </tbody></table></div>
    % if t['truncated']:
    <div class="card-body small muted">The hierarchy is long; only the first {{len(t['rows'])}} lines are shown.</div>
    % end
  </div>
  % end
% else:
  <div class="card"><div class="table-wrap"><table class="data"><thead><tr><th>Parent material</th><th>Description</th><th>Component</th><th>Description</th><th class="num">Quantity</th><th>Unit</th><th>Operation</th><th>Work center</th></tr></thead><tbody>
  % for r in relation_rows:
    <tr><td class="mono"><a href="/material/{{url_quote(r['parent_material'])}}"><strong>{{r['parent_material']}}</strong></a></td><td class="small">{{descriptions.get(r['parent_material'], '')}}{{!disc_badge(r['parent_material'])}}</td>
      <td class="mono"><a href="/material/{{url_quote(r['component'])}}">{{r['component']}}</a></td><td class="small">{{descriptions.get(r['component'], '')}}{{!disc_badge(r['component'])}}</td>
      <td class="num">{{fmt_number(r['quantity'], 3)}}</td><td>{{r['unit']}}</td><td>{{!md04_badge(r)}}{{'' if r.get('source') == 'md04' else (r['operation_no'] or '—')}}</td>
      <td>{{!('<a href="/work-centers/%s">%s</a>' % (url_quote(r['work_center']), r['work_center'])) if r['work_center'] else '—'}}</td></tr>
  % end
  % if not relation_rows:
    <tr><td colspan="8"><div class="empty" style="padding:1.5rem">No relations found.</div></td></tr>
  % end
  </tbody></table></div></div>
% end
% base = query_string(view=view, material=filters['material'], direction=direction, disc=filters['disc'])
% base = (base[1:] + '&') if base else ''
% include('partials/pagination', page=page, pages=pages, total=total_items, base=base, label=(('root material' if total_items == 1 else 'root materials') if view == 'tree' else ('relation' if total_items == 1 else 'relations')))
% end
% end

