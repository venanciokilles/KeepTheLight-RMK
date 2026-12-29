shader_type spatial;
render_mode cull_disabled;
// O casaco aberto em volta da June. Os pontos vêm da simulação (aba_casaco.gd); aqui viram pano liso, com as dobras miúdas onde a lã sobra.
uniform sampler2D pontos : filter_nearest, repeat_disable;
uniform sampler2D cor_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D mascara : filter_linear_mipmap_anisotropic, repeat_enable;
uniform float alto = 1.04;
uniform float corte[13];
uniform vec3 la : source_color = vec3(0.706, 0.682, 0.651);
uniform vec3 forro : source_color = vec3(0.44, 0.345, 0.265);
uniform float espessura = 0.0055;
#include "res://shaders/luz.gdshaderinc"
varying float lado;
varying float vinco;
vec3 pt(ivec2 c) { ivec2 m = textureSize(pontos, 0) - 1; ivec2 k = clamp(c, ivec2(0), m); vec3 a = texelFetch(pontos, k, 0).xyz; return k == c ? a : 2.0 * a - texelFetch(pontos, clamp(2 * k - c, ivec2(0), m), 0).xyz; }
vec4 peso(float f) { float g = 1.0 - f; return vec4(g * g * g, 3.0 * f * f * f - 6.0 * f * f + 4.0, 3.0 * g * g * g - 6.0 * g * g + 4.0, f * f * f) / 6.0; }
vec4 dpeso(float f) { float g = 1.0 - f; return vec4(-g * g, 3.0 * f * f - 4.0 * f, -(3.0 * g * g - 4.0 * g), f * f) * 0.5; }
float larg(float v) { float x = clamp(v, 0.0, 1.0) * 12.0; int i = min(int(x), 11); return mix(corte[i], corte[i + 1], x - float(i)); }
float dobra(vec2 u) { return (textureLod(mascara, vec2(u.x * 1.15 + u.y * 0.22, u.y * 0.16 + 0.3), 2.0).r - 0.5) * 1.5 + (textureLod(mascara, vec2(u.x * 0.55 - u.y * 0.16 + 0.4, u.y * 0.30), 2.0).g - 0.5); }
// Caimento: pregas compridas que nascem no ombro e engrossam até a barra, e os vincos que correm para a mão que fecha a gola. Só para fora, para não furar o que está embaixo.
uniform float caido = 0.0;
float queda(vec2 u) {
	float x = u.x * 44.0 + 1.5 * sin(u.x * 13.0 + 0.6) + 0.9 * sin(u.y * 4.0 + u.x * 9.0); float f = pow(0.5 + 0.5 * sin(x), 1.5) * (0.62 + 0.38 * sin(u.x * 21.0 + 2.0));
	float h = f * 0.034 * smoothstep(0.20, 0.85, u.y) * smoothstep(0.0, 0.09, u.x) * smoothstep(1.0, 0.91, u.x); float L = larg(u.y);
	for (int k = 0; k < 2; k++) { vec2 d = vec2(k == 0 ? u.x * L : (1.0 - u.x) * L, (u.y - 0.175) * alto); float r = length(d); h += 0.0065 * (0.5 + 0.5 * sin(atan(d.y, d.x + 0.02) * 8.5 + 0.7 * float(k))) * smoothstep(0.03, 0.10, r) * exp(-r * r * 14.0) * smoothstep(0.10, 0.16, u.y); }
	return h * (1.0 - 0.7 * caido);
}
void vertex() {
	vec2 g = vec2(textureSize(pontos, 0) - 1); vec2 x = clamp(UV, 0.0, 1.0) * g; ivec2 i = ivec2(min(floor(x), g - 1.0)); vec2 f = x - vec2(i); vec4 wu = peso(f.x); vec4 wv = peso(f.y); vec4 du = dpeso(f.x); vec4 dv = dpeso(f.y);
	vec3 P = vec3(0.0); vec3 A = vec3(0.0); vec3 B = vec3(0.0);
	for (int b = 0; b < 4; b++) for (int a = 0; a < 4; a++) { vec3 q = pt(i + ivec2(a - 1, b - 1)); P += q * wu[a] * wv[b]; A += q * du[a] * wv[b]; B += q * wu[a] * dv[b]; }
	vec2 tam = vec2(larg(UV.y), alto); A *= g.x / tam.x; B *= g.y / tam.y; // 1 = esticado; menos que isso, sobra pano
	vec3 N = normalize(cross(A, B) + vec3(1e-6)); float sobra = clamp(1.0 - length(A), 0.0, 0.6); float am = 0.004 + 0.030 * sobra; am *= smoothstep(0.0, 0.07, UV.x) * smoothstep(1.0, 0.93, UV.x);
	float h = dobra(UV); float hq = queda(UV); vec2 e = vec2(0.012, 0.0); vec2 dh = vec2(dobra(UV + e.xy) - h, dobra(UV + e.yx) - h) / (e.x * tam) * am + vec2(queda(UV + e.xy) - hq, queda(UV + e.yx) - hq) / (e.x * tam); vec3 Nd = normalize(N - normalize(A + 1e-6) * dh.x - normalize(B + 1e-6) * dh.y);
	vec2 para = COLOR.rg * 2.0 - 1.0; vec3 bor = normalize(A + 1e-6) * para.x * step(0.5, abs(para.x)) + normalize(B + 1e-6) * para.y * step(0.5, abs(para.y));
	float bei = smoothstep(0.468, 0.482, abs(UV.x - 0.5)); float es = espessura * (1.0 + 0.45 * bei); // a barra da frente é dobrada e costurada: mais grossa
	VERTEX = P + N * (h * am + hq) + Nd * es * UV2.x + bor * es * UV2.y * COLOR.b; NORMAL = normalize(Nd * UV2.x + bor * UV2.y * COLOR.b + Nd * 1e-4);
	TANGENT = normalize(A - NORMAL * dot(A, NORMAL) + 1e-6); BINORMAL = normalize(cross(NORMAL, TANGENT)); lado = UV2.x; vinco = h * smoothstep(0.0, 0.25, sobra) + (hq / 0.030 - 0.45) * 0.55 * smoothstep(0.2, 0.8, UV.y);
}
void fragment() {
	vec2 tam = vec2(larg(UV.y), alto); vec2 m = vec2(UV.x - 0.5, UV.y) * tam; vec2 uv = m * 5.5; bool dentro = lado < -0.2 && UV.y > 0.098; /* a gola é de lã dos dois lados */ vec4 c = texture(cor_tex, uv); vec3 n = texture(normal_tex, uv).rgb; vec3 G = texture(mascara, m * 0.65 + 0.2).rgb; vec3 D = texture(mascara, m * 3.05).rgb;
	vec3 a = c.rgb * (dentro ? forro * 1.25 : la);
	if (dentro) { // forro de flanela xadrez, gasto
		vec2 q = m / 0.092; vec2 l = abs(fract(q) - 0.5); vec2 larga = smoothstep(vec2(0.27), vec2(0.23), l); vec2 fina = smoothstep(vec2(0.035), vec2(0.018), abs(fract(q + 0.5) - 0.5)); float fio = 0.75 + 0.25 * sin((m.x + m.y) * 1400.0);
		a = mix(a, a * vec3(0.55, 0.62, 0.52), larga.x * 0.62); a = mix(a, a * vec3(0.62, 0.50, 0.46), larga.y * 0.62); a = mix(a, vec3(0.34, 0.29, 0.21) * (0.7 + 0.6 * c.g), max(fina.x, fina.y) * 0.42 * fio);
	}
	a *= mix(0.84, 1.10, G.r * 0.7 + D.g * 0.3) * (1.0 + (dot(c.rgb, vec3(0.333)) - 0.5) * 1.2);
	// costura a três dedos da beirada, com o pesponto, e a quina mais clara de tanto roçar
	vec2 fim = vec2(min(UV.x, 1.0 - UV.x) * tam.x, (1.0 - UV.y) * tam.y); float d1 = abs(fim.x - 0.030); float d2 = abs(fim.y - 0.034); float sulco = max(smoothstep(0.0055, 0.0, d1), smoothstep(0.0055, 0.0, d2)); a *= 1.0 - 0.42 * sulco;
	float ponto = max(smoothstep(0.0016, 0.0008, d1) * step(0.38, fract(m.y / 0.0085)), smoothstep(0.0016, 0.0008, d2) * step(0.38, fract(m.x / 0.0085))); a = mix(a, vec3(0.27, 0.23, 0.17), ponto * 0.75);
	n.x += clamp((fim.x - 0.030) / 0.0055, -1.0, 1.0) * smoothstep(0.0070, 0.0025, d1) * 0.16; n.y += clamp((fim.y - 0.034) / 0.0055, -1.0, 1.0) * smoothstep(0.0070, 0.0025, d2) * 0.16;
	a *= 1.0 + 0.40 * smoothstep(0.35, 0.0, abs(lado)) * D.r; a *= 1.0 + clamp(vinco, -0.5, 0.35) * 0.55;
	float face = pow(1.0 - clamp(dot(normalize(NORMAL), VIEW), 0.0, 1.0), 2.5); a = mix(a, a * 2.2 + vec3(0.02), face * 0.35);
	ALBEDO = a; ROUGHNESS = 0.96; SPECULAR = 0.04; NORMAL_MAP = n; NORMAL_MAP_DEPTH = dentro ? 1.2 : 2.2; AO = dentro ? 0.80 : 1.0; AO_LIGHT_AFFECT = 0.4;
}
