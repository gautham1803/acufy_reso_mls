/**
 * Inline this in index.html <head> BEFORE any stylesheets to prevent
 * a flash of the wrong theme.
 *
 * Reads the persisted theme from localStorage (key: "acufy-theme",
 * managed by useThemeStore) and applies data-theme on <html> before
 * the first paint.
 */
(function () {
  try {
    var saved = localStorage.getItem("acufy-theme");
    var theme = "dark";
    if (saved) {
      try {
        var parsed = JSON.parse(saved);
        theme = (parsed && parsed.state && parsed.state.theme) || "dark";
      } catch (e) {}
    }
    document.documentElement.setAttribute("data-theme", theme);
  } catch (e) {
    document.documentElement.setAttribute("data-theme", "dark");
  }
})();
