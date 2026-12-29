class_name Maresia
extends Node3D
## Ondas batendo na costa: escolhe pedras na linha d'água e solta borrifos quando a onda chega, com o som do lugar.

var pontos: Array[Dictionary] = []
var _emissores: Array[GPUParticles3D] = []
var _sons: Array[AudioStreamPlayer3D] = []
var _praia := AudioStreamPlayer3D.new()
var _rng := RandomNumberGenerator.new()

func _ready() -> void:
	_rng.seed = 77
	# anda pela costa em leque e guarda onde o relevo cruza o nível do mar
	for i in 150:
		var a := TAU * i / 150.0; var d := Vector2(sin(a), cos(a)); var r := 158.0
		while r > 20.0 and Ilha.altura(d.x * r, d.y * r) < 0.25: r -= 0.8
		var p := d * r; var ingreme := Ilha.altura(p.x - d.x * 4, p.y - d.y * 4) - Ilha.altura(p.x + d.x * 4, p.y + d.y * 4)
		pontos.append({"p": Vector3(p.x, 0.3, p.y), "d": Vector3(-d.x, 0, -d.y), "forte": clampf(ingreme / 6.0, 0.0, 1.0), "espera": _rng.randf() * 6.0, "ant": 0.0})
	for i in 10: _emissores.append(_emissor())
	for i in 3:
		var s := AudioStreamPlayer3D.new(); s.stream = load("res://sons/ondas_pedra.ogg"); s.stream.loop = true; s.unit_size = 9; s.max_distance = 110; s.bus = "Fora"; add_child(s); s.play(i * 6.5); _sons.append(s)
	_praia.stream = load("res://sons/praia_areia.ogg"); _praia.stream.loop = true; _praia.unit_size = 10; _praia.max_distance = 75; _praia.bus = "Fora"; _praia.position = Vector3(-106, 0.8, 14); add_child(_praia); _praia.play()

func _emissor() -> GPUParticles3D:
	var g := GPUParticles3D.new(); var m := ParticleProcessMaterial.new()
	m.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX; m.emission_box_extents = Vector3(2.6, 0.3, 0.7); m.direction = Vector3(0, 1, 0.35); m.spread = 24; m.initial_velocity_min = 3.0; m.initial_velocity_max = 9.5; m.gravity = Vector3(1.5, -8.5, 0.5); m.scale_min = 0.35; m.scale_max = 1.5; m.damping_min = 0.6; m.damping_max = 1.8
	var gr := Gradient.new(); gr.set_color(0, Color(1, 1, 1, 0.9)); gr.set_color(1, Color(1, 1, 1, 0)); var gt := GradientTexture1D.new(); gt.gradient = gr; m.color_ramp = gt
	var cs := CurveTexture.new(); var c := Curve.new(); c.max_value = 2.0; c.add_point(Vector2(0, 0.35)); c.add_point(Vector2(1, 1.7)); cs.curve = c; m.scale_curve = cs
	g.process_material = m; g.amount = 260; g.lifetime = 1.9; g.one_shot = true; g.explosiveness = 0.82; g.emitting = false; g.local_coords = false; g.visibility_aabb = AABB(Vector3(-12, -4, -12), Vector3(24, 20, 24))
	var q := QuadMesh.new(); q.size = Vector2(0.62, 0.62); var sm := ShaderMaterial.new(); sm.shader = load("res://shaders/chuva.gdshader"); sm.set_shader_parameter("mascara", load("res://texturas/mascara.png")); sm.set_shader_parameter("alfa", 0.30); sm.set_shader_parameter("nevoa", true); sm.set_shader_parameter("suave", 0.7); q.material = sm; g.draw_pass_1 = q
	add_child(g); return g

func _process(dt: float) -> void:
	var cam := get_viewport().get_camera_3d(); if cam == null: return
	var c := cam.global_position; var perto: Array[Dictionary] = []
	for q in pontos:
		q["dist"] = c.distance_to(q.p)
		if q.dist < 85.0: perto.append(q)
	perto.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.dist < b.dist)
	for i in 3: # o som da pancada vem das pedras mais próximas
		if perto.size() > i * 4: _sons[i].global_position = perto[i * 4].p; _sons[i].volume_db = linear_to_db(lerpf(0.55, 1.5, Ilha.tempestade)); _sons[i].pitch_scale = 0.9 + 0.09 * i
	_praia.volume_db = linear_to_db(lerpf(0.7, 1.2, Ilha.tempestade))
	for q in perto:
		q.espera -= dt; var f: Vector3 = q.p - q.d * 7.0; var h := Ilha.altura_mar(f.x, f.z) / maxf(Ilha.mar_forca, 0.1)
		if q.espera < 0.0 and h > 0.10 and h > q.ant and q.forte > 0.12:
			for g in _emissores:
				if g.emitting: continue
				var tam: float = lerpf(0.55, 1.55, Ilha.tempestade) * lerpf(0.6, 1.1, q.forte); g.global_transform = Transform3D(Basis.looking_at(-(q.d as Vector3), Vector3.UP), q.p); (g.process_material as ParticleProcessMaterial).initial_velocity_max = 8.5 * tam; (g.process_material as ParticleProcessMaterial).initial_velocity_min = 2.6 * tam; g.restart(); break
			q.espera = _rng.randf_range(2.5, 6.5) * lerpf(1.3, 0.55, Ilha.tempestade)
		q.ant = h
