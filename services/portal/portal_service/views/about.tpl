% rebase('layout', title='About')
% me = current_user()
% CH, FA, VW, US, NO = ('positive', 'Change'), ('info', 'Own family'), ('neutral', 'View'), ('positive', 'Use'), ('', '—')
<div class="page-header"><div class="grow"><h1>About {{config.APP_NAME}}</h1><div class="sub">{{config.APP_SUBTITLE}}</div></div></div>

<div class="card"><div class="card-header"><h3>Your access</h3></div><div class="card-body">
  % if auth_mode() == 'off':
  <p style="margin:0">Local mode: there is no sign-in and every permission is open.</p>
  % else:
  <p style="margin:0"><span>Access given by your groups</span>
    % for role in role_names():
    <span class="status info">{{role}}</span>
    % end
  </p>
  <p class="small muted" style="margin-bottom:0">The platform does not keep your name, sign-in or e-mail: only the groups of the directory service decide what you can do.</p>
  % end
</div></div>

<div class="card"><div class="card-header"><h3>Groups</h3></div><div class="card-body">
  <p style="margin-top:0">The access is given by the Microsoft security groups. Everybody who is in one of them sees all pages (except the administrator ones); the group decides what can be changed. A person in several groups gets the sum of them.</p>
  <dl class="kv">
    <dt>DEMO_PLATFORM_ADMIN</dt><dd>Administrator: can do everything in the platform.</dd>
    <dt>DEMO_FAMILY_ALPHA</dt><dd>Manages everything of the cylinders: areas, cylinder loops, materials and ramps.</dd>
    <dt>DEMO_FAMILY_GAMMA</dt><dd>The same for the discs.</dd>
    <dt>DEMO_FAMILY_BETA</dt><dd>The same for the housings.</dd>
    <dt>DEMO_FAMILY_DELTA</dt><dd>The same for the plates.</dd>
    <dt>DEMO_FAMILY_EPSILON</dt><dd>The same for the shafts.</dd>
    <dt>DEMO_OPERATORS</dt><dd>Operators: fill in the OEE sheets of the machines.</dd>
  </dl>
</div></div>

<div class="card"><div class="card-header"><h3>Departments</h3></div><div class="card-body">
  <p style="margin:0">The organisation is <strong>Plant › Department › Family › Area › Machine</strong>; loops and materials belong to a family. Each group is tied to departments in Admin › Groups: its members see only the data of those departments (families, loops, machines, areas, MRP controllers, MD04 and LQUA lines, goals and indicators) and change only what belongs to them. A group that manages the department creates and renames its families in <a href="/departments">Departments</a>; the administrators give the MRP controllers to each department.</p>
</div></div>

<div class="card"><div class="card-header"><h3>Encryption</h3></div><div class="card-body">
  <p style="margin:0">Every connection is encrypted with TLS: the browser uses HTTPS and the services reach the MySQL server only over TLS, with the server certificate checked. cloud provider encrypts the disks, backups and logs of the MySQL server with AES-256.</p>
</div></div>

<div class="card"><div class="card-header"><h3>Screens and actions of each group</h3></div><div class="card-body flush">
  <div class="table-wrap"><table class="data"><thead><tr><th>Screen</th><th>Actions</th><th>Administrator</th><th>Family groups</th><th>Operators</th></tr></thead><tbody>
  <%
  rows = [
    ('Home, Indicators, Timeline, Schedule, Bill of materials, Work centers, Warehouse stock, Requirements', 'Look at the data, filter, export the tables.', VW, VW, VW),
    ('Materials', 'Create, edit and delete materials; assign them to machines and loops by nominal size; import cycle times and material attributes.', CH, FA, VW),
    ('Machines', 'Create, edit and delete machines; choose the nominal sizes of each machine and the setup times between them.', CH, FA, VW),
    ('Loops', 'Create, edit and delete loops and choose their family.', CH, FA, VW),
    ('Parameters', 'Capacity parameters and production calendar of each machine and month.', CH, FA, VW),
    ('Calculations', 'Run the kanban calculation of a loop.', CH, FA, VW),
    ('Calculations', 'Change the runner rule.', CH, NO, NO),
    ('Sequencing', 'Rearrange the cards of a ramp by drag and drop and use the kanban mailbox.', CH, FA, VW),
    ('Areas', 'Create areas and assign the machines.', CH, FA, VW),
    ('OEE sheets', 'Fill in, save and clear the daily sheet of a machine.', CH, FA, CH),
    ('Piece goals', 'Set the daily goal of good pieces of each area, day by day or from the goals workbook.', CH, FA, VW),
    ('OEE settings', 'Time slots and texts of the OEE sheet.', CH, NO, NO),
    ('Imports', 'Load cycle times and material attributes.', CH, FA, NO),
    ('Imports', 'Load SAP data (requirements, stock, routings), goals, history and confirmations; rebuild the BoM; update the demand.', CH, NO, NO),
    ('Imports', 'Load MD04 and LQUA of the own department: only the lines of its MRP controllers are replaced.', CH, FA, NO),
    ('Kanbans in SAP', 'Load PKHD and PKPS of the own family and compare the calculated kanbans with SAP.', CH, FA, VW),
    ('Departments', 'See the organisation of the own departments; the group that manages the department creates and renames families.', CH, FA, VW),
    ('Admin › Departments', 'Create departments and families and give the MRP controllers to each department.', CH, NO, NO),
    ('SQL query', 'Run queries on the database.', CH, NO, NO),
    ('Database', 'Download the whole database.', CH, NO, NO),
    ('Rex, help chatbot', 'Ask Rex how to use the system.', US, US, US),
  ]
  %>
  % for screen, actions, a, f, o in rows:
  <tr><td><strong>{{screen}}</strong></td><td>{{actions}}</td>
    % for cell in (a, f, o):
    <td class="nowrap">{{!('<span class="status %s">%s</span>' % cell[:2]) if cell[0] else '—'}}</td>
    % end
  </tr>
  % end
  </tbody></table></div>
  <p class="small muted" style="padding:.75rem 1rem;margin:0">Own family: only what belongs to the families and departments of the group (its materials, loops, machines, areas, ramps and goals). The data of other departments is not shown. What you cannot change is shown greyed out, and the server refuses it anyway.</p>
</div></div>

<div class="card"><div class="card-header"><h3>MRP elements of the demand</h3></div><div class="card-body">
  <dl class="kv">
    <dt>Assembly</dt><dd>{{', '.join(config_assembly)}}</dd>
    <dt>Export</dt><dd>{{', '.join(config_export)}}</dd>
  </dl>
  <p class="small muted" style="margin-bottom:0">Only these elements of the Requirements count as demand: for the monthly demand of the materials, the kanban calculation, the sequencing and the schedule. Supply elements (OrdPla, OrdPro ...) never count.</p>
</div></div>

<h2 class="import-group">Process flows</h2>
<%
flows = [
  ('From the SAP data to the kanban ramp', [
    ('/imports', 'Imports', 'The administrator loads the SAP data: requirements, stock, routings and work centers.'),
    ('/materials', 'Materials', 'The demand of the materials is updated from the Requirements, and each material is assigned to a machine or loop by nominal size.'),
    ('/calculations', 'Calculations', 'The kanban calculation gives the number of cards of each material of the loop, with the setup and OEE losses.'),
    ('/sequencing', 'Sequencing', 'The cards are put in order by the nearest delivery need; the manager adjusts the ramp and the mailbox by drag and drop.'),
    ('/schedule', 'Schedule', 'The shop floor sees what to produce per MRP planner, in assembly and export.'),
  ]),
  ('Setting up a family (family manager)', [
    ('/loops', 'Loops', 'Create the loop of the machine group and choose its family.'),
    ('/machines', 'Machines', 'Create the machines in the loop, with their capacity and OEE base.'),
    ('/machine-sizes', 'Machine sizes', 'Choose which nominal sizes each machine can run and the setup time between sizes.'),
    ('/materials', 'Materials', 'Assign the materials with demand to the machines and loops; fill in the cycle times.'),
    ('/parameters', 'Parameters', 'Set the capacity parameters and the production calendar of the month.'),
    ('/calculations', 'Calculations', 'Run the calculation of the loop and check the cards.'),
  ]),
  ('Daily operation of the ramp', [
    ('/requirements', 'Requirements', 'The administrator loads the new requirements.'),
    ('/sequencing', 'Sequencing', 'The system proposes the order of the cards of each loop.'),
    ('/sequencing', 'Ramp', 'The manager of the family adjusts the sequence; boxes hold up to 5 cards of any nominal size; click a box to see its sequence and set-ups, with the treated and finished parts of the BoM above each card. The summary, the search bar (shortcut /) and the status chips filter the cards of all loops.'),
    ('/sequencing', 'Kanban mailbox', 'Cards that do not fit the 12 boxes of the ramp wait in the mailbox; the last box has the red band.'),
  ]),
  ('OEE of the machines', [
    ('/areas', 'Areas', 'The manager assigns the machines to the area.'),
    ('/oee/goals', 'Piece goals', 'The goal of good pieces of each day of the areas is set (area, year and month), or imported from the goals workbook.'),
    ('/oee', 'OEE sheets', 'The operator fills in the sheet of the machine at each shift; the OEE is calculated as it is typed.'),
    ('/oee', 'Month summary', 'The days of the month and the totals are checked.'),
    ('/indicators', 'Indicators', 'The indicators of production, setup and the month use the sheets.'),
  ]),
  ('Access', [
    ('/about', 'Sign in', 'The user signs in with the Microsoft account.'),
    ('/about', 'Groups', 'The security groups of the user give the role: administrator, family manager or operator.'),
    ('/departments', 'Departments', 'The groups tied to a department see only the data of that department.'),
    ('/about', 'Screens and actions', 'The user sees all pages and changes only what the groups allow.'),
  ]),
]
%>
% for title, steps in flows:
<div class="card"><div class="card-header"><h3>{{title}}</h3></div><div class="card-body">
  <ol class="flow">
    % for url, label, text in steps:
    <li><a href="{{url}}"><strong>{{label}}</strong></a><span>{{text}}</span></li>
    % end
  </ol>
</div></div>
% end
