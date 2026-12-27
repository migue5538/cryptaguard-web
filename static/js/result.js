// Resultado: botón de imprimir y foco en la confirmación.
(function () {
  "use strict";

  document.addEventListener("DOMContentLoaded", function () {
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
