(function () {
  "use strict";
  var root = document.documentElement;
  function fit() {
    var nav = document.getElementById("top-tabs");
    if (!nav) return;
    root.classList.remove("tabs-below");
    var need = 0;
    Array.prototype.forEach.call(nav.children, function (a) { need += a.offsetWidth; });
    var below = need > nav.clientWidth + 1;
    root.classList.toggle("tabs-below", below);
    var on = nav.querySelector(".top-tab.active");
    nav.scrollLeft = below && on ? Math.max(0, on.offsetLeft - (nav.clientWidth - on.offsetWidth) / 2) : 0;
  }
  window.relowisaFitTabs = fit;
  fit();
  var bar = document.querySelector(".topbar");
  if (typeof window.ResizeObserver === "function" && bar) {
    var last = -1;
    new window.ResizeObserver(function () {
      if (bar.clientWidth === last) return;
      last = bar.clientWidth;
      fit();
    }).observe(bar);
  } else {
    window.addEventListener("resize", fit);
  }
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(fit);
})();
