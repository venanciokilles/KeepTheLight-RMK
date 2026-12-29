extends Node
## Todas as falas: quem fala, de onde vem o som, a legenda nas duas línguas, as fitas, a música e o mundo que baixa para se ouvir.

signal legenda(quem: String, texto: String)

const DB := {"ELLIS": -2.0, "NORA": -1.0, "HARLAN": 0.0, "PELL": 0.0, "JUNE": 0.0, "???": 1.0}
var falas := {}
var falando := "" ## código da fala que está no ar
var fita := false ## uma fita está rodando: as outras falas esperam por ela
var quieto := false ## silêncio obrigatório do roteiro, ou cena em que Ellis não comenta nada
var fontes := {} ## de onde sai a voz de cada um (Node3D); sem fonte, sai de dentro da cabeça de quem joga
var ritmo := 1.0 ## os testes aceleram as falas
var ditas := {} ## reações que ele já teve nesta noite
var _ficha := 0
var _som: Node ## a voz que está tocando
var _respiro := 0.0 ## tempo até poder reagir de novo
var _mus: Array[AudioStreamPlayer] = [AudioStreamPlayer.new(), AudioStreamPlayer.new()]
var _mus_n := ""
var _mus_db := [-60.0, -60.0]
var _mus_vel := 12.0
var _abafa := 0.0 ## quanto o roteiro cala o mundo lá fora (0 nada, 1 silêncio)
var _baixa := 0.0

func _ready() -> void:
	falas = JSON.parse_string(FileAccess.get_file_as_string("res://mundo/falas.json"))
	for a in _mus: a.volume_db = -60.0; add_child(a)

func texto(cod: String) -> String: return Ilha.lg(falas[cod])

## Uma fala. Quem chama pode esperar terminar com `while Voz.falando == cod`.
func falar(cod: String, onde: Node3D = null, db := 0.0) -> void:
	calar(); _ficha += 1; var minha := _ficha; falando = cod
	var f: Dictionary = falas[cod]; var s: AudioStream = load("res://sons/vozes/%s.ogg" % cod); var dura := s.get_length() / ritmo; db += DB[f.quem]
	if onde == null: var o: Variant = fontes.get(f.quem); if is_instance_valid(o): onde = o
	if onde and onde.is_inside_tree():
		var a := AudioStreamPlayer3D.new(); a.unit_size = 5.0; a.max_db = 4.0; a.attenuation_filter_cutoff_hz = 12000.0; a.panning_strength = 0.8; _som = a; onde.add_child(a); a.volume_db = db; a.bus = "Master"
	else: var a := AudioStreamPlayer.new(); _som = a; add_child(a); a.volume_db = db; a.bus = "Voz" if f.quem == "ELLIS" else "Master"
	_som.stream = s; _som.pitch_scale = ritmo; _som.play(); var meu := _som
	for p: Array in _partes(texto(cod)):
		legenda.emit(f.quem, p[0]); await get_tree().create_timer(maxf(dura * p[1], 0.02), false).timeout
		if minha != _ficha: return
	falando = ""; _respiro = 6.0; legenda.emit("", ""); if is_instance_valid(meu): meu.queue_free()

## Noite nova.
func zerar() -> void: calar(); ditas = {}; fontes = {}; quieto = false; fita = false; _abafa = 0.0; musica("", -8.0, 0.8)

func calar() -> void:
	if falando == "": return
	_ficha += 1; falando = ""; legenda.emit("", ""); if is_instance_valid(_som): _som.queue_free()

## Fala comprida vira duas ou três legendas, cortadas em ponto final, cada uma pelo tempo que leva para ser dita.
func _partes(t: String) -> Array:
	var frases: Array[String] = []; var ini := 0
	for i in t.length():
		if t[i] in ".!?" and (i + 1 == t.length() or t[i + 1] == " "): frases.append(t.substr(ini, i + 1 - ini).strip_edges()); ini = i + 1
	if ini < t.length() and t.substr(ini).strip_edges() != "": frases.append(t.substr(ini).strip_edges())
	var r: Array = []; var atual := ""
	for f in frases:
		if atual != "" and atual.length() + f.length() > 92: r.append(atual); atual = f
		else: atual = f if atual == "" else atual + " " + f
	if atual != "": r.append(atual)
	var tot := 0.0; for x: String in r: tot += x.length() + 6
	return r.map(func(x: String) -> Array: return [x, (x.length() + 6) / tot])

## Comentário do Ellis: uma vez só, e nunca por cima de alguém.
func reagir(cod: String, atraso := 0.0) -> bool:
	if ditas.has(cod) or quieto or falando != "" or fita or _respiro > 0.0: return false
	ditas[cod] = true
	if atraso > 0.0: await get_tree().create_timer(atraso / ritmo, false).timeout; if falando != "" or fita or quieto: ditas.erase(cod); return false
	falar(cod); return true

func livre() -> bool: return falando == "" and not fita

## O que baixa quando alguém fala e some quando o roteiro pede silêncio (Mundo), e o que só baixa na fala (Golpe).
const CANAL := {"garganta": "Mundo", "patas": "Mundo", "torre": "Mundo", "porta_bate": "Mundo", "gerador_partida": "Mundo", "queima": "Mundo", "trovao_perto": "Mundo", "grito": "Golpe", "emerge": "Golpe", "apagao": "Golpe"}

## Som solto, no lugar ou na cabeça; some sozinho quando acaba.
func som(nome: String, onde: Node3D = null, db := 0.0, unidade := 4.0, tom := 1.0) -> Node:
	var a: Node = AudioStreamPlayer3D.new() if onde else AudioStreamPlayer.new()
	if onde: a.unit_size = unidade; a.max_distance = 400.0; a.attenuation_filter_cutoff_hz = 14000.0; onde.add_child(a)
	else: add_child(a)
	a.bus = CANAL.get(nome, "Master"); a.stream = load("res://sons/%s.ogg" % nome); a.volume_db = db; a.pitch_scale = tom; a.finished.connect(a.queue_free); a.play(); return a

## Igual, mas fica rodando até alguém tirar.
func laco(nome: String, onde: Node3D = null, db := 0.0, unidade := 4.0) -> Node:
	var a: Node = AudioStreamPlayer3D.new() if onde else AudioStreamPlayer.new()
	if onde: a.unit_size = unidade; a.max_distance = 400.0; a.attenuation_filter_cutoff_hz = 14000.0; onde.add_child(a)
	else: add_child(a)
	a.bus = CANAL.get(nome, "Master"); a.stream = load("res://sons/%s.ogg" % nome); a.stream.loop = true; a.volume_db = db; a.play(randf() * 0.5 * a.stream.get_length()); return a

func some(a: Variant, seg := 1.0) -> void:
	if not is_instance_valid(a): return
	var w := create_tween(); w.tween_property(a, "volume_db", -60.0, seg); w.tween_callback(func() -> void: if is_instance_valid(a): a.queue_free())

## Uma música por vez, com passagem suave. "" cala.
func musica(nome: String, db := -8.0, seg := 3.0) -> void:
	_mus_vel = 52.0 / maxf(seg, 0.05)
	if nome != _mus_n:
		_mus_n = nome; _mus.reverse(); _mus_db.reverse(); _mus_db[1] = -60.0
		if nome == "": _mus_db[0] = -60.0; return
		_mus[0].stream = load("res://sons/%s.ogg" % nome); _mus[0].stream.loop = nome in ["musica_menu", "musica_tensao", "musica_perseguicao", "musica_despedida"]; _mus[0].volume_db = -46.0; _mus[0].play()
	_mus_db[0] = db

## 1 = nada lá fora faz barulho; volta sozinho quando o roteiro devolve.
func calar_mundo(quanto: float, seg := 1.0) -> void: create_tween().tween_property(self, "_abafa", quanto, seg)

func _process(dt: float) -> void:
	_respiro -= dt * ritmo; _baixa = lerpf(_baixa, 1.0 if falando != "" else 0.0, 1.0 - exp(-dt * (5.0 if falando != "" else 1.8)))
	# [quanto baixa na fala, quanto o silêncio do roteiro pega]; na tempestade o mundo precisa ceder mais para a voz passar
	var c := {"Fora": [5.0 + 4.0 * smoothstep(0.45, 1.0, Ilha.tempestade), 1.0], "Corpo": [0.0, 0.8], "Mundo": [8.0, 1.0], "Golpe": [7.0, 0.0]}
	for n: String in c: AudioServer.set_bus_volume_db(AudioServer.get_bus_index(n), -_baixa * c[n][0] + linear_to_db(maxf(1.0 - _abafa * c[n][1], 0.0008)))
	for i in 2:
		var a := _mus[i]; if not a.playing: continue
		a.volume_db = move_toward(a.volume_db, _mus_db[i] - (4.0 if falando != "" else 0.0), dt * _mus_vel); if i == 1 and a.volume_db <= -59.0: a.stop()
		if i == 0 and _mus_n == "" and a.volume_db <= -59.0: a.stop()
