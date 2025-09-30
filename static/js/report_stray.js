document.addEventListener("DOMContentLoaded", function () {
  const buttons = document.querySelectorAll(".button-group .btn");

  const allSections = {
    "report-online": ["report-online"],
    "line-bot": ["line-bot", "group-section", "process-section"],
    "reported-cases": ["reported-cases"]
  };

  const allIds = ["report-online", "line-bot", "group-section", "process-section", "reported-cases"];

  function showSections(visibleIds) {
    allIds.forEach(id => {
      const section = document.getElementById(id);
      if (section) {
        section.style.display = visibleIds.includes(id) ? "block" : "none";
      }
    });
  }

  buttons.forEach(button => {
    button.addEventListener("click", function (e) {
      e.preventDefault();
      const target = this.getAttribute("data-target");

      buttons.forEach(btn => btn.classList.remove("active"));
      this.classList.add("active");

      showSections(allSections[target] || []);
    });
  });

  // 預設顯示 report-online
  showSections(allSections["line-bot"]);
});
