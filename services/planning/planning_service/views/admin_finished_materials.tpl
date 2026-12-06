% rebase('layout', title='Finished material', active='/admin')
<div class="page-header"><div class="grow"><h1>Finished material</h1><div class="sub">Rules that decide which materials are finished products. Only finished material is used on Calculations, Sequencing, Machine distribution, Timeline and Schedule.</div></div></div>
% include('partials/admin_tabs')
% if problems:
<div class="strip error" role="alert">{{!icon('alert')}}<div><strong>Nothing was saved. Correct the fields below.</strong><ul>
  % for title, detail in problems:
  <li><span>{{title}}</span>{{': ' if detail else ''}}<span class="mono" translate="no">{{detail}}</span></li>
  % end
</ul></div></div>
% end
% if changes:
<div class="strip success" role="status">{{!icon('check')}}<div><strong>Rule saved.</strong> <span>Materials that became finished:</span> <strong>{{changes['gained']}}</strong> · <span>Materials that stopped being finished:</span> <strong>{{changes['lost']}}</strong>
  % if changes['gained_codes']:
  <div class="small"><span>Became finished:</span> <span class="mono">{{', '.join(changes['gained_codes'])}}{{' …' if changes['gained'] > len(changes['gained_codes']) else ''}}</span></div>
  % end
  % if changes['lost_codes']:
  <div class="small"><span>Stopped being finished:</span> <span class="mono">{{', '.join(changes['lost_codes'])}}{{' …' if changes['lost'] > len(changes['lost_codes']) else ''}}</span></div>
  % end
  <div class="small muted">The machine distribution and the calculations use the new rule from now on.</div></div></div>
% end
% if not saved and not problems:
<div class="strip info">{{!icon('info')}}<div>Not saved yet: the standard rule is in use. Prefixes 90 and 91, letters at the start of the code ignored and descriptions of material in process left out.</div></div>
% end
<div class="fin-layout">
<form method="post" action="{{path}}" class="card fin-form">
  <div class="card-header"><h3>Rule</h3></div>
  <div class="card-body">
    <div class="field"><label for="prefixes">Prefixes of the finished material</label>
      <input type="text" id="prefixes" name="prefixes" value="{{fields['finished_prefixes']}}" maxlength="400" placeholder="90, 91" class="fin-upper">
      <span class="hint">The material is finished when its number starts with one of these prefixes. Separate them with commas.</span></div>
    <div class="check-row"><label><input type="checkbox" name="strip_letters" value="1" {{'checked' if fields['finished_strip_letters'] == '1' else ''}}> Ignore the letters at the start of the code (R902… is read as 902…)</label></div>
    <div class="field fin-gap"><label for="patterns">Other expressions (optional)</label>
      <textarea id="patterns" name="patterns" rows="3" maxlength="2000" placeholder="R992*" class="fin-upper mono">{{fields['finished_patterns']}}</textarea>
      <span class="hint">One per line. * stands for any characters and ? for exactly one. A code that matches an expression is finished too. Example: R992* takes every code that starts with R992.</span></div>
    <div class="field fin-gap"><label for="wip_words">Words of material in process</label>
      <textarea id="wip_words" name="wip_words" rows="6" maxlength="3000" class="fin-upper mono">{{fields['finished_wip_words']}}</textarea>
      <span class="hint">One per line. A material whose description has one of these words is never finished, as pre-machined or treated material. Upper and lower case and accents do not matter.</span></div>
    <div class="fin-pair fin-gap">
      <div class="field"><label for="always">Materials always finished</label>
        <textarea id="always" name="always" rows="4" maxlength="12000" placeholder="R992002244" class="fin-upper mono">{{fields['finished_always']}}</textarea>
        <span class="hint">One code per line. They are finished whatever the prefix or the description.</span></div>
      <div class="field"><label for="never">Materials never finished</label>
        <textarea id="never" name="never" rows="4" maxlength="12000" class="fin-upper mono">{{fields['finished_never']}}</textarea>
        <span class="hint">One code per line. They are never finished, even with a prefix of the list.</span></div>
    </div>
  </div>
  <div class="dlg-foot"><button class="btn emphasized" type="submit" data-busy>{{!icon('check')}} Save</button></div>
</form>
<div class="fin-side">
  <div class="card"><div class="card-header"><h3>Check a material</h3></div>
    <div class="card-body">
      <form method="get" action="{{path}}" class="fin-check">
        <label class="sr-only" for="check">Material code</label>
        <input type="text" id="check" name="check" value="{{check}}" maxlength="40" placeholder="R902123456" class="fin-upper mono">
        <button class="btn" type="submit">{{!icon('search')}} Check</button>
      </form>
      % if verdict:
      <div class="fin-verdict {{'is-yes' if verdict.finished else 'is-no'}}" role="status">
        <div class="fin-answer">{{!icon('check' if verdict.finished else 'x')}} <strong class="mono">{{check}}</strong> <span>{{'Finished' if verdict.finished else 'Not finished'}}</span></div>
        % if verdict.reason == 'never':
        <p>The material is in the list of materials never finished.</p>
        % elif verdict.reason == 'always':
        <p>The material is in the list of materials always finished.</p>
        % elif verdict.reason == 'wip':
        <p>The description has the word {{verdict.detail}}, of material in process.</p>
        % elif verdict.reason == 'prefix':
        <p>The number {{rule.number(check)}} starts with {{verdict.detail}}.</p>
        % elif verdict.reason == 'pattern':
        <p>The code matches the expression {{verdict.detail}}.</p>
        % else:
        <p>The number {{verdict.detail}} starts with no prefix of the list and the code matches no expression.</p>
        % end
        % for text in check_descriptions:
        <div class="small muted">{{text}}</div>
        % end
      </div>
      % end
      <div class="small muted fin-gap">The check uses the saved rule.</div>
    </div></div>
  <div class="card"><div class="card-header"><h3>Known materials</h3></div>
    <div class="card-body"><div class="fin-count"><strong>{{counts['finished']}}</strong> <span>of</span> <strong>{{counts['total']}}</strong> <span>are finished with the saved rule.</span></div>
      <div class="small muted">Known materials: the material master and the materials of the requirements (MD04).</div></div></div>
  <div class="card"><div class="card-header"><h3>Order of the rule</h3></div>
    <div class="card-body"><ol class="fin-order">
      <li>A material of the list never finished is not finished.</li>
      <li>A material of the list always finished is finished.</li>
      <li>A description with a word of material in process is not finished.</li>
      <li>A number that starts with a prefix is finished.</li>
      <li>A code that matches an expression is finished.</li>
      <li>Any other material is not finished.</li>
    </ol></div></div>
</div>
</div>
