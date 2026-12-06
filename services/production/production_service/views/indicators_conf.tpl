% rebase('layout', title='Indicators', active='/indicators/confirmations', partial=True, ind_tabs=views, ind_view=view)
<div class="page-header"><div class="grow"><h1>Indicators · Confirmations</h1></div>
  <div class="actions"><a class="btn" href="/imports">{{!icon('upload')}} Imports</a></div></div>
<div class="ind-layout">
<form method="get" action="/indicators/confirmations" class="card ind-filters">
  <div class="field"><label for="month">Month</label><select id="month" name="month" onchange="this.form.elements.from.value='';this.form.elements.to.value='';relowisaSubmit(this.form)">
    % for m in (months or [month]):
    <option value="{{m}}" {{'selected' if m == month else ''}}>{{i18n.month_name(int(m[5:]))}} {{m[:4]}}</option>
    % end
  </select></div>
  <div class="field"><label for="from">From</label><input type="date" id="from" name="from" value="{{day_from}}" onchange="relowisaSubmit(this.form)"></div>
  <div class="field"><label for="to">To</label><input type="date" id="to" name="to" value="{{day_to}}" onchange="relowisaSubmit(this.form)"></div>
  <div class="field"><label for="pdcl">Product line</label><select id="pdcl" name="pdcl" multiple size="5" onchange="relowisaSubmit(this.form)">
    % for v in pdcls:
    <option value="{{v}}" {{'selected' if v in sel_pdcl else ''}}>{{v}}</option>
    % end
  </select></div>
  <div class="field"><label for="mae">Machine (MAE)</label><select id="mae" name="mae" multiple size="8" onchange="relowisaSubmit(this.form)">
    % for v in maes:
    <option value="{{v}}" {{'selected' if v in sel_mae else ''}}>{{v}}</option>
    % end
  </select></div>
  <a class="btn" href="/indicators/confirmations?month={{month}}">Clear filters</a>
</form>
<div class="ind-main">
% if not rows:
<div class="card"><div class="empty">{{!icon('clipboard')}}<div>No confirmations or OEE records for this selection. Load the SAP confirmations on <a href="/imports">Imports</a>.</div></div></div>
% else:
<div class="kpis">
  <div class="kpi info" data-tip="Pieces confirmed in SAP (table MSEG) in the period."><div class="label">SAP confirmations</div><div class="value">{{num(total_sap)}}</div></div>
  <div class="kpi info" data-tip="Good pieces recorded in the OEE sheets or history in the period."><div class="label">Good pieces in OEE</div><div class="value">{{num(total_oee)}}</div></div>
  <div class="kpi {{'positive' if abs(total_sap - total_oee) < 1 else 'critical'}}" data-tip="SAP confirmations minus good pieces in OEE. Zero means both agree."><div class="label">Difference</div><div class="value">{{num(total_sap - total_oee)}}</div><div class="hint">{{num(count)}} lines</div></div>
</div>
<div class="card"><div class="card-header"><h3>Largest differences by part number</h3><span class="legend"><span class="lg"><i class="sw s0"></i>SAP</span> <span class="lg"><i class="sw s1"></i>OEE</span></span></div>
  <div class="card-body">
    % mx = max([max(a, b) for _, (a, b) in top] + [1])
    % for pn, (a, b) in top:
    <div class="hbar" tabindex="0" data-tip="{{!tipjson(pn, [('SAP', num(a), 0), ('OEE', num(b), 1), (i18n.t('Difference'), num(a - b), None)])}}"><span class="mono hbar-l">{{pn}}</span>
      <span class="hbar-t"><i class="ch-s0" style="width:{{'%.1f' % (a / mx * 100)}}%"></i><i class="ch-s1" style="width:{{'%.1f' % (b / mx * 100)}}%"></i></span>
      <span class="hbar-v small">{{num(a)}} / {{num(b)}} / <strong class="{{'num-neg' if a < b else 'num-pos'}}">{{num(a - b)}}</strong></span></div>
    % end
  </div></div>
<div class="card"><div class="card-header"><h3>Detail</h3><span class="muted small">{{num(count)}} lines{{' · showing the first %s' % len(rows) if count > len(rows) else ''}}, largest difference first.</span></div>
  <div class="table-wrap" style="max-height:34rem"><table class="data"><thead><tr><th>Date</th><th>Product line</th><th>Machine</th><th>Part number</th><th class="num">OEE</th><th class="num">SAP</th><th class="num">Difference</th></tr></thead><tbody>
    % for r in rows:
    <tr><td class="nowrap">{{fmt_date(r['day'])}}</td><td>{{r['pdcl']}}</td><td><strong>{{r['mae']}}</strong></td><td class="mono">{{r['pn']}}</td>
      <td class="num">{{num(r['oee'])}}</td><td class="num">{{num(r['sap'])}}</td><td class="num {{'num-neg' if r['diff'] < 0 else ('num-pos' if r['diff'] > 0 else '')}}">{{num(r['diff'])}}</td></tr>
    % end
  </tbody></table></div></div>
% end
</div>
</div>
