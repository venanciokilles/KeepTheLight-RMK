class_name RoteiroAto2
extends RoteiroAto1
## A capa na areia, a primeira perseguição, a fita do galpão e o que sobrou do Pell.

var bicho: Criatura

# ------------------------------------------------------------------ a criatura em cena
var june: June
func soltar(p: Vector3, modo: int) -> Criatura:
	if not is_instance_valid(bicho): bicho = Criatura.criar(self, j, p); bicho.pegou.connect(_pegou)
	bicho.surgir(p, modo); return bicho

## Alcançou: ela se ergue na frente dele (mais alta se a June está no colo, para a menina não tampar), a vista é puxada para o rosto dela, e acabou.
func _pegou() -> void:
	if j._morrendo: return
	if bicho.modo == Criatura.ESCADA and jg.global_position.y - mundo.farol.global_position.y > 21.9: _ergue_perto(mundo.farol.to_global(Vector3(1.62, 22.42, 0.30)) - jg.global_position) # chegou por baixo do piso: sobe antes de pegar
	jg.travado = true; bicho.modo = Criatura.PARADA; bicho.furia = 1.0; bicho.ereto_alvo = 0.95 if is_instance_valid(june) and june.visible and june.proteger else 0.55; bicho.vel = Vector3.ZERO; if bicho.ereto_alvo > 0.9: bicho.ereto = maxf(bicho.ereto, 0.65)
	Voz.calar(); Voz.som("grito", bicho, 2.0, 9.0); jg.tremer(3.0); encara(func() -> Vector3: return bicho.corpo.onde("cabeca"), 0.9, 7.0)
	j.morrer(Ilha.capitulo, 0.95 / Voz.ritmo)

## Põe ela de pé ao lado dele, no lado livre mais perto do pedido: nunca dentro da parede.
func _ergue_perto(lado: Vector3) -> void:
	lado.y = 0.0; lado = lado.normalized() if lado.length() > 0.05 else jg.global_basis.z; var o := jg.global_position + Vector3(0, 1.0, 0); var melhor := lado; var longe_ := -1.0; var torre: Node3D = mundo.farol; var no_alto := jg.global_position.y - torre.global_position.y > 21.9; var e := get_world_3d().direct_space_state
	for a: float in [0.0, 0.5, -0.5, 1.0, -1.0, 1.6, -1.6, 2.3, -2.3, PI]:
		var d := lado.rotated(Vector3.UP, a); var q := PhysicsRayQueryParameters3D.create(o, o + d * 2.0, 1); q.exclude = [jg.get_rid()]; var r := e.intersect_ray(q); var L: float = 2.0 if r.is_empty() else o.distance_to(r.position)
		if no_alto: var pe := torre.to_local(jg.global_position + d * 1.15); var raio := Vector2(pe.x, pe.z).length(); L = minf(L, 1.95 - maxf(1.85 - raio, 0.0) - maxf(raio - 2.45, 0.0)) # lá em cima, nem dentro da lente nem no vidro
		if L > longe_ + 0.05: longe_ = L; melhor = d
		if L >= (1.95 if no_alto else 2.0): break
	bicho.surgir(jg.global_position + melhor * (1.15 if no_alto else clampf(longe_ - 0.45, 0.9, 1.5)), Criatura.PARADA); bicho.piso = jg.global_position.y; bicho.global_position.y = bicho.piso; bicho._y = INF

## Parede e telhado não seguram ela. Quem se esconde ouve a porta, a madeira, e depois não ouve mais nada.
func _acha_escondido(b: Criatura, livre: String) -> void:
	var t := 0.0; var bateu := 0; var perto := INF
	while is_instance_valid(b) and b.modo in [Criatura.CACA, Criatura.SAI_DO_MAR]:
		await quadro(); if j._morrendo or not is_instance_valid(b) or b.modo != Criatura.CACA: continue
		var dt := get_process_delta_time(); var D := b.dist(); var dentro := clima.dentro > 0.7 and clima.tipo_teto != livre; var ocupado: bool = clima.dentro > 0.5 and is_instance_valid(jg.alvo) and jg._seg > 0.05
		var quieto: bool = Vector2(jg.velocity.x, jg.velocity.z).length() < 0.6 and D < 9.0 and D > perto - 0.4 and not ocupado # parado e ela não chega: há alguma coisa no meio
		perto = minf(perto, D) if D < 9.0 else INF; if not quieto and not dentro: perto = D
		if ocupado: continue
		t = t + dt if dentro or quieto else maxf(t - dt * 0.7, 0.0)
		if t < 0.5: bateu = 0
		if bateu == 0 and t > 3.0: bateu = 1; Voz.som("porta_bate", b, -1.0, 9.0, 0.8); jg.tremer(0.6); Ilha.aviso.emit("Aqui não adianta se esconder. Ela abre portas.")
		elif bateu == 1 and t > 6.0: bateu = 2; Voz.som("porta_bate", b, 2.0, 10.0, 0.7); Voz.som("garganta", b, 4.0, 9.0); jg.tremer(1.0)
		elif t > 9.0:
			_ergue_perto(jg.camera.global_basis.z); _pegou(); return

## Puxa a vista até um ponto, sem soltar de repente. Só com o jogador travado.
func encara(p: Callable, dura: float, forca := 3.0) -> void:
	var t := 0.0
	while t < dura / Voz.ritmo:
		var dt := get_process_delta_time(); t += dt; var d: Vector3 = (p.call() as Vector3) - jg.camera.global_position; var susto := forca > 5.0; var k := 1.0 - exp(-dt * forca * (1.0 if susto else smoothstep(0.0, 0.35, t)))
		var teto := INF if susto else 2.7 * dt # arranca macio e nunca roda mais que uns 155 graus por segundo; só o susto é seco
		jg.rotation.y += clampf(wrapf(atan2(-d.x, -d.z) - jg.rotation.y, -PI, PI) * k, -teto, teto); jg.camera.rotation.x = lerpf(jg.camera.rotation.x, clampf(atan2(d.y, Vector2(d.x, d.z).length()), -1.2, 1.2), k); await quadro()

## Alguém parado para sempre. Devolve o corpo para a cena acertar a pose.
func gente(modelo: String, pai: Node3D, pos: Vector3, giro: float) -> Corpo:
	var c := Corpo.new(); pai.add_child(c); c.position = pos; c.rotation.y = giro; c.montar(modelo); if pai != self: _lixo.append(c)
	return c

# ------------------------------------------------------------------ 7. a capa
func cena_7() -> void:
	var praia := mundo.capa.global_position
	if j.volta_em == "perseguicao": # morreu correndo: volta à areia, com a capa na mão
		prende = true; Ilha.marcar(&"capa_na_mao"); mundo.energia_ja(false, false); colocar(Vector3(praia.x + 1.6, praia.y + 0.3, praia.z), PI / 2); await seg(1.2); await _corre(); return
	if j.volta_em == "ladeira": # já tinha subido da praia: recomeça no alto, com ela saindo da areia
		Ilha.marcar(&"capa_na_mao"); mundo.energia_ja(false, false); colocar(Vector3(LADEIRA.x, Ilha.altura(LADEIRA.x, LADEIRA.y) + 0.4, LADEIRA.y), -1.95); await _cacada(soltar(Vector3(-74.0, 0, 8.0), Criatura.PARADA), true); return
	objetivo("Desça até a praia oeste"); await ate(func() -> bool: return longe(praia) < 34.0); Voz.musica("musica_tensao", -19.0, 9.0)
	var i := toque(mundo.capa, Vector3(0, 0.10, 0), Vector3(1.1, 0.5, 1.1), "Pegar a capa", Callable(), 1.0); i.alcance = 2.6; await i.usado; i.queue_free()
	jg.travado = true; objetivo(""); Voz.musica("", -8.0, 2.5); Voz.som("casaco_1", jg, -3.0); var m := por("capa_aberta", jg.camera, Vector3(-0.17, -1.15, -0.80), Vector3(66, 6, 9)); m.scale = Vector3.ONE * 0.72; for b: StaticBody3D in m.find_children("*", "StaticBody3D", true, false): b.collision_layer = 0
	for g: GeometryInstance3D in m.find_children("*", "GeometryInstance3D", true, false): g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	Ilha.marcar(&"capa_na_mao"); var w := create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT); w.tween_property(m, "position:y", -0.30, 1.1); w.parallel().tween_property(jg.camera, "rotation:x", -0.16, 1.1)
	var gola := Marker3D.new(); m.add_child(gola); gola.position = Vector3(-0.115, 0.47, 0.03); jg.mao_no = gola; jg.segurando_mao = 1.0 # a mão livre segura a capa pelo ombro
	await seg(1.6); jg.vista_solta = true; await conversa(["e10", 1.0, "e23"]); Voz.calar_mundo(0.75, 2.0); await seg(2.2)
	# a ilha inteira apaga; por um instante, só a lanterna
	Voz.som("apagao", null, -2.0); mundo.apagar_tudo(); await seg(1.0); w = create_tween(); w.tween_property(m, "position:y", -1.1, 0.9); await seg(0.5); jg.segurando_mao = 0.0; await seg(0.9); jg.mao_no = null; jg.mao_fixa = Vector3.INF; jg.mao_dada = Vector3.INF; m.queue_free()
	await _corre()

## Longe, na água, uma luz pequena sobe. Depois o resto.
const LADEIRA := Vector2(-44, 5)
func _corre() -> void:
	prende = true; jg.travado = true; jg.vista_solta = false; jg.foco = 36.0; var p := mundo.capa.global_position; var x := p.x - 6.0
	while x > -150.0 and Ilha.altura(x, p.z + 3.0) > 0.15: x -= 1.0
	var b := soltar(Vector3(x, 0, p.z + 3.0), Criatura.PARADA); b.presenca = 0.0; b.afunda = 2.6; Voz.som("emerge", b, 5.0, 16.0); encara(func() -> Vector3: return b.corpo.onde("cabeca"), 4.4, 1.9)
	await seg(0.6); var w := create_tween(); w.tween_property(b, "afunda", 0.0, 2.4).set_trans(Tween.TRANS_SINE); b.ereto_alvo = 1.0; await seg(2.0); b.presenca = 1.0; Voz.calar_mundo(0.0, 1.2); await seg(1.0); b.ereto_alvo = 0.0; b.furia = 1.0; Voz.som("grito", b, 4.0, 14.0); jg.tremer(1.6); await seg(0.8); b.furia = 0.0; jg.foco = 0.0
	await _cacada(b, false)

func _cacada(b: Criatura, no_alto: bool) -> void:
	var p := mundo.capa.global_position; j.volta_em = "ladeira" if no_alto else "perseguicao"; prende = false; if not j._morrendo: jg.travado = false
	jg.folego = 1.0; jg.cansado = false; objetivo("CORRA. Volte ao galpão e religue o gerador"); Voz.musica("musica_perseguicao", -9.0, 0.8); Voz.falar("e11"); b.ritmo = 0.74 * pow(0.93, j.mortes); b.presenca = 1.0; b.aperta = 20.0 + 5.0 * j.mortes
	if not no_alto: b.modo = Criatura.SAI_DO_MAR; b.destino = p; b.rapidez = 2.2
	get_tree().create_timer(5.0 / Voz.ritmo, false).timeout.connect(func() -> void: Ilha.aviso.emit("A lanterna atrasa a criatura"))
	b.larga_com_luz = true; await seg(3.0); b.modo = Criatura.CACA; _acha_escondido(b, "galpao")
	var g: Node3D = mundo.nomeados.Galpao; await ate(func() -> bool: return Ilha.energia or (not no_alto and jg.global_position.x > LADEIRA.x + 2.0))
	if not Ilha.energia: j.volta_em = "ladeira"; await ate(func() -> bool: return Ilha.energia)
	b.modo = Criatura.PARADA; Ilha.marcar(&"perseguicao1"); j.volta_em = ""
	# a luz volta: as portas batem com o vento e ela larga
	jg.tremer(0.8); mundo.portas_galpao(false, 0.22); Voz.som("porta_bate", g, -1.0, 8.0); mundo.farol.ligar(true); objetivo(""); b.furia = 1.0; Voz.som("grito", b, 1.0, 10.0); await seg(0.45); b.surgir(g.to_global(Vector3(0.4, 0, 5.2)), Criatura.PARADA); await seg(0.4); b.furia = 0.0; b.destino = g.to_global(Vector3(16, 0, 34)); b.modo = Criatura.RECUA; Voz.musica("", -8.0, 5.0); await seg(3.2)
	await conversa(["e18"]); await seg(1.2)

# ------------------------------------------------------------------ 8. a fita do galpão
func cena_8() -> void:
	var g: Node3D = mundo.nomeados.Galpao; var solto := not mundo.galpao_fechado
	if j.volta_em != "antena":
		await _cai_da_prateleira(g); objetivo("Alguma coisa caiu na bancada do galpão"); await marco(&"fita_galpao_ouvida"); em_cena = true; await seg(1.0); await conversa(["e24"]); _nora_pede()
	else: solto = true
	j.volta_em = "antena"; objetivo("Vá até a antena, no leste. Fique perto da luz"); _senta_pell(mundo.nomeados.Antena)
	if not solto: var i := toque(g, Vector3(0, 1.1, 2.24), Vector3(2.4, 2.0, 0.3), "Abrir as portas", Callable(), 0.7); await i.usado; i.queue_free(); Voz.som("porta", g, 0.0, 5.0); mundo.portas_galpao(true, 1.4)
	else: mundo.portas_galpao(true, 0.05)
	Voz.musica("musica_tensao", -17.0, 8.0); await ate(func() -> bool: return longe(g.global_position) > 17.0); Ilha.tempestade_alvo = 0.60
	var b := soltar(_atras(26.0), Criatura.RONDA); b.presenca = 0.7; b.ritmo = 0.9; Voz.fontes["???"] = b
	var alvo: Vector3 = mundo.nomeados.Antena.global_position; var dito := 0
	while longe(alvo) > 16.0:
		await quadro(); var x := jg.global_position.x
		if dito == 0 and x > 14.0 and Voz.livre(): dito = 1; chamada(["n10"])
		elif dito == 1 and x > 46.0: dito = 2; Ilha.abalar_rede(0.9); Voz.som("trovao_perto", null, -4.0); jg.tremer(0.5); _atravessa(b) # um tranco na rede: os postes somem e voltam, e ela passa na frente
		elif dito == 2 and x > 58.0 and Voz.livre(): dito = 3; Voz.falar("c3", b, 6.0)
	b.modo = Criatura.RECUA; b.destino = jg.global_position + (b.global_position - jg.global_position).normalized() * 70.0; j.volta_em = ""; Voz.musica("", -8.0, 6.0)

## Estava em cima da prateleira, onde ninguém olha. A pancada das portas derrubou.
func _cai_da_prateleira(g: Node3D) -> void:
	var n := gravador(g, Vector3(-0.50, 1.05, -1.62), 188.0, ["p3"], &"fita_galpao_ouvida"); var fim := n.transform; var t: Interagivel = n.get_child(-1); var camada := t.collision_layer; t.collision_layer = 0
	n.position = fim.origin + Vector3(0.05, 0.95, -0.05); n.rotation.x += 0.5; var w := create_tween(); w.tween_property(n, "position", fim.origin, 0.42 / Voz.ritmo).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN); w.parallel().tween_property(n, "rotation", fim.basis.get_euler() + Vector3(0, 0, 0.35), 0.42 / Voz.ritmo); await w.finished
	Voz.som("lata", n, 1.0, 5.0, 0.8); Voz.som("porta_bate", n, -14.0, 5.0, 1.6); w = create_tween(); w.tween_property(n, "position", fim.origin + Vector3(0, 0.05, 0.02), 0.08 / Voz.ritmo); w.tween_property(n, "transform", fim, 0.12 / Voz.ritmo); await w.finished; t.collision_layer = camada; await seg(0.5)

## Ela chama no rádio enquanto ele já vai abrindo a porta.
func _nora_pede() -> void: em_cena = true; await seg(1.8); await chamada(["n6"]); em_cena = false

## Enquanto os postes piscam, ela cruza o caminho, de um escuro para o outro.
func _atravessa(b: Criatura) -> void:
	await seg(0.35); if b.modo != Criatura.RONDA: return
	var f := -jg.global_basis.z; f = Vector3(f.x, 0, f.z).normalized(); var l := Vector3(-f.z, 0, f.x); var c := jg.global_position + f * 12.5; b.surgir(c - l * 8.0, Criatura.GUIADA); b.destino = c + l * 15.0 + f * 3.0; b.rapidez = 5.4; b.vel = l * 5.0; Voz.som("garganta", b, 3.0, 9.0); await seg(4.2); if b.modo == Criatura.GUIADA: b.modo = Criatura.RONDA

## Um ponto no escuro, atrás de quem anda.
func _atras(d: float) -> Vector3: var f := -jg.global_basis.z; return jg.global_position - Vector3(f.x, 0, f.z).normalized().rotated(Vector3.UP, 0.5) * d

# ------------------------------------------------------------------ 9. a antena
var pell: Corpo
var _no_colo := Vector3.ZERO
var _fita_do_pell: Node3D
func cena_9() -> void:
	var a: Node3D = mundo.nomeados.Antena; if not is_instance_valid(pell): _senta_pell(a)
	if not is_instance_valid(_fita_do_pell): _fita_do_pell = gravador(pell, _no_colo, 170.0, ["p50", "p6"], &"fita_pell", Callable(), false)
	por("machado", a, Vector3(1.35, 0.20, 1.55), Vector3(0, 40, 0), true)
	if j.volta_em == "chave": Ilha.marcar(&"fita_pell"); await _chave_do_pell(); return
	if Ilha.objetivo == "": objetivo("Vá até a antena, no leste. Fique perto da luz")
	await ate(func() -> bool: return longe(a.global_position) < 11.0 and olhando(a.global_position + Vector3(0, 0.6, 0), 0.8)); em_cena = true; objetivo(""); await conversa(["e12", 1.6]); chiado(true); await seg(0.8); await conversa(["n7"]); await seg(0.4); chiado(false); Voz.calar_mundo(0.85, 0.5); await seg(1.8)
	# o rádio está mudo. A voz vem de trás, e atrás não tem ninguém
	var n := Node3D.new(); add_child(n); var f := jg.camera.global_basis.z; n.global_position = jg.camera.global_position + Vector3(f.x, 0, f.z).normalized() * 1.3; await Voz.falar("c1", n, 3.0); n.queue_free(); await seg(1.0); Voz.calar_mundo(0.0, 4.0); await seg(1.2); em_cena = false
	objetivo("Ouça o gravador no colo do Pell"); await ate(func() -> bool: return Ilha.tem(&"fita_pell")); j.volta_em = "chave"; objetivo(""); await seg(1.5); await conversa(["e47", 0.8]); await _chave_do_pell()
func _chave_do_pell() -> void:
	objetivo("Pegue a chave no casaco do Pell")
	var i := toque(pell, Vector3(0.10, 0.62, 0.22), Vector3(0.6, 0.5, 0.5), "Pegar a chave", Callable(), 1.6); i.alcance = 2.4; await i.usado; i.queue_free(); Voz.som("chave_velha", jg, -2.0); Voz.som("casaco_1", pell, -8.0); Ilha.marcar(&"chave_na_mao"); Ilha.aviso.emit("Você pegou a chave da casa da sirene"); await seg(2.0)

## Sentado contra o concreto há semanas, com a neve em cima e o gravador no colo.
func _senta_pell(a: Node3D) -> void:
	var c := gente("pell", a, Vector3(-0.15, 0, 1.13), 0.10); pell = c; c.piscar = false; var chao := c.to_local(Vector3(c.global_position.x, Ilha.altura(c.global_position.x, c.global_position.z), c.global_position.z)).y; c.raiz = Vector3(0, chao + 0.13 - c.rest("quadril").y, 0)
	c.gira("quadril", Vector3(-14, 0, 3)); c.gira("coluna", Vector3(9, 0, 4)); c.gira("peito", Vector3(15, 4, 3)); c.gira("pescoco", Vector3(20, 8, 5)); c.gira("cabeca", Vector3(22, 10, 9)); c.aplicar()
	c.alcanca("coxa.E", "canela.E", "pe.E", Vector3(0.20, chao + 0.10, 0.86), Vector3(0.3, 1, 0.2)); c.alcanca("coxa.D", "canela.D", "pe.D", Vector3(-0.16, chao + 0.10, 0.62), Vector3(-0.3, 1, 0.2))
	c.alcanca("braco.E", "antebraco.E", "mao.E", Vector3(0.24, chao + 0.30, 0.30), Vector3(1, -0.2, -0.6)); c.alcanca("braco.D", "antebraco.D", "mao.D", Vector3(-0.40, chao + 0.07, 0.12), Vector3(-1, 0.2, -0.6)); c.aplicar()
	for l: String in ["E", "D"]: c.firma("pe." + l, Quaternion.from_euler(Vector3(-0.95, (0.45 if l == "E" else -0.5), 0))); c.dedos(l, 0.35)
	c.mao_para("E", Vector3(-0.5, -0.35, 0.8), Vector3(0, -1, -0.2)); c.mao_para("D", Vector3(-0.3, -0.1, 0.9), Vector3(0.4, 0.9, 0)); c.forma("pisca", 0.92); c.forma("fala", 0.18); c.aplicar()
	for g in c.malhas: for s in g.get_surface_override_material_count():
		var m := g.get_active_material(s); if m is ShaderMaterial and (m as ShaderMaterial).get_shader_parameter("carne") != null: var n: ShaderMaterial = m.duplicate(); n.set_shader_parameter("matiz", Color(0.62, 0.70, 0.76)); n.set_shader_parameter("corado", 0.0); n.set_shader_parameter("carne", 0.0); n.set_shader_parameter("neve_topo", 0.85); g.set_surface_override_material(s, n)
	_no_colo = Vector3(0.05, chao + 0.27, 0.20)
