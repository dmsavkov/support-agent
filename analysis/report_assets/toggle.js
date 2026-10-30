(function () {
  var root = document.documentElement;
  var key = "lme-report-theme";
  function apply(theme) {
    if (theme === "dark") root.classList.add("dark");
    else root.classList.remove("dark");
    try { localStorage.setItem(key, theme); } catch (e) {}
  }
  var saved = null;
  try { saved = localStorage.getItem(key); } catch (e) {}
  if (saved === "dark" || saved === "light") apply(saved);
  var btn = document.getElementById("theme-toggle");
  if (btn) {
    btn.addEventListener("click", function () {
      apply(root.classList.contains("dark") ? "light" : "dark");
    });
  }
})();
