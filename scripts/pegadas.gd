class_name Pegadas
extends Node3D
## O rastro de Ellis: bota na neve (some conforme a neve cobre) e solado molhado dentro de casa (some secando).

const MAX := 190
var _uso: Array[Dictionary] = [] ## {no, forca, vida, neve}
var _prox := 0
var _quente := 0
var _guias: Array[Decal] = [] ## invisíveis, sempre diante da câmera
var _po := GPUParticles3D.new()

const SECA := preload("res://texturas/pegada.png")
const SECA_N := preload("res://texturas/pegada_normal.png")
const MOLHADA := preload("res://texturas/pegada_molhada.png")
const MOLHADA_ORM := preload("res://texturas/pegada_molhada_orm.png")

func _ready() -> void:
	# deixa as marcas prontas na placa de vídeo: criar na hora da primeira pisada travava a imagem
	for t: Array in [[SECA, SECA_N, null], [MOLHADA, null, MOLHADA_ORM]]: var g := Decal.new(); g.texture_albedo = t[0]; g.texture_normal = t[1]; g.texture_orm = t[2]; g.size = Vector3.ONE * 0.02; g.albedo_mix = 0.0; g.modulate.a = 0.0; add_child(g); _guias.append(g)
	for i in MAX:
		var d := Decal.new(); d.visible = false; d.cull_mask = 3; d.upper_fade = 0.2; d.lower_fade = 0.2; d.normal_fade = 0.35; d.distance_fade_enabled = true; d.distance_fade_begin = 22.0; d.distance_fade_length = 9.0; add_child(d)
		_uso.append({"no": d, "forca": 0.0, "vida": 0.0, "neve": true})
	var p := ParticleProcessMaterial.new(); p.direction = Vector3.UP; p.spread = 62.0; p.initial_velocity_min = 0.5; p.initial_velocity_max = 1.7; p.gravity = Vector3(0, -6.0, 0); p.scale_min = 0.4; p.scale_max = 1.3; p.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE; p.emission_sphere_radius = 0.09
	var m := ShaderMaterial.new(); m.shader = load("res://shaders/chuva.gdshader"); m.set_shader_parameter("mascara", load("res://texturas/mascara.png")); m.set_shader_parameter("alfa", 0.9); m.set_shader_parameter("propria", 0.02)
	var q := QuadMesh.new(); q.size = Vector2(0.03, 0.03); q.material = m; _po.process_material = p; _po.draw_pass_1 = q; _po.amount = 26; _po.lifetime = 0.5; _po.explosiveness = 1.0; _po.one_shot = true; _po.emitting = false; _po.local_coords = false; add_child(_po); _po.restart()

func _por(p: Vector3, n: Vector3, frente: Vector3, pe: float) -> Dictionary:
	var u := _uso[_prox]; _prox = (_prox + 1) % MAX; var d: Decal = u.no; var z := -(frente - n * frente.dot(n)).normalized().rotated(n, -0.13 * pe) # ponta do pé um pouco para fora
	d.global_transform = Transform3D(Basis(n.cross(z).normalized() * pe, n, z), p); d.visible = true; return u

func pisar(p: Vector3, n: Vector3, frente: Vector3, pe: float, quanto: float, corre: bool) -> void:
	var u := _por(p, n, frente, pe); var d: Decal = u.no; d.texture_albedo = SECA; d.texture_normal = SECA_N; d.texture_orm = null
	d.size = Vector3(0.21, 0.5, 0.40 if corre else 0.35); u.forca = clampf(quanto, 0.0, 1.0) * (1.0 if corre else 0.92); u.vida = 1.0; u.neve = true
	_po.global_position = p + Vector3(0, 0.03, 0); _po.amount_ratio = 1.0 if corre else 0.35; _po.restart()

func molhar(p: Vector3, n: Vector3, frente: Vector3, pe: float, quanto: float) -> void:
	var u := _por(p, n, frente, pe); var d: Decal = u.no; d.texture_albedo = MOLHADA; d.texture_orm = MOLHADA_ORM; d.texture_normal = null
	d.size = Vector3(0.19, 0.3, 0.34); u.forca = quanto; u.vida = 1.0; u.neve = false

func _process(dt: float) -> void:
	var cam := get_viewport().get_camera_3d(); if cam: for g in _guias: g.global_position = cam.global_position - cam.global_basis.z * 1.5
	if cam and _quente < 12: # as partículas também estreiam no escuro da abertura
		_quente += 1; _po.global_position = cam.global_position - cam.global_basis.z * 2.0
		if _quente == 2: # uma pisada de cada tipo, quase invisível: é a estreia que travava a imagem
			var q := cam.global_position - cam.global_basis.z * 1.5; pisar(q, Vector3.UP, Vector3.FORWARD, 1.0, 0.02, false); molhar(q, Vector3.UP, Vector3.FORWARD, 1.0, 0.02)
		if _quente == 12: for u in _uso: u.vida = 0.0; (u.no as Decal).visible = false
	var cobre := dt / lerpf(260.0, 30.0, smoothstep(0.10, 0.95, Ilha.tempestade)) # na calmaria o rastro serve para achar o caminho de volta; na nevasca não
	for u in _uso:
		if u.vida <= 0.0: continue
		u.vida -= cobre if u.neve else dt / 45.0
		var d: Decal = u.no; if u.vida <= 0.0: d.visible = false
		else: d.modulate.a = u.forca * smoothstep(0.0, 0.6, u.vida)
