/**
 * Hell/Dunkel-Knopf: schaltet das Design um und merkt sich die Wahl im Browser.
 * Ohne gespeicherte Wahl folgt die Seite der Geräte-Einstellung.
 * (Das gespeicherte Design setzt schon ein kleines Skript im <head>, damit nichts aufblitzt.)
 */
(() => {
  const root = document.documentElement;
  const button = document.querySelector(".theme-toggle");
  if (!button) return;

  const systemDark = window.matchMedia("(prefers-color-scheme: dark)");
  const current = () => root.dataset.theme || (systemDark.matches ? "dark" : "light");

  const updateLabel = () => {
    const label = current() === "dark" ? "Helles Design einschalten" : "Dunkles Design einschalten";
    button.setAttribute("aria-label", label);
    button.title = label;
  };

  button.addEventListener("click", () => {
    const next = current() === "dark" ? "light" : "dark";
    root.dataset.theme = next;
    try {
      localStorage.setItem("theme", next);
    } catch (e) {
      // Speicher gesperrt (z. B. privates Fenster) — Umschalten gilt dann nur für diese Seite
    }
    updateLabel();
  });

  systemDark.addEventListener?.("change", updateLabel);
  updateLabel();
})();
