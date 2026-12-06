% title = get('title', '')
% active = get('active', request.path)
% notice = current_notice()
<!doctype html>
<html lang="{{i18n.html_lang()}}"{{!' class="kiosk"' if get('kiosk') else ''}} data-theme="light" data-date-format="{{datefmt.pattern()}}" data-date-placeholder="{{datefmt.placeholder()}}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{{title + ' · ' if title else ''}}{{config.APP_NAME}}</title>
<link rel="icon" href="/static/img/notify-192.png">
<script>
  try {
    var t = null; try { t = localStorage.getItem('relowisa-theme'); } catch (e) {}
    if (t !== 'light' && t !== 'dark' && t !== 'contrast') t = window.matchMedia && matchMedia('(prefers-contrast: more)').matches ? 'contrast' : (window.matchMedia && matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');
    document.documentElement.setAttribute('data-theme', t);
  } catch (e) {}
</script>
<script>window.LOCALE = "{{i18n.current()}}"; window.I18N_JS = {{!i18n.js_dict()}}; window.T = function (s) { return (window.I18N_JS && window.I18N_JS[s]) || s; };</script>
<script src="{{asset('js/dates.js')}}"></script>
<link rel="stylesheet" href="{{asset('css/app.css')}}">
<link rel="stylesheet" href="{{asset('css/motion.css')}}">
<link rel="stylesheet" href="{{asset('css/theme.css')}}">
<link rel="stylesheet" href="{{asset('css/admin.css')}}">
</head>
<body{{!(' data-notice="%s|%s"' % (notice[0], notice[1].replace('"', '&quot;'))) if notice else ''}}>
<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>
  <symbol id="i-bell" viewBox="0 0 24 24"><path d="M6 8a6 6 0 0112 0c0 7 3 9 3 9H3s3-2 3-9"/><path d="M10.3 21a1.94 1.94 0 003.4 0"/></symbol>
  <symbol id="i-volume" viewBox="0 0 24 24"><path d="M11 5L6 9H2v6h4l5 4z"/><path d="M15.5 8.5a5 5 0 010 7M19 5a10 10 0 010 14"/></symbol>
  <symbol id="i-mute" viewBox="0 0 24 24"><path d="M11 5L6 9H2v6h4l5 4z"/><path d="M23 9l-6 6M17 9l6 6"/></symbol>
  <symbol id="i-box" viewBox="0 0 24 24"><path d="M21 8l-9-5-9 5v8l9 5 9-5z"/><path d="M3 8l9 5 9-5M12 13v8"/></symbol>
  <symbol id="i-cpu" viewBox="0 0 24 24"><rect x="6" y="6" width="12" height="12" rx="2"/><path d="M9 2v4M15 2v4M9 18v4M15 18v4M2 9h4M2 15h4M18 9h4M18 15h4"/></symbol>
  <symbol id="i-repeat" viewBox="0 0 24 24"><path d="M17 2l4 4-4 4"/><path d="M3 11V9a3 3 0 013-3h15M7 22l-4-4 4-4"/><path d="M21 13v2a3 3 0 01-3 3H3"/></symbol>
  <symbol id="i-sliders" viewBox="0 0 24 24"><path d="M4 21v-7M4 10V3M12 21v-9M12 8V3M20 21v-5M20 12V3M1 14h6M9 8h6M17 16h6"/></symbol>
  <symbol id="i-calculator" viewBox="0 0 24 24"><rect x="5" y="2" width="14" height="20" rx="2"/><path d="M8 6h8M8 11h2M14 11h2M8 15h2M14 15h2M8 19h2M14 19h2"/></symbol>
  <symbol id="i-bars" viewBox="0 0 24 24"><path d="M4 6h16M4 12h11M4 18h6"/></symbol>
  <symbol id="i-grid" viewBox="0 0 24 24"><rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/></symbol>
  <symbol id="i-clipboard" viewBox="0 0 24 24"><rect x="5" y="4" width="14" height="17" rx="2"/><rect x="9" y="2" width="6" height="4" rx="1"/><path d="M9 12h6M9 16h4"/></symbol>
  <symbol id="i-layers" viewBox="0 0 24 24"><path d="M12 2l10 5-10 5L2 7z"/><path d="M2 12l10 5 10-5M2 17l10 5 10-5"/></symbol>
  <symbol id="i-database" viewBox="0 0 24 24"><ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 5v14c0 1.7 3.6 3 8 3s8-1.3 8-3V5M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3"/></symbol>
  <symbol id="i-list" viewBox="0 0 24 24"><path d="M8 6h13M8 12h13M8 18h13M3 6h.01M3 12h.01M3 18h.01"/></symbol>
  <symbol id="i-calendar" viewBox="0 0 24 24"><rect x="3" y="4" width="18" height="18" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/></symbol>
  <symbol id="i-terminal" viewBox="0 0 24 24"><path d="M4 17l6-6-6-6M12 19h8"/></symbol>
  <symbol id="i-info" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"/><path d="M12 16v-4M12 8h.01"/></symbol>
  <symbol id="i-moon" viewBox="0 0 24 24"><path d="M21 12.8A9 9 0 1111.2 3a7 7 0 009.8 9.8z"/></symbol>
  <symbol id="i-contrast" viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><path d="M12 3a9 9 0 010 18z" fill="currentColor"/></symbol>
  <symbol id="i-sun" viewBox="0 0 24 24"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></symbol>
  <symbol id="i-check" viewBox="0 0 24 24"><path d="M20 6L9 17l-5-5"/></symbol>
  <symbol id="i-alert" viewBox="0 0 24 24"><path d="M10.3 3.9L1.8 18a2 2 0 001.7 3h17a2 2 0 001.7-3L13.7 3.9a2 2 0 00-3.4 0zM12 9v4M12 17h.01"/></symbol>
  <symbol id="i-menu" viewBox="0 0 24 24"><path d="M3 6h18M3 12h18M3 18h18"/></symbol>
  <symbol id="i-plus" viewBox="0 0 24 24"><path d="M12 5v14M5 12h14"/></symbol>
  <symbol id="i-edit" viewBox="0 0 24 24"><path d="M12 20h9M16.5 3.5a2.1 2.1 0 013 3L7 19l-4 1 1-4z"/></symbol>
  <symbol id="i-trash" viewBox="0 0 24 24"><path d="M3 6h18M8 6V4a1 1 0 011-1h6a1 1 0 011 1v2M19 6l-1 14a2 2 0 01-2 2H8a2 2 0 01-2-2L5 6M10 11v6M14 11v6"/></symbol>
  <symbol id="i-download" viewBox="0 0 24 24"><path d="M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4M7 10l5 5 5-5M12 15V3"/></symbol>
  <symbol id="i-upload" viewBox="0 0 24 24"><path d="M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4M17 8l-5-5-5 5M12 3v12"/></symbol>
  <symbol id="i-search" viewBox="0 0 24 24"><circle cx="11" cy="11" r="7"/><path d="M21 21l-4.3-4.3"/></symbol>
  <symbol id="i-x" viewBox="0 0 24 24"><path d="M18 6L6 18M6 6l12 12"/></symbol>
  <symbol id="i-home" viewBox="0 0 24 24"><path d="M3 11l9-8 9 8M5 10v10h5v-6h4v6h5V10"/></symbol>
  <symbol id="i-back" viewBox="0 0 24 24"><path d="M19 12H5M11 18l-6-6 6-6"/></symbol>
  <symbol id="i-chevron" viewBox="0 0 24 24"><path d="M6 9l6 6 6-6"/></symbol>
  <symbol id="i-print" viewBox="0 0 24 24"><path d="M6 9V2h12v7M6 18H4a2 2 0 01-2-2v-5a2 2 0 012-2h16a2 2 0 012 2v5a2 2 0 01-2 2h-2"/><rect x="6" y="14" width="12" height="8"/></symbol>
  <symbol id="i-tool" viewBox="0 0 24 24"><path d="M14.7 6.3a4 4 0 005.4 5.4l-9.8 9.8a2.1 2.1 0 01-3-3z"/><path d="M14.7 6.3a4 4 0 015.4-2.4l-3 3 1 3 3-1"/></symbol>
  <symbol id="i-help" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"/><path d="M9.1 9a3 3 0 015.8 1c0 2-3 3-3 3M12 17h.01"/></symbol>
  <symbol id="i-calendar-day" viewBox="0 0 24 24"><rect x="3" y="4" width="18" height="18" rx="2"/><path d="M16 2v4M8 2v4M3 10h18M8 15h3"/></symbol>
  <symbol id="i-chat" viewBox="0 0 24 24"><path d="M21 12a8 8 0 01-11.6 7.1L4 20.5l1.4-4.6A8 8 0 1121 12z"/><path d="M8.5 11h7M8.5 14.5h4.5"/></symbol>
  <symbol id="i-shield" viewBox="0 0 24 24"><path d="M12 2l8 3v6c0 5-3.4 9.3-8 11-4.6-1.7-8-6-8-11V5z"/><path d="M9 12l2 2 4-4"/></symbol>
  <symbol id="i-factory" viewBox="0 0 24 24"><path d="M2 21V10l6 4V10l6 4V4h6v17z"/><path d="M6 17h2M11 17h2M16 17h2"/></symbol>
  <symbol id="i-tv" viewBox="0 0 24 24"><rect x="2" y="4" width="20" height="13" rx="2"/><path d="M8 21h8M12 17v4"/></symbol>
  <symbol id="i-maximize" viewBox="0 0 24 24"><path d="M8 3H5a2 2 0 00-2 2v3M21 8V5a2 2 0 00-2-2h-3M3 16v3a2 2 0 002 2h3M16 21h3a2 2 0 002-2v-3"/></symbol>
  <symbol id="i-filter" viewBox="0 0 24 24"><path d="M22 3H2l8 9.5V19l4 2v-8.5z"/></symbol>
</defs></svg>

% shell = page_shell()
% me = shell.user
% allowed_plants = shell.allowed_plants
% plant_options = shell.plant_options
% chosen_plant = shell.chosen_plant
% announcement = shell.announcement
<a class="skip-link" href="#main">Skip to content</a>
<div class="stripe" aria-hidden="true"></div>
<nav class="sidenav" id="sidenav" aria-label="Main navigation">
  <div class="side-head">
    <a class="side-brand" href="/">{{config.APP_NAME}}</a>
    <button type="button" class="side-btn" id="nav-toggle" title="Show or hide the menu" aria-label="Show or hide the menu" aria-controls="sidenav">{{!icon('x', 'i-close')}}{{!icon('menu', 'i-open')}}</button>
  </div>
    <div class="nav-group"><a class="nav-item {{'active' if request.path == '/' else ''}}" href="/">{{!icon('home')}}<span class="nav-label">Home</span></a></div>
    % best = max([u for g, its in config.NAVIGATION for _, u, _ in its if active.startswith(u)] + [''], key=len)
    % if active.startswith('/pot-calendar'): best = '/parameters'
    % end
    % for group, items in config.NAVIGATION:
    % items = [(label, url, icon_name, nav_target(url)) for label, url, icon_name in items]
    % items = [it for it in items if it[3]]
    % if not items:
    %   continue
    % end
    <div class="nav-group">
      <div class="nav-title">{{group}}</div>
      % for label, url, icon_name, target in items:
        % is_active = (url == best)
        <a class="nav-item {{'active' if is_active else ''}}" href="{{target}}" {{!'aria-current="page"' if is_active else ''}}>{{!icon(icon_name)}}<span class="nav-label">{{label}}</span></a>
      % end
    </div>
    % end
    % if can('GET', '/admin'):
    <div class="nav-group">
      <div class="nav-title">Administration</div>
      <a class="nav-item {{'active' if active.startswith('/admin') else ''}}" href="/admin">{{!icon('shield')}}<span class="nav-label">Administration</span></a>
    </div>
    % end
    <div class="nav-tools">
      <form class="lang-form" method="get" action="/language">
        <input type="hidden" name="next" value="{{request.path + ('?' + request.query_string if request.query_string else '')}}">
        <label class="nav-tools-label" for="lang-select-nav">Language</label>
        <select id="lang-select-nav" name="lang" onchange="this.form.submit()">
          % for code, label in i18n.LANGUAGES:
          <option value="{{code}}" {{'selected' if code == i18n.current() else ''}}>{{label}}</option>
          % end
        </select>
      </form>
      % if me.any and auth_mode() != 'off':
      <span class="user-chip">
        % for role in role_names():
        <span class="user-role">{{role}}</span>
        % end
      </span>
      % end
    </div>
  </nav>
<div class="nav-scrim" aria-hidden="true"></div>

<div class="layout">
  <header class="topbar">
    <button type="button" class="icon-btn" id="nav-menu" title="Show or hide the menu" aria-label="Show or hide the menu" aria-controls="sidenav">{{!icon('menu')}}</button>
    % if request.path != '/':
    <button type="button" class="btn sm back-btn" id="back-btn" title="Back to the previous screen" onclick="window.relowisaBack ? window.relowisaBack() : history.back()">{{!icon('back')}}<span>Back</span></button>
    % end
    <p class="top-title" id="top-title">{{title if title else config.APP_NAME}}</p>
    % if get('ind_tabs'):
    % include('partials/ind_tabs', views=ind_tabs, view=get('ind_view'))
    % end
    <div class="top-tools">
      <form class="lang-form" method="get" action="/language">
        <input type="hidden" name="next" value="{{request.path + ('?' + request.query_string if request.query_string else '')}}">
        <label class="sr-only" for="lang-select">Language</label>
        <select id="lang-select" name="lang" onchange="this.form.submit()">
          % for code, label in i18n.LANGUAGES:
          <option value="{{code}}" {{'selected' if code == i18n.current() else ''}}>{{label}}</option>
          % end
        </select>
      </form>
      % if len(plant_options) > 1:
      <form class="lang-form plant-form" method="get" action="/plant">
        <input type="hidden" name="next" value="{{request.path + ('?' + request.query_string if request.query_string else '')}}">
        <label class="sr-only" for="plant-select">Plant of the lists</label>
        {{!icon('factory')}}
        <select id="plant-select" name="id" onchange="this.form.submit()" title="Plant of the lists">
          <option value="all" {{'selected' if not chosen_plant else ''}}>{{'All plants' if allowed_plants is None else 'My plants'}}</option>
          % for p in plant_options:
          <option value="{{p['id']}}" {{'selected' if chosen_plant == p['id'] else ''}}>{{p['code']}}</option>
          % end
        </select>
      </form>
      % end
      <div class="theme-switch" id="theme-switch" role="radiogroup" aria-label="Theme">
        <button type="button" role="radio" aria-checked="false" data-theme-set="light" title="Light theme" aria-label="Light theme">{{!icon('sun')}}</button>
        <button type="button" role="radio" aria-checked="false" data-theme-set="dark" title="Dark theme" aria-label="Dark theme">{{!icon('moon')}}</button>
        <button type="button" role="radio" aria-checked="false" data-theme-set="contrast" title="High contrast theme" aria-label="High contrast theme">{{!icon('contrast')}}</button>
      </div>
      % if me.any and auth_mode() != 'off':
      <span class="user-chip">
        % for role in role_names():
        <span class="user-role">{{role}}</span>
        % end
      </span>
      % end
      <a class="brand-logo" href="/" aria-label="Flowboard">Flowboard</a>
    </div>
  </header>
  % if get('ind_tabs'):
  <script src="{{asset('js/toptabs.js')}}"></script>
  % end
  % if me.simulated:
  <div class="sim-bar" role="status">{{!icon('search')}}<span>Simulation: you see the platform as</span> <strong>{{', '.join(sorted(me.groups))}}</strong>
    % for role in role_names():
    <span class="user-role">{{role}}</span>
    % end
    <span>Nothing can be changed.</span>
    <form method="post" action="/admin/simulate/stop" class="inline"><button class="btn sm" type="submit">Stop the simulation</button></form></div>
  % end
  % if announcement:
  <div class="announce-bar" role="status">{{!icon('info')}}<span>{{announcement}}</span></div>
  % end
  <main id="main" tabindex="-1"{{!' data-partial' if get('partial') else ''}}>
    {{!base}}
  </main>
  <footer class="site-foot">
    <span>{{!shell.footer_text}}</span>
    % links = shell.footer_links
    % if links:
    <nav aria-label="Legal">
      % for label, url in links:
      <a href="{{url}}">{{label}}</a>
      % end
    </nav>
    % end
  </footer>
</div>
<dialog id="confirm-dialog" class="narrow" aria-labelledby="confirm-title" aria-describedby="confirm-text">
  <div class="dlg-head"><h3 id="confirm-title">Please confirm</h3><button type="button" class="btn transparent icon-only sm" data-close-dialog aria-label="Close">{{!icon('x')}}</button></div>
  <div class="dlg-body"><p id="confirm-text" class="confirm-text"></p></div>
  <div class="dlg-foot"><button type="button" class="btn" id="confirm-cancel" data-close-dialog>Cancel</button><button type="button" class="btn emphasized" id="confirm-ok">Confirm</button></div>
</dialog>
<div class="toasts" id="toasts" aria-live="polite"></div>
<script src="{{asset('js/app.js')}}"></script>
<script src="{{asset('js/motion.js')}}"></script>
<script src="{{asset('js/shell.js')}}"></script>
<script src="{{asset('js/tabs.js')}}"></script>
<script src="{{asset('js/charts.js')}}"></script>
<script src="{{asset('js/partial.js')}}"></script>
<script src="{{asset('js/assistant.js')}}"></script>
% if defined('scripts'):
{{!scripts}}
% end
</body>
</html>
