% rebase('layout', title='System parameters', active='/admin')
<div class="page-header"><div class="grow"><h1><span>System parameters</span> · <span>{{section.title}}</span></h1><div class="sub">{{section.intro}}</div></div></div>
% include('partials/admin_tabs')
<nav class="param-nav" aria-label="Sections of the parameters">
  <a href="{{path}}" class="param-pill">{{!icon('grid')}} <span>All sections</span></a>
  % for s in sections:
  <a href="{{path}}/{{s.key}}" class="param-pill{{' active' if s.key == section.key else ''}}"{{!' aria-current="page"' if s.key == section.key else ''}}>{{s.title}}</a>
  % end
</nav>
% if problems or general:
<div class="strip error" role="alert">{{!icon('alert')}}<div><strong>Nothing was saved. Correct the fields below.</strong>
  % if general:
  <ul>
    % for message in general:
    <li>{{message}}</li>
    % end
  </ul>
  % end
</div></div>
% elif saved >= 0:
<div class="strip success" role="status">{{!icon('check')}}<div><strong>Parameters saved.</strong> <span>Values changed:</span> <strong>{{saved}}</strong>. <span>Every page uses them within a few seconds.</span></div></div>
% elif reset:
<div class="strip success" role="status">{{!icon('check')}}<div><strong>Standard values restored.</strong></div></div>
% end
<form method="post" action="{{path}}/{{section.key}}" class="card param-form" novalidate>
  <div class="card-header"><h3>{{section.title}}</h3>
    <span class="param-pages small"><span class="muted">Used on:</span>
      % for label, url in section.pages:
      <a href="{{url}}">{{label}}</a>
      % end
    </span></div>
  <div class="card-body">
    <p class="small muted param-note">An empty field keeps the standard value. Lists take one value per line.</p>
    <div class="param-list">
    % for f in fields:
    % p = f['parameter']
    % name = f['key'].replace('.', '__')
    <div class="param-row{{' is-changed' if f['changed'] else ''}}{{' is-wrong' if f['problem'] else ''}}">
      <div class="param-head"><label for="p-{{name}}">{{p.label}}</label>
        % if f['changed']:
        <span class="status info">Own value</span>
        % end
      </div>
      <div class="param-input{{' is-list' if f['list'] else ''}}">
        % if f['list']:
        <textarea id="p-{{name}}" name="{{name}}" rows="{{f['rows']}}" maxlength="6000" class="mono" spellcheck="false" aria-describedby="h-{{name}}">{{f['text']}}</textarea>
        % elif p.kind in ('int', 'number'):
        <input type="number" id="p-{{name}}" name="{{name}}" value="{{f['text']}}" min="{{p.low}}" max="{{p.high}}" step="{{p.step if p.kind == 'number' else 1}}" placeholder="{{f['default']}}" aria-describedby="h-{{name}}">
        % else:
        <input type="text" id="p-{{name}}" name="{{name}}" value="{{f['text']}}" maxlength="{{p.longest}}" class="mono" placeholder="{{f['default']}}" aria-describedby="h-{{name}}">
        % end
        % if p.unit:
        <span class="param-unit">{{p.unit}}</span>
        % end
      </div>
      <div class="param-help small muted" id="h-{{name}}">
        % if p.hint:
        <span>{{p.hint}}</span>
        % end
        % if f['long_default']:
        <details class="param-default"><summary>Standard value</summary><pre class="mono" translate="no">{{f['default']}}</pre></details>
        % else:
        <span class="param-std"><span>Standard:</span> <span class="mono" translate="no">{{f['default']}}</span></span>
        % end
      </div>
      % if f['problem']:
      <div class="param-error" role="alert">{{f['problem']}}</div>
      % end
    </div>
    % end
    </div>
  </div>
  <div class="dlg-foot param-foot">
    <button class="btn transparent" type="submit" formaction="{{path}}/{{section.key}}/reset" data-confirm="Restore the standard values of this section?" data-confirm-ok="Restore">{{!icon('repeat')}} Restore the standard values</button>
    <button class="btn emphasized" type="submit" data-busy>{{!icon('check')}} Save parameters</button>
  </div>
</form>
