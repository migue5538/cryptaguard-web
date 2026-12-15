// Score: una pregunta por pantalla, con progreso y respuestas guardadas en sessionStorage.
// Sin JS, el formulario se muestra completo y funciona igual.
(function () {
  "use strict";

  document.addEventListener("DOMContentLoaded", function () {
    var form = document.querySelector("[data-score-form]");
    if (!form) return;

    var questions = Array.prototype.slice.call(form.querySelectorAll("[data-question]"));
    var groups = Array.prototype.slice.call(form.querySelectorAll("[data-group]"));
    var progress = form.querySelector("[data-progress]");
    var progressText = form.querySelector("[data-progress-text]");
    var progressFill = form.querySelector("[data-progress-fill]");
    var nav = form.querySelector("[data-nav]");
    var prev = form.querySelector("[data-prev]");
    var next = form.querySelector("[data-next]");
    var submitBox = form.querySelector("[data-submit]");
    var storageKey = "cg-score";
    var profileCount = groups[0].querySelectorAll("[data-question]").length;
    var scoredCount = questions.length - profileCount;
    var current = 0;

    function store() {
      try {
        return window.sessionStorage;
      } catch (e) {
        return null;
      }
    }

    function answered(q) {
      return !!q.querySelector("input[type=radio]:checked");
    }

    function save() {
      var s = store();
      if (!s) return;
      var data = {};
      questions.forEach(function (q) {
        var checked = q.querySelector("input[type=radio]:checked");
        if (checked) data[checked.name] = checked.value;
      });
      s.setItem(storageKey, JSON.stringify(data));
    }

    function restore() {
      var s = store();
      if (!s) return;
      var data;
      try {
        data = JSON.parse(s.getItem(storageKey) || "{}");
      } catch (e) {
        return;
      }
      Object.keys(data).forEach(function (name) {
        var input = form.querySelector(
          'input[type=radio][name="' + name + '"][value="' + data[name] + '"]'
        );
        if (input && !form.querySelector('input[name="' + name + '"]:checked')) {
          input.checked = true;
        }
      });
    }

    function label(index) {
      if (index < profileCount) {
        return "Antes de empezar: " + (index + 1) + " de " + profileCount;
      }
      return "Pregunta " + (index - profileCount + 1) + " de " + scoredCount;
    }

    function show(index, focus) {
      current = Math.max(0, Math.min(index, questions.length - 1));
      var q = questions[current];
      questions.forEach(function (el, i) {
        el.hidden = i !== current;
      });
      groups.forEach(function (g) {
        g.hidden = !g.contains(q);
      });
      progressText.textContent = label(current);
      progressFill.style.width = Math.round(((current + 1) / questions.length) * 100) + "%";
      prev.hidden = current === 0;
      var last = current === questions.length - 1;
      next.hidden = last;
      submitBox.hidden = !last;
      q.querySelector("[data-missing]").hidden = true;
      if (focus) {
        q.setAttribute("tabindex", "-1");
        q.focus({ preventScroll: true });
        form.scrollIntoView({ block: "start", behavior: "auto" });
      }
    }

    function requireAnswer(q) {
      if (answered(q)) return true;
      var msg = q.querySelector("[data-missing]");
      msg.hidden = false;
      var first = q.querySelector("input[type=radio]");
      if (first) first.focus();
      return false;
    }

    form.classList.add("is-stepped");
    progress.hidden = false;
    nav.hidden = false;
    restore();

    var start = questions.findIndex(function (q) {
      return q.classList.contains("question--error") || !answered(q);
    });
    show(start === -1 ? questions.length - 1 : start, false);

    next.addEventListener("click", function () {
      if (requireAnswer(questions[current])) show(current + 1, true);
    });
    prev.addEventListener("click", function () {
      show(current - 1, true);
    });

    form.addEventListener("change", function (e) {
      if (e.target.type !== "radio") return;
      save();
      questions[current].querySelector("[data-missing]").hidden = true;
    });

    form.addEventListener("keydown", function (e) {
      if (e.key === "Enter" && e.target.type === "radio") {
        e.preventDefault();
        if (current < questions.length - 1) next.click();
        else if (requireAnswer(questions[current])) form.requestSubmit();
      }
    });

    form.addEventListener("submit", function (e) {
      var missing = questions.findIndex(function (q) {
        return !answered(q);
      });
      if (missing !== -1) {
        e.preventDefault();
        show(missing, true);
        requireAnswer(questions[missing]);
        return;
      }
      var s = store();
      if (s) s.removeItem(storageKey);
    });
  });
})();
