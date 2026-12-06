% rebase('layout', title='Indicator carousel', active='/admin', scripts='<script src="%s"></script>' % asset('js/carousels.js'))
% def slide_fields(s, prefix):
<div class="form-grid slide-grid">
  <div class="field"><label for="{{prefix}}-kind">Indicator</label>
    <select id="{{prefix}}-kind" name="kind" data-plain>
      % for key, name, _text in kinds:
      <option value="{{key}}" {{'selected' if key == s['kind'] else ''}}>{{name}}</option>
      % end
    </select></div>
  <div class="field"><label for="{{prefix}}-title">Title on the screen</label><input type="text" id="{{prefix}}-title" name="title" value="{{s['title'] or ''}}" maxlength="120" placeholder="{{i18n.t('Empty: the name of the indicator')}}"></div>
  <div class="field" data-for-kinds="{{' '.join(area_kinds)}}"><label for="{{prefix}}-area">Area</label>
    <select id="{{prefix}}-area" name="area" data-plain>
      % for key, name in areas:
      <option value="{{key}}" {{'selected' if key == s['area'] else ''}}>{{name}}</option>
      % end
    </select></div>
  <div class="field" data-for-kinds="{{' '.join(period_kinds)}}"><label for="{{prefix}}-period">Period</label>
    <select id="{{prefix}}-period" name="period" data-plain>
      % for key, name in periods:
      <option value="{{key}}" {{'selected' if key == s['period'] else ''}}>{{name}}</option>
      % end
    </select></div>
  <div class="field"><label for="{{prefix}}-seconds">Time on the screen (s)</label><input type="number" id="{{prefix}}-seconds" name="seconds" min="5" max="600" step="1" value="{{s['seconds'] or ''}}" placeholder="{{carousel['slide_seconds'] or standard_seconds}}"></div>
  % for field, label in filter_labels:
  % chosen = s.get(field + '_list') or ()
  <div class="field" data-for-kinds="{{' '.join(k for k, _n, _t in kinds if not (field != 'mae' and k == 'setup'))}}"><label for="{{prefix}}-{{field}}">{{label}}</label>
    <select id="{{prefix}}-{{field}}" name="{{field}}" multiple data-empty="{{i18n.t('All')}}">
      % for v in sorted(set(choices[field]) | set(chosen), key=str.casefold):
      <option value="{{v}}" {{'selected' if v in chosen else ''}}>{{v}}</option>
      % end
    </select></div>
  % end
</div>
% end
<div class="page-header"><div class="grow"><h1><span>Indicator carousel</span> · <span translate="no">{{carousel['name']}}</span></h1><div class="sub">The slides run in this order on the TV. Each one shows one indicator with its own filters; the numbers are read again as soon as the OEE sheets are filled in.</div></div>
  <div class="actions"><a class="btn" href="{{path}}">{{!icon('back')}} All carousels</a><a class="btn emphasized" href="{{open_path}}" data-no-partial target="_blank" rel="noopener">{{!icon('tv')}} Open the carousel</a></div></div>
% include('partials/admin_tabs')
<form method="post" action="{{path}}/{{carousel['id']}}" class="card"><div class="card-header"><h3>Carousel</h3></div><div class="card-body">
  <div class="form-grid" style="align-items:flex-end">
    <div class="field"><label for="c-name">Name</label><input type="text" id="c-name" name="name" value="{{carousel['name']}}" required maxlength="80"></div>
    <div class="field"><label for="c-seconds">Time of each slide (s)</label><input type="number" id="c-seconds" name="seconds" min="5" max="600" step="1" value="{{carousel['slide_seconds'] or ''}}" placeholder="{{standard_seconds}}"></div>
    <div class="field"><label class="check-row"><input type="checkbox" name="active" value="1" {{'checked' if carousel['active'] else ''}}> <span>Active (shown on Indicators › Carousels)</span></label></div>
  </div>
  <div class="small muted">Time empty: the standard time of System parameters ({{standard_seconds}} s). A slide with its own time keeps it.</div>
  <div class="form-actions"><button class="btn emphasized" type="submit" name="action" value="save">{{!icon('check')}} Save carousel</button>
    <button class="btn transparent negative" type="submit" name="action" value="delete" data-confirm="Delete this carousel and its slides?" data-confirm-ok="Delete" data-danger>{{!icon('trash')}} Delete carousel</button></div>
</div></form>
<div class="card" id="slides"><div class="card-header"><h3>Slides</h3><span class="small muted">{{len(slides)}} / {{most_slides}}</span></div>
  % for i, s in enumerate(slides):
  <details class="slide-item" id="slide-{{s['id']}}">
    <summary><span class="slide-no">{{i + 1}}</span> <strong>{{s['title'] or i18n.t(kind_names[s['kind']])}}</strong>
      <span class="muted small">
      % if s['title']:
      <span>{{kind_names[s['kind']]}}</span> ·
      % end
      % if s['kind'] in area_kinds:
      <span>{{area_names.get(s['area'], 'Machining')}}</span> ·
      % end
      % if s['kind'] in period_kinds:
      <span>{{period_names.get(s['period'], 'Current month')}}</span> ·
      % end
      % for field, label in filter_labels:
      % if s[field + '_list']:
      <span>{{label}}</span>: <span translate="no">{{', '.join(s[field + '_list'])}}</span> ·
      % end
      % end
      {{s['seconds'] or carousel['slide_seconds'] or standard_seconds}} s</span></summary>
    <form method="post" action="{{path}}/{{carousel['id']}}" class="slide-form">
      <input type="hidden" name="slide" value="{{s['id']}}">
      % slide_fields(s, 's%d' % s['id'])
      <div class="form-actions">
        <button class="btn emphasized" type="submit" name="action" value="slide_save">{{!icon('check')}} Save slide</button>
        <button class="btn" type="submit" name="action" value="slide_up" {{'disabled' if i == 0 else ''}}>Move up</button>
        <button class="btn" type="submit" name="action" value="slide_down" {{'disabled' if i == len(slides) - 1 else ''}}>Move down</button>
        <button class="btn transparent negative" type="submit" name="action" value="slide_delete" data-confirm="Remove this slide?" data-confirm-ok="Remove" data-danger>{{!icon('trash')}} Remove slide</button>
      </div>
    </form>
  </details>
  % end
  % if not slides:
  <div class="card-body muted">No slides yet: add the first one below.</div>
  % end
</div>
% if len(slides) < most_slides:
<form method="post" action="{{path}}/{{carousel['id']}}" class="card slide-form" id="new-slide"><div class="card-header"><h3>Add slide</h3></div><div class="card-body">
  % slide_fields({'kind': 'panel', 'title': '', 'area': 'production', 'period': 'month', 'seconds': 0}, 'new')
  <div class="form-actions"><button class="btn emphasized" type="submit" name="action" value="slide_add">{{!icon('plus')}} Add slide</button></div>
</div></form>
% end
<div class="card"><div class="card-header"><h3>Indicators of the slides</h3></div><div class="card-body"><dl class="kind-list">
  % for key, name, text in kinds:
  <div><dt>{{name}}</dt><dd>{{text}}</dd></div>
  % end
</dl></div></div>
