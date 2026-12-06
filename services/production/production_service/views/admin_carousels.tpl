% rebase('layout', title='Indicator carousels', active='/admin')
<div class="page-header"><div class="grow"><h1>Indicator carousels</h1><div class="sub">Each carousel is a sequence of indicator slides for a TV of the shop floor. The slides change by themselves and the numbers are read again as soon as the OEE sheets are filled in.</div></div>
  <div class="actions"><a class="btn" href="/indicators/carousels">{{!icon('tv')}} See the carousels</a><a class="btn" href="/admin/parameters/tv">{{!icon('sliders')}} Times and sizes</a></div></div>
% include('partials/admin_tabs')
<form method="post" action="{{path}}" class="card"><div class="card-body">
  <div class="form-grid" style="align-items:flex-end">
    <div class="field"><label for="c-name">Name of the new carousel</label><input type="text" id="c-name" name="name" required maxlength="80" placeholder="{{i18n.t('e.g. TV of the machining')}}"></div>
    <div class="field"><button class="btn emphasized" type="submit">{{!icon('plus')}} Create carousel</button></div>
  </div></div></form>
<div class="card"><div class="table-wrap"><table class="data">
  <thead><tr><th>Name</th><th class="num">Slides</th><th>Time of each slide</th><th>Active</th><th></th></tr></thead><tbody>
  % for c in carousels:
  <tr><td><a href="{{path}}/{{c['id']}}"><strong translate="no">{{c['name']}}</strong></a></td>
    <td class="num">{{c['slides']}}</td>
    % if c['slide_seconds']:
    <td>{{c['slide_seconds']}} s</td>
    % else:
    <td><span>Standard</span> ({{standard_seconds}} s)</td>
    % end
    % if c['active']:
    <td><span class="status positive">Yes</span></td>
    % else:
    <td><span class="status neutral">No</span></td>
    % end
    <td class="nowrap"><a class="btn sm" href="{{path}}/{{c['id']}}">{{!icon('edit')}} Edit</a> <a class="btn sm" href="/indicators/carousel/{{c['id']}}" data-no-partial target="_blank" rel="noopener">{{!icon('tv')}} Open</a></td></tr>
  % end
  % if not carousels:
  <tr><td colspan="5" class="muted">No carousel yet: give it a name above and add its slides.</td></tr>
  % end
</tbody></table></div></div>
<div class="card"><div class="card-header"><h3>Indicators of the slides</h3></div><div class="card-body"><dl class="kind-list">
  % for key, name, text in kinds:
  <div><dt>{{name}}</dt><dd>{{text}}</dd></div>
  % end
</dl></div></div>
