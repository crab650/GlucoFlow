(() => {
  const unitSelect = document.querySelector('[name="glucose_unit"]');
  const glucoseInputs = Array.from(document.querySelectorAll('[name$="_glucose"]'));
  if (unitSelect) {
    unitSelect.addEventListener("change", () => {
      const nextUnit = unitSelect.value;
      glucoseInputs.forEach((input) => {
        if (input.value !== "") {
          const value = Number(input.value);
          input.value = nextUnit === "mg/dL" ? Math.round(value * 18) : (value / 18).toFixed(1);
        }
        input.min = nextUnit === "mg/dL" ? "18" : "1";
        input.max = nextUnit === "mg/dL" ? "720" : "40";
        input.step = nextUnit === "mg/dL" ? "1" : "0.1";
        const unitLabel = input.closest("label").querySelector("span");
        if (unitLabel) unitLabel.textContent = nextUnit;
      });
    });
  }
  const tabs = Array.from(document.querySelectorAll("[data-period]"));
  const panels = Array.from(document.querySelectorAll(".period-panel"));
  if (!tabs.length || !panels.length) return;

  const hour = new Date().getHours();
  const suggested = hour < 11 ? "breakfast" : hour < 16 ? "lunch" : "dinner";

  function selectPeriod(period) {
    tabs.forEach((tab) => {
      const active = tab.dataset.period === period;
      tab.classList.toggle("active", active);
      tab.setAttribute("aria-selected", String(active));
    });
    panels.forEach((panel) => {
      panel.classList.toggle("period-active", panel.classList.contains(`period-${period}`));
    });
  }

  tabs.forEach((tab) => tab.addEventListener("click", () => selectPeriod(tab.dataset.period)));
  selectPeriod(suggested);
})();
