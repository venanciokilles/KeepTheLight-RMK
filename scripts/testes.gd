extends Node
## Ferramentas de conferência. Fotos: godot --path . -- foto <pasta> [nome ...]   Trajeto: godot --headless --fixed-fps 60 --path . -- trajeto

const FOTOS := {
	# nome: [posição, alvo, capítulo, luz acesa, espera extra]
	"cais": [Vector3(0.3, 3.35, 139), Vector3(2, 9, 60), 2, false],
	"cais_mar": [Vector3(-0.6, 3.35, 138), Vector3(8, 0.5, 150), 2, false],
	"casa": [Vector3(8, 10.9, 74), Vector3(19, 11, 62), 3, false],
	"casa_dentro": [Vector3(16.6, 11.15, 64.0), Vector3(21.5, 10.4, 61.0), 3, false],
	"barcos": [Vector3(-13, 4.2, 97), Vector3(-21, 3.6, 107), 4, false],
	"barcos_dentro": [Vector3(-20, 4.1, 111), Vector3(-23.6, 3.2, 106), 4, false],
	"galpao": [Vector3(-7, 16.0, 37), Vector3(-17, 15.7, 33), 5, false],
	"galpao_dentro": [Vector3(-15.0, 16.1, 33.4), Vector3(-19, 15.4, 32), 5, false],
	"trilha": [Vector3(4.6, 11.6, 60), Vector3(-1, 13, 44), 6, true],
	"farol": [Vector3(14, 21.0, 24), Vector3(4, 33, -8), 6, true],
	"farol_dentro": [Vector3(3.2, 23.2, -5.2), Vector3(6, 25, -11), 6, true],
	"lampada": [Vector3(5.7, 45.5, -9.5), Vector3(4, 45.2, -8), 6, true],
	"galeria": [Vector3(0.3, 45.6, -7.2), Vector3(-101, 6, 14), 6, true],
	"cerca": [Vector3(-46, 13.7, 5), Vector3(-90, 3, 12), 7, true],
	"praia": [Vector3(-93, 2.9, 20), Vector3(-108, 1.0, 13), 7, true],
	"antena": [Vector3(74, 14.8, -8), Vector3(88, 13, -20), 9, true],
	"cemiterio": [Vector3(52, 16.2, 12), Vector3(60, 14.6, 2), 9, true],
	"sirene": [Vector3(4, 12.6, -77), Vector3(-2, 12, -88), 10, true],
	"tregua": [Vector3(3, 14.8, 37), Vector3(12, 9, 72), 11, true],
	"auge": [Vector3(12, 20.5, 20), Vector3(4, 34, -8), 12, true],
	"auge_mar": [Vector3(-90, 5.5, 26), Vector3(-130, 1, 5), 12, true],
	"auge_galeria": [Vector3(6.5, 45.6, -4.7), Vector3(40, 20, 120), 12, true],
}

func _ready() -> void:
	var a := OS.get_cmdline_user_args(); var j: Node = get_parent()
	if a.has("lugares"): _lugares(j, a[a.find("lugares") + 1]); return
	if a.has("foto"): _fotos(j, a.slice(a.find("foto") + 1))
	else: _trajeto(j)

func _fotos(j: Node, a: PackedStringArray) -> void:
	var pasta := a[0]; var nomes: Array = Array(a.slice(1)) if a.size() > 1 else FOTOS.keys(); j.tela.preto = 0.0; j.jogador.travado = true; j.jogador.set_physics_process(false)
	RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true)
	if a.has("achados"): await _fotos_achados(j, pasta); return
	for n: String in nomes:
		var f: Array = FOTOS[n]; Ilha.tempestade = Ilha.TEMPESTADE[f[2]]; Ilha.tempestade_alvo = Ilha.tempestade; Ilha.capitulo = 0
		Ilha.energia = f[3]; for p in j.mundo.postes: p.alvo = 1.0 if f[3] else 0.0; p.ligado = p.alvo
		if j.mundo.farol.acesa != f[3]: j.mundo.farol.ligar(f[3])
		if f[3]: j.mundo.farol.forca = 1.0
		if n in ["cerca", "praia"]: j.mundo.farol.direcao = j.mundo.farol.angulo_cerca() - 0.03; j.mundo.capa.visible = true
		if n == "galeria": j.mundo.farol.direcao = j.mundo.farol.angulo_cerca() - 0.03; j.mundo.figura.visible = true
		if n == "farol" or n == "auge": j.mundo.farol.direcao = 1.0
		if n == "casa": j.mundo.portas.casa.rotation_degrees.y = 70.0
		var jg: Jogador = j.jogador; jg.global_position = f[0] - Vector3(0, Jogador.ALTURA_OLHO, 0); var d: Vector3 = f[1] - f[0]; jg.rotation.y = atan2(-d.x, -d.z); jg.camera.rotation.x = atan2(d.y, Vector2(d.x, d.z).length()); jg.camera.position = Vector3(0, Jogador.ALTURA_OLHO, 0)
		for i in 60: await get_tree().process_frame
		if n.begins_with("auge"): j.clima.cair_raio(230.0, atan2(d.x, d.z) + 0.25); await get_tree().process_frame; await get_tree().process_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_jpg("%s/%s.jpg" % [pasta, n], 0.9)
		var vp := get_viewport().get_viewport_rid(); print("FOTO %s  gpu %.1f ms  cpu %.1f ms  proc %.1f fis %.1f  tri %d  chamadas %d" % [n, RenderingServer.viewport_get_measured_render_time_gpu(vp), RenderingServer.viewport_get_measured_render_time_cpu(vp), Performance.get_monitor(Performance.TIME_PROCESS) * 1000, Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)])
	get_tree().quit()

# ------------------------------------------------------------------ anda sozinho pela ilha e confere a trava da história
func _ok(nome: String, v: bool) -> void: print(("OK    " if v else "FALHA ") + nome)

func _ir(j: Node, pts: Array, corre := false, lim := 60.0) -> bool:
	var jg: Jogador = j.jogador; jg.piloto_corre = corre
	for p: Vector2 in pts:
		var t := 0.0
		while Vector2(jg.global_position.x, jg.global_position.z).distance_to(p) > 0.45:
			var d := p - Vector2(jg.global_position.x, jg.global_position.z); jg.piloto = Vector3(d.x, 0, d.y).normalized(); await get_tree().physics_frame; t += 1.0 / 60.0
			if t > lim:
				var com := []
				for i in jg.get_slide_collision_count(): var c := jg.get_slide_collision(i); com.append("%s n=%s" % [(c.get_collider() as Node).get_path(), c.get_normal()])
				print("   travou em ", jg.global_position, " indo para ", p, " contra ", com); jg.piloto = Vector3.ZERO; return false
	jg.piloto = Vector3.ZERO; return true

const TRILHA := {
	"casa": [Vector2(0, 112), Vector2(1.2, 104), Vector2(10, 88), Vector2(12, 74), Vector2(16.6, 69.2)],
	"barcos": [Vector2(12, 74), Vector2(10, 88), Vector2(3, 104), Vector2(-2, 111), Vector2(-9, 111), Vector2(-15, 102.5), Vector2(-18.95, 101.5)],
	"galpao": [Vector2(-15, 102.5), Vector2(-9, 111), Vector2(-2, 111), Vector2(3, 104), Vector2(10, 88), Vector2(12, 74), Vector2(4, 58), Vector2(-6, 46), Vector2(-10.5, 34)],
	"farol": [Vector2(-10.5, 34), Vector2(-6, 46), Vector2(4, 34), Vector2(9, 18), Vector2(4, 1)],
	"antena": [Vector2(4, 1), Vector2(9, 18), Vector2(24, 8), Vector2(42, 7), Vector2(58, 8), Vector2(70, -3), Vector2(80, -12)],
	"sirene": [Vector2(4, 1), Vector2(-4, -1), Vector2(-9, -5), Vector2(-12, -24), Vector2(-5, -46), Vector2(2, -66), Vector2(-2, -81), Vector2(-2, -84.3)],
	"praia": [Vector2(4, 34), Vector2(-10, 22), Vector2(-28, 12), Vector2(-44, 5), Vector2(-60, 4), Vector2(-72, 7), Vector2(-82, 15), Vector2(-92, 12), Vector2(-101, 15.5)],
}

func _em(j: Node, x: float, z: float) -> void: (j.jogador as Jogador).global_position = Vector3(x, Ilha.altura(x, z) + 0.4, z); (j.jogador as Jogador).velocity = Vector3.ZERO; await _esperar(20)
func _esperar(n: int) -> void: for i in n: await get_tree().physics_frame
func _olhar(j: Node, p: Vector3) -> void: var jg: Jogador = j.jogador; var d := p - jg.camera.global_position; jg.rotation.y = atan2(-d.x, -d.z); jg.camera.rotation.x = atan2(d.y, Vector2(d.x, d.z).length())

func _trajeto(j: Node) -> void:
	var jg: Jogador = j.jogador; var m: Mundo = j.mundo; var a := OS.get_cmdline_user_args(); var qual: String = a[a.find("trajeto") + 1]; jg.travado = true; j.tela.preto = 0.0; await _esperar(30)
	match qual:
		"inicio":
			_ok("começa em pé no cais", jg.is_on_floor() and jg.global_position.y > 1.5)
			_ok("capa e figura escondidas", not m.capa.visible and not m.figura.visible); _ok("gerador e lâmpada travados", not Ilha.liberado(&"gerador") and not Ilha.liberado(&"interruptor")); _ok("casa da sirene trancada", m.portas.sirene.trancada)
			_ok("cais -> casa", await _ir(j, TRILHA.casa)); m.portas.casa._usar(); await _esperar(80); _ok("entra na casa", await _ir(j, [Vector2(16.6, 66), Vector2(16.6, 63.2)])); await _roteiro(j, 3, Vector3(16.6, 9.7, 63.2)); _ok("o rádio da casa chama", await _usa(j, "Atender o rádio")); _ok("casa abre o próximo objetivo", await _ate(func() -> bool: return Ilha.capitulo == 4, 30.0)); await _esperar(30); print("   objetivo: ", Ilha.objetivo); jg.travado = true
			_olhar(j, m.portas.casa.to_global(Vector3(0.5, 1.2, 0))); await _esperar(5); _ok("sai da casa", await _ir(j, [Vector2(16.6, 66), Vector2(16.6, 69.5)]))
			_ok("casa -> casa de barcos", await _ir(j, TRILHA.barcos, true)); _ok("entra na casa de barcos", await _ir(j, [Vector2(-18.95, 105), Vector2(-21, 106.6), Vector2(-22.4, 106.6)])); _olhar(j, m.galao.global_position + Vector3(0, 0.2, 0)); await _esperar(8); _ok("mira o combustível", jg.alvo != null and jg.alvo.texto.begins_with("Pegar")); if jg.alvo: jg.alvo.usar()
			_ok("combustível na mão", await _ate(func() -> bool: return Ilha.tem(&"galao_na_mao") and not m.galao.visible and Ilha.capitulo == 5, 40.0))
		"subida":
			Ilha.definir_capitulo(4, true); Ilha.marcar(&"galao_na_mao"); await _em(j, -18.95, 101); _ok("casa de barcos -> galpão", await _ir(j, TRILHA.galpao, true)); _ok("entra no galpão", await _ir(j, [Vector2(-13, 33.2), Vector2(-15.0, 33.0)])); _olhar(j, m.nomeados.Galpao.to_global(Vector3(1.15, 0.6, 0.35))); await _esperar(8); _ok("mira o gerador", jg.alvo != null and jg.alvo.segurar > 1.0); if jg.alvo: jg.alvo.usar()
			await _esperar(900); _ok("postes acesos", m.postes.all(func(p: Dictionary) -> bool: return p.ligado > 0.99)); _ok("galpão -> farol", await _ir(j, TRILHA.farol, true))
		"farol":
			Ilha.definir_capitulo(5, true); Ilha.marcar(&"galao_na_mao"); m._ligar_gerador(); await _em(j, 4, 1.5); m.portas.farol._usar(); await _esperar(90); _ok("entra no farol", await _ir(j, [Vector2(4, -2.5), Vector2(4, -5.8)]))
			await _roteiro(j, 6, Vector3(4, 21.7, -2.2)); _ok("a escada está livre", await _ir(j, [Vector2(4, -5.8)]))
			var pts := []; for i in range(0, 1832, 12): var z := 22.4 * i / 1832.0; var r := 3.85 - 1.25 * pow(z / 22.4, 0.85) - 0.62; var g := deg_to_rad(-42.0 + i); pts.append(Vector2(4 + r * cos(g), -8 - r * sin(g)))
			for g: Array in [[8, 1.95], [30, 1.8], [60, 1.7], [82, 1.55]]: pts.append(Vector2(4 + g[1] * cos(deg_to_rad(g[0])), -8 - g[1] * sin(deg_to_rad(g[0]))))
			_ok("sobe a escada", await _ir(j, pts)); print("   altura ", jg.global_position.y); _olhar(j, m.farol.to_global(Vector3(-0.05, 23.12, -2.1))); await _esperar(8); _ok("mira o interruptor", jg.alvo != null and jg.alvo.texto.begins_with("Ligar")); if jg.alvo: jg.alvo.usar()
			await _esperar(240); _ok("lâmpada acesa", m.farol.forca > 0.8); pts = []; for g: Array in [[110, 1.6], [140, 1.75], [165, 1.9], [168.7, 2.9], [168.7, 3.6]]: pts.append(Vector2(4 + g[1] * cos(deg_to_rad(g[0])), -8 - g[1] * sin(deg_to_rad(g[0]))))
			_ok("sai na galeria", await _ir(j, pts)); await _ate(func() -> bool: return Ilha.objetivo.begins_with("Olhe"), 20.0); print("   objetivo: ", Ilha.objetivo); _ok("figura aparece", await _ate(func() -> bool: return m.figura_presente and not m.capa.visible, 3.0))
			var t := 0; while not Ilha.tem(&"viu_figura") and t < 3600: _olhar(j, m.figura.global_position + Vector3(0, 0.7, 0)); await get_tree().physics_frame; t += 1
			_ok("viu a figura; só resta a capa (%.0f s)" % (t / 60.0), Ilha.tem(&"viu_figura") and m.capa.visible and not m.figura.visible); print("   objetivo: ", Ilha.objetivo)
		"leste":
			await _em(j, 4, 1); _ok("farol -> cemitério -> antena", await _ir(j, TRILHA.antena, true)); await _em(j, 4, 1); _ok("farol -> casa da sirene", await _ir(j, TRILHA.sirene, true)); _olhar(j, m.portas.sirene.to_global(Vector3(0.5, 1.1, 0))); await _esperar(8); _ok("porta da sirene responde", jg.alvo != null); if jg.alvo: jg.alvo.usar()
			await _esperar(60); _ok("continua trancada", not m.portas.sirene.aberta)
		"oeste":
			await _em(j, 9, 18); _ok("trilha -> cerca -> praia", await _ir(j, TRILHA.praia, true)); print("   na praia ", jg.global_position)
			for d: Vector2 in [Vector2(-175, 14), Vector2(-101, 60)]: await _ir(j, [d], true, 25.0); print("   limite do mar em ", jg.global_position)
			_ok("não se afoga nem foge da ilha", jg.global_position.y > -2.0 and jg.global_position.length() < 150.0)
		"fim_1", "fim_2", "fim_3":
			var n := int(qual.right(1)); j.volta_em = "final%d" % n; await _roteiro(j, 12, Vector3.INF)
			if n == 1: _ok("a capa vazia fica no chão", await _ate(func() -> bool: return _acha("A capa dela") != null, 90.0)); _acha("A capa dela").usar()
			_ok("o final %d chega ao fim" % n, await _ate(func() -> bool: return Ilha.finais.has(n), 150.0)); _ok("ninguém morreu no caminho", j.mortes == 0); await _esperar(120)
		"larga": # volta ao menu no meio de cada espera
			for c: Array in [[1, ""], [2, ""], [6, ""], [7, "perseguicao"], [10, ""], [11, "fuga"], [12, "escolha"], [12, "final1"], [12, "final2"], [12, "cais3"]]:
				j.volta_em = c[1]; await _roteiro(j, c[0], Vector3.INF); await _esperar(90); var velho: Node = j.roteiro; j.remove_child(velho); await _esperar(20); velho.free(); j.roteiro = null; await _esperar(10); _ok("larga a cena %d %s sem travar" % c, true)
		"escolha": # quem não decide é alcançado, e volta para a escolha
			j.volta_em = "escolha"; await _roteiro(j, 12, Vector3.INF); await _esperar(60); for t: String in ["QUEIMAR", "APAGAR", "LARGAR"]: _ok("dá para " + t, _acha(t) != null)
			_ok("três saídas e nenhuma obrigatória; parado, ela chega", await _ate(func() -> bool: return j._morrendo, 40.0)); _ok("volta para a escolha", j.volta_em == "escolha")
		"textos":
			TranslationServer.set_locale("en"); var tx: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://mundo/textos.json")); var falta := []
			for f in ["tela", "porta", "mundo", "roteiro_ato1", "roteiro_ato2", "roteiro_ato3", "roteiro_ato4"]:
				var rb := RegEx.create_from_string("(?:_botao|_chave|toque)\\([^\"\\n]{0,200}?\"([^\"]+)\"|texto = \"([^\"]+)\""); for a3 in rb.search_all(FileAccess.get_file_as_string("res://scripts/%s.gd" % f)): var tb := a3.get_string(1) + a3.get_string(2); if not tx.has(tb): falta.append(tb)
			for f in ["ilha", "tela", "jogo", "mundo", "porta", "reacoes", "roteiro", "roteiro_ato1", "roteiro_ato2", "roteiro_ato3", "roteiro_ato4"]:
				var re := RegEx.create_from_string("(?:objetivo|frase|aviso\\.emit)\\(\"([^\"]+)\""); for a2 in re.search_all(FileAccess.get_file_as_string("res://scripts/%s.gd" % f)): if a2.get_string(1) != "" and not tx.has(a2.get_string(1)): falta.append(a2.get_string(1))
			_ok("tudo o que aparece na tela tem inglês %s" % [falta], falta.is_empty()); _ok("a tradução responde", tr("Suba o farol e acenda a lâmpada") == "Climb the lighthouse and light the lamp"); _ok("toda fala tem inglês", Voz.falas.values().all(func(x: Dictionary) -> bool: return x.get("en", "") != ""))
		"achados_1", "achados_2": await _achados(j, 0 if qual == "achados_1" else 1)
	print("FIM ", qual); get_tree().quit()

## Liga a história na cena n, depressa e sem soltar o jogador. A ilha de verdade, com o roteiro de verdade.
func _roteiro(j: Node, n: int, onde: Vector3) -> void:
	Voz.ritmo = 8.0; j.comecar(n); await _esperar(10); var jg: Jogador = j.jogador
	if onde != Vector3.INF: jg.travado = true; jg.global_position = onde; jg.velocity = Vector3.ZERO; await _esperar(20)
func _acha(texto: String) -> Interagivel:
	for i: Interagivel in get_tree().root.find_children("*", "Interagivel", true, false): if i.texto.begins_with(texto): return i
	return null
func _usa(j: Node, texto: String) -> bool:
	if not await _ate(func() -> bool: return _acha(texto) != null, 20.0): return false
	_acha(texto).usar(); return true
func _ate(c: Callable, lim: float) -> bool:
	var t := 0.0
	while not c.call():
		await get_tree().physics_frame; t += 1.0 / 60.0
		if t > lim: return false
	return true

## Acha um caminho a pé desviando de tudo que é sólido, para provar que o lugar é alcançável sem trapaça.
func _rota(jg: Jogador, de: Vector2, ate: Vector2) -> Array:
	var g := AStarGrid2D.new(); g.region = Rect2i(-130, -130, 261, 261); g.cell_size = Vector2.ONE; g.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES; g.update()
	var e := jg.get_world_3d().direct_space_state; var q := PhysicsShapeQueryParameters3D.new(); var cap := CapsuleShape3D.new(); cap.radius = 0.42; cap.height = 1.6; q.shape = cap; q.collision_mask = 1
	var ter: StaticBody3D = jg.get_parent().mundo.find_child("Terreno", true, false); q.exclude = [ter.get_rid()]
	for z in range(-130, 131):
		for x in range(-130, 131):
			var h := Ilha.altura(x, z); var inc := Vector2(Ilha.altura(x + 0.6, z) - Ilha.altura(x - 0.6, z), Ilha.altura(x, z + 0.6) - Ilha.altura(x, z - 0.6)).length() / 1.2
			var ruim := h < 0.3 or inc > 1.0
			if not ruim: q.transform.origin = Vector3(x, h + 1.0, z); ruim = not e.intersect_shape(q, 1).is_empty()
			if ruim: g.set_point_solid(Vector2i(x, z))
	var perto := func(p: Vector2) -> Vector2i:
		var m := Vector2i(p); var dm := 1e9
		for z in range(-4, 5):
			for x in range(-4, 5): var c := Vector2i(roundi(p.x) + x, roundi(p.y) + z); if g.is_in_boundsv(c) and not g.is_point_solid(c) and Vector2(c).distance_to(p) < dm: dm = Vector2(c).distance_to(p); m = c
		return m
	return Array(g.get_id_path(perto.call(de), perto.call(ate))).map(func(c: Vector2i) -> Vector2: return Vector2(c))

func _achados(j: Node, metade: int) -> void:
	var jg: Jogador = j.jogador; var ac: Achados = j.mundo.achados; var de := Vector2(4, 34); var n := -1
	if metade == 0:
		for a: Dictionary in ac.itens: _ok("%s %s no começo" % [a.id, "visível" if a.libera == "" else "escondido"], (ac.nos[a.id] as Node3D).visible == (a.libera == ""))
	Ilha.definir_capitulo(7, true); Ilha.marcar(&"casa_sirene_aberta"); Ilha.marcar(&"chave_na_mao"); await _esperar(5)
	for a: Dictionary in ac.itens:
		n += 1
		if n % 2 != metade: continue
		var no: Node3D = ac.nos[a.id]; var p := no.global_position; var chegou := true
		if a.em in ["", "CasaDaSirene"]:
			await _em(j, de.x, de.y); var fim := Vector2(p.x, p.z); if a.id == "marcas": fim += Vector2(1.2, 0)
			if a.id == "recibo": await _em(j, 0, 112); chegou = await _ir(j, [Vector2(-1.6, 113.0)])
			else: chegou = await _ir(j, _rota(jg, de, fim), true, 25.0)
		else:
			var dentro: Vector3 = {"jornal": Vector3(-2.0, 0.6, -0.9), "depoimento": Vector3(1.0, 0.6, -0.9), "postal": Vector3(-1.0, 0.3, -0.4), "faroleiros": Vector3(-0.2, 0.2, -0.4), "desenho_june": Vector3(-1.9, 0.2, 0.7)}[a.id]
			jg.global_position = (j.mundo.nomeados[a.em] as Node3D).to_global(dentro); jg.velocity = Vector3.ZERO
		await _esperar(25); var bt: Interagivel = no.find_children("*", "StaticBody3D", true, false).filter(func(b: Node) -> bool: return b is Interagivel)[0]
		var d := Vector2(p.x - jg.global_position.x, p.z - jg.global_position.z); if chegou and d.length() > 1.3 and a.em != "Casa": jg.piloto = Vector3(d.x, 0, d.y).normalized(); await _esperar(int((d.length() - 1.1) / 2.5 * 60)); jg.piloto = Vector3.ZERO; await _esperar(15)
		_olhar(j, bt.global_position); await _esperar(8); var viu := jg.alvo == bt
		_ok("%s: chega e mira (a %.1f m, y %.2f)" % [a.id, jg.camera.global_position.distance_to(bt.global_position), p.y], chegou and viu)
		if viu:
			jg.alvo.usar(); if not j.tela.lendo or not jg.travado: _ok("   abre a leitura", false)
			if j.tela._pap_txt.modulate.a < 0.9 or j.tela._pap_txt.text.length() < 40 or j.tela._pap_txt.get_minimum_size().y > 470: _ok("   texto visível e cabe na tela", false)
			j.tela.fechar_leitura(); jg.travado = true
	_ok("caderno guardou os lidos", ac.encontrados.size() == 7)

func _fotos_achados(j: Node, pasta: String) -> void:
	Ilha.definir_capitulo(7, true); Ilha.marcar(&"casa_sirene_aberta"); Ilha.marcar(&"chave_na_mao"); var jg: Jogador = j.jogador; var ac: Achados = j.mundo.achados
	for a: Dictionary in ac.itens:
		var no: Node3D = ac.nos[a.id]; var alvo := no.global_position + Vector3(0, 0.5 if a.id in ["marcas", "cruz"] else 0.0, 0); var frente := no.global_basis.z if a.id in ["marcas", "desenho_june", "mary", "cruz"] else (no.global_basis.z + Vector3.UP * 1.6).normalized()
		var o := alvo + frente * (2.0 if a.id in ["marcas", "mary", "cruz"] else 1.05); jg.global_position = o - Vector3(0, Jogador.ALTURA_OLHO, 0); jg.camera.position = Vector3(0, Jogador.ALTURA_OLHO, 0); _olhar(j, alvo)
		for i in 40: await get_tree().process_frame
		await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_jpg("%s/a_%s.jpg" % [pasta, a.id], 0.9)
	_olhar(j, jg.camera.global_position + Vector3(1, 0.1, 0)); j.tela.ler(ac.itens[1].titulo.pt, ac.itens[1].texto.pt); for i in 60: await get_tree().process_frame
	await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_jpg("%s/a_leitura.jpg" % pasta, 0.9); print("FOTO achados"); get_tree().quit()

## Onde está cada modelo do mapa, para arte/blender/voando.py medir se algum ficou no ar.
func _lugares(j: Node, arq: String) -> void:
	var r := []
	for n: Node in j.mundo.find_children("*", "Node3D", true, false):
		if not n.scene_file_path.ends_with(".glb"): continue
		var t: Transform3D = n.global_transform; var b := t.basis; var o := t.origin
		var p: Node = n.get_parent(); r.append({"nome": String(n.name) if n.name.length() > 1 else String(p.name), "arq": n.scene_file_path, "t": [[b.x.x, b.y.x, b.z.x, o.x], [b.x.y, b.y.y, b.z.y, o.y], [b.x.z, b.y.z, b.z.z, o.z], [0, 0, 0, 1]]})
	var f := FileAccess.open(arq, FileAccess.WRITE); f.store_string(JSON.stringify(r)); f.close(); get_tree().quit()
