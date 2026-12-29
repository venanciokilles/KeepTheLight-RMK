shader_type spatial;
// Madeira, reboco, metal e tecido de Carrow Rock: tinta que descasca, sal subindo da base, limo, escorridos e água.
// Cor de vértice: R tom da peça, G quina gasta, B exposto à chuva, A oclusão.
global uniform float umidade;
uniform sampler2D cor_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D mascara : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 matiz : source_color = vec3(1.0);
uniform float escala = 0.7;
uniform float relevo = 1.0;
uniform float ganho = 1.0; // textura escura demais para um pano claro
uniform vec3 tinta : source_color = vec3(0.8);
uniform float tinta_qtd : hint_range(0.0, 1.0) = 0.0;
uniform float tinta_rug = 0.55;
uniform float metalico = 0.0;
uniform float rug_mult = 1.0;
uniform float sal = 0.0;
uniform float limo = 0.0;
uniform float escorrido = 0.0;
uniform vec3 escorrido_cor : source_color = vec3(0.10, 0.08, 0.06);
uniform float absorve = 0.42;
uniform float variacao = 1.0;
uniform float molha = 1.0;
uniform float vinco_neve = 0.0;
uniform float neve_mult = 1.0; // pano liso: a neve escorrega
uniform float trama = 0.0; // contraste do fio, no que fica colado na câmera
uniform float neve_topo = 0.0; // peça carregada na mão: neve no que está virado para cima agora
uniform float pelo = 0.0; // lã: a beirada pega luz e fica fofa
uniform float especular = 0.45;
uniform float novo = 0.0; // 1985: pano novo, sem mancha nem gasto
uniform float local = 0.0; // > 0: manchas presas à peça (o que se carrega na mão), nesta escala
#include "res://shaders/luz.gdshaderinc"
#include "res://shaders/neve.gdshaderinc"
varying vec3 pl;
varying vec3 pm;
varying vec3 nm;

void vertex() {
	pl = VERTEX;
	pm = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	nm = normalize(MODEL_NORMAL_MATRIX * NORMAL); if (local > 0.0) { pm = VERTEX * local; nm = NORMAL; }
}
float casca(vec2 uv, float grande) {
	return texture(mascara, uv * 0.9).g * 0.62 + grande * 0.38;
}
void fragment() {
	float tom = COLOR.r; float quina = COLOR.g; float chuva = COLOR.b; float oc = COLOR.a; if (novo > 0.0) { tom = 0.5; quina = 0.0; chuva = 0.0; oc = mix(oc, 1.0, 0.45); }
	vec2 uv = UV * escala + vec2(tom * 7.3, tom * 3.1);
	vec4 b = texture(cor_tex, uv);
	if (novo > 0.0) b.rgb *= 0.42 / max(textureLod(cor_tex, uv, 5.0).rgb, vec3(0.05)); // só o fio, sem as nuvens de sujeira
	vec3 n = texture(normal_tex, uv).rgb;
	vec2 um = vec2(pm.x + pm.z * 0.83, pm.y + pm.z * 0.27);
	vec3 G = texture(mascara, um * 0.13).rgb;
	vec3 D = texture(mascara, um * 0.61).rgb;
	float up = clamp(normalize(nm).y, 0.0, 1.0);

	vec3 alb = b.rgb * ganho * matiz * mix(1.0, mix(0.66, 1.24, tom), variacao);
	float rug = b.a * rug_mult;
	float met = metalico;
	alb *= 1.0 + quina * 0.35 * step(local, 0.0);

	// tinta: descola primeiro nas quinas, na base úmida e onde a chuva bate
	if (tinta_qtd > 0.001) {
		float base_umida = smoothstep(1.1, 0.0, pl.y) * 0.14;
		float gasto = quina * 0.24 * D.g * 1.6 + base_umida + chuva * 0.05;
		float corte = 1.0 - tinta_qtd;
		float p = casca(uv, local > 0.0 ? 0.55 + (G.r - 0.5) * 0.3 : G.r) - gasto;
		float t = smoothstep(corte - 0.025, corte + 0.025, p);
		float e = 0.0022;
		float px = smoothstep(corte - 0.05, corte + 0.05, casca(uv + vec2(e, 0.0), local > 0.0 ? 0.55 + (G.r - 0.5) * 0.3 : G.r) - gasto) - smoothstep(corte - 0.05, corte + 0.05, p);
		float py = smoothstep(corte - 0.05, corte + 0.05, casca(uv + vec2(0.0, e), local > 0.0 ? 0.55 + (G.r - 0.5) * 0.3 : G.r) - gasto) - smoothstep(corte - 0.05, corte + 0.05, p);
		vec3 ct = tinta * mix(0.74, 1.08, D.r) * mix(1.0, mix(0.86, 1.1, tom), variacao) * (0.8 + 0.35 * dot(b.rgb, vec3(0.4)));
		// borda levantada da casca
		float borda = t * (1.0 - smoothstep(corte + 0.02, corte + 0.075, p));
		ct = mix(ct, ct * 1.12, borda);
		alb = mix(alb * mix(1.0, 0.72, smoothstep(corte - 0.07, corte - 0.02, p) * (1.0 - t)), ct, t);
		rug = mix(rug, tinta_rug, t);
		met *= 1.0 - t;
		n.xy = mix(n.xy, mix(vec2(0.5), n.xy, 0.65), t) + vec2(-px, py) * 0.55;
	}
	// escorridos (ferrugem, fuligem, água suja)
	float es = smoothstep(0.52, 0.86, mix(texture(mascara, vec2(pm.x * 0.9, pm.y * 0.10)).b, texture(mascara, vec2(pm.z * 0.9 + 0.37, pm.y * 0.10)).b, smoothstep(0.35, 0.65, abs(nm.x) / (abs(nm.x) + abs(nm.z) + 0.001)))) * escorrido * (1.0 - up);
	alb = mix(alb, escorrido_cor, es * 0.75);
	// sal que sobe da base por capilaridade e cristaliza
	float s = sal * smoothstep(1.55, 0.15, pl.y + (G.r - 0.5) * 1.6) * smoothstep(0.35, 0.72, D.r * 0.6 + D.g * 0.5);
	alb = mix(alb, vec3(0.62, 0.63, 0.61), s * 0.6); rug = mix(rug, 0.95, s);
	// limo onde a água fica
	float l = limo * smoothstep(0.50, 0.80, G.g * 0.55 + D.r * 0.3 + up * 0.22 + smoothstep(1.4, 0.0, pl.y) * 0.22 + (1.0 - oc) * 0.18);
	alb = mix(alb, vec3(0.030, 0.042, 0.018) * (0.6 + D.g), l * 0.85); rug = mix(rug, 0.8, l);
	// água
	float w = umidade * mix(0.30, 1.0, chuva) * molha;
	alb *= mix(1.0, 1.0 - absorve, w * (1.0 - s * 0.7));
	float poca = up * w * chuva * smoothstep(0.50, 0.62, G.r * 0.6 + (1.0 - D.g) * 0.4);
	rug = mix(rug, rug * 0.42 + 0.05, w * 0.8 * (1.0 - s));
	rug = mix(rug, 0.05, poca);
	n.xy = mix(n.xy, vec2(0.5), poca * 0.85);

	// neve no que olha para o céu; no canto junta mais, na borda derrete e molha
	float nv = 0.0; vec3 nm3 = neve_mat(pm.xz);
	if (local == 0.0) { vec3 g1 = texture(mascara, pm.xz * 0.11).rgb; vec3 g2 = texture(mascara, pm.xz * 0.47 + 0.3).rgb; float q = g2.r * 0.42 + g1.r * 0.38 + g2.g * 0.20 + (1.0 - oc) * 0.18; float ceu = smoothstep(0.40, 0.75, up) * smoothstep(0.45, 0.85, chuva); nv = neve_mancha(q) * ceu * neve_mult; alb *= mix(1.0, 0.72, smoothstep(0.80 - neve, 1.0 - neve, q) * ceu); }
	if (neve_topo > 0.0) { float cima = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz).y; nv = smoothstep(0.50, 0.85, cima + (1.0 - oc) * 0.25) * smoothstep(1.02 - neve * 0.5, 1.20 - neve * 0.5, D.r * 0.55 + G.r * 0.25 + (1.0 - oc) * 0.45 + 0.12) * neve_topo; }
	if (local > 0.0 && novo == 0.0) { alb *= mix(0.62, 1.18, G.r * 0.6 + D.g * 0.4) * (1.0 + (dot(b.rgb, vec3(0.333)) - 0.5) * trama); } // uso e umidade em manchas
	if (vinco_neve > 0.0) { alb *= 1.0 - quina * 0.60; float vn = smoothstep(0.62, 0.92, quina * 0.55 + D.r * 0.55) * vinco_neve * smoothstep(0.15, 0.85, neve + 0.25); alb = mix(alb, NEVE_COR * 0.9, vn); rug = mix(rug, 0.85, vn); } // neve presa nas costuras
	alb = mix(alb, NEVE_COR * (0.55 + 0.92 * nm3.z) * (1.0 + 1.3 * neve_brilho(pm.xz, length(VERTEX))), nv); rug = mix(rug, 0.82, nv); met *= 1.0 - nv; n.xy = mix(n.xy, vec2(0.5) + nm3.xy * 0.30, nv * 0.9);

	ALBEDO = alb * mix(vec3(0.24, 0.27, 0.33), vec3(1.0), smoothstep(0.0, 0.95, oc)); // o canto fecha para o frio
	if (pelo > 0.0) ALBEDO = mix(ALBEDO, ALBEDO * 2.2 + vec3(0.02), pow(1.0 - clamp(dot(normalize(NORMAL), VIEW), 0.0, 1.0), 2.5) * pelo);
	ROUGHNESS = clamp(rug, 0.04, 1.0);
	METALLIC = met;
	SPECULAR = especular;
	NORMAL_MAP = n;
	NORMAL_MAP_DEPTH = relevo;
	AO = oc; AO_LIGHT_AFFECT = 0.45;
}
