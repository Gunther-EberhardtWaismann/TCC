(function () {
  "use strict";
  function sync(form) {
    var kind = form && form.querySelector("select[name='kind']");
    if (!kind) return;
    Array.prototype.slice.call(form.querySelectorAll("[data-for-kinds]")).forEach(function (field) {
      var show = field.getAttribute("data-for-kinds").split(" ").indexOf(kind.value) !== -1;
      field.hidden = !show;
      Array.prototype.slice.call(field.querySelectorAll("select, input")).forEach(function (control) {
        control.disabled = !show;
        control.dispatchEvent(new Event("xs-refresh"));
      });
    });
  }
  document.addEventListener("change", function (e) {
    if (e.target.matches && e.target.matches("select[name='kind']")) sync(e.target.form);
  });
  Array.prototype.slice.call(document.querySelectorAll("form.slide-form")).forEach(sync);
  var wanted = location.hash && document.getElementById(location.hash.slice(1));
  if (wanted && wanted.tagName === "DETAILS") wanted.open = true;
})();
