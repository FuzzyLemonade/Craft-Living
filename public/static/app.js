// app.js  -  the only JavaScript in the project. Three small jobs:

// 1) Ask "are you sure?" before a form with data-confirm="..." is submitted (e.g. Delete buttons)
document.querySelectorAll("form[data-confirm]").forEach(function (form) {
  form.addEventListener("submit", function (event) {
    if (!confirm(form.dataset.confirm)) {
      event.preventDefault();
    }
  });
});

// 2) Print button on the receipt page
document.querySelectorAll("[data-print]").forEach(function (button) {
  button.addEventListener("click", function () { window.print(); });
});

// 3) Make green "success" messages disappear after 4 seconds
document.querySelectorAll(".flash.success").forEach(function (box) {
  setTimeout(function () { box.style.display = "none"; }, 4000);
});
