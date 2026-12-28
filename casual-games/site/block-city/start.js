// Shows the city of the game (world.js, exported from it) in the browser: turn it, break it, build in it.
"use strict";
{
const $ = q => document.querySelector(q), all = q => [...document.querySelectorAll(q)];
const calm = matchMedia("(prefers-reduced-motion:reduce)").matches;
const box = $(".city"), canvas = $(".city canvas"), told = $(".broken"), { w: W, h: H, d: D } = WORLD;
document.documentElement.classList.add("js");

// Places: what the camera looks at, from which side, how far away, and who stands there.
const men = (look, list) => list.map(([x, y, z, turn]) => ({ look, x, y, z, turn }));
const PLACES = {
	city: { at: [71.4, 38.75, 112], yaw: .5, pitch: .3, far: 3.9, men: men("fly", [[72, 37.6, 112, 3.0]]) },
	last: { at: [113.4, 36.4, 114.4], yaw: .72, pitch: .3, far: 6.6, men: [...men("fly", [[111.4, 36.2, 114.6, -1.9]]), ...men("fight_red", [[115.4, 35, 113.2, 1.9], [119, 35, 113.6, 1.6]])] },
	team: { at: [72, 4.6, 72], yaw: .04, pitch: .2, far: 12.4, men: [...men("fight_blue", [[66, 3, 74, -1.6], [67, 3, 71, -1.5], [68, 3, 76, -1.4], [64, 3, 72, -1.6], [68.5, 3, 68.5, -1.7]]), ...men("fight_red", [[76, 3, 73, 1.6], [77.5, 3, 70, 1.5], [75.5, 3, 76.2, 1.8], [79, 3, 74, 1.6], [76, 3, 68, 1.4]])] },
	duel: { at: [57, 4.5, 88], yaw: .35, pitch: .13, far: 6.4, men: [...men("fight_blue", [[55.3, 3, 88, -1.57]]), ...men("fight_red", [[58.7, 3, 88, 1.57]])] },
	build: { at: [117, 5.5, 25], yaw: .7, pitch: .36, far: 19, build: true, men: men("fight_blue", [[113, 3, 29, 2.4]]) },
	facts: { at: [72, 6, 72], yaw: -.75, pitch: .62, far: 105, men: men("fly", [[72, 40, 72, .8]]) },
};
const TOP = [0, 0, 1, 2, 3, 4, 5, 6, 8, 11, 11, 11, 11, 11, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 16, 15];
const SIDE = [0, 8, 8, 8, 8, 8, 5, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 11, 21, 22, 23, 24, 25, 26, 27, 28, 29, 16, 15];
const C = 16, BUILT = 27, POLE = 30, LAMP = 31, SUN = norm([-.52, .72, .46]);

function norm(v) { const l = Math.hypot(...v); return v.map(a => a / l); }
const bytes = text => Uint8Array.from(atob(text), c => c.charCodeAt(0));
const whole = new Uint8Array(W * H * D);
{ const packed = bytes(WORLD.cells); let i = 0; for (let k = 0; k < packed.length; k += 2) { whole.fill(packed[k + 1], i, i + packed[k]); i += packed[k]; } }
const cells = whole.slice();
const kind = (x, y, z) => x < 0 || y < 0 || z < 0 || x >= W || y >= H || z >= D ? 0 : cells[y * W * D + z * W + x];
const full = (x, y, z) => { const k = kind(x, y, z); return k > 0 && k < POLE; };

const gl = canvas.getContext("webgl2", { antialias: true, powerPreference: "high-performance" });

// ---------------------------------------------------------------- drawing
function program(vertex, fragment) {
	const p = gl.createProgram();
	for (const [type, code] of [[gl.VERTEX_SHADER, vertex], [gl.FRAGMENT_SHADER, fragment]]) {
		const s = gl.createShader(type);
		gl.shaderSource(s, "#version 300 es\nprecision highp float;precision highp int;precision highp sampler2DArray;\n" + code);
		gl.compileShader(s);
		gl.attachShader(p, s);
	}
	gl.linkProgram(p);
	if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(p));
	const u = {};
	for (let i = 0; i < gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i++) { const { name } = gl.getActiveUniform(p, i); u[name] = gl.getUniformLocation(p, name); }
	return { p, u };
}
const AIR = `uniform vec3 eye;const vec3 SKY=vec3(.40,.60,.80);
vec3 finish(vec3 c,vec3 at){float f=1.-exp(-pow(distance(at,eye)/330.,1.8));c=mix(c,SKY,f);c=c*1.18*(1.+c*.12)/(1.+c*.42);return pow(c,vec3(1./2.2));}
vec3 lit(vec3 paint,vec3 n,float sun,float open){vec3 s=vec3(${SUN.map(a => a.toFixed(4))});
return paint*(mix(vec3(.30,.27,.25),vec3(.50,.62,.80),n.y*.5+.5)*open+vec3(2.6,2.25,1.75)*max(dot(n,s),0.)*sun);}`;
const FACE = `const vec3 N[6]=vec3[6](vec3(1,0,0),vec3(-1,0,0),vec3(0,1,0),vec3(0,-1,0),vec3(0,0,1),vec3(0,0,-1));
vec2 sheet(int f,vec3 p){return f<2?vec2(f==0?-p.z:p.z,-p.y):f<4?p.xz:vec2(f==4?p.x:-p.x,-p.y);}`;
let blocks, bodies, bits, glow, tiles = null;
const chunks = new Map(), models = {};

function setUp() {
	blocks = program(`layout(location=0) in vec4 a;layout(location=1) in vec4 b;uniform mat4 view;out vec3 at;out vec2 light;flat out int tile;flat out int f;
	void main(){at=a.xyz/32.;int k=int(a.w);f=k&7;tile=k>>3;light=b.xy;gl_Position=view*vec4(at,1.);}`,
	`uniform sampler2DArray paint;in vec3 at;in vec2 light;flat in int tile;flat in int f;out vec4 o;${AIR}${FACE}
	void main(){vec3 c=pow(texture(paint,vec3(sheet(f,at),tile)).rgb,vec3(2.2));vec3 r=lit(c,N[f],light.x,light.y);if(tile==15)r+=c*.9;o=vec4(finish(r,at),1.);}`);
	bodies = program(`layout(location=0) in vec3 a;layout(location=1) in vec3 n;layout(location=2) in vec3 c;uniform mat4 view;uniform vec4 put;uniform vec2 tilt;out vec3 at,way,tone;
	vec3 spin(vec3 p){float s=sin(tilt.x),k=cos(tilt.x);p=vec3(p.x,p.y*k-p.z*s,p.y*s+p.z*k);s=sin(put.w);k=cos(put.w);return vec3(p.x*k+p.z*s,p.y,-p.x*s+p.z*k);}
	void main(){vec3 p=a*8.19175;at=spin(p)+put.xyz;way=spin(n*2.-1.);tone=c;gl_Position=view*vec4(at,1.);}`,
	`in vec3 at,way,tone;out vec4 o;${AIR}void main(){vec3 n=normalize(way),c=pow(tone,vec3(2.2));vec3 r=lit(c,n,1.,1.);float e=pow(1.-max(dot(n,normalize(eye-at)),0.),3.);o=vec4(finish(r+vec3(.25,.32,.4)*e,at),1.);}`);
	bits = program(`layout(location=0) in vec3 a;layout(location=1) in vec4 b;layout(location=2) in vec2 c;uniform mat4 view;out vec3 at,own;flat out int tile;flat out int f;${FACE}
	void main(){f=gl_VertexID/6;tile=int(c.y);own=a;float s=sin(c.x),k=cos(c.x);vec3 p=(a-.5)*b.w;p=vec3(p.x*k-p.y*s,p.x*s+p.y*k,p.z);p=vec3(p.x*k+p.z*s,p.y,-p.x*s+p.z*k);at=b.xyz+p;gl_Position=view*vec4(at,1.);}`,
	`uniform sampler2DArray paint;in vec3 at,own;flat in int tile;flat in int f;out vec4 o;${AIR}${FACE}void main(){vec3 c=pow(texture(paint,vec3(sheet(f,own),tile)).rgb,vec3(2.2));o=vec4(finish(lit(c,N[f],1.,1.),at),1.);}`);
	glow = program(`layout(location=1) in vec4 b;layout(location=2) in vec4 c;uniform mat4 view;uniform vec3 right,up;out vec2 q;out vec4 tone;
	void main(){q=vec2(gl_VertexID&1,gl_VertexID>>1)*2.-1.;tone=c;vec3 p=c.a<0.?vec3(q.x,0.,q.y):right*q.x+up*q.y;gl_Position=view*vec4(b.xyz+p*b.w,1.);}`,
	`in vec2 q;in vec4 tone;out vec4 o;void main(){float r=dot(q,q);if(r>1.)discard;float a=abs(tone.a)*(tone.a<0.?(1.-r):smoothstep(1.,.55,r));o=vec4(tone.rgb,a);}`);
	const cube = [];
	for (let f = 0; f < 6; f++) for (const [i, j] of [[0, 0], [1, 0], [1, 1], [0, 0], [1, 1], [0, 1]]) { const p = [0, 0, 0], a = f >> 1; p[a] = f % 2 ? 0 : 1; p[(a + 1) % 3] = i; p[(a + 2) % 3] = j; cube.push(...p); }
	bits.vao = flock(6, [4, 2], new Float32Array(cube));
	glow.vao = flock(0, [4, 4]);
	for (const [name, m] of Object.entries(WORLD.models)) {
		const vao = gl.createVertexArray(), order = bytes(m.corners);
		gl.bindVertexArray(vao);
		buffer(new Int16Array(bytes(m.spots).buffer)); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 3, gl.SHORT, true, 0, 0);
		buffer(bytes(m.looks));
		for (const i of [1, 2]) { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, 3, gl.UNSIGNED_BYTE, true, 6, (i - 1) * 3); }
		gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, order, gl.STATIC_DRAW);
		models[name] = { vao, n: order.length / 2 };
	}
	gl.bindVertexArray(null);
	gl.enable(gl.DEPTH_TEST);
	gl.blendFuncSeparate(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA, gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
}
function buffer(data) { const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, data, gl.STATIC_DRAW); return b; }
// One shape many times: cubes that fly about, sparks and shadows.
function flock(corner, parts, shape) {
	const vao = gl.createVertexArray();
	gl.bindVertexArray(vao);
	if (shape) { buffer(shape); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 0, 0); }
	const data = buffer(new Float32Array(1)), wide = parts.reduce((a, b) => a + b);
	parts.reduce((from, n, i) => { gl.enableVertexAttribArray(i + 1); gl.vertexAttribPointer(i + 1, n, gl.FLOAT, false, wide * 4, from * 4); gl.vertexAttribDivisor(i + 1, 1); return from + n; }, 0);
	return { vao, data, wide };
}
async function paints() {
	const sheet = new Image();
	sheet.src = "img/blocks.webp";
	await sheet.decode();
	const one = Object.assign(document.createElement("canvas"), { width: 128, height: 128 }), pen = one.getContext("2d");
	const t = gl.createTexture();
	gl.bindTexture(gl.TEXTURE_2D_ARRAY, t);
	gl.texStorage3D(gl.TEXTURE_2D_ARRAY, 8, gl.RGBA8, 128, 128, 30);
	for (let i = 0; i < 30; i++) { pen.drawImage(sheet, i % 5 * 128, Math.floor(i / 5) * 128, 128, 128, 0, 0, 128, 128); gl.texSubImage3D(gl.TEXTURE_2D_ARRAY, 0, 0, 0, i, 128, 128, 1, gl.RGBA, gl.UNSIGNED_BYTE, one); }
	gl.generateMipmap(gl.TEXTURE_2D_ARRAY);
	gl.texParameteri(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
	const sharp = gl.getExtension("EXT_texture_filter_anisotropic");
	if (sharp) gl.texParameterf(gl.TEXTURE_2D_ARRAY, sharp.TEXTURE_MAX_ANISOTROPY_EXT, 8);
	tiles = t;
}

// ---------------------------------------------------------------- blocks to triangles
const shade = [.45, .66, .84, 1];
function sunlit(x, y, z) {
	for (let i = 0; i < 70; i++) {
		if (y >= H) return 1;
		if (full(Math.floor(x), Math.floor(y), Math.floor(z))) return 0;
		x += SUN[0] * .7; y += SUN[1] * .7; z += SUN[2] * .7;
	}
	return 1;
}
function face(out, f, at, much, tile, thin) {
	const a = f >> 1, b = (a + 1) % 3, c = (a + 2) % 3, dir = f % 2 ? -1 : 1, base = out.n, spots = out.spots, light = out.light;
	const cell = at.map(Math.floor), dark = [];
	for (const [i, j] of [[0, 0], [1, 0], [1, 1], [0, 1]]) {
		const p = at.slice();
		if (dir > 0) p[a] += much[a];
		p[b] += i * much[b]; p[c] += j * much[c];
		let open = 3;
		const probe = p.slice();
		probe[a] += dir * .06; probe[b] += i ? -.12 : .12; probe[c] += j ? -.12 : .12;
		if (!thin) {
			const q = cell.slice(); q[a] += dir;
			const s = q.slice(), t = q.slice(), u = q.slice();
			s[b] += i ? 1 : -1; t[c] += j ? 1 : -1; u[b] = s[b]; u[c] = t[c];
			const one = full(...s), two = full(...t);
			open = one && two ? 0 : 3 - one - two - full(...u);
		}
		dark.push(open);
		spots.push(p[0] * 32, p[1] * 32, p[2] * 32, tile << 3 | f);
		light.push((dir * SUN[a] > 0 ? sunlit(...probe) : 0) * 255, shade[open] * 255, 0, 0);
	}
	const turn = dark[0] + dark[2] < dark[1] + dark[3] ? [1, 2, 3, 1, 3, 0] : [0, 1, 2, 0, 2, 3];
	for (const k of dir > 0 ? turn : turn.reverse()) out.corners.push(base + k);
	out.n += 4;
}
const STEPS = [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]], ONE = [1, 1, 1];
function mesh(key) {
	const [cx, cy, cz] = key.split(",").map(Number), out = { n: 0, spots: [], light: [], corners: [] };
	for (let y = cy * C; y < Math.min(H, cy * C + C); y++) for (let z = cz * C; z < cz * C + C; z++) for (let x = cx * C; x < cx * C + C; x++) {
		const k = kind(x, y, z);
		if (!k) continue;
		if (k >= POLE) { thin(out, k, x, y, z); continue; }
		for (let f = 0; f < 6; f++) { const s = STEPS[f]; if (y + s[1] >= 0 && !full(x + s[0], y + s[1], z + s[2])) face(out, f, [x, y, z], ONE, f === 2 ? TOP[k] : f === 3 && k === 7 ? 8 : SIDE[k]); }
	}
	let c = chunks.get(key);
	if (!c) { c = { vao: gl.createVertexArray(), a: gl.createBuffer(), b: gl.createBuffer(), i: gl.createBuffer() }; chunks.set(key, c); }
	c.n = out.corners.length;
	gl.bindVertexArray(c.vao);
	gl.bindBuffer(gl.ARRAY_BUFFER, c.a); gl.bufferData(gl.ARRAY_BUFFER, new Int16Array(out.spots), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 4, gl.SHORT, false, 0, 0);
	gl.bindBuffer(gl.ARRAY_BUFFER, c.b); gl.bufferData(gl.ARRAY_BUFFER, new Uint8Array(out.light), gl.STATIC_DRAW); gl.enableVertexAttribArray(1); gl.vertexAttribPointer(1, 4, gl.UNSIGNED_BYTE, true, 0, 0);
	gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, c.i); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, new Uint32Array(out.corners), gl.STATIC_DRAW);
	gl.bindVertexArray(null);
}
// Lamp posts and their lights are thinner than a block.
function thin(out, k, x, y, z) {
	const add = (at, much, tile) => { for (let f = 0; f < 6; f++) face(out, f, at, much, tile, true); };
	if (k === POLE) { add([x + .42, y, z + .42], [.16, 1, .16], 16); return; }
	const l = kind(x - 1, y, z) === POLE, r = kind(x + 1, y, z) === POLE, b = kind(x, y, z + 1) === POLE, side = l || r;
	add(side ? [x + (l ? -.5 : .2), y + .8, z + .45] : [x + .45, y + .8, z + (b ? .2 : -.5)], side ? [1.3, .1, .1] : [.1, .1, 1.3], 16);
	add(side ? [x + .22, y + .66, z + .36] : [x + .36, y + .66, z + .22], side ? [.56, .14, .28] : [.28, .14, .56], 15);
}

// ---------------------------------------------------------------- breaking and building
const dirty = new Set(), pieces = [], sparks = [], waiting = [];
let broken = 0;
function put(x, y, z, k) {
	if (x < 0 || y < 0 || z < 0 || x >= W || y >= H || z >= D) return;
	cells[y * W * D + z * W + x] = k;
	for (const [i, j, l] of [[0, 0, 0], ...STEPS]) { const a = x + i, b = y + j, c = z + l; if (a >= 0 && b >= 0 && c >= 0 && a < W && b < H && c < D) dirty.add([a >> 4, b >> 4, c >> 4].join()); }
}
function ray(from, way, reach) {
	const cell = from.map(Math.floor), step = way.map(Math.sign), next = way.map(a => Math.abs(1 / a)), side = from.map((a, i) => way[i] > 0 ? (cell[i] + 1 - a) * next[i] : (a - cell[i]) * next[i]);
	let far = 0, face = 1;
	while (far < reach) {
		const k = kind(...cell);
		if (k && far > .01) return { cell, k, far, face, step };
		face = side[0] < side[1] ? side[0] < side[2] ? 0 : 2 : side[1] < side[2] ? 1 : 2;
		far = side[face]; side[face] += next[face]; cell[face] += step[face];
	}
	return null;
}
function fly(x, y, z, k, from, power) {
	if (pieces.length > 420) return;
	const a = [x + .5 - from[0], y + .5 - from[1] + .6, z + .5 - from[2]], l = Math.hypot(...a) || 1;
	pieces.push({ x: x + .5, y: y + .5, z: z + .5, vx: a[0] / l * power * (.5 + Math.random()), vy: a[1] / l * power + 3 + Math.random() * 4, vz: a[2] / l * power * (.5 + Math.random()), s: .3 + Math.random() * .4, turn: Math.random() * 6, tile: SIDE[k] || 0, life: 2.4 + Math.random() * 1.6 });
}
function boom(at, r) {
	const gone = [], c = at.map(Math.floor), n = Math.ceil(r);
	for (let y = -n; y <= n; y++) for (let z = -n; z <= n; z++) for (let x = -n; x <= n; x++) {
		const p = [c[0] + x, c[1] + y, c[2] + z], k = kind(...p);
		if (k && p[1] > 0 && Math.hypot(p[0] + .5 - at[0], p[1] + .5 - at[1], p[2] + .5 - at[2]) < r + Math.random() * .5) gone.push([p, k]);
	}
	for (const [p, k] of gone) { put(...p, 0); if (Math.random() < .55) fly(...p, k, at, 8); }
	broken += gone.length + drop(gone.map(g => g[0]), at);
	for (let i = 0; i < (calm ? 0 : 26); i++) {
		const hot = i < 15, v = norm([Math.random() - .5, Math.random() - .3, Math.random() - .5]);
		sparks.push({ x: at[0] + v[0] * r * .4, y: at[1] + v[1] * r * .4, z: at[2] + v[2] * r * .4, vx: v[0] * (hot ? 5 : 3), vy: v[1] * 5 + (hot ? 0 : 1.5), vz: v[2] * (hot ? 5 : 3), s: hot ? 1.3 : 1.7, grow: hot ? 1.2 : 1.6, tone: hot ? [1, .55 + Math.random() * .4, .12] : [.24, .23, .22], life: hot ? .4 + Math.random() * .2 : 1 + Math.random() * .5, age: hot ? 0 : -.08 });
	}
	tell();
}
// What no longer stands on anything falls down, as in the game.
function drop(gone, at) {
	let fallen = 0;
	const known = new Set(), id = p => p[1] * W * D + p[2] * W + p[0];
	for (const g of gone) for (const s of STEPS) {
		const first = [g[0] + s[0], g[1] + s[1], g[2] + s[2]];
		if (!kind(...first) || known.has(id(first))) continue;
		const group = [first], own = new Set([id(first)]);
		let stands = false;
		for (let i = 0; i < group.length && !stands; i++) {
			if (group[i][1] < 3 || group.length > 9000) { stands = true; break; }
			for (const t of STEPS) { const p = [group[i][0] + t[0], group[i][1] + t[1], group[i][2] + t[2]]; if (!kind(...p) || own.has(id(p))) continue; if (known.has(id(p))) { stands = true; break; } own.add(id(p)); group.push(p); }
		}
		if (stands) { own.forEach(i => known.add(i)); continue; }
		const some = Math.min(1, 160 / group.length);
		for (const p of group) { const k = kind(...p); put(...p, 0); if (Math.random() < some) fly(...p, k, [at[0], p[1] + 2, at[2]], 2); }
		fallen += group.length;
	}
	return fallen;
}
function wall(hit) {
	const p = hit.cell.slice();
	p[hit.face] -= hit.step[hit.face];
	const alongX = Math.abs(Math.cos(cam.yaw)) > Math.abs(Math.sin(cam.yaw));
	for (let y = 0; y < 4; y++) for (let i = -2; i < 3; i++) waiting.push({ at: [p[0] + (alongX ? i : 0), p[1] + y, p[2] + (alongX ? 0 : i)], in: calm ? 0 : y * .05 + (i + 2) * .015 });
}
function tell() {
	told.hidden = !broken;
	told.firstElementChild.textContent = told.dataset.t.replace("%", broken.toLocaleString(document.documentElement.lang));
}
function mend() {
	for (let i = 0; i < cells.length; i++) if (cells[i] !== whole[i]) put(i % W, Math.floor(i / W / D), Math.floor(i / W) % D, whole[i]);
	pieces.length = sparks.length = waiting.length = broken = 0;
	tell();
}

// ---------------------------------------------------------------- camera
const cam = { at: [0, 0, 0], yaw: 0, pitch: 0, far: 1 }, goal = { at: [0, 0, 0], yaw: 0, pitch: 0, far: 1 };
let place = PLACES.city, eye = [0, 0, 0], view, axes, building = false, touched = false, clock = 0;
function look(width, height) {
	const { yaw, pitch } = cam, back = [Math.sin(yaw) * Math.cos(pitch), Math.sin(pitch), Math.cos(yaw) * Math.cos(pitch)];
	const stop = ray(cam.at, back.map(a => a || 1e-6), cam.far + .4), far = stop ? Math.max(1.6, stop.far - .5) : cam.far;
	eye = cam.at.map((a, i) => a + back[i] * far);
	eye[1] = Math.max(3.4, eye[1]);
	const right = [Math.cos(yaw), 0, -Math.sin(yaw)], up = [-Math.sin(yaw) * Math.sin(pitch), Math.cos(pitch), -Math.cos(yaw) * Math.sin(pitch)], dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
	const t = 1 / Math.tan(height > width ? .62 : .5), s = t * height / width, n = .2, f = 400, A = (f + n) / (n - f), B = 2 * f * n / (n - f), x = -dot(right, eye), y = -dot(up, eye), z = -dot(back, eye);
	axes = { right, up, back, s, t };
	view = new Float32Array([s * right[0], t * up[0], A * back[0], -back[0], s * right[1], t * up[1], A * back[1], -back[1], s * right[2], t * up[2], A * back[2], -back[2], s * x, t * y, A * z + B, -z]);
}
function wayTo(px, py) {
	const r = canvas.getBoundingClientRect(), x = ((px - r.left) / r.width * 2 - 1) / axes.s, y = (1 - (py - r.top) / r.height * 2) / axes.t;
	return norm([0, 1, 2].map(i => axes.right[i] * x + axes.up[i] * y - axes.back[i]));
}
function visit(name, jump) {
	place = PLACES[name] || PLACES.city; clock = 0;
	const phone = canvas.clientWidth < canvas.clientHeight * 1.1;
	Object.assign(goal, { at: place.at.slice(), yaw: place.yaw, pitch: place.pitch, far: place.far * (phone ? 1.12 : 1) });
	if (jump) Object.assign(cam, goal, { at: goal.at.slice() });
	touched = false;
	use(!!place.build);
}
function use(build) { building = build; all(".hand button").forEach((b, i) => b.setAttribute("aria-pressed", String(!!i === build))); }

let held = null, second = null;
canvas.addEventListener("pointerdown", e => { if (held) { second = { id: e.pointerId, x: e.clientX, y: e.clientY }; held.moved = 99; return; } held = { id: e.pointerId, x: e.clientX, y: e.clientY, moved: 0 }; try { canvas.setPointerCapture(e.pointerId); } catch {} });
canvas.addEventListener("pointermove", e => {
	const p = held?.id === e.pointerId ? held : second?.id === e.pointerId ? second : null;
	if (!p) return;
	const before = second && Math.hypot(held.x - second.x, held.y - second.y), dx = e.clientX - p.x, dy = e.clientY - p.y;
	p.x = e.clientX; p.y = e.clientY;
	if (second) { goal.far = Math.min(120, Math.max(3, goal.far * before / Math.max(20, Math.hypot(held.x - second.x, held.y - second.y)))); return; }
	held.moved += Math.hypot(dx, dy);
	if (held.moved < 7) return;
	touched = true;
	goal.yaw -= dx * .006;
	goal.pitch = Math.min(1.35, Math.max(-.12, goal.pitch + dy * .005));
	cam.yaw = goal.yaw; cam.pitch = goal.pitch;
});
const release = e => {
	if (second?.id === e.pointerId) { second = null; return; }
	if (held?.id !== e.pointerId) return;
	if (e.type === "pointerup" && held.moved < 7) act(e.clientX, e.clientY);
	held = second = null;
};
canvas.addEventListener("pointerup", release);
canvas.addEventListener("pointercancel", release);
canvas.addEventListener("wheel", e => { e.preventDefault(); goal.far = Math.min(120, Math.max(3, goal.far * Math.exp(e.deltaY * .0011))); }, { passive: false });
function act(px, py) {
	const way = wayTo(px, py), hit = ray(eye, way.map(a => a || 1e-6), 260);
	if (!hit) return;
	touched = true;
	if (building) { wall(hit); return; }
	const at = eye.map((a, i) => a + way[i] * (hit.far + .4)), man = place.men[0], far = Math.hypot(at[0] - man.x, at[1] - man.y, at[2] - man.z);
	// The figure shoots the big beam at the spot.
	if (!calm && far < 130) for (let i = 0, n = Math.min(150, far * 2.2); i < n; i++) { const t = i / n; sparks.push({ x: man.x + (at[0] - man.x) * t, y: man.y + 1.1 + (at[1] - man.y - 1.1) * t, z: man.z + (at[2] - man.z) * t, vx: 0, vy: 0, vz: 0, s: .24, grow: -.5, tone: i % 2 ? [.45, .88, 1] : [1, 1, 1], life: .22 + t * .1, age: 0 }); }
	boom(at, Math.min(4.2, 2.3 + hit.far * .02));
}
all(".hand button").forEach((b, i) => b.addEventListener("click", () => use(!!i)));
told.querySelector("button").addEventListener("click", mend);

// ---------------------------------------------------------------- frames
const queue = [];
function frame(dt) {
	clock += dt;
	const dpr = Math.min(devicePixelRatio || 1, 1.75), w = Math.round(canvas.clientWidth * dpr), h = Math.round(canvas.clientHeight * dpr);
	if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; }
	if (!calm && !touched) goal.yaw = place.yaw + (place === PLACES.facts ? clock * .03 : Math.sin(clock * .25) * .13);
	const ease = calm ? 1 : 1 - Math.exp(-dt * 3.2);
	cam.at = cam.at.map((a, i) => a + (goal.at[i] - a) * ease);
	for (const k of ["yaw", "pitch", "far"]) cam[k] += (goal[k] - cam[k]) * ease;
	for (let i = waiting.length; i--;) if ((waiting[i].in -= dt) <= 0) { const { at } = waiting[i]; if (!kind(...at) && at[1] > 2) put(...at, BUILT); waiting.splice(i, 1); }
	const begin = performance.now();
	for (const key of dirty) { mesh(key); dirty.delete(key); if (performance.now() - begin > 14) break; }
	while (!dirty.size && queue.length && performance.now() - begin < 14) mesh(queue.shift());
	move(dt);
	look(w, h);
	gl.viewport(0, 0, w, h);
	gl.clearColor(0, 0, 0, 0);
	gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
	const start = p => { gl.useProgram(p.p); gl.uniformMatrix4fv(p.u.view, false, view); if (p.u.eye) gl.uniform3fv(p.u.eye, eye); };
	gl.enable(gl.CULL_FACE);
	start(blocks);
	gl.bindTexture(gl.TEXTURE_2D_ARRAY, tiles);
	for (const c of chunks.values()) if (c.n) { gl.bindVertexArray(c.vao); gl.drawElements(gl.TRIANGLES, c.n, gl.UNSIGNED_INT, 0); }
	gl.disable(gl.CULL_FACE);
	start(bodies);
	const body = (name, x, y, z, turn, tilt = 0) => { const m = models[name]; gl.bindVertexArray(m.vao); gl.uniform4f(bodies.u.put, x, y, z, turn); gl.uniform2f(bodies.u.tilt, tilt, 0); gl.drawElements(gl.TRIANGLES, m.n, gl.UNSIGNED_SHORT, 0); };
	WORLD.cars.forEach(([x, y, z, turn], i) => { if (kind(Math.floor(x), 2, Math.floor(z))) body("car" + i % 4, x, y, z, turn); });
	const shadows = [];
	for (const p of Object.values(PLACES)) p.men.forEach((m, i) => {
		if (Math.hypot(m.x - eye[0], m.y - eye[1], m.z - eye[2]) > 90 || p !== place && m.look === "fly") return;
		const floats = m.look === "fly", bob = calm ? 0 : Math.sin(clock * (floats ? 1.7 : 3.1) + i * 1.9) * (floats ? .13 : .025);
		if (!floats && !kind(Math.floor(m.x), m.y - 1, Math.floor(m.z))) return;
		body(m.look, m.x, m.y + bob, m.z, m.turn, floats ? -.5 : 0);
		if (!floats) shadows.push(m.x, m.y + .02, m.z, .62, 0, 0, 0, -.62);
	});
	if (pieces.length) { start(bits); swarm(bits.vao, 36, gl.TRIANGLES, pieces.flatMap(p => [p.x, p.y, p.z, p.s * Math.min(1, p.life * 2), p.turn, p.tile])); }
	const dots = shadows.concat(sparks.filter(s => s.age >= 0).sort((a, b) => far(b) - far(a)).flatMap(s => { const t = s.age / s.life; return [s.x, s.y, s.z, Math.max(.01, s.s * (.5 + s.grow * t * .8)), ...s.tone, (1 - t) * .95]; }));
	if (dots.length) {
		gl.enable(gl.BLEND); gl.depthMask(false);
		start(glow); gl.uniform3fv(glow.u.right, axes.right); gl.uniform3fv(glow.u.up, axes.up);
		swarm(glow.vao, 4, gl.TRIANGLE_STRIP, dots);
		gl.disable(gl.BLEND); gl.depthMask(true);
	}
}
const far = s => (s.x - eye[0]) ** 2 + (s.y - eye[1]) ** 2 + (s.z - eye[2]) ** 2;
function swarm(f, corners, how, list) {
	gl.bindVertexArray(f.vao); gl.bindBuffer(gl.ARRAY_BUFFER, f.data); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(list), gl.DYNAMIC_DRAW);
	gl.drawArraysInstanced(how, 0, corners, list.length / f.wide);
}
function move(dt) {
	for (const p of pieces) {
		p.life -= dt; p.vy -= 20 * dt; p.turn += dt * Math.hypot(p.vx, p.vz) * .8;
		const y = p.y + p.vy * dt;
		if (p.vy < 0 && full(Math.floor(p.x), Math.floor(y - p.s / 2), Math.floor(p.z))) { p.vy *= -.35; p.vx *= .55; p.vz *= .55; if (Math.abs(p.vy) < 1) p.vy = 0; } else p.y = y;
		p.x += p.vx * dt; p.z += p.vz * dt;
	}
	for (const s of sparks) { s.age += dt; s.x += s.vx * dt; s.y += s.vy * dt; s.z += s.vz * dt; s.vx *= 1 - dt * 3; s.vz *= 1 - dt * 3; s.vy *= 1 - dt * 2; }
	const keep = (list, ok) => { let n = 0; for (const a of list) if (ok(a)) list[n++] = a; list.length = n; };
	keep(pieces, p => p.life > 0 && p.y > -3); keep(sparks, s => s.age < s.life);
}

// ---------------------------------------------------------------- signpost
const signs = all(".signs a");
function open(name, jump) {
	if (!PLACES[name]) name = "city";
	signs.forEach(a => a.hash === "#" + name ? a.setAttribute("aria-current", "true") : a.removeAttribute("aria-current"));
	all(".place").forEach(p => { const now = p.id === name, film = p.querySelector("video"); p.classList.toggle("now", now); if (film) { if (now && !calm) film.play().catch(() => {}); else film.pause(); } });
	visit(name, jump);
}
signs.forEach(a => a.addEventListener("click", e => { e.preventDefault(); history.replaceState(null, "", a.hash); open(a.hash.slice(1)); if (innerWidth <= 820) scrollTo({ top: a.closest("nav").getBoundingClientRect().top + scrollY - box.offsetHeight - 14, behavior: calm ? "auto" : "smooth" }); }));

const lost = () => { $(".hand").hidden = true; box.classList.remove("on"); };
(async () => {
	open(location.hash.slice(1), true);
	if (location.hash) { history.scrollRestoration = "manual"; addEventListener("load", () => scrollTo(0, 0)); }
	if (!gl) { lost(); return; }
	try { setUp(); await paints(); } catch (e) { console.warn(e); lost(); return; }
	$(".hand").hidden = false;
	for (let y = 0; y * C < H; y++) for (let z = 0; z * C < D; z++) for (let x = 0; x * C < W; x++) queue.push([x, y, z].join());
	const near = k => { const [x, , z] = k.split(","); return Math.hypot(x * C + 8 - place.at[0], z * C + 8 - place.at[2]); };
	queue.sort((a, b) => near(a) - near(b));
	canvas.addEventListener("webglcontextlost", lost);
	const total = queue.length;
	let then = performance.now();
	const tick = now => {
		if (gl.isContextLost()) return;
		frame(Math.min(.05, (now - then) / 1000));
		then = now;
		if (queue.length < total * .45) box.classList.add("on");
		requestAnimationFrame(tick);
	};
	requestAnimationFrame(tick);
})();
}
