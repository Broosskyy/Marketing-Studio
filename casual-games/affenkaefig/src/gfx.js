import * as T from 'three';
import { FullScreenQuad } from 'three/addons/postprocessing/Pass.js';

// Zeichnen: HDR-Szene -> Bloom -> Farblook. Dazu Bodenspiegelung und Qualitaetsstufen.
export const U = {
  night: { value: 1 }, beat: { value: 0 }, time: { value: 0 }, rim: { value: new T.Color(1, 0.4, 0.2) }, px: { value: 800 }, vig: { value: 1 },
  mir: { value: null }, mirM: { value: new T.Matrix4() }, mirOn: { value: 0 },
};
export const NOISE = `
float h31(vec3 p){p=fract(p*.1031);p+=dot(p,p.zyx+31.32);return fract((p.x+p.y)*p.z);}
float h21(vec2 p){return h31(vec3(p,7.));}
float n3(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
 return mix(mix(mix(h31(i),h31(i+vec3(1,0,0)),f.x),mix(h31(i+vec3(0,1,0)),h31(i+vec3(1,1,0)),f.x),f.y),mix(mix(h31(i+vec3(0,0,1)),h31(i+vec3(1,0,1)),f.x),mix(h31(i+vec3(0,1,1)),h31(i+1.),f.x),f.y),f.z);}
float fbm(vec3 p){return n3(p)*.55+n3(p*2.3+5.)*.3+n3(p*5.1+9.)*.15;}
float beatK(float b){return pow(1.-fract(b),2.2);}
`;
const quad = (frag, uniforms, extra = {}) => new FullScreenQuad(new T.ShaderMaterial({
  uniforms, depthTest: false, depthWrite: false, ...extra,
  vertexShader: 'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: 'varying vec2 v;' + frag,
}));

export class Gfx {
  constructor(canvas) {
    const r = this.r = new T.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance' });
    r.toneMapping = T.ACESFilmicToneMapping; r.shadowMap.enabled = true; r.shadowMap.type = T.PCFShadowMap; r.info.autoReset = false;
    this.tier = 2; this.scale = 1; this.kick = 0; this.flash = 0;
    this.down = quad(`uniform sampler2D t;uniform vec2 px;uniform float first;
      vec3 s(float x,float y){return min(texture2D(t,v+px*vec2(x,y)).rgb,vec3(24.));}
      void main(){vec3 c=s(0.,0.)*.125+(s(-2.,-2.)+s(2.,-2.)+s(-2.,2.)+s(2.,2.))*.03125+(s(0.,-2.)+s(0.,2.)+s(-2.,0.)+s(2.,0.))*.0625+(s(-1.,-1.)+s(1.,-1.)+s(-1.,1.)+s(1.,1.))*.125;
      if(first>.5){float m=max(c.r,max(c.g,c.b));c*=smoothstep(.8,2.4,m);}gl_FragColor=vec4(c,1.);}`, { t: { value: null }, px: { value: new T.Vector2() }, first: { value: 0 } });
    this.up = quad(`uniform sampler2D t;uniform vec2 px;vec3 s(float x,float y){return texture2D(t,v+px*vec2(x,y)).rgb;}
      void main(){gl_FragColor=vec4((s(0.,0.)*4.+(s(-1.,0.)+s(1.,0.)+s(0.,-1.)+s(0.,1.))*2.+s(-1.,-1.)+s(1.,-1.)+s(-1.,1.)+s(1.,1.))/16.*.85,1.);}`, { t: { value: null }, px: { value: new T.Vector2() } }, { blending: T.AdditiveBlending, transparent: true });
    this.grade = quad(`uniform sampler2D t,b;uniform float time,kick,flash,vig;uniform vec2 res;
      vec3 aces(vec3 x){return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
      void main(){vec2 d=v-.5;float r=dot(d,d);vec2 o=d*(r*.012*vig+kick*.011);
      vec3 c=vec3(texture2D(t,v+o).r,texture2D(t,v).g,texture2D(t,v-o).b);
      vec3 g=texture2D(b,v).rgb;c+=g*.34;c*=1.-r*.85*vig;c=aces(c*.92);
      float l=dot(c,vec3(.3,.59,.11));c=mix(vec3(l),c,1.14);c=mix(c,c*c*(3.-2.*c),.28);
      c=pow(max(c,0.),vec3(1./2.2));c+=(fract(sin(dot(v*res+time,vec2(12.9898,78.233)))*43758.5)-.5)*.022;
      gl_FragColor=vec4(mix(c,vec3(1.),flash),1.);}`, { t: { value: null }, b: { value: null }, time: U.time, kick: { value: 0 }, flash: { value: 0 }, vig: U.vig, res: { value: new T.Vector2() } });
    this.vcam = new T.PerspectiveCamera(); this.vcam.layers.set(0);
    this.env();
  }
  env() { // Lichtflaechen, die sich in Metall und Lack spiegeln
    const s = new T.Scene(), p = (c, k, x, y, z, w, h) => { const m = new T.Mesh(new T.PlaneGeometry(w, h), new T.MeshBasicMaterial({ color: new T.Color(c).multiplyScalar(k), side: T.DoubleSide })); m.position.set(x, y, z); m.lookAt(0, 0, 0); s.add(m); };
    s.background = new T.Color(0x0b0a12);
    p(0xff2a20, 7, -8, 3, -4, 3, 7); p(0xffa51f, 8, 8, 4, -3, 3, 6); p(0x5f86ff, 4, 0, 9, 5, 9, 3); p(0xffe2bd, 6, 5, 5, 8, 5, 3); p(0xff5030, 3, 0, 1, -9, 12, 2); p(0x2a1a1c, 1, 0, -5, 0, 30, 30);
    const g = new T.PMREMGenerator(this.r); this.envMap = g.fromScene(s, 0.03).texture; g.dispose();
  }
  skyEnv(scene, dome) { // Umgebungslicht aus dem gezeichneten Himmel, bei Tageswechsel neu
    const s = this.es ||= new T.Scene(), g = this.eg ||= new T.PMREMGenerator(this.r), d = this.ed ||= new T.Mesh(dome.geometry, dome.material); if (!d.parent) { d.frustumCulled = false; s.add(d); const f = this.ef = new T.Mesh(new T.CircleGeometry(140, 24).rotateX(-Math.PI / 2), new T.MeshBasicMaterial()); f.position.y = -6; s.add(f); }
    this.ef.material.color.copy(scene.fog.color).multiplyScalar(0.32).multiply(this.eC ||= new T.Color(0.8, 0.9, 0.6)); const o = this.envRT, t = this.r.getRenderTarget(); this.envRT = g.fromScene(s, 0, 0.1, 400, { size: 128 }); scene.environment = this.envRT.texture; o?.dispose(); this.r.setRenderTarget(t);
  }
  setTier(t) { this.tier = t; this.resize(this.w, this.h); }
  resize(w, h) {
    this.w = w; this.h = h; const dpr = Math.min(devicePixelRatio || 1, [1.25, 1.5, 2][this.tier]) * this.scale;
    this.r.setPixelRatio(dpr); this.r.setSize(w, h, false);
    const W = Math.round(w * dpr), H = Math.round(h * dpr), o = { type: T.HalfFloatType, depthBuffer: false };
    this.rt?.dispose(); this.mips?.forEach(m => m.dispose()); this.mir?.dispose(); this.rt = this.mir = null; this.mips = [];
    U.px.value = H;
    if (this.tier > 0) {
      this.rt = new T.WebGLRenderTarget(W, H, { type: T.HalfFloatType, samples: this.tier > 1 ? 4 : 2 });
      for (let i = 1; i <= 6; i++) this.mips.push(new T.WebGLRenderTarget(Math.max(2, W >> i), Math.max(2, H >> i), o));
      this.grade.material.uniforms.res.value.set(W, H);
    }
    if (this.tier > 1) this.mir = new T.WebGLRenderTarget(W >> 1, H >> 1, { type: T.HalfFloatType });
  }
  mirror(scene, cam) { // Kamera an der Bodenebene y=0 spiegeln
    const v = this.vcam, d = new T.Vector3(), p = cam.getWorldPosition(new T.Vector3()); cam.getWorldDirection(d);
    v.position.set(p.x, -p.y, p.z); v.up.set(0, 1, 0).applyQuaternion(cam.getWorldQuaternion(new T.Quaternion())); v.up.y *= -1; v.up.negate();
    v.lookAt(p.x + d.x, -p.y - d.y, p.z + d.z); v.updateMatrixWorld(); v.projectionMatrix.copy(cam.projectionMatrix); v.projectionMatrixInverse.copy(cam.projectionMatrixInverse);
    U.mirM.value.multiplyMatrices(v.projectionMatrix, v.matrixWorldInverse);
    this.r.shadowMap.autoUpdate = false; U.mirOn.value = 0; this.r.setRenderTarget(this.mir); this.r.clear(); this.r.render(scene, v);
    this.r.shadowMap.autoUpdate = true; U.mir.value = this.mir.texture; U.mirOn.value = 1;
  }
  render(scene, cam) {
    const r = this.r; r.info.reset(); scene.environment ||= this.envMap; cam.layers.enable(1); cam.updateMatrixWorld();
    if (this.mir && scene.userData.mirror) this.mirror(scene, cam); else U.mirOn.value = 0;
    if (!this.rt) { r.setRenderTarget(null); r.render(scene, cam); return; }
    r.setRenderTarget(this.rt); r.clear(); r.render(scene, cam);
    const D = this.down.material.uniforms, P = this.up.material.uniforms; let src = this.rt;
    this.mips.forEach((m, i) => { D.t.value = src.texture; D.px.value.set(1 / src.width, 1 / src.height); D.first.value = i ? 0 : 1; r.setRenderTarget(m); this.down.render(r); src = m; });
    const ac = r.autoClear; r.autoClear = false;
    for (let i = this.mips.length - 1; i > 0; i--) { P.t.value = this.mips[i].texture; P.px.value.set(1 / this.mips[i].width, 1 / this.mips[i].height); r.setRenderTarget(this.mips[i - 1]); this.up.render(r); }
    r.autoClear = ac; const G = this.grade.material.uniforms; G.t.value = this.rt.texture; G.b.value = this.mips[0].texture; G.kick.value = this.kick; G.flash.value = this.flash;
    r.setRenderTarget(null); this.grade.render(r);
  }
}
