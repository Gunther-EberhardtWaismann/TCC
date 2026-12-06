% rebase('layout', title='Import permissions', active='/admin')
<div class="page-header"><div class="grow"><h1>Import permissions</h1><div class="sub">Which groups may load each file of the Imports page. Super administrators always may. A group that manages product families replaces only the rows of its families; a group without families loads the whole file, as the administrators.</div></div></div>
% include('partials/admin_tabs')
<form method="post" action="/admin/imports" class="card">
  <div class="card-body small muted">Standard rule: a card without a saved choice keeps the rule of before, the administrators and, on the cards of the families, the managers of a family. Saving writes the choice of every card.</div>
  <div class="table-wrap screens-matrix"><table class="data import-grants">
    <thead><tr><th>Import</th>
      % for g in groups:
      <th class="small"><a href="/admin/groups/{{g['id']}}">{{g['name']}}</a>{{!('<div class="muted" translate="no">' + ', '.join(sorted(g['family_set'])) + '</div>') if g['family_set'] else ''}}</th>
      % end
    </tr></thead><tbody>
    % for title, kinds in cards:
    <tr class="group-row"><th colspan="{{len(groups) + 1}}">{{title}}</th></tr>
    % for key, label in kinds:
    <tr><td class="nowrap">{{label}}
        % if key in standard:
        <span class="status neutral small" data-tip="{{'Nothing saved for this card: administrators and the managers of a family.' if key in family_cards else 'Nothing saved for this card: administrators only.'}}">Standard rule</span>
        % end
      </td>
      % for g in groups:
      <td class="center"><input type="checkbox" name="{{key}}" value="{{g['id']}}"{{' checked' if g['id'] in allowed[key] else ''}} aria-label="{{i18n.t(label)}} · {{g['name']}}"></td>
      % end
    </tr>
    % end
    % end
  </tbody></table></div>
  <div class="card-body form-actions">
    <button class="btn emphasized" type="submit" name="action" value="save">{{!icon('check')}} Save import permissions</button>
    <button class="btn" type="submit" name="action" value="reset" data-confirm="Go back to the standard rule on every card?">Standard rule on every card</button>
  </div>
</form>
