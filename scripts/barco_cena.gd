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
	for i in 2: var r: Node3D = load("res://modelos/remo.glb").instantiate(); casco.add_child(r); remos.append(r)
	if remador != "": quem = Corpo.new(); casco.add_child(quem); quem.montar(remador); quem.position = Vector3(-0.07, -0.42, 0); quem.rotation.y = -PI / 2
	if com_luz: luz = mundo._lampiao(casco, Vector3(1.42, 0.66, 0), 1.5, 9.0, true, true, "")
	if quem and com_luz: # o que a lanterna da proa devolve das tábuas: sem isto o rosto some na contraluz
		var r := OmniLight3D.new(); casco.add_child(r); r.position = Vector3(-0.95, 0.62, -0.42); r.light_color = Color(1.0, 0.62, 0.34); r.omni_range = 2.4; r.light_energy = 0.75; r.light_specular = 0.3; r.light_volumetric_fog_energy = 0.0
	_som = Voz.laco("remos", casco, -9.0, 3.0); _mexer(0.0)

func desmontar() -> void:
	_mar.boiando.erase(_ent); if _mar.casco == casco: _mar.casco = _antes if is_instance_valid(_antes) else null
	casco.queue_free(); queue_free()

func ir_para(p: Vector3) -> void: _ent.casa = p; casco.position = p

func _process(dt: float) -> void: _mexer(dt)
func _mexer(dt: float) -> void:
	_f += dt / 3.1 * ritmo; var u := fposmod(_f, 1.0); var puxa := u < 0.42; var k := smoothstep(0.0, 1.0, u / 0.42) if puxa else 1.0 - smoothstep(0.0, 1.0, (u - 0.42) / 0.58)
	_ent.casa = (_ent.casa as Vector3) + rumo * vel * dt * (1.0 + (0.45 if puxa else -0.33) * ritmo); if is_instance_valid(_som): (_som as AudioStreamPlayer3D).volume_db = lerpf(-60.0, -9.0, sqrt(clampf(ritmo, 0.0, 1.0)))
	var ang := lerpf(0.44, -0.40, k); var mergulha := (smoothstep(0.0, 0.10, u) * (1.0 - smoothstep(0.36, 0.44, u))) * ritmo; var cai := lerpf(0.05, -0.30, mergulha); var vira := (1.0 - mergulha) * 1.2; var punhos: Array[Vector3] = []
	for i in 2:
		var s := 1.0 - 2.0 * i; var d := Vector3(sin(ang) * cos(cai), sin(cai), s * cos(ang) * cos(cai)).normalized(); var z := d.cross(Vector3.UP).normalized(); var piv := FORQ * Vector3(1, 1, s)
		remos[i].transform = Transform3D(Basis(d, z.cross(d), z) * Basis(Vector3.RIGHT, PI / 2 + vira * s), piv); punhos.append(piv - d * 0.56)
	if quem == null: return
	var t := Ilha.tempo; var inc := lerpf(24.0, -13.0, k); quem.raiz = Vector3(0, 0, lerpf(0.03, -0.02, k))
	quem.gira("quadril", Vector3(inc * 0.25, 0, 0)); quem.gira("coluna", Vector3(inc * 0.40, 0, 0)); quem.gira("peito", Vector3(inc * 0.35 + 4.0 + sin(t * 1.6) * 0.6, 0, sin(t * 0.7) * 0.8)); quem.aplicar()
	var inv := quem.transform.affine_inverse()
	for i in 2:
		var l := "D" if punhos[i].z > 0.0 else "E"; var s := 1.0 if l == "E" else -1.0; var p := inv * punhos[i]; quem.alcanca("braco." + l, "antebraco." + l, "mao." + l, p + Vector3(0.012 * s, 0.045, -0.092), Vector3(s * 0.9, -0.8, -0.35)); quem.dedos(l, 0.92, 0.7)
		quem.alcanca("coxa." + l, "canela." + l, "pe." + l, Vector3(s * 0.15, 0.60, 0.50), Vector3(s * 0.25, 1.0, 0.5)); quem.gira("ombro." + l, Vector3(0, -s * lerpf(9.0, -7.0, k), 0))
	quem.aplicar()
	for l: String in ["E", "D"]: quem.firma("pe." + l, Quaternion(Vector3.RIGHT, -0.35)); quem.mao_para(l, Vector3(0, -0.30, 1), Vector3(0, -1, -0.3))
	if olhar != null: var al: Vector3 = (olhar as Callable).call() if olhar is Callable else olhar; _olho = _olho.lerp(al, 1.0 - exp(-dt * 2.5)) if _olho != Vector3.ZERO else al; quem.olha(_olho, 0.9)
	quem.rosto(dt, falando); quem.aplicar()

## Remos recolhidos, barco à deriva.
func _mexer_remos_parados(dt: float) -> void:
	_ent.casa = (_ent.casa as Vector3) + rumo * vel * dt; if is_instance_valid(_som): (_som as AudioStreamPlayer3D).volume_db = -60.0
	for r in remos: r.visible = false
