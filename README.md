# Flowboard — Kanban Workflow Demo

> Sanitized demonstration snapshot: corporate references, original visual assets, internal identifiers, and deployment-specific details were removed or replaced. Sample rules and values are fictional. Some integrations or workflows may require reconfiguration; do not deploy this package as a production system.

Flowboard is a demonstration platform for kanban sizing, card sequencing and shop-floor scheduling. Seven Python microservices behind one gateway, with the data in managed relational database, running on the managed web hosting platform (all seven in one process) or on container hosting platform (one container per service). The data is organised as plant › department › family › area › machine, and each department sees and keeps only its own data. The platform keeps no personal data: access comes only from the groups of the directory service.

Everything (screens, code, database tables/columns, URLs) is in English. The UI uses a neutral visual theme (single-colour accent, dark side menu, white top bar, rounded cards and buttons) in three modes: light, dark and high contrast (the three buttons in the top bar; the choice is remembered, the first visit follows the operating system). The font is "Noto Sans" when installed, otherwise the bundled Noto Sans (SIL OFL). The interface uses a generic geometric application icon; the legal links of the footer are not part of the project: set `FOOTER_LINKS` in `shared/relowisa_shared/platform.py`.

**Full documentation:** [English](docs/DOCUMENTATION.en.md) · [Português](docs/DOCUMENTACAO.pt.md) · [Español](docs/DOCUMENTACION.es.md) · [Deutsch](docs/DOKUMENTATION.de.md)

**Technical documentation (Portuguese):** [requirements and user stories](docs/tecnica/REQUISITOS.md) · [architecture (C4)](docs/tecnica/ARQUITETURA.md) · [deployment](docs/tecnica/DEPLOY.md) · [MySQL](docs/tecnica/MYSQL.md) · [quality and tests](docs/tecnica/QUALIDADE.md)

## Architecture

Only the gateway is public: it reads the groups of the signed-in account once (identity service), sends the request to the service of the path with the principal signed with HMAC-SHA256 (`RELOWISA_INTERNAL_SECRET`, valid for 5 minutes), and every service checks the signature before its own access rules.

| Service | Owns | Paths | Database (per-service mode) |
|---|---|---|---|
| `gateway` | Entry point: static files, `/health`, sign-in header, routing by path, security headers, request journal | everything (forwards); `/internal/*` is refused | none |
| `identity` | Groups, screen access, filters, plants, departments, families and MRP controllers, import permissions, settings, system parameters, simulation of a group; the access policy of every service (no users: access only by AD group) | `/admin/*`, `/plant`, `/departments` | `relowisa_identity` |
| `planning` | Master data, SAP imports, bill of materials, kanban calculation, machine distribution, sequencing, schedule, virtual boxes, timeline, requirements indicator | `/materials`, `/machines`, `/calculations`, `/sequencing`, `/schedule`, `/bom`, `/imports`, … (every path no other service owns) | `relowisa_planning` |
| `production` | OEE sheets, piece goals, areas, production indicators, shift simulator, TV panel, indicator carousels, OEE history and SAP confirmations | `/oee/*`, `/areas`, `/indicators/*`, `/admin/carousels`, `/admin/machine-processes`, `/imports/oee-history`, `/imports/process-goals`, `/imports/confirmations` | `relowisa_production` |
| `activity` | Audit log and run log (terminal) without personal data, daily retention | `/audit`, `/admin/terminal` | `relowisa_activity` |
| `assistant` | Rex, the help assistant: step guides in 4 languages and passages of the documentation; nothing leaves the program | `/assistant` | none |
| `portal` | Home, tabs, about, language, error page, database overview and read-only SQL console (asks each service for its own database) | `/`, `/tabs`, `/about`, `/language`, `/database`, `/query` | none |

Code rules, checked by the tests: one responsibility per module (`api`, `services`, `domain`, `repositories`, `readers`, `presenters`, `clients`, `views`); no state shared between requests in function attributes, `global` statements or module-level containers that change (request state lives in the WSGI `environ`, process caches are objects with a lock); no SQL on the tables of another service; no comments or docstrings in Python, templates, JavaScript or CSS.

## Layout

```text
services/<name>/                      gateway, identity, planning, production, activity, assistant, portal
services/<name>/wsgi.py               gunicorn entry point of the service
services/<name>/<name>_service/       app.py (composition root), api/, services/, domain/, repositories/,
                                      readers/, presenters/, clients/, views/, schema.py
shared/relowisa_shared/               db (MySQL with the sqlite3 interface), security, http (signed internal client),
                                      web (page frame, guard, static files), i18n, timekeeping, spreadsheets, events,
                                      parameters (catalogue, kinds and values of the system parameters)
tools/database_split/                 moves the tables of one database into the databases of the services, or prepares one shared database
tools/dev_server/                     the seven services in one process, for development
tools/web_app/, wsgi.py               the seven services in one process for the managed web hosting platform
deploy/mysql/init.sql                 the four databases of the local Compose
Dockerfile, docker-compose.yml        one image per service (build argument SERVICE)
gunicorn.conf.py                      1 process, RELOWISA_THREADS threads, 600 s timeout, 64 KB headers
tests/                                unit, integration (through the real gateway) and JavaScript tests
```

## Run

```bash
cp .env.example .env                  # change the passwords and RELOWISA_INTERNAL_SECRET
docker compose up -d --build --wait   # http://localhost:8000, MySQL 8.4 with one database per service
```

Without Docker (the seven services in one process, every service on the database of `MYSQL_DATABASE`):

```bash
pip install -r requirements.txt
MYSQL_HOST=127.0.0.1 MYSQL_DATABASE=relowisa_dev MYSQL_USER=relo MYSQL_PASSWORD=relo MYSQL_SSL=0 python -m tools.dev_server   # http://127.0.0.1:8000
```

**managed web hosting platform** (zip deployment, one process): zip the **contents** of the project folder (`wsgi.py`, `gunicorn.conf.py` and `requirements.txt` at the root of the zip) and use the startup command `gunicorn -c gunicorn.conf.py wsgi:app`. The root `wsgi.py` builds the seven services in one process (`tools/web_app`), with the same signed calls and access rules, on the database of `MYSQL_DATABASE`; the database password comes from cloud provider Key Vault as a Key Vault reference. Step by step: [DEPLOY.md](docs/tecnica/DEPLOY.md), section 4.

**container hosting platform:** one image per service (`docker build --build-arg SERVICE=<name> .`), gunicorn with 1 process and 8 threads on port 8000, the gateway with external ingress and built-in Entra ID authentication, the other six with internal ingress. Step by step: [DEPLOY.md](docs/tecnica/DEPLOY.md), section 5.

Main environment variables: `MYSQL_HOST`, `MYSQL_DATABASE`, `MYSQL_USER`, `MYSQL_PASSWORD`, `MYSQL_SSL_CA` (identity, planning, production, activity), `RELOWISA_AUTH` (`off`/`dev`/`azure`), `RELOWISA_GROUP_IDS` (identity), `RELOWISA_TRUST_HEADER=1` (gateway, with the built-in authentication of cloud provider), `RELOWISA_THREADS`; with separate containers also `RELOWISA_INTERNAL_SECRET` (every service, the same value) and `RELOWISA_<SERVICE>_URL`. The full table is in [DEPLOY.md](docs/tecnica/DEPLOY.md), section 6.

## Database (managed relational database)

* `relowisa_shared.db` gives the services the `sqlite3` interface on top of PyMySQL (pool, TLS, one statement translation cached per statement: dates, `INSERT OR REPLACE`, `ON CONFLICT`, `PRAGMA table_info`, `sqlite_master`, keys of text columns, reserved words) and turns MySQL errors into `sqlite3` errors. Database collation `utf8mb4_0900_as_cs`.
* Server `db.example.internal`. **Shared mode** (Web App): one database per environment (`relowisa_prd`, `relowisa_dev`) used by every service; table names never repeat. **Per-service mode** (Container Apps): one database and one user per data service (`relowisa_prd_identity`, `relowisa_prd_planning`, `relowisa_prd_production`, `relowisa_prd_activity`). Each service creates its own tables on start and never touches the tables of another service.
* `python -m tools.database_split --source <database>` shows the plan; `--mode shared --apply` prepares one shared database and `--mode split --apply` copies every table to the database of its service inside the same server. Step by step: [MYSQL.md](docs/tecnica/MYSQL.md), section 4.
* Every connection uses TLS with the server certificate and host name checked; a new connection without TLS is refused (`Ssl_version`). cloud provider encrypts data, backups and logs at rest (AES-256).
* The month of the OEE history can be loaded from a `.db` file on `/imports` (production service): it is read, the rows go into MySQL and the file is deleted.

## Tests

* **Backend:** `MYSQL_HOST=… MYSQL_USER=… MYSQL_PASSWORD=… python tests/run_tests.py` (every test file in its own process and its own database `relowisa_t_*`, dropped after it; coverage in `coverage/coverage.xml`, fails under 75 %). The integration tests run all services in one process behind the real gateway (`tests/support/stack.py`), so each request goes through the same routing, signature and access checks as in production. `tests/unit/test_code_rules.py` and `tests/unit/test_table_ownership.py` enforce the code rules and the table ownership.
* **Frontend:** `npm ci && npm run coverage` (jsdom + c8, fails under 25 %).
* **CI:** `.github/workflows/ci.yml` (backend on MySQL 8.4, frontend, Ruff and Bandit, the seven services in Docker Compose, SonarCloud); static analysis: `sonar-project.properties`, `pyproject.toml`.

## Access control

On cloud provider the gateway is protected by the built-in authentication of the App Service (or of Container Apps), single tenant, and the platform reads only the Example Identity Provider group claims: `DEMO_PLATFORM_ADMIN` (everything), `DEMO_FAMILY_ALPHA` / `_DISCS` / `_HOUSING` / `_PLATES` / `_SHAFTS` (everything of its own family, other families read-only) and `DEMO_OPERATORS` (fill the OEE sheets). A group is recognised by the Object ID of the AD group (`RELOWISA_GROUP_IDS` = `NAME=object id;...` for the built-in groups). Health check path: `/health`. Locally, without cloud provider, there is no login and everybody is administrator.

Super administrators manage groups, departments, screen access (none/view/edit), filter restrictions per field, plants, import permissions, the finished-material rule, the system parameters, the indicator carousels and settings on **`/admin`**, without a deployment. AD group codes that reach the sign-in without a matching group appear on *Administration › Groups* (code and last day only) with a one-click link.

The bill of materials is built from the SAP tables loaded on `/imports` (MAPL, PLKO, PLAS, PLMZ, STPO, optional MAST, PLPO, CRHD). RELOWISA is only the web platform.

## Departments

- Plant › department › family › area › machine, all created on screen (*Administration › Departments and families*, Areas, Machines): a new plant, department, family or MRP controller needs no code change. The family lists show only the registered families.
- The department of a record: material by family, then MRP controller, then the default department; loop by family, then its controllers; machine by its own field, then area, then loop; area by its own field, then family; MD04 line by MRP controller; LQUA line by material. Rules in `relowisa_shared/security/departments.py` (`DepartmentView`) and `Policy.department_of`.
- AD groups get departments (or *All departments*); the departments of the marked families come along, and *Manages all families of its departments* makes the group the department manager. Members see only their departments on every screen, indicator and filter list, and only members change the records of the department. The **Departments** page (`/departments`) shows the tree.
- Imports per department: a department group replaces only the lines of its MRP controllers (MD04) and the stock of its materials (LQUA); a family manager replaces only the rows of its families and of their BoM components; the administrator replaces the whole table.

## No personal data

- No name, sign-in, e-mail, EDV, IP address or per-person setting is stored or shown. Access comes only from the groups (screen access, filters, plants and departments per group; simulation by group).
- Areas have no people; the OEE sheet keeps the Process and the number of people per role. Notes, boxes, *Produced* marks, NPK rules, devices, ramp arrangements and imports keep only the date and time; whoever may change a screen may change or delete its notes and undo a box receipt.
- The audit log keeps when, method, path and result; the run log keeps no user and masks e-mail addresses (`relowisa_shared.privacy.scrub`). AD group codes that match no group are kept as code and last day only (`directory_codes_seen`).
- SAP imports drop the user fields (`AENAM*`, `ERNAM`, `ANNAM`, `USNAM`, `UNAME`, `VERAN`).
- On every start each service checks its database and erases any personal data it finds (`forget_people` in each `schema.py`). The free text of notes is the only place where somebody could type a name.

## Pages

| URL | Page | Service |
|---|---|---|
| `/materials`, `/machines`, `/loops`, `/parameters` | Master data (create, edit, delete; materials also import/export Excel) | planning |
| `/departments` | Plant › department › family tree with loops, areas, machines and MRP controllers | identity |
| `/pot-calendar/<machine>/<loop>/<month>` | Production calendar of a machine | planning |
| `/calculations` | Kanban calculation per loop or machine, with the BoM below each material | planning |
| `/sequencing` | Kanban card ramp ordered by delivery need | planning |
| `/timeline` | Demand matrix per material and day (overdue columns, date filter, detail pop-up with notes) | planning |
| `/schedule` | Shop-floor schedule by MRP controller (finished material only), with notes and *Produced* marks | planning |
| `/schedule/boxes`, `/schedule/receiving` | Virtual boxes with serial number and Code 128 label; box receiving | planning |
| `/bom` | Bill of materials built from the SAP routing tables, with operations and work centers | planning |
| `/material/<code>` | Material details: registered data, stock, demand, routings, operations, components, where used | planning |
| `/work-centers`, `/work-centers/<code>` | Work centers (CRHD) and the operations that use them | planning |
| `/materials/missing-descriptions` | Materials without a description, with Excel export | planning |
| `/machine-sizes`, `/machine-sizes/<machine>/setup` | Nominal sizes each machine can run and the setup time of every size change | planning |
| `/stock`, `/requirements`, `/requirements-calendar` | SAP warehouse stock, MRP requirements and their calendar | planning |
| `/sap-kanbans`, `/sap-kanbans/export.xlsx`, `/imports/pkhd`, `/imports/pkps` | Kanbans parametrized in SAP (PKHD/PKPS) compared with the calculated kanbans | planning |
| `/imports` | Single page for every Excel load, with last-load status and a log | planning (the OEE history, process goals and confirmations cards: production) |
| `/indicators/requirements` | SAP requirements (backlog, weeks, stock vs min/max) | planning |
| `/indicators`, `/indicators/setup`, `/indicators/monthly`, `/indicators/confirmations` | Production indicators: OEE dials (one total dial per process) and good-pieces dials, goals (one bar and one goal line per process, never added up; one process stacks the shifts with the good pieces inside each colour and the share of the day goal in the tooltip), setup, slot × machine pivot, SAP confirmations (MSEG) vs OEE | production |
| `/indicators/tv`, `/indicators/tv/stamp` | TV panel: the production dials and chart on the full screen, updated in place when the OEE data changes, keeping the filter | production |
| `/indicators/shifts` | Shift simulator: per process and production day, good pieces, OEE, goal, SAP demand and capacity at the OEE limit; the pieces of the removed shifts go to the shifts ticked in Receives pieces (or the other shifts of the process) in proportion to their slack, converted by the cycle time of each MAE, with the shortfall and the OEE needed | production |
| `/indicators/carousels`, `/indicators/carousel/<id>`, `/indicators/carousel/<id>/stamp` | Indicator carousels for the TVs: slides with their own indicator, area, period, filters and time, turning by themselves and updated in place when the OEE data changes | production |
| `/oee`, `/oee/<machine>/<YYYY-MM-DD>`, `/oee/settings` | Shop-floor OEE sheets: slots per shift, up to 5 part numbers per slot (system parameter), stops and losses, live target/OEE; month overview, Excel export, slot and reason settings | production |
| `/oee/goals`, `/oee/goals/import` | Piece goals: the daily goal of good pieces of each area | production |
| `/areas` | Areas (the process of the OEE sheets) | production |
| `/audit` | Audit log and retention (administrators) | activity |
| `/assistant` | Rex, the help assistant behind the round button of every page | assistant |
| `/database`, `/query` | Database of each service (tables, rows, size, encryption) and read-only SQL SELECT console | portal |
| `/admin`, `/admin/groups`, `/admin/departments`, `/admin/screens`, `/admin/filters`, `/admin/imports`, `/admin/plants`, `/admin/links`, `/admin/settings`, `/admin/simulate`, `/admin/schedule-boxes`, `/admin/schedule-type`, `/admin/parameters` | Administration (super administrators), with the system parameters | identity |
| `/admin/terminal`, `/admin/needs-families`, `/admin/finished-materials`, `/admin/machine-processes`, `/admin/carousels` | Run log, families of the requirements indicator, rule of the finished material, processes of the machines, indicator carousels | activity, planning, planning, production, production |

## Excel imports

* Demand is never imported on the Materials page. The demand sync (`planning_service/services/demand_sync.py`) sums the demand elements (ResOrd, NecDep, SolCnt, OrdCli, SolOpl, PrgRem) of the Requirements per calendar month of the chosen year into `materials.demand_01..12`, creates a material row for every material with demand, and runs after each Requirements import (or with *Update demand from requirements*). Months with no demand at all stay empty instead of zero.
* All sheets are loaded on the **Imports** page only (`/imports`): one card per sheet, one file per load, each with a *Download template* link (`/imports/template/<kind>.xlsx`). Cycle times: columns `Material` and `TC` (minutes per piece, decimal comma accepted) and, optionally, `MAE` (the cycle time of the material on that machine; a material with cycle times per MAE runs only on those machines, and the OEE sheet, indicators, shift simulator, machine distribution and kanban calculation use the time of the MAE).
* Stock (LQUA): `LGNUM, LQNUM, MATNR, WERKS, LGORT, CHARG, BESTQ, GESME, VERME, MEINS, LGTYP, LGPLA` (or the English column names). Requirements (MD04 export): the Portuguese or English MD04 headers; unused columns are ignored. SAP values (MRP element codes such as `OrdCli`, `NecDep`, `PrgRem`) and your own data (loop and material descriptions) are not translated.
* BoM / work centers: one card per table; `MAPL, PLKO, PLAS, PLMZ, STPO` (required) and `PLPO, CRHD` (operations and work centers), optional `MAST` for the materials without routing. Large files are read in the background (`python-calamine`); the progress of each load is kept in the table `import_jobs`, so any thread answers its status. The BoM is rebuilt once the five required tables exist (material → MAPL → routing → PLAS → PLMZ → STPO; only versions valid on the chosen date).
* Descriptions (MAKT), supply areas (PKHD, PVBE, T001L), runners and exotics, OEE and maximum pull, disc series 3X/5X, nominal sizes, the needs indicator estimate (≈ min/max) and the schedule excess are described in the full documentation (`docs/`). Their code is in `services/planning/planning_service/domain/` (`kanban_math.py`, `npk.py`, `disc_series.py`, `nominal_sizes.py`, `supply_areas.py`, `needs_limits.py`, `schedule_lines.py`, …) and `services/production/production_service/domain/` (`oee_sheet.py`, `oee_stats.py`, `indicator_measures.py`).
* Who may load each sheet is set on *Administration › Imports*. Each load by a family or department group replaces only the rows of its scope; the administrator replaces the whole table.

## Shop floor and language

- **Schedule notes** on every Schedule line and on every demand cell of the Timeline, keyed by material and date (`schedule_notes`), with an optional reason.
- **Virtual boxes**: the pieces produced on a line and the pieces covered by the excess go into boxes (one material per box, or several materials with *Put different materials in the same box*); every box gets a serial number that is never repeated (year + yearly 6-digit sequence, reserved in the same transaction, unique index) and a printable label with a Code 128 barcode. *Administration › Boxes by MRP* chooses the MRP controllers that use boxes.
- **OEE sheets** (`/oee`), **Piece goals** (`/oee/goals`) and **Areas** (`/areas`): the Process of the sheet header comes from the area of the machine; the sheet recalculates while typing.
- **TV panel** (`/indicators/tv`): the production indicators on a TV left on 24 hours a day. At the interval of *Administration › System parameters* (10 seconds by default) the page asks for a stamp of the OEE, goal and machine tables (`/indicators/tv/stamp`); when it changes, only the numbers, dials and chart are swapped, without reloading the page or losing the filter, which stays in the address.
- **Indicator carousels** (`/admin/carousels`, `/indicators/carousels`): the administrator builds sequences of slides (full panel, production by day, OEE by machine, good pieces against the goal, OEE by day, losses by machine, time slot by machine, part numbers, production by month, setup per day), each with its area, period, filters and time; the TV turns the slides by itself, swaps the numbers in place when the OEE sheets are filled in (`/indicators/carousel/<id>/stamp`) and reloads the page when the carousel changes.
- **Shift simulator** (`/indicators/shifts`): for the chosen months (by default the 2 complete months before the current one), product line and process, each process shows per production day its good pieces, OEE, goal, SAP demand and capacity at the OEE limit (the higher of the system parameter and the OEE goal of the machine). Ticking shifts in Remove shift moves their good pieces to the shifts ticked in Receives pieces or, without a tick, to the other shifts of the same process, in proportion to their slack, never above the limit; a part with cycle times per MAE only goes to those MAEs and its pieces are converted by the cycle time of the MAE that receives them, and shows what each shift takes, the OEE it needs, the shortfall and the new coverage of the goal and of the demand. Nothing is saved; the page address keeps the simulation. The monthly demand and the cycle times per MAE reach production with the reference copy (`ref_demand`, `ref_cycle_times`).
- **System parameters** (`/admin/parameters`): the business limits, times, lists and words of the screens in 10 sections, with standard values, checks and *Restore the standard values*; a saved value reaches every service within a few seconds with the access policy (`relowisa_shared.parameters`). Secrets, database connection, TLS, sign-in and infrastructure stay in environment variables.
- **Language**: Português (Brasil), Español (España), English (United Kingdom), Deutsch (Deutschland), chosen in the shell bar (cookie `relowisa-lang`). Translations are in `shared/relowisa_shared/i18n/catalog/`.

## Compliance

Audit log, retention and security headers: see `docs/DOCUMENTATION.en.md`, section 23 (page `/audit`, administrators only; setting `RELOWISA_AUDIT_MONTHS` and the run log days in *Administration › Settings*). The activity service purges its own audit and run logs every day. No personal data is kept anywhere (section 24); encryption is described in section 25.
