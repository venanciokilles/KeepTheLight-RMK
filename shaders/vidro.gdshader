shader_type spatial;
render_mode cull_disabled, depth_draw_always;
// vidro embaçado com gotas escorrendo; pode acender por instância (postes, lampiões) ou pela casa inteira
global uniform float luz_janelas;
global uniform float tempo_mar;
global uniform float tempestade;
uniform sampler2D mascara : filter_linear_mipmap, repeat_enable;
uniform sampler2D geada : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 cor : source_color = vec3(0.10, 0.13, 0.14);
uniform vec3 brilho : source_color = vec3(1.0, 0.56, 0.20);
uniform float forca = 0.0;
uniform float opaco = 0.45;
uniform float gotas = 1.0;
uniform bool janela = false;
uniform bool fogo = false; // chama: some quando apaga
instance uniform float ligado = 1.0;
#include "res://shaders/neve.gdshaderinc"
varying vec3 pm; varying float fora;
void vertex() { vec3 c = VERTEX; c.y = 0.0; fora = dot(NORMAL, c) > 0.0 ? 1.0 : 0.0; pm = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	if (janela && !FRONT_FACING) discard;
	if (fogo && ligado < 0.05) discard;
	vec3 pn = normalize(cross(dFdx(pm), dFdy(pm))); vec2 tg = normalize(vec2(-pn.z, pn.x) + 1e-4); // a trama corre ao longo do vidro, qualquer que seja o lado para onde ele olha
	vec4 al = abs(vec4(tg.x, tg.y, (tg.x + tg.y) * 0.7071, (tg.x - tg.y) * 0.7071)); float mx = max(max(al.x, al.y), max(al.z, al.w)); float ao_longo = mx == al.x ? pm.x : mx == al.y ? pm.z : mx == al.z ? (pm.x + pm.z) * 0.7071 : (pm.x - pm.z) * 0.7071;
	vec2 u = vec2(ao_longo, pm.y); vec3 m = texture(mascara, u * 0.55).rgb; m = mix(m, texture(mascara, u * 2.3).rgb, 0.55); float emb = smoothstep(0.22, 0.85, m.r * 0.8 + m.g * 0.3);
	vec2 g = u * vec2(26.0, 9.0); vec2 c = floor(g); float h = fract(sin(dot(c, vec2(41.3, 289.1))) * 9973.1); float cai = fract(h * 7.0 + tempo_mar * (0.05 + 0.18 * h) * (0.4 + tempestade));
	vec2 f = fract(g) - vec2(0.5 + (h - 0.5) * 0.5, 1.0 - cai); float gota = smoothstep(0.20, 0.10, length(f * vec2(1.0, 0.45))) * step(0.45, h); float risco = smoothstep(0.10, 0.03, abs(f.x)) * step(0.0, f.y) * step(0.45, h) * 0.45; float ag = (gota + risco) * gotas;
	// geada: cresce em ramos a partir das manchas frias do vidro
	float pena = max(texture(geada, u * 1.15).r, texture(geada, u.yx * 0.73 + 0.31).r * 0.8); float ge = pena * smoothstep(1.02 - neve * 0.75, 1.30 - neve * 0.75, m.r * 0.6 + pena * 0.6) * step(0.01, gotas); ag *= 1.0 - ge;
	float on = ligado * (janela ? luz_janelas * step(0.5, fora) : 1.0);
	ALBEDO = mix(mix(cor, vec3(0.22, 0.24, 0.24), emb * 0.30 * gotas), NEVE_COR * 0.75, ge * 0.7); ROUGHNESS = mix(0.17, 0.46, emb * gotas) * (1.0 - clamp(ag, 0.0, 1.0) * 0.7) + 0.02 + ge * 0.3; SPECULAR = 0.35;
	EMISSION = brilho * forca * on * (janela ? mix(0.55, 1.0, m.r) * (1.0 - ag * 0.35) : 1.0);
	ALPHA = clamp(opaco + emb * 0.25 * gotas + ag * 0.3 + ge * 0.35 + (forca > 0.0 ? on * 0.35 : 0.0) + pow(1.0 - abs(dot(NORMAL, VIEW)), 3.0) * 0.35, 0.0, 1.0);
}
