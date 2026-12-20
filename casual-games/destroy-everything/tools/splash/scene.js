// Shared building blocks of the promo pictures (start picture, app icon, store banner):
// burning city at night, explosions, rubble and embers, drawn into SVG layers.
// Everything is random but seeded, so each picture renders the same every time.
const NS = "http://www.w3.org/2000/svg";
const BG = "rgb(14,19,31)";
let seed = 7;
const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
function setSeed(value) { seed = value; }

function el(svg, tag, attrs) {
  const e = document.createElementNS(NS, tag);
  for (const k in attrs) e.setAttribute(k, attrs[k]);
  svg.appendChild(e);
  return e;
}

// Gradients and filters. cx/horizon place the glow; the layers below reuse them by id.
function sceneDefs(svg, cx, horizon) {
  const defs = el(svg, "defs", {});
  defs.innerHTML = `
 <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0" stop-color="${BG}"/><stop offset=".2" stop-color="#172142"/><stop offset=".4" stop-color="#2b2752"/>
  <stop offset=".52" stop-color="#5a2c55"/><stop offset=".6" stop-color="#b8452f"/><stop offset=".655" stop-color="#ff9a3c"/>
  <stop offset=".682" stop-color="#ffd27e"/><stop offset=".69" stop-color="#3a1d2a"/><stop offset="1" stop-color="${BG}"/></linearGradient>
 <radialGradient id="sun" cx="${cx}" cy="${horizon - 40}" r="520" gradientUnits="userSpaceOnUse">
  <stop offset="0" stop-color="#ffd27a" stop-opacity=".95"/><stop offset=".18" stop-color="#ff8a3a" stop-opacity=".7"/>
  <stop offset=".5" stop-color="#c03a4a" stop-opacity=".25"/><stop offset="1" stop-color="#c03a4a" stop-opacity="0"/></radialGradient>
 <radialGradient id="smoke"><stop offset="0" stop-color="#0d1222" stop-opacity=".6"/><stop offset="1" stop-color="#0d1222" stop-opacity="0"/></radialGradient>
 <radialGradient id="ember"><stop offset="0" stop-color="#fff1b8"/><stop offset=".4" stop-color="#ffab3d" stop-opacity=".9"/><stop offset="1" stop-color="#ff5a1f" stop-opacity="0"/></radialGradient>
 <linearGradient id="ray" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#ffcf7a" stop-opacity=".22"/><stop offset="1" stop-color="#ffcf7a" stop-opacity="0"/></linearGradient>
 <linearGradient id="edges" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="${BG}"/><stop offset=".1" stop-color="${BG}" stop-opacity="0"/>
  <stop offset=".9" stop-color="${BG}" stop-opacity="0"/><stop offset="1" stop-color="${BG}"/></linearGradient>
 <filter id="soft" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="22"/></filter>
 <filter id="blur3" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="3"/></filter>`;
  return defs;
}

function stars(svg, W, count, top, height) {
  for (let i = 0; i < count; i++) el(svg, "circle", { cx: rnd() * W, cy: top + rnd() * height, r: .6 + rnd() * 1.4, fill: "#cfe0ff", opacity: .15 + rnd() * .45 });
}

function rays(svg, x, y, count, spread, length) {
  for (let i = 0; i < count; i++) {
    const a = -Math.PI / 2 + (i - (count - 1) / 2) * spread + (rnd() - .5) * .08, w = .025 + rnd() * .03;
    el(svg, "path", { d: `M${x},${y} L${x + Math.cos(a - w) * length},${y + Math.sin(a - w) * length} L${x + Math.cos(a + w) * length},${y + Math.sin(a + w) * length} Z`, fill: "url(#ray)" });
  }
}

// A row of buildings from left to right, some broken, some with masts; lit windows.
function skyline(svg, W, H, base, minH, maxH, color, windows, step, x0 = -20) {
  let x = x0, d = `M${x0},${base}`;
  const lights = [];
  while (x < W + 20) {
    const w = step[0] + rnd() * step[1], h = minH + rnd() * (maxH - minH);
    const top = base - h;
    const broken = rnd() < .35;
    d += ` L${x},${top}`;
    if (broken) { d += ` L${x + w * .3},${top - 18 * rnd()} L${x + w * .55},${top + 22} L${x + w * .8},${top - 6}`; }
    else if (rnd() < .3) { d += ` L${x + w * .45},${top} L${x + w * .45},${top - 30 - rnd() * 40} L${x + w * .5},${top - 30 - rnd() * 40} L${x + w * .5},${top}`; }
    d += ` L${x + w},${top} L${x + w},${base - minH * .3 * rnd()}`;
    if (windows) for (let wy = top + 14; wy < base - 10; wy += 22) for (let wx = x + 8; wx < x + w - 10; wx += 18) if (rnd() < windows) lights.push([wx, wy]);
    x += w;
  }
  d += ` L${W + 20},${base} L${W + 20},${H} L${x0},${H} Z`;
  el(svg, "path", { d, fill: color });
  for (const [wx, wy] of lights) el(svg, "rect", { x: wx, y: wy, width: 6, height: 9, fill: rnd() < .7 ? "#ffb347" : "#7fd4ff", opacity: .35 + rnd() * .5 });
}

function smoke(svg, W, count, top, height) {
  for (let i = 0; i < count; i++) el(svg, "ellipse", { cx: rnd() * W, cy: top + rnd() * height, rx: 90 + rnd() * 150, ry: 60 + rnd() * 90, fill: "url(#smoke)", filter: "url(#soft)" });
}

// A tall building standing on the horizon, with a broken top.
function tower(svg, x, w, top, lean, base) {
  el(svg, "path", { d: `M${x},${base} L${x},${top + 30} L${x + w * .25 + lean},${top} L${x + w * .5 + lean},${top + 26} L${x + w * .75 + lean},${top - 8} L${x + w},${top + 34} L${x + w},${base} Z`, fill: "#171226" });
  for (let wy = top + 50; wy < base - 20; wy += 26) for (let wx = x + 10; wx < x + w - 12; wx += 20) if (rnd() < .3) el(svg, "rect", { x: wx, y: wy, width: 7, height: 10, fill: "#ffb347", opacity: .4 + rnd() * .4 });
}

// Fire ball with glow, rising smoke column and flying debris.
function explosion(svg, x, y, r, id) {
  const g = el(svg, "radialGradient", { id, cx: x, cy: y, r: r * 2.4, gradientUnits: "userSpaceOnUse" });
  g.innerHTML = '<stop offset="0" stop-color="#ffb24a" stop-opacity=".75"/><stop offset=".45" stop-color="#e0502a" stop-opacity=".35"/><stop offset="1" stop-color="#e0502a" stop-opacity="0"/>';
  el(svg, "circle", { cx: x, cy: y, r: r * 2.4, fill: `url(#${id})` });
  for (let k = 0; k < 9; k++) {
    const t = k / 8;
    el(svg, "ellipse", { cx: x + (rnd() - .5) * r * .8 + t * r * .5, cy: y - r * .6 - t * r * 3.2, rx: r * (.55 + t * .7), ry: r * (.45 + t * .4), fill: "#1a1424", opacity: .55 - t * .3, filter: "url(#soft)" });
  }
  for (let k = 0; k < 14; k++) {
    const a = rnd() * Math.PI * 2, d = rnd() * r * .55;
    el(svg, "circle", { cx: x + Math.cos(a) * d, cy: y + Math.sin(a) * d * .7 - r * .1, r: r * (.35 + rnd() * .3), fill: rnd() < .5 ? "#ff7a2a" : "#ff9a3c", opacity: .85 });
  }
  for (let k = 0; k < 8; k++) {
    const a = rnd() * Math.PI * 2, d = rnd() * r * .3;
    el(svg, "circle", { cx: x + Math.cos(a) * d, cy: y + Math.sin(a) * d * .7 - r * .1, r: r * (.2 + rnd() * .18), fill: rnd() < .5 ? "#ffd27a" : "#fff1c0" });
  }
  for (let k = 0; k < 10; k++) {
    const a = -Math.PI * (.1 + rnd() * .8), d = r * (1 + rnd() * 1.6), cx = x + Math.cos(a) * d, cy = y + Math.sin(a) * d, s = 4 + rnd() * 9;
    el(svg, "path", { d: `M${cx - s},${cy} L${cx},${cy - s * .7} L${cx + s * .9},${cy + s * .2} L${cx - s * .2},${cy + s * .8} Z`, fill: "#141824", transform: `rotate(${rnd() * 360} ${cx} ${cy})` });
  }
}

// Small fires in the near city.
function fires(svg, count, x0, width, base, height) {
  for (let i = 0; i < count; i++) {
    const fx = x0 + rnd() * width, fy = base - 40 - rnd() * height;
    el(svg, "ellipse", { cx: fx, cy: fy, rx: 26 + rnd() * 30, ry: 40 + rnd() * 40, fill: "#ff7a2a", opacity: .5, filter: "url(#soft)" });
    el(svg, "ellipse", { cx: fx, cy: fy + 10, rx: 10, ry: 18, fill: "#ffd27a", opacity: .8, filter: "url(#blur3)" });
  }
}

// Glowing cracks running sideways from a point on the ground.
function cracks(svg, cx, y, count) {
  for (let i = 0; i < count; i++) {
    let x = cx + (rnd() - .5) * 160, yy = y, d = `M${x},${yy}`;
    const dir = rnd() < .5 ? -1 : 1;
    for (let k = 0; k < 6; k++) { x += dir * (20 + rnd() * 40); yy += (rnd() - .3) * 24; d += ` L${x},${yy}`; }
    el(svg, "path", { d, stroke: "#ff9a3c", "stroke-width": 3, fill: "none", opacity: .75, filter: "url(#blur3)" });
    el(svg, "path", { d, stroke: "#ffe2a0", "stroke-width": 1.2, fill: "none", opacity: .9 });
  }
}

function rock(svg, cx, cy, s, color) {
  let d = "";
  const n = 6 + Math.floor(rnd() * 3);
  for (let k = 0; k < n; k++) { const a = k / n * Math.PI * 2, r = s * (.6 + rnd() * .5); d += (k ? " L" : "M") + (cx + Math.cos(a) * r) + "," + (cy + Math.sin(a) * r * .6); }
  el(svg, "path", { d: d + " Z", fill: color, stroke: "#06080e", "stroke-width": 3 });
}

function embers(svg, W, count, top, height) {
  for (let i = 0; i < count; i++) {
    const x = rnd() * W, y = top + rnd() * height, r = 1.5 + rnd() * 4.5;
    el(svg, "circle", { cx: x, cy: y, r: r * 2.6, fill: "url(#ember)", opacity: .5 + rnd() * .5 });
  }
}

// Vertical fade of a band into the background colour (from transparent at y0 to solid at y1).
function fade(svg, id, x, y, w, h, stops) {
  const g = el(svg, "linearGradient", { id, x1: 0, y1: 0, x2: 0, y2: 1 });
  g.innerHTML = stops.map(([o, a]) => `<stop offset="${o}" stop-color="${BG}" stop-opacity="${a}"/>`).join("");
  el(svg, "rect", { x, y, width: w, height: h, fill: `url(#${id})` });
}
