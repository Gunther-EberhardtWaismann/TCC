% rebase('layout', title='NPK and lot size', active='/npk-rules')
% me = current_user()
% mine = [f for f in families if me.can_family(f)]
% def rule_text(r):
%   return ' · '.join([family_label(r['family']), ('size %s' % r['nominal_size']) if r['nominal_size'] else 'all sizes', r['subcategory'] or 'all subcategories'])
% end
<div class="page-header"><div class="grow"><h1>NPK and lot size</h1>
  <div class="sub">Define the NPK (pieces per kanban card) and the lot size of many materials at once: by product family, by nominal size and by subcategory (for example discs 3X and 5X of the same size with different values). Each material takes the most specific rule: size + subcategory, then size, then subcategory, then the family alone.</div></div>
  <div class="actions">
    <form method="get" action="/npk-rules" class="inline"><label class="sr-only" for="n-family">Family</label><select id="n-family" name="family" onchange="this.form.submit()">
      <option value="">All families</option>
      % for f in families:
      <option value="{{f}}" {{'selected' if f == family else ''}}>{{family_label(f)}}</option>
      % end
    </select></form>
  </div></div>
% if error == 'npk':
<div class="strip negative" role="alert">{{!icon('alert')}}<div>The NPK and the lot size must be at least 1.</div></div>
% elif error == 'lot':
<div class="strip negative" role="alert">{{!icon('alert')}}<div>The lot size cannot be smaller than the NPK.</div></div>
% end
<div class="strip info" role="status">{{!icon('info')}}<div>The rules are written on the materials when they are saved and again before every distribution, calculation and sequencing, so new materials get them too. A material marked "Own NPK and lot size" on its form keeps its own values. Materials without a matching rule keep theirs.</div></div>

% if mine:
<form method="post" action="/npk-rules" class="card">
  <div class="card-header"><strong>New rule</strong></div>
  <div class="card-body"><div class="form-grid">
    <div class="field"><label for="r-family">Family</label><select id="r-family" name="family" required>
      % for f in mine:
      <option value="{{f}}" {{'selected' if f == (family or 'DISCS') else ''}}>{{family_label(f)}}</option>
      % end
    </select></div>
    <div class="field"><label for="r-size">Nominal size</label><select id="r-size" name="nominal_size">
      <option value="0">All sizes</option>
      % for s in sizes:
      <option value="{{s}}">{{s}}</option>
      % end
    </select></div>
    <div class="field"><label for="r-sub">Subcategory</label><select id="r-sub" name="subcategory">
      <option value="">All subcategories</option>
      % for t in all_subcats:
      <option value="{{t}}">{{t}}</option>
      % end
    </select><span class="hint">Only the discs have subcategories (3X, 5X).</span></div>
    <div class="field"><label for="r-npk">NPK (pieces per card)</label><input type="number" min="1" id="r-npk" name="npk" required></div>
    <div class="field"><label for="r-lot">Lot size</label><input type="number" min="1" id="r-lot" name="lot_size" required></div>
  </div>
  <div class="form-actions"><button class="btn emphasized" type="submit">{{!icon('check')}} Save rule</button></div></div>
</form>
% end

<div class="card">
  <div class="card-header"><strong>Rules</strong> <span class="muted small">{{len(rules)}}</span></div>
  % if not rules:
  <div class="empty">{{!icon('sliders')}}<div>No rule yet: every material keeps its own NPK and lot size.</div></div>
  % else:
  <div class="table-wrap"><table class="data"><thead><tr><th>Family</th><th>Nominal size</th><th>Subcategory</th><th class="num">NPK</th><th class="num">Lot size</th><th class="num">Materials</th><th>Changed</th><th></th></tr></thead><tbody>
  % for r in rules:
  % own = me.can_family(r['family'])
  <tr><td><strong>{{family_label(r['family'])}}</strong></td><td>{{r['nominal_size'] or 'All sizes'}}</td><td>{{r['subcategory'] or 'All subcategories'}}</td>
    <td class="num" colspan="2">
      <form method="post" action="/npk-rules" class="inline npk-row" id="rule-{{r['id']}}">
        <input type="hidden" name="id" value="{{r['id']}}"><input type="hidden" name="family" value="{{r['family']}}">
        <input type="hidden" name="nominal_size" value="{{r['nominal_size']}}"><input type="hidden" name="subcategory" value="{{r['subcategory']}}">
        <input type="number" min="1" name="npk" value="{{r['npk']}}" aria-label="NPK" {{'' if own else 'disabled'}}>
        <input type="number" min="1" name="lot_size" value="{{r['lot_size']}}" aria-label="Lot size" {{'' if own else 'disabled'}}>
        % if r['lot_size'] % r['npk']:
        <span class="status warning" title="The lot size is not a multiple of the NPK: the last card of a lot is not full.">{{!icon('alert')}}</span>
        % end
      </form></td>
    <td class="num">{{covered.get(r['id'], 0)}}</td><td class="small muted">{{r['updated_at'] or ''}}</td>
    <td class="actions-cell nowrap">
      % if own:
      <button class="btn sm" type="submit" form="rule-{{r['id']}}">{{!icon('check')}} Save</button>
      <form class="inline" method="post" action="/npk-rules" data-confirm="Delete this rule?" data-confirm-ok="Delete" data-danger><input type="hidden" name="action" value="delete"><input type="hidden" name="id" value="{{r['id']}}"><input type="hidden" name="family" value="{{r['family']}}"><button class="btn sm transparent negative icon-only" aria-label="Delete" title="Delete">{{!icon('trash')}}</button></form>
      % end
    </td></tr>
  % end
  </tbody></table></div>
  % end
</div>

<div class="card">
  <div class="card-header"><strong>Coverage per family</strong></div>
  <div class="table-wrap"><table class="data"><thead><tr><th>Family</th><th class="num">Materials</th><th class="num">With a rule</th><th class="num">Own NPK and lot size</th></tr></thead><tbody>
  % for f in sorted(per_family):
  % st = per_family[f]
  <tr><td><a href="/npk-rules?family={{f}}">{{family_label(f)}}</a></td><td class="num">{{st['materials']}}</td><td class="num">{{st['ruled']}}</td><td class="num">{{st['manual']}}</td></tr>
  % end
  </tbody></table></div>
</div>

<details class="card npk-details" {{'open' if family else ''}}><summary><strong>Materials{{(' · ' + family_label(family)) if family else ''}}</strong> <span class="muted small">{{total_rows}}{{(' (first %d shown)' % len(rows)) if total_rows > len(rows) else ''}}</span></summary>
  <div class="table-wrap"><table class="data"><thead><tr><th>Material</th><th>Description</th><th>Family</th><th class="num">Size</th><th>Subcategory</th><th class="num">NPK</th><th class="num">Lot size</th><th>Rule</th></tr></thead><tbody>
  % for m in rows:
  <tr><td><strong>{{m['material']}}</strong></td><td class="small">{{m['description']}}</td><td>{{family_label(m['family'])}}</td><td class="num">{{m['nominal_size'] or '—'}}</td><td>{{m['subcategory'] or '—'}}</td>
    <td class="num">{{m['pieces_per_cart']}}</td><td class="num">{{m['lot_size']}}</td>
    <td class="small">
      % if m['npk_manual']:
      <span class="status info">Own NPK and lot size</span>
      % elif m['rule']:
      {{rule_text(m['rule'])}}
      % else:
      <span class="muted">—</span>
      % end
    </td></tr>
  % end
  </tbody></table></div>
</details>
<style>
.npk-row { display: inline-flex; gap: .4rem; align-items: center; justify-content: flex-end; }
.npk-row input[type=number] { width: 6rem; text-align: right; }
.npk-details summary { cursor: pointer; padding: .8rem 1rem; }
</style>
