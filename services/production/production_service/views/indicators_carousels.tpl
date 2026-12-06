% rebase('layout', title='Indicator carousels', active='/indicators/carousels', partial=True, ind_tabs=views, ind_view=view)
<div class="page-header"><div class="grow"><h1>Indicator carousels</h1><div class="sub">Panels for the TVs of the shop floor that change slide by themselves and show the numbers as soon as the OEE sheets are filled in.</div></div>
  % if admin:
  <div class="actions"><a class="btn" href="{{admin_path}}">{{!icon('sliders')}} Manage the carousels</a></div>
  % end
</div>
% if carousels:
<div class="carousel-list">
  % for c in carousels:
  <div class="card carousel-card"><div class="card-body">
    <h3 translate="no">{{c['name']}}</h3>
    <div class="small muted">{{('1 slide' if c['slides'] == 1 else '%d slides' % c['slides'])}}</div>
    <div class="form-actions"><a class="btn emphasized" href="{{c['path']}}" data-no-partial>{{!icon('tv')}} Open the carousel</a></div>
  </div></div>
  % end
</div>
<div class="small muted">Open the carousel on the TV and save the page as a favorite in its browser: it turns on full screen with the Full screen button and keeps the slides running.</div>
% else:
<div class="card"><div class="empty">{{!icon('tv')}}<div>No carousel yet. The administrator creates them on Administration › Indicator carousels.</div></div></div>
% end
