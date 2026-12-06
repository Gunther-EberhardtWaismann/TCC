(function () {
  var form = document.getElementById('oee-form');
  if (!form) return;
  var timer = null, dirty = false, token = 0;
  var state = document.getElementById('oee-state');
  var tcs = {};
  try { tcs = JSON.parse((document.getElementById('oee-cycle-times') || {}).textContent || '{}') || {}; } catch (err) { tcs = {}; }

  function num(v, d) {
    if (v === null || v === undefined) return '—';
    return Number(v).toLocaleString(window.LOCALE || 'en-GB', {minimumFractionDigits: d || 0, maximumFractionDigits: d || 0});
  }
  function pct(v) { return (v === null || v === undefined) ? '—' : num(v * 100, 1) + '%'; }
  function perf(v) { return (v === null || v === undefined) ? '—' : (v > 0 ? '−' : '+') + num(Math.abs(v * 100), 1) + '%'; }
  function limit(name, standard) { var v = parseFloat(form.getAttribute(name)); return isNaN(v) ? standard : v; }
  var GOOD = limit('data-good', 0.85), FAIR = limit('data-fair', 0.6);
  var RETRY = Number(form.getAttribute('data-retry')) || 5000;
  function tone(v) { if (v === null || v === undefined) return 'neutral'; return v >= GOOD ? 'positive' : (v >= FAIR ? 'critical' : 'negative'); }

  function filled(line) {
    return Array.prototype.some.call(line.querySelectorAll('input'), function (i) { return i.value !== ''; });
  }
  function refreshVisibility() {
    form.querySelectorAll('tr[data-k]').forEach(function (row) {
      var lines = row.querySelectorAll('.pn-line'), previous = true;
      lines.forEach(function (line, idx) {
        var has = filled(line);
        line.hidden = !(idx === 0 || has || previous);
        previous = has;
      });
      row.querySelectorAll('.loss-line').forEach(function (line) {
        var minutes = line.querySelector('input[type=number]');
        var reason = line.querySelector('.reason');
        var hasReason = Array.prototype.some.call(reason.querySelectorAll('select,input'), function (i) { return i.value !== ''; });
        reason.hidden = !(Number(minutes.value) > 0 || hasReason);
      });
    });
  }

  function setField(scope, field, text) {
    var el = scope.querySelector('[data-out="' + field + '"]');
    if (el) el.textContent = text;
  }
  function setOee(scope, value) {
    var el = scope.querySelector('[data-out="oee"]');
    if (!el) return;
    el.textContent = pct(value);
    if (el.classList.contains('status')) el.className = 'status ' + tone(value);
    var kpi = scope.classList.contains('kpi') ? scope : null;
    if (kpi) kpi.className = 'kpi ' + tone(value);
  }
  function apply(data) {
    Object.keys(data.rows).forEach(function (key) {
      var r = data.rows[key], row = form.querySelector('tr[data-k="' + key + '"]');
      if (!row) return;
      setField(row, 'wtc', num(r.wtc, 3));
      setField(row, 'target', num(r.target));
      var good = row.querySelector('[data-out="good"]');
      var hasItems = Array.prototype.some.call(row.querySelectorAll('.pn-line'), filled);
      if (good) { good.textContent = hasItems ? num(r.good) : '—'; good.setAttribute('data-status', r.status || ''); }
      setOee(row, r.oee);
      setField(row, 'perf', perf(r.perf_loss));
      setField(row, 'cum', num(r.cum_target) + ' / ' + num(r.cum_actual));
      setField(row, 'missing', r.missing.length ? T('No cycle time:') + ' ' + r.missing.join(', ') : '');
    });
    Object.keys(data.shifts).forEach(function (s) {
      var t = data.shifts[s];
      form.querySelectorAll('[data-s="' + s + '"]').forEach(function (scope) {
        ['target', 'good', 'scrap', 'stops', 'setup', 'tech', 'org', 'loss'].forEach(function (f) { setField(scope, f, num(t[f])); });
        setField(scope, 'perf', perf(t.perf_loss));
        setOee(scope, t.oee);
      });
    });
    document.querySelectorAll('.kpi[data-s]').forEach(function (kpi) {
      var s = kpi.getAttribute('data-s');
      var t = s === 'day' ? data.day : data.shifts[s];
      if (!t) return;
      setOee(kpi, t.oee);
      ['target', 'good', 'scrap', 'loss'].forEach(function (f) { setField(kpi, f, num(t[f])); });
    });
  }

  function amount(v) {
    var n = parseFloat(String(v === null || v === undefined ? '' : v).trim().replace(',', '.'));
    return isFinite(n) ? n : 0;
  }
  function field(row, name) {
    var el = row.querySelector('[name="' + name + '"]');
    return el ? el.value : '';
  }
  function readRow(row) {
    var key = row.getAttribute('data-k'), items = [];
    row.querySelectorAll('.pn-line').forEach(function (line) {
      var pos = line.getAttribute('data-pos');
      var material = field(row, 'pn_' + key + '_' + pos).toUpperCase().replace(/ /g, '');
      var good = Math.max(0, amount(field(row, 'good_' + key + '_' + pos)));
      var scrap = Math.max(0, amount(field(row, 'scrap_' + key + '_' + pos)));
      if (material || good || scrap) items.push({ material: material, good: good, scrap: scrap });
    });
    return {
      key: key, shift: row.getAttribute('data-shift'), minutes: amount(row.getAttribute('data-minutes')), items: items,
      stop: Math.max(0, amount(field(row, 'stop_' + key))), setup: Math.max(0, amount(field(row, 'setup_' + key))),
      tech: Math.max(0, amount(field(row, 'tech_' + key))), org: Math.max(0, amount(field(row, 'org_' + key)))
    };
  }
  function cycle(items) {
    if (!items.length || items.some(function (i) { return !tcs[i.material]; })) return null;
    var pieces = items.reduce(function (n, i) { return n + i.good + i.scrap; }, 0);
    if (pieces > 0) return items.reduce(function (n, i) { return n + tcs[i.material] * (i.good + i.scrap); }, 0) / pieces;
    return items.reduce(function (n, i) { return n + tcs[i.material]; }, 0) / items.length;
  }
  function calcRow(r) {
    var items = r.items.filter(function (i) { return i.material; });
    var unknown = items.some(function (i) { return !(i.material in tcs); });
    r.good = items.reduce(function (n, i) { return n + i.good; }, 0);
    r.scrap = items.reduce(function (n, i) { return n + i.scrap; }, 0);
    r.missing = items.filter(function (i) { return i.material in tcs && !tcs[i.material]; })
      .map(function (i) { return i.material; }).filter(function (m, i, all) { return all.indexOf(m) === i; }).sort();
    r.produced = items.reduce(function (n, i) { return n + (tcs[i.material] || 0) * (i.good + i.scrap); }, 0);
    r.wtc = unknown ? null : cycle(items);
    r.available = Math.max(0, r.minutes - r.stop);
    r.loss = r.setup + r.tech + r.org;
    r.target = r.wtc ? r.available / r.wtc : null;
    r.oee = r.target ? r.good / r.target : null;
    r.perf_loss = r.available > 0 && r.wtc ? 1 - (r.loss + r.produced) / r.available : null;
    r.status = r.target === null ? null : (r.good >= r.target ? 'ok' : 'below');
    return r;
  }
  function total(rows, field) { return rows.reduce(function (n, r) { return n + (r[field] || 0); }, 0); }
  function summarise(rows) {
    var target = total(rows.filter(function (r) { return r.target; }), 'target');
    var good = total(rows, 'good'), available = total(rows, 'minutes') - total(rows, 'stop');
    var loss = total(rows, 'loss'), produced = total(rows, 'produced');
    return { minutes: total(rows, 'minutes'), stops: total(rows, 'stop'), good: good, scrap: total(rows, 'scrap'),
             target: target, setup: total(rows, 'setup'), tech: total(rows, 'tech'), org: total(rows, 'org'), loss: loss,
             oee: target ? good / target : null,
             perf_loss: target && available > 0 ? 1 - (loss + produced) / available : null };
  }
  function calculate() {
    var rows = Array.prototype.map.call(form.querySelectorAll('tr[data-k]'), function (row) { return calcRow(readRow(row)); });
    var shifts = {}, order = [];
    rows.forEach(function (r) {
      if (!shifts[r.shift]) { shifts[r.shift] = []; order.push(r.shift); }
      shifts[r.shift].push(r);
    });
    var result = { rows: {}, shifts: {}, day: summarise(rows) };
    order.forEach(function (s) {
      var sum = 0, made = 0, seen = false;
      shifts[s].forEach(function (r) {
        if (r.target !== null || r.good) seen = true;
        sum += r.target || 0;
        made += r.good;
        r.cum_target = seen ? sum : null;
        r.cum_actual = seen ? made : null;
      });
      result.shifts[s] = summarise(shifts[s]);
    });
    var counted = order.filter(function (s) { return result.shifts[s].target; });
    var minutes = counted.reduce(function (n, s) { return n + result.shifts[s].minutes; }, 0);
    if (minutes && result.day.target) {
      var free = minutes - counted.reduce(function (n, s) { return n + result.shifts[s].stops; }, 0);
      var produced = rows.filter(function (r) { return result.shifts[r.shift].target; })
        .reduce(function (n, r) { return n + r.produced; }, 0);
      result.day.perf_loss = free > 0 ? 1 - (result.day.loss + produced) / free : null;
    }
    rows.forEach(function (r) { result.rows[r.key] = r; });
    return result;
  }
  function recalc() { try { apply(calculate()); } catch (err) {  } }

  var saving = false, again = false;
  function payload() { return new URLSearchParams(new FormData(form)); }
  function save() {
    if (saving) { again = true; return; }
    saving = true; again = false; dirty = false;
    var mine = ++token;
    if (state) state.textContent = T('Saving…');
    fetch(form.getAttribute('data-autosave'), {method: 'POST', body: payload(), headers: {'Accept': 'application/json'}})
      .then(function (r) { if (!r.ok) throw new Error('http'); return r.json(); })
      .then(function (data) {
        if (data.error) throw new Error(data.error);
        Object.keys(data.tcs || {}).forEach(function (m) { tcs[m] = Number(data.tcs[m]) || 0; });
        if (mine === token && !dirty) { try { apply(data); } catch (err) {  } } else recalc();
        if (state && !dirty) state.textContent = T('Saved') + ' ' + (data.saved_at || '');
      })
      .catch(function () {
        dirty = true;
        if (state) state.textContent = T('Not saved: check the connection. Your entries are kept on the screen.');
        clearTimeout(timer); timer = setTimeout(save, RETRY);
      })
      .then(function () { saving = false; if (again || (dirty && !timer)) save(); });
  }
  function changed() {
    dirty = true;
    refreshVisibility();
    recalc();
    clearTimeout(timer);
    timer = setTimeout(function () { timer = null; save(); }, 700);
  }

  form.addEventListener('input', changed);
  form.addEventListener('change', changed);
  form.addEventListener('submit', function (e) {
    var by = e.submitter;
    if (!by || !by.getAttribute('formaction')) e.preventDefault();
    dirty = false;
  });
  form.addEventListener('keydown', function (e) {
    if (e.key === 'Enter' && e.target.tagName === 'INPUT') e.preventDefault();
  });
  function flush() {
    if (!dirty) return;
    clearTimeout(timer);
    if (navigator.sendBeacon) { navigator.sendBeacon(form.getAttribute('data-autosave'), payload()); dirty = false; }
  }
  window.addEventListener('pagehide', flush);
  document.addEventListener('visibilitychange', function () { if (document.visibilityState === 'hidden') flush(); });
  refreshVisibility();
})();
