% rebase('layout', title=('Edit parameters' if edit_mode else 'New parameters'), active='/parameters')
% import json
% p = parameter
% blank = {"oee": "—", "p1": "—", "p2": "—", "p3": "—", "pt": "—", "note": t("Select a machine to see its OEE and maximum pull.")}
% shown = displays.get(p.get('machine_id')) or blank
% payload = dict({str(k): v for k, v in displays.items()}, blank=blank)
<div class="page-header"><div class="grow"><div class="breadcrumbs"><a href="/parameters">Parameters</a> › {{'Edit' if edit_mode else 'New'}}</div><h1>{{'Edit parameters' if edit_mode else 'New parameters'}}</h1></div>
  % if edit_mode:
  <div class="actions"><a class="btn" href="/pot-calendar/{{p['machine_id']}}/{{p['loop_num']}}/{{p['evaluation_month']}}">{{!icon('calendar')}} Production calendar</a></div>
  % end
</div>
% include('partials/messages', error=error)
<form method="post" class="card"><div class="card-body">
  <div class="form-section" style="margin-top:0">Scope</div>
  <div class="form-grid">
    <div class="field"><label for="machine_id">Machine *</label>
      <select data-search id="machine_id" name="machine_id" required {{'data-autoloop' if not edit_mode else ''}}>
        <option value="">— select —</option>
        % for m in machines:
        <option value="{{m['id']}}" data-loop="{{m['loop_num']}}" {{'selected' if p.get('machine_id') == m['id'] else ''}}>{{m['code']}}</option>
        % end
      </select></div>
    <div class="field"><label for="loop_num">Loop *</label><input type="number" min="1" id="loop_num" name="loop_num" value="{{p.get('loop_num', 1)}}" required></div>
    <div class="field"><label for="evaluation_month">Month *</label>
      <select id="evaluation_month" name="evaluation_month" required>
        % for i in range(1, 13):
        <option value="{{'%02d' % i}}" {{'selected' if p.get('evaluation_month') == '%02d' % i else ''}}>{{'%02d' % i}} · {{config.MONTH_NAMES[i - 1]}}</option>
        % end
      </select></div>
  </div>
  <div class="form-section">Capacity</div>
  <div class="form-grid">
    % if not edit_mode:
    <div class="field"><label for="pot_days">Working days</label><input type="number" min="0" id="pot_days" name="pot_days" value="{{p.get('pot_days', 20)}}"><span class="hint">Replaced by the production calendar once it is saved.</span></div>
    <div class="field"><label for="pot_total">POT total (min)</label><input type="number" step="any" min="0" id="pot_total" name="pot_total" value="{{p.get('pot_total', 0)}}"><span class="hint">0 = working days × nominal capacity.</span></div>
    % end
    <div class="field"><label for="planned_stops">Planned stops (days)</label><input type="number" min="0" max="31" id="planned_stops" name="planned_stops" value="{{p.get('planned_stops', 0)}}"></div>
    <div class="field"><label for="setup_duration">Set-up (min)</label><input type="number" step="any" min="0" id="setup_duration" name="setup_duration" value="{{p.get('setup_duration', 0)}}"></div>
    <div class="field"><label for="demand_fluctuation">Demand fluctuation (%)</label><input type="number" step="any" min="0" id="demand_fluctuation" name="demand_fluctuation" value="{{p.get('demand_fluctuation', 0)}}"></div>
  </div>
  <div class="form-section">OEE data · last 3 months</div>
  <p class="muted small" id="oee-note" style="margin:0 0 .75rem">{{shown['note']}}</p>
  <div class="form-grid">
    <div class="field"><span class="lbl">OEE (%)</span><output class="display" id="d-oee" data-key="oee">{{shown['oee']}}</output></div>
    <div class="field"><span class="lbl">Maximum pull 1st shift</span><output class="display" id="d-p1" data-key="p1">{{shown['p1']}}</output></div>
    <div class="field"><span class="lbl">Maximum pull 2nd shift</span><output class="display" id="d-p2" data-key="p2">{{shown['p2']}}</output></div>
    <div class="field"><span class="lbl">Maximum pull 3rd shift</span><output class="display" id="d-p3" data-key="p3">{{shown['p3']}}</output></div>
    <div class="field"><span class="lbl">Maximum pull total</span><output class="display" id="d-pt" data-key="pt">{{shown['pt']}}</output>
      <span class="hint">The shifts: the most good pieces the machine made in one shift. The total: the most it made in one whole day.</span></div>
  </div>
  <div class="form-section">Replenishment time</div>
  <div class="form-grid">
    % for key, label, hint in [('rt1', 'RT1', 'Time from withdrawing the finished material until the empty kanban card reaches the production rail (the picker assembles the pieces of one card).'), ('rt2', 'RT2', 'Time influenced by the number of kanban cards already on the production rail until this card is produced.'), ('rt3', 'RT3', 'Time needed to prepare and supply the production line.'), ('rt4', 'RT4', 'Time between the last piece of one lot and the first piece of a lot of another nominal size - treated as the set-up time.'), ('rt5', 'RT5', 'Time to produce one complete kanban card: lot size × weighted TC of the loop + heat-treatment processing time.'), ('rt6', 'RT6', 'Time to deliver a manufactured kanban to the supermarket.')]:
    <div class="field"><label for="{{key}}">{{label}} (min)</label><input type="number" step="any" min="0" id="{{key}}" name="{{key}}" value="{{p.get(key, 0)}}"><span class="hint">{{hint}}</span></div>
    % end
  </div>
  <div class="form-actions"><button class="btn emphasized" type="submit">{{!icon('check')}} Save</button><a class="btn" href="/parameters">Cancel</a></div>
</div></form>
<script type="application/json" id="oee-displays">{{!json.dumps(payload).replace('<', '\\u003c')}}</script>
<script>
  (function () {
    var data = JSON.parse(document.getElementById('oee-displays').textContent), sel = document.getElementById('machine_id');
    function show() {
      var item = data[sel.value] || data.blank;
      ['oee', 'p1', 'p2', 'p3', 'pt'].forEach(function (k) { document.getElementById('d-' + k).textContent = item[k]; });
      document.getElementById('oee-note').textContent = item.note;
    }
    sel.addEventListener('change', show);
  })();
  (function () { var s = document.querySelector('[data-autoloop]'); if (!s) return;
    s.addEventListener('change', function () { var o = s.options[s.selectedIndex]; if (o && o.dataset.loop) document.getElementById('loop_num').value = o.dataset.loop; }); })();
</script>
