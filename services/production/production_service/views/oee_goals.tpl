% rebase('layout', title='Piece goals', active='/oee/goals', scripts='<script src="' + asset('js/goals.js') + '"></script>')
<div class="page-header"><div class="grow"><h1>Piece goals</h1><div class="sub">Goal of good pieces for each day of an area. Choose the area, the year and the month and enter the goal of every day, or import the goals from an Excel sheet. The production indicators compare the good pieces of the day with this goal.</div></div>
  % if editable:
  <div class="actions"><button class="btn emphasized" type="submit" form="goals-form">{{!icon('check')}} Save goals</button></div>
  % end
</div>
% if error:
<div class="strip error" role="alert">{{!icon('alert')}}<div>{{error}}</div></div>
% end
<form method="get" action="/oee/goals" class="card filterbar">
  <div class="field"><label for="g-process">Area</label><select id="g-process" name="process" onchange="this.form.submit()">
    % for line, names in groups:
    <optgroup label="{{line or i18n.t('No product line')}}">
      % for name in names:
      <option value="{{name}}" {{'selected' if name == process else ''}}>{{name}}</option>
      % end
    </optgroup>
    % end
  </select></div>
  <div class="field"><label for="g-year">Year</label><select id="g-year" name="year" onchange="this.form.submit()">
    % for y in years:
    <option value="{{y}}" {{'selected' if y == year else ''}}>{{y}}</option>
    % end
  </select></div>
  <div class="field"><label for="g-month">Month</label><select id="g-month" name="month" onchange="this.form.submit()">
    % for m in range(1, 13):
    <option value="{{m}}" {{'selected' if m == month else ''}}>{{i18n.month_name(m)}}</option>
    % end
  </select></div>
  <noscript><button class="btn" type="submit">Show</button></noscript>
</form>
% if not process:
<div class="card"><div class="empty">{{!icon('bars')}}<div>No areas yet. Create the areas (the processes of the indicators) on <a href="/areas">Areas</a>, or import the goals workbook below.</div></div></div>
% else:
<form method="post" action="/oee/goals" id="goals-form" class="card goal-month">
  <input type="hidden" name="process" value="{{process}}"><input type="hidden" name="year" value="{{year}}"><input type="hidden" name="month" value="{{month}}">
  <div class="card-header"><h3>{{process}} · {{month_title}}</h3>
    <span class="goal-sum"><span>Total of the month</span> <strong data-goal-total>{{total}}</strong> <span>pieces</span> · <span>Days with a goal</span> <strong data-goal-days>{{count}}</strong></span></div>
  % if editable:
  <div class="card-body goal-tools">
    <div class="field"><label for="g-days">Fill the days</label><select id="g-days">
      <option value="all">Every day</option><option value="weekdays">Monday to Friday</option>
      <option value="monsat">Monday to Saturday</option><option value="weekend">Saturday and Sunday</option></select></div>
    <div class="field"><label for="g-fill">With the goal (pieces)</label><input type="number" id="g-fill" min="0" step="any" inputmode="decimal"></div>
    <button class="btn" type="button" data-goal-fill>{{!icon('check')}} Fill</button>
    <button class="btn" type="button" data-goal-clear>Clear the month</button>
  </div>
  % else:
  <div class="card-body"><div class="field-note">Only the administrator and the managers of the family of this area change its goals.</div></div>
  % end
  <fieldset class="goal-cal"{{!'' if editable else ' disabled'}}>
    <legend class="sr-only">Goal of each day</legend>
    % for w in weekdays:
    <div class="gcal-head" aria-hidden="true">{{w}}</div>
    % end
    % for _ in range(lead):
    <div class="gcal-pad" aria-hidden="true"></div>
    % end
    % for d in days:
    <label class="goal-day{{' we' if d['weekend'] else ''}}{{' today' if d['today'] else ''}}"><span class="gd-top"><span class="gd-n">{{d['n']}}</span> <span class="gd-w">{{d['weekday']}}</span></span>
      <input type="number" min="0" step="any" inputmode="decimal" name="d_{{d['n']}}" data-wd="{{d['wd']}}" value="{{d['value']}}" aria-label="Goal of day {{d['n']}}"></label>
    % end
  </fieldset>
  <div class="card-body small muted">An empty day has no goal; 0 is a goal of zero pieces (a day without production). Press Save goals to keep the changes.</div>
</form>
% end
% if can_import:
<section class="card" id="goals-import">
  <div class="card-header"><h3>Import from Excel</h3></div>
  <div class="card-body">
    <p class="muted">The workbook Metas MAP - Power BI: the column Data and one column per area, named as in the report (Usinagem Discos A10, Teste A10, Serra Cilindros...); each column is matched to its area by its words, and a name that is no area is saved as written and named in the result. Each goal replaces the goal of that area and day, an empty cell changes nothing and the other days stay as they are. The workbook METAS (columns Data, Processo and Meta diária) is accepted too.</p>
    % if last_import:
    <div class="small import-last"><span>Last import:</span> <strong>{{last_import['created_at'][:16]}}</strong> · {{last_import['file_name'] or '—'}} · {{fmt_number(last_import['rows'])}} <span>rows</span>
      % if last_import['message']:
      <div class="muted">{{last_import['message']}}</div>
      % end
    </div>
    % end
    <form method="post" action="/oee/goals/import" enctype="multipart/form-data" class="import-form">
      <input type="hidden" name="process" value="{{process}}"><input type="hidden" name="year" value="{{year}}"><input type="hidden" name="month" value="{{month}}">
      <input type="file" name="file" accept=".xlsx,.xlsm" required aria-label="Excel file (.xlsx)">
      <button class="btn emphasized" data-busy>{{!icon('upload')}} Import</button>
      <a class="btn" href="/imports/template/process_goals.xlsx" download>{{!icon('download')}} Download template</a>
    </form>
  </div>
</section>
% end
