shader_type spatial;
#include "res://shaders/tri.gdshaderinc"
#include "res://shaders/luz.gdshaderinc"
#include "res://shaders/neve.gdshaderinc"
global uniform float umidade;
uniform sampler2D cor_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_tex : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D mascara : filter_linear_mipmap_anisotropic, repeat_enable;
varying vec3 pm;
varying vec3 nm;
void vertex() { pm = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; nm = normalize(MODEL_NORMAL_MATRIX * NORMAL); }
void fragment() {
	vec3 n = normalize(nm); vec3 w = tri_pesos(n); vec3 p = pm * 0.42;
	vec4 c = tri_cor(cor_tex, p, w); vec4 g = tri_cor(cor_tex, pm * 0.093, w); vec3 m = texture(mascara, pm.xz * 0.11 + pm.y * 0.05).rgb;
	vec3 nn = tri_normal(normal_tex, p, w, n, 0.85);
	vec3 alb = c.rgb * mix(vec3(0.7), g.rgb * 3.2, 0.5) * 1.05; float rug = c.a;
	alb *= 1.0 + COLOR.g * 0.2;
	// líquen e sal no alto, faixa preta de algas e cracas na linha d'água
	float liq = smoothstep(0.56, 0.74, m.g * 0.7 + nn.y * 0.25) * smoothstep(2.0, 5.0, pm.y); alb = mix(alb, vec3(0.20, 0.21, 0.13) * (0.5 + c.r), liq * 0.55);
	float mare = smoothstep(1.7, 0.7, pm.y + (m.r - 0.5) * 1.1); alb = mix(alb, alb * vec3(0.24, 0.29, 0.20), mare);
	float crac = smoothstep(0.66, 0.74, texture(mascara, pm.xz * 1.9 + pm.y * 1.3).g) * smoothstep(0.2, 0.7, pm.y) * smoothstep(2.0, 1.2, pm.y); alb = mix(alb, vec3(0.34, 0.33, 0.29), crac * 0.6);
	float s = smoothstep(0.6, 0.8, m.r) * smoothstep(1.4, 2.4, pm.y) * smoothstep(5.5, 3.0, pm.y); alb = mix(alb, vec3(0.5), s * 0.3);
	float u = max(umidade, mare); alb *= mix(1.0, 0.6, u); rug = mix(rug, 0.24, u * 0.75); rug = mix(rug, 0.14, mare * 0.7);
	float nv = neve_mancha(m.r * 0.5 + m.g * 0.25 + c.r * 0.35) * smoothstep(0.50, 0.80, nn.y) * smoothstep(1.8, 3.2, pm.y + m.b); vec3 nm3 = neve_mat(pm.xz); alb = mix(alb, NEVE_COR * (0.55 + 0.92 * nm3.z), nv); nn = normalize(mix(nn, normalize(n + vec3(nm3.x, 0.0, -nm3.y) * 0.7), nv * 0.85)); rug = mix(rug, 0.82, nv);
	ALBEDO = alb * mix(vec3(0.28, 0.32, 0.38), vec3(1.0), COLOR.a); ROUGHNESS = rug; SPECULAR = 0.5; NORMAL = normalize((VIEW_MATRIX * vec4(nn, 0.0)).xyz); AO = COLOR.a;
}
