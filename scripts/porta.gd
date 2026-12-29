class_name Porta
extends Node3D
## Porta com dobradiça na origem. Abre com E; trancada, só balança.

var aberta := false
var trancada := false
var aviso_trancada := "Está trancada."
var angulo := 100.0
var macaneta := Vector3.ZERO ## centro da maçaneta na folha; tem uma de cada lado (z positivo e negativo)
var meia := 0.05 ## do meio da folha até a face
var _som := AudioStreamPlayer3D.new()
var _toque: Interagivel
var _anim: Tween

static func criar(pai: Node3D, modelo: String, pos: Vector3, larg: float, alt: float, abre := 100.0) -> Porta:
	var p := Porta.new()
	p.angulo = abre
	var m: Node3D = load("res://modelos/%s.glb" % modelo).instantiate()
	p.add_child(m)
	for f in m.find_children("*", "StaticBody3D"): f.set_meta("piso", "madeira")
	pai.add_child(p)
	p.position = pos; p.macaneta = Vector3(larg - 0.09, alt * 0.47, 0.075)
	p._som.stream = load("res://sons/porta.ogg"); p._som.max_distance = 30.0; p._som.bus = "Corpo"; p._som.position = Vector3(larg / 2, alt / 2, 0)
	p.add_child(p._som)
	p._toque = Interagivel.criar(p, Vector3(larg / 2, alt / 2, 0), Vector3(larg, alt, 0.16), "Abrir", p._pedir); p._toque.alcance = 1.75
	return p

## Quem abre é a mão livre do Ellis; ela chama _usar() quando segura a maçaneta. Sem mão livre, abre direto.
func _pedir() -> void:
	var j := get_tree().get_first_node_in_group("jogador") as Jogador
	if j == null or not j.abrir_porta(self): _usar()

func _usar(tempo := 1.1) -> void:
	if trancada:
		Ilha.aviso.emit(aviso_trancada)
		_toque.texto = "Trancada"; Voz.som("porta_trancada", self, -4.0, 3.0, randf_range(0.94, 1.06)); _mexer([2.0, -1.0, 1.5, 0.0], 0.07)
		return
	aberta = not aberta; _toque.texto = "Fechar" if aberta else "Abrir"
	_som.pitch_scale = randf_range(0.9, 1.05)
	_som.play()
	_mexer([angulo if aberta else 0.0], tempo)

func _mexer(passos: Array, t: float) -> void:
	if _anim: _anim.kill()
	_anim = create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	for a in passos: _anim.tween_property(self, "rotation_degrees:y", a, t)
