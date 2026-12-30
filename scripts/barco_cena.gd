class_name BarcoCena
extends Node
## Barco que anda sobre a onda de verdade, com alguém nos remos.

var casco: Node3D
var quem: Corpo
var remos: Array[Node3D] = []
var luz: OmniLight3D
var rumo := Vector3.ZERO ## para onde anda, no mundo
var vel := 0.0
var ritmo := 1.0 ## 0 = remos parados
var falando := false
var olhar: Variant = null ## ponto do mundo (ou função que devolve) para onde quem rema olha
var _mar: Mar
var _ent: Dictionary
var _antes: Node3D
var _f := 0.0
var _som: Node
var _olho := Vector3.ZERO

const FORQ := Vector3(-0.45, 0.735, 0.665)

func montar(mundo: Mundo, p: Vector3, giro: float, remador := "harlan", com_luz := true) -> void:
	_mar = mundo.mar; casco = load("res://modelos/barco_remo.glb").instantiate(); _mar.add_child(casco); casco.position = p; casco.rotation.y = giro
	for b: StaticBody3D in casco.find_children("*", "StaticBody3D", true, false): b.collision_layer = 0
	_mar.boiar(casco, 0.20, 5.0, 0.85); _ent = _mar.boiando[-1]; _antes = _mar.casco; _mar.casco = casco
	for i in 2: var r: Node3D = load("res://modelos/remo.glb").instantiate(); casco.add_child(r); remos.append(r); var sp := _gotas(casco, 46, 2.1, 0.75, 0.075, true); sp.top_level = true; _salta.append(sp); var pg := _gotas(r, 14, 0.2, 0.55, 0.035, false); pg.position = Vector3(1.75, 0, 0); _pinga.append(pg)
	if remador != "": quem = Corpo.new(); casco.add_child(quem); quem.montar(remador); quem.position = Vector3(-0.07, -0.42, 0); quem.rotation.y = -PI / 2
	if com_luz: luz = mundo._lampiao(casco, Vector3(1.42, 0.66, 0), 1.5, 9.0, true, true, "")
	if quem and com_luz: # o que a lanterna da proa devolve das tábuas: sem isto o rosto some na contraluz
		var r := OmniLight3D.new(); casco.add_child(r); r.position = Vector3(-0.95, 0.62, -0.42); r.light_color = Color(1.0, 0.62, 0.34); r.omni_range = 2.4; r.light_energy = 0.75; r.light_specular = 0.3; r.light_volumetric_fog_energy = 0.0
	_som = Voz.laco("remos", casco, -9.0, 3.0); _mexer(0.0)

const PA := 1.62 ## da forquilha ao meio da pá
var _cai: Array[float] = [-0.2, -0.2]
var _dentro := [false, false]
var _pas: Array[Vector4] = [Vector4.ZERO, Vector4.ZERO]
var _salta: Array[GPUParticles3D] = []
var _pinga: Array[GPUParticles3D] = []
static func _para(ang: float, cai: float, s: float) -> Vector3: return Vector3(sin(ang) * cos(cai), sin(cai), s * cos(ang) * cos(cai)).normalized()

func _gotas(pai: Node3D, quantas: int, forca: float, vida: float, tam: float, de_uma_vez: bool) -> GPUParticles3D:
	var g := GPUParticles3D.new(); var m := ParticleProcessMaterial.new(); m.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE; m.emission_sphere_radius = 0.10; m.direction = Vector3.UP; m.spread = 48; m.initial_velocity_min = forca * 0.35; m.initial_velocity_max = forca; m.gravity = Vector3(0, -8.5, 0); m.scale_min = 0.4; m.scale_max = 1.5
	var gr := Gradient.new(); gr.set_color(0, Color(1, 1, 1, 0.9)); gr.set_color(1, Color(1, 1, 1, 0)); var gt := GradientTexture1D.new(); gt.gradient = gr; m.color_ramp = gt
	g.process_material = m; g.amount = quantas; g.lifetime = vida; g.one_shot = de_uma_vez; g.explosiveness = 0.9 if de_uma_vez else 0.0; g.emitting = false; g.local_coords = false; g.visibility_aabb = AABB(Vector3(-3, -2, -3), Vector3(6, 5, 6)); g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var q := QuadMesh.new(); q.size = Vector2.ONE * tam; var sm := ShaderMaterial.new(); sm.shader = load("res://shaders/chuva.gdshader"); sm.set_shader_parameter("mascara", load("res://texturas/mascara.png")); sm.set_shader_parameter("alfa", 0.55); sm.set_shader_parameter("nevoa", true); sm.set_shader_parameter("suave", 0.05); q.material = sm; g.draw_pass_1 = q; pai.add_child(g); return g

func desmontar() -> void:
	_pas = [Vector4.ZERO, Vector4.ZERO]; _mar._mat.set_shader_parameter("pas", _pas)
	_mar.boiando.erase(_ent); if _mar.casco == casco: _mar.casco = _antes if is_instance_valid(_antes) else null
	casco.queue_free(); queue_free()

func ir_para(p: Vector3) -> void: _ent.casa = p; casco.position = p

func _process(dt: float) -> void: _mexer(dt)
func _mexer(dt: float) -> void:
	_f += dt / 3.1 * ritmo; var u := fposmod(_f, 1.0); var puxa := u < 0.42; var k := smoothstep(0.0, 1.0, u / 0.42) if puxa else 1.0 - smoothstep(0.0, 1.0, (u - 0.42) / 0.58)
	_ent.casa = (_ent.casa as Vector3) + rumo * vel * dt * (1.0 + (0.20 if puxa else -0.145) * ritmo); if is_instance_valid(_som): (_som as AudioStreamPlayer3D).volume_db = lerpf(-60.0, -9.0, sqrt(clampf(ritmo, 0.0, 1.0)))
	var ang := lerpf(0.66, -0.36, k); var mergulha := (smoothstep(0.0, 0.10, u) * (1.0 - smoothstep(0.37, 0.45, u))) * ritmo; var vira := (1.0 - mergulha) * 1.2; var punhos: Array[Vector3] = []; var cg := casco.global_transform
	for i in 2:
		var s := 1.0 - 2.0 * i; var piv := FORQ * Vector3(1, 1, s); var cai := _cai[i]; var pa := Vector3.ZERO
		# a pá procura a água onde a onda está de verdade: afunda inteira na puxada e passa por cima dela na volta
		for n in 3:
			pa = cg * (piv + _para(ang, cai, s) * PA); var mar := Ilha.altura_mar(pa.x, pa.z); cai = clampf(cai + (mar + lerpf(0.21, -0.10, mergulha) - pa.y) / PA, -0.80, 0.22)
		cai = lerpf(0.05, cai, clampf(ritmo, 0.0, 1.0)); _cai[i] = cai; var d := _para(ang, cai, s); var z := d.cross(Vector3.UP).normalized()
		remos[i].transform = Transform3D(Basis(d, z.cross(d), z) * Basis(Vector3.RIGHT, PI / 2 + vira * s), piv); punhos.append(piv - d * 0.53); pa = cg * (piv + d * PA)
		# respingo na entrada, espuma enquanto puxa, redemoinho que fica para trás e pingos na volta
		if mergulha > 0.35 and not _dentro[i]: _dentro[i] = true; _salta[i].global_position = Vector3(pa.x, Ilha.altura_mar(pa.x, pa.z) + 0.02, pa.z); _salta[i].restart()
		elif mergulha < 0.2: _dentro[i] = false
		var q := _pas[i]
		if mergulha > 0.35: q = Vector4(pa.x, pa.z, minf(q.z + dt * 5.0, 1.0), 0.0 if q.w > 0.3 and u < 0.2 else minf(q.w + dt * 0.10, 0.25))
		else: q.z = maxf(q.z - dt * 0.75, 0.0); q.w += dt * 0.6
		_pas[i] = q; _pinga[i].emitting = ritmo > 0.5 and not _dentro[i] and u > 0.42 and u < 0.80
	_mar._mat.set_shader_parameter("pas", _pas)
	if quem == null: return
	var t := Ilha.tempo; var inc := lerpf(24.0, -13.0, k); quem.raiz = Vector3(0, 0, lerpf(0.03, -0.02, k))
	quem.gira("quadril", Vector3(inc * 0.25, 0, 0)); quem.gira("coluna", Vector3(inc * 0.40, 0, 0)); quem.gira("peito", Vector3(inc * 0.35 + 4.0 + sin(t * 1.6) * 0.6, 0, sin(t * 0.7) * 0.8)); quem.aplicar()
	var inv := quem.transform.affine_inverse()
	for i in 2:
		var p := inv * punhos[i]; var l := "E" if p.x > 0.0 else "D"; var s := 1.0 if l == "E" else -1.0; quem.alcanca("braco." + l, "antebraco." + l, "mao." + l, p + Vector3(0.012 * s, 0.045, -0.092), Vector3(s * 0.9, -0.8, -0.35)); quem.dedos(l, 0.92, 0.7)
		quem.alcanca("coxa." + l, "canela." + l, "pe." + l, Vector3(s * 0.15, 0.60, 0.50), Vector3(s * 0.25, 1.0, 0.5)); quem.gira("ombro." + l, Vector3(0, -s * lerpf(9.0, -7.0, k), 0))
	quem.aplicar()
	for l: String in ["E", "D"]: quem.firma("pe." + l, Quaternion(Vector3.RIGHT, -0.35)); quem.mao_para(l, Vector3(0, -0.30, 1), Vector3(0, -1, -0.3))
	if olhar != null: var al: Vector3 = (olhar as Callable).call() if olhar is Callable else olhar; _olho = _olho.lerp(al, 1.0 - exp(-dt * 2.5)) if _olho != Vector3.ZERO else al; quem.olha(_olho, 0.9)
	quem.rosto(dt, falando); quem.aplicar()

## Remos recolhidos, barco à deriva.
func _mexer_remos_parados(dt: float) -> void:
	_ent.casa = (_ent.casa as Vector3) + rumo * vel * dt; if is_instance_valid(_som): (_som as AudioStreamPlayer3D).volume_db = -60.0
	for r in remos: r.visible = false
