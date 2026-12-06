% if not has_data:
<div class="card slide-empty"><div class="empty">{{!icon('bars')}}<div>No production data for this slide yet. It shows the numbers by itself as soon as the OEE sheets are filled in.</div></div></div>
% elif slide_kind == 'panel':
% include('partials/ind_gauges')
% include('partials/ind_production')
% elif slide_kind == 'production':
% include('partials/ind_production')
% elif slide_kind == 'oee':
<div class="ind-gauges slide-dials">
% include('partials/ind_oee_dials')
</div>
% elif slide_kind == 'pieces':
<div class="ind-gauges slide-dials">
% include('partials/ind_good_pieces')
</div>
% elif slide_kind == 'oee_days':
% for c in oee_days:
<div class="card ind-chart slide-chart"><div class="card-header"><h3><i class="sw s{{c['slot']}}"></i> <span translate="no">{{c['name']}}</span></h3><span class="legend"><span class="lg"><i class="sw s{{c['slot']}}"></i>OEE</span>
  % if c['goal']:
  <span class="lg"><i class="sw-line"></i><span>OEE goal</span> {{pct(c['goal'])}}</span>
  % end
  </span></div>
  <div class="card-body">{{!c['svg']}}</div></div>
% end
% elif slide_kind == 'losses':
<div class="card ind-chart slide-chart"><div class="card-header"><h3>Losses by machine (min)</h3><span class="legend">
  % for name, slot in loss_legend:
  <span class="lg"><i class="sw s{{slot}}"></i>{{name}}</span>
  % end
  </span></div>
  <div class="card-body">{{!losses}}</div></div>
% elif slide_kind == 'hours':
% include('partials/ind_hours')
% elif slide_kind == 'part_numbers':
% include('partials/ind_part_numbers')
% elif slide_kind == 'monthly':
<div class="card ind-chart slide-chart"><div class="card-header"><h3>Production by month</h3><span class="legend"><span class="lg"><i class="sw ch-good"></i>Good pieces</span> <span class="lg"><i class="sw ch-nc"></i>Non-conforming</span></span></div>
  <div class="card-body">{{!combo}}</div></div>
% elif slide_kind == 'setup':
<div class="slide-setup">
% include('partials/ind_setup')
</div>
% end
