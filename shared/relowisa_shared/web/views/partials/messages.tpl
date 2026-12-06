% error = error if defined('error') else None
% success = success if defined('success') else None
% details = details if defined('details') else []
% if error:
<div class="strip error" role="alert">{{!icon('alert')}}<div>{{error}}</div></div>
% end
% if success:
<div class="strip success" role="status">{{!icon('check')}}<div>{{success}}
  % if details:
  <ul>
    % for line in details:
    <li>{{line}}</li>
    % end
  </ul>
  % end
</div></div>
% end
