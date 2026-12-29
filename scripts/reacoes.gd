class_name Reacoes
extends Node
## O que o Ellis diz sozinho, uma vez só, quando algo mexe com ele. Nunca passa por cima de ninguém.

var j: Node; var jg: Jogador; var clima: Clima; var mundo: Mundo
var _fora := 0.0
var _depois := "" ## reação que espera a leitura fechar

func _ready() -> void:
	j = get_parent().get_parent(); jg = j.jogador; clima = j.clima; mundo = j.mundo
	Ilha.aviso.connect(_aviso); clima.raio.connect(_raio); mundo.aceso.connect(_aceso); mundo.achados.achou.connect(_achou)

func _aviso(t: String) -> void:
	if t.begins_with("Trancada"): Voz.reagir("r_trancada", 0.5)
	elif t.begins_with("Sem energia"): Voz.reagir("r_energia", 0.5)
	elif t.begins_with("O tanque"): Voz.reagir("r_vazio", 0.5)
func _raio(d: float) -> void: if d < 280.0 and Ilha.perigo < 0.1: Voz.reagir("r_trovao", d / 340.0 + 1.4)
func _aceso(l: Light3D) -> void: if l == mundo.fogo: Voz.reagir("r_fogo", 1.5)

func _achou(id: String) -> void: _depois = id
func _process(dt: float) -> void:
	if _depois != "" and not j.tela.lendo:
		var id := _depois; _depois = ""
		if id == "desenho_june": _carta()
		elif Voz.falas.has("r_" + id) and not Voz.ditas.has("r_" + id) and not Voz.quieto and not Voz.fita: _comenta("r_" + id)
	if jg.travado or Voz.quieto or Ilha.perigo > 0.1: return
	var p := jg.global_position; var o := -jg.camera.global_basis.z; var c := Ilha.capitulo
	_fora = _fora + dt if clima.dentro < 0.2 else 0.0
	if jg.sem_luz: return
	if c == 3 and p.z > 121.0 and o.z > 0.75 and absf(o.y) < 0.35: Voz.reagir("r_mar", 1.2)
	if c in [4, 5, 6] and _fora > 38.0: Voz.reagir("r_frio")
	if c == 3 and clima.tipo_teto == "casa" and clima.dentro > 0.9: Voz.reagir("r_alguem", 0.3)
	if clima.tipo_teto == "casa" and clima.dentro > 0.9 and c < 9 and (mundo.nomeados.Casa as Node3D).to_global(Vector3(-0.1, 1.3, 0)).distance_to(jg.camera.global_position) < 1.9 and Ilha.tem(&"radio_atendido"): Voz.reagir("r_prato", 0.6)
	if jg.cansado: Voz.reagir("r_folego", 0.4)
	if Ilha.tempestade > 0.34 and _fora > 6.0: Voz.reagir("r_tempo")
	if jg.na_velha and jg.pilha <= 0.0: Voz.reagir("r_apagou")
	if clima.tipo_teto == "farol" and clima.dentro > 0.8 and p.y > 32.0 and c == 6 and not Ilha.tem(&"lampada_ligada"): Voz.reagir("r_degraus")

func _carta() -> void:
	if Ilha.tem(&"x_carta"): return
	Ilha.marcar(&"x_carta"); while not Voz.livre(): await get_tree().process_frame
	await Voz.falar("k6"); await get_tree().create_timer(1.2 / Voz.ritmo, false).timeout; await Voz.falar("e22")
func _comenta(cod: String) -> void:
	Voz.ditas[cod] = true; await get_tree().create_timer(0.8 / Voz.ritmo, false).timeout; while not Voz.livre(): await get_tree().process_frame
	Voz.falar(cod)
