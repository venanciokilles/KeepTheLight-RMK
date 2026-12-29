shader_type sky;
global uniform float tempo_mar;
global uniform float tempestade;
uniform sampler2D mascara : filter_linear_mipmap, repeat_enable;
uniform float clarao = 0.0;
uniform vec3 clarao_dir = vec3(0.4, 0.3, 0.8);
uniform vec3 lua_dir = vec3(-0.45, 0.42, -0.6);
uniform float dia = 0.0; // 0 noite, 1 o céu de baixo
uniform vec3 dia_alto = vec3(0.16, 0.36, 0.70);
uniform vec3 dia_baixo = vec3(0.62, 0.74, 0.82);
uniform vec3 dia_nuvem = vec3(0.95, 0.92, 0.86);
uniform vec3 sol_dir = vec3(0.5, 0.7, 0.4);
uniform vec3 sol_cor = vec3(1.0, 0.8, 0.5);
uniform float cheio = 0.35;
void sky() {
	vec3 d = EYEDIR; float y = max(d.y, 0.0); vec2 u = d.xz / (y + 0.16);
	vec2 v = vec2(tempo_mar * 0.004, -tempo_mar * 0.007) * (1.0 + tempestade * 2.0);
	float a = texture(mascara, u * 0.07 + v).r; float b = texture(mascara, u * 0.17 + v * 1.7 + a * 0.05).r; float n = a * 0.62 + b * 0.38; float nu = smoothstep(0.62 - 0.45 * tempestade - 0.12, 0.80, n + 0.12);
	vec3 noite = mix(vec3(0.030, 0.042, 0.058), vec3(0.010, 0.016, 0.027), smoothstep(0.0, 0.6, y));
	float l = max(dot(d, normalize(lua_dir)), 0.0); vec3 lua = vec3(0.50, 0.58, 0.66) * (pow(l, 9.0) * 0.10 + pow(l, 70.0) * 0.28) * (1.0 - tempestade * 0.75);
	lua += vec3(0.85, 0.88, 0.86) * smoothstep(0.99982, 0.99990, l) * (1.0 - nu * 0.9) * 0.7 * (1.0 - tempestade);
	vec3 nuv = mix(vec3(0.018, 0.025, 0.034), vec3(0.060, 0.074, 0.088), smoothstep(0.35, 0.95, n)); vec3 c = mix(noite, nuv, nu * 0.9) + lua * mix(1.0, 0.45, nu) * (0.6 + n * 0.8);
	float r = pow(max(dot(d, normalize(clarao_dir)), 0.0), 4.0); c += vec3(0.62, 0.70, 0.88) * clarao * (0.10 + r * 0.9) * (0.35 + n * 1.2);
	COLOR = mix(c, vec3(0.030, 0.038, 0.046) * (1.0 + clarao * 5.0), smoothstep(0.10, 0.0, d.y));
	if (dia > 0.0) {
		vec3 k = mix(dia_baixo, dia_alto, pow(y, 0.55)); float nv = smoothstep(0.80 - cheio * 0.55, 1.02 - cheio * 0.40, n); k = mix(k, dia_nuvem * (0.75 + 0.35 * b), nv * 0.85 * smoothstep(0.0, 0.10, y));
		float so = max(dot(d, normalize(sol_dir)), 0.0); k += sol_cor * (pow(so, 6.0) * 0.22 + pow(so, 90.0) * 0.55 + smoothstep(0.9993, 0.9997, so) * 6.0 * (1.0 - nv)); COLOR = mix(COLOR, k, dia);
	}
}
