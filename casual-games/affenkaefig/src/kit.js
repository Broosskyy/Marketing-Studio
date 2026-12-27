import * as T from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { music } from './audio.js';
import { U, NOISE } from './gfx.js';
import MODELS from './models.js';

export const C = {
  night: 0x140c12, red: 0xe0262c, white: 0xf6efe4, banana: 0xffb80a, steel: 0x8b9097, dark: 0x1d1a20,
  wood: 0xa9703f, fur: 0x6b4128, skin: 0xd99b6c, blue: 0x2f7fe0, teal: 0x14c4b2, pink: 0xff2f7d,
};
export const rnd = (a, b) => a + Math.random() * (b - a);
export const pick = a => a[Math.floor(Math.random() * a.length)];
export const beatK = b => (1 - (b - Math.floor(b))) ** 2.2;

// ---------- Material: Farbe je Punkt, dazu surf = (Rauheit, Metall, Leuchten; negativ = pulst im Takt) ----------
const SURF = { [C.steel]: [0.32, 0.95, 0], [C.dark]: [0.42, 0.35, 0], [C.blue]: [0.35, 0, 0], [C.red]: [0.4, 0.05, 0], [C.wood]: [0.8, 0, 0] };
export const E = (c, k = 3) => ({ c, s: [0.5, 0, k] });
export const M = (c, r = 0.5, m = 0) => ({ c, s: [r, m, 0] });

export function patch(mat, { rim = 0.35, grunge = 1, vert = '', vhead = '', frag = '', emis = '', key = '', uni = {} } = {}) {
  mat.onBeforeCompile = s => {
    Object.assign(s.uniforms, { uBeat: U.beat, uTime: U.time, uRim: U.rim }, uni);
    s.vertexShader = `attribute vec3 surf;varying vec3 vSurf;varying vec3 vLp;uniform float uBeat,uTime;${vhead}\n` + s.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>\nvSurf=surf;vLp=position;${vert}`);
    s.fragmentShader = `varying vec3 vSurf;varying vec3 vLp;uniform float uBeat,uTime;uniform vec3 uRim;${vhead.includes('varying') ? vhead.replace(/attribute[^;]*;/g, '') : ''}\n${NOISE}` + s.fragmentShader
      .replace('#include <color_fragment>', `#include <color_fragment>\nfloat gr=${grunge ? 'fbm(vLp*1.9)' : '.5'};${grunge ? 'diffuseColor.rgb*=.58+.84*gr;' : ''}${frag}`)
      .replace('#include <roughnessmap_fragment>', `float roughnessFactor=clamp(vSurf.x+(gr-.5)*.45,.06,1.);`)
      .replace('#include <metalnessmap_fragment>', 'float metalnessFactor=vSurf.y;')
      .replace('#include <emissivemap_fragment>', `totalEmissiveRadiance+=vColor.rgb*(vSurf.z<0.?-vSurf.z*(.2+beatK(uBeat)):vSurf.z);${emis}`)
      .replace('#include <opaque_fragment>', `float fr=pow(1.-clamp(dot(normal,normalize(vViewPosition)),0.,1.),3.);outgoingLight+=uRim*fr*${rim.toFixed(2)};\n#include <opaque_fragment>`);
  };
  mat.customProgramCacheKey = () => key + rim + grunge; return mat;
}
const std = o => new T.MeshStandardMaterial({ vertexColors: true, envMapIntensity: 0.8, ...o });
export const lit = patch(std());
export const litTwo = patch(std({ side: T.DoubleSide }), { key: 'two' });
export const pixel = patch(std(), { grunge: 0, rim: 0.1, key: 'pix', frag: 'vec3 pq=floor(vLp*8.+.01);diffuseColor.rgb*=.72+.5*h31(pq);' });
export const city = patch(std(), { key: 'city', emis: `vec2 wq=abs(normal.y)>9.?vec2(0.):vec2(vLp.x+vLp.z,vLp.y)*vec2(1.1,.9);vec2 wi=floor(wq),wf=fract(wq);
  float on=step(.55,h21(wi+floor(vLp.zx*.05)))*step(.18,wf.x)*step(wf.x,.82)*step(.25,wf.y)*step(wf.y,.8)*step(.5,vSurf.x);
  vec3 wc=mix(vec3(1.,.72,.2),mix(vec3(.05,.8,1.),vec3(1.,.12,.4),step(.5,h21(wi.yx+3.))),step(.6,h21(wi+9.)));totalEmissiveRadiance+=on*wc*(.5+h21(wi+4.))*1.1;` });

export function part(geo, color, x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0) {
  const g = geo.index ? geo.toNonIndexed() : geo.clone(), o = typeof color === 'object' ? color : { c: color, s: SURF[color] || [0.62, 0, 0] };
  for (const k of Object.keys(g.attributes)) if (k !== 'position' && k !== 'normal') g.deleteAttribute(k);
  g.applyMatrix4(new T.Matrix4().compose(new T.Vector3(x, y, z), new T.Quaternion().setFromEuler(new T.Euler(rx, ry, rz)), new T.Vector3(1, 1, 1)));
  const c = new T.Color(o.c), n = g.attributes.position.count, a = new Float32Array(n * 3), s = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) { c.toArray(a, i * 3); s.set(o.s, i * 3); }
  return g.setAttribute('color', new T.BufferAttribute(a, 3)).setAttribute('surf', new T.BufferAttribute(s, 3));
}
export const box = (w, h, d, ...r) => { const m = Math.min(w, h, d); return part(m > 0.5 && Math.max(w, h, d) < 12 ? new RoundedBoxGeometry(w, h, d, 1, Math.min(0.09, m * 0.09)) : new T.BoxGeometry(w, h, d), ...r); };
export const cube = (w, h, d, ...r) => part(new T.BoxGeometry(w, h, d), ...r);
export const cyl = (a, b, h, s, ...r) => part(new T.CylinderGeometry(a, b, h, s), ...r);
export const ball = (r, ...x) => part(new T.SphereGeometry(r, 18, 12), ...x);
export const tor = (r, t, ...x) => part(new T.TorusGeometry(r, t, 8, 36), ...x);
export const geoOf = parts => mergeGeometries(parts);
export function mesh(parts, mat = lit, cast = true) { const m = new T.Mesh(mergeGeometries(parts), mat); m.castShadow = cast; m.receiveShadow = true; return m; }

const softTex = (() => {
  const c = document.createElement('canvas'); c.width = c.height = 128;
  const x = c.getContext('2d'), g = x.createRadialGradient(64, 64, 0, 64, 64, 64);
  g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(0.18, 'rgba(255,255,255,.45)'); g.addColorStop(0.5, 'rgba(255,255,255,.1)'); g.addColorStop(1, 'rgba(255,255,255,0)');
  x.fillStyle = g; x.fillRect(0, 0, 128, 128); return new T.CanvasTexture(c);
})();
export function halo(color, size, opacity = 0.6, hdr = 1.6) {
  const s = new T.Sprite(new T.SpriteMaterial({ map: softTex, color: new T.Color(color).multiplyScalar(hdr), opacity, blending: T.AdditiveBlending, depthWrite: false, fog: false })); s.scale.setScalar(size); return s;
}
const shadowGeo = new T.PlaneGeometry(1, 1).rotateX(-Math.PI / 2);
export function shadow(size) { const m = new T.Mesh(shadowGeo, new T.MeshBasicMaterial({ map: softTex, color: 0, transparent: true, opacity: 0.7, depthWrite: false })); m.scale.setScalar(size); m.position.y = 0.04; m.renderOrder = 1; m.layers.set(1); return m; }

export function sign(text, { bg = '#e0262c', fg = '#fff6e8', w = 5, hdr = 1.5, line = true } = {}) {
  const c = document.createElement('canvas'), x = c.getContext('2d'); c.width = 1024; c.height = 256;
  const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 4;
  const draw = () => {
    x.fillStyle = bg; x.fillRect(0, 0, 1024, 256); if (line) { x.strokeStyle = fg; x.lineWidth = 9; x.strokeRect(16, 16, 992, 224); }
    let s = 146; do x.font = `${s}px "Bowlby One", Impact, sans-serif`; while (x.measureText(text).width > 920 && --s > 30);
    x.fillStyle = fg; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(text, 512, 138); t.needsUpdate = true;
  };
  draw(); document.fonts?.load('40px "Bowlby One"').then(draw).catch(() => {});
  return new T.Mesh(new T.PlaneGeometry(w, w / 4), new T.MeshBasicMaterial({ map: t, color: new T.Color(hdr, hdr, hdr), side: T.DoubleSide }));
}

// ---------- Himmel und Licht ----------
export function sky(scene, o = {}) {
  const u = { top: { value: new T.Color() }, hor: { value: new T.Color() }, glow: { value: new T.Color() }, stars: { value: 1 }, moon: { value: 1 }, storm: { value: 0 }, sd: { value: new T.Vector3(0, 1, 0) }, sc: { value: new T.Color(0) }, open: { value: o.open ? 1 : 0 }, uBeat: U.beat, uTime: U.time };
  const dome = new T.Mesh(new T.SphereGeometry(150, 32, 20), new T.ShaderMaterial({
    uniforms: u, side: T.BackSide, depthWrite: false, fog: false, vertexShader: 'varying vec3 d;void main(){d=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader: NOISE + `varying vec3 d;uniform vec3 top,hor,glow;uniform vec3 sd,sc;uniform float stars,moon,storm,uBeat,uTime,open;
    void main(){vec3 n=normalize(d);float y=max(n.y,0.);vec3 c=mix(hor,top,pow(y,.55));
    if(open>.5){float sa=max(dot(n,normalize(sd)),0.);c=mix(hor,top,1.-exp(-y*3.4));c+=sc*(pow(sa,900.)*14.+pow(sa,40.)*.22+pow(sa,6.)*.1);
      vec2 w=n.xz/(y+.09);float a1=fbm(vec3(w*.55+uTime*.004,3.)),a2=fbm(vec3(w*1.9-uTime*.006,uTime*.004));float cv=smoothstep(.5,.78,a1*.72+a2*.4)*smoothstep(.015,.16,y);float sh=fbm(vec3(w*.55+normalize(sd.xz+1e-4)*.13+uTime*.004,3.));vec3 lc=hor*.75+sc*(.34+.5*smoothstep(.1,-.12,sh-a1))+top*.25;c=mix(c,lc,cv*.86);
      vec3 q=n*95.;float s=h31(floor(q));c+=(1.-cv)*stars*step(.985,s)*smoothstep(.3,.05,length(fract(q)-.5))*(1.5+sin(uTime*3.+s*900.))*smoothstep(.08,.4,y);vec3 m=normalize(vec3(-.42,.5,-1.));float a=dot(n,m);c+=(1.-cv*.8)*moon*(smoothstep(.9992,.9994,a)*vec3(2.2,2.,1.7)*(.7+.5*n3(n*60.))+pow(max(a,0.),90.)*vec3(.16,.16,.22));
      if(storm>0.){float b=fbm(vec3(n.xz/(y+.2)*2.,uTime*.3));c+=storm*vec3(.3,.06,.6)*pow(b,2.)*2.;}c=mix(c,hor,smoothstep(.012,-.02,n.y));gl_FragColor=vec4(c,1.);return;}
    vec3 q=n*95.;vec3 i=floor(q);float s=h31(i);c+=stars*step(.985,s)*smoothstep(.5,.05,length(fract(q)-.5))*(1.5+sin(uTime*3.+s*900.))*smoothstep(.08,.4,y);
    vec3 m=normalize(vec3(-.42,.5,-1.));float a=dot(n,m);c+=moon*(smoothstep(.9972,.9978,a)*vec3(2.2,2.,1.7)*(.7+.5*n3(n*60.))+pow(max(a,0.),90.)*vec3(.35,.3,.4));
    float cl=fbm(vec3(n.xz/(y+.12)*1.4+uTime*.012,uTime*.01));c+=glow*smoothstep(.48,.85,cl)*(1.-y)*(.35+.45*beatK(uBeat));c+=glow*pow(1.-y,9.)*(.5+.4*beatK(uBeat));
    if(storm>0.){float b=fbm(vec3(n.xz/(y+.2)*2.,uTime*.3));c+=storm*vec3(.45,.08,.9)*pow(b,2.)*2.;c+=storm*vec3(1.6,1.2,2.4)*step(.93,h21(vec2(floor(uTime*7.))))*pow(b,3.);}
    vec2 az=normalize(n.xz+1e-5);float rg=.035+.05*n3(vec3(az*3.,2.))+.02*n3(vec3(az*14.,2.));c=mix(mix(hor*.25,hor,smoothstep(.05,-.004,n.y)),c,smoothstep(rg-.003,rg+.003,n.y));gl_FragColor=vec4(c,1.);}`,
  }));
  dome.frustumCulled = false; dome.renderOrder = -10; dome.onBeforeRender = (r, s, cam) => { dome.position.setFromMatrixPosition(cam.matrixWorld); dome.updateMatrixWorld(); dome.modelViewMatrix.multiplyMatrices(cam.matrixWorldInverse, dome.matrixWorld); };
  scene.add(dome); scene.fog = new T.Fog(0, 30, 95);
  const hemi = new T.HemisphereLight(0xffffff, 0x4a2a35, 1), key = new T.DirectionalLight(0xffffff, 2); key.castShadow = true; key.shadow.mapSize.set(1536, 1536); key.shadow.bias = -0.0006; key.shadow.normalBias = 0.04; key.shadow.radius = 3;
  scene.add(hemi, key, key.target);
  const g = {
    hemi, key, dome, size(s, f = 80, px) { g.s = s; if (px) key.shadow.mapSize.set(px, px); Object.assign(key.shadow.camera, { left: -s, right: s, top: s, bottom: -s, near: 1, far: f }); key.shadow.camera.updateProjectionMatrix(); },
    follow(x, z, y = 0) { if (o.open) { x = Math.round(x * 2) / 2; z = Math.round(z * 2) / 2; y = Math.round(y); } key.position.set(x + g.d[0], y + g.d[1], z + g.d[2]); key.target.position.set(x, y, z); u.sd.value.set(...g.d); }, d: [-9, 20, 13],
    set({ top = 0x080a1c, hor = 0x3a1420, glow = 0x7a1a14, stars = 1, moon = 1, storm = 0, fog = [30, 100], sun = 0xffe0ba, sunI = 2.6, amb = 0x7f8cc8, gnd = 0x50222a, ambI = 1, rim = 0xff6a3a, d, disc = 0 }) {
      u.top.value.set(top); u.hor.value.set(hor); u.glow.value.set(glow); u.stars.value = stars; u.moon.value = moon; u.storm.value = storm; u.sc.value.set(sun).multiplyScalar(disc); scene.fog.color.set(hor); [scene.fog.near, scene.fog.far] = fog;
      key.color.set(sun); key.intensity = sunI; hemi.color.set(amb); hemi.groundColor.set(gnd); hemi.intensity = ambI; g.rim = rim; if (d) g.d = d; g.use();
    }, use() { U.rim.value.set(g.rim); },
  };
  g.size(18); g.set(o); g.follow(0, 0); return g;
}

// ---------- Boden: Asphalt, Pfuetzen, Matsch, Sand; spiegelt auf hoher Stufe die Szene ----------
const GROUND = {
  field: `float rd=smoothstep(4.7,4.5,abs(p.x))*step(-19.,p.y);float n=fbm(vec3(p*.35,1.)),f=fbm(vec3(p*3.,2.));
    col=mix(mix(uA,uB,smoothstep(.35,.65,n))*(.5+f),vec3(.055,.052,.062)*(.6+.8*f),rd);
    float ln=step(abs(p.x),.17)*step(fract(p.y/6.),.45)+step(abs(abs(p.x)-4.25),.07);col=mix(col,vec3(.75,.7,.6),rd*ln*smoothstep(.3,.5,f+.12));
    wet=smoothstep(.5,.66,fbm(vec3(p*.22+7.,3.)))*mix(.75,1.,rd)+rd*.3;rough=mix(.95,.5,rd);`,
  road: `float rd=smoothstep(4.35,4.25,abs(p.x));float n=fbm(vec3(p*.35,1.)),f=fbm(vec3(p*3.,2.));
    col=mix(mix(uA,uB,smoothstep(.35,.65,n))*(.5+f),uR*(.6+.8*f),rd);
    float ln=step(abs(abs(p.x)-1.25),.05)*step(fract(p.y/8.),.45);col=mix(col,vec3(.8,.75,.65),rd*ln);
    wet=uW*(smoothstep(.42,.62,fbm(vec3(p*.22+7.,3.)))*.8+rd*.45);rough=mix(.95,.55,rd);`,
  sand: `float r=length(p),n=fbm(vec3(p*.5,1.)),f=fbm(vec3(p*4.,2.));col=mix(uA,uB,n)*(.45+f);
    float rg=smoothstep(.12,.05,abs(r-9.))+smoothstep(.12,.05,abs(r-15.));float an=atan(p.x,p.y);float st=smoothstep(.03,0.,r-1.7-.9*pow(abs(cos(an*2.5)),3.));col=mix(col,vec3(.75,.05,.04)*(.6+f*.6),clamp(rg,0.,1.));col=mix(col,vec3(1.,.6,.03)*(.5+f*.7),st);
    if(r>16.3){col=vec3(.05,.035,.04)*(.5+f);}wet=r>16.3?.5:0.;rough=.9;`,
};
export function ground(kind, { a = 0x3a2a20, b = 0x55402c, road = 0x17161b, wet = 1, w = 300, h = 300 } = {}) {
  const u = { uA: { value: new T.Color(a) }, uB: { value: new T.Color(b) }, uR: { value: new T.Color(road) }, uW: { value: wet }, uMir: U.mir, uMirM: U.mirM, uMirOn: U.mirOn };
  const mat = new T.MeshStandardMaterial({ envMapIntensity: 0.35 });
  mat.onBeforeCompile = s => {
    Object.assign(s.uniforms, u);
    s.vertexShader = 'varying vec3 vW;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvW=(modelMatrix*vec4(position,1.)).xyz;');
    s.fragmentShader = `varying vec3 vW;uniform vec3 uA,uB,uR;uniform float uW,uMirOn;uniform sampler2D uMir;uniform mat4 uMirM;\n${NOISE}
      void gnd(vec2 p,out vec3 col,out float rough,out float wet){${GROUND[kind]}}\n` + s.fragmentShader
      .replace('#include <color_fragment>', 'vec3 gc;float gR,gW;gnd(vW.xz,gc,gR,gW);gW=clamp(gW,0.,1.);diffuseColor.rgb=gc*mix(1.,.5,gW);')
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor=mix(gR,.12,gW);')
      .replace('#include <normal_fragment_maps>', `vec2 bq=vW.xz*5.;float b0=fbm(vec3(bq,3.)),bx=fbm(vec3(bq+vec2(.12,0.),3.))-b0,bz=fbm(vec3(bq+vec2(0.,.12),3.))-b0;vec3 bn=vec3(-bx,0.,-bz)*mix(4.,.25,gW);normal=normalize(normal+(viewMatrix*vec4(bn,0.)).xyz);`)
      .replace('#include <opaque_fragment>', `if(uMirOn>.5&&gW>.02){vec4 mq=uMirM*vec4(vW,1.);vec2 mu=mq.xy/mq.w*.5+.5+bn.xz*.06;vec3 mc=vec3(0.);float j=h21(gl_FragCoord.xy);
        for(int i=0;i<6;i++){float o=(float(i)+j)/6.;mc+=min(texture2D(uMir,mu+vec2((h21(gl_FragCoord.xy+float(i))-.5)*.008,-o*o*.09)).rgb,vec3(6.))*(1.-o*.7);}
        float fz=pow(1.-clamp(dot(normalize(vViewPosition),normal),0.,1.),3.);outgoingLight+=mc/3.9*gW*(.22+.78*fz);}\n#include <opaque_fragment>`);
  };
  mat.customProgramCacheKey = () => 'gnd' + kind;
  const m = new T.Mesh(new T.PlaneGeometry(w, h).rotateX(-Math.PI / 2), mat); m.receiveShadow = true; m.layers.set(1); m.userData.u = u; return m;
}

// ---------- Lichteffekte ----------
const add = { transparent: true, depthWrite: false, blending: T.AdditiveBlending };
const beamGeo = new T.CylinderGeometry(0.12, 2.3, 26, 20, 1, true).translate(0, -13, 0).rotateX(Math.PI);
export function beam(color) {
  return new T.Mesh(beamGeo, new T.ShaderMaterial({
    uniforms: { c: { value: new T.Color(color) }, a: { value: 0.4 }, uTime: U.time }, ...add, side: T.DoubleSide,
    vertexShader: 'varying float h;varying vec3 n,p,w;void main(){h=position.y/26.;n=normalMatrix*normal;vec4 m=modelViewMatrix*vec4(position,1.);p=m.xyz;w=(modelMatrix*vec4(position,1.)).xyz;gl_Position=projectionMatrix*m;}',
    fragmentShader: NOISE + 'uniform vec3 c;uniform float a,uTime;varying float h;varying vec3 n,p,w;void main(){float e=pow(abs(dot(normalize(n),normalize(p))),2.6);float k=a*e*(pow(1.-h,1.5)+.9*exp(-h*14.))*(.45+1.1*n3(w*.45+vec3(uTime*.5,0.,uTime*.3)));gl_FragColor=vec4(c*1.7,k);}',
  }));
}
export function lasers(n, color, len = 70) {
  const m = new T.InstancedMesh(new T.BoxGeometry(0.045, 0.045, len).translate(0, 0, len / 2), new T.ShaderMaterial({
    uniforms: { c: { value: new T.Color(color) }, a: { value: 1 }, uTime: U.time }, ...add,
    vertexShader: 'varying float h;varying vec3 w;void main(){h=position.z/' + len.toFixed(1) + ';vec4 q=modelMatrix*instanceMatrix*vec4(position,1.);w=q.xyz;gl_Position=projectionMatrix*viewMatrix*q;}',
    fragmentShader: NOISE + 'uniform vec3 c;uniform float a,uTime;varying float h;varying vec3 w;void main(){gl_FragColor=vec4(c*5.,a*(1.-h)*(.35+.9*n3(w*.8+uTime)));}',
  }), n), o = new T.Object3D(); m.frustumCulled = false;
  m.userData.tick = (b, spread = 1.3, tilt = 0.12) => { const sw = 0.35 + 0.65 * Math.abs(Math.sin(b * Math.PI / 8)); for (let i = 0; i < n; i++) { o.rotation.set(tilt + Math.sin(b * 0.7 + (i % 2) * 1.5) * 0.1, ((i + 0.5) / n - 0.5) * spread * sw + Math.sin(b * 0.4) * 0.25, 0, 'YXZ'); o.updateMatrix(); m.setMatrixAt(i, o.matrix); } m.instanceMatrix.needsUpdate = true; m.material.uniforms.a.value = 0.25 + beatK(b) * 0.75; };
  return m;
}
export function flame(h = 6) {
  const m = new T.Mesh(new T.PlaneGeometry(h * 0.5, h).translate(0, h / 2, 0), new T.ShaderMaterial({ uniforms: { p: { value: 0 }, uTime: U.time, o: { value: Math.random() * 50 } }, ...add, side: T.DoubleSide,
    vertexShader: 'varying vec2 v;void main(){v=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader: NOISE + 'varying vec2 v;uniform float p,uTime,o;void main(){float y=v.y/max(p,.01);float n=fbm(vec3(v.x*4.,v.y*5.-uTime*7.,o+uTime));float w=(.5-abs(v.x-.5))*2.;float f=smoothstep(.0,.6,w*(1.35-y)*(.45+n)-y*.32);f*=smoothstep(0.,.04,v.y);gl_FragColor=vec4(mix(vec3(2.4,.28,.03),vec3(5.,2.9,.7),f*f)*f*step(.02,p),f);}' }));
  m.userData.fire = v => { m.material.uniforms.p.value = v; m.visible = v > 0.02; }; m.visible = false; return m;
}
const screenU = { uBeat: U.beat, uTime: U.time };
export function screen(w, h, seed = 0) {
  return new T.Mesh(new T.PlaneGeometry(w, h), new T.ShaderMaterial({
    uniforms: { ...screenU, s: { value: seed }, r: { value: new T.Vector2(w, h) } }, vertexShader: 'varying vec2 v;void main(){v=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader: NOISE + `varying vec2 v;uniform float uBeat,uTime,s;uniform vec2 r;void main(){vec2 g=v*r*5.,i=(floor(g)+.5)/r/5.;vec2 p=(i-.5)*r/min(r.x,r.y);float b=uBeat,k=beatK(b),m=mod(floor(b/8.)+s,5.),f=0.,e=0.;
      if(m<1.){f=step(.5,fract(length(p)*3.-b*.5));e=step(.92,fract(length(p)*3.-b*.5));}
      else if(m<2.){float c=floor(i.x*9.);f=step(i.y,.15+.8*h21(vec2(c,floor(b*2.)))*(.45+.55*k));e=step(.75,i.y)*f;}
      else if(m<3.){f=step(.55,fract((p.x+p.y*sign(p.x))*2.-b));e=step(.5,fract(b*.5))*step(abs(p.x),.12);}
      else if(m<4.){float a=atan(p.x,p.y)/6.283;f=step(.5,fract(a*10.+b*.25+(length(p)>.45?.5:0.)));e=smoothstep(.12+.1*k,.1+.1*k,length(p));}
      else{f=step(.5,fract(p.x*5.))*(.4+.6*k);e=step(.94,fract(i.y*2.-b*.5));}
      vec3 c=mix(vec3(.03,.004,.006),vec3(1.5,.05,.05),f);c=mix(c,mod(floor(b/4.)+s,2.)<1.?vec3(2.1,1.35,.1):vec3(1.9,1.8,1.6),e);
      vec2 q=fract(g)-.5;c*=smoothstep(.5,.3,max(abs(q.x),abs(q.y)))*(.55+.7*k);gl_FragColor=vec4(c,1.);}`,
  }));
}
// Lichterketten: alle Birnen in einem Zeichenaufruf. Eintrag: [x, y, z, Farbe, Phase]
export function bulbs(list, size = 0.5) {
  const g = new T.BufferGeometry(), c = new T.Color(); g.setAttribute('position', new T.Float32BufferAttribute(list.flatMap(q => q.slice(0, 3)), 3));
  g.setAttribute('col', new T.Float32BufferAttribute(list.flatMap(q => c.set(q[3] ?? C.banana).toArray()), 3)); g.setAttribute('ph', new T.Float32BufferAttribute(list.map((q, i) => q[4] ?? i / 4), 1));
  const m = new T.Points(g, new T.ShaderMaterial({ uniforms: { uBeat: U.beat, px: U.px, s: { value: size } }, ...add,
    vertexShader: 'attribute vec3 col;attribute float ph;uniform float uBeat,px,s;varying vec3 c;void main(){vec4 m=modelViewMatrix*vec4(position,1.);float k=pow(1.-fract(uBeat*.5-ph),2.);c=col*(.55+1.5*k);gl_PointSize=min(70.,s*px*1.1/-m.z);gl_Position=projectionMatrix*m;}',
    fragmentShader: 'varying vec3 c;void main(){float d=length(gl_PointCoord-.5)*2.;float a=smoothstep(.42,.2,d)+pow(max(0.,1.-d),3.)*.3;gl_FragColor=vec4(c,a);}' })); m.frustumCulled = false; return m;
}
export function festoon(a, b, n = 14, sag = 1.6, col = [C.banana]) { return Array.from({ length: n + 1 }, (_, i) => { const t = i / n; return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - Math.sin(t * Math.PI) * sag, a[2] + (b[2] - a[2]) * t, col[i % col.length], i / 5]; }); }
export function dust(color = 0xffb070, n = 260, rain = false) {
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(Array.from({ length: n * 3 }, () => Math.random()), 3));
  const m = new T.Points(g, new T.ShaderMaterial({ uniforms: { uTime: U.time, px: U.px, c: { value: new T.Color(color) }, r: { value: rain ? 1 : 0 } }, ...add,
    vertexShader: 'uniform float uTime,px,r;varying float a;void main(){vec3 B=vec3(34.,16.,34.);vec3 v=mix(vec3(.4,.25,.3),vec3(1.,-24.,0.),r);vec3 p=mod(position*B+v*uTime+vec3(sin(uTime*.5+position.y*40.),0.,0.)*(1.-r)-cameraPosition,B)-B*.5+cameraPosition;p.z-=8.;vec4 m=viewMatrix*vec4(p,1.);a=smoothstep(17.,8.,-m.z)*smoothstep(1.,3.,-m.z)*step(0.,p.y);gl_PointSize=min(mix(9.,40.,r),mix(.035,.3,r)*px/-m.z);gl_Position=projectionMatrix*m;}',
    fragmentShader: 'uniform vec3 c;uniform float r;varying float a;void main(){vec2 q=gl_PointCoord-.5;float d=r>.5?smoothstep(.05,0.,abs(q.x))*(.5-abs(q.y)):smoothstep(.5,0.,length(q));gl_FragColor=vec4(c*1.6,d*a*.8);}' })); m.frustumCulled = false; return m;
}
export function confetti(scene, n = 320) {
  const g = new T.InstancedBufferGeometry().copy(new T.PlaneGeometry(0.2, 0.13)); g.instanceCount = n; const c = new T.Color(), s = [], k = [];
  for (let i = 0; i < n; i++) { s.push(rnd(-1, 1), Math.random(), rnd(-1, 1), Math.random()); k.push(...c.set(pick([C.red, C.white, C.banana, C.banana])).toArray()); }
  g.setAttribute('sd', new T.InstancedBufferAttribute(new Float32Array(s), 4)); g.setAttribute('col', new T.InstancedBufferAttribute(new Float32Array(k), 3));
  const m = new T.Mesh(g, new T.ShaderMaterial({ uniforms: { t: { value: 99 }, o: { value: new T.Vector3() }, w: { value: 6 }, gy: { value: 0 } }, side: T.DoubleSide,
    vertexShader: 'attribute vec4 sd;attribute vec3 col;uniform float t,w,gy;uniform vec3 o;varying vec3 c;void main(){float a=t*(4.+sd.w*7.)+sd.x*9.,b=t*(3.+sd.y*6.);vec3 p=position;p.xy=mat2(cos(a),-sin(a),sin(a),cos(a))*p.xy;p.yz=mat2(cos(b),-sin(b),sin(b),cos(b))*p.yz;float e=1.-exp(-t*2.6);vec3 q=o+vec3(sd.x*w*e+sin(t*2.+sd.w*20.)*.4,(5.+9.*sd.y)*e-t*t*.35-t*(1.4+sd.w),sd.z*w*e);c=col*(.55+1.1*abs(cos(b)));gl_Position=projectionMatrix*viewMatrix*vec4(q+p*step(gy,q.y),1.);}',
    fragmentShader: 'varying vec3 c;void main(){gl_FragColor=vec4(c,1.);}' })); m.frustumCulled = false; m.visible = false; scene.add(m);
  return { burst(x, y, z, w = 6, gy = 0) { m.material.uniforms.gy.value = gy; m.material.uniforms.t.value = 0; m.material.uniforms.o.value.set(x, y, z); m.material.uniforms.w.value = w; m.visible = true; }, update(dt, z) { const u = m.material.uniforms; u.t.value += dt; if (z !== undefined) u.o.value.z = z; if (u.t.value > 7) m.visible = false; } };
}

// ---------- Affe: glattes Netz mit Knochen, Fell aus Schalen ----------
function decode(k) {
  const q = MODELS[k], r = Uint8Array.from(atob(q.d), c => c.charCodeAt(0)).buffer, n = q.n;
  return { n, pos: Float32Array.from(new Int16Array(r, 0, n * 3), x => x / 32767 * q.m), nor: Float32Array.from(new Int8Array(r, n * 6, n * 3), x => x / 127), kind: Float32Array.from(new Uint8Array(r, n * 9, n * 3), x => x / 255), idx: new Uint16Array(r.slice(n * 12)) };
}
const BONES = [ // Name, Elternteil, Gelenk, Ende, Dicke
  ['hips', -1, [0, 0.85, 0], [0, 1, 0], 0.34], ['chest', 0, [0, 1.1, 0], [0, 1.5, 0], 0.4], ['head', 1, [0, 1.76, 0], [0, 2.25, 0], 0.36],
  ['armL', 1, [-0.43, 1.5, 0], [-0.78, 1.17, 0], 0.17], ['foreL', 3, [-0.8, 1.15, 0], [-1.25, 0.68, 0.06], 0.14], ['armR', 1, [0.43, 1.5, 0], [0.78, 1.17, 0], 0.17], ['foreR', 5, [0.8, 1.15, 0], [1.25, 0.68, 0.06], 0.14],
  ['legL', 0, [-0.21, 0.78, 0], [-0.27, 0.46, 0.05], 0.18], ['shinL', 7, [-0.27, 0.44, 0.05], [-0.28, 0.08, 0.08], 0.14], ['legR', 0, [0.21, 0.78, 0], [0.27, 0.46, 0.05], 0.18], ['shinR', 9, [0.27, 0.44, 0.05], [0.28, 0.08, 0.08], 0.14]];
const bases = {}, baseOf = key => bases[key] ||= (() => {
  const d = decode(key), si = new Uint16Array(d.n * 4), sw = new Float32Array(d.n * 4);
  for (let i = 0; i < d.n; i++) {
    const p = [d.pos[i * 3], d.pos[i * 3 + 1], d.pos[i * 3 + 2]];
    const w = BONES.map(([nm, , a, b, r], j) => { if (/[LR]$/.test(nm) && Math.sign(a[0]) * p[0] < -0.02) return [0, j]; const v = b.map((x, k) => x - a[k]), q = p.map((x, k) => x - a[k]), h = Math.min(1, Math.max(0, v.reduce((s, x, k) => s + x * q[k], 0) / v.reduce((s, x) => s + x * x, 0))); return [1 / (Math.max(0, Math.hypot(...q.map((x, k) => x - v[k] * h)) - r) + 0.035) ** 4, j]; }).sort((a, b) => b[0] - a[0]).slice(0, 4), t = w.reduce((s, x) => s + x[0], 0);
    w.forEach(([x, j], k) => { si[i * 4 + k] = j; sw[i * 4 + k] = x / t; });
  }
  const fur = []; for (let i = 0; i < d.idx.length; i += 3) if ([0, 1, 2].some(k => d.kind[d.idx[i + k] * 3] < 0.45)) fur.push(d.idx[i], d.idx[i + 1], d.idx[i + 2]);
  return { ...d, si, sw, fur };
})();
export const baseKind = m => baseOf(m ? "mini" : "ape").kind, baseFur = m => baseOf(m ? "mini" : "ape").fur;
export const SHELLS = { n: 14 };
const apeMats = {};
const glowU = () => ({ uGold: { value: 0 } });
const apeMat = g => patch(std(), { rim: 1.1, grunge: 0, key: 'ape', uni: g, frag: 'diffuseColor.rgb*=.8+.4*fbm(vLp*9.);', vhead: 'uniform float uGold;', emis: '' });
const FURV = 'attribute float shell;varying float vSh;';
const furMat = g => patch(std(), {
  rim: 1.5, grunge: 0, key: 'fur', uni: g, vhead: FURV, vert: 'vSh=shell;vec3 fd=normalize(normal+vec3(sin(uTime*2.+position.y*4.)*.12,-.75*shell,-.12));transformed+=fd*shell*.085*(1.-.55*smoothstep(1.85,2.05,position.y)*step(.1,position.z));',
  frag: 'vec3 fq=vLp*44.;vec3 fi=floor(fq);float fh=h31(fi);float fdist=length(fract(fq)-.5-.25*(vec3(h31(fi+1.),h31(fi+2.),h31(fi+3.))-.5));if(vSurf.y<.5||fdist>.62*(1.-vSh*.85)*(.55+.6*fh))discard;diffuseColor.rgb*=(.38+1.05*vSh)*(.8+.4*fh);',
});
export const RARE = { 1: ['Normal', '#9aa3ad'], 2: ['Selten', '#3aa0ff'], 3: ['Episch', '#c25bff'], 4: ['Legendär', '#ffb01f'] };
export const LOOKS = [
  { id: 'classic', name: 'Käfig-Affe', r: 1, cost: 0, fur: C.fur, phones: C.red },
  { id: 'shades', name: 'Sonnenbrille', r: 1, cost: 60, fur: 0x4a3024, shades: C.dark, phones: C.banana },
  { id: 'bucket', name: 'Fischerhut', r: 1, cost: 150, fur: C.fur, hat: 'bucket', shades: C.red },
  { id: 'tactic', name: 'Taktik-Affe', r: 2, cost: 250, fur: 0x54402c, hat: 'helmet', vest: 0x4b5038 },
  { id: 'circus', name: 'Zirkusdirektor', r: 2, cost: 300, fur: 0x3a2f35, hat: 'top', vest: C.red },
  { id: 'storm', name: 'Sturm-Springer', r: 2, cost: 400, fur: 0x7a4a86, skin: 0xf0b48c, hat: 'cap', pack: true },
  { id: 'white', name: 'Schneeaffe', r: 3, cost: 500, fur: 0xd8d4d2, skin: 0xd98880, shades: C.red, phones: 0x4fd0ff },
  { id: 'block', name: 'Block-Affe', r: 3, cost: 600, fur: C.fur, block: true },
  { id: 'cyber', name: 'Cyber-Affe', r: 3, cost: 800, fur: 0x23232c, skin: 0x8d7f86, visor: 0x18f0ff, cyber: true },
  { id: 'gold', name: 'Goldener Gorilla', r: 4, cost: 1000, fur: 0xe09a10, skin: 0x5a3216, shades: C.dark, vest: C.dark, phones: C.white },
  { id: 'super', name: 'Super-Affe', r: 4, cost: 1500, fur: 0x3a2018, spikes: true, vest: 0x7a1420, aura: true },
];
const spikes = [[0, 2.55, 0.02, -0.15, 0, 0.62], [-0.2, 2.5, 0, -0.1, 0.5, 0.52], [0.2, 2.5, 0, -0.1, -0.5, 0.52], [-0.08, 2.52, -0.2, -0.7, 0.2, 0.6], [0.14, 2.48, -0.22, -0.8, -0.3, 0.55], [-0.32, 2.34, -0.1, -0.3, 0.95, 0.45], [0.32, 2.34, -0.1, -0.3, -0.95, 0.45], [0, 2.32, -0.38, -1.3, 0, 0.6], [-0.22, 2.25, -0.34, -1.2, 0.5, 0.45], [0.22, 2.25, -0.34, -1.2, -0.5, 0.45], [0.07, 2.5, 0.22, 0.45, -0.15, 0.4]]
  .map(([x, y, z, rx, rz, h]) => [new T.ConeGeometry(0.15, h, 6).translate(0, h * 0.35, 0), x, y, z, rx, 0, rz]);
const auraMat = new T.ShaderMaterial({ uniforms: { uTime: U.time, uBeat: U.beat }, ...add, side: T.DoubleSide,
  vertexShader: 'varying vec2 v;void main(){v=uv;vec4 m=modelViewMatrix*vec4(0.,position.y,0.,1.);m.x+=position.x;m.z-=.7;gl_Position=projectionMatrix*m;}',
  fragmentShader: NOISE + 'varying vec2 v;uniform float uTime,uBeat;void main(){vec2 p=vec2((v.x-.5)*2.,v.y);float n=fbm(vec3(p.x*4.,p.y*4.-uTime*5.,uTime));float w=.62*pow(max(0.,1.-p.y),.55)*(.6+.8*n)*smoothstep(-.12,.22,p.y);float d=abs(p.x);float f=smoothstep(w,w*.35,d);float e=smoothstep(.0,.25,f)*smoothstep(1.,.35,f);gl_FragColor=vec4(vec3(2.6,1.35,.16)*(f*.16+e*1.1)*(.8+.4*beatK(uBeat)),f);}' });

// hero: mit Fell (Spielfigur), mini: vereinfachtes Netz fuer viele Figuren
export function makeApe(look = LOOKS[0], hero = false, mini = false) {
  const base = look.block ? null : baseOf(mini ? 'mini' : 'ape');
  const F = look.fur, S = look.skin || C.skin, g = new T.Group(), body = new T.Group(), gu = glowU(), extras = {};
  const bones = BONES.map(([n]) => { const b = new T.Bone(); b.name = n; return b; }), B = Object.fromEntries(bones.map(b => [b.name, b]));
  BONES.forEach(([, p, a], i) => { const o = p < 0 ? [0, 0, 0] : BONES[p][2]; bones[i].position.set(a[0] - o[0], a[1] - o[1], a[2] - o[2]); (p < 0 ? body : bones[p]).add(bones[i]); });
  const wear = (bone, parts, mat) => { if (!parts.length) return; const m = mesh(parts, mat), a = BONES.find(b => b[0] === bone)[2]; m.position.set(-a[0], -a[1], -a[2]); B[bone].add(m); return m; };
  const head = [], chest = [], onHead = (...p) => head.push(...p);
  if (look.block) {
    const px = (bone, ...p) => wear(bone, p, pixel); const b = cube;
    px('hips', b(0.8, 0.5, 0.5, F, 0, 0.9, 0)); px('chest', b(1, 0.72, 0.56, F, 0, 1.4, 0), b(0.6, 0.6, 0.06, S, 0, 1.36, 0.29));
    px('head', b(0.86, 0.8, 0.8, F, 0, 2.16, 0), b(0.7, 0.5, 0.06, S, 0, 2.1, 0.42), b(0.5, 0.25, 0.16, S, 0, 1.95, 0.5), b(0.16, 0.16, 0.04, 0xffffff, -0.2, 2.2, 0.46), b(0.16, 0.16, 0.04, 0xffffff, 0.2, 2.2, 0.46), b(0.08, 0.16, 0.05, C.dark, -0.16, 2.2, 0.465), b(0.08, 0.16, 0.05, C.dark, 0.16, 2.2, 0.465), b(0.3, 0.05, 0.03, 0x5a2a20, 0, 1.92, 0.59), b(0.14, 0.3, 0.2, S, -0.5, 2.16, 0), b(0.14, 0.3, 0.2, S, 0.5, 2.16, 0));
    for (const [s, k] of [[-1, 'L'], [1, 'R']]) { px('arm' + k, part(new T.BoxGeometry(0.58, 0.3, 0.3), F, s * 0.62, 1.32, 0, 0, 0, -s * 0.76)); px('fore' + k, part(new T.BoxGeometry(0.5, 0.29, 0.29), F, s * 0.96, 0.98, 0.02, 0, 0, -s * 0.8), part(new T.BoxGeometry(0.24, 0.31, 0.31), S, s * 1.2, 0.72, 0.05, 0, 0, -s * 0.8)); px('leg' + k, b(0.34, 0.4, 0.36, F, s * 0.24, 0.62, 0.02)); px('shin' + k, b(0.33, 0.32, 0.35, F, s * 0.27, 0.32, 0.04), b(0.36, 0.17, 0.5, S, s * 0.28, 0.085, 0.1)); }
  } else {
    const col = new Float32Array(base.n * 3), surf = new Float32Array(base.n * 3), f = new T.Color(F), s = new T.Color(S), c = new T.Color(), fs = new Float32Array(base.n * 3);
    for (let i = 0; i < base.n; i++) { const k = base.kind[i * 3], ao = base.kind[i * 3 + 1]; c.copy(f).multiplyScalar(0.72).lerp(s, k).multiplyScalar(0.3 + 0.7 * ao); c.toArray(col, i * 3); surf[i * 3] = 0.85 - 0.4 * k; c.copy(f).lerp(s, Math.max(0, k * 0.5)).multiplyScalar(0.35 + 0.65 * ao); c.toArray(fs, i * 3); }
    const attr = (geo, cl, sf) => { geo.setAttribute('position', base.aP ||= new T.BufferAttribute(base.pos, 3)); geo.setAttribute('normal', base.aN ||= new T.BufferAttribute(base.nor, 3)); geo.setAttribute('skinIndex', base.aI ||= new T.BufferAttribute(base.si, 4)); geo.setAttribute('skinWeight', base.aW ||= new T.BufferAttribute(base.sw, 4)); geo.setAttribute('color', new T.BufferAttribute(cl, 3)); geo.setAttribute('surf', sf); return geo; };
    const geo = attr(new T.BufferGeometry(), col, new T.BufferAttribute(surf, 3)); geo.setIndex(base.aX ||= new T.BufferAttribute(base.idx, 1));
    const m = new T.SkinnedMesh(geo, mini ? (apeMats.mini ||= apeMat(gu)) : apeMat(gu)); m.castShadow = m.receiveShadow = true; m.frustumCulled = false; body.add(m); body.updateMatrixWorld(true); const sk = new T.Skeleton(bones); m.bind(sk, new T.Matrix4());
    if (hero && SHELLS.n) {
      base.aF ||= (() => { const a = new Float32Array(base.n * 3); for (let i = 0; i < base.n; i++) { a[i * 3] = 0.8; a[i * 3 + 1] = base.kind[i * 3] < 0.42 ? 1 : 0; } return new T.BufferAttribute(a, 3); })(); base.aFX ||= new T.BufferAttribute(new Uint16Array(base.fur), 1);
      const h = attr(new T.InstancedBufferGeometry(), fs, base.aF); h.setIndex(base.aFX); h.instanceCount = SHELLS.n; h.setAttribute('shell', new T.InstancedBufferAttribute(Float32Array.from({ length: SHELLS.n }, (_, i) => (i + 1) / SHELLS.n), 1));
      const fm = new T.SkinnedMesh(h, furMat(gu)); fm.frustumCulled = false; fm.receiveShadow = true; fm.layers.set(1); body.add(fm); fm.bind(sk, new T.Matrix4()); extras.fur = fm;
    }
    if (!look.visor) for (const x of [-0.135, 0.135]) onHead(ball(0.088, M(0xfffaf0, 0.08), x, 2.135, 0.315), ball(0.052, M(look.spikes ? 0x0f8f86 : 0x6a3510, 0.05), x * 0.96, 2.135, 0.362), ball(0.03, M(0x050505, 0.03), x * 0.95, 2.135, 0.392), part(new T.SphereGeometry(0.1, 14, 8, 0, 6.3, 0, 1.15), M(F, 0.8), x, 2.137, 0.312, 0.35));
  }
  const y = 0;
  if (look.shades !== undefined) onHead(box(0.34, 0.19, 0.06, M(0x08080a, 0.06, 0.4), -0.185, 2.14 + y, 0.44, 0, -0.16), box(0.34, 0.19, 0.06, M(0x08080a, 0.06, 0.4), 0.185, 2.14 + y, 0.44, 0, 0.16), box(0.8, 0.045, 0.07, M(look.shades, 0.25, 0.3), 0, 2.235, 0.43), box(0.05, 0.05, 0.5, M(look.shades, 0.3), -0.42, 2.2, 0.2), box(0.05, 0.05, 0.5, M(look.shades, 0.3), 0.42, 2.2, 0.2));
  if (look.phones) { onHead(part(new T.TorusGeometry(0.5, 0.045, 8, 28, Math.PI), M(0x17161b, 0.25, 0.5), 0, 2.08, -0.05)); for (const s of [-1, 1]) onHead(cyl(0.2, 0.2, 0.13, 22, M(0x17161b, 0.3, 0.4), s * 0.52, 2.08, -0.03, 0, 0, Math.PI / 2), part(new T.TorusGeometry(0.14, 0.022, 6, 24), { c: look.phones, s: [0.4, 0, -4] }, s * 0.595, 2.08, -0.03, 0, Math.PI / 2)); }
  if (look.hat === 'bucket') onHead(cyl(0.34, 0.43, 0.3, 24, C.banana, 0, 2.52, -0.05), cyl(0.44, 0.68, 0.16, 24, C.banana, 0, 2.33, -0.05), cyl(0.41, 0.435, 0.07, 24, C.red, 0, 2.42, -0.05));
  if (look.hat === 'top') onHead(cyl(0.37, 0.31, 0.62, 24, M(0x141216, 0.3), 0, 2.76, -0.08), cyl(0.6, 0.6, 0.05, 28, M(0x141216, 0.3), 0, 2.44, -0.08), cyl(0.325, 0.32, 0.12, 24, C.red, 0, 2.54, -0.08));
  if (look.hat === 'helmet') onHead(part(new T.SphereGeometry(0.5, 20, 12, 0, 6.3, 0, 1.5), M(0x4b5038, 0.75), 0, 2.14, -0.08), box(0.5, 0.1, 0.14, M(0x2a2c22, 0.6), 0, 2.44, 0.33), box(0.52, 0.17, 0.12, M(0x0c1a16, 0.08, 0.5), 0, 2.36, 0.42, -0.3), cyl(0.09, 0.09, 0.2, 12, E(0x35ff7a, 1.6), -0.2, 2.42, 0.44, 1.3), cyl(0.09, 0.09, 0.2, 12, E(0x35ff7a, 1.6), 0.2, 2.42, 0.44, 1.3));
  if (look.hat === 'cap') onHead(part(new T.SphereGeometry(0.47, 20, 12, 0, 6.3, 0, 1.35), M(0x18a5d8, 0.5), 0, 2.16, -0.08), cyl(0.34, 0.34, 0.04, 20, M(0xff8a1f, 0.5), 0, 2.27, 0.38, 0.12), box(0.74, 0.17, 0.1, M(0x10131c, 0.08, 0.4), 0, 2.42, 0.3, -0.5), box(0.62, 0.1, 0.11, M(0xff8a1f, 0.15, 0.3), 0, 2.42, 0.31, -0.5));
  if (look.visor) onHead(part(new T.CylinderGeometry(0.43, 0.43, 0.2, 24, 1, false, -1.2, 2.4), M(0x0a0c12, 0.1, 0.8), 0, 2.14, 0.0), part(new T.CylinderGeometry(0.445, 0.445, 0.07, 24, 1, false, -1.1, 2.2), { c: look.visor, s: [0.3, 0, -5] }, 0, 2.15, 0.0), box(0.06, 0.32, 0.5, C.steel, 0, 2.48, -0.12), box(0.03, 0.34, 0.4, E(C.pink, 3), 0, 2.5, -0.12));
  if (look.spikes) onHead(...spikes.map(q => part(q[0], { c: 0xffb81c, s: [0.45, 0, 0.55] }, ...q.slice(1))));
  if (look.vest) { const v = new T.CylinderGeometry(0.5, 0.45, 0.66, 24, 1, true).scale(1.1, 1, 0.86); chest.push(part(v, M(look.vest, 0.7), 0, 1.33, 0.02)); if (look.hat === 'helmet') for (const x of [-0.26, 0, 0.26]) chest.push(box(0.2, 0.24, 0.12, M(0x3a3e2c, 0.8), x, 1.2, 0.43)); else chest.push(cyl(0.505, 0.47, 0.07, 24, M(C.banana, 0.3, 0.6), 0, 1.04, 0.02), box(0.05, 0.56, 0.05, M(C.banana, 0.3, 0.6), 0, 1.36, 0.43)); }
  if (look.pack) chest.push(box(0.62, 0.7, 0.34, M(0xff8a1f, 0.6), 0, 1.36, -0.5), box(0.5, 0.2, 0.1, M(0x18a5d8, 0.5), 0, 1.22, -0.7), cyl(0.11, 0.11, 0.8, 12, M(0xe8eef2, 0.4), 0, 1.78, -0.5, 0, 0, Math.PI / 2));
  if (look.cyber) { chest.push(...[0, 1, 2, 3].map(i => box(0.26 - i * 0.03, 0.09, 0.12, C.steel, 0, 1.62 - i * 0.17, -0.4)), ...[0, 1, 2].map(i => box(0.12, 0.05, 0.05, { c: look.visor, s: [0.4, 0, -5] }, 0, 1.535 - i * 0.17, -0.45))); const a = new T.Vector3(1.0, 0.93, 0.03); wear('foreR', [cyl(0.19, 0.17, 0.42, 14, C.steel, a.x, a.y, a.z, 0, 0, 0.8), part(new T.TorusGeometry(0.19, 0.025, 6, 20).rotateX(Math.PI / 2), { c: C.banana, s: [0.4, 0, -5] }, a.x - 0.08, a.y + 0.08, a.z, 0, 0, 0.8), part(new T.TorusGeometry(0.185, 0.025, 6, 20).rotateX(Math.PI / 2), { c: look.visor, s: [0.4, 0, -5] }, a.x + 0.09, a.y - 0.09, a.z, 0, 0, 0.8)]); }
  wear('head', head); wear('chest', chest); g.add(body);
  const aura = new T.Mesh(new T.PlaneGeometry(3.6, 4.6).translate(0, 2, 0), auraMat); aura.visible = !!look.aura && hero; aura.renderOrder = 5; g.add(aura);
  const crown = look.spikes ? null : wear('head', spikes.map(q => part(q[0], { c: 0xffc02a, s: [0.45, 0, 1.6] }, ...q.slice(1)))); if (crown) crown.visible = false;
  const sh = shadow(2.2); g.add(sh);
  const { armL: aL, armR: aR, foreL: fL, foreR: fR, legL: lL, legR: lR, shinL: sL, shinR: sR, head: hd, chest: ch, hips } = B, axL = new T.Vector3(-0.68, 0.73, 0), axR = new T.Vector3(-0.68, -0.73, 0);
  const elbow = (l, r) => { fL.quaternion.setFromAxisAngle(axL, l); fR.quaternion.setFromAxisAngle(axR, r); }, arms = (x1, z1, x2, z2) => { aL.rotation.set(x1, 0, z1); aR.rotation.set(x2, 0, -z2); }, legs = (a, b, c, d) => { lL.rotation.x = a; lR.rotation.x = b; sL.rotation.x = c; sR.rotation.x = d; };
  const reset = () => { hips.rotation.set(0, 0, 0); hips.position.x = 0; ch.rotation.set(0, 0, 0); hd.rotation.set(0, 0, 0); body.rotation.y = 0; };
  const D = [
    (b, k, s) => { arms(0, -1.9 - k * 0.3, 0, -1.9 - k * 0.3); elbow(0.5 - k * 0.4, 0.5 - k * 0.4); body.position.y = k * 0.2; legs(-0.25 * (1 - k), -0.25 * (1 - k), 0.5 * (1 - k), 0.5 * (1 - k)); hd.rotation.x = k * 0.25 - 0.1; ch.rotation.z = s * 0.1; }, // Arme hoch
    (b, k, s) => { const q = Math.floor(b) % 2 ? 1 : -1; arms(q > 0 ? -1.2 : 0.4, 0.4, q > 0 ? 0.4 : -1.2, 0.4); elbow(1.7, 1.7); hips.position.x = s * 0.16; hips.rotation.y = s * 0.5; ch.rotation.y = -s * 0.8; body.position.y = k * 0.08; legs(-0.3 + s * 0.3, -0.3 - s * 0.3, 0.6, 0.6); hd.rotation.y = s * 0.4; }, // Kaefig-Shuffle
    (b, k, s) => { arms(-0.6 + k * 0.3, 0.1, -0.6 + k * 0.3, 0.1); elbow(2 + s * 0.5, 2 - s * 0.5); body.position.y = -0.05; legs(-0.6, -0.6, 1.1, 1.1); ch.rotation.x = 0.3 - k * 0.25; hd.rotation.x = -0.2; }, // Brust trommeln
    (b, k, s) => { const w = b * Math.PI / 2; body.rotation.y = Math.floor(b / 4) % 2 ? w * 2 : -w * 2; arms(0, -0.8 + Math.sin(w * 2) * 0.5, 0, -0.8 - Math.sin(w * 2) * 0.5); elbow(0.2, 0.2); legs(-0.5 * k, 0, 0.9 * k, 0); body.position.y = k * 0.15; hd.rotation.z = s * 0.2; }, // Bananen-Kreisel
  ];
  g.userData = {
    body, bones: B, aura, superOn(on) { aura.visible = on || (!!look.aura && hero); if (crown) crown.visible = on; if (extras.fur && on !== extras.gold) { extras.gold = on; extras.fur.material.emissive.set(on ? 0x8a4a00 : 0); extras.fur.material.emissiveIntensity = 0.7; } },
    run(p, amt = 1) { reset(); const s = Math.sin(p) * amt, c = Math.cos(p) * amt; arms(s * 1.05, 0.62 - 0.1 * amt, -s * 1.05, 0.62 - 0.1 * amt); elbow(0.25 + amt * (0.8 - s * 0.35), 0.25 + amt * (0.8 + s * 0.35)); legs(-s * 0.95 - 0.12 * amt, s * 0.95 - 0.12 * amt, amt * (0.65 + 0.65 * Math.max(0, -c)), amt * (0.65 + 0.65 * Math.max(0, c))); body.position.y = Math.abs(c) * 0.14; body.rotation.x = 0.2 * amt; ch.rotation.y = s * 0.28; hips.rotation.y = -s * 0.22; hd.rotation.set(-0.14 * amt, -s * 0.2, 0); },
    dance(b, style = 0) { reset(); body.rotation.x = 0; D[style % D.length](b, Math.abs(Math.sin(b * Math.PI)), Math.sin(b * Math.PI)); },
    sit() { reset(); arms(-1, 0.55, -1, 0.55); elbow(0.4, 0.4); legs(-1.45, -1.45, 1.2, 1.2); body.position.y = -0.45; body.rotation.x = 0; },
    aim(p, amt) { g.userData.run(p, amt); aR.rotation.set(-1.5, 0, -0.62); fR.quaternion.setFromAxisAngle(axR, 0.05); aL.rotation.set(-1.25, 0.5, 0.62); fL.quaternion.setFromAxisAngle(axL, 0.6); body.rotation.x = 0.05; },
    air() { reset(); arms(-0.3, -1.2, -0.3, -1.6); elbow(0.5, 0.5); legs(-1.25, -0.5, 1.4, 0.9); body.rotation.x = 0.12; hd.rotation.x = -0.15; },
    cast() { reset(); arms(-1.45, 0.62, -1.45, 0.62); elbow(0.2, 0.2); legs(-0.5, 0.35, 0.6, 0.2); body.rotation.x = 0.1; },
    setY(v) { body.position.y = v; sh.material.opacity = 0.6 / (1 + v); },
  };
  return g;
}

// ---------- Publikum: huepft im Shader zum Takt, manche mit Leuchtstab ----------
const crowdMat = patch(std({ envMapIntensity: 0.25 }), {
  rim: 1.3, grunge: 0, key: 'crowd', vhead: 'attribute vec2 fan;',
  vert: `float ph=fract(sin(dot(instanceMatrix[3].xz,vec2(12.9,78.2)))*43758.5);float k=abs(sin(3.14159*(uBeat+ph*.16)));
    if(fan.x<.5)vColor.rgb=color.rgb;if(fan.y>.5){if(ph<.62)transformed=vec3(.7,2.2,.1);vColor.rgb=ph>.88?vec3(1.,.95,.85):ph>.75?vec3(1.,.55,.05):vec3(1.,.05,.06);}
    float up=smoothstep(1.7,2.3,position.y);transformed.x+=up*sin(3.14159*uBeat*.5+ph*2.)*.28*step(.45,abs(position.x));transformed.y+=k*(.12+ph*.42);transformed.xz*=1.+.05*(1.-k);`,
});
let crowdGeo;
export function crowd(spots, facing = Math.PI) {
  crowdGeo ||= (() => {
    const d = decode('fan'), stick = cyl(0.035, 0.035, 0.7, 6, E(0xffffff, 4), 0.73, 2.78, 0.2, 0.2), sn = stick.attributes.position.count, n = d.idx.length + sn, P = new Float32Array(n * 3), N = P.slice(), K = P.slice(), S = P.slice(), Fn = new Float32Array(n * 2), c = new T.Color();
    d.idx.forEach((v, i) => { const k = d.kind[v * 3], ao = d.kind[v * 3 + 1], sh = d.kind[v * 3 + 2]; for (let j = 0; j < 3; j++) { P[i * 3 + j] = d.pos[v * 3 + j]; N[i * 3 + j] = d.nor[v * 3 + j]; } c.set(sh > 0.5 ? 0xffffff : k > 0.5 ? C.skin : 0x4a2c1c).multiplyScalar(0.3 + ao * 0.7).toArray(K, i * 3); S[i * 3] = 0.75; Fn[i * 2] = sh > 0.5 ? 1 : 0; });
    const o = d.idx.length; P.set(stick.attributes.position.array, o * 3); N.set(stick.attributes.normal.array, o * 3); K.set(stick.attributes.color.array, o * 3); S.set(stick.attributes.surf.array, o * 3); for (let i = 0; i < sn; i++) Fn[(o + i) * 2 + 1] = 1;
    const g = new T.BufferGeometry(); for (const [k, a, z] of [['position', P, 3], ['normal', N, 3], ['color', K, 3], ['surf', S, 3], ['fan', Fn, 2]]) g.setAttribute(k, new T.BufferAttribute(a, z)); return g;
  })();
  const m = new T.InstancedMesh(crowdGeo, crowdMat, spots.length), o = new T.Object3D(), c = new T.Color(), shirts = [C.red, 0x26222b, C.white, C.banana, 0x3c3540, 0x7c1a20, 0x26222b];
  spots.forEach(([x, z, f, y], i) => { o.position.set(x, y || 0, z); o.rotation.y = (f ?? facing) + rnd(-0.3, 0.3); o.scale.setScalar(rnd(0.82, 1.06)); o.updateMatrix(); m.setMatrixAt(i, o.matrix); m.setColorAt(i, c.set(pick(shirts))); });
  m.frustumCulled = false; m.layers.set(1); return m;
}
export const crowdTick = dt => { U.beat.value = music.beat; U.time.value += dt; };

// ---------- Requisiten ----------
export function bananaGeo() {
  const g = new T.TorusGeometry(0.36, 0.13, 7, 18, Math.PI * 0.9), p = g.attributes.position;
  for (let i = 0; i < p.count; i++) { const a = Math.atan2(p.getY(i), p.getX(i)), t = Math.max(0, Math.min(1, a / (Math.PI * 0.9))), k = Math.sin(t * Math.PI) ** 0.45 * 0.86 + 0.14, x = Math.cos(a) * 0.36, y = Math.sin(a) * 0.36; p.setXYZ(i, x + (p.getX(i) - x) * k, y + (p.getY(i) - y) * k, p.getZ(i) * k); }
  g.computeVertexNormals(); const q = part(g, { c: C.banana, s: [0.3, 0, 0.45] }, 0, -0.2, 0), c = q.attributes.color, s = q.attributes.surf, P = q.attributes.position, d = new T.Color(0x3a2208);
  for (let i = 0; i < c.count; i++) { const a = Math.atan2(P.getY(i) + 0.2, P.getX(i)); if (a < 0.16 || a > 2.68) { c.setXYZ(i, d.r, d.g, d.b); s.setXYZ(i, 0.7, 0, 0); } } return q;
}
export const bananaMat = lit;
export function speaker(w = 1.7, h = 3, d = 1.3, led = C.red) {
  const p = [box(w, h, d, M(0x141218, 0.55, 0.2), 0, h / 2, 0)], n = Math.max(1, Math.round(h / 1.5));
  for (const x of [-1, 1]) p.push(cube(0.07, h * 0.96, 0.07, C.steel, x * (w / 2 - 0.03), h / 2, d / 2 - 0.02));
  for (let i = 0; i < n; i++) {
    const y = h / n * (i + 0.5), r = Math.min(w, h / n) * 0.4, z = d / 2;
    p.push(part(new T.TorusGeometry(r, r * 0.09, 8, 30), C.steel, 0, y, z), part(new T.TorusGeometry(r * 0.9, r * 0.04, 6, 30), { c: led, s: [0.4, 0, -5] }, 0, y, z + 0.03), part(new T.CylinderGeometry(r * 0.88, r * 0.3, 0.02 + r * 0.25, 26, 1, true).scale(-1, 1, 1), M(0x2b2830, 0.7), 0, y, z - 0.02, Math.PI / 2), part(new T.CircleGeometry(r * 0.86, 26), M(0x1b191f, 0.6), 0, y, z + 0.01), part(new T.TorusGeometry(r * 0.55, r * 0.1, 6, 26), M(0x36323c, 0.5), 0, y, z), part(new T.SphereGeometry(r * 0.3, 14, 8), M(0xaab0b8, 0.2, 0.9), 0, y, z));
  }
  return mesh(p);
}
export function trussParts(len, x, y, z, vertical = false, color = C.steel) {
  const p = [], s = 0.19, bar = (w, h, d, a, b, c, r = 0) => p.push(vertical ? cube(h, w, d, color, x + b, y + a, z + c, 0, 0, -r) : cube(w, h, d, color, x + a, y + b, z + c, 0, 0, r));
  for (const a of [-s, s]) for (const b of [-s, s]) bar(len, 0.08, 0.08, 0, a, b);
  const n = Math.round(len / 0.6); for (let i = 0; i < n; i++) for (const q of [s, -s]) bar(0.55, 0.045, 0.045, -len / 2 + (i + 0.5) * len / n, 0, q, i % 2 ? 0.75 : -0.75); return p;
}
export function tent(r = 6, h = 4, lights = true) {
  const p = [], n = 20, g = new T.Group();
  for (let i = 0; i < n; i++) {
    const da = Math.PI * 2 / n, a = i * da, col = M(i % 2 ? 0xc81820 : 0xf1e6d6, 0.75), c = (t, b, hh, y) => p.push(part(new T.CylinderGeometry(t, b, hh, 2, 1, true, a, da), col, 0, y, 0));
    c(r, r, h, h / 2); c(r * 0.62, r * 1.1, h * 0.42, h * 1.21); c(r * 0.3, r * 0.62, h * 0.42, h * 1.63); c(0.05, r * 0.3, h * 0.62, h * 2.15); p.push(part(new T.CircleGeometry(r * 0.17, 12, Math.PI, Math.PI), col, Math.sin(a + da / 2) * r * 1.1, h, Math.cos(a + da / 2) * r * 1.1, 0, a + da / 2));
  }
  p.push(cyl(0.05, 0.05, 2, 5, C.steel, 0, h * 2.7, 0), cube(1.3, 0.65, 0.04, E(C.banana, 0.7), 0.68, h * 2.7 + 0.65, 0), box(r * 0.55, h * 0.78, 0.3, E(0xff7a20, 1.5), 0, h * 0.38, r * 0.97)); g.add(mesh(p, litTwo));
  if (lights) { const l = []; for (let i = 0; i < 28; i++) { const a = i / 28 * 6.283; l.push([Math.sin(a) * r * 1.12, h + 0.1, Math.cos(a) * r * 1.12, i % 2 ? C.white : C.banana]); } g.add(bulbs(l, 0.7)); } return g;
}
export function cage(r, h, n, from = 0, to = Math.PI * 2) {
  const p = []; for (let i = 0; i <= n; i++) { const a = from + i / n * (to - from); p.push(cyl(0.1, 0.1, h, 8, C.steel, Math.cos(a) * r, h / 2, Math.sin(a) * r)); }
  for (const y of [0.15, h * 0.5, h]) p.push(part(new T.TorusGeometry(r, 0.14, 8, 60, to - from).rotateX(Math.PI / 2), M(0xb0b5bb, 0.25, 0.95), 0, y, 0)); return p;
}
export function ferris(R = 11) {
  const g = new T.Group(), w = new T.Group(), p = [], l = [], n = 14, cabs = [];
  for (const z of [-0.8, 0.8]) { p.push(tor(R, 0.12, C.steel, 0, 0, z), tor(R * 0.72, 0.07, C.steel, 0, 0, z)); for (let i = 0; i < n; i++) p.push(cube(R, 0.09, 0.09, C.steel, Math.cos(i / n * 6.283) * R / 2, Math.sin(i / n * 6.283) * R / 2, z, 0, 0, i / n * 6.283)); }
  for (let i = 0; i < 84; i++) { const a = i / 84 * 6.283; l.push([Math.cos(a) * R, Math.sin(a) * R, 0.95, i % 3 ? C.red : C.white, i / 6]); } for (let i = 0; i < n; i++) for (let j = 1; j < 9; j++) l.push([Math.cos(i / n * 6.283) * R * j / 9, Math.sin(i / n * 6.283) * R * j / 9, 0.95, i % 2 ? C.banana : C.red, j / 9]);
  w.add(mesh(p, lit, false), bulbs(l, 0.85)); const cg = geoOf([box(1.5, 1, 1.5, C.red, 0, -0.9, 0), cyl(0.2, 1, 0.5, 8, C.white, 0, 0.1, 0), box(1.3, 0.12, 1.3, E(C.banana, 2), 0, -0.36, 0)]);
  for (let i = 0; i < n; i++) { const c = new T.Mesh(cg, lit); c.position.set(Math.cos(i / n * 6.283) * R, Math.sin(i / n * 6.283) * R, 0); w.add(c); cabs.push(c); } w.position.y = R + 2.2; g.add(w);
  g.add(mesh([cube(0.5, R * 1.16, 0.5, C.steel, -2.7, (R + 2) / 2, -1.6, 0, 0, -0.4), cube(0.5, R * 1.16, 0.5, C.steel, 2.7, (R + 2) / 2, -1.6, 0, 0, 0.4), cube(0.5, R * 1.16, 0.5, C.steel, -2.7, (R + 2) / 2, 1.6, 0, 0, -0.4), cube(0.5, R * 1.16, 0.5, C.steel, 2.7, (R + 2) / 2, 1.6, 0, 0, 0.4), cyl(0.9, 0.9, 3.6, 16, C.red, 0, R + 2.2, 0, Math.PI / 2)], lit, false));
  g.userData.tick = () => { w.rotation.z = music.beat * 0.03; cabs.forEach(c => { c.rotation.z = -w.rotation.z; }); }; return g;
}

// ---------- Hauptbuehne: Gorillakopf, im Maul legt der DJ auf ----------
const kingMat = patch(std({ envMapIntensity: 1.1 }), { rim: 0.9, key: 'king', emis: `if(vSurf.y>.3){float bt=uBeat;float md=mod(floor(bt/8.),4.);float f=0.;float yy=vLp.y,xx=abs(vLp.x);
  if(md<1.)f=smoothstep(.86,1.,fract(yy*.22-bt*.5));else if(md<2.)f=smoothstep(.93,1.,max(fract(xx*.8),fract(yy*.8)))*beatK(bt);else if(md<3.)f=smoothstep(.8,1.,fract((yy-xx*1.3)*.2-bt*.5));else f=step(.62,n3(vec3(floor(vLp*1.6))+floor(bt*2.)))*.55*beatK(bt);
  totalEmissiveRadiance+=mix(vec3(1.5,.05,.04),vec3(1.6,.85,.06),step(.5,fract(floor(bt/4.)*.5)))*f*.9*smoothstep(-3.5,1.,vLp.z);}` });
let kingGeo;
export function kingHead(s = 0.8) {
  kingGeo ||= (() => { const d = decode('king'), g = new T.BufferGeometry(), K = new Float32Array(d.n * 3), S = new Float32Array(d.n * 3), c = new T.Color(); for (let i = 0; i < d.n; i++) { const t = d.kind[i * 3] > 0.5, ao = d.kind[i * 3 + 1]; c.set(t ? 0xfff2d8 : 0x3b2f36).multiplyScalar(0.25 + 0.75 * ao).toArray(K, i * 3); S.set(t ? [0.25, 0, 0.12] : [0.42, 0.55, 0], i * 3); } g.setAttribute('position', new T.BufferAttribute(d.pos, 3)); g.setAttribute('normal', new T.BufferAttribute(d.nor, 3)); g.setAttribute('color', new T.BufferAttribute(K, 3)); g.setAttribute('surf', new T.BufferAttribute(S, 3)); g.setIndex(new T.BufferAttribute(d.idx, 1)); return g; })();
  const g = new T.Group(), m = new T.Mesh(kingGeo, kingMat); m.castShadow = m.receiveShadow = true; g.add(m);
  const eye = []; for (const x of [-1, 1]) { eye.push(part(new T.SphereGeometry(0.62, 18, 12).scale(1.2, 0.75, 0.8), { c: 0xff1a0c, s: [0.3, 0, -9] }, x * 1.75, 9.35, 1.65, 0.1, 0, x * 0.22), part(new T.TorusGeometry(1.75, 0.28, 10, 40), M(0x121116, 0.3, 0.6), x * 5.9, 8.6, -2, 0, Math.PI / 2), cyl(1.8, 1.9, 1.2, 36, M(0x1a181f, 0.35, 0.5), x * 5.7, 8.6, -2, 0, 0, Math.PI / 2), part(new T.TorusGeometry(1.25, 0.13, 8, 40), { c: C.banana, s: [0.4, 0, -7] }, x * 6.35, 8.6, -2, 0, Math.PI / 2)); const h = halo(0xff2a10, 6, 0.8, 2.4); h.position.set(x * 1.75, 9.4, 2.6); g.add(h); }
  eye.push(part(new T.TorusGeometry(6, 0.42, 10, 50, Math.PI), M(0x121116, 0.3, 0.6), 0, 8.6, -2.2)); g.add(mesh(eye)); g.scale.setScalar(s); return g;
}
export function stage(name = 'AFFENKÄFIG') {
  const g = new T.Group(), p = [box(29, 1.7, 9, M(0x141218, 0.6), 0, 0.85, 0), cube(29, 0.1, 0.1, { c: C.red, s: [0.4, 0, -7] }, 0, 1.62, 4.55), cube(29, 0.08, 0.1, E(C.banana, 3), 0, 0.12, 4.55)];
  for (const x of [-14, -7.2, 7.2, 14]) p.push(...trussParts(13, x, 8, 1.5, true)); p.push(...trussParts(28.4, 0, 14.6, 1.5), ...trussParts(6.8, -10.6, 11.4, 1.5), ...trussParts(6.8, 10.6, 11.4, 1.5));
  for (let i = -5; i <= 5; i++) if (i) p.push(cyl(0.13, 0.13, 13, 8, C.steel, i * 1.15, 8, -5.6)); g.add(mesh(p));
  const king = kingHead(0.8); king.position.set(0, 1, -0.6); g.add(king);
  [-1, 1].forEach((s, i) => { const q = screen(6, 7.8, i); q.position.set(s * 10.6, 7, 1.2); g.add(q); const sp = speaker(2.1, 4.4, 1.5); sp.position.set(s * 6.3, 1.7, 3); g.add(sp); const sp2 = speaker(2.1, 3, 1.5); sp2.position.set(s * 13, 1.7, 3); g.add(sp2); });
  for (let i = 0; i < 9; i++) { const s = speaker(2.4, 1.35, 1.2); s.position.set(-11.6 + i * 2.9, 0, 5.4); g.add(s); }
  const s = sign(name, { w: 13.5, bg: '#b3121a', hdr: 1.25 }); s.position.set(0, 16.4, 1.8); g.add(s);
  const dj = makeApe(LOOKS[1]); dj.position.set(0, 2.75, 0.9); g.add(dj); g.add(mesh([box(3.4, 0.9, 1, M(0x141218, 0.4), 0, 3.05, 2.1), cube(3.4, 0.14, 0.04, { c: C.banana, s: [0.4, 0, -6] }, 0, 3.2, 2.62), cyl(0.42, 0.42, 0.08, 24, C.steel, -1, 3.54, 2.1), cyl(0.42, 0.42, 0.08, 24, C.steel, 1, 3.54, 2.1), cube(0.6, 0.08, 0.6, E(C.teal, 1.2), 0, 3.52, 2.1)]));
  const inner = new T.PointLight(0xff5a20, 60, 14, 1.8); inner.position.set(0, 5, 3.2); g.add(inner);
  const back = [], front = []; for (let i = 0; i < 8; i++) { const b = beam(i % 2 ? C.red : C.banana); b.position.set(-10.5 + i * 3, 3, -5); b.scale.set(1, 1.35, 1); g.add(b); back.push(b); } for (let i = 0; i < 6; i++) { const b = beam(i % 2 ? 0xfff0d0 : C.red); b.position.set(-12 + i * 4.8, 14.2, 1.8); g.add(b); front.push(b); const h = halo(i % 2 ? 0xfff0d0 : C.red, 2.6, 0.9, 3); h.position.copy(b.position); g.add(h); b.userData.h = h; }
  const ls = [lasers(9, C.red), lasers(9, 0x18ff9a)]; ls.forEach((l, i) => { l.position.set(i ? 10.6 : -10.6, 11.8, 2); g.add(l); }); const eyes = [-1, 1].map(x => { const l = lasers(3, 0xff2010); l.position.set(x * 1.4, 8.5, 1.8); g.add(l); return l; });
  const fl = [-12.5, -4.8, 4.8, 12.5].map(x => { const f = flame(8); f.position.set(x, 1.7, 4); g.add(f); return f; }); let blow = -9;
  g.userData = { fire() { blow = music.beat; }, tick(b = music.beat) {
    const k = beatK(b); dj.userData.dance(b, Math.floor(b / 16) % 2 ? 0 : 1); inner.intensity = 40 + k * 90; king.scale.setScalar(0.8 + k * 0.008); king.rotation.x = Math.sin(b * Math.PI / 4) * 0.02;
    back.forEach((m, i) => { m.rotation.set(0.12, 0, Math.sin(b * 0.39 + i * 0.7) * 0.75); m.material.uniforms.a.value = 0.16 + k * 0.5; }); front.forEach((m, i) => { m.rotation.set(2.1 + Math.sin(b * 0.4 + i) * 0.25, 0, Math.sin(b * 0.5 + i * 1.3) * 0.5); m.material.uniforms.a.value = (Math.floor(b) + i) % 3 ? 0.14 : 0.5; m.userData.h.material.opacity = (Math.floor(b) + i) % 3 ? 0.25 : 1; });
    const ph = ((b % 32) + 32) % 32; ls.forEach((l, i) => { l.visible = ph >= 8; l.userData.tick(b + i * 2, 1.5, 0.16); }); eyes.forEach(l => { l.visible = ph >= 24; l.userData.tick(b, 0.7, 0.24); });
    if (ph % 16 < 0.1 && b - blow > 8) blow = b; const f = b - blow; fl.forEach((m, i) => { const q = f - (i % 2) * 0.5; m.userData.fire(q > 0 && q < 2 ? Math.sin(q / 2 * Math.PI) ** 0.6 : 0); });
  } }; return g;
}

// ---------- Splitter ----------
export function shards(scene, max = 260, floor = () => 0) {
  const m = new T.InstancedMesh(new T.BoxGeometry(0.28, 0.28, 0.28), new T.MeshStandardMaterial({ roughness: 0.5 }), max), o = new T.Object3D(), c = new T.Color();
  const p = Array.from({ length: max }, () => ({ life: 0, v: new T.Vector3(), x: new T.Vector3(), r: 0, s: 1 })); let at = 0; o.scale.setScalar(0); o.updateMatrix();
  for (let i = 0; i < max; i++) { m.setMatrixAt(i, o.matrix); m.setColorAt(i, c); } m.frustumCulled = false; m.castShadow = true; scene.add(m);
  const fl = halo(0xffb050, 0.01, 0, 3); scene.add(fl); let ft = 0;
  return {
    burst(pos, colors, n = 16, force = 7) {
      for (let i = 0; i < n; i++) { const q = p[at], hot = Math.random() < 0.3; q.life = rnd(0.7, 1.4); q.x.set(pos.x + rnd(-0.5, 0.5), pos.y + rnd(0.2, 1.6), pos.z + rnd(-0.5, 0.5)); q.v.set(rnd(-1, 1) * force, rnd(0.5, 1.4) * force, rnd(-1, 1) * force); q.r = rnd(-9, 9); q.s = hot ? rnd(0.2, 0.4) : rnd(0.5, 1.5); c.set(hot ? 0xff9a30 : pick(colors)); if (hot) c.multiplyScalar(14); m.setColorAt(at, c); at = (at + 1) % max; }
      m.instanceColor.needsUpdate = true; ft = 0.22; fl.position.set(pos.x, pos.y + 1, pos.z); fl.userData.s = force;
    },
    update(dt) {
      ft = Math.max(0, ft - dt); fl.material.opacity = ft * 4; fl.scale.setScalar(0.01 + (fl.userData.s || 1) * (1.3 - ft * 2));
      p.forEach((q, i) => { if (q.life <= 0) return; q.life -= dt; q.v.y -= 22 * dt; q.x.addScaledVector(q.v, dt); const fy = floor(q.x.x, q.x.z) + 0.12; if (q.x.y < fy) { q.x.y = fy; q.v.y *= -0.4; q.v.x *= 0.7; q.v.z *= 0.7; } o.position.copy(q.x); o.rotation.set(q.life * q.r, q.life * q.r * 0.7, 0); o.scale.setScalar(Math.max(0, Math.min(1, q.life * 2)) * q.s); o.updateMatrix(); m.setMatrixAt(i, o.matrix); }); m.instanceMatrix.needsUpdate = true;
    },
  };
}
