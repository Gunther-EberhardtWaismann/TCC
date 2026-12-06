<nav class="top-tabs" id="top-tabs" aria-label="Indicators">
  % for key, label in views:
  <a class="top-tab{{' active' if key == view else ''}}" href="{{'/indicators' + ('' if key == 'production' else '/' + key)}}"{{!' aria-current="page"' if key == view else ''}}>{{label}}</a>
  % end
</nav>
