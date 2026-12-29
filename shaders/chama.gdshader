shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled, ambient_light_disabled;
// Chama no pavio: dança com o ar, encolhe com a rajada, azul no pé e âmbar na ponta.
global uniform float vento;
uniform float base = -0.1845;
uniform float alt = 0.0375;
uniform float forca = 4.0;
instance uniform float ligado = 1.0;
varying float h;
void vertex() {
	h = clamp((VERTEX.y - base) / alt, 0.0, 1.0); float t = TIME; float w = h * h * alt;
	float s = (1.0 + 0.10 * sin(t * 11.0) + 0.08 * sin(t * 23.7 + 1.3)) * ligado;
	VERTEX.y = base + (VERTEX.y - base) * s; VERTEX.xz *= mix(1.0, 0.86 + 0.14 * sin(t * 13.0 + h * 6.0), h) * smoothstep(0.0, 0.3, ligado);
	VERTEX.x += w * (0.20 * sin(t * 7.1 + h * 3.0) + 0.12 * sin(t * 17.3)); VERTEX.z += w * (0.16 * sin(t * 8.7 + 2.0 + h * 3.0) + 0.10 * sin(t * 19.1));
}
void fragment() {
	float b = clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	vec3 c = mix(vec3(1.0, 0.30, 0.05), vec3(1.0, 0.74, 0.34), smoothstep(0.15, 0.85, b * (1.15 - h * 0.6)));
	c = mix(c, vec3(0.10, 0.16, 0.55) * 0.35, smoothstep(0.20, 0.02, h)); if (ligado < 0.03) discard;
	ALBEDO = c * forca * mix(0.55, 1.0, b);
}
