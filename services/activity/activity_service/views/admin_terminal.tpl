% rebase('layout', title='Terminal', active='/admin')
<div class="page-header"><div class="grow"><h1>Terminal</h1><div class="sub">Execution log of the platform, kept in the database for {{days}} days (Settings), without the name of the person. New lines appear by themselves.</div></div></div>
% include('partials/admin_tabs')
<div class="card"><div class="card-body form-grid term-filters" style="align-items:flex-end">
  <div class="field"><label for="t-level">Level</label><select id="t-level"><option value="">All</option>
    % for lv in levels[1:]:
    <option value="{{lv}}">{{lv}} +</option>
    % end
  </select></div>
  <div class="field"><label for="t-source">Kind</label><select id="t-source"><option value="">All</option>
    <option value="request">Screens and actions</option><option value="output">Output and errors of the program</option>
    <option value="python">Messages of the libraries</option><option value="start">Starts of the program</option></select></div>
  <div class="field"><label for="t-q">Search</label><input type="search" id="t-q" placeholder="Text, screen or computer"></div>
  <div class="field"><div class="term-buttons">
    <button class="btn" type="button" id="t-pause">Pause</button>
    <button class="btn" type="button" id="t-clear">Clear the screen</button>
    <label class="small"><input type="checkbox" id="t-follow" checked> Follow the new lines</label></div></div>
</div></div>
<div class="terminal" id="terminal" role="log" aria-live="polite" aria-label="Execution log"></div>
<div class="small muted term-status"><span id="t-status">Connecting...</span> · <span id="t-count">0</span> lines on the screen · <span id="t-total">0</span> in the database</div>
<style>
.terminal { background: #0c0f12; color: #d6dde3; font-family: Consolas, "Cascadia Mono", "Courier New", monospace; font-size: 12.5px;
  line-height: 1.45; height: calc(100vh - 21rem); min-height: 22rem; overflow: auto; padding: .6rem .8rem; border-radius: var(--radius);
  border: 1px solid #1d242b; white-space: pre-wrap; word-break: break-word; }
.terminal .ln { display: block; }
.terminal .at { color: #6b7782; } .terminal .pc { color: #8a6bff; }
.terminal .INFO .lv { color: #3ccf8e; } .terminal .WARNING .lv { color: #ffcf00; } .terminal .ERROR .lv { color: #ff5a5f; }
.terminal .ERROR .msg { color: #ffb3b5; } .terminal .WARNING .msg { color: #ffe9a3; }
.terminal .src { color: #9aa6b1; } .terminal .ms { color: #6b7782; }
.terminal .cursor { display: inline-block; width: .55em; background: #3ccf8e; animation: tblink 1s steps(1) infinite; }
@keyframes tblink { 50% { opacity: 0; } }
.term-buttons { display: flex; gap: .5rem; align-items: center; flex-wrap: wrap; }
.term-status { margin-top: .4rem; }
</style>
<script>
(function () {
  var box = document.getElementById('terminal'), last = 0, paused = false, timer = null, shown = 0, MAX = 5000;
  var $ = function (id) { return document.getElementById(id); };
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>]/g, function (c) { return {'&': '&amp;', '<': '&lt;', '>': '&gt;'}[c]; }); }
  function params() {
    return 'level=' + encodeURIComponent($('t-level').value) +
      '&source=' + encodeURIComponent($('t-source').value) + '&q=' + encodeURIComponent($('t-q').value);
  }
  function line(r) {
    var extra = r.source === 'request' ? '' : ' <span class="src">[' + esc(r.source) + ']</span>';
    return '<span class="ln ' + esc(r.level) + '"><span class="at">' + esc(window.relowisaDates ? relowisaDates.format(r.at) : r.at) + '</span> <span class="lv">' +
      esc((r.level + '    ').slice(0, 7)) + '</span> <span class="pc">' + esc(r.computer || '-') + '</span>' + extra + ' <span class="msg">' + esc(r.message) + '</span></span>';
  }
  function cursor() {
    var c = box.querySelector('.cursor'); if (c) c.remove();
    box.insertAdjacentHTML('beforeend', '<span class="cursor">&nbsp;</span>');
  }
  function load() {
    if (paused) return;
    fetch('/admin/terminal/feed?after=' + last + '&' + params(), {credentials: 'same-origin'})
      .then(function (r) { return r.json(); })
      .then(function (d) {
        if (d.error) { $('t-status').textContent = d.error; return; }
        if (d.rows.length) {
          var c = box.querySelector('.cursor'); if (c) c.remove();
          box.insertAdjacentHTML('beforeend', d.rows.map(line).join(''));
          last = d.rows[d.rows.length - 1].id; shown += d.rows.length;
          while (shown > MAX && box.firstChild) { box.removeChild(box.firstChild); shown--; }
          cursor();
          if ($('t-follow').checked) box.scrollTop = box.scrollHeight;
        }
        $('t-count').textContent = shown; $('t-total').textContent = d.total;
        $('t-status').textContent = T('Live') + ' · ' + new Date().toLocaleTimeString();
      })
      .catch(function () { $('t-status').textContent = T('No connection to the database; trying again...'); });
  }
  function restart() { last = 0; shown = 0; box.innerHTML = ''; cursor(); load(); }
  ['t-level', 't-source'].forEach(function (id) { $(id).addEventListener('change', restart); });
  var typing; $('t-q').addEventListener('input', function () { clearTimeout(typing); typing = setTimeout(restart, 400); });
  $('t-pause').addEventListener('click', function () {
    paused = !paused; this.textContent = paused ? T('Continue') : T('Pause');
    $('t-status').textContent = paused ? T('Paused') : T('Live'); if (!paused) load();
  });
  $('t-clear').addEventListener('click', function () { box.innerHTML = ''; shown = 0; cursor(); });
  restart();
  timer = setInterval(function () { if (!document.hidden) load(); }, 2000);
})();
</script>
