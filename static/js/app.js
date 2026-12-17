document.addEventListener("DOMContentLoaded", () => {
  const modal = document.getElementById("authModal");
  document.querySelectorAll("[data-open-auth]").forEach(btn => btn.addEventListener("click", () => {
    if (modal) { modal.classList.add("open"); modal.setAttribute("aria-hidden","false"); }
  }));
  document.querySelectorAll("[data-close-auth]").forEach(btn => btn.addEventListener("click", closeAuth));
  if (modal) modal.addEventListener("click", e => { if (e.target === modal) closeAuth(); });
  document.addEventListener("keydown", e => { if (e.key === "Escape") closeAuth(); });
});
function closeAuth() {
  const modal = document.getElementById("authModal");
  if (modal) { modal.classList.remove("open"); modal.setAttribute("aria-hidden","true"); }
}
