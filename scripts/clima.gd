class_name Clima
extends Node3D
## Noite, neblina, chuva, vento, raios, trovões e os sons do lugar. Tudo cresce junto com Ilha.tempestade.

signal raio(distancia: float)

var ambiente := Environment.new()
var ceu: ShaderMaterial
var jogador: Node3D
var dentro := 0.0 ## 0 ao relento, 1 debaixo de teto
var _eco: AudioEffectReverb; var _eco_voz: AudioEffectReverb
var tipo_teto := ""

var _lua := DirectionalLight3D.new()
var _luz_raio := DirectionalLight3D.new()
var _neve: GPUParticles3D
var _mat_neve: ShaderMaterial
var _chuva: GPUParticles3D
var _nevoa: GPUParticles3D
var _colisor := GPUParticlesCollisionHeightField3D.new()
var _sons := {}
var _prox_raio := 14.0
var _clarao := 0.0
var _pulsos: Array[Vector2] = [] # (quando, força)
var _t := 0.0
var _abrigos: Array[Dictionary] = []
var _ave := 12.0
var _mat_neb: ShaderMaterial
var _corta: AudioEffectLowPassFilter
var _rng := RandomNumberGenerator.new()

func _ready() -> void:
	_rng.randomize()
	_ambiente(); _precipitacao(); _audio()

func _ambiente() -> void:
	ceu = load("res://materiais/ceu.tres")
	var c := Sky.new(); c.sky_material = ceu; c.radiance_size = Sky.RADIANCE_SIZE_128; c.process_mode = Sky.PROCESS_MODE_INCREMENTAL
	var a := ambiente
	a.background_mode = Environment.BG_SKY; a.sky = c
	a.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; a.ambient_light_color = Color(0.42, 0.56, 0.70); a.ambient_light_energy = 0.075
	a.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	a.tonemap_mode = Environment.TONE_MAPPER_AGX; a.tonemap_exposure = 1.7
	a.adjustment_enabled = true; a.adjustment_contrast = 1.03; a.adjustment_saturation = 1.12
	a.glow_enabled = true; a.glow_intensity = 0.65; a.glow_bloom = 0.04; a.glow_hdr_threshold = 0.9; a.glow_blend_mode = Environment.GLOW_BLEND_MODE_SCREEN
	a.ssao_enabled = true; a.ssao_radius = 1.4; a.ssao_intensity = 2.2; a.ssao_light_affect = 0.25
	a.fog_enabled = true; a.fog_light_color = Color(0.175, 0.212, 0.242); a.fog_light_energy = 1.0; a.fog_sky_affect = 0.25; a.fog_density = 0.008; a.fog_aerial_perspective = 0.0
	a.volumetric_fog_enabled = true; a.volumetric_fog_density = 0.0; a.volumetric_fog_length = 110.0; a.volumetric_fog_detail_spread = 1.8; a.volumetric_fog_ambient_inject = 0.35; a.volumetric_fog_sky_affect = 0.95; a.volumetric_fog_anisotropy = 0.45; a.volumetric_fog_gi_inject = 0.0
	a.volumetric_fog_temporal_reprojection_enabled = true; a.volumetric_fog_temporal_reprojection_amount = 0.92
	var we := WorldEnvironment.new(); we.environment = a; add_child(we)
	_mat_neb = load("res://materiais/neblina.tres"); _mat_neb.set_shader_parameter("alturas", Ilha.tex_alturas)
	var fv := FogVolume.new(); fv.shape = RenderingServer.FOG_VOLUME_SHAPE_WORLD; fv.material = _mat_neb; add_child(fv)
	_lua.light_color = Color(0.62, 0.74, 0.88); _lua.light_energy = 0.16; _lua.shadow_enabled = true; _lua.directional_shadow_max_distance = 90.0; _lua.light_volumetric_fog_energy = 0.5; _lua.light_angular_distance = 1.2; _lua.light_specular = 0.12
	add_child(_lua); _lua.look_at_from_position(Vector3(-0.45, 0.62, -0.6) * 50.0, Vector3.ZERO)
	_luz_raio.light_color = Color(0.74, 0.82, 1.0); _luz_raio.light_energy = 0.0; _luz_raio.shadow_enabled = true; _luz_raio.directional_shadow_max_distance = 140.0; _luz_raio.light_volumetric_fog_energy = 0.6; _luz_raio.visible = false
	add_child(_luz_raio)

## Debaixo de telhado não cai floco: o volume de neve acompanha o olho e entraria junto.
func abrigar(m: Mundo) -> void:
	var inv: Array[Transform3D] = []; var tam: Array[Vector4] = []
	for n: String in ["Casa", "CasaDeBarcos", "Galpao", "CasaDaSirene", "Farol"]: var b: Array = Mundo.BASES[n]; inv.append((m.nomeados[n] as Node3D).global_transform.affine_inverse()); tam.append(Vector4(b[0] - 0.25, 26.0 if n == "Farol" else 3.2, b[1] - 0.25, 1.0 if n == "Farol" else 0.0))
	_mat_neve.set_shader_parameter("abrigo", inv.map(func(t: Transform3D) -> Projection: return Projection(t))); _mat_neve.set_shader_parameter("abrigo_tam", tam)

func _mat_gota(par: Dictionary) -> ShaderMaterial:
	var m := ShaderMaterial.new(); m.shader = load("res://shaders/chuva.gdshader"); m.set_shader_parameter("mascara", load("res://texturas/mascara.png"))
	for k in par: m.set_shader_parameter(k, par[k])
	return m

func _precipitacao() -> void:
	_colisor.size = Vector3(44, 40, 44); _colisor.resolution = GPUParticlesCollisionHeightField3D.RESOLUTION_512; _colisor.update_mode = GPUParticlesCollisionHeightField3D.UPDATE_MODE_WHEN_MOVED; _colisor.follow_camera_enabled = false
	add_child(_colisor)
	var resp := GPUParticles3D.new(); var pr := ParticleProcessMaterial.new()
	pr.direction = Vector3.UP; pr.spread = 50; pr.initial_velocity_min = 0.7; pr.initial_velocity_max = 1.9; pr.gravity = Vector3(0, -9.8, 0); pr.scale_min = 0.6; pr.scale_max = 1.6
	resp.process_material = pr; resp.amount = 5000; resp.lifetime = 0.28; resp.emitting = false; resp.local_coords = false; resp.visibility_aabb = AABB(Vector3(-25, -30, -25), Vector3(50, 60, 50))
	var qr := QuadMesh.new(); qr.size = Vector2(0.022, 0.022); qr.material = _mat_gota({"alfa": 0.5}); resp.draw_pass_1 = qr
	_chuva = GPUParticles3D.new(); _chuva.add_child(resp); add_child(_chuva); resp.name = "Respingo"
	var p := ParticleProcessMaterial.new()
	p.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX; p.emission_box_extents = Vector3(17, 1.5, 17); p.direction = Vector3(0.1, -1, 0.02); p.spread = 2.0; p.initial_velocity_min = 13; p.initial_velocity_max = 17; p.gravity = Vector3(0, -3, 0)
	p.particle_flag_align_y = true; p.collision_mode = ParticleProcessMaterial.COLLISION_HIDE_ON_CONTACT
	p.sub_emitter_mode = ParticleProcessMaterial.SUB_EMITTER_AT_COLLISION; p.sub_emitter_amount_at_collision = 2
	_chuva.sub_emitter = NodePath("Respingo")
	_chuva.process_material = p; _chuva.amount = 7000; _chuva.lifetime = 1.25; _chuva.preprocess = 1.2; _chuva.local_coords = false; _chuva.visibility_aabb = AABB(Vector3(-24, -30, -24), Vector3(48, 40, 48))
	var q := QuadMesh.new(); q.size = Vector2(0.009, 0.42); q.material = _mat_gota({"alfa": 0.30, "gota": true}); _chuva.draw_pass_1 = q
	# neve: flocos num volume em volta do olho, que o vento deita e engrossa até virar nevasca
	_neve = GPUParticles3D.new(); var pn := ParticleProcessMaterial.new()
	pn.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX; pn.emission_box_extents = Vector3(14, 6.0, 14); pn.direction = Vector3.DOWN; pn.spread = 7.0; pn.gravity = Vector3.ZERO; pn.scale_min = 0.55; pn.scale_max = 1.5; pn.collision_mode = ParticleProcessMaterial.COLLISION_HIDE_ON_CONTACT
	pn.turbulence_enabled = true; pn.turbulence_noise_strength = 0.35; pn.turbulence_noise_scale = 2.2; pn.turbulence_influence_min = 0.03; pn.turbulence_influence_max = 0.09
	var gn := Gradient.new(); gn.set_color(0, Color(1, 1, 1, 0)); gn.set_color(1, Color(1, 1, 1, 0)); gn.add_point(0.15, Color.WHITE); gn.add_point(0.85, Color.WHITE); var gnt := GradientTexture1D.new(); gnt.gradient = gn; pn.color_ramp = gnt
	_neve.process_material = pn; _neve.amount = 24000; _neve.lifetime = 4.0; _neve.preprocess = 4.0; _neve.local_coords = false; _neve.visibility_aabb = AABB(Vector3(-45, -25, -45), Vector3(90, 50, 90))
	var qf := QuadMesh.new(); qf.size = Vector2(0.034, 0.034); _mat_neve = _mat_gota({"alfa": 0.95, "floco": true, "propria": 0.012}); qf.material = _mat_neve; _neve.draw_pass_1 = qf; add_child(_neve)
	# maresia: véus de névoa salgada que o vento traz do mar
	_nevoa = GPUParticles3D.new(); var n := ParticleProcessMaterial.new()
	n.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX; n.emission_box_extents = Vector3(24, 3.0, 24); n.direction = Vector3(1, 0.03, 0.3); n.spread = 14; n.initial_velocity_min = 1.2; n.initial_velocity_max = 3.4; n.gravity = Vector3.ZERO; n.scale_min = 0.6; n.scale_max = 1.7; n.turbulence_enabled = true; n.turbulence_noise_strength = 0.6; n.turbulence_noise_scale = 4.0
	var g := Gradient.new(); g.set_color(0, Color(1, 1, 1, 0)); g.set_color(1, Color(1, 1, 1, 0)); g.add_point(0.35, Color.WHITE); g.add_point(0.65, Color.WHITE); var gt := GradientTexture1D.new(); gt.gradient = g; n.color_ramp = gt
	_nevoa.process_material = n; _nevoa.amount = 46; _nevoa.lifetime = 9.0; _nevoa.preprocess = 8.0; _nevoa.local_coords = false; _nevoa.visibility_aabb = AABB(Vector3(-50, -20, -50), Vector3(100, 40, 100))
	var qn := QuadMesh.new(); qn.size = Vector2(7, 7); qn.material = _mat_gota({"alfa": 0.055, "suave": 2.2, "nevoa": true}); _nevoa.draw_pass_1 = qn; add_child(_nevoa)

func _audio() -> void:
	# os canais estão em default_bus_layout.tres: Fora (tempo e mar), Corpo (passos, roupa, lampião), Voz (o Ellis), Mundo (máquinas, telhado e ela) e Golpe (sustos)
	_corta = AudioServer.get_bus_effect(AudioServer.get_bus_index("Fora"), 0); _eco = AudioServer.get_bus_effect(AudioServer.get_bus_index("Corpo"), 0); _eco_voz = AudioServer.get_bus_effect(AudioServer.get_bus_index("Voz"), 0); _eco.predelay_feedback = 0.0; _eco_voz.predelay_feedback = 0.0 # a repetição curta soava metálica na voz
	_corta.cutoff_hz = 20000.0
	for s: Array in [["mar_aberto", "Fora"], ["vento", "Fora"], ["vento_assobio", "Fora"], ["nevasca", "Fora"], ["chuva_leve", "Fora"], ["chuva_forte", "Fora"], ["chuva_telhado", "Mundo"]]:
		var a := AudioStreamPlayer.new(); a.stream = load("res://sons/%s.ogg" % s[0]); a.stream.loop = true; a.bus = s[1]; a.volume_db = -60; add_child(a); a.play(randf() * 6.0); _sons[s[0]] = a

## Registra um interior: caixa local; serve para abafar o som, secar o ar e tirar a neblina.
func abrigo(no: Node3D, tam: Vector3, centro: Vector3, nome: String, luz := Color(0.35, 0.30, 0.26), energia := 0.10, torre := false) -> ReflectionProbe:
	_abrigos.append({"no": no, "tam": tam, "centro": centro, "nome": nome, "torre": torre})
	var f := FogVolume.new(); f.size = tam; f.shape = RenderingServer.FOG_VOLUME_SHAPE_CYLINDER if torre else RenderingServer.FOG_VOLUME_SHAPE_BOX; var m := FogMaterial.new(); m.density = -0.6; m.edge_fade = 0.05; f.material = m; no.add_child(f); f.position = centro
	var r := ReflectionProbe.new(); r.size = tam; r.interior = true; r.box_projection = true; r.ambient_mode = ReflectionProbe.AMBIENT_COLOR; r.ambient_color = luz; r.ambient_color_energy = energia; r.max_distance = 20.0; r.blend_distance = 0.15; r.reflection_mask = 0xFFFFD; no.add_child(r) # a camada 2 é parede de fora; r.position = centro
	return r

func _vol(nome: String, linear: float, dt: float) -> void:
	var a: AudioStreamPlayer = _sons[nome]
	a.volume_db = lerpf(a.volume_db, linear_to_db(maxf(linear, 0.0008)), 1.0 - exp(-dt * 2.5))

## A hora do dia. "verao" é a memória de 1985; "amanhecer", o fim da noite.
var hora := "noite"
var _sol := DirectionalLight3D.new()
const HORAS := {
	"verao": {alto = Vector3(0.13, 0.34, 0.72), baixo = Vector3(0.66, 0.78, 0.84), nuvem = Vector3(1.0, 0.96, 0.90), cheio = 0.30, sol = Vector3(-0.55, 0.62, 0.50), cor = Color(1.0, 0.97, 0.91), forca = 0.85, amb = Color(0.60, 0.70, 0.84), amb_f = 0.95, nevoa = Color(0.62, 0.72, 0.78), dens = 0.0012, neb = 0.0},
	"amanhecer": {alto = Vector3(0.13, 0.19, 0.28), baixo = Vector3(0.66, 0.46, 0.38), nuvem = Vector3(0.44, 0.38, 0.40), cheio = 0.62, sol = Vector3(0.90, 0.16, 0.30), cor = Color(1.0, 0.68, 0.48), forca = 1.05, amb = Color(0.50, 0.55, 0.66), amb_f = 0.80, nevoa = Color(0.40, 0.38, 0.40), dens = 0.0042, neb = 0.018}}
func mudar_hora(h: String) -> void:
	hora = h; var n := h == "noite"; ceu.set_shader_parameter("dia", 0.0 if n else 1.0); _sol.visible = not n; _lua.visible = n; Ilha.neve_fixa = 0.0 if h == "verao" else -1.0; ambiente.fog_light_color = Color(0.175, 0.212, 0.242); ambiente.ambient_light_color = Color(0.42, 0.56, 0.70); _neve.visible = h != "verao"; _chuva.visible = n; _nevoa.visible = h != "verao"
	if n: return
	var o: Dictionary = HORAS[h]; ceu.set_shader_parameter("dia_alto", o.alto); ceu.set_shader_parameter("dia_baixo", o.baixo); ceu.set_shader_parameter("dia_nuvem", o.nuvem); ceu.set_shader_parameter("sol_dir", o.sol); ceu.set_shader_parameter("sol_cor", Vector3(o.cor.r, o.cor.g, o.cor.b)); ceu.set_shader_parameter("cheio", o.cheio)
	if _sol.get_parent() == null: add_child(_sol); _sol.shadow_enabled = true; _sol.directional_shadow_max_distance = 90.0; _sol.light_angular_distance = 0.8
	_sol.light_color = o.cor; _sol.light_energy = o.forca; _sol.look_at_from_position((o.sol as Vector3).normalized() * 50.0, Vector3.ZERO); ambiente.fog_light_color = o.nevoa; ambiente.ambient_light_color = o.amb
func _de_dia() -> void:
	if hora == "noite": return
	var o: Dictionary = HORAS[hora]; ambiente.ambient_light_energy = o.amb_f * float(Ilha.opcoes.brilho); ambiente.fog_density = o.dens; _mat_neb.set_shader_parameter("densidade", o.neb); ambiente.tonemap_exposure = 1.15 * pow(float(Ilha.opcoes.brilho), 0.6)

func _process(dt: float) -> void:
	_t += dt
	var s := Ilha.tempestade; var cam := get_viewport().get_camera_3d(); if cam == null: return
	var p := cam.global_position; var alvo := 0.0
	for a in _abrigos:
		var l: Vector3 = (a.no as Node3D).to_local(p) - a.centro; var m: Vector3 = a.tam * 0.5
		if absf(l.x) < m.x and absf(l.y) < m.y and absf(l.z) < m.z and (not a.torre or Vector2(l.x, l.z).length() < 4.0 - 1.25 * pow((l.y + m.y) / 22.4, 0.85)): alvo = 1.0; tipo_teto = a.nome
	dentro = move_toward(dentro, alvo, dt * 2.5)
	# neblina, chuva e vento
	_mat_neb.set_shader_parameter("densidade", lerpf(0.046, 0.070, s) * lerpf(1.0, 0.55, smoothstep(34.0, 42.0, p.y)))
	ambiente.fog_density = lerpf(0.0085, 0.0150, s) * (1.0 + 0.55 * smoothstep(0.7, 1.0, s) * (0.6 + 0.4 * sin(_t * 0.47))) * lerpf(1.0, 0.55, smoothstep(34.0, 42.0, p.y)) ; ambiente.ambient_light_energy = lerpf(0.34, 0.24, s) * float(Ilha.opcoes.brilho) + _clarao * 0.10
	_lua.light_energy = lerpf(0.20, 0.06, s)
	var frente := -cam.global_basis.z; frente.y = 0; var topo := p + frente * 5.0
	var vx := lerpf(0.8, 7.0, s) * (0.8 + 0.4 * sin(_t * 0.6)); var pm: ParticleProcessMaterial = _chuva.process_material; pm.direction = Vector3(vx, -15.0, vx * 0.35)
	_chuva.global_position = topo + Vector3(-vx * 0.55, 13.0, -vx * 0.2); _chuva.amount_ratio = clampf(lerpf(0.05, 0.30, smoothstep(0.05, 0.85, s)), 0.02, 1.0) # chuva fina e gelada no meio da neve
	var nevasca := smoothstep(0.15, 0.95, s); var raj_n := 0.75 + 0.35 * sin(_t * 0.47) * sin(_t * 0.19 + 0.6); var vn := Vector3(lerpf(0.55, 9.5, nevasca), -lerpf(1.05, 2.6, nevasca), lerpf(0.2, 3.3, nevasca)) * Vector3(raj_n, 1, raj_n); var pn: ParticleProcessMaterial = _neve.process_material
	pn.direction = vn.normalized(); pn.initial_velocity_min = vn.length() * 0.8; pn.initial_velocity_max = vn.length() * 1.2; _neve.lifetime = 4.0; _neve.amount_ratio = lerpf(0.13, 1.0, nevasca); _neve.global_position = p + frente * 5.0 - vn * 2.0 + Vector3(0, 1.0, 0); _mat_neve.set_shader_parameter("arrasto", vn * lerpf(0.10, 0.42, nevasca)); _mat_neve.set_shader_parameter("propria", lerpf(0.014, 0.055, nevasca) + _clarao * 0.25)
	if _colisor.global_position.distance_to(p) > 9.0: _colisor.global_position = Vector3(p.x, p.y, p.z)
	var beira := smoothstep(10.0, 1.5, p.y) # quanto mais baixo, mais perto do mar
	_nevoa.global_position = p + Vector3(-6, 0.8, -2); _nevoa.amount_ratio = clampf(0.30 + beira * 0.6 + s * 0.3, 0.05, 1.0) * (1.0 - dentro * 0.9)
	(_chuva.get_node("Respingo") as Node3D).visible = dentro < 0.5 # nada de pingo dentro de casa
	ambiente.tonemap_exposure = 1.7 * pow(float(Ilha.opcoes.brilho), 0.6)
	_de_dia()
	# som
	var raj := 0.65 + 0.35 * sin(_t * 0.23) * sin(_t * 0.091 + 1.0) + 0.15 * sin(_t * 0.71); var altos := smoothstep(5.0, 40.0, p.y)
	_vol("mar_aberto", lerpf(0.34, 0.85, s) * lerpf(0.55, 1.25, beira), dt); _vol("vento", lerpf(0.16, 0.95, s) * raj * (1.0 + altos * 0.8), dt); _vol("vento_assobio", lerpf(0.03, 0.40, s) * maxf(raj - 0.35, 0.0) * (1.4 + dentro), dt)
	_vol("nevasca", smoothstep(0.25, 0.95, s) * (0.65 + 0.35 * raj_n) * 0.9, dt)
	_vol("chuva_leve", lerpf(0.06, 0.26, smoothstep(0.0, 0.4, s)), dt); _vol("chuva_forte", smoothstep(0.45, 0.95, s) * 0.22, dt); _vol("chuva_telhado", dentro * lerpf(0.05, 0.32, s) * (0.4 if tipo_teto == "farol" else 1.0), dt)
	_corta.cutoff_hz = lerpf(20000.0, 1100.0, dentro)
	var torre := tipo_teto == "farol"; for e: AudioEffectReverb in [_eco, _eco_voz]: e.wet = dentro * (0.30 if torre else 0.11); e.room_size = 0.82 if torre else 0.28; e.damping = 0.35 if torre else 0.75; e.predelay_msec = 28.0 if torre else 9.0
	_ave -= dt
	if _ave < 0.0: _ave = _rng.randf_range(16, 48); if s < 0.7: _solto("ave_lamento", p + Vector3(_rng.randf_range(-60, 60), _rng.randf_range(12, 30), _rng.randf_range(-60, 60)), 26.0, _rng.randf_range(0.82, 1.12))
	_raios(dt, s, p)

func _solto(nome: String, onde: Vector3, unidade: float, tom := 1.0, atraso := 0.0, db := 0.0) -> void:
	if atraso > 0.0: await get_tree().create_timer(atraso, false).timeout
	var a := AudioStreamPlayer3D.new(); a.stream = load("res://sons/%s.ogg" % nome); a.unit_size = unidade; a.max_distance = 1200; a.pitch_scale = tom; a.volume_db = db; a.bus = "Fora"; a.attenuation_filter_cutoff_hz = 20500; add_child(a); a.global_position = onde; a.play(); a.finished.connect(a.queue_free)

func _raios(dt: float, s: float, p: Vector3) -> void:
	if s > 0.30:
		_prox_raio -= dt
		if _prox_raio <= 0.0: _prox_raio = _rng.randf_range(0.55, 1.4) * lerpf(26.0, 5.5, smoothstep(0.3, 1.0, s)); cair_raio(_rng.randf_range(lerpf(500, 90, s), 900.0 if s < 0.8 else 480.0))
	var v := 0.0
	for q in _pulsos: v += q.y * exp(-maxf(_t - q.x, 0.0) * (4.0 if Ilha.opcoes.reduzir_clarao else 11.0)) * (1.0 if _t >= q.x else 0.0)
	_pulsos = _pulsos.filter(func(q: Vector2) -> bool: return _t - q.x < 1.6)
	_clarao = v; ceu.set_shader_parameter("clarao", v); _luz_raio.visible = v > 0.01; _luz_raio.light_energy = v * 1.5; ambiente.fog_light_energy = 1.0 + v * 4.0

## Um raio a `dist` metros: clarão em pulsos, risco no céu, trovão atrasado e tranco na rede elétrica.
func cair_raio(dist: float, ang := -99.0) -> void:
	var cam := get_viewport().get_camera_3d(); var a := ang if ang > -90.0 else _rng.randf() * TAU; var o := cam.global_position; var d := Vector3(sin(a), 0, cos(a)); var perto := smoothstep(700.0, 120.0, dist)
	var suave: bool = Ilha.opcoes.reduzir_clarao; var f := lerpf(0.35, 1.0, perto) * (0.22 if suave else 1.0)
	_pulsos.append(Vector2(_t, f))
	if not suave:
		for i in _rng.randi_range(1, 3): _pulsos.append(Vector2(_t + 0.09 + i * _rng.randf_range(0.06, 0.13), f * _rng.randf_range(0.35, 0.9)))
	ceu.set_shader_parameter("clarao_dir", (d + Vector3(0, 0.45, 0)).normalized()); _luz_raio.look_at_from_position(d * 40 + Vector3(0, 34, 0), Vector3.ZERO)
	if not suave or perto > 0.4: _risco(Vector3(o.x, 0, o.z) + d * dist, 0.25 if suave else 1.0)
	if perto > 0.35: Ilha.abalar_rede(perto * 0.95)
	_solto("trovao_perto" if dist < 330 else "trovao_longe", o + d * minf(dist, 160.0), lerpf(20, 95, perto), _rng.randf_range(0.82, 1.08), dist / 340.0, 3.0)
	raio.emit(dist)

func _risco(base: Vector3, forca: float) -> void:
	var im := ImmediateMesh.new(); var mi := MeshInstance3D.new(); mi.mesh = im; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.albedo_color = Color(4.0 * forca, 4.4 * forca, 5.0 * forca, 1.0); m.cull_mode = BaseMaterial3D.CULL_DISABLED; m.disable_fog = true; m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD; m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; mi.material_override = m
	add_child(mi); var cam := get_viewport().get_camera_3d().global_position; var lado := (base - cam).cross(Vector3.UP).normalized(); var fino := 0.0017 if forca > 0.5 else 0.0011 # nunca mais fino que um ponto da tela
	var ramo := func(ini: Vector3, fim_y: float, larg: float, desvio: float, eu: Callable, nivel: int) -> void:
		var q := ini; var passos := int((ini.y - fim_y) / 6.0); if passos < 2: return
		im.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP); var filhos: Array[Vector3] = []
		for i in passos:
			var w := maxf(larg * (1.0 - 0.55 * i / passos), q.distance_to(cam) * fino); var anda := Vector3(0, -6, 0) + lado * (_rng.randf_range(-4.5, 4.5) + desvio); var n: Vector3 = anda.cross(cam - q).normalized()
			im.surface_add_vertex(q - n * w); im.surface_add_vertex(q + n * w); q += anda
			if nivel == 0 and _rng.randf() < 0.12: filhos.append(q)
		im.surface_end()
		for f in filhos: eu.call(f, f.y - _rng.randf_range(35, 90), larg * 0.62, _rng.randf_range(-4, 4), eu, 1)
	ramo.call(base + Vector3(_rng.randf_range(-60, 60), 900, 0), 0.0, base.distance_to(cam) * 0.0034, 0.0, ramo, 0)
	var tw := create_tween(); tw.tween_property(m, "albedo_color:a", 0.0, 0.32); tw.tween_callback(mi.queue_free)
