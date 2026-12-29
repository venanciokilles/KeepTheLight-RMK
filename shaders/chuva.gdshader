shader_type spatial;
render_mode cull_disabled, depth_draw_never, shadows_disabled, specular_disabled;
// gota/respingo/névoa: recebe luz de qualquer lado, por isso só aparece bem perto de lâmpadas
uniform float alfa = 0.25;
uniform float suave = 0.0;
uniform bool nevoa = false;
uniform bool gota = false;
uniform bool floco = false;
uniform vec3 arrasto = vec3(0.0); // o vento estica o floco nesta direção (mundo)
uniform float propria = 0.0; // claridade mínima, para o floco não sumir no escuro
uniform sampler2D mascara : filter_linear_mipmap, repeat_enable;
uniform sampler2D profundidade : hint_depth_texture, filter_nearest;
uniform mat4 abrigo[5]; // o lado de dentro das construções: ali não neva
uniform vec4 abrigo_tam[5]; // meia largura, altura, meia fundura, 1 = redondo
varying float semente;
void vertex() {
	semente = INSTANCE_CUSTOM.x; float dentro = 0.0;
	if (floco) for (int i = 0; i < 5; i++) { vec3 q = (abrigo[i] * vec4(MODEL_MATRIX[3].xyz, 1.0)).xyz; vec4 z = abrigo_tam[i]; if (q.y > -0.3 && q.y < z.y && (z.w > 0.5 ? length(q.xz) < z.x - q.y * 0.075 : abs(q.x) < z.x && abs(q.z) < z.z)) dentro = 1.0; }
	if (gota) {
		// gira a tira em volta da própria queda para encarar a câmera
		vec3 up = normalize(MODEL_MATRIX[1].xyz); vec3 olho = normalize(CAMERA_POSITION_WORLD - MODEL_MATRIX[3].xyz); vec3 lado = normalize(cross(up, olho));
		vec3 w = MODEL_MATRIX[3].xyz + lado * VERTEX.x + up * VERTEX.y; VERTEX = (inverse(MODEL_MATRIX) * vec4(w, 1.0)).xyz; MODELVIEW_MATRIX = VIEW_MATRIX * MODEL_MATRIX;
	} else {
		float a = semente * 6.28; mat2 r = mat2(vec2(cos(a), sin(a)), vec2(-sin(a), cos(a))); float s = length(MODEL_MATRIX[0].xyz);
		MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0] * s, INV_VIEW_MATRIX[1] * s, INV_VIEW_MATRIX[2] * s, MODEL_MATRIX[3]); VERTEX.xy = r * VERTEX.xy;
		if (floco) { vec2 a2 = (VIEW_MATRIX * vec4(arrasto, 0.0)).xy; float c2 = length(a2); if (c2 > 0.001) VERTEX.xy += a2 / c2 * dot(VERTEX.xy, a2 / c2) * c2; }
	}
	if (dentro > 0.5) VERTEX = vec3(0.0);
}
void fragment() {
	vec2 p = UV * 2.0 - 1.0; float a = alfa * COLOR.a;
	if (gota) a *= (1.0 - p.x * p.x) * (1.0 - p.y * p.y) * smoothstep(0.8, 5.0, -VERTEX.z);
	else if (nevoa) { float b = texture(mascara, UV * 0.55 + vec2(semente * 5.3, semente * 2.9)).r; float b2 = texture(mascara, UV * 1.7 + vec2(semente * 1.7, semente * 7.1) + TIME * 0.02).r; a *= smoothstep(1.0, 0.15, length(p) + (b - 0.45) * 1.1) * smoothstep(1.0, 0.75, length(p)) * (0.45 + 0.9 * b2); }
	else a *= smoothstep(1.0, 0.0, length(p));
	if (suave > 0.0) { float z = texture(profundidade, SCREEN_UV).r; vec4 v = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, z, 1.0); a *= smoothstep(0.0, suave, -v.z / v.w + VERTEX.z) * smoothstep(nevoa ? 1.5 : 0.3, nevoa ? 8.0 : 1.8, -VERTEX.z); }
	if (floco) a *= smoothstep(0.35, 1.6, -VERTEX.z); // o que passa colado no olho não vira borrão
	EMISSION = vec3(0.62, 0.74, 0.90) * propria; ALBEDO = vec3(0.72, 0.77, 0.80); ALPHA = a; ROUGHNESS = 1.0;
}
void light() { vec3 l = LIGHT_COLOR * ATTENUATION * 0.32; DIFFUSE_LIGHT += l / (1.0 + max(l.r, max(l.g, l.b)) * 1.4) * (nevoa ? 0.55 : 1.0); }
