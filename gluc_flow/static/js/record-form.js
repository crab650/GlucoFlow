(() => {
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
