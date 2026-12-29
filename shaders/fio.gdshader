shader_type spatial;
render_mode cull_disabled;
// Tiras de fio. Cor (vértice): R tom de cada mecha, A oclusão. A normal vem da cabeça, não da tira.
uniform sampler2D fio_tex : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec3 raiz : source_color = vec3(0.1);
uniform vec3 ponta : source_color = vec3(0.2);
uniform float corte = 0.36;
uniform float brilho = 0.30;
uniform bool liso = false;
uniform float solto = 0.0; // cada fio pega a luz do seu jeito: some o brilho de capacete
global uniform float umidade;
varying vec4 tom; varying vec3 vn;
void vertex() { tom = COLOR; vn = (MODELVIEW_NORMAL_MATRIX * NORMAL); }
void fragment() {
	vec4 t = liso ? vec4(1.0) : texture(fio_tex, UV); float m = max(textureQueryLod(fio_tex, UV).x, 0.0);
	vec3 a = mix(raiz, ponta, clamp(tom.r * 0.75 + (1.0 - UV.y) * 0.0 + UV.y * 0.25, 0.0, 1.0)) * mix(0.45 + 0.9 * t.r, 0.80 + 0.45 * t.r, solto);
	ALBEDO = a * mix(1.0, 0.70, umidade * 0.6) * mix(mix(0.35, 0.7, solto), 1.0, tom.a); ALPHA = liso ? 1.0 : clamp(t.a * (1.0 + m * 0.28), 0.0, 1.0); ALPHA_SCISSOR_THRESHOLD = corte;
	NORMAL = normalize(normalize(vn) + (vec3(t.r - 0.5, 0.0, 0.0) * 1.5 + vec3(tom.r - 0.5, (tom.r - 0.5) * 0.5, 0.0) * 0.9) * solto); ROUGHNESS = mix(mix(0.62, 0.40, umidade), 0.66, solto); SPECULAR = brilho * (1.0 - 0.45 * solto) * mix(1.0, 0.4 + t.r, solto); AO = tom.a; AO_LIGHT_AFFECT = 0.5;
}
#define MACIO (solto * 0.6)
#include "luz.gdshaderinc"
