% selected = selected if defined('selected') else []
% empty = empty if defined('empty') else 'All'
<div class="field">
  <label for="f-{{name}}">{{label}}</label>
  <select id="f-{{name}}" name="{{name}}" multiple data-empty="{{empty}}">
    % for value, text in options:
    <option value="{{value}}" {{'selected' if value in selected else ''}}>{{text}}</option>
    % end
  </select>
</div>
