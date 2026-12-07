// Small client-side helper: automatically focus the first field on form pages.
document.addEventListener("DOMContentLoaded", () => {
  const first = document.querySelector(".formbox input");
  if (first) first.setAttribute("autocomplete", "on");
});
