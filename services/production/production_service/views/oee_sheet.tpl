% rebase('layout', title='OEE ' + machine['code'] + ' ' + day, active='/oee')
% import json
% base = '/oee/%s/' % machine['id']
<style>
  .oee td, .oee th { vertical-align: top; }
  .oee input[type=text], .oee input[type=number], .oee select { padding: .25rem .4rem; min-height: 0; }
  .oee .pn-line { display: grid; grid-template-columns: 8.5rem 4.5rem 4.5rem; gap: .25rem; margin-bottom: .25rem; }
  .oee .loss-line { display: grid; grid-template-columns: 6.2rem 4rem minmax(9rem, 1fr); gap: .25rem; align-items: center; margin-bottom: .25rem; }
  .oee .loss-line .lbl { font-size: .75rem; color: var(--text-2); }
  .oee .cell-num { text-align: right; white-space: nowrap; }
  .oee tr.total td { font-weight: 600; background: var(--surface-3); }
  .oee [data-status=ok] { color: var(--positive); font-weight: 600; }
  .oee [data-status=below] { color: var(--negative); font-weight: 600; }
  .oee .warn { color: var(--critical); font-size: .75rem; }
  .oee .shift-title { display: flex; justify-content: space-between; align-items: center; gap: 1rem; flex-wrap: wrap; }
  .oee-bar { position: sticky; bottom: 0; z-index: 5; background: var(--surface); border-top: 1px solid var(--border); padding: .6rem 1rem; display: flex; gap: .75rem; align-items: center; justify-content: space-between; flex-wrap: wrap; }
  .oee [hidden] { display: none !important; }
</style>
<div class="page-header"><div class="grow"><div class="breadcrumbs"><a href="/oee?machine={{machine['id']}}&month={{day[:7]}}">OEE sheets</a> › {{machine['code']}}</div>
  <h1>OEE sheet — {{machine['code']}}</h1>
  <div class="sub">{{meta['process']}} · {{weekday}} {{fmt_date(day)}}{{' · last saved ' + meta['updated_at'] if meta['updated_at'] else ' · not saved yet'}}</div></div>
  <div class="actions">
    <div class="segmented"><a href="{{base}}{{prev_day}}">‹ Previous day</a><a href="{{base}}{{today}}" class="{{'active' if day == today else ''}}">Today</a><a href="{{base}}{{next_day}}">Next day ›</a></div>
    <input type="date" value="{{day}}" aria-label="Go to date" onchange="if(this.value) location.href='{{base}}' + this.value">
  </div></div>

<div class="kpis">
  % for s, name, srows in shifts:
  <div class="kpi {{tone(totals[s]['oee'])}}" data-s="{{s}}"><div class="label">OEE {{name}}</div><div class="value" data-out="oee">{{pct(totals[s]['oee'])}}</div><div class="hint"><span data-out="good">{{num(totals[s]['good'])}}</span> good of <span data-out="target">{{num(totals[s]['target'])}}</span> target</div></div>
  % end
  <div class="kpi {{tone(day_total['oee'])}}" data-s="day"><div class="label">OEE of the day</div><div class="value" data-out="oee">{{pct(day_total['oee'])}}</div><div class="hint"><span data-out="scrap">{{num(day_total['scrap'])}}</span> non-conforming · <span data-out="loss">{{num(day_total['loss'])}}</span> min lost</div></div>
</div>

<form method="post" action="{{base}}{{day}}" id="oee-form" class="oee" data-calc="{{base}}{{day}}/calc" data-autosave="{{base}}{{day}}/autosave" data-good="{{sheet_settings['good']}}" data-fair="{{sheet_settings['fair']}}" data-retry="{{sheet_settings['retry']}}" autocomplete="off">
  <datalist id="pn-list">
    % for p in pns:
    <option value="{{p['material']}}">{{(p['description'] or '')[:60]}}{{(' · ' + disc_label(p['material'])) if disc_label(p['material']) else ''}}{{' · TC ' + ('%g' % p['cycle_time']) if p['cycle_time'] else ' · no TC'}}</option>
    % end
  </datalist>

  % if not area:
  <div class="strip warning">{{!icon('alert')}}<div>This machine is not in any area, so the process cannot be filled automatically. <a href="/areas">Assign it to an area</a>.</div></div>
  % end
  <div class="card"><div class="card-body"><div class="form-grid">
    <div class="field"><label for="process">Process</label><input type="text" id="process" name="process" value="{{meta['process']}}" readonly></div>
  </div>
  <div class="small muted" style="margin-top:.5rem">Filled from <a href="/areas">Areas</a>.{{!(' <a href="%s%s?refresh=1">Update from areas</a>' % (base, day)) if meta['id'] else ''}}</div></div></div>

  % for s, name, srows in shifts:
  % t = totals[s]
  <div class="card">
    <div class="card-header shift-title"><strong>{{name}}</strong><span class="muted small">{{num(t['minutes'])}} min in {{len(srows)}} slots</span></div>
    <div class="table-wrap"><table class="data">
      <thead><tr><th>Time</th><th>Part number · good · non-conf.</th><th>Stops and losses (min) · reason</th>
        <th class="num">Weighted TC</th><th class="num">Target</th><th class="num">Actual</th><th class="num">OEE</th><th class="num">Cum. target / actual</th><th>Note</th></tr></thead>
      <tbody>
      % for r in srows:
      % k = '%s_%s' % (r['shift'], r['seq'])
      % items = dict((i['pos'], i) for i in r['items'])
      <tr data-k="{{k}}" data-shift="{{r['shift']}}" data-minutes="{{'%g' % r['slot_minutes']}}">
        <td class="nowrap"><strong>{{r['label']}}</strong><div class="muted small">{{num(r['slot_minutes'])}} min</div></td>
        <td>
          % for p in range(1, max_items + 1):
          % it = items.get(p) or {}
          <div class="pn-line" data-pos="{{p}}">
            <input type="text" name="pn_{{k}}_{{p}}" list="pn-list" value="{{it.get('material', '')}}" placeholder="Part number" aria-label="Part number {{p}}">
            <input type="number" min="0" step="any" name="good_{{k}}_{{p}}" value="{{'' if not it or it.get('good') is None else ('%g' % it['good'])}}" placeholder="Good" aria-label="Good pieces {{p}}">
            <input type="number" min="0" step="any" name="scrap_{{k}}_{{p}}" value="{{'' if not it or not it.get('scrap') else ('%g' % it['scrap'])}}" placeholder="Scrap" aria-label="Non-conforming pieces {{p}}">
          </div>
          % end
          <div class="warn" data-out="missing">{{('No cycle time: ' + ', '.join(r['missing_tc'])) if r['missing_tc'] else ''}}</div>
        </td>
        <td>
          <div class="loss-line"><span class="lbl">Programmed stop</span><input type="number" min="0" step="any" name="stop_{{k}}" value="{{'' if not r['stop_min'] else ('%g' % r['stop_min'])}}" aria-label="Programmed stop minutes"><span class="reason">{{!reason_select('rp_' + k, 'programmed', r['r_programmed'])}}</span></div>
          <div class="loss-line"><span class="lbl">Setup</span><input type="number" min="0" step="any" name="setup_{{k}}" value="{{'' if not r['setup_min'] else ('%g' % r['setup_min'])}}" aria-label="Setup minutes"><span class="reason">{{!reason_select('rs_' + k, 'setup', r['r_setup'])}}</span></div>
          <div class="loss-line"><span class="lbl">Technical</span><input type="number" min="0" step="any" name="tech_{{k}}" value="{{'' if not r['tech_min'] else ('%g' % r['tech_min'])}}" aria-label="Technical loss minutes"><span class="reason">{{!reason_select('rt_' + k, 'technical', r['r_technical'])}}{{!reason_select('rl_' + k, 'tool', r['r_tool'])}}</span></div>
          <div class="loss-line"><span class="lbl">Organizational</span><input type="number" min="0" step="any" name="org_{{k}}" value="{{'' if not r['org_min'] else ('%g' % r['org_min'])}}" aria-label="Organizational loss minutes"><span class="reason">{{!reason_select('ro_' + k, 'organizational', r['r_organizational'])}}</span></div>
        </td>
        <td class="cell-num" data-out="wtc">{{num(r['wtc'], 3)}}</td>
        <td class="cell-num" data-out="target">{{num(r['target'])}}</td>
        <td class="cell-num" data-out="good" data-status="{{r['status'] or ''}}">{{num(r['good']) if r['items'] else '—'}}</td>
        <td class="cell-num"><span class="status {{tone(r['oee'])}}" data-out="oee">{{pct(r['oee'])}}</span><div class="muted small">perf. <span data-out="perf">{{perf(r['perf_loss'])}}</span></div></td>
        <td class="cell-num muted" data-out="cum">{{num(r.get('cum_target'))}} / {{num(r.get('cum_actual'))}}</td>
        <td><input type="text" name="note_{{k}}" value="{{r['note'] or ''}}" aria-label="Note {{r['label']}}" style="min-width:9rem"></td>
      </tr>
      % end
      </tbody>
      <tfoot><tr class="total" data-s="{{s}}"><td colspan="2">Total {{name}}</td>
        <td class="small">stops <span data-out="stops">{{num(t['stops'])}}</span> · setup <span data-out="setup">{{num(t['setup'])}}</span> · technical <span data-out="tech">{{num(t['tech'])}}</span> · organizational <span data-out="org">{{num(t['org'])}}</span> · non-conf. <span data-out="scrap">{{num(t['scrap'])}}</span></td>
        <td></td><td class="cell-num" data-out="target">{{num(t['target'])}}</td><td class="cell-num" data-out="good">{{num(t['good'])}}</td>
        <td class="cell-num"><span class="status {{tone(t['oee'])}}" data-out="oee">{{pct(t['oee'])}}</span><div class="muted small">perf. <span data-out="perf">{{perf(t['perf_loss'])}}</span></div></td><td colspan="2"></td></tr></tfoot>
    </table></div>
  </div>
  % end

  <div class="card"><div class="card-header"><strong>Staffing and notes</strong><span class="muted small">Only the number of people per role, no names</span></div>
    <div class="table-wrap"><table class="data" style="width:auto"><thead><tr><th>Shift</th><th>Kind</th>
      % for role, label in staff_roles:
      <th class="num">{{label}}</th>
      % end
      </tr></thead><tbody>
      % for s, name, srows in shifts:
      % for kind, kind_label in (('planned', 'Planned'), ('real', 'Actual')):
      <tr><td>{{name if kind == 'planned' else ''}}</td><td>{{kind_label}}</td>
        % for role, label in staff_roles:
        <td><input type="number" min="0" step="1" style="width:5rem;text-align:right" name="staff_{{s}}_{{kind}}_{{role}}" value="{{meta['staffing'].get('%s_%s_%s' % (s, kind, role), '')}}" aria-label="{{kind_label}} {{label}} {{name}}"></td>
        % end
      </tr>
      % end
      % end
    </tbody></table></div>
    <div class="card-body"><div class="field"><label for="notes">Observations</label><textarea id="notes" name="notes" rows="3">{{meta['notes']}}</textarea></div></div>
  </div>

  <div class="oee-bar">
    <div class="small muted" id="oee-state" role="status">Saved automatically as you type.</div>
    <div style="display:flex;gap:.5rem;align-items:center">
      % if meta['id']:
      <button class="btn" type="submit" formaction="{{base}}{{day}}/delete" formnovalidate data-confirm="Delete the whole sheet of this day?" data-confirm-ok="Delete sheet" data-danger>{{!icon('trash')}} Delete sheet</button>
      % end
    </div>
  </div>
</form>
<script type="application/json" id="oee-cycle-times">{{!json.dumps(cycle_times).replace('<', '\\u003c')}}</script>
<script src="{{asset('js/oee.js')}}"></script>
