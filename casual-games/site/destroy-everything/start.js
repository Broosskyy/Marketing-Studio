// The robot runs down the page while you scroll, eats what is smaller than itself and grows, as in World Eater.
"use strict";
{
const FOOD = {
	scrapyard: ["tires", "toolbox", "battery", "crate", "hazard_barrel", "explosive"],
	reactor: ["console", "coolant", "plasma_battery", "engine", "vending", "swarm"],
	harbor: ["buoy", "bollard", "shipping_crate", "fuel_tank", "dumpster", "scout"],
	frost: ["truck", "runner", "shield_guard", "heavy", "container_blue", "container_red"],
	magma: ["shack", "crusher", "mortar", "warehouse", "bomber", "workshop"],
	neon: ["colossus", "sentinel", "leviathan", "frost_warden", "magma_titan"],
};
const calm = matchMedia("(prefers-reduced-motion:reduce)").matches;
const zones = [...document.querySelectorAll(".zone")], count = document.querySelector(".count"), last = document.querySelector(".last");
const robot = document.body.appendChild(Object.assign(document.createElement("div"), { className: "robot" }));
robot.setAttribute("aria-hidden", "true");
let things = [], W = 0, H = 0, eaten = 0, small = 0, large = 0, end = 0;
let x = 0, y = 0, size = 0, look = 1, stride = 0, gulp = 0, hand = -1, handUntil = 0;

const seeded = seed => () => (seed = seed * 16807 % 2147483647) / 2147483647;
const mix = (a, b, t) => a + (b - a) * t;
const expected = place => mix(small, large, Math.min(1, Math.max(0, place / end)));

// Lays the food out around the texts. Things eaten before stay eaten when the window changes its size.
function lay() {
	const had = new Map(things.map(t => [t.key, t.eaten]));
	things.forEach(t => t.el.remove());
	things = [];
	W = document.documentElement.clientWidth; H = innerHeight;
	small = W < 760 ? 62 : 84; large = W < 760 ? 190 : 330;
	const top = el => el.getBoundingClientRect().top + scrollY;
	end = top(last);
	const taken = [...document.querySelectorAll(".text>*,.last,.end")].map(el => { const r = el.getBoundingClientRect(); return [r.left - 14, r.top + scrollY - 14, r.right + 14, r.bottom + scrollY + 14]; });
	zones.forEach((zone, z) => {
		const dice = seeded(77 + z * 131), from = top(zone) + 40, to = Math.min(from + zone.offsetHeight - 60, end - 30), menu = FOOD[zone.dataset.floor], own = [];
		for (let tries = 0, n = 0; tries < 420 && n < 34; tries++) {
			const py = mix(from, to, dice()), big = dice() < .1, s = expected(py) * (big ? 1.25 : mix(.42, .82, dice())), px = mix(8, W - s - 8, dice());
			const box = [px, py, px + s, py + s], hits = (b, gap) => box[0] < b[2] + gap && box[2] > b[0] - gap && box[1] < b[3] + gap && box[3] > b[1] - gap;
			if (py + s > to || taken.some(b => hits(b, 0)) || own.some(b => hits(b, 10))) continue;
			own.push(box);
			const el = document.createElement("div"), key = z + "." + n, name = menu[Math.floor(dice() * menu.length)];
			el.className = "thing"; el.style.cssText = `left:${px}px;top:${py}px;width:${s}px;height:${s}px`;
			el.innerHTML = `<img src="img/${name}.webp" alt="" loading="lazy">`;
			el.setAttribute("aria-hidden", "true");
			document.body.append(el);
			const t = { el, key, x: px + s / 2, y: py + s / 2, s, eaten: !!had.get(key) };
			el.classList.toggle("gone", t.eaten);
			things.push(t);
			n++;
		}
	});
	tell();
}

function tell() { count.textContent = eaten ? count.dataset.t.replace("%", eaten) : ""; }

function crumbs(t) {
	if (calm) return;
	for (let i = 0; i < 9; i++) {
		const chip = document.createElement("i"), way = Math.random() * 6.3, far = t.s * mix(.5, 1.3, Math.random());
		chip.className = "chip";
		chip.style.cssText = `left:${t.x}px;top:${t.y}px;background:${["#ffd21f", "#e2662a", "#8b949a", "#3b4247"][i % 4]}`;
		document.body.append(chip);
		chip.animate([{ transform: "none" }, { transform: `translate(${Math.cos(way) * far}px,${Math.sin(way) * far}px) rotate(${way * 200}deg)`, opacity: 0 }], { duration: 420, easing: "cubic-bezier(.1,.7,.4,1)" }).onfinish = () => chip.remove();
	}
}

function eat(t) {
	t.eaten = true; eaten++; gulp = 1;
	crumbs(t);
	const done = () => t.el.classList.add("gone");
	if (calm) done();
	else t.el.animate([{ transform: "none" }, { transform: `translate(${x - t.x}px,${y - size * .15 - t.y}px) scale(.08) rotate(90deg)` }], { duration: 170, easing: "ease-in" }).onfinish = done;
	tell();
}

function step(dt, now) {
	// Straight down with the page, sideways to the finger or mouse, otherwise to the next bite.
	const goal = Math.min(scrollY + H * (W < 760 ? .7 : .6), end - large * .2), before = y, beforeX = x;
	y = Math.abs(goal - y) > H * 1.5 ? goal : mix(y, goal, calm ? 1 : 1 - Math.exp(-dt * 7));
	const reach = size * .5;
	let aim = x;
	if (now < handUntil) aim = hand;
	else {
		let best = 1e9;
		for (const t of things) {
			if (t.eaten || t.s > size * .98) continue;
			const ahead = t.y - y, cost = Math.abs(t.x - x) + Math.abs(ahead) * 1.4;
			if (ahead > -reach && ahead < H * .45 && cost < best) { best = cost; aim = t.x; }
		}
	}
	if (y > end - large * .6) aim = W < 760 ? W * .5 : W * .5;
	const pace = Math.max(260, Math.abs(y - before) / Math.max(dt, .001) * 1.1) * dt;
	x += Math.max(-pace, Math.min(pace, (aim - x) * Math.min(1, dt * 9)));
	x = Math.max(size * .42, Math.min(W - size * .42, x));
	const low = Math.min(before, y) - reach, high = Math.max(before, y) + reach;
	for (const t of things) {
		if (t.eaten || t.y < low || t.y > high || Math.abs(t.x - x) > reach + t.s * .3) continue;
		if (t.s <= size * .98) eat(t);
		else if (!calm && now > (t.shaken || 0)) { t.shaken = now + 700; t.el.animate([0, 9, -8, 5, 0].map(v => ({ transform: `translateX(${v}px)` })), 260); }
	}
	const whole = mix(small, large, Math.min(1, eaten / (things.length * .42)));
	size = mix(size, whole, calm ? 1 : Math.min(1, dt * 4));
	const run = Math.hypot(y - before, x - beforeX);
	stride += run / (size * .16);
	if (Math.abs(x - beforeX) > .6) look = x > beforeX ? 1 : -1;
	gulp = Math.max(0, gulp - dt * 6);
	robot.style.backgroundPositionX = Math.floor(stride % 8) / 7 * 100 + "%";
	robot.style.transform = `translate(${x - 50}px,${y - scrollY - 50}px) scale(${look * size / 100 * (1 + gulp * .16)},${size / 100 * (1 - gulp * .1)})`;
}

const start = () => {
	lay();
	size = small; x = W * (W < 760 ? .5 : .66); y = scrollY + H * (W < 760 ? .7 : .6);
	let then = performance.now();
	const frame = now => { step(Math.min(.05, (now - then) / 1000), now); then = now; requestAnimationFrame(frame); };
	requestAnimationFrame(frame);
};
addEventListener("pointermove", e => { if (e.pointerType === "mouse") { hand = e.clientX; handUntil = performance.now() + 1200; } });
addEventListener("pointerdown", e => { hand = e.clientX; handUntil = performance.now() + 1500; });
let wide = 0, wait = 0;
new ResizeObserver(() => { clearTimeout(wait); wait = setTimeout(() => { if (things.length && (document.documentElement.clientWidth !== wide || Math.abs(end - last.getBoundingClientRect().top - scrollY) > 4)) lay(); wide = document.documentElement.clientWidth; }, 200); }).observe(document.querySelector("main"));
document.fonts.ready.then(start);

// A scene plays only while it is in view.
const seen = new IntersectionObserver(list => list.forEach(({ target, isIntersecting }) => { if (isIntersecting && !target.dataset.off) target.play().catch(() => {}); else target.pause(); }), { threshold: .35 });
if (!calm) document.querySelectorAll("video").forEach(v => { seen.observe(v); v.addEventListener("click", () => { if (v.paused) { delete v.dataset.off; v.play(); } else { v.dataset.off = 1; v.pause(); } }); });
}
