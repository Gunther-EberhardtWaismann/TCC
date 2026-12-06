% rebase('layout', title=box['serial'])
<div class="page-header no-print"><div class="grow"><h1>Box label</h1><div class="sub">Print and stick it on the box, so that the receiving can find the virtual box by its serial number.</div></div>
  <div class="actions"><a class="btn" href="/schedule/boxes?mrp={{url_quote(box['controller'])}}">{{!icon('back')}} Back</a><button class="btn emphasized" onclick="window.print()">{{!icon('print')}} Print</button></div></div>
<div class="card box-label">
  <svg class="box-label-barcode" width="{{barcode['width'] * 2}}" height="96" viewBox="0 0 {{barcode['width']}} 50" preserveAspectRatio="none" shape-rendering="crispEdges" role="img" aria-label="{{box['serial']}}"><rect width="{{barcode['width']}}" height="50" fill="#fff"/>{{!''.join('<rect x="%d" width="%d" height="50" fill="#000"/>' % bar for bar in barcode['bars'])}}</svg>
  <div class="box-label-serial mono">{{box['serial']}}</div>
  <div class="box-label-grid">
    % if box['mixed']:
    <div><div class="label">Materials</div><div class="value">{{i18n.t('{a} materials', a=fmt_number(len(box['materials'])))}}</div></div>
    % else:
    <div><div class="label">Material</div><div class="value">{{box['material']}}</div><div class="small">{{box['description']}}</div></div>
    % end
    <div><div class="label">Pieces</div><div class="value">{{fmt_number(box['quantity'])}}</div></div>
    <div><div class="label">MRP controller</div><div class="value">{{box['controller']}}</div></div>
    <div><div class="label">Status</div><div class="value">{{box['status_label']}}</div></div>
  </div>
  % if box['mixed']:
  <table class="data"><thead><tr><th>Material</th><th>Date</th><th>Type</th><th class="num">Pieces</th></tr></thead><tbody>
  % for m in box['materials']:
    % for i, l in enumerate(m['lines']):
    <tr>
      % if i == 0:
      <td rowspan="{{len(m['lines'])}}"><strong>{{m['material']}}</strong><div class="small">{{m['description']}}</div><div class="small muted">{{i18n.t('{a} pieces', a=fmt_number(m['quantity']))}}</div></td>
      % end
      <td>{{fmt_date(l['date'])}}</td><td>{{type_labels.get(l['type'], l['type'])}}</td><td class="num">{{fmt_number(l['quantity'])}}</td></tr>
    % end
  % end
  </tbody></table>
  % else:
  <table class="data"><thead><tr><th>Date</th><th>Type</th><th class="num">Pieces</th></tr></thead><tbody>
  % for l in box['lines']:
    <tr><td>{{fmt_date(l['date'])}}</td><td>{{type_labels.get(l['type'], l['type'])}}</td><td class="num">{{fmt_number(l['quantity'])}}</td></tr>
  % end
  </tbody></table>
  % end
  <div class="small muted box-label-foot"><span>Created</span> {{box['created_at']}}</div>
</div>
