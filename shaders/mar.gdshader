shader_type spatial;
render_mode specular_schlick_ggx, depth_draw_always;
#include "res://shaders/ondas.gdshaderinc"
#include "res://shaders/tri.gdshaderinc"
global uniform float tempo_mar;
global uniform float mar_forca;
global uniform float tempestade;
uniform sampler2D alturas : filter_linear, repeat_disable;
uniform sampler2D mascara : filter_linear_mipmap_anisotropic, repeat_enable;
uniform mat4 barco_inv; // dentro do casco não tem mar
uniform vec4 pas[2]; // as pás dos remos: xz no mundo, força da espuma, idade do redemoinho
uniform sampler2D profundidade : hint_depth_texture, filter_nearest;
varying vec3 pm; varying float crista; varying float fundo; varying float quebra;
float leito(vec2 p) { vec2 u = p / 320.0 + 0.5; float h = texture(alturas, u).r; vec2 b = abs(p) / 160.0; return mix(h, -15.0, smoothstep(0.9, 1.0, max(b.x, b.y))); }
// a mesma trama, embaralhada por manchas: de perto ela repetiria em xadrez
float trama(vec2 u) {
	float k = texture(mascara, u * 0.031 + 0.17).r * 9.0; float i = floor(k); vec2 a = fract(sin(vec2(i * 12.99, i * 78.23)) * 437.58); vec2 b = fract(sin(vec2((i + 1.0) * 12.99, (i + 1.0) * 78.23)) * 437.58); vec2 dx = dFdx(u); vec2 dy = dFdy(u);
	float g = textureGrad(mascara, u + a, dx, dy).g; float h = textureGrad(mascara, u + b, dx, dy).g; return mix(g, h, smoothstep(0.25, 0.75, k - i + 0.25 * (g - h)));
}
void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; vec2 p0 = w.xz; fundo = -leito(p0);
	float at = mix(0.10, 1.0, smoothstep(2.5, 14.0, fundo)) * mar_forca; vec3 d = vec3(0.0); float jac = 1.0; float malha = 1.0 + max(max(abs(p0.x), abs(p0.y)) - 150.0, 0.0) * 0.06;
	for (int i = 0; i < N_ONDAS; i++) {
		float k = 6.28318 / ONDAS[i].z; float f = k * dot(ONDAS[i].xy, p0) - sqrt(9.8 * k) * tempo_mar; float a = ONDAS[i].w * at * smoothstep(0.55, 0.22, malha / ONDAS[i].z); float q = 0.72;
		d += vec3(-ONDAS[i].x * a * q * sin(f), a * cos(f), -ONDAS[i].y * a * q * sin(f)); jac -= k * a * q * cos(f);
	}
	// arrebentação: a onda sente o fundo, empina e corre para a terra
	float ras = smoothstep(5.5, 0.6, fundo) * smoothstep(-1.2, 0.3, fundo); float fa = fundo * 1.25 + tempo_mar * 0.95 + texture(mascara, p0 * 0.012).r * 5.0;
	float fr = fract(fa / 6.28318); quebra = smoothstep(0.50, 0.84, fr) * smoothstep(1.0, 0.84, fr) * ras * (0.55 + 0.75 * texture(mascara, p0 * 0.031 + 0.3).r);
	vec2 rampa = vec2(leito(p0 + vec2(1.6, 0.0)) - leito(p0 - vec2(1.6, 0.0)), leito(p0 + vec2(0.0, 1.6)) - leito(p0 - vec2(0.0, 1.6))) / 3.2; quebra *= smoothstep(1.0, 0.40, length(rampa)); // em paredão a onda não empina: bate
	d.y += quebra * (0.16 + 0.42 * mar_forca) - ras * 0.10; // sobe devagar atrás e cai de uma vez na frente
	w += d; crista = 1.0 - jac; pm = w; VERTEX = (inverse(MODEL_MATRIX) * vec4(w, 1.0)).xyz;
}
vec2 incl(vec2 p, float t, float e) { return vec2(texture(mascara, p + vec2(e, 0.0)).r - texture(mascara, p - vec2(e, 0.0)).r, texture(mascara, p + vec2(0.0, e)).r - texture(mascara, p - vec2(0.0, e)).r); }
void fragment() {
	vec3 cb = (barco_inv * vec4(pm, 1.0)).xyz; float bt = cb.x / 3.7 + 0.5; float b2 = 2.0 * bt - 1.0; // a mesma conta do casco em arte/blender/objetos.py
	if (abs(b2) < 1.0 && cb.y > -0.04 && cb.y < 1.0) { float bb = bt > 0.5 ? (1.0 - pow(b2, 2.6)) * 0.68 : 0.42 + 0.26 * (1.0 - b2 * b2); float bc = 1.0 - pow(clamp((cb.y + 0.03 - 0.12 * b2 * b2 * b2 * b2) / (0.62 + 0.22 * b2 * b2), 0.0, 1.0), 1.11); if (abs(cb.z) < bb * pow(max(1.0 - bc * bc, 0.0), 0.375) - 0.008) discard; }
	float t = tempo_mar; vec2 p = pm.xz; float at = mix(0.10, 1.0, smoothstep(2.5, 14.0, fundo)) * mar_forca; vec2 s = vec2(0.0);
	for (int i = 0; i < N_ONDAS; i++) { float k = 6.28318 / ONDAS[i].z; float f = k * dot(ONDAS[i].xy, p) - sqrt(9.8 * k) * t; s -= ONDAS[i].xy * k * ONDAS[i].w * at * sin(f) * smoothstep(ONDAS[i].z * 14.0, ONDAS[i].z * 5.0, length(VERTEX)); }
	float dist = length(VERTEX); float perto = smoothstep(70.0, 8.0, dist);
	vec2 m = incl(p * 0.045 + vec2(t * 0.016, -t * 0.024), t, 0.004) * 3.2 + incl(p * 0.13 - vec2(t * 0.03, t * 0.021), t, 0.005) * 1.9 * perto; m += pingos(p, t, 0.2 + tempestade) * 0.07 * perto * (0.3 + tempestade);
	for (int i = 0; i < 2; i++) { vec2 vp = p - pas[i].xy; float dp = length(vp) + 1e-3; s += vp / dp * sin(dp * 17.0 - t * 8.0) * exp(-dp * 1.5) * pas[i].z * 0.30; } // o anel que cada remada abre
	vec3 n = normalize(vec3(-s.x + m.x * 0.55, 1.0, -s.y + m.y * 0.55));
	// espuma: cristas que quebram, rastros e arrebentação
	float r1 = texture(mascara, p * 0.055 + vec2(t * 0.012, -t * 0.02)).g; float r2 = trama(p.yx * 0.21 - vec2(t * 0.021, 0.0)); vec2 pg = mat2(vec2(0.82, 0.57), vec2(-0.57, 0.82)) * p; float longe = smoothstep(30.0, 95.0, -VERTEX.z); r2 = mix(r2, texture(mascara, pg * 0.037 - vec2(t * 0.009, 0.0)).g, longe); float rn = r1 * 0.6 + r2 * 0.4; // ao longe a trama miúda repetiria em xadrez
	float es = smoothstep(0.52, 0.98, crista * 1.15 + rn * 0.62 - 0.12) * smoothstep(0.3, 0.9, mar_forca);
	es += smoothstep(0.60, 0.80, r1) * smoothstep(0.45, 0.7, r2) * 0.24 * mar_forca;
	float prof = texture(profundidade, SCREEN_UV).r; vec4 v = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, prof, 1.0); float esp = max(-v.z / v.w + VERTEX.z, 0.0); float funda = max(pm.y - (INV_VIEW_MATRIX * vec4(v.xyz / v.w, 1.0)).y, 0.0); // espessura na vista e na vertical
	float pul = 0.5 + 0.5 * sin(t * 0.95 + fundo * 1.25 + texture(mascara, p * 0.012).r * 5.0);
	float fino = trama(p * 0.61 + vec2(t * 0.03, t * 0.05)) * 0.60 + trama(pg * 1.43 - vec2(t * 0.06, 0.0)) * 0.40; fino = mix(fino, texture(mascara, pg.yx * 0.021 + 0.4).g, longe); float renda = smoothstep(0.47, 0.66, r2 * 0.55 + fino * 0.45);
	es += smoothstep(0.62, 0.95, quebra) * smoothstep(0.30, 0.52, fino) * 0.95; es += smoothstep(0.12, 0.75, quebra) * renda * 0.65; // lábio da onda e renda que escorre dele
	float raso = smoothstep(2.6, 0.2, fundo) * smoothstep(-1.0, 0.0, fundo); es += raso * renda * (0.25 + 0.35 * pul); es += smoothstep(0.30 + pul * 0.35, 0.03, funda) * smoothstep(0.36, 0.60, r2 * 0.5 + fino * 0.5) * 0.8; // sobra na areia
	for (int i = 0; i < 2; i++) { if (pas[i].z < 0.01) continue; float dp = length(p - pas[i].xy); float ra = 0.20 + pas[i].w * 0.34; es += pas[i].z * (smoothstep(ra * 1.25, ra * 0.55, dp) * smoothstep(0.34, 0.60, fino * 0.6 + r2 * 0.4) * 0.9 + smoothstep(0.10, 0.0, abs(dp - ra)) * 0.35); }
	es = clamp(es, 0.0, 1.0);
	vec3 V = normalize((INV_VIEW_MATRIX * vec4(VIEW, 0.0)).xyz); float gume = pow(clamp(1.0 - dot(n, V), 0.0, 1.0), 3.0);
	vec3 cor = mix(vec3(0.004, 0.011, 0.014), vec3(0.016, 0.040, 0.042), clamp(crista * 0.7 + pm.y * 0.12 + 0.2, 0.0, 1.0)); cor = mix(cor, vec3(0.050, 0.055, 0.042), smoothstep(4.0, 0.0, fundo) * 0.7);
	ALBEDO = mix(cor, vec3(0.40, 0.44, 0.45) * (0.55 + 0.75 * fino), es * 0.85); ROUGHNESS = mix(mix(0.15, 0.26, smoothstep(15.0, 160.0, dist)), 0.85, es); SPECULAR = 0.55; METALLIC = 0.0;
	EMISSION = vec3(0.010, 0.016, 0.019) * gume;
	ALPHA = clamp(smoothstep(0.0, 0.85, esp) + es * smoothstep(0.0, 0.32, esp), 0.0, 1.0) * smoothstep(620.0, 110.0, dist) * smoothstep(0.004, 0.060, max(CAMERA_POSITION_WORLD.y, 1.0) / dist); // perto do horizonte o mar vira neblina, sem linha dura
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
}
