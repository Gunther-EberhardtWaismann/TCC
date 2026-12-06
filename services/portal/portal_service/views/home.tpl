% rebase('layout', title='Home')
<div class="page-header"><div class="grow"><h1>Welcome to {{config.APP_NAME}}</h1><div class="sub">Kanban sizing, card sequencing and shop-floor scheduling.</div></div></div>
<div class="tiles">
  % tiles = [('Materials', '/materials', 'box', stats['materials']), ('Machines', '/machines', 'cpu', stats['machines']), ('Loops', '/loops', 'repeat', stats['loops']), ('Parameters', '/parameters', 'sliders', stats['parameters']),
  %          ('Warehouse stock', '/stock', 'database', stats['stock']), ('Requirements', '/requirements', 'list', stats['requirements']), ('Bill of materials', '/bom', 'layers', stats['bom']), ('Work centers', '/work-centers', 'tool', stats['work_centers'])]
  % for label, url, icon_name, count in tiles:
  <a class="tile" href="{{url}}">{{!icon(icon_name, 'tile-icon')}}<span class="tile-title">{{label}}</span><span class="tile-count">{{fmt_number(count)}}</span></a>
  % end
  <a class="tile" href="/calculations">{{!icon('calculator', 'tile-icon')}}<span class="tile-title">Calculations</span><span class="muted small">Size the kanban cards of a loop</span></a>
  <a class="tile" href="/sequencing">{{!icon('bars', 'tile-icon')}}<span class="tile-title">Sequencing</span><span class="muted small">Order the card ramp by need date</span></a>
  <a class="tile" href="/schedule">{{!icon('clipboard', 'tile-icon')}}<span class="tile-title">Schedule</span><span class="muted small">Shop-floor view by MRP controller</span></a>
  <a class="tile" href="/timeline">{{!icon('grid', 'tile-icon')}}<span class="tile-title">Timeline</span><span class="muted small">Demand matrix with stock balance</span></a>
</div>
