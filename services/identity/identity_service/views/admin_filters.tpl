% rebase('layout', title='Filters per field', active='/admin')
% subject = (edit['subject'] if edit else request.query.get('subject', ''))
% chosen = set(edit['values']) if edit else set()
<div class="page-header"><div class="grow"><h1>Filters per field</h1><div class="sub">Limit the values a group may use in a filter field, on every screen or on one screen. The pages and the lists show only those values (also in the Excel exports), and the filter can be hidden. Without a restriction everybody uses every value. Between groups the values add up.</div></div></div>
% include('partials/admin_tabs')
<div class="card"><div class="card-header"><strong>{{'Change the restriction' if edit else 'New restriction'}}</strong></div><div class="card-body">
  <form method="get" action="/admin/filters" class="form-grid" style="align-items:flex-end">
    % if subject:
    <input type="hidden" name="subject" value="{{subject}}">
    % end
    <div class="field"><label for="f-field">Field</label><select id="f-field" name="field" onchange="this.form.submit()">
      % for key in field_order:
      <option value="{{key}}" {{'selected' if key == field else ''}}>{{fields[key][0]}}</option>
      % end
    </select></div>
    <noscript><div class="field"><button class="btn" type="submit">Show the values</button></div></noscript>
  </form>
  <form method="post" action="/admin/filters">
    <input type="hidden" name="field" value="{{field}}">
    <div class="form-grid">
      <div class="field"><label for="f-subject">Group</label><select id="f-subject" name="subject" required>
        <option value="">—</option>
        % for g in groups:
        % if not g['superadmin']:
        <option value="g:{{g['id']}}" {{'selected' if subject == 'g:%d' % g['id'] else ''}}>{{g['name']}}</option>
        % end
        % end
      </select></div>
      <div class="field"><label for="f-screen">Screen</label><select id="f-screen" name="screen">
        <option value="">All screens</option>
        % for group, items in screens:
        <optgroup label="{{group}}">
          % for label, key in items:
          <option value="{{key}}" {{'selected' if edit and edit['screen'] == key else ''}}>{{label}}</option>
          % end
        </optgroup>
        % end
      </select></div>
      <div class="field"><label for="f-values">Allowed values ({{fields[field][0]}})</label>
        <select id="f-values" name="values" multiple data-empty="All" size="8">
          % for v in sorted(set(options.get(field, [])) | chosen):
          <option value="{{v}}" {{'selected' if v in chosen else ''}}>{{v}}</option>
          % end
        </select></div>
      <div class="field"><label for="f-extra">Other values (separated by commas)</label><input type="text" id="f-extra" name="extra" maxlength="2000"></div>
    </div>
    <div class="check-row"><label><input type="checkbox" name="hidden" value="1" {{'checked' if edit and not edit['visible'] else ''}}> Hide this filter on the pages</label></div>
    <div class="small muted">No value chosen = every value may be used (useful to only hide the filter).</div>
    <div class="form-actions"><button class="btn emphasized" type="submit">{{!icon('check')}} Save restriction</button>
      % if edit:
      <a class="btn" href="/admin/filters">Cancel</a>
      % end
    </div>
  </form>
</div></div>
<div class="card"><div class="table-wrap"><table class="data">
  <thead><tr><th>Field</th><th>Screen</th><th>Group</th><th>Allowed values</th><th>Shown</th><th></th></tr></thead><tbody>
  % for r in grants:
  <tr><td>{{fields[r['field']][0] if r['field'] in fields else r['field']}}</td>
    <td>{{screen_label(r['screen']) if r['screen'] else 'All screens'}}</td>
    <td><strong>{{r['subject_label']}}</strong></td>
    <td class="small">{{', '.join(r['values']) if r['values'] else 'All'}}</td>
    <td>{{'Yes' if r['visible'] else 'No'}}</td>
    <td class="actions-cell"><a class="btn sm transparent icon-only" href="/admin/filters?edit={{r['id']}}" title="Edit" aria-label="Edit">{{!icon('edit')}}</a>
      <form class="inline" method="post" action="/admin/filters" data-confirm="Delete this restriction?" data-confirm-ok="Delete" data-danger><input type="hidden" name="action" value="delete"><input type="hidden" name="id" value="{{r['id']}}">
      <button class="btn sm transparent negative icon-only" title="Delete" aria-label="Delete">{{!icon('trash')}}</button></form></td></tr>
  % end
  % if not grants:
  <tr><td colspan="6" class="muted">No restriction yet: everybody uses every value.</td></tr>
  % end
  </tbody></table></div></div>
