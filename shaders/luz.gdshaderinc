// Luz da ilha: menos degradê e mais desenho. A luz cai em faixas macias, a sombra fecha de uma vez e o brilho é uma mancha só.
// `faixa` 0 = luz comum, 1 = toda em faixas.
const float FAIXA = 0.72;
void light() {
#ifdef MACIO
	float nl = clamp((dot(NORMAL, LIGHT) + MACIO) / (1.0 + MACIO), 0.0, 1.0); // cabelo: a luz dá a volta
#else
	float nl = clamp(dot(NORMAL, LIGHT), 0.0, 1.0);
#endif
	 float b = nl * 3.0; float d = (floor(b) + smoothstep(0.30, 0.70, fract(b))) / 3.0; d = mix(nl, d, FAIXA);
	vec3 l = LIGHT_COLOR * ATTENUATION; float ml = max(l.r, max(l.g, l.b)) * 0.3183; l *= ml > 0.45 ? (0.45 + (ml - 0.45) / (1.0 + (ml - 0.45) * 1.5)) / ml : 1.0; // o clarão de perto comprime em vez de estourar
	 DIFFUSE_LIGHT += l * d / PI;
	vec3 h = normalize(LIGHT + VIEW); float r = max(ROUGHNESS, 0.12); float a = r * r; float nh = clamp(dot(NORMAL, h), 0.0, 1.0); float q = nh * nh * (a * a - 1.0) + 1.0; float g = a * a / (PI * q * q) * 0.25 / max(mix(nl, 1.0, a) , 0.15);
	float teto = 6.0; g = teto * g / (g + teto); vec3 f0 = mix(vec3(0.04), ALBEDO, METALLIC); SPECULAR_LIGHT += l * nl * g * f0 * mix(1.0 - smoothstep(0.75, 0.95, ROUGHNESS), 1.0, METALLIC); // fosco é fosco de verdade
}
