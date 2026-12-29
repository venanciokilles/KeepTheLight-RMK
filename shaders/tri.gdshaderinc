// projeção triplanar em espaço de mundo
vec3 tri_pesos(vec3 n) { vec3 w = pow(abs(n), vec3(5.0)); return w / (w.x + w.y + w.z); }
vec4 tri_cor(sampler2D t, vec3 p, vec3 w) { return texture(t, p.zy) * w.x + texture(t, p.xz) * w.y + texture(t, p.xy) * w.z; }
vec3 tri_normal(sampler2D t, vec3 p, vec3 w, vec3 n, float f) {
	vec2 a = (texture(t, p.zy).xy * 2.0 - 1.0) * f; vec2 b = (texture(t, p.xz).xy * 2.0 - 1.0) * f; vec2 c = (texture(t, p.xy).xy * 2.0 - 1.0) * f;
	return normalize(n + vec3(0.0, -a.y, a.x) * w.x + vec3(b.x, 0.0, -b.y) * w.y + vec3(c.x, -c.y, 0.0) * w.z);
}
// anéis de pingos de chuva; devolve inclinação xz
vec2 pingos(vec2 p, float t, float q) {
	vec2 o = vec2(0.0);
	for (int k = 0; k < 2; k++) {
		vec2 g = p * (3.0 + float(k) * 1.7) + float(k) * 17.3; vec2 c = floor(g); vec2 f = fract(g) - 0.5;
		float h = fract(sin(dot(c, vec2(127.1, 311.7))) * 43758.5); vec2 j = (vec2(h, fract(h * 57.3)) - 0.5) * 0.5;
		float a = fract(t * (0.9 + h * 0.6) + h * 9.0); vec2 d = f - j; float r = length(d);
		float an = sin((r - a * 0.45) * 60.0) * smoothstep(0.07, 0.0, abs(r - a * 0.45)) * (1.0 - a) * step(h, q);
		o += d / max(r, 0.001) * an;
	}
	return o;
}
