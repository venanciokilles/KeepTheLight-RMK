shader_type spatial;
// Pele pintada no mapa do rosto. A luz entra um pouco na carne: a sombra vira para o vermelho em vez de cortar.
// Cor (vértice): R corado, G unha ou fundo da orelha, A oclusão
uniform sampler2D cor_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 matiz : source_color = vec3(1.0);
uniform vec3 corado : source_color = vec3(1.0, 0.72, 0.69);
uniform float relevo = 1.0;
uniform float carne = 1.0;
uniform bool mao = false;
global uniform float umidade;
varying vec4 tom;
void vertex() { tom = COLOR; }
void fragment() {
	vec4 c = texture(cor_tex, UV); vec3 a = c.rgb * matiz; a *= mix(vec3(1.0), corado, tom.r); float r = c.a;
	if (mao) { a = mix(a, a * vec3(1.10, 1.02, 1.0) + 0.05, tom.g); r = mix(r, 0.32, tom.g); }
	else a *= mix(1.0, 0.30, tom.g); // concha da orelha
	float oc = tom.a; a *= mix(vec3(0.80, 0.58, 0.54), vec3(1.0), smoothstep(0.0, 0.75, oc));
	ALBEDO = a; ROUGHNESS = clamp(r * mix(1.0, 0.72, umidade), 0.18, 1.0); SPECULAR = 0.42; AO = oc; AO_LIGHT_AFFECT = 0.45;
	NORMAL_MAP = texture(normal_tex, UV).rgb; NORMAL_MAP_DEPTH = relevo;
}
void light() {
	float n = dot(NORMAL, LIGHT); vec3 w = vec3(0.34, 0.14, 0.09) * carne; vec3 d = clamp((vec3(n) + w) / ((1.0 + w) * (1.0 + w)), 0.0, 1.0); float nl = clamp(n, 0.0, 1.0);
	vec3 l = LIGHT_COLOR * ATTENUATION; float ml = max(l.r, max(l.g, l.b)) * 0.3183; l *= ml > 0.45 ? (0.45 + (ml - 0.45) / (1.0 + (ml - 0.45) * 1.5)) / ml : 1.0;
	DIFFUSE_LIGHT += l * d / PI;
	vec3 h = normalize(LIGHT + VIEW); float a = max(ROUGHNESS, 0.15); a *= a; float nh = clamp(dot(NORMAL, h), 0.0, 1.0); float q = nh * nh * (a * a - 1.0) + 1.0; float g = a * a / (PI * q * q) * 0.25 / max(mix(nl, 1.0, a), 0.15); g = 3.0 * g / (g + 3.0);
	SPECULAR_LIGHT += l * nl * g * 0.045;
}
