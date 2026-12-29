shader_type spatial;
#include "res://shaders/tri.gdshaderinc"
#include "res://shaders/luz.gdshaderinc"
#include "res://shaders/neve.gdshaderinc"
global uniform float umidade;
global uniform float tempo_mar;
global uniform float tempestade;
uniform sampler2D superficies : filter_linear_mipmap;
uniform sampler2D grama : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D grama_n : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D terra : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D terra_n : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D areia : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D areia_n : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D pedra : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D pedra_n : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D mascara : filter_linear_mipmap_anisotropic, repeat_enable;
uniform float monte = 0.0; // neve e terra juntas pelo vento na base das casas (COLOR.r)
varying float junta;
varying vec3 pm;
varying vec3 nm;
void vertex() { pm = VERTEX; nm = NORMAL; junta = monte * COLOR.r; }
vec3 nxz(sampler2D t, vec2 uv, float f) { vec2 a = (texture(t, uv).xy * 2.0 - 1.0) * f; return vec3(a.x, 0.0, -a.y); }
void fragment() {
	vec3 n = normalize(nm); vec2 q = pm.xz; vec4 S = texture(superficies, q / 320.0 + 0.5);
	vec3 M = texture(mascara, q * 0.021).rgb; vec3 F = texture(mascara, q * 0.23).rgb;
	vec4 g = mix(texture(grama, q * 0.31), texture(grama, q.yx * 0.083), 0.4); vec4 t = mix(texture(terra, q * 0.36), texture(terra, q.yx * 0.11), 0.3);
	vec4 a = texture(areia, q * 0.27); a.rgb = mix(vec3(dot(a.rgb, vec3(0.33))), a.rgb, 0.55) * mix(1.7, 2.5, texture(mascara, q * 0.021).r); vec3 w = tri_pesos(n); vec4 r = tri_cor(pedra, pm * 0.24, w); r.rgb *= mix(vec3(0.75), tri_cor(pedra, pm * 0.061, w).rgb * 3.0, 0.45);
	// relva rala e seca perto da borda salgada
	float seca = smoothstep(9.0, 3.0, pm.y + M.r * 4.0); g.rgb = mix(g.rgb * vec3(0.50, 0.55, 0.30), g.rgb * vec3(0.85, 0.72, 0.42), max(seca, smoothstep(0.55, 0.8, M.g) * 0.6));
	float wg = 0.42 + F.g * 0.25; float wt = S.r * 1.5 + dot(t.rgb, vec3(0.5)) * 0.5 - 0.12; float wa = S.g * 1.7 + F.r * 0.2 - 0.1; float wr = S.b * 1.6 + dot(r.rgb, vec3(0.5)) * 0.6 - 0.14;
	float mx = max(max(wg, wt), max(wa, wr)) - 0.16; vec4 k = max(vec4(wg, wt, wa, wr) - mx, 0.0); k /= k.x + k.y + k.z + k.w;
	vec4 c = g * k.x + t * k.y + a * k.z + r * k.w; float rug = c.a;
	vec3 nn = n + nxz(grama_n, q * 0.31, 1.1) * k.x + nxz(terra_n, q * 0.36, 1.2) * k.y + nxz(areia_n, q * 0.27, 0.9) * k.z; nn = normalize(nn); nn = normalize(mix(nn, tri_normal(pedra_n, pm * 0.24, w, n, 1.2), k.w));
	// praia: areia encharcada e a última lâmina d'água
	float molh = smoothstep(2.1, 0.5, pm.y + (M.r - 0.5) * 0.8);
	float u = max(umidade, molh); c.rgb *= mix(1.0, 0.55, u); rug = mix(rug, rug * mix(0.85, 0.55, max(k.y, max(k.z, k.w))), u); rug = mix(rug, 0.22, molh * k.z * 0.8);
	// poças na trilha e no barro
	float plano = smoothstep(0.93, 0.985, n.y);
	float nivel = mix(0.70, 0.52, umidade * 0.5 + tempestade * 0.5);
	float po = (1.0 - min(junta * 3.0, 1.0)) * smoothstep(nivel, nivel + 0.05, texture(mascara, q * 0.085 + 0.37).r * 0.75 + (1.0 - dot(t.rgb, vec3(0.6))) * 0.25) * plano * max(k.y, k.z * 0.3) * step(0.6, pm.y);
	vec2 pg = pingos(q, tempo_mar, 0.25 + tempestade * 0.75) * (0.10 + 0.25 * tempestade);
	c.rgb = mix(c.rgb, mix(c.rgb * 0.45, vec3(0.055, 0.075, 0.095), 0.65), po); rug = mix(rug, 0.17, po); nn = normalize(mix(nn, normalize(vec3(pg.x, 1.0, pg.y)), po));
	// neve rala: assenta na relva e nas pedras, some na trilha pisada e onde o mar alcança
	float qn = M.r * 0.42 + F.r * 0.33 + F.g * 0.25 - k.y * 0.10; qn += junta * 0.42; float cn = smoothstep(mix(0.72, 0.40, junta), mix(0.90, 0.65, junta), n.y) * smoothstep(1.9, 3.4, pm.y + M.g) * (1.0 - po * mix(1.0, 0.50, smoothstep(0.2, 0.6, neve)));
	vec3 nm3 = neve_mat(q); float nv = neve_mancha(qn + (nm3.z - 0.5) * 0.10) * cn; c.rgb *= mix(1.0, 0.66, smoothstep(0.78 - neve, 0.98 - neve, qn) * cn);
	c.rgb = mix(c.rgb, NEVE_COR * (0.55 + 0.92 * nm3.z) * (1.0 + 1.3 * neve_brilho(q, length(VERTEX))), nv); rug = mix(rug, 0.80, nv); nn = normalize(mix(nn, normalize(n + vec3(nm3.x, 0.0, -nm3.y) * 0.75), nv * 0.92));
	ALBEDO = c.rgb; ROUGHNESS = rug; SPECULAR = mix(0.22 + nv * 0.1, 0.55, max(po, molh * k.z)); NORMAL = normalize((VIEW_MATRIX * vec4(nn, 0.0)).xyz);
}
