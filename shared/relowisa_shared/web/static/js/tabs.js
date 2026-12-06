(function () {
  var T = window.T || function (s) { return s; };
  var inShell = false;
  try { inShell = window.parent !== window && !!window.parent.RELOWISA_TABS; } catch (e) { inShell = false; }

  function appLink(a) {
    if (!a || !a.getAttribute) return null;
    var href = a.getAttribute("href") || "";
    if (!href || href.charAt(0) === "#" || /^(javascript|mailto|tel):/i.test(href) || a.hasAttribute("download")) return null;
    try { var u = new URL(a.href, location.href); } catch (e) { return null; }
    if (u.origin !== location.origin || /^\/(static|tabs)\b/.test(u.pathname) || /\.(xlsx|csv|db|zip|pdf)$/i.test(u.pathname)) return null;
    return u.pathname + u.search + u.hash;
  }
  function openTab(url) {
    if (inShell) { window.parent.RELOWISA_TABS.open(url, true); return; }
    location.href = "/tabs?u=" + encodeURIComponent(location.pathname + location.search) + "&u=" + encodeURIComponent(url) + "&active=1";
  }
  window.relowisaBack = function () {
    if (inShell) { window.parent.RELOWISA_TABS.back(window); return; }
    if (history.length > 1) history.back(); else location.href = "/";
  };
  if (inShell) {
    var report = function () { try { window.parent.RELOWISA_TABS.loaded(window, location.pathname + location.search, document.title); } catch (e) {} };
    if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", report); else report();
    document.addEventListener("relowisa:content", report);
  }

  var menu = null;
  function hide() { if (menu) { menu.remove(); menu = null; } }
  function show(x, y, url, a) {
    hide();
    menu = document.createElement("div"); menu.className = "tab-menu"; menu.setAttribute("role", "menu");
    [[T("Open in a new tab"), function () { openTab(url); }], [T("Open here"), function () { a.click(); }]].forEach(function (it) {
      var b = document.createElement("button"); b.type = "button"; b.setAttribute("role", "menuitem"); b.textContent = it[0];
      b.addEventListener("click", function () { hide(); it[1](); }); menu.appendChild(b);
    });
    document.body.appendChild(menu);
    var w = menu.offsetWidth, h = menu.offsetHeight;
    menu.style.left = Math.min(x, window.innerWidth - w - 4) + "px"; menu.style.top = Math.min(y, window.innerHeight - h - 4) + "px";
    menu.firstChild.focus();
  }
  document.addEventListener("contextmenu", function (e) {
    var a = e.target.closest && e.target.closest("a[href]"), url = appLink(a);
    if (!url) { hide(); return; }
    e.preventDefault(); show(e.clientX, e.clientY, url, a);
  });
  document.addEventListener("click", function (e) {
    if (menu && !menu.contains(e.target)) hide();
    var a = e.target.closest && e.target.closest("a[href]");
    if (a && (e.ctrlKey || e.metaKey) && !a.target) { var url = appLink(a); if (url) { e.preventDefault(); openTab(url); } }
  }, true);
  document.addEventListener("auxclick", function (e) {
    if (e.button !== 1) return;
    var a = e.target.closest && e.target.closest("a[href]"), url = appLink(a);
    if (url) { e.preventDefault(); openTab(url); }
  });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape") hide(); });
  window.addEventListener("blur", hide);
  window.addEventListener("scroll", hide, true);
})();
