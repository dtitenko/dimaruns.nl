// No saved choice means "follow the system theme".
const root = document.documentElement;
const systemDark = window.matchMedia("(prefers-color-scheme: dark)");

function read() {
  try {
    const theme = localStorage.getItem("theme");
    return theme === "light" || theme === "dark" ? theme : null;
  } catch {
    return null;
  }
}

function save(theme) {
  try {
    if (theme) localStorage.setItem("theme", theme);
    else localStorage.removeItem("theme");
  } catch {
    // storage blocked: the theme still applies to this page
  }
}

function effective() {
  return read() ?? (systemDark.matches ? "dark" : "light");
}

function apply() {
  const saved = read();
  if (saved) root.dataset.theme = saved;
  else delete root.dataset.theme;
  document.querySelector(".theme-toggle")?.setAttribute("aria-pressed", String(effective() === "dark"));
}

apply();

document.addEventListener("DOMContentLoaded", () => {
  const toggle = document.querySelector(".theme-toggle");
  if (!toggle) return;
  apply();
  toggle.addEventListener("click", () => {
    const next = effective() === "dark" ? "light" : "dark";
    const system = systemDark.matches ? "dark" : "light";
    // Picking the system's own theme goes back to following the system.
    save(next === system ? null : next);
    apply();
  });
  systemDark.addEventListener("change", apply);
});
