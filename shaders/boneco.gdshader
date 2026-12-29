shader_type spatial;
// Gente de corpo inteiro numa pintura só: pele, cabelo e roupa no mesmo mapa.
// Cor (vértice): R pele, G mancha de uso, B coberto pela capa, A oclusão. A aspereza vem no alfa da textura.
uniform sampler2D cor_tex : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec3 matiz : source_color = vec3(1.0); // só a pele
uniform vec3 pano : source_color = vec3(1.0); // só a roupa e o cabelo
uniform float carne = 1.0; // quanto a luz entra na pele
uniform float relevo = 1.0;
uniform float sujo : hint_range(0.0, 1.0) = 0.0;
uniform vec3 sujo_cor : source_color = vec3(0.36, 0.31, 0.25);
uniform float molha = 1.0;
uniform float neve_topo = 0.0;
instance uniform float vestida = 0.0; // com a capa por cima, o suéter de baixo não aparece
global uniform float umidade;
#include "res://shaders/neve.gdshaderinc"
varying vec4 tom;
varying float pele;
void vertex() { tom = COLOR; }
void fragment() {
	if (vestida > 0.5 && tom.b > 0.97) discard;
	vec4 c = texture(cor_tex, UV); float p = smoothstep(0.25, 0.75, tom.r); float oc = tom.a; float r = c.a;
	vec3 a = c.rgb * mix(pano, matiz, p);
	float m = tom.g * sujo * (1.0 - p * 0.65); a = mix(a, a * sujo_cor * 1.5, m); r = mix(r, 0.95, m);
	a *= mix(mix(vec3(0.34, 0.36, 0.42), vec3(1.0), smoothstep(0.0, 0.90, oc)), mix(vec3(0.80, 0.58, 0.54), vec3(1.0), smoothstep(0.0, 0.75, oc)), p);
	float w = umidade * molha; a *= mix(1.0, mix(0.74, 0.95, p), w); r = mix(r, mix(r * 0.62 + 0.05, r * 0.74, p), w);
	vec3 n = texture(normal_tex, UV).rgb;
	if (neve_topo > 0.0) { float cima = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz).y; float nv = smoothstep(0.42, 0.80, cima + (1.0 - oc) * 0.20 + (tom.g - 0.5) * 0.45) * neve_topo; a = mix(a, NEVE_COR, nv); r = mix(r, 0.85, nv); n.xy = mix(n.xy, vec2(0.5), nv * 0.8); p *= 1.0 - nv; }
	pele = p; ALBEDO = a; ROUGHNESS = clamp(r, 0.18, 1.0); SPECULAR = 0.42; AO = oc; AO_LIGHT_AFFECT = 0.45; NORMAL_MAP = n; NORMAL_MAP_DEPTH = relevo;
}
void light() {
	float n = dot(NORMAL, LIGHT); float nl = clamp(n, 0.0, 1.0);
	vec3 w = vec3(0.34, 0.14, 0.09) * carne; vec3 dp = clamp((vec3(n) + w) / ((1.0 + w) * (1.0 + w)), 0.0, 1.0);
	float b = nl * 3.0; float f = mix(nl, (floor(b) + smoothstep(0.25, 0.75, fract(b))) / 3.0, 0.55); // o pano cai em faixas, como o resto da ilha
	vec3 l = LIGHT_COLOR * ATTENUATION; float ml = max(l.r, max(l.g, l.b)) * 0.3183; l *= ml > 0.45 ? (0.45 + (ml - 0.45) / (1.0 + (ml - 0.45) * 1.5)) / ml : 1.0;
	DIFFUSE_LIGHT += l * mix(vec3(f), dp, pele) / PI;
	vec3 h = normalize(LIGHT + VIEW); float a = max(ROUGHNESS, 0.15); a *= a; float nh = clamp(dot(NORMAL, h), 0.0, 1.0); float q = nh * nh * (a * a - 1.0) + 1.0; float g = a * a / (PI * q * q) * 0.25 / max(mix(nl, 1.0, a), 0.15); g = 3.0 * g / (g + 3.0);
	SPECULAR_LIGHT += l * nl * g * 0.042;
}
