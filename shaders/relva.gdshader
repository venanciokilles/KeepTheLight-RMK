shader_type spatial;
render_mode cull_disabled, diffuse_burley;
global uniform float vento;
global uniform float tempo_mar;
global uniform float umidade;
uniform vec3 cor_base : source_color = vec3(0.10, 0.10, 0.05);
uniform vec3 cor_ponta : source_color = vec3(0.36, 0.34, 0.19);
uniform sampler2D mascara : filter_linear_mipmap, repeat_enable;
uniform float dobra = 0.35;
uniform float raiz = 1.0; // 1: a base da folha tem UV.y = 1
varying float var;
#include "res://shaders/neve.gdshaderinc"
void vertex() {
	vec3 o = MODEL_MATRIX[3].xyz; vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	var = fract(sin(dot(o.xz, vec2(12.9, 78.2))) * 43758.5);
	float raj = texture(mascara, w.xz * 0.013 - vec2(tempo_mar * 0.085, tempo_mar * 0.03)).r;
	float t = tempo_mar * (2.2 + var) + w.x * 0.9; float f = VERTEX.y * VERTEX.y / 0.18 * dobra * vento;
	vec3 d = vec3(0.10 + raj * 0.26 + sin(t) * 0.05 + sin(t * 2.7) * 0.02, 0.0, 0.03 + raj * 0.09 + cos(t * 0.8) * 0.03) * min(f, 2.2);
	w += d; w.y -= dot(d, d) * 0.9; VERTEX = (inverse(MODEL_MATRIX) * vec4(w, 1.0)).xyz;
	NORMAL = normalize(mix(NORMAL, vec3(0.0, 1.0, 0.0), 0.65));
}
void fragment() {
	float h = mix(UV.y, 1.0 - UV.y, raiz); vec3 c = mix(cor_base, cor_ponta, h * h) * mix(0.65, 1.3, var) * mix(0.62, 1.30, texture(mascara, vec2(UV.x * 0.22 + var * 3.0, UV.y * 0.06)).g); // nervura
	c = mix(c * mix(1.0, 0.68, umidade), NEVE_COR * 0.62, max(smoothstep(0.55 * neve + 0.15, 0.0, h), smoothstep(0.80, 1.0, h) * 0.45) * smoothstep(0.95 - neve, 1.20 - neve, var * 0.6 + 0.4)); // a neve junta no pé da moita; a ponta seca fica de fora, só com geada
	ALBEDO = c; ROUGHNESS = mix(0.85, 0.60, umidade * h); SPECULAR = 0.18; BACKLIGHT = c * 0.3; AO = mix(0.35, 1.0, h); NORMAL = FRONT_FACING ? NORMAL : NORMAL;
}
