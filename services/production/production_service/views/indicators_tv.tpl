% rebase('layout', title='TV panel', active='/indicators', partial=True, kiosk=True, scripts='<script src="%s"></script>' % asset('js/tv.js'))
% def checklist(name, values, selected):
<select name="{{name}}" id="tv-{{name}}" multiple onchange="relowisaSubmit(this.form)">
  % for v in values:
  <option value="{{v}}" {{'selected' if v in selected else ''}}>{{v}}</option>
  % end
</select>
% end
<div class="tv" id="tv" data-stamp="{{stamp}}" data-stamp-url="{{stamp_url}}" data-every="{{timing['every']}}" data-renew="{{timing['renew']}}" data-offline="{{timing['offline']}}" data-relogin="{{timing['relogin']}}" data-idle="{{timing['idle']}}">
<header class="tv-head">
  <div class="tv-title">
    <h1><span>TV panel</span> · <span>{{i18n.t(dict(views)[view])}}</span></h1>
    <div class="tv-sub" data-live="sub"><span>{{month_label}}</span>
      % for label, values in (('Product line', sel_pdcl), ('Process', sel_process), ('Machine (MAE)', sel_mae)):
      % if values:
      <span class="tv-chip"><span>{{label}}</span>: <span translate="no">{{', '.join(values)}}</span></span>
      % end
      % end
    </div>
  </div>
  <div class="tv-tools">
    <a class="btn sm" href="{{back_link}}" data-no-partial>{{!icon('back')}} <span>Indicators</span></a>
    <button type="button" class="btn sm" id="tv-filter-btn" aria-expanded="false" aria-controls="tv-filters">{{!icon('filter')}} <span>Filters</span></button>
    <button type="button" class="btn sm" id="tv-theme" title="Change the theme" aria-label="Change the theme">{{!icon('contrast')}}</button>
    <button type="button" class="btn sm" id="tv-full">{{!icon('maximize')}} <span class="tv-full-on">Full screen</span><span class="tv-full-off">Leave full screen</span></button>
  </div>
  <div class="tv-live" id="tv-live" data-state="ok" role="status" aria-live="polite"><i class="tv-dot" aria-hidden="true"></i><span class="tv-ok">Live</span><span class="tv-off">No connection, trying again</span><span class="tv-at" data-live="at"><span>Updated at</span> <strong>{{updated}}</strong></span></div>
  <div class="tv-time"><div class="tv-clock" id="tv-clock" data-zone="{{zone}}">{{clock}}</div><div class="tv-day" data-live="day">{{day_label}}</div></div>
</header>
<form method="get" action="{{tv_path}}" id="tv-filters" class="card tv-filters" hidden>
  <div class="field"><label for="tv-view">Area</label>
    <select id="tv-view" name="view" onchange="relowisaSubmit(this.form)">
      % for key, label in views:
      % if key in ('production', 'assembly'):
      <option value="{{key}}" {{'selected' if key == view else ''}}>{{label}}</option>
      % end
      % end
    </select></div>
  <div class="field"><label for="tv-pdcl">Product line</label>
  % checklist('pdcl', choices['pdcl'], sel_pdcl)
  </div>
  <div class="field"><label for="tv-process">Process</label>
  % checklist('process', choices['process'], sel_process)
  </div>
  <div class="field"><label for="tv-mae">Machine (MAE)</label>
  % checklist('mae', choices['mae'], sel_mae)
  </div>
  <div class="tv-filter-foot"><a class="btn" href="{{clear_link}}">Clear filters</a><span class="small muted">The filter stays in the address of the page: save the page as a favorite in the browser of the TV.</span></div>
</form>
<div class="tv-body" data-live="body">
% if has_data:
% include('partials/ind_gauges')
% include('partials/ind_production')
% else:
<div class="card"><div class="empty">{{!icon('bars')}}<div>No production data for this selection in the month yet. The panel shows the numbers by itself as soon as the OEE sheets are filled in.</div></div></div>
% end
</div>
</div>
