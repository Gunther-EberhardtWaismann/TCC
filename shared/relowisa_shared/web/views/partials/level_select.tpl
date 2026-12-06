<select name="{{name}}" class="level-select lv-{{value or 'inherit'}}" aria-label="Access level">
  <option value="" {{'selected' if not value else ''}}>{{inherit}}</option>
  <option value="none" {{'selected' if value == 'none' else ''}}>No access</option>
  <option value="view" {{'selected' if value == 'view' else ''}}>View</option>
  <option value="edit" {{'selected' if value == 'edit' else ''}}>Edit</option>
</select>
