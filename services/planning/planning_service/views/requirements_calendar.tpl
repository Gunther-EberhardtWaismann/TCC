% rebase('layout', title='Requirements calendar')
% qs = query_string(mrp_controller=controller, storage_location=locations, mrp_element=elements)
% qs = (qs[1:] + '&') if qs else ''
<div class="page-header"><div class="grow"><h1>Requirements calendar</h1><div class="sub">Daily demand of an MRP controller with the running stock balance.</div></div></div>
<form method="get" class="card"><div class="filterbar">
  <div class="field"><label for="mrp">MRP controller</label><input type="text" id="mrp" name="mrp_controller" value="{{controller}}" list="mrp-list" placeholder="e.g. L09" style="text-transform:uppercase" required>
    <datalist id="mrp-list">{{!''.join('<option value="%s">' % c for c in controllers)}}</datalist></div>
  % include('partials/multiselect', name='storage_location', label='Storage location', options=[(v, v) for v in options['storage_locations']], selected=locations, empty='All')
  % include('partials/multiselect', name='mrp_element', label='MRP element', options=[(v, v) for v in options['mrp_elements']], selected=elements, empty='All')
  % include('partials/period_nav', year=year, month=month, qs=qs)
  <button class="btn emphasized" type="submit">{{!icon('search')}} Show</button>
</div></form>
% if not controller:
<div class="card"><div class="empty">{{!icon('calendar')}}<div>Enter an MRP controller to see its calendar.</div></div></div>
% else:
<div class="legend"><span><span class="dot" style="background:var(--positive)"></span>Covered by stock</span><span><span class="dot" style="background:var(--negative)"></span>Stock runs short</span><span class="muted">Each entry: material · demand · balance after</span></div>
<h2 style="margin-bottom:.5rem">{{config.MONTH_NAMES[month - 1]}} {{year}}</h2>
<div class="calendar" role="grid">
  % for dow in ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat']:
  <div class="dow">{{dow}}</div>
  % end
  % for week in weeks:
    % for day in week:
      % if not day:
      <div class="day blank"></div>
      % else:
        % iso = '%04d-%02d-%02d' % (year, month, day)
        <div class="day"><div class="num">{{day}}</div>
          % for material, demand, before, after, text, customers in by_day.get(iso, []):
          <div class="req {{'short' if after < 0 else ''}}" title="{{text}} · {{customers}} · stock before {{int(before)}}"><span class="m">{{material}}</span>{{!disc_badge(material, True)}}<br>−{{fmt_number(demand)}} → <strong>{{fmt_number(after)}}</strong></div>
          % end
        </div>
      % end
    % end
  % end
</div>
% end
