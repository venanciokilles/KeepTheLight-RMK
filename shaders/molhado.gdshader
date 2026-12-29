shader_type spatial;
render_mode cull_disabled; // o fundo da boca aparece por dentro
// Olho, dente e carne molhada da boca. Cor (vértice): G gengiva, A oclusão
uniform sampler2D cor_tex : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform bool com_tex = false;
uniform vec3 cor : source_color = vec3(0.8);
uniform vec3 cor2 : source_color = vec3(0.4, 0.15, 0.14);
uniform float rug = 0.2;
uniform float vida : hint_range(0.0, 1.0) = 0.0; // olho de gente viva: a pálpebra não o deixa no breu
varying vec4 tom;
void vertex() { tom = COLOR; }
void fragment() {
	vec3 a = com_tex ? texture(cor_tex, UV).rgb : mix(cor, cor2, tom.g); float oc = max(tom.a, vida); ALBEDO = a * mix(vec3(0.22, 0.15, 0.14), vec3(1.0), smoothstep(0.05, 0.85, oc)); ROUGHNESS = rug; SPECULAR = 0.6; AO = oc; AO_LIGHT_AFFECT = 0.6;
}
#include "luz.gdshaderinc"
