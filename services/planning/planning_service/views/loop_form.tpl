% rebase('layout', title=('Edit loop' if edit_mode else 'New loop'), active='/loops')
% l = loop
<div class="page-header"><div class="grow"><div class="breadcrumbs"><a href="/loops">Loops</a> › {{'Edit' if edit_mode else 'New'}}</div><h1>{{'Edit loop' if edit_mode else 'New loop'}}</h1></div></div>
% include('partials/messages', error=error)
<form method="post" class="card"><div class="card-body"><div class="form-grid">
  <div class="field"><label for="number">Loop number *</label><input type="number" min="1" id="number" name="number" value="{{l.get('number', '')}}" required>
    % if edit_mode:
    <span class="hint">Changing the number moves its machines, materials and parameters with it.</span>
    % end
    </div>
  <div class="field"><label for="description">Description</label><input type="text" id="description" name="description" value="{{l.get('description') or ''}}" maxlength="200"></div>
  <div class="field"><label for="family">Family</label>
    % options = family_choices()
    % current = (l.get('family') or '').upper()
    % free = current_user().admin or bool(current_user().managed_departments)
    <select id="family" name="family" {{'' if free else 'required'}}>
      % if free:
      <option value="">— (department of the MRP controller)</option>
      % end
      % for f in options:
      <option value="{{f}}" {{'selected' if current == f else ''}}>{{family_label(f)}}</option>
      % end
      % if current and current not in options:
      <option value="{{current}}" selected>{{family_label(current)}}</option>
      % end
    </select><span class="hint">Who manages the loop: the department of this family.</span></div>
  <div class="field"><label for="mrp_controller">MRP controller</label><input type="text" id="mrp_controller" name="mrp_controller" value="{{l.get('mrp_controller') or ''}}" maxlength="100" list="mrp-list" placeholder="e.g. L12">
    <datalist id="mrp-list">
      % for c in controllers:
      <option value="{{c}}">
      % end
    </datalist><span class="hint">The materials of this family and MRP controller are distributed over the machines of the loops that have both (separate several with commas).</span></div>
  <div class="field"><label for="owner">Owner</label><input type="text" id="owner" name="owner" value="{{l.get('owner') or ''}}" maxlength="100"><span class="hint">Team or role in charge. Do not type a person's name.</span></div>
</div>
<div class="form-actions"><button class="btn emphasized" type="submit">{{!icon('check')}} Save</button><a class="btn" href="/loops">Cancel</a></div></div></form>
