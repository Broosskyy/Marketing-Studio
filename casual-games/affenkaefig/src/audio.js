// Eigene, live erzeugte Musik. Keine fremden Samples, also keine Musikrechte noetig.
// Der Takt (music.beat) steuert auch das Spiel: Hindernisse, Licht, Publikum.
export const PHRASE = 48; // Schlaege bis zum naechsten Drop
const root = [0, 0, 3, -2];
const acid = [0, 0, 12, 0, 3, 0, 12, 10, 0, 0, 15, 0, 12, 3, 0, 7];

class Music {
  constructor() {
    this.bpm = 132; this.beat = 0; this.mode = 'hub'; this.muted = false;
    this.ctx = null; this.next = 0; this.step = 0;
  }
  unlock() {
    if (this.ctx) { if (!this.paused) this.ctx.resume(); return; }
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return;
    const c = this.ctx = new AC();
    c.resume();
    this.out = c.createDynamicsCompressor();
    this.master = c.createGain();
    this.master.gain.value = this.muted ? 0 : 0.7;
    this.out.connect(this.master).connect(c.destination);
    this.bus = c.createBiquadFilter(); // im Gelaende klingt die Musik wie von weitem
    this.bus.type = 'lowpass'; this.bus.frequency.value = 900;
    this.bus.connect(this.out);
    this.noise = c.createBuffer(1, c.sampleRate, c.sampleRate);
    const d = this.noise.getChannelData(0);
    for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
    this.setMode(this.mode);
    this.sync();
    setInterval(() => this.schedule(), 25);
  }
  sync() { // den naechsten 16tel-Schritt an den Spieltakt haengen
    if (!this.ctx) return;
    this.step = Math.ceil(this.beat * 4);
    this.next = this.ctx.currentTime + (this.step / 4 - this.beat) * 60 / this.bpm;
  }
  restart(mode, bpm) { this.bpm = bpm; this.beat = -4; this.setMode(mode); this.sync(); }
  setMode(m) {
    this.mode = m;
    if (this.bus) this.bus.frequency.setTargetAtTime(m === 'hub' ? 1400 : m === 'fest' ? 2600 : 18000, this.ctx.currentTime, 0.3);
  }
  setMuted(m) { this.muted = m; if (this.master) this.master.gain.setTargetAtTime(m ? 0 : 0.7, this.ctx.currentTime, 0.02); }
  pause(p) { this.paused = p; if (this.ctx) p ? this.ctx.suspend() : this.ctx.resume().then(() => this.sync()); }
  update(dt) {
    this.beat += dt * this.bpm / 60;
    if (!this.ctx || this.ctx.state !== 'running') return;
    // Bildrate und Audiouhr laufen auseinander: sanft nachziehen, bei grossem Sprung neu setzen
    const heard = this.step / 4 - (this.next - this.ctx.currentTime) * this.bpm / 60;
    const err = heard - this.beat;
    if (Math.abs(err) > 0.5) this.sync(); else this.beat += err * Math.min(1, dt * 4);
  }
  // Abstand zum naechsten Schlag in Schlaegen, 0 = genau im Takt
  offBeat() { const f = this.beat - Math.floor(this.beat); return Math.min(f, 1 - f); }
  schedule() {
    const c = this.ctx;
    if (c.state !== 'running') return;
    if (this.next < c.currentTime - 0.2) return this.sync();
    while (this.next < c.currentTime + 0.12) {
      this.play(this.step, Math.max(this.next, c.currentTime));
      this.next += 15 / this.bpm; this.step++;
    }
  }
  play(s, t) {
    const q = ((s % 16) + 16) % 16, bar = Math.floor(s / 16), b = s / 4;
    const inBreak = this.mode === 'run' && b >= 0 && b % PHRASE >= PHRASE - 8;
    const note = 41.2 * 2 ** (root[((bar >> 2) % 4 + 4) % 4] / 12);
    if (inBreak) {
      const p = (b % PHRASE - PHRASE + 8) / 8;
      if (p < 0.5 ? q % 2 === 0 : true) this.hit(t, 0.06, 1500 + p * 3000, 0.1 + p * 0.25);
      this.tone(t, note * 4 * 2 ** (acid[q] / 12), 0.12, 0.09, 400 + p * 5000);
      return;
    }
    if (q % 4 === 0) this.kick(t); else this.tone(t, note, 0.11, 0.3, 240);
    if (q % 4 === 2) this.hit(t, 0.07, 8000, 0.2);
    if (this.mode === 'hub') return;
    if (q % 8 === 4) this.hit(t, 0.13, 1700, 0.22);
    if (q % 2) this.hit(t, 0.03, 9500, 0.08);
    if (this.mode !== 'fest' && ((bar >> 1) % 4 !== 0 || this.mode === 'arena'))
      this.tone(t, note * 4 * 2 ** (acid[q] / 12), 0.1, 0.1, 700 + 1500 * (1 + Math.sin(s / 40)));
  }
  env(t, len, vol, to) {
    const g = this.ctx.createGain();
    g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(0.001, t + len);
    g.connect(to || this.bus); return g;
  }
  kick(t) {
    const o = this.ctx.createOscillator();
    o.frequency.setValueAtTime(190, t); o.frequency.exponentialRampToValueAtTime(46, t + 0.09);
    o.connect(this.env(t, 0.3, 0.95)); o.start(t); o.stop(t + 0.32);
  }
  tone(t, f, len, vol, cut, type = 'sawtooth') {
    const o = this.ctx.createOscillator(), l = this.ctx.createBiquadFilter();
    o.type = type; o.frequency.value = f; l.type = 'lowpass'; l.Q.value = 9;
    l.frequency.setValueAtTime(cut, t); l.frequency.exponentialRampToValueAtTime(Math.max(60, cut * 0.3), t + len);
    o.connect(l).connect(this.env(t, len, vol)); o.start(t); o.stop(t + len + 0.02);
  }
  hit(t, len, f, vol, to) {
    const n = this.ctx.createBufferSource(), h = this.ctx.createBiquadFilter();
    n.buffer = this.noise; h.type = 'highpass'; h.frequency.value = f;
    n.connect(h).connect(this.env(t, len, vol, to)); n.start(t, Math.random() * 0.8, len + 0.02);
  }
  blip(from, to, len, vol, type = 'square') {
    const c = this.ctx, t = c.currentTime, o = c.createOscillator();
    o.type = type; o.frequency.setValueAtTime(from, t); o.frequency.exponentialRampToValueAtTime(to, t + len);
    o.connect(this.env(t, len, vol, this.out)); o.start(t); o.stop(t + len + 0.02);
  }
  // Motorgeraeusch: g = Lautstaerke 0..1, r = Drehzahl 0..1
  engine(g, r = 0) {
    if (!this.ctx) return; const t = this.ctx.currentTime;
    if (!this.eng) { if (!g) return; const o = this.ctx.createOscillator(), o2 = this.ctx.createOscillator(), l = this.ctx.createBiquadFilter(), v = this.ctx.createGain(); o.type = 'sawtooth'; o2.type = 'square'; l.type = 'lowpass'; v.gain.value = 0; o.connect(l); o2.connect(l); l.connect(v).connect(this.out); o.start(); o2.start(); this.eng = { o, o2, l, v }; }
    const e = this.eng; e.v.gain.setTargetAtTime(g * 0.11, t, 0.08); e.o.frequency.setTargetAtTime(38 + r * 130, t, 0.06); e.o2.frequency.setTargetAtTime(19 + r * 66, t, 0.06); e.l.frequency.setTargetAtTime(220 + r * 900, t, 0.06);
  }
  sfx(name) {
    if (!this.ctx || this.ctx.state !== 'running') return;
    const t = this.ctx.currentTime;
    if (name === 'coin') this.blip(880, 1320, 0.08, 0.1);
    if (name === 'jump') this.blip(240, 620, 0.13, 0.1, 'triangle');
    if (name === 'beat') this.blip(1200, 1800, 0.12, 0.14, 'triangle');
    if (name === 'shot') { this.blip(900, 180, 0.09, 0.12, 'square'); this.hit(t, 0.05, 2500, 0.12, this.out); }
    if (name === 'horn') { this.blip(392, 392, 0.35, 0.12); this.blip(494, 494, 0.35, 0.12); }
    if (name === 'hurt') { this.blip(320, 70, 0.3, 0.25, 'sawtooth'); this.hit(t, 0.2, 500, 0.3, this.out); }
    if (name === 'smash') { this.blip(140, 40, 0.22, 0.5, 'sine'); this.hit(t, 0.25, 700, 0.35, this.out); }
    if (name === 'build') { this.blip(300, 600, 0.12, 0.15); this.hit(t, 0.08, 1500, 0.2, this.out); }
    if (name === 'super') { this.blip(90, 900, 0.6, 0.35, 'sawtooth'); this.hit(t, 0.7, 1200, 0.4, this.out); }
    if (name === 'tick') this.blip(1500, 1500, 0.05, 0.12);
    if (name === 'drop') { this.blip(120, 32, 0.9, 0.6, 'sine'); this.hit(t, 0.8, 3000, 0.25, this.out); }
  }
}
export const music = new Music();
