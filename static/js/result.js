// Resultado: el índice cuenta hasta su valor una vez; botón de imprimir.
(function () {
  "use strict";

  document.addEventListener("DOMContentLoaded", function () {
    var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    var number = document.querySelector(".result-hero [data-count-to]");
    if (number && !reduce) {
      var target = parseInt(number.getAttribute("data-count-to"), 10) || 0;
      var duration = 1100;
      var startTime = null;
      number.textContent = "0";
      var step = function (now) {
        if (startTime === null) startTime = now;
        var t = Math.min((now - startTime) / duration, 1);
        var eased = 1 - Math.pow(1 - t, 3);
        number.textContent = String(Math.round(target * eased));
        if (t < 1) window.requestAnimationFrame(step);
      };
      window.requestAnimationFrame(step);
    }

    var printButton = document.querySelector("[data-print]");
    if (printButton) {
      printButton.hidden = false;
      printButton.addEventListener("click", function () {
        window.print();
      });
    }

    var confirmation = document.getElementById("confirmacion");
    if (confirmation) confirmation.focus();
  });
})();
