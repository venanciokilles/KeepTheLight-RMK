shader_type canvas_item;
uniform sampler2D tela : hint_screen_texture, filter_linear;
uniform float forca = 0.35; // sobe quando a criatura chega perto
uniform float grao = 0.055;
uniform float familia = 0.0; // 1985: fita de família, cores quentes que vazam
uniform vec4 preto : source_color = vec4(0.0);
float h(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
void fragment() {
	vec2 u = SCREEN_UV; float t = floor(TIME * 24.0); float lin = floor(u.y * 480.0);
	float tre = (h(vec2(lin, t)) - 0.5) * 0.0011 * forca; float ras = smoothstep(0.9985, 1.0, sin(u.y * 3.0 + TIME * 0.35)) * forca; u.x += tre + ras * (h(vec2(lin * 0.5, t)) - 0.5) * 0.007;
	u.x += smoothstep(0.975, 1.0, u.y) * (h(vec2(lin, t)) - 0.5) * 0.05 * forca;
	float ca = 0.0011 * forca + 0.0009 * length(u - 0.5); vec3 c = vec3(texture(tela, u + vec2(ca, 0.0)).r, texture(tela, u).g, texture(tela, u - vec2(ca, 0.0)).b);
	vec3 s = vec3(0.0); for (int i = -3; i <= 3; i++) s += texture(tela, u + vec2(float(i) * 0.0021 * (0.4 + forca), 0.0)).rgb; s /= 7.0; // cor borrada, luz nítida
	float y = dot(c, vec3(0.299, 0.587, 0.114)); float ys = dot(s, vec3(0.299, 0.587, 0.114)); vec3 cr = mix(c - y, s - ys, 0.75) * 0.86; c = y + cr;
	c += max(s - 0.62, 0.0) * 0.18; c = c * 0.965 + vec3(0.012, 0.012, 0.015); c.r += 0.012 * y; c.b -= 0.012 * y; // preto levantado, tom quente nas luzes
	// cor da ilha: sombra petróleo, meio-tom apagado, luz de lampião; o clarão do raio continua branco
	float lz = dot(c, vec3(0.299, 0.587, 0.114)); vec3 tom = mix(vec3(0.66, 0.98, 1.12), vec3(1.17, 1.00, 0.70), smoothstep(0.05, 0.50, lz + (c.r - c.b) * 0.9)); tom = mix(tom, vec3(1.0), smoothstep(0.70, 0.95, lz));
	c *= mix(vec3(1.0), tom, 0.55 - 0.45 * familia); c = mix(c, c * c * (3.0 - 2.0 * c), 0.35);
	float g = h(SCREEN_UV * vec2(911.0, 733.0) + t * 0.37) - 0.5; c += g * grao * (1.0 - y * 0.6) * (0.6 + forca); c *= 1.0 - 0.035 * (0.5 + 0.5 * sin(SCREEN_UV.y * 1500.0)) * (0.5 + forca);
	if (familia > 0.0) { vec3 q8 = c; float yy = dot(q8, vec3(0.299, 0.587, 0.114)); q8 = mix(vec3(yy), q8, 1.02) * vec3(1.06, 1.01, 0.93) + vec3(0.03, 0.02, 0.015); q8 += max(s - 0.45, 0.0) * 0.45; float faixa = smoothstep(0.02, 0.0, abs(fract(SCREEN_UV.y + TIME * 0.07) - 0.5)); q8 += faixa * (h(vec2(lin, t)) - 0.3) * 0.12; c = mix(c, q8, familia); }
	vec2 q = SCREEN_UV - 0.5; c *= 1.0 - dot(q, q) * 0.85; COLOR = vec4(mix(c, preto.rgb, preto.a), 1.0);
}
