<div class="card ind-chart" id="production-chart"><div class="card-header"><h3>Production by process and machine</h3><span class="legend">
  % if per_process:
  % for name, slot in process_legend:
  % if name == '—':
  <span class="lg"><i class="sw s{{slot}}"></i>—</span>
  % else:
  <span class="lg" data-f="process:{{name}}"><i class="sw s{{slot}}"></i>{{name}}</span>
  % end
  % end
  <span class="lg"><i class="sw ch-nc"></i>Non-conforming</span>
  % for name, slot in goal_lines:
  <span class="lg"><i class="sw-line s{{slot}}"></i><span>Goal</span> {{name}}</span>
  % end
  % else:
  % for name, slot in shift_legend:
  <span class="lg"><i class="sw s{{slot}}"></i>{{name}}</span>
  % end
  <span class="lg"><i class="sw ch-nc"></i>Non-conforming</span>
  % if goal_line:
  <span class="lg"><i class="sw-line"></i>Goal</span>
  % end
  % end
  </span></div>
  <div class="card-body">{{!combo}}
  % if not get('tv'):
  % if per_process:
  <div class="small muted">One bar per process in the color of the process, with the non-conforming pieces in the narrow bar beside it. The dashed line in the same color is the goal of the process. Pieces and goals of different processes are not added up.</div>
  % else:
  <div class="small muted">Good pieces by shift, with the total at the top of each bar; the narrow bar is the non-conforming pieces.</div>
  % end
  % end
  % if not per_process and process_count > process_limit:
  <div class="small muted">More than {{process_limit}} processes in the selection: the chart adds up their pieces. Choose up to {{process_limit}} processes in the filter to see one bar and one goal line per process.</div>
  % end
  </div></div>
