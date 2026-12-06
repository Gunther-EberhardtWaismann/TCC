% rebase('layout', title=('Edit material' if edit_mode else 'New material'), active='/materials')
% m = material
<div class="page-header"><div class="grow"><div class="breadcrumbs"><a href="/materials">Materials</a> › {{'Edit' if edit_mode else 'New'}}</div>
  <h1>{{('Edit ' + m.get('material', '')) if edit_mode else 'New material'}}</h1></div></div>
% include('partials/messages', error=error)
<form method="post" class="card"><div class="card-body">
  <div class="form-section" style="margin-top:0">General</div>
  <div class="form-grid">
    <div class="field"><label for="material">Material code *</label><input type="text" id="material" name="material" value="{{m.get('material', '')}}" required maxlength="40" {{'readonly' if edit_mode else ''}}></div>
    <div class="field"><label for="description">Description</label><input type="text" id="description" name="description" value="{{m.get('description', '')}}" maxlength="200"></div>
    <div class="field"><label for="mrp_controller">MRP controller</label><input type="text" id="mrp_controller" name="mrp_controller" value="{{m.get('mrp_controller', '')}}" maxlength="20"></div>
    <div class="field"><label for="family">Family</label>
      % options = family_choices()
      % current = (m.get('family') or '').upper()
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
      </select></div>
    <div class="field"><label for="tn">TN</label><input type="text" id="tn" name="tn" value="{{m.get('tn', '')}}" maxlength="20"></div>
    <div class="field"><label>Machine</label><div class="readonly-value">{{next((mc['code'] + ' (loop ' + str(mc['loop_num']) + ')' for mc in machines if mc['id'] == m.get('machine_id')), '—')}}</div>
      <span class="hint">Given by the automatic distribution (<a href="/allocation">Machine distribution</a>).</span></div>
  </div>
  <div class="form-section">Production</div>
  <div class="form-grid">
    <div class="field"><label for="cycle_time">Cycle time (min/piece)</label><input type="number" step="any" min="0" id="cycle_time" name="cycle_time" value="{{m.get('cycle_time', 0)}}"></div>
    <div class="field"><label for="pieces_per_cart">Pieces per cart</label><input type="number" min="1" id="pieces_per_cart" name="pieces_per_cart" value="{{m.get('pieces_per_cart', 1)}}"></div>
    <div class="field"><label for="lot_size">Lot size</label><input type="number" min="1" id="lot_size" name="lot_size" value="{{m.get('lot_size') or 1}}"></div>
    <div class="field"><div class="check-row"><label><input type="checkbox" name="npk_manual" value="1" {{'checked' if m.get('npk_manual') else ''}}> Own NPK and lot size</label></div>
      <span class="hint">Ticked: the <a href="/npk-rules">NPK and lot size rules</a> never change this material. Not ticked: a matching rule overwrites the two values.</span></div>
    <div class="field"><label for="machined_stock">Machined stock</label><input type="number" min="0" id="machined_stock" name="machined_stock" value="{{m.get('machined_stock', 0)}}"></div>
    <div class="field"><label for="treated_stock">Treated stock</label><input type="number" min="0" id="treated_stock" name="treated_stock" value="{{m.get('treated_stock', 0)}}"></div>
  </div>
  <div class="form-section">Cycle time per MAE</div>
  <p class="hint mct-hint">When the part has a cycle time per MAE, it runs only on these MAEs, each with its own time: OEE sheet, indicators, shift simulator, machine distribution and kanban calculation use the time of the MAE. Without a cycle time per MAE, the cycle time above applies on any MAE.</p>
  <div class="table-wrap mct-wrap"><table class="data mct-table">
    <thead><tr><th>MAE</th><th class="num">Cycle time (min/piece)</th><th>Remove</th></tr></thead>
    <tbody>
    % for i, row in enumerate(cycle_rows):
    % if row['editable']:
    <tr><td><select id="mct-m-{{i}}" name="mct_machine_{{i}}" aria-label="MAE">
        <option value="">—</option>
        % for mc in machines:
        <option value="{{mc['id']}}" {{'selected' if mc['id'] == row['machine_id'] else ''}} translate="no">{{mc['code']}}</option>
        % end
      </select></td>
      <td class="num"><input type="number" step="any" min="0" id="mct-t-{{i}}" name="mct_time_{{i}}" value="{{row['cycle_time'] if row['cycle_time'] else ''}}" aria-label="Cycle time (min/piece)"></td>
      <td>
        % if row['machine_id']:
        <label class="check-row"><input type="checkbox" name="mct_drop_{{i}}" value="1"><span class="sr-only">Remove this cycle time</span></label>
        % end
      </td></tr>
    % else:
    <tr><td translate="no">{{row['code']}}</td><td class="num">{{fmt_number(row['cycle_time'], 2)}}</td><td class="small muted">MAE of another department</td></tr>
    % end
    % end
    </tbody>
  </table></div>
  <div class="form-actions"><button class="btn emphasized" type="submit">{{!icon('check')}} Save</button><a class="btn" href="/materials">Cancel</a></div>
</div></form>
