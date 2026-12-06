% py, pm = (year, month - 1) if month > 1 else (year - 1, 12)
% ny, nm = (year, month + 1) if month < 12 else (year + 1, 1)
<div class="field"><span class="lbl">Period</span>
  <span class="actions" style="flex-wrap:nowrap">
    <a class="btn icon-only" href="?{{qs}}year={{py}}&month={{pm}}" aria-label="Previous month" title="Previous month"><svg class="icon" style="transform:rotate(90deg)"><use href="#i-chevron"></use></svg></a>
    <select name="month" aria-label="Month" style="width:auto">
      % for i in range(1, 13):
      <option value="{{i}}" {{'selected' if i == month else ''}}>{{config.MONTH_NAMES[i - 1]}}</option>
      % end
    </select>
    <input type="number" name="year" value="{{year}}" min="2000" max="2100" aria-label="Year" style="width:5.5rem">
    <a class="btn icon-only" href="?{{qs}}year={{ny}}&month={{nm}}" aria-label="Next month" title="Next month"><svg class="icon" style="transform:rotate(-90deg)"><use href="#i-chevron"></use></svg></a>
  </span></div>
