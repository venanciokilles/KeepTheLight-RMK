shader_type fog;
// neblina que entra do mar: densa na costa, em bancos que andam com o vento
global uniform float tempo_mar;
global uniform float tempestade;
uniform sampler2D mascara : filter_linear_mipmap, repeat_enable;
uniform sampler2D alturas : filter_linear, repeat_disable;
uniform float densidade = 0.045;
void fog() {
	vec3 p = WORLD_POSITION; vec2 v = vec2(tempo_mar * 0.0055, -tempo_mar * 0.0085) * (1.0 + tempestade);
	float a = textureLod(mascara, p.xz * 0.0105 + v, 2.0).r; float b = textureLod(mascara, p.xz * 0.037 + v * 2.3 + vec2(p.y * 0.012), 2.0).r;
	float h = textureLod(alturas, p.xz / 320.0 + 0.5, 0.0).r; float solo = max(p.y - max(h, 0.0), 0.0); float costa = smoothstep(7.0, 0.5, h);
	float banco = smoothstep(0.32, 0.78, a * 0.65 + b * 0.35);
	DENSITY = densidade * (0.22 + banco * 1.35 * exp(-solo * 0.16) + costa * 0.75 * exp(-max(p.y, 0.0) * 0.11)); ALBEDO = vec3(0.80, 0.86, 0.90);
}
