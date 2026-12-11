//Field visualization on game page that puts the players in their positions
(() => {
  const host = document.getElementById("field-viz");
  const data = document.getElementById("roster-data");
  if (!host || !data) return;

  const NS = "http://www.w3.org/2000/svg";
  const W = 700, H = 420;
  const COLORS = { Red: "#d63b3b", Blue: "#2f62d6" };
  // x placement
  const LINES = [
    { key: "Goalkeeper", x: 50 },
    { key: "Defender", x: 125 },
    { key: "Midfielder", x: 210 },
    { key: "Forward", x: 295 },
  ];
  const meId = host.dataset.meId ? Number(host.dataset.meId) : null;

  const roster = JSON.parse(data.textContent);
  const onField = roster.filter((r) => r.status === "registered");
  const bench = roster.filter((r) => r.status === "waitlisted");

  function svg(tag, attrs = {}, children = []) {
    const e = document.createElementNS(NS, tag);
    for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v);
    children.forEach((c) => e.append(c));
    return e;
  }

  function shortName(full) {
    const parts = full.trim().split(/\s+/);
    return parts.length > 1 ? `${parts[0]} ${parts[parts.length - 1][0]}.` : parts[0];
  }
  function initials(full) {
    return full.trim().split(/\s+/).slice(0, 2).map((p) => p[0].toUpperCase()).join("");
  }

  function drawPitch(root) {
    const line = { fill: "none", stroke: "rgba(255,255,255,.8)", "stroke-width": 2 };
    const stripes = 10;
    for (let i = 0; i < stripes; i++) {
      root.append(svg("rect", {
        x: (W / stripes) * i, y: 0, width: W / stripes, height: H,
        fill: i % 2 ? "#268050" : "#2a8a57",
      }));
    }
    const m = 14; //spacing
    root.append(svg("rect", { ...line, x: m, y: m, width: W - 2 * m, height: H - 2 * m }));
    root.append(svg("line", { ...line, x1: W / 2, y1: m, x2: W / 2, y2: H - m }));
    root.append(svg("circle", { ...line, cx: W / 2, cy: H / 2, r: 48 }));
    root.append(svg("circle", { cx: W / 2, cy: H / 2, r: 3, fill: "rgba(255,255,255,.8)" }));
    for (const side of [0, 1]) {
      const bx = side ? W - m : m, dir = side ? -1 : 1;
      root.append(svg("rect", { ...line, x: side ? bx - 90 : bx, y: H / 2 - 100, width: 90, height: 200 }));
      root.append(svg("rect", { ...line, x: side ? bx - 36 : bx, y: H / 2 - 52, width: 36, height: 104 }));
      root.append(svg("circle", { cx: bx + dir * 62, cy: H / 2, r: 2.5, fill: "rgba(255,255,255,.8)" }));
    }
  }

  function jersey(p, team, x, y) { //creating the jersey
    const color = COLORS[team];
    const isMe = meId !== null && p.player_id === meId;
    const g = svg("g", { class: "field-player", transform: `translate(${x},${y})`, tabindex: 0 });
    const label = `${p.player_name} · ${p.position || "Any position"} · ${team}`;
    g.append(svg("title", {}, [document.createTextNode(label)]));
    if (isMe) g.append(svg("circle", { r: 26, fill: "none", stroke: "#fff", "stroke-width": 2, "stroke-dasharray": "4 3" }));
    g.append(svg("path", {
      d: "M-13,-9 L-6,-15 Q0,-10 6,-15 L13,-9 L10,-2 L7,-4 L7,13 L-7,13 L-7,-4 L-10,-2 Z",
      fill: color, stroke: "#fff", "stroke-width": 1.6, "stroke-linejoin": "round",
    }));
    const t = svg("text", {
      y: 6, "text-anchor": "middle", fill: "#fff", "font-size": 8, "font-weight": 700,
    });
    t.textContent = initials(p.player_name);
    g.append(t);
    const name = svg("text", {
      y: 29, "text-anchor": "middle", fill: "#fff", "font-size": 11, "font-weight": 600,
      stroke: "rgba(0,0,0,.45)", "stroke-width": 3, "paint-order": "stroke",
    });
    name.textContent = shortName(p.player_name);
    g.append(name);
    const a = svg("a", { href: `/players/${p.player_id}` }, [g]);
    return a;
  }

  // make the formatiom
  function placeTeam(root, team) {
    const players = onField.filter((r) => r.team === team);
    const buckets = new Map(LINES.map((l) => [l.key, []]));
    // no listed position goes backwards
    const unassigned = [];
    players.forEach((p) => (buckets.has(p.position) ? buckets.get(p.position).push(p) : unassigned.push(p)));
    unassigned.forEach((p) => {
      const order = ["Midfielder", "Defender", "Forward"];
      order.sort((a, b) => buckets.get(a).length - buckets.get(b).length);
      buckets.get(order[0]).push(p);
    });
    // keeper in goal
    const gk = buckets.get("Goalkeeper");
    while (gk.length > 1) buckets.get("Defender").push(gk.pop());

    LINES.forEach((l) => {
      const row = buckets.get(l.key);
      row.forEach((p, i) => {
        const x = team === "Red" ? l.x : W - l.x;
        const y = ((i + 1) * (H - 40)) / (row.length + 1) + 20;
        root.append(jersey(p, team, x, y));
      });
    });
    return players.length;
  }


  //render
  function render() {
    host.classList.remove("viz-placeholder");
    host.classList.add("field-viz");
    host.replaceChildren();
    const root = svg("svg", {
      viewBox: `0 0 ${W} ${H}`, role: "img", class: "field-svg",
      "aria-label": "Line-up on the pitch: Red on the left, Blue on the right",
    });
    drawPitch(root);
    const nRed = placeTeam(root, "Red");
    const nBlue = placeTeam(root, "Blue");
    if (!nRed && !nBlue) {
      const t = svg("text", { x: W / 2, y: H / 2 - 40, "text-anchor": "middle", fill: "#fff", "font-size": 16 });
      t.textContent = "No registered players yet";
      root.append(t);
    }
    host.append(root);

    const foot = document.createElement("div");
    foot.className = "field-legend muted small";
    foot.innerHTML =
      `<span class="team-chip team-red">Red · ${nRed}</span> ` +
      `<span class="team-chip team-blue">Blue · ${nBlue}</span> ` +
      (nRed !== nBlue ? `<span>Teams are uneven by ${Math.abs(nRed - nBlue)}.</span> ` : "") +
      `<span>Goalkeepers at the back, forwards up front. Click a shirt to open the player.</span>`;
    host.after(foot);

    if (bench.length) {
      const b = document.createElement("div");
      b.className = "field-bench small";
      b.append("Waitlist: ");
      bench.forEach((p, i) => {
        const a = document.createElement("a");
        a.href = `/players/${p.player_id}`;
        a.textContent = `${p.player_name} (${p.team})`;
        b.append(a, i < bench.length - 1 ? ", " : "");
      });
      foot.after(b);
    }
  }

  render();
})();
