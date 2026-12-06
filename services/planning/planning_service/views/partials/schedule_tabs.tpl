% tabs = [('/schedule', 'Schedule'), ('/schedule/boxes', 'Virtual boxes'), ('/schedule/receiving', 'Box receiving')]
% boxes_on = get('boxes_on', True)
% shown = [(url, label) for url, label in tabs if can('GET', url) and (boxes_on or url == '/schedule')]
% if len(shown) > 1:
<div class="tabs" role="tablist" aria-label="Schedule tabs">
  % for url, label in shown:
  <a class="tab {{'active' if url == current else ''}}" role="tab" aria-selected="{{'true' if url == current else 'false'}}" href="{{url}}{{('?mrp=' + url_quote(controller)) if controller else ''}}">{{label}}</a>
  % end
</div>
% end
