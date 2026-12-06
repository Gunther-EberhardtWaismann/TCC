% rebase('layout', title='Requirements')
% base = query_string(**filters, order_by=order_by, order_dir=order_dir)
% base = (base[1:] + '&') if base else ''
<div class="page-header"><div class="grow"><h1>Requirements</h1><div class="sub">SAP MRP elements (demand and supply). Each import replaces the previous data.</div></div>
  <div class="actions"><a class="btn emphasized" href="/imports#card-requirements">{{!icon('upload')}} Imports</a></div></div>
% include('partials/messages', error=error, success=success)
<form method="get" class="card">
  <input type="hidden" name="order_by" value="{{order_by}}"><input type="hidden" name="order_dir" value="{{order_dir}}">
  <div class="table-wrap"><table class="data"><thead>
    <tr>
    % for key, label in labels:
      % next_dir = 'DESC' if (order_by == key and order_dir == 'ASC') else 'ASC'
      <th class="{{'num' if key in ('net_value', 'quantity', 'stock') else ''}}"><a href="?{{!query_string(**dict(filters, order_by=key, order_dir=next_dir))[1:]}}" style="color:inherit">{{label}} {{'▲' if order_by == key and order_dir == 'ASC' else ('▼' if order_by == key else '')}}</a></th>
    % end
    </tr>
    <tr class="filter-row">
    % for key, label in labels:
      <th><input type="search" name="{{key}}" value="{{filters[key]}}" aria-label="Filter {{label}}"></th>
    % end
    </tr></thead>
    <tbody>
    % for r in rows:
      <tr>
      % for key, label in labels:
        <td class="{{'num' if key in ('net_value', 'quantity', 'stock') else ''}}">{{fmt_number(r[key]) if key in ('net_value', 'quantity', 'stock') else (fmt_date(r[key]) if key in ('mrp_date', 'req_av_date', 'req_delivery_date') else r[key])}}{{!disc_badge(r[key], True) if key == 'material' else ''}}</td>
      % end
      </tr>
    % end
    % if not rows:
      <tr><td colspan="{{len(labels)}}"><div class="empty" style="padding:1.5rem">No requirements match.</div></td></tr>
    % end
    </tbody></table></div>
  <button type="submit" class="sr-only">Apply filters</button>
  % include('partials/pagination', page=page, pages=pages, total=total, base=base, label='rows')
</form>
