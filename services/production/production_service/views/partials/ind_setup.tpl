<div class="kpis">
  <div class="kpi info" data-tip="Sum of the setup minutes. In each day and time slot only the largest setup among the machines counts, once."><div class="label">Setup total (min)</div><div class="value">{{num(setup_total)}}</div></div>
  <div class="kpi info" data-tip="Changes of part number between consecutive records, all machines together, ordered by date and time."><div class="label">Total setups</div><div class="value">{{num(setups)}}</div><div class="hint">changes of part number between slots</div></div>
  <div class="kpi" data-tip="Setup total divided by the number of setups."><div class="label">Average setup time (min)</div><div class="value">{{num(setup_avg, 1)}}</div></div>
</div>
<div class="card"><div class="card-header"><h3>Setup per day</h3><span class="legend"><span class="lg"><i class="sw ch-good"></i>Setup total (min)</span> <span class="lg"><i class="sw ch-nc"></i>Total setups</span> <span class="lg"><i class="sw-line"></i>Average setup time (min)</span></span></div>
  <div class="card-body">{{!combo}}</div></div>
