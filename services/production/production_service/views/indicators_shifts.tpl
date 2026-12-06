% rebase('layout', title='Shift simulator', active='/indicators/shifts', partial=True, ind_tabs=views, ind_view=view)
% def checklist(name, values, selected):
<select name="{{name}}" id="f-{{name}}" multiple onchange="relowisaSubmit(this.form)">
  % for v in values:
  <option value="{{v}}" {{'selected' if v in selected else ''}}>{{v}}</option>
  % end
</select>
% end
<div class="page-header"><div class="grow"><h1>Indicators · Shift simulator</h1></div>
  <div class="actions"><a class="btn" href="/oee">{{!icon('clipboard')}} OEE sheets</a>
    <a class="btn" href="/oee/goals">{{!icon('bars')}} Piece goals</a></div></div>
<form method="get" action="/indicators/shifts" id="shs-form" class="ind-layout">
<div class="ind-side">
<div class="card ind-filters">
  <div class="field"><label for="f-from">From the month</label><select id="f-from" name="from" onchange="relowisaSubmit(this.form)">
    % for value, label in months:
    <option value="{{value}}" {{'selected' if value == first else ''}}>{{label}}</option>
    % end
  </select></div>
  <div class="field"><label for="f-to">To the month</label><select id="f-to" name="to" onchange="relowisaSubmit(this.form)">
    % for value, label in months:
    <option value="{{value}}" {{'selected' if value == last else ''}}>{{label}}</option>
    % end
  </select><div class="small muted">{{period_hint}}</div></div>
  <div class="field"><label for="f-pdcl">Product line</label>
  % checklist('pdcl', choices['pdcl'], sel_pdcl)
  </div>
  <div class="field"><label for="f-process">Process</label>
  % checklist('process', choices['process'], sel_process)
  </div>
  <div class="field"><label for="f-absorb">Who absorbs</label><select id="f-absorb" name="absorb" onchange="relowisaSubmit(this.form)">
    % for value, label in modes:
    <option value="{{value}}" {{'selected' if value == mode else ''}}>{{label}}</option>
    % end
  </select><div class="small muted">Used in the processes without a shift ticked in Receives pieces.</div></div>
  <div class="field"><label for="f-oee">OEE limit (%)</label><input type="number" id="f-oee" name="oee" min="1" max="100" step="0.1" value="{{oee}}" onchange="relowisaSubmit(this.form)">
    <div class="small muted">{{oee_hint}}</div></div>
  % if removed or taken:
  <a class="btn" href="{{clear_simulation}}">Clear the simulation</a>
  % end
  <a class="btn" href="{{clear_filters}}">Clear filters</a>
</div>
</div>
<div class="ind-main">
<div class="card"><div class="card-body small shs-intro">
  <p>Tick the shifts to remove in Remove shift and, to choose who takes over their pieces, the shifts in Receives pieces. The pieces of a removed shift go to the shifts ticked in Receives pieces of the same process or, without a tick, to the other shifts of the process given by Who absorbs, each one in proportion to its slack: what it can still make up to its OEE limit in the days and hours it already worked. What does not fit is the shortfall. A part with a cycle time per MAE only goes to those MAEs, and its pieces are converted by the cycle time of the MAE that receives them.</p>
  <p>The capacity is what each shift makes at its OEE limit in those hours. The goal comes from Piece goals and the demand from the monthly demand of the SAP requirements of the parts made in the process. Pieces, goals and OEE of different processes are not added up.</p>
</div></div>
% if removed or taken:
<div class="strip info shs-removed" role="status">{{!icon('info')}}<div>
  % if removed:
  <div><span>Shifts removed in the simulation:</span>
  % for mae, shift in removed:
  <span class="status negative"><span translate="no">{{mae}}</span> · <span>{{shift}}</span></span>
  % end
  </div>
  % end
  % if taken:
  <div><span>Shifts chosen to absorb:</span>
  % for mae, shift in taken:
  <span class="status info"><span translate="no">{{mae}}</span> · <span>{{shift}}</span></span>
  % end
  </div>
  % end
</div></div>
% end
% if not has_data:
<div class="card"><div class="empty">{{!icon('bars')}}<div>No production data for this selection. Fill in the <a href="/oee">OEE sheets</a> or load the history on <a href="/imports">Imports</a>.</div></div></div>
% end
% for p in processes:
<section class="card shs-process" id="{{p['anchor']}}">
  <div class="card-header"><h3><span translate="no">{{p['name']}}</span></h3>
    % if p['pdcl']:
    <span class="small muted" translate="no">{{p['pdcl']}}</span>
    % end
    <span class="small muted">{{p['days_text']}}</span></div>
  <div class="card-body">
    <div class="kpis shs-kpis">
    % for k in p['kpis']:
      <div class="kpi {{k['tone']}}"><div class="label">{{k['label']}}</div><div class="value">{{k['value']}}</div>
      % if k.get('hint'):
      <div class="hint">{{k['hint']}}</div>
      % end
      % if k.get('note'):
      <div class="hint">{{k['note']}}</div>
      % end
      </div>
    % end
    </div>
    % if p['chart']:
    <div class="shs-chart"><div class="legend">
      % for name, slot in p['legend']:
      <span class="lg"><i class="sw s{{slot}}"></i>{{name}}</span>
      % end
      </div>{{!p['chart']}}</div>
    % end
  </div>
  <div class="table-wrap"><table class="data shs-table">
    <thead><tr><th class="wrap">Machine (MAE)</th><th>Shift</th><th class="num wrap">Good pieces per day</th>
      % if p['goal']:
      <th class="num wrap">Share of the day goal</th>
      % end
      <th class="num">OEE</th><th class="num wrap">OEE limit</th><th class="num wrap">Slack per day</th><th class="wrap">Remove shift</th><th class="wrap">Receives pieces</th>
      % if p['simulating']:
      <th class="num wrap">Change per day</th><th class="wrap">OEE needed</th><th>Situation</th>
      % end
    </tr></thead>
    <tbody>
    % for r in p['rows']:
    <tr class="{{'shs-gone' if r['removed'] else 'shs-pick' if r['chosen'] else ''}}">
      <td><span translate="no">{{r['mae']}}</span></td><td>{{r['shift']}}<span class="shs-days">{{r['days_text']}}</span></td>
      <td class="num">{{r['good_day']}}</td>
      % if p['goal']:
      <td class="num wrap">{{r['share']}}</td>
      % end
      <td class="num"><span class="status {{r['oee_tone']}}">{{r['oee']}}</span></td><td class="num">{{r['ref']}}</td>
      <td class="num">{{r['free_day']}}</td>
      <td>
        % if r['removable']:
        <label class="shs-remove"><input type="checkbox" id="{{r['id']}}" name="remove" value="{{r['key']}}" {{'checked' if r['removed'] else ''}} onchange="relowisaSubmit(this.form)"><span class="sr-only">Remove this shift</span></label>
        % end
      </td>
      <td>
        % if r['choosable']:
        <label class="shs-remove shs-take"><input type="checkbox" id="{{r['take_id']}}" name="take" value="{{r['key']}}" {{'checked' if r['chosen'] else ''}} onchange="relowisaSubmit(this.form)"><span class="sr-only">Choose this shift to absorb</span></label>
        % end
      </td>
      % if p['simulating']:
      <td class="num {{r['change_css']}}">{{r['change']}}</td>
      <td class="shs-need"><span>{{r['needed']}}</span>
        % if r['bar'] and not r['removed']:
        <span class="shs-bar" aria-hidden="true"><i class="shs-now" style="width:{{r['bar']['now']}}%"></i><i class="shs-add" style="left:{{r['bar']['now']}}%;width:{{r['bar']['add']}}%"></i><b style="left:{{r['bar']['ref']}}%"></b></span>
        % end
      </td>
      <td><span class="status {{r['status_css']}}">{{r['status']}}</span></td>
      % end
    </tr>
    % end
    </tbody>
  </table></div>
</section>
% end
</div>
</form>
