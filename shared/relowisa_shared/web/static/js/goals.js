(function () {
  "use strict";
  var form = document.getElementById("goals-form");
  if (!form) return;
  var days = Array.prototype.slice.call(form.querySelectorAll('input[name^="d_"]'));
  var dirty = false;
  var PICK = {
    all: function () { return true; },
    weekdays: function (wd) { return wd <= 5; },
    monsat: function (wd) { return wd <= 6; },
    weekend: function (wd) { return wd >= 6; }
  };

  function locked(field) { return field.disabled || !!field.closest("fieldset[disabled]"); }
  function pieces(text) {
    var value = parseFloat(String(text).trim().replace(",", "."));
    return isNaN(value) ? null : value;
  }
  function format(value) {
    try { return new Intl.NumberFormat(window.LOCALE || undefined, { maximumFractionDigits: 1 }).format(value); }
    catch (e) { return String(value); }
  }
  function total() {
    var sum = 0, count = 0;
    days.forEach(function (field) {
      var value = field.value === "" ? null : pieces(field.value);
      if (value !== null) { sum += value; count += 1; }
    });
    var shown = form.querySelector("[data-goal-total]"), filled = form.querySelector("[data-goal-days]");
    if (shown) shown.textContent = format(sum);
    if (filled) filled.textContent = String(count);
  }
  function changed() { dirty = true; total(); }
  function put(pick, text) {
    var touched = false;
    days.forEach(function (field) {
      if (!locked(field) && pick(Number(field.getAttribute("data-wd"))) && field.value !== text) {
        field.value = text;
        touched = true;
      }
    });
    if (touched) changed();
  }

  form.addEventListener("input", function (e) { if (days.indexOf(e.target) >= 0) changed(); });
  var fill = form.querySelector("[data-goal-fill]");
  if (fill) fill.addEventListener("click", function () {
    var box = document.getElementById("g-fill"), which = document.getElementById("g-days");
    var text = box ? String(box.value).trim() : "";
    var value = pieces(text);
    if (text === "" || value === null || value < 0) { if (box) box.focus(); return; }
    put(PICK[which ? which.value : "all"] || PICK.all, text);
  });
  var clear = form.querySelector("[data-goal-clear]");
  if (clear) clear.addEventListener("click", function () { put(PICK.all, ""); });
  form.addEventListener("submit", function () { dirty = false; });
  window.addEventListener("beforeunload", function (e) {
    if (!dirty) return;
    e.preventDefault();
    e.returnValue = "";
  });
  total();
})();
