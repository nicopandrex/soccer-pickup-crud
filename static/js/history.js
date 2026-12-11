// Match-history visualization 

(() => {
  const host = document.getElementById("player-history-viz");
  const data = document.getElementById("history-data");
  if (!host || !data) return;

  const NS = "http://www.w3.org/2000/svg";
  const COLORS = { Red: "#d63b3b", Blue: "#2f62d6" };
  const history = JSON.parse(data.textContent);

  host.classList.remove("viz-placeholder", "chart");
  host.replaceChildren();

  if (!history.length) {
    host.className = "empty muted";
    host.textContent = "No games yet — the chart will appear once there is some history.";
    return;
  }

  const played = history.filter((h) => h.status === "registered");
  const countTeam = (t) => played.filter((h) => h.team === t).length;
  const today = new Date().toISOString().slice(0, 10);
  const upcoming = played.filter((h) => h.game_status === "scheduled" && h.game_date >= today).length;
  const venues = new Set(played.map((h) => h.venue_name)).size;

  // summary
  const tiles = document.createElement("div");
  tiles.className = "hist-tiles";
  [
    ["Registered", played.length],
    ["Red / Blue", `${countTeam("Red")} / ${countTeam("Blue")}`],
    ["Venues", venues],
    ["Upcoming", upcoming],
  ].forEach(([label, value]) => {
    const t = document.createElement("div");
    t.className = "hist-tile";
    t.innerHTML = `<div class="hist-num">${value}</div><div class="muted small">${label}</div>`;
    tiles.append(t);
  });
  host.append(tiles);

  // grouping by month
  const byMonth = new Map();
  history.forEach((h) => {
    const key = h.game_date.slice(0, 7);
    if (!byMonth.has(key)) byMonth.set(key, { Red: 0, Blue: 0, other: 0, games: [] });
    const b = byMonth.get(key);
    if (h.status === "registered") b[h.team] += 1; else b.other += 1;
    b.games.push(h);
  });
  const keys = [...byMonth.keys()].sort();
  const months = [];
  let [y, m] = keys[0].split("-").map(Number);
  const [ey, em] = keys[keys.length - 1].split("-").map(Number);
  while (y < ey || (y === ey && m <= em)) {
    months.push(`${y}-${String(m).padStart(2, "0")}`);
    if (++m > 12) { m = 1; y++; }
  }
  const shown = months.slice(-18); 

  const W = 640, H = 240, padL = 34, padR = 10, padT = 14, padB = 40;
  const maxCount = Math.max(1, ...shown.map((k) => {
    const b = byMonth.get(k);
    return b ? b.Red + b.Blue + b.other : 0;
  }));
  const yMax = Math.max(2, maxCount);
  const slot = (W - padL - padR) / shown.length;
  const barW = Math.min(36, slot * 0.7);
  const yOf = (v) => padT + (H - padT - padB) * (1 - v / yMax);

  function svg(tag, attrs = {}, text) {
    const e = document.createElementNS(NS, tag);
    for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v);
    if (text !== undefined) e.textContent = text;
    return e;
  }

  const root = svg("svg", {
    viewBox: `0 0 ${W} ${H}`, class: "hist-svg", role: "img",
    "aria-label": "Games per month, split by team",
  });

  // gridlines + y labels 
  const step = Math.ceil(yMax / 4);
  for (let v = 0; v <= yMax; v += step) {
    root.append(svg("line", { x1: padL, x2: W - padR, y1: yOf(v), y2: yOf(v), stroke: "#e2e6e4" }));
    root.append(svg("text", { x: padL - 6, y: yOf(v) + 4, "text-anchor": "end", "font-size": 11, fill: "#66706c" }, v));
  }

  const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
  shown.forEach((k, i) => {
    const b = byMonth.get(k) || { Red: 0, Blue: 0, other: 0, games: [] };
    const x = padL + slot * i + (slot - barW) / 2;
    const g = svg("g", { class: "hist-bar", tabindex: 0 });
    const [yy, mm] = k.split("-");
    const tip = `${MONTHS[Number(mm) - 1]} ${yy}: ${b.Red} Red, ${b.Blue} Blue` +
      (b.other ? `, ${b.other} waitlisted/cancelled` : "");
    g.append(svg("title", {}, tip));
    let acc = 0;
    [["Red", COLORS.Red], ["Blue", COLORS.Blue], ["other", "#c3cbc7"]].forEach(([key, color]) => {
      if (!b[key]) return;
      const top = yOf(acc + b[key]);
      g.append(svg("rect", {
        x, y: top, width: barW, height: yOf(acc) - top, fill: color, rx: 2,
        stroke: "#fff", "stroke-width": 1,
      }));
      acc += b[key];
    });
    root.append(g);
    // label the months
    if (shown.length <= 9 || i % 2 === 0 || i === shown.length - 1) {
      const lx = x + barW / 2;
      root.append(svg("text", { x: lx, y: H - padB + 16, "text-anchor": "middle", "font-size": 11, fill: "#66706c" }, MONTHS[Number(mm) - 1]));
      if (mm === "01" || i === 0) {
        root.append(svg("text", { x: lx, y: H - padB + 30, "text-anchor": "middle", "font-size": 10, fill: "#99a39f" }, yy));
      }
    }
  });
  root.append(svg("line", { x1: padL, x2: W - padR, y1: yOf(0), y2: yOf(0), stroke: "#b9c2be" }));
  host.append(root);

  
  const legend = document.createElement("div");
  legend.className = "hist-legend small muted";
  legend.innerHTML =
    `<span><i style="background:${COLORS.Red}"></i>Red</span>` +
    `<span><i style="background:${COLORS.Blue}"></i>Blue</span>` +
    `<span><i style="background:#c3cbc7"></i>Waitlisted / cancelled</span>` +
    (months.length > shown.length ? `<span>Showing last ${shown.length} months</span>` : "");
  host.append(legend);
})();
