shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
// cone do farol: poeira de água, sal e chuva dentro da luz. UV.y = 0 na lente
global uniform float tempo_mar;
global uniform float tempestade;
uniform vec3 cor : source_color = vec3(1.0, 0.72, 0.36);
uniform float forca = 0.3;
uniform sampler2D mascara : filter_linear_mipmap, repeat_enable;
uniform sampler2D profundidade : hint_depth_texture, filter_linear;
varying vec3 pm;
void vertex() { pm = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	float gume = pow(abs(dot(normalize(NORMAL), VIEW)), 3.2); float a = pow(1.0 - UV.y, 1.6) * smoothstep(0.0, 0.012, UV.y);
	float n = texture(mascara, pm.xz * 0.018 + vec2(tempo_mar * 0.03, pm.y * 0.02)).r * 0.6 + texture(mascara, vec2(pm.x + pm.z, pm.y * 1.7) * 0.045 - vec2(0.0, tempo_mar * 0.05)).g * 0.5;
	float z = texture(profundidade, SCREEN_UV).r; vec4 v = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, z, 1.0); float s = smoothstep(0.0, 22.0, -v.z / v.w + VERTEX.z);
	ALBEDO = cor * gume * a * mix(0.55, 1.25, n) * forca * 1.35 * s * smoothstep(0.5, 9.0, -VERTEX.z) * mix(1.0, exp(-max(-VERTEX.z - 30.0, 0.0) * 0.011), 0.8);
}
