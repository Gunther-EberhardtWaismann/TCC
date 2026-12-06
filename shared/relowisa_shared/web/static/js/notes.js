(function () {
  var dlg = document.getElementById("notes-dialog");
  if (!dlg) return;
  var T = window.T || function (s) { return s; };
  var list = dlg.querySelector("[data-notes-list]"), empty = dlg.querySelector("[data-notes-empty]");
  var loading = dlg.querySelector("[data-notes-loading]"), extra = dlg.querySelector("[data-notes-extra]");
  var title = dlg.querySelector("[data-notes-title]"), sub = dlg.querySelector("[data-notes-sub]");
  var form = dlg.querySelector("[data-notes-form]");
  var reasons = {};
  Array.prototype.forEach.call(dlg.querySelectorAll("[data-reason]"), function (el) {
    reasons[el.getAttribute("data-reason")] = el.textContent;
  });
  var state = { base: "", query: {}, payload: {}, notes: [], editing: null, onCount: null };

  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }
  function when(iso) { return iso && window.relowisaDates ? window.relowisaDates.format(iso) : (iso || ""); }
  function params(values) {
    return Object.keys(values).filter(function (k) { return values[k] !== undefined && values[k] !== null && values[k] !== ""; })
      .map(function (k) { return encodeURIComponent(k) + "=" + encodeURIComponent(values[k]); }).join("&");
  }
  function call(method, url, body) {
    var options = { method: method, credentials: "same-origin", headers: { "Accept": "application/json" } };
    if (body) { options.headers["Content-Type"] = "application/json"; options.body = JSON.stringify(body); }
    return fetch(url, options).then(function (r) {
      return r.json().catch(function () { return {}; }).then(function (j) {
        if (!r.ok) throw new Error((j && j.error) || (T("Request failed:") + " " + r.status));
        return j;
      });
    });
  }
  function counted(n) { if (typeof state.onCount === "function") state.onCount(n); }
  function typeTag(kind) {
    if (kind === "A") return '<span class="status info">' + esc(T("Assembly")) + "</span>";
    if (kind === "E") return '<span class="status warning">' + esc(T("Export")) + "</span>";
    return "";
  }
  function render() {
    loading.hidden = true;
    empty.hidden = state.notes.length > 0;
    list.innerHTML = state.notes.map(function (n) {
      var head = '<div class="note-head"><span class="muted small">' + esc(when(n.at)) +
        (n.edited ? " · " + esc(T("edited")) + " " + esc(when(n.edited)) : "") + "</span>";
      if (n.line) head += '<span class="status neutral note-line">' + esc(n.line) + "</span>";
      if (n.reason && reasons[n.reason]) head += '<span class="status neutral">' + esc(reasons[n.reason]) + "</span>";
      head += typeTag(n.type);
      if (n.editable && form) {
        head += '<span class="note-actions"><button type="button" class="btn sm transparent" data-note-edit="' + n.id + '">' +
          esc(T("Edit")) + '</button><button type="button" class="btn sm transparent" data-note-delete="' + n.id + '">' +
          esc(T("Delete")) + "</button></span>";
      }
      return '<li class="note" data-note="' + n.id + '">' + head + '</div><div class="note-text">' + esc(n.text) + "</div></li>";
    }).join("");
  }
  function reset() {
    state.editing = null;
    if (!form) return;
    form.reset();
    form.querySelector("[data-notes-save-label]").textContent = T("Add note");
    form.querySelector("[data-notes-cancel]").hidden = true;
  }
  function load() {
    loading.hidden = false;
    empty.hidden = true;
    list.innerHTML = "";
    var q = params(state.query);
    call("GET", state.base + (q ? "?" + q : "")).then(function (j) {
      state.notes = j.notes || [];
      render();
    }).catch(function (err) {
      loading.hidden = true;
      list.innerHTML = '<li class="note error">' + esc(err.message) + "</li>";
    });
  }
  window.relowisaNotes = {
    open: function (options) {
      state = { base: options.base, query: options.query || {}, payload: options.payload || {}, notes: [], editing: null,
                onCount: options.onCount || null };
      title.textContent = options.title || T("Notes");
      sub.textContent = options.subtitle || "";
      extra.innerHTML = "";
      if (options.extra) extra.appendChild(options.extra);
      reset();
      load();
      if (dlg.showModal && !dlg.open) dlg.showModal();
    }
  };
  if (form) {
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var save = form.querySelector("[data-notes-save]");
      var body = Object.assign({}, state.payload, {
        text: form.elements.text.value, reason: form.elements.reason ? form.elements.reason.value : ""
      });
      var editing = state.editing;
      save.disabled = true;
      call("POST", editing ? state.base + "/" + editing : state.base, body).then(function (j) {
        if (editing) {
          state.notes = state.notes.map(function (n) { return n.id === j.note.id ? j.note : n; });
        } else {
          state.notes.push(j.note);
          counted(j.count);
        }
        reset();
        render();
      }).catch(function (err) { window.relowisaAlert(err.message); }).then(function () { save.disabled = false; });
    });
    form.querySelector("[data-notes-cancel]").addEventListener("click", reset);
  }
  list.addEventListener("click", function (e) {
    var edit = e.target.closest("[data-note-edit]"), drop = e.target.closest("[data-note-delete]");
    if (edit && form) {
      var id = parseInt(edit.getAttribute("data-note-edit"), 10);
      var note = state.notes.filter(function (n) { return n.id === id; })[0];
      if (!note) return;
      state.editing = id;
      form.elements.text.value = note.text;
      if (form.elements.reason) {
        form.elements.reason.value = note.reason || "";
        form.elements.reason.dispatchEvent(new Event("xs-refresh"));
      }
      form.querySelector("[data-notes-save-label]").textContent = T("Save note");
      form.querySelector("[data-notes-cancel]").hidden = false;
      form.elements.text.focus();
    } else if (drop) {
      var gone = parseInt(drop.getAttribute("data-note-delete"), 10);
      window.relowisaConfirm(T("Delete this note?"), { ok: T("Delete"), danger: true }).then(function (yes) {
        if (!yes) return;
        call("POST", state.base + "/" + gone + "/delete", {}).then(function (j) {
          state.notes = state.notes.filter(function (n) { return n.id !== gone; });
          if (state.editing === gone) reset();
          counted(j.count);
          render();
        }).catch(function (err) { window.relowisaAlert(err.message); });
      });
    }
  });
})();
