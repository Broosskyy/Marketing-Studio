// Zweigkarten und Rinde, gemeinsam fuer Baeume, Buesche und Hecken. COLOR: Schatten, Schwingen, Ebene, Rinde
uniform sampler2DArray karten : filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2DArray karten_n : filter_linear_mipmap, repeat_disable;
uniform sampler2DArray rinde : filter_linear_mipmap_anisotropic, repeat_enable;
// Der Handy-Renderer zeigt dunkle Farben viel dunkler, dort wird angehoben
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
const float HOCH = 1.5;
#else
const float HOCH = 1.;
#endif
vec3 hell(vec3 c) { return HOCH * c * (c * (c * .305306 + .682171) + .012523); }
vec4 zweig(vec2 uv, float e) { vec4 t = texture(karten, vec3(uv, e)); vec2 d = fwidth(uv * vec2(textureSize(karten, 0).xy)); float mip = max(0., log2(max(d.x, d.y))); t.a = t.a * (1. + min(mip, 5.) * .2); return vec4(hell(t.rgb), t.a); } // kleine Mipstufen verlieren sonst Deckung
