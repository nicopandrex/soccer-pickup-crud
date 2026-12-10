// Confirm before submitting any destructive form (forms with data-confirm).
document.addEventListener("submit", (e) => {
  const msg = e.target.dataset.confirm;
  if (msg && !window.confirm(msg)) e.preventDefault();
});

// Client-side table filter: <input data-filter-table="tableId">
document.querySelectorAll("[data-filter-table]").forEach((input) => {
  const table = document.getElementById(input.dataset.filterTable);
  if (!table) return;
  input.addEventListener("input", () => {
    const q = input.value.trim().toLowerCase();
    table.querySelectorAll("tbody tr").forEach((tr) => {
      tr.hidden = q && !tr.textContent.toLowerCase().includes(q);
    });
  });
});
