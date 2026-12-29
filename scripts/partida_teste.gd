extends Node
## Joga sozinho seguindo um roteiro de comandos. Uso: ferramentas/jogar.sh <pasta> <roteiro.txt>  (lista em ferramentas/COMO_TESTAR.md)

var j: Node; var jg: Jogador; var pasta: String; var _grava := AudioEffectRecord.new(); var _rota: Node; var _t0 := 0

func _ready() -> void:
	j = get_parent(); jg = j.jogador; var a := OS.get_cmdline_user_args(); var i := a.find("jogar"); pasta = a[i + 1]; _rota = load("res://scripts/testes.gd").new() # só pelas funções
	AudioServer.add_bus_effect(0, _grava); j.tela.preto = 0.0; Input.mouse_mode = Input.MOUSE_MODE_CAPTURED; jg.travado = false
	for k in 30: await get_tree().process_frame
	for linha: String in FileAccess.get_file_as_string(a[i + 2]).split("\n"):
		var l := linha.strip_edges(); if l == "" or l.begins_with("#"): continue
		print("> ", l); await _faz(l.split(" ", false))
	print("FIM_PARTIDA"); get_tree().quit()

func _seg(s: float) -> void: await get_tree().create_timer(s).timeout

func _faz(c: PackedStringArray) -> void:
	var n := func(i: int, p := 0.0) -> float: return float(c[i]) if c.size() > i else p
	match c[0]:
		"abertura_junto": j.tela.preto = 1.0; j.tela.abertura() # não espera acabar: dá para fotografar o título
		"abertura": j.tela.preto = 1.0; jg.travado = true; get_tree().create_timer(5.0).timeout.connect(func() -> void: jg.travado = false); await j.tela.abertura(); Ilha.dar_objetivo("Vá até a casa do faroleiro")
		"cena": j.comecar(int(c[1])); await _seg(0.3) # cena <n>: a noite de verdade, a partir da cena n
		"ponto": j.volta_em = c[1] # ponto <nome>: de onde a cena recomeça depois de morrer
		"ve_bicho": var bv: Criatura = j.roteiro.bicho; var dv := bv.corpo.onde("cabeca") - jg.camera.global_position; jg.rotation.y = atan2(-dv.x, -dv.z); jg.camera.rotation.x = atan2(dv.y, Vector2(dv.x, dv.z).length()); await _seg(0.15)
		"menu": j.mostrar_menu(); await _seg(0.2)
		"idioma": TranslationServer.set_locale(c[1]); await _seg(0.1) # idioma <pt|en>
		"ritmo": Voz.ritmo = n.call(1, 1.0)
		"olha": j.roteiro.cena.virar(n.call(1), n.call(2)) # nas cenas sem andar
		"ate": # ate <marco> [seg]: espera a história chegar lá
			var t := 0.0; while not Ilha.tem(StringName(c[1])) and t < n.call(2, 60.0): await _seg(0.1); t += 0.1
			print("  %s: %s em %.1f s" % [c[1], Ilha.tem(StringName(c[1])), t])
		"calado": # espera ninguém estar falando
			var t := 0.0; while (not Voz.livre()) and t < n.call(1, 60.0): await _seg(0.1); t += 0.1
		"cap": Ilha.definir_capitulo(int(c[1]), true)
		"marcar": Ilha.marcar(StringName(c[1]))
		"troca_mao": jg.passar_de_mao()
		"dedos": jg.dedos_teste = Array(c.slice(1)).map(func(x: String) -> float: return x.to_float()) if c.size() > 5 else null
		"luz": Ilha.marcar(&"galao_na_mao"); j.mundo._ligar_gerador(); for p in j.mundo.postes: p.alvo = 1.0; p.ligado = 1.0
		"lampada": j.mundo.farol.ligar(true); j.mundo.farol.forca = 1.0
		"em": jg.global_position = Vector3(n.call(1), Ilha.altura(n.call(1), n.call(2)) + 0.3, n.call(2)); jg.velocity = Vector3.ZERO; await _seg(0.4)
		"pos": jg.global_position = Vector3(n.call(1), n.call(2), n.call(3)); jg.velocity = Vector3.ZERO; await _seg(0.4)
		"ir": await _ir(Vector2(n.call(1), n.call(2)), c.has("corre"), false)
		"reto": await _ir(Vector2(n.call(1), n.call(2)), c.has("corre"), true)
		"anda": # anda <frente|tras|esquerda|direita> <seg> [corre]
			Input.action_press(c[1]); if c.has("corre"): Input.action_press("correr")
			await _seg(n.call(2, 1.0)); Input.action_release(c[1]); Input.action_release("correr")
		"olhar": var d := Vector3(n.call(1), n.call(2), n.call(3)) - jg.camera.global_position; jg.rotation.y = atan2(-d.x, -d.z); jg.camera.rotation.x = clampf(atan2(d.y, Vector2(d.x, d.z).length()), -1.45, 1.45); await _seg(0.3)
		"mouse": # mouse <dx> <dy> [seg]: movimento contínuo, como a mão faria
			var q := maxi(int(n.call(3, 0.3) * 60), 1)
			for k in q: var e := InputEventMouseMotion.new(); e.relative = Vector2(n.call(1) / q, n.call(2) / q); e.screen_relative = e.relative; e.position = get_viewport().get_visible_rect().size * Vector2(0.3, 0.7); e.global_position = e.position; Input.parse_input_event(e); await get_tree().process_frame
		"tecla": # tecla <acao> [seg]
			var e := InputEventAction.new(); e.action = c[1]; e.pressed = true; Input.parse_input_event(e); await _seg(n.call(2, 0.12)); e = InputEventAction.new(); e.action = c[1]; e.pressed = false; Input.parse_input_event(e); await get_tree().process_frame
		"clicar": # clicar <pedaço do texto de um botão visível>
			for b: Button in get_tree().root.find_children("*", "BaseButton", true, false):
				if b.is_visible_in_tree() and b.text.containsn(" ".join(c.slice(1))): print("  botão ", b.text); if b is CheckButton: b.button_pressed = not b.button_pressed
				if b.is_visible_in_tree() and b.text.containsn(" ".join(c.slice(1))) and not b is CheckButton: b.pressed.emit(); break
		"vitrine": # vitrine <modelo> <altura do centro> <distância>: só o modelo, num canto vazio do céu, com luz neutra
			var o: Node3D = load("res://modelos/%s.glb" % c[1]).instantiate(); var v := Node3D.new(); j.add_child(v); v.global_position = Vector3(0, 300, 0); v.add_child(o); o.rotation_degrees.y = 25
			var cam := Camera3D.new(); v.add_child(cam); cam.fov = 40; cam.position = Vector3(0, n.call(2, 0.2) + n.call(3, 1.0) * 0.45, n.call(3, 1.0)); cam.look_at(v.global_position + Vector3(0, n.call(2, 0.2), 0)); cam.current = true
			var lu := OmniLight3D.new(); v.add_child(lu); lu.position = Vector3(-0.8, 1.2, 1.0) * n.call(3, 1.0); lu.omni_range = n.call(3, 1.0) * 6.0; lu.light_energy = 2.4; lu.shadow_enabled = true; lu.light_color = Color(1, 0.9, 0.78); lu.light_volumetric_fog_energy = 0
			var fu := MeshInstance3D.new(); fu.mesh = PlaneMesh.new(); fu.mesh.size = Vector2.ONE * 30.0; fu.position.y = -0.002; var mf := StandardMaterial3D.new(); mf.albedo_color = Color(0.16, 0.17, 0.18); fu.material_override = mf; v.add_child(fu); jg.visible = false
			await _seg(0.35); await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_jpg("%s/%s.jpg" % [pasta, c[1]], 0.9); v.queue_free(); jg.visible = true; jg.camera.current = true
		"boneco": # boneco <modelo> <altura> <distância> <giro> [pose]: retrato na luz do jogo
			var v := Node3D.new(); j.add_child(v); v.global_position = Vector3(0, 300, 0); var o := Corpo.new(); v.add_child(o); o.montar(c[1]); o.rotation_degrees.y = n.call(4, 0.0)
			var cam := Camera3D.new(); v.add_child(cam); cam.fov = 40; cam.position = Vector3(0, n.call(2, 1.0), n.call(3, 2.0)); cam.current = true
			var lu := OmniLight3D.new(); v.add_child(lu); lu.position = Vector3(-0.9, n.call(2, 1.0) + 0.5, n.call(3, 1.0) * 0.7); lu.omni_range = 9.0; lu.light_energy = 2.0; lu.shadow_enabled = true; lu.light_color = Color(1, 0.72, 0.42); lu.light_volumetric_fog_energy = 0; jg.visible = false
			await _seg(0.4); await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_jpg("%s/%s_%s.jpg" % [pasta, c[1], c[5] if c.size() > 5 else "a"], 0.9); v.queue_free(); jg.visible = true; jg.camera.current = true
		"bicho": # bicho <parada|caca|ronda|guiada> <ereto 0..1> <velocidade>: a criatura sozinha num descampado, vista de lado, 8 fotos
			var c0 := Vector3(n.call(4, 30.0), 0, n.call(5, 30.0)); var b := Criatura.criar(j, j, c0); b.surgir(c0, Criatura.GUIADA); b.ereto = n.call(2, 0.0); b.ereto_alvo = b.ereto; b.rapidez = n.call(3, 0.0); b.destino = c0 + Vector3(200, 0, 0) if b.rapidez > 0.0 else c0; b._giro = PI / 2
			var cam := Camera3D.new(); j.add_child(cam); cam.fov = 38; cam.current = true; var lu := OmniLight3D.new(); j.add_child(lu); lu.omni_range = 14.0; lu.light_energy = 3.0; lu.light_color = Color(1, 0.8, 0.55); lu.shadow_enabled = true; lu.light_volumetric_fog_energy = 0.0; jg.visible = false; tela_some()
			for k in 8:
				for w in 14: await get_tree().process_frame; var o := b.global_position; b.olhar_para = o + Vector3(6, 1.2, 1.5); var a := 0.6 if k % 2 == 0 else 1.25; cam.global_position = o + Vector3(sin(a) * 4.2, 1.2, cos(a) * 4.2); cam.look_at(o + Vector3(0.25, 0.75, 0)); lu.global_position = o + Vector3(2.0, 2.6, 3.0)
				await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_jpg("%s/%s_%d.jpg" % [pasta, c[1], k], 0.88)
			b.queue_free(); cam.queue_free(); lu.queue_free(); jg.visible = true; jg.camera.current = true
		"pilha": jg.pilha = n.call(1, 1.0)
		"espera": await _seg(n.call(1, 1.0))
		"raio": j.clima.cair_raio(n.call(1, 200.0), n.call(2, 0.0))
		"foto": await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_jpg("%s/%s.jpg" % [pasta, c[1]], 0.88)
		"filme": # filme <nome> <quadros> <intervalo em quadros>
			for k in int(n.call(2, 8)):
				await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_jpg("%s/%s_%02d.jpg" % [pasta, c[1], k], 0.8)
				for w in int(n.call(3, 6)): await get_tree().process_frame
		"camera": # camera <seg>: registra posição e giro quadro a quadro em camera_<nome>.csv
			var f := FileAccess.open("%s/camera_%s.csv" % [pasta, c[2] if c.size() > 2 else "a"], FileAccess.WRITE); f.store_line("ms,x,y,z,giro_y,giro_x,giro_z,fov,no_chao,corpo_y,mx,my,mrx,mry,mrz,manga"); var fim := Time.get_ticks_msec() + int(n.call(1, 2.0) * 1000)
			_registra(f, fim)
		"livre": DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); Engine.max_fps = 0
		"fps":
			var v: Array[float] = []; var fim := Time.get_ticks_msec() + int(n.call(1, 3.0) * 1000); var ant := Time.get_ticks_usec()
			while Time.get_ticks_msec() < fim: await get_tree().process_frame; var ag := Time.get_ticks_usec(); v.append((ag - ant) / 1000.0); ant = ag
			v.sort(); print("  quadros/s médio %.0f   pior 1%%: %.1f ms   mediana %.1f ms" % [1000.0 * v.size() / v.reduce(func(x: float, y: float) -> float: return x + y), v[int(v.size() * 0.99)], v[v.size() / 2]])
		"estado":
			var bi: Variant = j.roteiro.get("bicho") if is_instance_valid(j.roteiro) else null; if is_instance_valid(bi): print("  bicho %s dist %.1f modo %d visível %s luz %.2f vel %.1f ousa %.2f" % [bi.global_position, bi.dist(), bi.modo, bi.visible, bi.luz_nela, bi.vel.length(), bi._ousa])
			var p := jg.global_position; print("  pos %s chão %.2f no_chão %s vel %.2f fôlego %.2f alvo %s travado %s lendo %s" % [p, Ilha.altura(p.x, p.z), jg.is_on_floor(), jg.velocity.length(), jg.folego, jg.alvo.texto if jg.alvo else "-", jg.travado, j.tela.lendo])
			print("  luz na mão: %s   lampião %s (%.1f)   velha: tem %s ligada %s pilha %.2f força %.2f" % ["velha" if jg.na_velha else "lampião", jg.lanterna_ligada, jg.lanterna.light_energy, jg.tem_velha, jg.velha_ligada, jg.pilha, jg._fil])
			print("  cap %d objetivo '%s' tempestade %.2f abrigo %.2f %s marcos %s" % [Ilha.capitulo, Ilha.objetivo, Ilha.tempestade, j.clima.dentro, j.clima.tipo_teto, Ilha.marcos.keys()])
		"sons": # tudo que está tocando agora
			for s in get_tree().root.find_children("*", "", true, false):
				if (s is AudioStreamPlayer or s is AudioStreamPlayer3D) and s.playing: print("  %-26s vol %6.1f dB  tom %.2f  canal %s%s" % [s.stream.resource_path.get_file(), s.volume_db, s.pitch_scale, s.bus, "  a %.1f m (alcance %.0f)" % [s.global_position.distance_to(jg.camera.global_position), s.max_distance] if s is AudioStreamPlayer3D else ""])
		"gravar": _grava.set_recording_active(true); _t0 = Time.get_ticks_msec()
		"parar": _grava.set_recording_active(false); var w := _grava.get_recording(); if w: w.save_to_wav("%s/%s.wav" % [pasta, c[1]]); print("  gravou %.1f s" % ((Time.get_ticks_msec() - _t0) / 1000.0))
		"usar": await _usar(" ".join(c.slice(1))) # anda até o objeto cujo texto começa assim, mira e aperta E o tempo que ele pede
		"quando": # espera a coisa existir na história e então usa
			var tq := " ".join(c.slice(1)); var tt := 0.0
			while _achar(tq, 90.0) == null and tt < 45.0: await _seg(0.2); tt += 0.2
			await _usar(tq)
		"capitulo": # espera a história chegar na cena n
			var tc := 0.0
			while Ilha.capitulo < int(n.call(1)) and tc < n.call(2, 60.0): await _seg(0.2); tc += 0.2
			print("  capítulo %d depois de %.0f s, objetivo '%s', mortes %d" % [Ilha.capitulo, tc, Ilha.objetivo, j.mortes])
		"objetivo": # espera o objetivo que começa assim
			var to := 0.0; var tx := " ".join(c.slice(1))
			while not Ilha.objetivo.begins_with(tx) and to < 60.0: await _seg(0.2); to += 0.2
			print("  objetivo '%s' depois de %.0f s, mortes %d" % [Ilha.objetivo, to, j.mortes])
		"mirar": await _mirar(" ".join(c.slice(1))) # vira a vista até o objeto usável mais perto cujo texto começa assim
		"escada", "galeria": # sobe a escada do farol; sai da sala da lâmpada para a galeria
			var l: Array = []
			if c[0] == "escada":
				for i in range(0, 1832, 12): var z := 22.4 * i / 1832.0; var r := 3.85 - 1.25 * pow(z / 22.4, 0.85) - 0.62; l.append(Vector2(-42.0 + i, r))
				l.append_array([Vector2(8, 1.95), Vector2(30, 1.8), Vector2(60, 1.7), Vector2(82, 1.55)])
			else: l = [Vector2(110, 1.6), Vector2(140, 1.75), Vector2(165, 1.9), Vector2(168.7, 2.9), Vector2(168.7, 3.6)]
			await _pontos(l.map(func(v: Vector2) -> Vector2: return Vector2(4 + v.y * cos(deg_to_rad(v.x)), -8 - v.y * sin(deg_to_rad(v.x)))), c.has("corre"))
		"figura": # segue a figura com os olhos até ela sumir
			var t := 0.0; while not Ilha.tem(&"viu_figura") and t < n.call(1, 30.0): await _virar(j.mundo.figura.global_position + Vector3(0, 0.7, 0), 0.05); t += 0.05; if fmod(t, 1.0) < 0.05: print("    %.0fs foco %.0f fov %.1f luz %s brilho %.1f" % [t, jg.foco, jg.camera.fov, j.mundo.farol.ilumina(j.mundo.figura.global_position), j.mundo.brilho_figura.light_energy])
			print("  figura vista: ", Ilha.tem(&"viu_figura"), " em %.1f s" % t)
		"filmar": _filmar(c[1]) # 20 quadros por segundo de jogo até o "cortar", com o som
		"cortar": _filmando = false; await _seg(0.2)
		_: print("  comando desconhecido")

var _filmando := false
var _nos := 0.0
var _vram := 0.0
var _pant := [0, 0, 0, 0, 0]
## pipelines criados desde a última chamada: tela, malha, superfície, desenho, especialização
func _pip() -> String:
	var r := []; for k in 5: var v := RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_PIPELINE_COMPILATIONS_CANVAS + k); r.append(v - _pant[k]); _pant[k] = v
	return str(r)
func _filmar(nome: String) -> void:
	var p := "%s/%s" % [pasta, nome]; DirAccess.make_dir_recursive_absolute(p); _filmando = true; _grava.set_recording_active(true); var t0 := Time.get_ticks_usec(); var k := 0; var tarefas: Array[int] = []; var pior := 0.0; var ant := t0; var engasgos: Array[String] = []
	while _filmando:
		await RenderingServer.frame_post_draw; var ag := Time.get_ticks_usec(); var gasto := (ag - ant) / 1000.0; ant = ag
		if ag - t0 > 500000: pior = maxf(pior, gasto); if gasto > 50.0 and engasgos.size() < 30: engasgos.append("%.1fs:%.0f (cpu %.0f fís %.0f, pipelines %s, nós +%d, vram +%.0fMB)" % [(ag - t0) / 1e6, gasto, Performance.get_monitor(Performance.TIME_PROCESS) * 1000, Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000, _pip(), Performance.get_monitor(Performance.OBJECT_NODE_COUNT) - _nos, (Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) - _vram) / 1e6])
		_pip(); _nos = Performance.get_monitor(Performance.OBJECT_NODE_COUNT); _vram = Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED)
		if ag - t0 < k * 50000: continue
		var im := get_viewport().get_texture().get_image(); var arq := "%s/%05d.jpg" % [p, k]; k = int((ag - t0) / 50000) + 1
		tarefas.append(WorkerThreadPool.add_task(func() -> void: im.resize(960, 540, Image.INTERPOLATE_BILINEAR); im.save_jpg(arq, 0.82)))
	_grava.set_recording_active(false); var som := _grava.get_recording(); if som: som.save_to_wav("%s/%s.wav" % [pasta, nome])
	for t in tarefas: WorkerThreadPool.wait_for_task_completion(t)
	print("  filme %s: %d quadros em %.1f s, pior quadro %.0f ms" % [nome, tarefas.size(), (Time.get_ticks_usec() - t0) / 1e6, pior], "  engasgos ", engasgos)

func _registra(f: FileAccess, fim: int) -> void:
	while Time.get_ticks_msec() < fim:
		await RenderingServer.frame_post_draw # o que foi mesmo para a tela
		var p := jg.camera.global_position; var r := jg.camera.global_rotation_degrees; f.store_line("%.2f,%.4f,%.4f,%.4f,%.3f,%.3f,%.3f,%.2f,%d" % [Time.get_ticks_usec() / 1000.0, p.x, p.y, p.z, r.y, r.x, r.z, jg.camera.fov, int(jg.is_on_floor())] + ",%.4f,%.4f,%.4f,%.3f,%.3f,%.3f,%.3f" % [jg.global_position.y, jg._mao.position.x, jg._mao.position.y, jg._mao.rotation_degrees.x, jg._mao.rotation_degrees.y, jg._mao.rotation_degrees.z, rad_to_deg(jg._mangas[0].rotation.y)]); await get_tree().process_frame
	f.close()

## Vai a pé, com a física de verdade; "ir" desvia dos obstáculos, "reto" não.
func _ir(ate: Vector2, corre: bool, reto: bool) -> void:
	var pts: Array = [ate] if reto else _rota._rota(jg, Vector2(jg.global_position.x, jg.global_position.z), ate); if pts.is_empty(): print("  sem caminho até lá"); return
	await _pontos(pts, corre)

func _virar(p: Vector3, seg: float) -> void:
	var d := p - jg.camera.global_position; var y0 := jg.rotation.y; var x0 := jg.camera.rotation.x; var y1 := y0 + angle_difference(y0, atan2(-d.x, -d.z)); var x1 := atan2(d.y, Vector2(d.x, d.z).length()); var t := 0.0
	while t < seg: await get_tree().process_frame; t += get_process_delta_time(); var k := smoothstep(0.0, 1.0, minf(t / seg, 1.0)); jg.rotation.y = lerpf(y0, y1, k); jg.camera.rotation.x = lerpf(x0, x1, k)

func _mirar(texto: String) -> void:
	var perto: Interagivel = null; var m := 9.0
	for a in j.find_children("*", "Area3D", true, false) + j.find_children("*", "StaticBody3D", true, false):
		if a is Interagivel and a.pode() and a.texto.begins_with(texto): var d: float = a.global_position.distance_to(jg.camera.global_position); if d < m: m = d; perto = a
	if perto == null: print("  nada para mirar: ", texto); return
	await _virar(perto.global_position, 0.6); print("  mirou ", perto.texto, " a %.1f m; alvo: " % m, jg.alvo.texto if jg.alvo else "-")

func tela_some() -> void: j.tela.dar_objetivo_vazio() if j.tela.has_method("dar_objetivo_vazio") else Ilha.dar_objetivo("")
func _achar(texto: String, m := 9.0) -> Interagivel:
	var perto: Interagivel = null
	for a in j.find_children("*", "StaticBody3D", true, false):
		if a is Interagivel and a.pode() and a.texto.begins_with(texto): var d: float = a.global_position.distance_to(jg.camera.global_position); if d < m: m = d; perto = a
	return perto
func _usar(texto: String) -> void:
	var a := _achar(texto, 90.0); if a == null: print("  NADA PARA USAR: ", texto); return
	if a.global_position.distance_to(jg.global_position) > 14.0: await _ir(Vector2(a.global_position.x, a.global_position.z), false, false)
	# como alguém faria: olha para a coisa, anda para ela e contorna o que estiver no meio
	var t0 := 0.0; var preso := 0.0; var lado := 1.0; var ant := jg.global_position
	while jg.alvo != a and t0 < 14.0:
		await get_tree().physics_frame; var dt := get_physics_process_delta_time(); t0 += dt; var d := a.global_position - jg.camera.global_position; var h := Vector2(d.x, d.z).length()
		jg.rotation.y = lerp_angle(jg.rotation.y, atan2(-d.x, -d.z), 0.14); jg.camera.rotation.x = lerpf(jg.camera.rotation.x, clampf(atan2(d.y, h), -1.4, 1.4), 0.14); var r := Vector3(d.x, 0, d.z).normalized()
		if preso > 0.0: preso -= dt; r = (r * 0.25 + r.cross(Vector3.UP) * lado).normalized()
		elif jg.global_position.distance_to(ant) < 0.004 and h > 0.7: preso = 0.8; lado = -lado
		ant = jg.global_position; jg.piloto = r if h > 0.6 or preso > 0.0 else null
	jg.piloto = null
	if jg.alvo != a: print("  NÃO ALCANCEI ", a.texto, "; daqui o alvo é ", jg.alvo.texto if jg.alvo else "-", " em ", jg.global_position); return
	for k in 14: var d := a.global_position - jg.camera.global_position; jg.rotation.y = lerp_angle(jg.rotation.y, atan2(-d.x, -d.z), 0.2); jg.camera.rotation.x = lerpf(jg.camera.rotation.x, clampf(atan2(d.y, Vector2(d.x, d.z).length()), -1.4, 1.4), 0.2); await get_tree().physics_frame
	if not is_instance_valid(a): return
	var perto := 0; while jg.alvo != a and perto < 40: var d := a.global_position - jg.camera.global_position; jg.piloto = Vector3(d.x, 0, d.z).normalized(); perto += 1; await get_tree().physics_frame
	jg.piloto = null; if jg.alvo != a: print("  PERDI O ALVO ", a.texto)
	var t := a.espera(); print("  usei ", a.texto, " (", t, " s)"); Input.action_press("interagir"); await _seg(t + 0.15); Input.action_release("interagir"); await _seg(0.2)

func _pontos(pts: Array, corre: bool) -> void:
	var parado := 0.0; var melhor := 1e9; jg.piloto_corre = corre
	for p: Vector2 in pts:
		melhor = 1e9; parado = 0.0
		while true:
			var d := p - Vector2(jg.global_position.x, jg.global_position.z); if d.length() < 0.4: break
			if d.length() < melhor - 0.05: melhor = d.length(); parado = 0.0
			else: parado += get_physics_process_delta_time()
			if parado > 3.0: print("  TRAVOU em ", jg.global_position, " indo para ", p); jg.piloto = null; return
			jg.piloto = Vector3(d.x, 0, d.y).normalized(); jg.rotation.y = lerp_angle(jg.rotation.y, atan2(-d.x, -d.y), 0.08); await get_tree().physics_frame
	jg.piloto = null
