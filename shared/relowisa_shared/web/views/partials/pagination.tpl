% if pages > 1:
% lo = max(1, page - 2); hi = min(pages, page + 2)
<div class="pager">
  <span class="muted">{{fmt_number(total)}} {{label}} · page {{page}} of {{pages}}</span>
  <span class="pages">
    <a class="btn sm {{'' if page > 1 else 'transparent'}}" {{!'' if page > 1 else 'aria-disabled="true" style="pointer-events:none;opacity:.4"'}} href="?{{base}}page={{max(1, page - 1)}}">Previous</a>
    % if lo > 1:
    <a class="btn sm transparent" href="?{{base}}page=1">1</a>{{!'<span class="muted">…</span>' if lo > 2 else ''}}
    % end
    % for n in range(lo, hi + 1):
    <a class="btn sm {{'emphasized' if n == page else 'transparent'}}" href="?{{base}}page={{n}}" {{!'aria-current="page"' if n == page else ''}}>{{n}}</a>
    % end
    % if hi < pages:
    {{!'<span class="muted">…</span>' if hi < pages - 1 else ''}}<a class="btn sm transparent" href="?{{base}}page={{pages}}">{{pages}}</a>
    % end
    <a class="btn sm {{'' if page < pages else 'transparent'}}" {{!'' if page < pages else 'aria-disabled="true" style="pointer-events:none;opacity:.4"'}} href="?{{base}}page={{min(pages, page + 1)}}">Next</a>
  </span>
</div>
% else:
<div class="pager"><span class="muted">{{fmt_number(total)}} {{label}}</span></div>
% end
