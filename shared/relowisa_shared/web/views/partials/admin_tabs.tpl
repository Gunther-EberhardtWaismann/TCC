<div class="tabs admin-tabs" role="tablist">
  % for key, label, url in tabs:
  <a class="tab {{'active' if key == tab else ''}}" role="tab" href="{{url}}" {{!'aria-current="page"' if key == tab else ''}}>{{label}}</a>
  % end
</div>
