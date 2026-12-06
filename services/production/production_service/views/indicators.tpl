% rebase('layout', title='Indicators', active='/indicators' if view == 'production' else '/indicators/' + view, partial=True, ind_tabs=views, ind_view=view)
% base = '/indicators' + ('' if view == 'production' else '/' + view)
% def checklist(name, values, selected):
<select name="{{name}}" id="f-{{name}}" multiple onchange="relowisaSubmit(this.form)">
  % for v in values:
  <option value="{{v}}" {{'selected' if v in selected else ''}}>{{v}}</option>
  % end
</select>
% end
<div class="page-header"><div class="grow"><h1>Indicators · {{i18n.t(dict(views)[view])}}</h1></div>
  <div class="actions">
    % if view in ('production', 'assembly'):
    <a class="btn" href="{{tv_link}}" data-no-partial>{{!icon('tv')}} TV panel</a>
    % end
    <a class="btn" href="/imports">{{!icon('upload')}} Imports</a></div></div>
% if has_data and view != 'setup' and (oee_dials or view != 'monthly'):
% include('partials/ind_gauges')
% end
<form method="get" action="{{base}}" id="ind-form" class="ind-layout">
<div class="ind-side">
<div class="card ind-filters">
  % if view == 'monthly':
  <div class="field"><label for="f-month">Month</label>
    <select name="month" id="f-month" multiple onchange="relowisaSubmit(this.form)">
      % for m in months:
      <option value="{{m}}" {{'selected' if m in sel_months else ''}}>{{i18n.month_name(int(m[5:]))}} {{m[:4]}}</option>
      % end
    </select><div class="small muted">Choose more months to compare them.</div></div>
  % else:
  <div class="field"><label for="month">Month</label><select id="month" name="month" onchange="this.form.elements.from && (this.form.elements.from.value='');this.form.elements.to && (this.form.elements.to.value='');relowisaSubmit(this.form)">
    % for m in (months or [month]):
    <option value="{{m}}" {{'selected' if m == month else ''}}>{{i18n.month_name(int(m[5:]))}} {{m[:4]}}</option>
    % end
  </select></div>
  % end
  % if view in ('production', 'assembly'):
  <div class="field"><label for="f-day">Day</label>
    <select name="day" id="f-day" multiple onchange="relowisaSubmit(this.form)">
      % for d in data_days:
      <option value="{{d}}" {{'selected' if d in sel_days else ''}}>{{d}}</option>
      % end
    </select></div>
  % end
  % if view != 'setup':
  <div class="field"><label for="f-pdcl">Product line</label>
  % checklist('pdcl', choices['pdcl'], sel_pdcl)
  </div>
  <div class="field"><label for="f-process">Process</label>
  % checklist('process', choices['process'], sel_process)
  </div>
  <div class="field"><label for="f-mae">Machine (MAE)</label>
  % checklist('mae', choices['mae'], sel_mae)
  </div>
  % else:
  <div class="field"><label for="f-mae">Machine (MAE)</label>
  % checklist('mae', choices['mae'], sel_mae)
  </div>
  % end
  <a class="btn" href="{{base + '?month=' + month}}">Clear filters</a>
</div>
</div>
<div class="ind-main">
% if not has_data:
<div class="card"><div class="empty">{{!icon('bars')}}<div>No production data for this selection. Fill in the <a href="/oee">OEE sheets</a> or load the history on <a href="/imports">Imports</a>.</div></div></div>
% else:
% if view in ('production', 'assembly'):
% include('partials/ind_production')
% elif view == 'monthly':
% include('partials/ind_monthly')
% else:
% include('partials/ind_setup')
<div class="card"><div class="card-body" style="display:flex;gap:1rem;align-items:flex-end;flex-wrap:wrap">
  <div class="field"><label for="from">From</label><input type="date" id="from" name="from" value="{{day_from}}" onchange="relowisaSubmit(this.form)"></div>
  <div class="field"><label for="to">To</label><input type="date" id="to" name="to" value="{{day_to}}" onchange="relowisaSubmit(this.form)"></div>
</div></div>
% end
% if view != 'setup':
<div class="ind-row" style="grid-template-columns:minmax(0,1fr) 18rem">
  <div class="ind-main" style="min-width:0">
  % include('partials/ind_hours')
  </div>
  <div class="ind-main" style="min-width:0">
    % include('partials/ind_part_numbers')
  </div>
</div>
% end
% end
</div>
</form>
