// Query builder for the Player Search page.
// Each condition row submits field[], op[], value[] (parallel lists).
(() => {
  const cfg = JSON.parse(document.getElementById("search-config").textContent);
  const container = document.getElementById("conditions");
  const emptyMsg = document.getElementById("no-conditions");

  // Build [{value, label}] for dropdown-type fields.
  function choicesFor(type) {
    const o = cfg.options;
    if (type === "venue") return o.venue_ids.map((id, i) => ({ value: id, label: o.venue[i] }));
    if (type === "game") return o.game.map((id, i) => ({ value: id, label: `#${id} · ${o.game_labels[i]}` }));
    return (o[type] || []).map((v) => ({ value: v, label: v }));
  }

  function el(tag, attrs = {}, children = []) {
    const e = document.createElement(tag);
    Object.entries(attrs).forEach(([k, v]) => (k === "text" ? (e.textContent = v) : e.setAttribute(k, v)));
    children.forEach((c) => e.appendChild(c));
    return e;
  }

  function buildValueInput(type, value) {
    if (type === "text") return el("input", { type: "text", name: "value[]", value: value || "", placeholder: "Value" });
    if (type === "number") return el("input", { type: "number", name: "value[]", min: "0", value: value || "", placeholder: "0" });
    const sel = el("select", { name: "value[]" });
    choicesFor(type).forEach((c) => {
      const opt = el("option", { value: c.value, text: c.label });
      if (String(c.value) === String(value)) opt.selected = true;
      sel.appendChild(opt);
    });
    return sel;
  }

  function addRow(field, op, value) {
    const keys = Object.keys(cfg.fields);
    field = field && cfg.fields[field] ? field : keys[0];

    const row = el("div", { class: "cond-row" });
    const fieldSel = el("select", { name: "field[]", "aria-label": "Field" });
    keys.forEach((k) => {
      const opt = el("option", { value: k, text: cfg.fields[k][0] });
      if (k === field) opt.selected = true;
      fieldSel.appendChild(opt);
    });
    const opSel = el("select", { name: "op[]", "aria-label": "Operator" });
    const valueSlot = el("div");
    const remove = el("button", { type: "button", class: "btn btn-ghost btn-sm", title: "Remove condition", text: "✕" });

    function refresh(keepOp, keepValue) {
      const [, type, ops] = cfg.fields[fieldSel.value];
      opSel.innerHTML = "";
      ops.forEach((o) => {
        const opt = el("option", { value: o, text: o });
        if (o === keepOp) opt.selected = true;
        opSel.appendChild(opt);
      });
      valueSlot.innerHTML = "";
      const input = buildValueInput(type, keepValue);
      valueSlot.appendChild(input);
      // "is empty" needs no value
      const toggle = () => (input.style.visibility = opSel.value === "is empty" ? "hidden" : "visible");
      opSel.onchange = toggle;
      toggle();
    }

    fieldSel.addEventListener("change", () => refresh());
    remove.addEventListener("click", () => { row.remove(); updateEmpty(); });

    row.append(fieldSel, opSel, valueSlot, remove);
    container.appendChild(row);
    refresh(op, value);
    updateEmpty();
  }

  function updateEmpty() {
    emptyMsg.hidden = container.children.length > 0;
  }

  document.getElementById("add-condition").addEventListener("click", () => addRow());

  // Restore previous conditions after a search, or start with one blank row.
  if (cfg.conditions.length) cfg.conditions.forEach(([f, o, v]) => addRow(f, o, v));
  else addRow();
})();
