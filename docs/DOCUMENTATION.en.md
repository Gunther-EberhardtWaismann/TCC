# RELOWISA — Documentation (English)

🌐 **Languages:** [English](DOCUMENTATION.en.md) · [Português](DOCUMENTACAO.pt.md) · [Español](DOCUMENTACION.es.md) · [Deutsch](DOKUMENTATION.de.md)

## 1. Overview

RELOWISA is the Flowboard web platform for **kanban management**. It sizes the kanban loops, orders the cards by delivery need, distributes the materials over the machines, schedules the shop floor, tracks the produced boxes, follows OEE and the production indicators and shows them on the shop-floor TVs (TV panel and carousels). The bill of materials (BoM) is built from the imported ERP tables.

- **Technology:** Python with Bottle, seven microservices behind a gateway (section 27) and managed relational database (section 28).
- **Organisation:** Plant › Department › Family › Area › Machine, all registered on screen (section 2).
- **Access:** only through the Example Identity Provider security groups; the platform keeps no personal data (sections 3 and 24).
- **Languages:** Portuguese, English, Spanish and German. Code, tables, columns and URLs are in English.
- **System parameters:** business limits, times, lists and words are set on screen, without changing the code (section 22).

Side menu groups:

| Group | Screens |
|---|---|
| Master data | Departments, Materials, Machines, Machine sizes, NPK and lot size, Devices, Loops, Parameters |
| Shop floor | OEE sheets, Piece goals, Areas, OEE settings |
| Indicators | Production, Setup, Monthly, Requirements, Confirmations |
| Planning | Calculations, Sequencing, Machine distribution, Timeline, Schedule, Bill of materials, Work centers |
| ERP data | Warehouse stock, Requirements, Requirements calendar, ERP kanbans |
| Tools | Imports, SQL query, Audit and retention, Database, About |
| Administration | Super administrators only (section 22) |

## 2. Organisation: plant, department, family, area and machine

Each level is a record kept on screen, with nothing fixed in the code. A new plant, department or family only needs a record.

| Level | Where it is registered |
|---|---|
| Plant | *Administration › Plants* (code, name, active, time zone and default plant) |
| Department | *Administration › Departments and families*; belongs to a plant |
| Family | *Administration › Departments and families* or the **Departments** screen; belongs to a department |
| MRP controller | *Administration › Departments and families*; belongs to a department |
| Area | **Areas**; gets a department or inherits the family's |
| Machine | **Machines**; gets a department or inherits the area's or the loop's |

**Department of each record:**

- Material: the family's; without a family, the MRP controller's; without both, the default department.
- Loop: the family's; otherwise, the one of the loop's MRP controllers.
- Machine: the department chosen on its record; empty, the area's; otherwise, the loop's.
- Area: the department chosen on its record; otherwise, the family's.
- ERP_MD04 line: the MRP controller's. ERP_LQUA line: the registered material's; otherwise, the one of the material's MRP controller in the ERP_MD04.
- MRP controllers without a department and records tied to nothing belong to the default department, chosen by the administrator.

**Departments and families** (`/admin/departments`):

- Departments: create, rename, move to another plant, deactivate, make default and delete. The code has 1 to 20 letters, digits, `-` or `_`. Only a department without families, outside every group and not the default can be deleted.
- Families: create by name (the code comes from the name; repeated names are refused), move to another department, order, deactivate and delete. Only a family no material, loop, area or group uses can be deleted; otherwise, deactivate it.
- MRP controllers: tie to a department (several at once, separated by space, comma or semicolon), move and release. The screen lists the controllers in use in the ERP_MD04 and in the materials that still have no department.

**Departments screen** (`/departments`, in Master data): tree Plant › Department › Family with the loops, areas, machines and MRP controllers of each department and the counts of families, areas, machines and materials. Everyone sees only the departments of their groups. The department manager creates, renames and deactivates the department's families there; deleting a family is left to administrators.

**What each department sees and keeps:** a member of a department group sees only what belongs to that department on every screen, indicator and filter list. Only department members change its materials, cycle times, machines, loops, goals, notes and Schedule marks. Opening a page of another department by its address (material detail, machines and materials of a loop, setup by size, production calendar, OEE sheet, box label) is refused. Administrators and groups with *All departments* see everything. The bill of materials and the work centers are shared ERP master data, read-only for whoever may open the screen.

**Plant in the top bar:** whoever sees more than one plant has a selector next to the language. The lists show the chosen plant, and new records are created in it (or in the only plant of the account, or in the default plant).

## 3. Access and directory service groups

The platform has no sign-in page of its own. The built-in authentication of cloud provider (App Service or Container Apps) signs in with the Microsoft account, and the platform reads only the **security groups** of the Example Identity Provider token. Nothing about the person is stored.

**Built-in groups** (recognised by the Object IDs of the `RELOWISA_GROUP_IDS` setting):

| Group | What it may change |
|---|---|
| `DEMO_PLATFORM_ADMIN` | Everything: imports, database, SQL query, settings, calculation rules, every department and family |
| `DEMO_FAMILY_ALPHA`, `_DISCS`, `_HOUSING`, `_PLATES`, `_SHAFTS` | Everything of its own family: materials, cycle times, machines, loops, parameters, calendars, calculations, ramps, goals, OEE sheets and the family's imports. The other families are read-only |
| `DEMO_OPERATORS` | Fill in the OEE sheets; the rest is read-only |

- Whoever is in no group sees the "No access" page.
- Whoever is in several groups gets the sum of them.
- What cannot be changed appears greyed out, and the server refuses it anyway. A change that no rule mentions belongs to the administrator.
- After a group change in Entra ID, sign out at `/.auth/logout` and sign in again.

**Groups created on the platform** (*Administration › Groups*): the token carries the **Object ID** of each AD group, so a new group is only recognised with the Object ID filled in.

1. Create the security group in Example Identity Provider, add the members and add it under *Enterprise applications › (RELOWISA app) › Users and groups*.
2. Copy the Object ID from *Example Identity Provider › Groups › (group) › Overview*.
3. On *Administration › Groups*, create the group and paste the code into **Object ID of the group in directory service**.

The **AD groups without a link** card lists the AD group codes that reached the sign-in and belong to no group, with the code and the last day only. **Link to the group** ties the code to a group in one click, and the access applies within 15 seconds.

**Powers of a group:** super administrator; departments (one or more, or *All departments*); families it manages; *Manages all families of its departments* (department manager); fill in OEE sheets; plants; screen access; filters per field; import permissions. A group without a department appears as *No department* and its members see no department data.

**cloud provider setup** (once): *Authentication* › Microsoft provider with **Require authentication**; in the app registration, *Token configuration* › **Add groups claim** › *Groups assigned to the application*; under *Enterprise applications › Users and groups*, add the groups; on the app, the setting `RELOWISA_GROUP_IDS` with `NAME=object id` pairs separated by `;`. The path `/health` stays outside the authentication. Step by step in `docs/tecnica/DEPLOY.md`.

**Authentication modes** (`RELOWISA_AUTH`): `azure` (default on cloud provider: requires the built-in authentication and the sign-in header), `dev` (groups from `RELOWISA_DEV_GROUPS`, for tests) and `off` (no sign-in, everybody is administrator; default outside cloud provider, for development only).

## 4. Interface

- **Neutral visual theme:** single-colour accent strip at the top, dark side menu (groups that open and close, icons-only mode), white top bar with the title, language selector, theme buttons, the roles coming from the groups and the Flowboard logo (`shared/relowisa_shared/web/static/img/notify-192.png`). Rounded cards and buttons, messages in a dark bar at the bottom.
- **Themes:** light, dark and high contrast. The choice is kept in the browser; the first visit follows the operating system.
- **Font:** "Noto Sans" when installed; otherwise Noto Sans (SIL Open Font License, in `static/fonts`). Nothing is loaded from the internet.
- **Footer:** the text and the legal links come from *Administration › Settings* or from `FOOTER_TEXT` and `FOOTER_LINKS` in `shared/relowisa_shared/platform.py`.
- **Language:** Português (Brasil), Español (España), English (United Kingdom) and Deutsch (Deutschland), in the cookie `relowisa-lang`; without it the browser language applies. ERP values and your own data (descriptions) are not translated.
- **Date and time:** each plant has its own time zone (default America/Sao_Paulo) and everything is recorded in the local time of the request's plant. The date format is one for the whole system (default DD.MM.YYYY), chosen on *Administration › Settings › Date and time*. Date fields use the platform's own calendar (arrows, Page Up and Page Down, Home, End, Enter, Esc, Alt+↓; accepts 19.11.2026, 19/11/26 or 01122026). Addresses and forms use YYYY-MM-DD.
- **Filters:** lists in the style of the Excel column filter, with search, *Select all*, *Clear* and **OK**. On the indicators, filters refresh only the content, without reloading the page, and the address follows the selection.
- **Charts:** tooltips with the values on hover; clicking an element filters the page (Ctrl/Shift adds items). Tables with headers sortable by click, Enter or space.
- **Dialogs and lists:** confirmations and notices use the site's dialog, with buttons that name the action; for actions that cannot be undone the button is red and the focus starts on cancel. Every choice list and every field with suggestions uses the site menu.
- **Tabs and Back button:** Ctrl+click, middle button or *Open in new tab* opens a platform tab (`/tabs`; **+** or Ctrl+T opens, × or Ctrl+W closes). Every screen except Home has the **Back** button.
- **Static files:** the address of each script and style carries a content stamp (`?v=…`), so the browser never mixes files of different publications.

## 5. Typical workflow

1. Register plants, departments, families and MRP controllers (section 2) and link the AD groups (section 3).
2. On **Imports**, load the ERP BoM tables, MAKT, T001L, PVBE, PKHD, ERP_MD04 and ERP_LQUA (section 6). The BoM, the nominal sizes and the demand are recalculated on their own.
3. Register **machines**, **loops**, **areas**, **machine sizes**, **devices** and the **NPK and lot size rules**; import the cycle times.
4. Set the capacity **parameters** and the **production calendar** of each machine.
5. Check the **Machine distribution**, run the **Calculations** and arrange the cards on **Sequencing**.
6. On the shop floor, use the **Schedule**, the **virtual boxes**, **receiving** and the **OEE sheets**.
7. Follow the **Indicators**.

## 6. Imports

**Imports** (`/imports`) is the only file upload page: one card per file, one file per load. Each card shows what the load does, the last successful load (date, file, rows), the last error and the upload button, and has **Download template** (an .xlsx with the headers, a sample row and the *Instructions* sheet). The history lists every load. Each account sees only the cards it may load.

| Card | Content |
|---|---|
| Requirements (ERP_MD04) | ERP_MD04 export. Required: Material, MRP element, Receipt/Reqmt, Resch./basic finish date and MRP controller; Portuguese or English headers; other columns are ignored. The total row without a material is dropped, quantities lose their sign, ISO dates are read year first and text dates day first |
| Warehouse stock (ERP_LQUA) | `LGNUM, LQNUM, MATNR, WERKS, LGORT, CHARG, BESTQ, GESME, VERME, MEINS, LGTYP, LGPLA` (or the English names) |
| ERP tables | One card per table: `ERP_MAPL, ERP_PLKO, ERP_PLAS, ERP_PLMZ, ERP_STPO` (required), `ERP_PLPO, ERP_CRHD` (operations and work centers), `ERP_MAST`, `MAKT` (descriptions), `T001L` (storage locations), `PVBE` (supply areas). Each load replaces the table's previous one; MAKT is merged |
| PKHD and PKPS | ERP control cycles and kanban cards (sections 8 and 16) |
| Material attributes | Opens a review window before saving |
| Cycle times | Columns `Material` and `TC` (minutes per piece, decimal comma accepted) and, optionally, `MAE`: with MAE the row sets the cycle time of the material on that machine, and a material with cycle times per MAE runs only on those machines |
| OEE history | One SQLite file (.db) per month (section 17) |
| Daily goals per process | Sheet *Metas MAP - Power BI* or *METAS* (section 18) |
| ERP confirmations (ERP_MSEG) | Raw ERP_MSEG extraction (section 21) |

- Large files are read in the background (`python-calamine`); the progress is kept in the table `import_jobs`, so any thread answers the status.
- The bill of materials is rebuilt on its own when a load completes the five required tables.
- The ERP user fields (`AENAM*`, `ERNAM`, `ANNAM`, `USNAM`, `UNAME`, `VERAN`) are dropped before saving.

**What each group replaces:**

| Who imports | What is replaced |
|---|---|
| Administrator or group with *All departments* | The whole table |
| Department group without marked families, or department manager | The rows of its department: ERP_MD04 by the department's MRP controllers, ERP_LQUA by material, the rest by material or machine. Rows of other departments in the file are ignored and counted in the log. The file must bring every controller of the department |
| Family group | Only the rows of the materials of its families and of their BoM components |
| Group without a department | Nothing |

On the material attributes and cycle times imports, rows of materials of another department are refused with the reason. *Administration › Import permissions* sets which groups load each card (section 22).

## 7. Bill of materials (BoM)

The BoM is built only from the imported ERP tables; the platform calls no ERP interface.

- **Path:** material → `ERP_MAPL` → routing (type **N**) → `ERP_PLAS` → `ERP_PLMZ` (operation → item) → `ERP_STPO` (component, quantity and unit; category **L** only). The work center comes from `ERP_PLPO` → `ERP_CRHD`. Inspection plans (type Q) are ignored.
- **Materials without routing:** with **ERP_MAST** (`MATNR, WERKS, STLAN, STLNR, STLAL`) and the full ERP_STPO, the materials without routing ("R" disc, treated and pre-machined parts) are linked to the components of the ERP_MAST list (usage 1 first, then 3, then the lowest alternative), without an operation. Materials with a routing keep the routing links.
- **ERP_MD04 links:** a dependent requirement (NecDep) or reservation (ResOrd) with "PART /order" links the part to the component. These links appear with the **ERP_MD04** mark and without quantity on the bill of materials, the material screen, ERP kanbans and the stock flow.
- **Validity:** only versions valid on the chosen date (default: today) and without a deletion flag count; **Rebuild** with another date shows the BoM of that moment.
- **Screen** (`/bom`): opens empty; search one or more materials (code or words of the description) or choose the disc series. *Top-down* lists parent → components; *Where used* lists where the material is used. 10 trees or 50 relations per page.
- **Descriptions:** registered material > MAKT (Portuguese text; another language only when there is no text at all) > requirements > routing text. `/materials/missing-descriptions` lists what is missing and exports to Excel.
- **Material screen** (`/material/<code>`): registered data, stock (unrestricted and blocked), demand, routings, operations, components and where used. **Work centers** (`/work-centers`): ERP_CRHD work centers and the operations that use them.

## 8. Nominal size, disc series and supply area

**Nominal size.** Valid sizes: 18, 28, 45, 60, 71, 72, 85 and 100.

1. First number after `A10V`, `A10F` or `A10C` (`A10V63 LH` → 60, `A10V O 45 DFR` → 45).
2. Otherwise, the number before the `/` (`A10V O 60/52R` → 60).
3. In A10 descriptions without a result, any valid number of the text.
4. Descriptions with `VNO` or `CNO` use the table 100→85, 63→45, 60→45, 85→60, 45→28, 72→45, 71→45, 28→18, 41→28; without them, 63 counts as 60.
5. Only materials with a routing are classified; one without a size in the description inherits the size of the nearest material above it in the BoM (also through the ERP_MD04 links).

**Disc series (Disc 5X and Disc 3X).** The first number after the "/" of the description decides (`A10V 71/32R` → 3X, `A10VNO 45/52L` → 5X). The series goes down the BoM to the treated, pre-machined and raw material (not to pins, screws and washers) and up to the part without a series made from the disc. A raw material of both series shows `3X/5X`. The badge appears on every screen that shows components; a solid border means the series is written in the description and a dashed border, a series coming from the BoM. Nothing is stored: the series is calculated and kept in memory until the database changes.

**Supply area (production supply area).** Every material with a routing shows the supply area (field `PRVBE`) in a badge next to the nominal size. **PKHD** ties each material to its area (`material_supply_area`), **PVBE** gives the area name, storage location and MRP planner, and **T001L** gives the storage location name. Areas with a kanban cycle come first; two badges are written and the rest becomes `+n`.

## 9. Master data

- **Materials** (`/materials`): description, MRP controller, family, cycle time (min/piece), pieces per card, lot size, monthly demand. Filters by nominal size, supply area, series, machine, loop and MRP controller. Excel export. When editing the material, the **Cycle time per MAE** section keeps one time for each MAE the part runs on: when it is filled in, the part runs only on those MAEs, each with its own time, and the OEE sheet, the indicators, the shift simulator, the machine distribution and the kanban calculation use the time of the MAE; without it, the cycle time of the material applies on any MAE. Rows of MAEs of another department are read-only.
- **Machines** (`/machines`): loop, area, department, base OEE (the machine's OEE goal) and status.
- **Machine sizes** (`/machine-sizes`): the nominal sizes each machine runs, the 3X/5X tags of the disc machines (no tag accepts all) and, on `/machine-sizes/<machine>/setup`, the setup minutes of each size change. Saving redistributes the month's materials over the machines at once.
- **NPK and lot size** (`/npk-rules`): rules per family, optional nominal size and optional subcategory (3X/5X). The most specific rule applies: size + subcategory, size, subcategory, family. The rules are written to the materials on save and before each distribution, calculation and sequencing. A material marked **Own NPK and lot size** is never changed. The lot size cannot be smaller than the NPK.
- **Devices** (`/devices`): family, nominal size, quantity and optional machines. A size runs on at most as many machines as it has free devices; quantity 0 blocks the size; a size without devices is not limited.
- **Loops** (`/loops`): number, description, family and MRP controllers (several, separated by comma).
- **Parameters** (`/parameters`): per machine, loop and month: POT, RT1 to RT6, setup and demand fluctuation. The **OEE (%)** and the **maximum pull** are compiled from the OEE data of the last 3 months (section 17): OEE = good pieces of the slots with a target ÷ sum of the targets; maximum pull per shift and total = the highest number of good pieces in a shift and in a day. A machine without OEE data uses the base OEE.
- **Production calendar** (`/pot-calendar/<machine>/<loop>/<month>`): productive days and minutes of the machine.

## 10. Demand and balance

- **Monthly demand:** the sync sums the MRP elements **ResOrd, NecDep, SolCnt, OrdCli, SolOpl, PrgRem** of the ERP_MD04 per month of the chosen year into `materials.demand_01..12` and creates the material when it does not exist yet. It runs after each ERP_MD04 import or with *Update demand from requirements*. Months without demand stay empty.
- **Finished material:** only finished material enters the calculation, distribution, cards, Schedule and Timeline. The rule is set on *Administration › Finished material* (section 22); the standard rule takes the numbers that start with **90 or 91** (leading letters are ignored) and leaves out the parts whose description marks material in process (UNFINISHED, TRATADO, TREATED, PRÉ-USINADO, PRE MACH&…).
- **Unrestricted stock:** only the quant with an empty *Stock category* (BESTQ) counts; Q, S and R are blocked and left out of every calculation.
- **Balance:** unrestricted stock of the material plus the unrestricted stock of the **treated and pre-machined materials below it in the BoM** (up to 2 levels down, only components with a treated or pre-machined description). The BoM quantity converts the pieces, and a component serving several finished materials of the same calculation is split equally.
- **Net demand:** demand of the evaluated month + backlog (open requirements dated earlier, up to the first day of the evaluated month) − balance. The balance covers the requirements in date order: backlog, lines up to the month, then the month. Only what the balance does not cover is produced.

## 11. Kanban calculation

The **Calculations** screen (`/calculations`) calculates per loop or per machine, following the *Implementation Guideline Consumption Control*. Glossary: **NPK** pieces per card · **TC** cycle time · **POT** planned operating time · **TT** takt time = POT ÷ requirement of the period · **RT** replenishment time · **WA** largest withdrawal within one RTloop.

- **Classification:** Pareto of the planned time (demand × TC): the materials that together take 80 % (70 to 90 %, in *Runner rule*) are Runners, the others Exotics, and without demand it is *No demand*. The minimum share rule (≥ 3 % of the demand) can also be chosen. A runner always has a full NPK card; a material whose net demand is below the NPK becomes Exotic.
- **RTloop** = RT1 + … + RT6, with RT5 = first-piece lead time + (NPK − 1) × TC.
- **RE** = RTloop ÷ (TT × NPK) · **LO** = LS ÷ NPK − 1 (never negative).
- **WA** = largest planned withdrawal within one RTloop (dated demand, productive days only), never below the total maximum pull × productive days of one RTloop × the material's share, limited to the month's demand. **WI** = WA ÷ NPK − RE − LO, never negative.
- **SA1** = RTloop-delta ÷ (TT × NPK), with RTloop-delta = the largest OEE loss accumulated within one RTloop in the history (last 60 days, at least 10, without setup); without history, (1 − OEE) × RTloop. **SA2** = deviation × WA ÷ NPK, with the deviation from the *Demand fluctuation* parameter or the month-to-month deviation (capped at 30 %).
- **K** = RE + LO + WI + SA, rounded up, at least 1. **MAX** = K cards; **MIN** = SA cards (at least 1).
- **Capacity:** usage = (demand × TC + setups) ÷ (POT × OEE). The calculation never plans more than 100 %: demands are reduced proportionally and the screen shows the real requirement.
- **Exotic (MTO):** one card per NPK of demand, without minimum or maximum; if the card would be 70 % full or less, card and lot shrink to the demand.
- **On screen:** columns *Month*, *Backlog*, *Balance*, *WIP* and *Net demand*; below each material, the top-down BoM with the unrestricted stock of each component (in green what entered the balance). A material split between machines shows the fraction. The tooltip of the WA column says whether it came from the plan or from the maximum pull.

## 12. Machine distribution

**Machine distribution** (`/allocation`) distributes the materials over the machines, without manual links.

- **Group:** one family and one MRP controller; the machines are the active ones of the loops of that family with that controller.
- **Capacity:** POT of the month × OEE without setup. **Load:** net demand × cycle time (without TC, the group average). A material with cycle times per MAE goes only to those machines, and the load on each one uses its own time.
- **Placement:** first the materials that fit fewer machines and those with the highest load, on the machine that accepts the nominal size and the subcategory, has a free device, and ends with the lowest usage, counting a setup when the size is new.
- **Split:** when no machine has room for the whole material, the machines with the most free capacity get whole cards (multiples of the NPK); each part counts its setup and appears with the **Split** label.
- **Never above 100 %:** what does not fit appears as "not planned"; every material with a requirement gets at least one card.
- **Covered by the balance:** when the balance covers the whole requirement, the material keeps one machine, without load, setup or device.
- **No machine:** a material no machine accepts appears with the reason.
- The distribution is redone on its own when materials, demand, stock, BoMs, sizes, parameters, the calendar or the finished-material rule change.

## 13. Sequencing

**Sequencing** (`/sequencing`) shows the cards of each family on a production control board. Nothing is calculated before a family is chosen.

- **Need date:** the balance covers the first pieces of the cumulative demand; card *j* is needed on the first date the cumulative demand exceeds `balance + j × NPK`. Cards without a need in the horizon go to the end.
- **Mailbox:** each family has a kanban mailbox at the top; every card starts there and is dragged to the ramp of any machine of the family that accepts the size and the subcategory and has a free device. *Return all cards to the mailbox* clears the month's board.
- **Ramps:** each machine has a ramp of 12 slots (red = MAX, yellow = MIN); each slot holds up to 5 cards. Where the nominal size changes, an orange mark shows the setup in minutes.
- **Card:** miniature of the VDA 4902 card (runner yellow, exotic pink) with the fields of the *Kanban card* sheet. The **(4) Customer** field is the supermarket code, by family and step. Clicking the card opens the drawer with the barcode, need, balance, the RE/LO/WI/SA breakdown and the **BoM down** (up to 4 levels).
- **Navigation:** selection summary, status filters, search (shortcut `/`), *Next out*, arrow keys and Esc. Animations respect the system's reduced-motion request.

## 14. Timeline and Schedule

**Timeline** (`/timeline`): demand per material and day, with the overdue columns. Clicking a date shows only the materials with demand on it; clicking a cell opens the day detail with the notes.

**Schedule** (`/schedule`): per MRP controller, the demands in order of need (overdue first), as *Assembly* (ResOrd, NecDep, SolCnt, OrdCli, SolOpl) or *Export* (PrgRem). The balance covers the first pieces; the rest is *To produce*.

- **Produced:** each line has the produced-quantity field, saved when leaving the field or with Enter. The **Missing** column shows *To produce* − produced; at 0 the line is struck through and leaves the totals. An empty field or 0 removes the mark. The mark is kept for the line (controller, material, date and type) and only goes when the line no longer exists.
- **Excess:** a produced quantity above *To produce* covers the next lines of the same material (by date; on the same day, assembly before export), with the marks "Covered by the excess of …" and "Excess: …".
- **Notes:** each line has notes of up to 2000 characters with an optional reason (raw material shortage, machine down, tool or device, quality, labour, priority changed, other). The note is tied to the material and date and also appears on the Timeline. Whoever may change the Schedule changes or deletes the notes.
- **Type column:** shown only for the controllers marked on *Administration › Type column by MRP*.

## 15. Virtual boxes and receiving

- **Virtual boxes** (`/schedule/boxes`): per material, the lines with pieces to put into boxes (produced on the line, covered by the excess and produced above all demand), minus what is already in boxes. Mark the lines, enter the **pieces per box** and check the preview ("3 boxes (2 × 25 + 1 × 10)"). *Put different materials in the same box* puts the pieces of several materials into the same box. Up to 500 boxes at a time.
- **Serial number:** 10 digits, the year plus a yearly 6-digit sequence (ORDER-DEMO-001), reserved in the same transaction and with a unique index; it never repeats.
- **Label:** Code 128 barcode of the serial number, the number in large type, materials, pieces, MRP controller and lines.
- **Cancel:** a box awaiting receipt can be cancelled; the pieces go back to the remainder.
- **Box receiving** (`/schedule/receiving`): confirms the boxes one by one, several marked or by reading the label with a barcode scanner, with an optional remark. Whoever may confirm a receipt may undo it.
- **Box notes:** the window shows the Schedule notes of the lines of the box's materials and the receiving remark (*Box note*), read-only.
- **Release per controller:** the box tabs appear only for the controllers marked on *Administration › Boxes by MRP* (never saved = all), and the server refuses the actions of the others.
- **Access:** *Administration › Screen access* has the group *Schedule tabs* with a row for notes, virtual boxes and receiving.

## 16. ERP kanbans

**ERP kanbans** (`/ERP-kanbans`) compares the calculated kanbans with the ones parametrized in ERP. **PKHD** brings the control cycles (BEHAZ = number of kanbans, BEHMG = pieces per kanban; categories K and I only) and **PKPS** the cards and their status. The result per material is: same as ERP, add or remove kanbans, change the pieces per kanban, not in ERP or not calculated. Below each material appears the top-down BoM with the components that have a routing. Nothing is compared before a family, loop, supply area or material is chosen. Exports to Excel.

## 17. OEE sheets

**OEE sheets** (`/oee`) replace the OEE spreadsheet per machine and month.

1. Choose the machine and the month and open the day (`/oee/<machine>/<YYYY-MM-DD>`); *Today's sheet* goes straight there.
2. The sheet has the three shifts (3rd, 1st and 2nd) in time slots (default: 22:10–05:05, 05:00–14:48, 14:40–00:09).
3. In each slot: up to five part numbers (number set on *Administration › System parameters*) with good and non-conforming pieces, planned stop and reason, setup, technical and organisational minutes with reason, broken tool and remark. At the end, the number of people per role and shift and the remarks. The Process of the header comes from the machine's area.
4. Each change is saved right after the operator stops typing ("Saved hh:mm:ss"); if the connection fails, the text stays on screen and the save is retried after 5 seconds.

**Calculations:** weighted TC = Σ(TC × pieces) ÷ pieces (without pieces, the simple average of the part numbers) · Target = (slot minutes − planned stop) ÷ weighted TC · OEE = good pieces ÷ target · Performance = 1 − (lost minutes + Σ TC × pieces) ÷ available minutes. A slot with a part number counts even without pieces. Colours: green ≥ 85 %, amber ≥ 60 %, red below (limits of *System parameters › OEE and indicators*). Row, shift total and day indicators are recalculated while typing. The TC of each part number is the one of the MAE of the sheet when the material has cycle times per MAE.

**OEE settings** (`/oee/settings`): slots of each shift (for all machines or for one) and reason lists. The month view shows OEE per shift and day; *Export the month* downloads an Excel file.

**OEE history:** on Imports, one SQLite file (.db) per month with the tables of one row per machine, day, slot and part number (`oee_consolidado_unificado` and `oee_consolidado_<machine>`). Loading a month again replaces the whole month; a file with two months is refused. Repeated rows count once. The file is read, the data goes into MySQL and the file is deleted. A file may have up to 200 MB and 2,000,000 rows.

## 18. Piece goals and areas

- **Areas** (`/areas`): group machines (a machine in at most one area), give the Process and the PDCL to the indicators and the OEE sheet and get a department.
- **Piece goals** (`/oee/goals`): an area's daily goal of good pieces. Choose area, year and month and type each day; *Fill the days* (Monday to Friday, Monday to Saturday, weekend) and *Clear the month* help. An empty day has no goal; 0 is a goal of zero pieces.
- **Import from Excel:** sheet *Metas MAP - Power BI* (Date + one column per area) or *METAS* (Date, Process, Daily goal). Each column is matched to the area by its words, ignoring case and accents; ambiguous or unknown names are saved as written and the log warns. An empty cell does not change the goal.
- The administrator changes every area, the manager only those of their department or family, and operators only read.

## 19. Production indicators

The indicator tabs are in the top bar: Production (Machining), Production (Assembly and Test), Monthly Production, Setup (Assembly), Requirements, Confirmations, Shift simulator, TV panel and Carousels.

- **Production:** cascading filters for month, days, product line (PDCL), process and machine. **OEE by machine** dials (needle on OEE, mark on the machine's base OEE; clicking filters the page), with one weighted **Total** per process before the machines of the process: with two processes in the selection there are two total OEE dials (a process with a single machine has no Total, and the machines without a process share one *Total*) and a **Good pieces** dial against the goal up to yesterday. Daily chart of good pieces with the non-conforming pieces and the dashed goal line linking every day, with today highlighted. Table per part number and Hour × machine matrix with pieces, OEE, setup and losses.
- **One process:** bars stacked by shift, with the good pieces of the shift written inside each colour (when they fit), and the goal line of the process. With the mouse over the colour of a shift, the tooltip shows the good pieces of the shift, the day goal and the **share of the shift** in the day goal (good pieces of the shift ÷ day goal); on a day without a goal, the tooltip says *No goal for this day.* The tooltip of the day also shows the share of each shift and of the total.
- **Several processes in the selection (2 to 6, limit of *System parameters*):** each process has its own bar of good pieces, its own narrow bar of non-conforming pieces and its own dashed goal line, all in the colour of the process; the dial becomes **Good pieces by process**, one per process against its own goal up to yesterday. Pieces and goals of different processes are never added up. The tooltip of each day shows the pieces and the goal of each process.
- **More than 6 processes:** the chart adds up the pieces, the goal line uses the highest goal among the processes of the day (a process without a goal on the day counts 0) and a note asks to choose up to 6 processes in the filter.
- **Monthly:** opens on the page's month; other months come in through the list. Year chart with the daily sums made by the database.
- **Setup (Assembly):** total setup, number of changes and average time per day.
- **Data source:** OEE sheets and imported history; a machine and day with a sheet use only the sheet. The process of each machine comes from its area, from the loaded file or from *Administration › Machines and processes*, which overrides both.
- **TV panel** (`/indicators/tv`): machining or assembly production on the full screen, without the menu, to leave on a TV 24 hours a day. It opens from the **TV panel** button of the production pages, which carries the filter along, or from the top tab. It shows the OEE and good-pieces dials and the chart of the current month.
- **Real time on the panel:** every 10 seconds the panel asks the server whether anything changed in the OEE sheets, the OEE history, the goals, the areas, the machines or the processes; when it did, only the numbers, the dials and the chart are replaced, without reloading the page and without losing the filter. Every 5 minutes, and when the day changes, it refreshes anyway. *Live* shows the time of the last update; without network the numbers stay on the screen, the status changes to *No connection, trying again* and the panel tries again at longer intervals, up to 1 minute.
- **Panel filters and buttons:** **Filters** opens area, product line, process and machine; the filter stays in the page address, so save the page as a favourite in the TV's browser. The buttons go back to Indicators, change the theme and turn on **Full screen**; they and the mouse pointer disappear after 6 seconds without movement. Time and date are those of the plant. Where the browser allows it, the screen does not switch off by itself.
- **TV sign-in:** when the sign-in session expires, the panel reloads the page by itself to sign in again (at most once every 10 minutes). In the TV's browser, answer **Yes** to *Stay signed in?* on the Microsoft sign-in so that this happens without asking for the password.
- **Panel times:** the 10 seconds, 5 minutes, 1 minute, 6 seconds and 10 minutes above and the chart height are the standard values of *Administration › System parameters › TV panel and carousels*; open TVs take the new values at the next update, without anybody touching them.
- **Carousels** (`/indicators/carousels`): the list of the active carousels with their number of slides; **Open the carousel** goes to the TV screen (`/indicators/carousel/<n>`), on the full screen like the TV panel. The slides follow one another, each for its own time, with a bar that shows the time left; the dots at the bottom show the current slide and go to any of them, and **Previous**, **Pause**/**Continue**, **Next** and the arrow keys also change the slide. The numbers are updated as on the TV panel: the page asks the server whether anything changed, swaps the numbers in place and stays on the same slide. When the administrator changes the carousel (slides, order, filters or times), the TV reloads the page by itself. Plant time, *Live*, theme, full screen, hidden pointer and TV sign-in work as on the panel. A slide without data in its period says *No production data for this slide yet* and shows the numbers by itself once the OEE sheets are filled in. Carousels are built on *Administration › Indicator carousels* (section 22).
- **Shift simulator** (`/indicators/shifts`): shows the impact of removing one or more shifts of a machine and how much the other shifts would have to absorb, with the choice of which shifts of which machines take the pieces. Filters: **From the month** and **To the month** (without a choice, the complete months before the current one: 2 by default on *System parameters › Shift simulator*; up to 12 months), product line and process. Each process has its own block, and pieces, goals and OEE of different processes are never added up.
- **Numbers of the process, per production day** (day with production in the process): **Good pieces per day**, **OEE of the process**, **Goal per day** (average of the daily goals of *Piece goals* on the days with a goal), **Demand per day (ERP)** and **Capacity per day**, with how much of the goal and of the demand the capacity covers. The demand is the monthly demand of the ERP requirements (section 10) of the parts made in the process, divided by the production days of each month, or by the days with a goal when they are more (in a month that has not ended yet); a part without production in the period counts for the process of its machine on *Materials*, and the months used appear under the number.
- **Capacity, OEE limit and slack:** the capacity of a shift is what it would make at its **OEE limit** in the hours it already worked: the pieces at 100 % (available time ÷ cycle time, as on the OEE sheet) × OEE limit, or what it already made, when that is more. The OEE limit is the higher of the value on *System parameters › Shift simulator* (85 % by default) and the OEE goal of the machine; the **OEE limit (%)** field changes the limit for the open simulation only. The **slack** is what the shift can still make up to its OEE limit.
- **Removing shifts and choosing who absorbs:** tick **Remove shift** on the rows of the table; several shifts can be removed at once. The good pieces of each removed shift go to the other shifts of the same process with a cycle time, each one in proportion to its slack and never above its OEE limit; slack given to one removed shift is not given again to another. To choose who is responsible, tick **Receives pieces** on the shifts that will absorb: in a process with a ticked shift, only the ticked shifts take the pieces, also those of the same machine as the removed shift, and the others show *Not ticked*; a removed shift takes no pieces. In a process without a ticked shift, **Who absorbs** applies: *Other machines of the process* leaves out the shifts of the same machine and *Every shift of the process* includes them all. What does not fit in the slack is the **shortfall**. A part with cycle times per MAE only goes to the MAEs that have a time for it or already made it in the period, and its pieces are converted by the cycle time of the MAE that receives them: the slack is measured in the time of each shift, and a part no other MAE makes goes into the shortfall.
- **Result of the simulation:** the strip with the *Shifts removed in the simulation* and the *Shifts chosen to absorb*; **Pieces to move per day**, **Absorbed per day** (with the share of the pieces), **Shortfall per day** (also in shifts of production per day and with the pieces no other MAE makes) and **OEE of the shifts that absorb** before → after, with the OEE that every shift able to absorb (the ones ticked in **Receives pieces**, when there are any) would need to absorb everything; good pieces, capacity and the coverage of the goal and of the demand appear as before → after. In the table: shift with the days worked below it, good pieces per day, share of the day goal, OEE, OEE limit, slack per day, the **Remove shift** and **Receives pieces** ticks (removed rows in red and rows ticked to receive in blue), change per day, **OEE needed** (bar with the current OEE, the increase and the mark of the limit) and the **Situation**: *Removed*, *Absorbs*, *At the limit*, *No slack*, *Not ticked*, *Does not make the part*, *Same machine*, *No cycle time* or *No shift*. The chart shows the good pieces per day of each machine by shift, the absorbed pieces on top and the removed ones beside it.
- **Data sources of the simulator:** OEE sheets and imported history (as in the production indicators), *Piece goals*, the OEE goal of the machines and the monthly demand of the ERP requirements. The simulation saves nothing: the page address keeps the filters and the **Remove shift** and **Receives pieces** ticks, and **Clear the simulation** removes them all.

## 20. Requirements indicator

**Indicators › Requirements** (`/indicators/requirements`) has one page per family, set up on *Administration › Families (requirements)* (name, columns, family of the materials, disc series, linked supply area, order, active and AD groups that see it).

- **Columns:** Backlog, CW, CW+1, CW+2 (weeks from Monday to Sunday), stock in the family's storage locations, **Visual** (Below, Within, Above or Exotic) against Minimum and Maximum, and the stock along the OSU1 to OSU4 chain (treated, machined, sawn, raw material), built from the BoM and completed by the ERP_MD04.
- **Minimum and maximum:** from the kanban calculation of each loop in the month of its latest parameter setup (the header says the month); a split material adds its parts. The year and month filters only filter the requirements.
- **No cards in the month:** sum = backlog + rest of the month + 2 following months; average = sum ÷ 3; day = average ÷ 20; minimum = 4 days and maximum = 7 days, rounded up to an even number. Shown with **≈**. Below 5 % of the page sum, the material is Exotic. These numbers are the standard values of *System parameters › Requirements indicator*, which also holds the storage locations of the columns, the positions of the pages and the descriptions and MRP elements left out.
- **Family supply area:** with a supply area, only the materials with a control cycle in it appear.
- **Access:** a family without groups is seen by everyone who opens the indicator; with groups, only by their members.

## 21. Confirmations

**Indicators › Confirmations** (`/indicators/confirmations`) compares the pieces confirmed in ERP (ERP_MSEG) with the OEE good pieces, per machine, day and part number (difference = ERP − OEE), largest differences first. The machine of each ERP_MSEG row comes from the OEE (the machine that recorded the material on the day, otherwise the one that recorded it most, otherwise the registered one); load the OEE history first.

## 22. Administration

**Administration** (`/admin`) is for super administrators only. Every change goes to the audit log and applies without a new publication.

| Tab | Purpose |
|---|---|
| Overview | Groups, plants, rules, latest changes and shortcuts |
| Groups | Built-in and created groups, Object ID, powers, departments, families, plants and *AD groups without a link* (section 3) |
| Departments and families | Departments, families and MRP controllers (section 2) |
| Screen access | Screen × group matrix: Standard, No access, View or Edit |
| Import permissions | Card × group matrix of Imports; without a choice the default rule applies |
| Filters per field | Allowed values and display of each filter (family, storage location, MRP controller, customer, process, product line, loop, machine, MRP element), per screen and group; also applies to exports |
| Families (requirements) | Pages of the requirements indicator (section 20) |
| Machines and processes | Process and PDCL of each machine in the indicators, including those that exist only in the OEE history |
| Finished material | Rule that decides what finished material is (see below) |
| Boxes by MRP | Controllers released for virtual boxes (section 15) |
| Type column by MRP | Controllers that show the Type column (section 14) |
| Plants | Plants, default plant and time zone |
| Plant links | Puts materials, machines, loops and areas in a plant |
| System parameters | Business limits, times, lists and words used by the screens (see below) |
| Indicator carousels | Sequences of indicator slides for the TVs (see below) |
| Terminal | Live run log (section 23) |
| Settings | Top notice, footer, retention, date and time |
| Simulate a group | Shows the platform as the members of a group see it; nothing can be changed until *Stop the simulation* |

**Finished material** (`/admin/finished-materials`): the rule that decides which materials are finished products, used on Calculations, Sequencing, Machine distribution, Timeline and Schedule.

- **Fields:** number prefixes (up to 30, separated by commas), *Ignore the letters at the start of the code* (R902… is read as 902…), other expressions (up to 30, one per line; `*` stands for any characters and `?` for exactly one, with at least two letters or digits), words of material in process (up to 60; upper and lower case and accents do not matter) and the lists of materials always finished and never finished (up to 500 each, with or without the leading letters).
- **Order:** list never finished › list always finished › word of material in process in the description (not finished) › prefix › expression; any other material is not finished.
- **Check a material** explains, with the saved rule, why a code is finished or not; **Known materials** counts the finished ones among the material master and the requirements (ERP_MD04).
- **Save:** wrong values are refused and nothing is saved; the rule needs at least one prefix, expression or material always finished. After saving, the screen lists the materials that became finished and those that stopped being finished, and the distribution and the calculations use the new rule at once.
- **Standard rule,** while no rule has been saved: prefixes 90 and 91, leading letters ignored and the words of material in process (UNFINISH, TRATAD, TREATED, PRÉ-USINAD, PRE MACH, MACH&…).

**System parameters** (`/admin/parameters`): the business values used by the screens (limits, times, lists and words) are changed here, without editing the code or publishing a new version. The overview shows the 10 sections, how many parameters each has and how many have a value of their own.

| Section | What it sets |
|---|---|
| Kanban calculation | Share of the Define class, accepted Pareto range, days of OEE history, largest demand deviation, working days without a calendar, nominal capacity and OEE of a machine without its own value, and POT and RT1 to RT6 proposed for new parameters |
| Requirements indicator | Months, days and limits of the estimate (≈), MRP elements that are not demand, descriptions left out, storage locations of the columns and of the raw material, positions of the Painting, valves, A2F motors and A10 pumps pages, slices of the pie chart and rows of the side list |
| Schedule, notes and boxes | Horizons offered and the default horizon, MRP elements of the assembly and export lines, length of a note and limits of the virtual boxes and of the box receiving |
| Sequencing, ramps and stages | Days for urgent and for attention, words of pre-machined and treated material, next cards of a machine, levels and components of the BoM on a card, positions of a ramp, cards per position and levels of the balance and of the family leaders |
| ERP data and sizes | Kanban categories (PKHD-RKSTA), supply areas per material, levels and components of the BoM of a kanban, nominal sizes and their equivalents and words of the components |
| Family words | Words of the description that give the family of a material and of the requirements |
| OEE and indicators | OEE in green and in yellow, part numbers per hour of the OEE sheet, new try to save the sheet, months of the OEE statistics, words of the assembly processes, processes with their own bar and goal and limits of the OEE history file |
| TV panel and carousels | Interval of the check, full reading, longest wait without connection, interval between sign-ins, hidden pointer, standard time of a slide and heights of the charts |
| Shift simulator | Months read when no month is chosen and the OEE up to which a shift absorbs the pieces of a removed shift (the OEE goal of the machine applies when it is higher) |
| Lists and limits | Rows per page of the master data and of the ERP lists, rows of ERP kanbans, of the file preview, of the BoM, of the SQL query, of the plant links and of the confirmations, customers in the filters, tabs kept in the top bar and AD groups without a link |

- **Each parameter** shows the value in use, the standard (*Standard:*), the unit and the *Own value* mark when it was changed; each section says on which screens the values are used (*Used on:*), with the links.
- **Lists:** one value per line (commas separate too); pairs as `name = value`, one per line. An empty field goes back to the standard.
- **Save parameters** checks every field of the section before storing. A value that is not a number, that must be whole or that is out of range saves nothing: the screen says *Nothing was saved. Correct the fields below.* and each field says what to fix, with the value typed. The section also checks the values against each other: the OEE in yellow starts below the OEE in green, the horizon opened by default is one of the horizons offered and the lowest limits do not pass the highest ones.
- **Restore the standard values** takes the whole section back to the standards.
- **When it applies:** the change reaches every screen within a few seconds, without restarting anything (each service gets the parameters with the access policy, renewed every 5 s); open TV panels and carousels take the new times by themselves. Every save goes to the audit log.
- **Numbers in this manual:** the numbers quoted in the other sections for these items (the 70 to 90 % Pareto range, the ramps of 12 slots with 5 cards, the notes of 2000 characters, the 500 boxes at a time, the OEE colours, the requirements estimate and the TV panel times, for example) are the standard values.
- **Outside this screen:** passwords and secrets, the MySQL connection and TLS, the sign-in, the Object IDs of the built-in groups and the infrastructure settings stay in the environment variables (section 29); the format of the ERP files and spreadsheets, the SQL and the layout of the screens stay in the code.

**Indicator carousels** (`/admin/carousels`): the carousels the TVs show on *Indicators › Carousels*.

- **Create:** give the carousel a name (up to 80 characters; a name that already exists, even with other capitals, is refused) and add the slides, up to 40 per carousel.
- **Carousel:** name, *Time of each slide* (5 to 600 s; empty = the standard time of *System parameters*, 20 s) and *Active (shown on Indicators › Carousels)*. A carousel that is switched off is not listed and does not open.
- **Slide:** indicator, title on the screen (empty = the name of the indicator), area (Machining or Assembly and test), period, time on the screen (5 to 600 s; empty = the time of the carousel) and the product line, process and machine filters (empty = all). The screen shows only the fields the indicator uses.
- **Indicators:** Full panel (OEE by machine, good pieces and the production of the month, as on the TV panel), Production by day (good pieces of each day by shift, or by process, with the goal line), OEE by machine (one dial per machine and one total per process), Good pieces against the goal (one dial per process), OEE by day (one chart per process against the OEE goal), Losses by machine (minutes of planned stops, setup and technical and organisational deviations), Time slot by machine, Part numbers, Production by month (machining) and Setup per day (assembly).
- **Periods:** Current month, Last 7 days (within the month), Yesterday and Today. Production by day and OEE by day always show the current month, and Production by month the year.
- **Order and removal:** **Move up** and **Move down** change the order; **Remove slide** takes a slide out; **Delete carousel** deletes the carousel with its slides.
- **Open the carousel** opens the TV screen in a new tab, and **Times and sizes** goes to the *TV panel and carousels* section of the parameters. Every change reaches the open TVs by itself (section 19).

## 23. Audit, terminal and retention

- **Audit log** (*Audit and retention*, administrators only): every change, refused request (401/403) and data download, with when, method, path and result. Exports to Excel.
- **Terminal** (`/admin/terminal`): each screen, action, error and program start becomes a row (`app_log`), with filters by level, type and text. E-mail addresses are masked.
- **Retention:** daily routine of the activity service; audit `RELOWISA_AUDIT_MONTHS` months (12 by default), terminal the days set on *Administration › Settings* (90 by default); button *Delete expired data now*.

## 24. Privacy: no personal data

- No name, sign-in, e-mail, EDV, IP address or per-person setting is stored or shown. The top bar shows only the roles coming from the groups.
- Access comes only from the AD groups: screens, filters, plants and departments are granted to groups.
- Notes, *Produced* marks, boxes, NPK rules, devices, ramps, machine processes and imports keep only the date and time.
- AD group codes without a link keep only the code and the last day.
- The OEE sheet keeps the number of people per role, never names.
- On every start each service checks and erases any personal data found in its tables (`forget_people` in `schema.py`).
- The free text of notes is the only place where someone could type a name.
- `tests/integration/test_no_personal_data.py` uses the system as two people and checks that nothing of theirs stays in the database.

## 25. Security and encryption

- **HTTPS:** on cloud provider, an HTTP request gets a 301 to HTTPS (except `/health`), with HSTS.
- **MySQL:** always TLS, with the server certificate and host name checked; each new connection checks `Ssl_version` and is refused without TLS. `MYSQL_SSL_CA` points to an own CA file. On cloud provider, `MYSQL_SSL=0` is ignored.
- **Data at rest:** managed relational database encrypts data, backups and logs with AES-256.
- **Encryption card:** *Administration › Database* shows the browser connection, the TLS version and cipher of MySQL, whether the server requires TLS, and the data at rest.
- **Security headers** on every response: Content-Security-Policy, X-Content-Type-Options, X-Frame-Options, Referrer-Policy, Permissions-Policy, Cross-Origin-Opener-Policy and Strict-Transport-Security.
- **Between services:** principal signed with HMAC-SHA256, valid for 5 minutes (section 27).
- **Requests from another site:** a POST with an `Origin` of another domain is refused.
- **Database password:** on cloud provider, kept in Key Vault and read through the `@Microsoft.KeyVault(...)` reference (`docs/tecnica/DEPLOY.md`).
- **SQL query:** administrators only, a single SELECT, in a read-only transaction, at most 2,000 rows (limit of *System parameters*).

## 26. Rex, the help assistant

**Rex** opens from the blue tab on the right edge of every page. It answers how to use the system: first with the step-by-step guides (about 30 topics, in the 4 languages, starting with the current page) and, if nothing matches, with the passages of this documentation that best match the question, with links to the pages. Nothing is generated and nothing leaves the program; Rex does not read the database. Limit of 20 questions per minute. Code in `services/assistant/`.

## 27. Microservice architecture and gateway

The platform has seven microservices behind a gateway. Only the gateway is public.

| Service | Responsibility | Database |
|---|---|---|
| `gateway` | Single entry: static files, `/health`, HTTPS, sign-in header, routing by path, security headers, request journal | none |
| `identity` | Groups, screens, filters, plants, departments, families, MRP controllers, import permissions, settings, system parameters, simulation and the access policy | `relowisa_identity` |
| `planning` | Master data, ERP imports, BoM, kanban calculation, distribution, sequencing, schedule, boxes, timeline and requirements indicator | `relowisa_planning` |
| `production` | OEE sheets, goals, areas, production indicators, TV panel, indicator carousels, OEE history and confirmations | `relowisa_production` |
| `activity` | Audit, terminal and retention | `relowisa_activity` |
| `assistant` | Rex | none |
| `portal` | Home, tabs, about, language, error page, database overview and SQL query | none |

- **Path of a request:** the gateway reads the sign-in header, asks identity what the groups may do (answer kept 15 s), chooses the service by the path and forwards the request with the signed principal (HMAC-SHA256 with `RELOWISA_INTERNAL_SECRET`, valid for 5 minutes). The service checks the signature before its own access rules.
- **Gateway protections:** it removes the internal and sign-in headers that come from the browser and answers 404 to `/internal/*`.
- **Fail closed:** without identity, nobody gets in. When another service stops, only its screens are down.
- **Data:** each service with data has its own database and creates its own tables; a service never reads the tables of another and asks for what it needs through the internal API. Production keeps a read-only copy of planning's machines, materials and monthly demand (`ref_*`), refreshed within 5 s; the demand of each year stays in the copy when planning moves on to another year. Table names never repeat, so all services can also use a single database.
- **Layers of each service** (`services/<service>/<service>_service/`): `app.py` (builds the service), `api/` (routes), `services/` (use cases), `domain/` (pure rules), `repositories/` (SQL of its own tables), `readers/` (spreadsheets), `presenters/` (data for the screens), `clients/` (calls to other services), `views/` (templates) and `schema.py` (tables).
- **Shared library** (`shared/relowisa_shared/`): `db` (MySQL with the sqlite3 interface, pool and TLS), `security`, `http` (signed internal client), `web` (page frame, static files, charts), `i18n`, `timekeeping`, `spreadsheets`, `events`, `privacy` and `parameters` (catalogue of the system parameters).
- **System parameters:** the identity service stores only the changed values (`app_settings`, keys `admin.param.*`) and delivers them with the access policy; every service reads them through the catalogue of `relowisa_shared.parameters`, which holds the type, range and standard value of each parameter. A missing or invalid value falls back to the standard.
- **Code rules**, checked by the tests: one responsibility per module; no state shared between requests in function attributes, `global` or module containers; SQL only on the service's own tables; no comments in the code.
- **Running:** on the managed web hosting platform the seven services run in one gunicorn process (1 worker, `RELOWISA_THREADS` threads, 8 by default), with the same signatures and rules; on Docker Compose or Container Apps, one container per service. Details in `docs/tecnica/ARQUITETURA.md`.

## 28. MySQL database

- **Server:** managed relational database – flexible server (MySQL 8.4), `utf8mb4` with collation `utf8mb4_0900_as_cs`.
- **Modes:** one database per service (`relowisa_<environment>_<service>`, each with its own user) or one database shared by all services (`MYSQL_DATABASE` equal everywhere), which is the Web App mode.
- **Connection:** `relowisa_shared.db` opens the connections (pool, checked TLS, session time zone = default plant's time zone) and translates the services' SQL for MySQL.
- **Schema:** on start, each service creates the tables and columns missing in its database.
- **Database layout:** `python -m tools.database_split --source <database>` shows the plan; `--apply` copies the tables of one database into the databases of the services (`--replace` copies again on top), and `--mode shared --apply` prepares the single database for all services. The source database is never changed.
- **Backup:** cloud provider automatic backups and point-in-time restore (*Backup and restore*); for a one-off copy, `mysqldump --databases` from a computer allowed by the firewall.
- **Network:** the firewall allows only the outbound IPs of the Web App (or of the Container Apps environment) and authorised computers; the tighter alternative is a virtual network with a private endpoint.
- The only SQLite file the platform opens is the OEE history month uploaded on Imports, deleted after reading.

Step by step in `docs/tecnica/MYSQL.md`.

## 29. Installation, running and environment variables

With Docker (one container per service and a MySQL 8.4 with one database per service):

```bash
cp .env.example .env                  # change the passwords and RELOWISA_INTERNAL_SECRET
docker compose up -d --build --wait   # http://localhost:8000
```

Without Docker (the seven services in one process, all on the database of `MYSQL_DATABASE`):

```bash
pip install -r requirements.txt
MYSQL_HOST=127.0.0.1 MYSQL_DATABASE=demo_development MYSQL_USER=relo MYSQL_PASSWORD=relo MYSQL_SSL=0 python -m tools.dev_server   # http://127.0.0.1:8000
```

Main dependencies: `bottle`, `gunicorn`, `PyMySQL`, `certifi`, `cryptography`, `pandas`, `openpyxl` and `python-calamine`.

| Variable | Meaning | Default |
|---|---|---|
| `MYSQL_HOST`, `MYSQL_PORT` | MySQL server (required in the services with a database) | —, `3306` |
| `MYSQL_DATABASE` | Database of the service, or the shared database | `relowisa` |
| `MYSQL_USER`, `MYSQL_PASSWORD` | MySQL sign-in (on cloud provider, the password through the Key Vault reference) | — |
| `MYSQL_SSL`, `MYSQL_SSL_CA` | TLS (`1`; `0` only outside cloud provider) and own CA file | `1` |
| `MYSQL_TIMEZONE` | Session time zone, only when the default plant's cannot be read | — |
| `RELOWISA_AUTH` | `azure`, `dev` or `off` (section 3) | `azure` on cloud provider, otherwise `off` |
| `RELOWISA_DEV_GROUPS` | Groups of the `dev` mode, separated by comma | — |
| `RELOWISA_GROUP_IDS` | `NAME=object id;...` of the built-in groups (identity) | — |
| `RELOWISA_TRUST_HEADER` | `1` on the gateway behind the built-in authentication of Container Apps | — |
| `RELOWISA_INTERNAL_SECRET` | Signing secret, equal in every container (one process generates its own) | — |
| `RELOWISA_<SERVICE>_URL` | Internal address of each service | `http://<service>:8000` |
| `RELOWISA_THREADS` | gunicorn threads | `8` |
| `RELOWISA_AUDIT_MONTHS` | Audit log retention | `12` |
| `RELOWISA_POLICY_TTL`, `RELOWISA_MAPS_TTL` | Cache seconds of the policy and the department maps | `5`, `10` |
| `RELOWISA_WARMUP` | `0` turns off the cache warm-up on start | `1` |
| `RELOWISA_HOST`, `PORT`, `RELOWISA_DEBUG` | Development server | `127.0.0.1`, `8000`, `0` |

The full list is in `docs/tecnica/DEPLOY.md`.

## 30. Deployment on cloud provider

- **Web App (App Service), one process:** zip the **contents** of the project folder (`wsgi.py`, `gunicorn.conf.py` and `requirements.txt` at the root of the zip, without `node_modules`, `coverage` and `tests`) and publish through the Deployment Center. Startup command: `gunicorn -c gunicorn.conf.py wsgi:app`. The root `wsgi.py` builds the seven services in one process (`tools/web_app`) on the database of `MYSQL_DATABASE`. Prepare the database once with `python -m tools.database_split --source <database> --mode shared --apply`.
- **Container Apps, one container per service:** each service is an image of the same `Dockerfile` (`--build-arg SERVICE=<service>`); the gateway with external ingress and built-in authentication, the others with internal ingress on port 8000, all with the same `RELOWISA_INTERNAL_SECRET`.
- **Recommended settings:** HTTPS Only, minimum TLS 1.2, authentication required (single tenant), database password in Key Vault, FTP and SCM Basic Auth off, MySQL firewall without personal IPs, Activity Log alerts.
- **Environments:** publish first to the development Web App, check, then publish to production.

Step by step, variables and how to go back to an earlier publication: `docs/tecnica/DEPLOY.md`.

## 31. Tests and quality

- **Backend:** `MYSQL_HOST=… MYSQL_USER=… MYSQL_PASSWORD=… python tests/run_tests.py`. Each test file runs in its own process and its own database `relowisa_t_*`, dropped at the end; coverage in `coverage/coverage.xml`, with a minimum of 75 %.
- **Integration:** the services start in one process behind the real gateway (`tests/support/stack.py`), so each request goes through the same routing, signature and access as in production.
- **Rules:** `tests/unit/test_code_rules.py` and `tests/unit/test_table_ownership.py`.
- **Frontend:** `npm ci && npm run coverage` (jsdom and c8, minimum 25 %).
- **CI:** `.github/workflows/ci.yml` (backend on MySQL 8.4, frontend, Ruff, Bandit, the seven services in Docker Compose and SonarCloud).

Details in `docs/tecnica/QUALIDADE.md`.

## 32. Troubleshooting

| Symptom | Cause and action |
|---|---|
| "No access" | The account is in no recognised group; check the group's Object ID and sign out at `/.auth/logout` |
| New group gives no access | The Object ID is missing on *Administration › Groups*; see *AD groups without a link* |
| Screens without a department's data | The group lacks the department, or the record is in another department (section 2) |
| Empty BoM | The five required tables must be loaded |
| Material without nominal size | No routing, or neither it nor an ancestor has a valid size in the description |
| Empty demand in a month | No demand element in the ERP_MD04 that month |
| Material without a machine in the distribution | No machine accepts the size or subcategory or has a free device; the reason appears on the line |
| Service does not start | `MYSQL_HOST` is missing, or the MySQL firewall or TLS refuse the connection; see the Web App log |
| "Service unavailable" | The screen's service is down; the other screens keep working |
| Material missing from the calculation, Schedule or Timeline | The finished-material rule leaves it out; check it on *Administration › Finished material › Check a material* |
| TV panel shows *No connection, trying again* | The TV lost the network or the production service is down; the numbers stay on the screen and the panel comes back by itself |
| TV panel stuck on the Microsoft sign-in | The session expired and the sign-in asked for the account; sign in again in the TV's browser and answer **Yes** to *Stay signed in?* |
| Parameter saved but the screen is the same | The change arrives within a few seconds; reload the page |
| *Nothing was saved. Correct the fields below.* on System parameters | A field is out of range or contradicts another one of the section; correct the marked fields and save again |
| Carousel missing from the list or *Carousel not found or switched off.* | The carousel is not *Active* on *Administration › Indicator carousels* |
| Slide with *No production data for this slide yet* | There is no OEE sheet or history for the area, period and filters of the slide; the numbers appear by themselves once there are |

## 33. Technical documentation

In `docs/tecnica/` (Portuguese): requirements and user stories (`REQUISITOS.md`), architecture with C4 diagrams (`ARQUITETURA.md`), deployment (`DEPLOY.md`), MySQL database (`MYSQL.md`) and quality and tests (`QUALIDADE.md`).
