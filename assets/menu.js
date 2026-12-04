/**
 * Burgermenü in der Kopfzeile: öffnet/schließt die Menüpunkte.
 * Schließt bei Klick auf einen Menüpunkt, Klick daneben und mit der Esc-Taste.
 */
(() => {
  const button = document.querySelector(".menu-toggle");
  const nav = document.getElementById(button?.getAttribute("aria-controls") || "");
  if (!button || !nav) return;

  const setOpen = (open, focusButton) => {
    nav.classList.toggle("is-open", open);
    button.setAttribute("aria-expanded", String(open));
    button.setAttribute("aria-label", open ? "Menü schließen" : "Menü öffnen");
    if (open) nav.querySelector("a")?.focus();
    else if (focusButton) button.focus();
  };

  button.addEventListener("click", () => setOpen(button.getAttribute("aria-expanded") !== "true"));
  nav.addEventListener("click", (e) => {
    if (e.target.closest("a")) setOpen(false);
  });
  document.addEventListener("click", (e) => {
    if (!nav.contains(e.target) && !button.contains(e.target)) setOpen(false);
  });
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && nav.classList.contains("is-open")) setOpen(false, true);
  });
})();
