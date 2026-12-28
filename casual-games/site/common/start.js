"use strict";
// The start pages of both games: a city that breaks (in Block City also one to build), films per game mode, and the
// slider for the size or the choice of colour. No library, no request to others.
{
const calm = matchMedia("(prefers-reduced-motion: reduce)").matches, $ = (s, from = document) => from.querySelector(s), $$ = (s, from = document) => [...from.querySelectorAll(s)];

// ---- The city -------------------------------------------------------------------------------------------------
const hero = $(".hero"), canvas = $("canvas", hero), g = canvas.getContext("2d"), score = $(".score"), again = $(".again");
const town = hero.dataset.game === "block-city", tools = $$(".tools button", hero);
const hue = town ? { far: "#8cc4f2", ground: "#0a2a5c", kerb: "#ffc53d", sun: "#ffffff", door: "#0a2a5c", beam: ["#ffb02e66", "#ffd75e", "#fff"] }
	: { far: "#ee7d3f", ground: "#2b0d2e", kerb: "#4a1c47", sun: "#fff0b8", door: "#2b0d2e", beam: ["#19b7ff66", "#7fe6ff", "#fff"] };
const figure = new Image(); figure.src = town ? "img/hero.webp" : "img/mech.webp"; figure.onload = () => wake();
const WOOD = { c: "#e0ab62", d: "#a87434" };
const PAINT = town ? [["#cfd6de", "#a3adb9"], ["#c04b33", "#93331f"], ["#f6f1e6", "#d3cab6"], ["#ffc53d", "#d79a14"], ["#5b6b82", "#435064"]] : [["#2f6fe4", "#2458bd"], ["#f4ead8", "#d8c7ab"], ["#c8362f", "#9f2622"], ["#6c4bd1", "#5437ac"], ["#2ba7a0", "#1f827d"], ["#f08a24", "#c96b10"]];
let W, H, B, cols, rows, ground, grid, total, left, bits = [], puffs = [], shot = null, shake = 0, seen = true, busy = false, last = 0, played = false, me;
const wall = document.createElement("canvas"), w = wall.getContext("2d");
let seed; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;

function build() {
	const dpr = Math.min(devicePixelRatio || 1, 2); W = hero.clientWidth; H = hero.clientHeight;
	for (const c of [canvas, wall]) { c.width = W * dpr; c.height = H * dpr; }
	g.setTransform(dpr, 0, 0, dpr, 0, 0); w.setTransform(dpr, 0, 0, dpr, 0, 0);
	const phone = W < 760; B = Math.round(Math.max(15, Math.min(30, W / (phone ? 24 : 58))));
	ground = H - (phone ? town ? 190 : 128 : 112); cols = Math.ceil(W / B); rows = Math.floor(ground / B);
	const size = Math.min(phone ? 200 : 330, H * .36); me = { x: phone ? -size * .1 : W * .045, y: ground - size * .93 + 6, w: size, h: size, gx: .86, gy: .6 };
	if (town) {	// The figure flies beside the headline, on narrow screens below it, and never covers it.
		const under = $(".say").offsetTop + $(".say").offsetHeight + 16, room = phone ? ground - B * 6 - under : H * .44, h = Math.min(phone ? 215 : 400, room), s = h / 1.154;
		me = { x: phone ? 8 : W * .5, y: phone ? Math.max(under, ground - B * 7 - h) : H * .13, w: s, h, gx: .96, gy: .13 };
	}
	grid = Array.from({ length: cols }, () => Array(rows).fill(null)); seed = 77; total = 0; bits = []; puffs = []; shot = null;
	// Houses from left to right; the picture of the headline stays free.
	const top = Math.floor((ground - H * (phone ? .30 : .40)) / B);
	for (let x = town ? 0 : Math.floor((me.x + me.w * .72) / B); x < cols;) {
		const wide = 4 + Math.floor(rnd() * 4), right = x / cols > .62 && !phone, high = Math.max(4, Math.floor(top * (.5 + rnd() * .5) * (right ? 1.5 : 1) * (town && x * B < me.x + me.w && (x + wide) * B > me.x ? .5 : 1))), paint = PAINT[Math.floor(rnd() * PAINT.length)], gap = rnd() < .35 ? 1 : 0;
		for (let i = 0; i < wide && x + i < cols; i++) for (let y = 0; y < Math.min(high, rows); y++) {
			const edge = i === 0 || i === wide - 1 || y === high - 1, pane = !edge && y % 2 === 1 && (i % 2 === 1 || wide < 5), door = y === 0 && i === Math.floor(wide / 2);
			grid[x + i][y] = { c: door ? hue.door : pane ? (rnd() < .6 ? "#ffe58a" : "#7fc4ff") : paint[0], d: door ? hue.door : pane ? "#0003" : paint[1] }; total++;
		}
		x += wide + gap;
	}
	left = total; again.hidden = true; tell();
	paint(); wake();
}
// The standing city, drawn anew after every hit. Far houses are paler than the ones in front.
function paint() {
	w.clearRect(0, 0, W, H); seed = 5;
	w.fillStyle = hue.far; for (let x = 0; x < W;) { const n = Math.round(B * (3 + rnd() * 4)), h = B * Math.round(4 + rnd() * 9); w.fillRect(x, ground - h, n, h); x += n + Math.round(B * rnd()); }
	w.fillStyle = hue.ground; w.fillRect(0, ground, W, H - ground); w.fillStyle = hue.kerb; w.fillRect(0, ground, W, 7);
	grid.forEach((col, x) => col.forEach((b, y) => b && block(w, x * B, ground - (y + 1) * B, B, b)));
}
function block(c, x, y, s, b) { c.fillStyle = b.d; c.fillRect(x, y, s, s); c.fillStyle = b.c; c.fillRect(x + .5, y + .5, s - 1, s * .82); c.fillStyle = "#ffffff30"; c.fillRect(x + .5, y + .5, s - 1, s * .13); }
function take(x, y, vx, vy) {
	const b = grid[x][y]; if (!b) return; grid[x][y] = null; left--;
	if (bits.length < 420) bits.push({ x: (x + .5) * B, y: ground - (y + .5) * B, vx, vy, r: 0, vr: (Math.random() - .5) * 9, s: B * (.6 + Math.random() * .35), b, t: 0 });
}
function hit(px, py) {
	const cx = px / B, cy = (ground - py) / B, R = 2.9;
	for (let x = Math.max(0, Math.floor(cx - R)); x <= Math.min(cols - 1, cx + R); x++) for (let y = Math.max(0, Math.floor(cy - R)); y <= Math.min(rows - 1, cy + R); y++) {
		const dx = x + .5 - cx, dy = y + .5 - cy, d = Math.hypot(dx, dy); if (d < R - Math.random() * .6) take(x, y, dx * 95 + (Math.random() - .3) * 160, -dy * 95 - 160 - Math.random() * 190);
	}
	fall();
	for (let i = 0; i < 9; i++) puffs.push({ x: px, y: py, vx: (Math.random() - .5) * 210, vy: (Math.random() - .7) * 170, s: B * (1 + Math.random() * 1.5), t: 0, c: ["#fff3b0", "#ffc53d", "#ff7a1f", "#5b2a3a"][i % 4] });
	puffs.push({ x: px, y: py, vx: 0, vy: 0, s: B * 3.4, t: 0, c: "#fff", flash: true }); shake = calm ? 0 : 9; paint(); tell();
}
// What no longer stands on the ground comes down.
function fall() {
	const ok = new Set(), open = []; for (let x = 0; x < cols; x++) if (grid[x][0]) open.push([x, 0]);
	while (open.length) { const [x, y] = open.pop(), k = x * 1000 + y; if (x < 0 || y < 0 || x >= cols || y >= rows || !grid[x][y] || ok.has(k)) continue; ok.add(k); open.push([x + 1, y], [x - 1, y], [x, y + 1], [x, y - 1]); }
	for (let x = 0; x < cols; x++) for (let y = 0; y < rows; y++) if (grid[x][y] && !ok.has(x * 1000 + y)) take(x, y, (Math.random() - .5) * 70, 20 + Math.random() * 40);
}
// Block City: a wooden tower from the finger down to the next roof or the street.
function raise(px, py) {
	const x0 = Math.max(0, Math.min(cols - 3, Math.floor(px / B) - 1)), y1 = Math.max(0, Math.min(rows - 1, Math.floor((ground - py) / B)));
	for (let x = x0; x < x0 + 3 && x < cols; x++) for (let y = y1; y >= 0 && !grid[x][y]; y--) { grid[x][y] = WOOD; total++; left++; }
	fall(); paint(); tell(); wake();
}
function tell() { if (!played) return; const n = Math.round(100 * (total - left) / total); score.textContent = score.dataset.t.replace("%", n + " %"); again.hidden = n < 92; }
function fire(x, y) { if (tool === "build") return raise(x, y); y = Math.min(y, ground - B * .5); shot = { x, y, t: 0 }; hit(x, y); wake(); }

function frame(now) {
	const dt = Math.min(.033, (now - last) / 1000 || .016); last = now;
	g.clearRect(0, 0, W, H); g.save(); if (shake > .3) { g.translate((Math.random() - .5) * shake, (Math.random() - .5) * shake); shake *= .87; } else shake = 0;
	g.fillStyle = hue.sun; g.beginPath(); g.arc(W * .74, ground - H * .3, Math.min(W * .2, H * .25), 0, 7); g.fill();
	g.drawImage(wall, 0, 0, W, H);
	for (const b of bits) {
		b.t += dt; b.vy += 1150 * dt; b.x += b.vx * dt; b.y += b.vy * dt; b.r += b.vr * dt;
		if (b.y > ground - b.s / 2 && b.vy > 0) { b.y = ground - b.s / 2; b.vy *= -.34; b.vx *= .6; b.vr *= .5; }
		g.save(); g.translate(b.x, b.y); g.rotate(b.r); g.globalAlpha = Math.max(0, Math.min(1, (2.4 - b.t) * 2)); block(g, -b.s / 2, -b.s / 2, b.s, b.b); g.restore();
	}
	bits = bits.filter(b => b.t < 2.4);
	for (const p of puffs) { p.t += dt * (p.flash ? 7 : 1.9); p.x += p.vx * dt; p.y += p.vy * dt; g.globalAlpha = Math.max(0, 1 - p.t); g.fillStyle = p.c; g.beginPath(); g.arc(p.x, p.y, p.s * (.5 + p.t * .8), 0, 7); g.fill(); }
	g.globalAlpha = 1; puffs = puffs.filter(p => p.t < 1);
	const bob = town && !calm ? Math.sin(now / 520) * 9 : 0, gx = me.x + me.w * me.gx, gy = me.y + bob + me.h * me.gy;
	if (shot) {
		shot.t += dt; const a = Math.max(0, 1 - shot.t / .2); g.lineCap = "round";
		for (const [c, n] of [[hue.beam[0], 26], [hue.beam[1], 12], [hue.beam[2], 5]]) { g.strokeStyle = c; g.lineWidth = n * a + .1; g.beginPath(); g.moveTo(gx, gy); g.lineTo(shot.x, shot.y); g.stroke(); }
		if (!a) shot = null;
	}
	if (figure.complete && figure.naturalWidth) g.drawImage(figure, me.x - (shot ? 7 : 0), me.y + bob, me.w, me.h);
	g.restore();
	busy = seen && (town && !calm || bits.length || puffs.length || shot || shake); if (busy) requestAnimationFrame(frame);
}
function wake() { if (busy || !grid) return; busy = true; last = performance.now(); requestAnimationFrame(frame); }

let tool = "break";
for (const b of tools) b.addEventListener("click", () => { played = true; tool = b.dataset.tool; for (const o of tools) o.setAttribute("aria-pressed", o === b); });
let held = 0;
canvas.addEventListener("pointerdown", e => { played = true; held = e.timeStamp; const r = canvas.getBoundingClientRect(); fire(e.clientX - r.left, e.clientY - r.top); });
canvas.addEventListener("pointermove", e => { if (!e.buttons || e.timeStamp - held < 110) return; held = e.timeStamp; const r = canvas.getBoundingClientRect(); fire(e.clientX - r.left, e.clientY - r.top); });
again.addEventListener("click", build);
let wide = 0; const sizes = new ResizeObserver(() => { if (hero.clientWidth !== wide) { wide = hero.clientWidth; build(); } }); sizes.observe(hero);
const eyes = new IntersectionObserver(([e]) => { seen = e.isIntersecting; if (seen) wake(); }); eyes.observe(hero);
// Three shots show what this is, until somebody touches it.
if (!calm) [900, 2300, 3700].forEach((t, i) => setTimeout(() => { if (!played && seen && !document.hidden) { const x = W * (town ? [.84, .95, .76] : [.62, .86, .74])[i], c = grid[Math.min(cols - 1, Math.floor(x / B))]; fire(x, ground - Math.max(2, c.filter(Boolean).length * .55) * B); } }, t));

// ---- Films ----------------------------------------------------------------------------------------------------
for (const stage of $$(".stage")) {
	const film = $("video", stage), halt = $(".halt", stage), what = $(".what", stage), tabs = $$(".tabs button", stage); let run = !calm, near = false;
	const go = () => { if (run && near) film.play().catch(() => {}); else film.pause(); halt.textContent = run ? halt.dataset.stop : halt.dataset.go; };
	const show = tab => { for (const t of tabs) t.setAttribute("aria-pressed", t === tab); what.textContent = tab.dataset.what; film.poster = `clips/${tab.dataset.film}.webp`; film.src = `clips/${tab.dataset.film}.mp4`; go(); };
	for (const t of tabs) t.addEventListener("click", () => show(t));
	halt.hidden = false; halt.addEventListener("click", () => { run = !run; go(); }); go();
	const look = new IntersectionObserver(([e]) => { near = e.isIntersecting; go(); }, { threshold: .25 }); look.observe(stage);
}

// ---- Small to giant -------------------------------------------------------------------------------------------
if ($("#size")) {
const size = $("#size"), my = $(".me"), stand = $("#stand"), words = stand.dataset.words.split("|"), foes = $$(".foes button"), foe = $(".boss");
const grow = () => { const v = +size.value; my.style.setProperty("--s", .2 + v / 100 * 1.05); const mk = Math.min(4, 1 + Math.floor(v / 25)), file = mk === 4 ? "img/mech.webp" : `img/mk${mk}.webp`; if (!my.src.endsWith(file)) my.src = file; stand.textContent = words[mk - 1]; };
size.addEventListener("input", grow); grow();
for (const b of foes) b.addEventListener("click", () => { for (const f of foes) f.setAttribute("aria-pressed", f === b); foe.src = $("img", b).src; });
}

// ---- Your colour (Block City) ---------------------------------------------------------------------------------
const looks = $(".looks");
if (looks) for (const b of $$(".swatches button", looks)) b.addEventListener("click", () => {
	for (const o of $$(".swatches button", looks)) o.setAttribute("aria-pressed", o === b);
	$(".worn", looks).src = `img/look_${b.dataset.look}.webp`; looks.style.setProperty("--wall", b.dataset.wall);
});
}
