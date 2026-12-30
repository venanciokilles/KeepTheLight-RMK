class_name RoteiroAto1
extends RoteiroBase
## Cenas 1 a 6: a travessia, a bolsa, o rádio, o combustível, o gerador e a figura na praia.

var bc: BarcoCena

# ------------------------------------------------------------------ 1. a travessia
func cena_1() -> void:
	tela.preto = 1.0; Ilha.tempestade = 0.30; Ilha.tempestade_alvo = 0.30; mundo.lampiao_cais(false)
	bc = BarcoCena.new(); add_child(bc); bc.montar(mundo, Vector3(7, 0, 282), PI / 2); bc.rumo = Vector3(-0.055, 0, -1).normalized(); bc.vel = 1.12
	var c := entrar_em_cena(bc.casco, Vector3(-1.32, 1.17, 0.16), -PI / 2 - 0.05, 60.0); c.limite = Vector2(2.3, 0.75); Voz.fontes["HARLAN"] = _boca(bc.quem); bc.olhar = func() -> Vector3: return cena.global_position if is_instance_valid(cena) else Vector3.ZERO
	var fim := [false]; _travessia(fim); var segura := 0.0; var passou := 0.0; var lembrou := -1.0
	while not fim[0]:
		await quadro(); var dt := get_process_delta_time(); passou += dt; bc.falando = String(Voz.falando).begins_with("h")
		segura = segura + dt if Input.is_action_pressed("interagir") and tela.preto < 0.9 else 0.0; tela.segurar(segura / 1.0); if segura >= 1.0: break
		if passou > 9.0 and passou - lembrou > 7.0 and (lembrou < 0.0 or Input.is_anything_pressed()): lembrou = passou; Ilha.aviso.emit("[Segure E] Pular") # e de novo sempre que a pessoa mexe em alguma tecla
		if randf() < dt / 15.0 and passou > 12.0: clima.cair_raio(randf_range(480.0, 800.0), PI + randf_range(-0.5, 0.5)) # de costas para a ilha: por um instante, o farol apagado
	_pulou = not fim[0]; tela.segurar(0.0); Voz.calar(); await tela.escurecer(1.0, 1.6); tela.sem_pausa = false
	mundo.lampiao_cais(true); Voz.fontes.erase("HARLAN"); Ilha.definir_capitulo(2, true); bc.olhar = null; bc.falando = false
	bc.ir_para(Vector3(4.6, 0, 151)); bc.casco.rotation.y = -PI / 2; bc._ent.rot = -PI / 2; bc.rumo = Vector3(0.03, 0, 1).normalized(); bc.vel = 1.5; mundo.mar.casco = mundo.barco # ele já vai longe

func _boca(q: Corpo) -> Node3D: var n := BoneAttachment3D.new(); q.esq.add_child(n); n.bone_name = "cabeca"; return n

func _travessia(fim: Array) -> void:
	await seg(0.4); await tela.titulo_no_escuro(); await seg(2.0)
	for x: Variant in ["h1", 0.7, "e1", 0.4, "h2", 1.4, "h50", 2.6, "h3", 1.6, "e19", 1.8, "h6", 2.2, "h51", 1.4, "e50", 8.0, "e2", 2.5, "h4", 1.5]:
		if _pulou: return
		await conversa([x])
	fim[0] = true

# ------------------------------------------------------------------ 2. o cais
func cena_2() -> void:
	sair_de_cena(Vector3(0.2, 1.80, 138.0), 0.0); jg.sem_luz = true; jg.travado = true; Voz.quieto = true
	var muro := parede(Vector3(0, 3, 114.6), Vector3(9, 6, 0.4)); var bolsa := por("bolsa", self, Vector3(0.85, 1.75, 135.6), Vector3(0, 28, 0), true)
	var t := toque(bolsa, Vector3(0, 0.2, 0), Vector3(0.8, 0.6, 0.6), "Abrir a bolsa", Callable(), 0.9); await tela.escurecer(0.0, 3.0); jg.travado = false; Ilha.aviso.emit("WASD anda   Shift corre   E interage")
	if is_instance_valid(bc): get_tree().create_timer(70.0, false).timeout.connect(func() -> void: if is_instance_valid(bc): bc.desmontar(); bc = null)
	await seg(1.2); objetivo("Pegue a fita da June na sua bolsa, no cais"); _avisa_muro(muro); await t.usado; t.queue_free(); Voz.som("bolsa", bolsa, -2.0, 3.0); await seg(1.1)
	jg.pegar_lampiao(); await seg(1.6); muro.queue_free(); Ilha.marcar(&"bolsa_aberta"); objetivo("Vá até a casa do faroleiro"); _ensina(); await conversa(["e51", 0.8]); Voz.quieto = false; await tocar_fita(["k1", "k2"], _bolso())
	await seg(0.8); await conversa(["e20"]); Voz.musica("musica_caixinha", -17.0, 2.0); await seg(2.0)
func _ensina() -> void: await seg(1.5); Ilha.aviso.emit("F acende e apaga o lampião"); await seg(9.0); Ilha.aviso.emit("Esc pausa e lembra o que falta fazer")

var _bolso_no: Node3D
func _bolso() -> Node3D:
	if not is_instance_valid(_bolso_no): _bolso_no = Node3D.new(); jg.add_child(_bolso_no); _bolso_no.position = Vector3(-0.22, 1.15, -0.18); _lixo.append(_bolso_no)
	return _bolso_no
func _avisa_muro(m: Node) -> void:
	while is_instance_valid(m):
		if jg.global_position.z < 115.6: Ilha.aviso.emit("A bolsa ficou lá atrás, no cais."); await seg(5.0)
		await seg(0.3)

# ------------------------------------------------------------------ 3. o rádio
func cena_3() -> void:
	if Ilha.objetivo != "Vá até a casa do faroleiro": objetivo("Vá até a casa do faroleiro")
	Voz.musica("", -8.0, 9.0)
	var casa: Node3D = mundo.nomeados.Casa; var mesa := Node3D.new(); casa.add_child(mesa); _lixo.append(mesa); mesa.position = Vector3(3.36, 1.40, 1.0); gravador(casa, Vector3(-0.52, 1.30, -0.36), 24.0, ["p1"], &"x_p1", func() -> void: Voz.reagir("r_so_frio", 2.0))
	var movel := por("radio_mao", casa, Vector3(3.30, 1.32, 0.62), Vector3(0, -62, 0), true)
	await ate(func() -> bool: return longe(casa.global_position) < 24.0)
	# o rádio chama: dá para ouvir do lado de fora
	mundo.radio_casa(true); var toca := Voz.laco("radio_chama", mesa, 0.0, 7.0); objetivo("Atenda o rádio dentro da casa")
	var i := toque(mesa, Vector3.ZERO, Vector3(0.5, 0.5, 0.7), "Atender o rádio", Callable()); await i.usado; i.queue_free(); Voz.some(toca, 0.15)
	if Voz.fita: Voz.fita = false; Voz.calar() # o diário do Pell para e espera ser ouvido de novo
	# ele já atende com o rádio de mão no bolso: se sair andando, a voz vai com ele
	Ilha.marcar(&"x_atendeu"); movel.visible = false; Voz.som("alca_2", mesa, -8.0, 3.0); Voz.som("radio_chiado", mesa, -9.0, 4.0); await seg(1.2)
	await conversa(["n1", 0.3], _de_onde(mesa)); await conversa(["e3", 0.2]); await conversa(["n2"], _de_onde(mesa)); Voz.som("fita_desliga", _de_onde(mesa), -8.0, 3.0); await seg(0.8)
	Ilha.aviso.emit("Você ficou com o rádio de mão"); Ilha.marcar(&"radio_atendido"); await seg(2.4)
func _de_onde(mesa: Node3D) -> Node3D: return mesa if longe(mesa.global_position) < 6.0 else radio

# ------------------------------------------------------------------ 4. a casa de barcos
func cena_4() -> void:
	mundo.radio_casa(true); objetivo("Pegue o combustível na casa de barcos, perto do cais"); var cb: Node3D = mundo.nomeados.CasaDeBarcos; lata(); _fogao_de_volta()
	await marco(&"galao_na_mao"); Voz.som("alca_4", jg, -6.0); await seg(0.5); await ate(func() -> bool: return Voz.livre()); await conversa(["e4"])
	Ilha.definir_capitulo(5); await seg(1.0); objetivo("Leve o combustível até o gerador, no galpão morro acima")
	await ate(func() -> bool: return longe(cb.global_position) > 9.0 and clima.dentro < 0.2 and Voz.livre()); await seg(1.6); _cantarola()
func _fogao_de_volta() -> void: # as duas primeiras cenas já põem o gravador na mesa; quem volta aqui também precisa dele
	if _da_mesa: _da_mesa = false; gravador(mundo.nomeados.Casa, Vector3(-0.52, 1.30, -0.36), 24.0, ["p1"], &"x_p1")
var _da_mesa := false

## Longe, para os lados da sirene, uma criança cantarola a música que só dois conhecem.
func _cantarola() -> void:
	var n := Node3D.new(); add_child(n); n.global_position = jg.global_position + Vector3(6, 14, -46); await Voz.falar("j5", n, 13.0); n.queue_free(); await seg(1.4); await ate(func() -> bool: return Voz.livre()); await conversa(["e62"])

var _lata: Node3D
func lata() -> void:
	if Ilha.tem(&"x_lata") or is_instance_valid(_lata): return
	_lata = por("lata_june", mundo.nomeados.CasaDeBarcos, Vector3(2.78, 1.30, 0.72), Vector3(0, -112, 0), true); var l := _lata
	var t := toque(l, Vector3(0, 0.08, 0), Vector3(0.34, 0.30, 0.34), "Abrir a lata azul", Callable(), 0.9, func() -> bool: return Voz.livre()); t.atras_nao = true
	t.usado.connect(func() -> void: t.queue_free(); Voz.som("lata", l, 0.0, 3.0); await seg(1.2); await conversa(["e21", 0.6]); await tocar_fita(["k3", "k5", "k4"], l); Ilha.marcar(&"x_lata"))

# ------------------------------------------------------------------ 5. o gerador
func cena_5() -> void:
	lata(); _fogao_de_volta(); var g: Node3D = mundo.nomeados.Galpao; if Ilha.objetivo == "" or not Ilha.objetivo.begins_with("Leve"): objetivo("Leve o combustível até o gerador, no galpão morro acima")
	await ate(func() -> bool: return dentro("galpao") or Ilha.energia); if not Ilha.energia: objetivo("Dê partida no gerador")
	await marco(&"gerador_ligado"); objetivo(""); Ilha.tempestade_alvo = 0.32; await seg(3.0); await conversa(["e5"]); await seg(3.5); await chamada(["n3", 0.8, "e6"]); objetivo("Suba o farol e acenda a lâmpada"); await seg(1.0); await chamada(["n4"]); await seg(1.0)

# ------------------------------------------------------------------ 6. o farol
var _olhou := 0.0
## O gravador do Pell já está lá em cima, ao lado da alavanca, mas mudo: só volta a falar com as pilhas do rádio de mão.
var _muda: Array[Node] = []
func fita_muda() -> void:
	var g := por("toca_fitas", mundo.farol, FITA_DO_ALTO, Vector3(0, 78, 0), true); var i := toque(g, Vector3(0, 0.05, 0), Vector3(0.26, 0.16, 0.34), "Ouvir a fita", func() -> void: Ilha.aviso.emit("As pilhas acabaram."); Voz.reagir("r_pilha", 0.5)); i.atras_nao = true; _muda.append(g)
const FITA_DO_ALTO := Vector3(-0.42, 23.35, -2.22) ## a última fita do Pell, ao lado da alavanca
func cena_6() -> void:
	_fogao_de_volta(); if Ilha.objetivo != "Suba o farol e acenda a lâmpada": objetivo("Suba o farol e acenda a lâmpada")
	gravador(mundo.farol, Vector3(-1.72, 0.80, -1.72), 38.0, ["p2"], &"x_p2")
	await marco(&"lampada_ligada"); await seg(1.2); await conversa(["e7"]); Voz.musica("musica_caixinha", -20.0, 3.0); Ilha.marcar(&"procurar_figura"); await seg(3.0); objetivo("Saia na galeria e olhe para a costa")
	await ate(func() -> bool: return clima.dentro < 0.1 and jg.global_position.y > 43.0); Ilha.marcar(&"na_galeria"); Voz.musica("", -8.0, 6.0); await seg(3.5); objetivo("Olhe para a praia a oeste")
	var fala := [0]
	while true:
		await quadro(); _ver_figura(get_process_delta_time())
		if fala[0] == 0 and _olhou > 0.9: fala[0] = 1; mundo.farol.segura = true; _grita(fala)
		if fala[0] == 2: break
	await _cai_a_capa(); jg.foco = 0.0; mundo.figura_presente = false; Ilha.marcar(&"viu_figura"); mundo.farol.segura = false; chiado(false); Voz.som("radio_estatica", radio, -16.0, 2.0); await seg(1.6); await conversa(["e63"]); await seg(2.0)
func _grita(f: Array) -> void: objetivo(""); await conversa(["e8", 0.5]); chiado(true); await seg(0.5); await conversa(["n5", 0.9, "e9", 1.4]); f[0] = 2

## Não era ninguém. Uma coisa comprida segurava a capa pelo capuz, para que alguém viesse; o facho dói, ela larga e volta para a água.
func _cai_a_capa() -> void:
	var cam := jg.camera; var paciencia := 9.0; var fig: Node3D = mundo.figura
	while paciencia > 0.0 and not (_na_mira and mundo.farol.ilumina(fig.global_position)): paciencia -= get_process_delta_time() * Voz.ritmo; _ver_figura(get_process_delta_time()); await quadro()
	create_tween().tween_property(self, "_aperta", 3.4, 1.2 / Voz.ritmo).set_trans(Tween.TRANS_SINE); await _espera_vendo(1.5); var de := fig.global_position; var f := de - mundo.farol.global_position; f = Vector3(f.x, 0, f.z).normalized(); var l := Vector3(-f.z, 0, f.x)
	var b: Criatura = call("soltar", de + f * 0.95 + l * 0.55, Criatura.PARADA); b.presenca = 0.0; b.apagada = true; b._br = 0.0; b.afunda = 1.5; b.mansa = true; b.ereto = 0.25; b.ereto_alvo = 0.25; b._mp = 1.0
	var topo := func() -> Vector3: return fig.global_transform * Vector3(0, 1.30, 0.02)
	var fim := [false]; _fica_olhando(fim)
	var w := create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT); w.tween_property(b, "afunda", 0.12, 1.5 / Voz.ritmo); w.parallel().tween_property(fig, "position:y", fig.position.y + 0.34, 1.7 / Voz.ritmo).set_delay(0.5 / Voz.ritmo) # ergue a capa vazia, como quem mostra
	var t := 0.0
	while t < 4.4: t += get_process_delta_time() * Voz.ritmo; b.mao_em = topo.call(); fig.rotation.z = sin(t * 2.6) * 0.10; await quadro()
	b.mansa = false; b.furia = 1.0; b.mao_em = null; Voz.som("grito", b, 9.0, 26.0); w = create_tween().set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN); w.tween_property(fig, "position:y", mundo.capa.position.y - 0.30, 0.55 / Voz.ritmo); w.parallel().tween_property(fig, "scale:y", 0.12, 0.6 / Voz.ritmo); w.parallel().tween_property(fig, "rotation:z", 0.0, 0.3 / Voz.ritmo)
	await seg(0.75); b.furia = 0.0; b.destino = Vector3(-142.0, 0, de.z + 6.0); b.rapidez = 6.5; b.modo = Criatura.GUIADA; w = create_tween(); w.tween_property(b, "afunda", 2.2, 2.0 / Voz.ritmo).set_delay(2.2 / Voz.ritmo); fig.visible = false; mundo.capa.visible = true; await seg(4.4); fim[0] = true; b.visible = false; b.modo = Criatura.PARADA; b.afunda = 0.0; b.apagada = false; b.ereto_alvo = 0.0; fig.scale.y = 1.0; fig.position.y = mundo.capa.position.y - 0.36
func _espera_vendo(t: float) -> void:
	while t > 0.0: t -= get_process_delta_time() * Voz.ritmo; _ver_figura(get_process_delta_time()); await quadro()
func _fica_olhando(fim: Array) -> void:
	while not fim[0] and is_inside_tree(): _ver_figura(get_process_delta_time()); await quadro()

## A figura precisa ser vista de verdade: na mira, com o facho em cima.
var _na_mira := false
var _aperta := 8.0 ## quanto ele aperta os olhos; quando a capa se ergue sozinha, não consegue mais desviar
func _ver_figura(dt: float) -> void:
	# só de cima, do lado de fora e sem parede no meio; do chão ela não está lá
	var no_alto := clima.dentro < 0.1 and jg.global_position.y > 43.0; mundo.figura_presente = no_alto or jg.global_position.y > 40.0
	if not no_alto: jg.foco = 0.0; return
	var alvo := mundo.figura.global_position + Vector3(0, 0.7, 0); var cam := jg.camera; var d := (alvo - cam.global_position).normalized(); var na_mira := -cam.global_basis.z.dot(d) > 0.95; var luz := mundo.farol.ilumina(alvo)
	# começa depois do corrimão: ele é vazado, dá para ver por cima e entre as barras
	if na_mira: var r := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(cam.global_position + d * 1.7, alvo, 1)); na_mira = r.is_empty() or r.position.distance_to(alvo) < 3.0
	_na_mira = na_mira; mundo.figura.rotation.x = sin(Ilha.tempo * 1.3) * 0.045 # de pé, mas mole: balança como roupa no varal
	jg.foco = 0.0 if not na_mira else _aperta if luz else 32.0 # aperta os olhos; quando o facho sai, a vista abre
	mundo.brilho_figura.light_energy = move_toward(mundo.brilho_figura.light_energy, 60.0 if luz else 0.0, dt * 90.0)
	if na_mira and luz: _olhou += dt
