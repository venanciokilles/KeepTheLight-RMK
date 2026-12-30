class_name RoteiroAto4
extends RoteiroAto3
## O alto do farol, a escolha e os três fins. Nenhum deles é o certo.

const JUNTO_DA_LENTE := Vector3(-1.32, 22.42, -0.62) ## encostada no pedestal, do lado de lá da escada
const BEIRA := Vector3(1.62, 22.42, 0.30) ## onde a escada chega
var escolha := 0
var _pintou := false

func _na_torre(p: Vector3) -> Vector3: return mundo.farol.to_global(p)

# ------------------------------------------------------------------ 12. a sala da lâmpada
func cena_12() -> void:
	var u := trazer_june(_na_torre(JUNTO_DA_LENTE), 0.0) if not is_instance_valid(june) else june; u.na_escada = true; u.vestir(true); if not u.casaco: _ja_deu()
	jg.sem_casaco = true; dar_as_maos(false); u.luz_doi = false; jg.puxado = 0.0; if jg.na_velha: jg.trocar_luz()
	if is_instance_valid(bicho): bicho.visible = false; bicho.modo = Criatura.PARADA
	mundo.portas.farol._toque.collision_layer = 0; Ilha.tempestade_alvo = 1.0; _fecha_escada()
	if j.volta_em.right(1).is_valid_int(): Ilha.tempestade = 1.0; u.por_em(_na_torre(JUNTO_DA_LENTE), 1.0); escolha = int(j.volta_em.right(1)); colocar(_na_torre(Vector3(0.6, 22.5, -1.62) if escolha < 3 else Vector3(1.55, 22.5, -0.45)), 0.0 if escolha < 3 else PI); await _acaba(); return # os testes entram direto num dos fins
	if j.volta_em != "escolha": await _fita_e_verdade(u)
	else: Ilha.tempestade = 1.0; u.por_em(_na_torre(JUNTO_DA_LENTE), 1.0); await seg(0.8)
	await _escolher(u); await _acaba()

func _fita_e_verdade(u: June) -> void:
	u.modo = June.VAI; u.rapidez = 1.1; u.destino = _na_torre(JUNTO_DA_LENTE); u.cara = {"medo": 0.35, "dor": 0.0, "sorriso": 0.0}; objetivo("Ponha as pilhas do rádio no gravador do Pell, ao lado da alavanca")
	for x in _muda: if is_instance_valid(x): x.queue_free()
	_muda.clear(); var g := gravador(mundo.farol, FITA_DO_ALTO, 78.0, ["p4", "p5"], &"fita_final", Callable(), true); _trovoes(); var tg: Interagivel = g.get_child(-1); tg.collision_layer = 0
	var ip := toque(g, Vector3(0, 0.05, 0), Vector3(0.26, 0.16, 0.34), "Pôr as pilhas do rádio", Callable(), 1.2); ip.atras_nao = true; await ip.usado; ip.queue_free(); Voz.som("alca_2", g, -4.0, 3.0); Voz.som("radio_estatica", radio, -22.0, 1.0); await seg(0.5); tg.collision_layer = 2; objetivo("Ouça a última fita do Pell"); tg.usar()
	await marco(&"fita_final"); objetivo(""); u.olhar = null; u.modo = June.PARADA; await seg(1.8)
	Voz.musica("musica_despedida", -20.0, 6.0); u.olhar = func() -> Vector3: return jg.camera.global_position
	encara_solto(u.cabeca, 1.9); await conversa(["j35", 1.4]); await _chega_perto(u); u.cara.dor = 0.25; await conversa(["j36", 1.8]); u.da_mao = true; jg.segurando_mao = 1.0; jg.limite_vel = 0.0
	await conversa(["e38", 1.2, "j37", 1.6, "j38", 2.0]); u.cara.dor = 0.1; u.cara.sorriso = 0.25; await conversa(["j39", 1.4, "e39", 1.0]); u.cara.sorriso = 0.0; u.cara.dor = 0.35; await conversa(["j40", 2.2]); if is_instance_valid(g) and is_instance_valid(tg): tg.queue_free()

## Lá em cima não se deixa a June sozinha: a escada só volta a servir quando a noite acabar.
var _grade: StaticBody3D
func _fecha_escada() -> void:
	var f: Node3D = mundo.farol; await ate(func() -> bool: return f.to_local(jg.global_position).y > 21.9)
	var z := 21.0; var a := deg_to_rad(-42.0 + z / 22.4 * 1832.0); _grade = parede(f.to_global(Vector3(2.0 * cos(a), z + 1.0, -2.0 * sin(a))), Vector3(2.6, 2.4, 0.12)); _grade.global_rotation.y = f.global_rotation.y + a; _lixo.append(_grade)
	while escolha == 0 and is_inside_tree():
		await seg(0.2); if f.to_local(jg.global_position).y < 21.75 and jg._quer.length() > 0.3 and Vector2(jg.velocity.x, jg.velocity.z).length() < 0.5: Ilha.aviso.emit("Não. Ela não fica sozinha aqui em cima."); await seg(5.0)
	if is_instance_valid(_grade): _grade.queue_free()

## Espera o jogador chegar nela: a conversa é de perto.
func _chega_perto(u: June) -> void:
	var t := 0.0
	while longe(u.global_position) > 1.75 and t < 45.0:
		t += get_process_delta_time(); if t > 5.0 and Ilha.objetivo == "": objetivo("Fique com a June")
		await quadro()
	objetivo("")

## O auge: raio atrás de raio, o vidro treme, a rede desiste e volta.
func _trovoes() -> void:
	while escolha == 0:
		await seg(randf_range(5.0, 9.0)); if escolha != 0 or not is_inside_tree(): return
		clima.cair_raio(randf_range(70.0, 170.0)); if randf() < 0.5: await seg(randf_range(0.2, 0.5)); clima.cair_raio(randf_range(110.0, 300.0))

func _escolher(u: June) -> void:
	var b := soltar(mundo.portas.farol.global_position, Criatura.PARADA); b.entrar_na_escada(mundo.farol, 5.4); b.subida = 0.0; b.presenca = 1.0; b.apagada = false; Voz.fontes["???"] = b; escolha = 0
	Voz.som("torre", mundo.farol, 1.0, 40.0); clima.cair_raio(75.0); jg.tremer(2.6); Ilha.abalar_rede(1.0); objetivo("ELE ESTÁ SUBINDO"); Voz.musica("musica_perseguicao", -14.0, 1.5); u.cara = {"medo": 1.0, "dor": 0.2, "sorriso": 0.0}; if j.volta_em == "escolha": _trovoes()
	await seg(1.0)
	if j.volta_em != "escolha": await conversa(["j41", 0.4]); b.subida = 0.10; await Voz.falar("c5", b, 9.0); await conversa([0.6]); u.cara.medo = 0.35; u.cara.sorriso = 0.2; await conversa(["j42"])
	j.volta_em = "escolha"; u.da_mao = false; jg.segurando_mao = 0.0; jg.limite_vel = INF; u.cara = {"medo": 0.6, "dor": 0.15, "sorriso": 0.0}; Voz.quieto = true
	objetivo("Queime tudo e nunca mais a veja, ou apague a luz e fuja com ela"); b.subida = maxf(21.6 - b._alto, 2.0) / 62.0 * Voz.ritmo
	var decide := func(n: int) -> void: if escolha == 0 and not j._morrendo: escolha = n
	var pn: Node3D = mundo.alavanca.get_parent(); for v: Interagivel in mundo.do_painel: v.collision_layer = 0 # as de sempre saem da frente
	var ts := [toque(mundo.alavanca, Vector3(0.02, 0.16, 0.12), Vector3(0.24, 0.44, 0.36), "QUEIMAR TUDO", decide.bind(1), 1.5), toque(pn, Vector3(-0.16, 0.78, 0.16), Vector3(0.28, 0.34, 0.34), "APAGAR A LUZ", decide.bind(2), 1.5)]
	var terceira := toque(mundo.farol, BEIRA + Vector3(0, 0.25, 0), Vector3(1.1, 0.7, 1.1), "LARGAR A LANTERNA", decide.bind(3), 1.5, func() -> bool: return mundo.farol.to_local(jg.global_position).distance_to(BEIRA) < 1.45); ts.append(terceira)
	# ela não olha para as alavancas: olha para a lanterna, e a lanterna falha
	u.olhar = func() -> Vector3: return jg.lanterna.global_position if fposmod(Ilha.tempo, 9.0) < 6.5 else BEIRA + mundo.farol.global_position - Vector3(0, 1.0, 0)
	var br := OmniLight3D.new(); mundo.farol.add_child(br); br.position = Vector3(1.05, 21.5, 1.45); br.light_color = Color(0.86, 0.95, 0.50); br.omni_range = 4.5; br.light_energy = 0.0; br.light_volumetric_fog_energy = 2.0; br.shadow_enabled = true
	var t := 0.0; var tranco := 9.0
	while escolha == 0:
		await quadro(); var dt := get_process_delta_time(); t += dt; tranco -= dt; Ilha.perigo = maxf(Ilha.perigo, 0.35 + 0.5 * smoothstep(8.0, 21.0, b._alto))
		br.light_energy = 2.6 * smoothstep(7.0, 20.0, b._alto) * (0.75 + 0.25 * sin(Ilha.tempo * 2.3) * sin(Ilha.tempo * 3.7)); br.position.y = 20.4 + 1.6 * smoothstep(8.0, 21.0, b._alto)
		if tranco < 0.0: tranco = randf_range(5.0, 9.0) * lerpf(1.0, 0.5, t / 62.0); Voz.som("torre", mundo.farol, -3.0, 30.0, randf_range(0.85, 1.1)); jg.tremer(1.3); Ilha.abalar_rede(0.7)
	for x: Interagivel in ts: x.queue_free()
	for v: Interagivel in mundo.do_painel: v.collision_layer = 2
	br.queue_free(); b.subida = 0.0; objetivo(""); Voz.musica("", -8.0, 1.2); Voz.fontes.erase("JUNE"); Voz.fontes["JUNE"] = u.corpo; j.volta_em = ""

func _acaba() -> void:
	Voz.quieto = true; objetivo(""); jg.limite_vel = 0.0; await call("final_%d" % escolha); await _depois(escolha)

## Desliga tudo o que a noite deixou ligado, sem ninguém ver.
func _ilha_vazia(hora: String, tempo_ruim: float) -> void:
	if is_instance_valid(bicho): bicho.visible = false; bicho.modo = Criatura.PARADA; Ilha.perigo = 0.0
	june.visible = false; june.modo = June.PARADA; Ilha.tempestade = tempo_ruim; Ilha.tempestade_alvo = tempo_ruim; Ilha.perigo = 0.0; clima.mudar_hora(hora)
	for ch in mundo.chamas: ch.alvo = 0.0

func _chao(x: float, z: float) -> Vector3:
	var r := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(x, 60, z), Vector3(x, -4, z), 1)); return r.position if r else Vector3(x, Ilha.altura(x, z), z)

## Uma vista parada no mundo, olhando de um ponto para outro.
func _vista(de: Vector3, para: Vector3, campo := 50.0, solta := 0.12) -> CenaCamera:
	var n := Node3D.new(); add_child(n); n.global_position = de; var d := para - de; var c := entrar_em_cena(n, Vector3.ZERO, atan2(-d.x, -d.z), campo); c.inclina = atan2(d.y, Vector2(d.x, d.z).length()); c.limite = Vector2(solta, solta * 0.6); c._segue(1.0); return c

# ------------------------------------------------------------------ 1985
var _mem: June
func _memoria(quando: String, p: Vector3, g: float) -> June:
	tela.preto = 1.0; tela.fita_kasseta = 1.0; tela.data(quando); if is_instance_valid(_mem): _mem.queue_free()
	_mem = June.criar(self, j, p, g); _mem.luz_doi = false; _mem.limpa(); _mem.cara.sorriso = 1.7; Voz.fontes["JUNE"] = _mem.corpo; Voz.som("fita_liga", null, -12.0); return _mem

## Quem filma é ele: a câmera corre atrás dela, treme e ri junto.
func _lembrar() -> void:
	var antes := [Ilha.tempestade, jg.global_position, jg.rotation.y, jg.camera.rotation.x]; await tela.escurecer(1.0, 0.7); Voz.calar_mundo(0.94, 0.5); june.visible = false; Ilha.tempestade = 0.0; Ilha.tempestade_alvo = 0.0; Ilha.perigo = 0.0; bicho.visible = false; bicho.modo = Criatura.PARADA; clima.mudar_hora("verao"); mundo.farol.ligar(false); mundo.farol.forca = 0.0; var tinha := jg.lanterna_ligada; jg.lanterna_ligada = false; jg._chama = 0.0 # era dia: nem lampião, nem poste aceso
	for q: Dictionary in mundo.postes: q.alvo = 0.0; q.ligado = 0.0
	Voz.musica("musica_caixinha", -13.0, 1.5); var ver: Variant = Voz.laco("verao", null, -14.0)
	# 12 de julho: o pega-pega, no quintal de casa. É outro lugar: nem farol, nem casa do faroleiro à vista
	var longe_daqui: Array[Node3D] = [mundo.farol, mundo.nomeados.Farol, mundo.nomeados.Casa, mundo.nomeados.Galpao]; for x in longe_daqui: x.visible = false
	var m := _memoria("12 JUL 1985", _chao(9.5, 74.0), 0.4); var pts := [Vector2(12.0, 72.0), Vector2(15.0, 73.5), Vector2(16.5, 76.5), Vector2(14.0, 79.0), Vector2(10.8, 78.4), Vector2(9.8, 75.6), Vector2(12.4, 74.2)]
	var op := Node3D.new(); add_child(op); op.global_position = _chao(7.2, 77.4) + Vector3(0, 1.45, 0); var c := entrar_em_cena(op, Vector3.ZERO, 0.0, 58.0); c.limite = Vector2(0.1, 0.06); c.treme = 0.016; m.modo = June.VAI; m.rapidez = 2.9; m.destino = _chao(pts[0].x, pts[0].y); m.olhar = (func() -> Vector3: return op.global_position); _segue_ela(op, c, m, 2.15)
	await quadro(); tela.escurecer(0.0, 0.5); Voz.falar("j46"); var i := 0; var t := 0.0
	while i < pts.size() and t < 9.0:
		await quadro(); t += get_process_delta_time(); var q: Vector2 = pts[i]
		if Vector2(m.global_position.x - q.x, m.global_position.z - q.y).length() < 0.6: i += 1; if i < pts.size(): m.destino = _chao(pts[i].x, pts[i].y)
	m.modo = June.PARADA; _perto_dela = 0.72; await ate(func() -> bool: return Voz.livre()); await conversa(["e40", 0.3]); tela.preto = 1.0; await seg(0.35)
	# 18 de agosto: a pipa
	# no trapiche de casa, no continente: o farol é só um risco no horizonte, e a pipa "encosta" nele porque está mais perto
	for x in longe_daqui: x.visible = true
	var tr := por("cais", self, Vector3(-26.0, (mundo.nomeados.Cais as Node3D).position.y, 262.0)); await get_tree().physics_frame; await get_tree().physics_frame; var ch := tr.global_position + Vector3(0.15, 3.0, 9.0); var rq := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(ch, ch - Vector3(0, 5, 0), 1)); if rq: ch = rq.position
	m = _memoria("18 AGO 1985", ch, 2.75); m.na_escada = true; m.pipa = 1.0; var pi := por("pipa", self, Vector3.ZERO); var linha := MeshInstance3D.new(); add_child(linha); linha.mesh = CylinderMesh.new(); (linha.mesh as CylinderMesh).top_radius = 0.006; (linha.mesh as CylinderMesh).bottom_radius = 0.006; (linha.mesh as CylinderMesh).height = 1.0; var ml := StandardMaterial3D.new(); ml.albedo_color = Color(0.9, 0.88, 0.8); linha.material_override = ml
	pi.scale = Vector3.ONE * 1.9; var lp := OmniLight3D.new(); pi.add_child(lp); lp.position = Vector3(0.1, -0.3, -1.1); lp.light_color = Color(1.0, 0.96, 0.88); lp.light_energy = 1.1; lp.omni_range = 5.0; lp.light_volumetric_fog_energy = 0.0; _empina(pi, linha, m, op); m.olhar = func() -> Vector3: return pi.global_position if fposmod(Ilha.tempo, 4.0) > 1.1 else op.global_position
	op.global_position = ch + Vector3(1.1, 1.20, 3.4); _alvo_vista = m.cabeca() + Vector3(0.3, 0.35, 0); _segue_pts(op, c); await quadro(); tela.escurecer(0.0, 0.4); var sobe := create_tween(); sobe.tween_property(self, "_alvo_vista", op.global_position + (mundo.farol.global_position + Vector3(0, 26.0, 0) - op.global_position).normalized() * 12.0 + Vector3(-0.5, 0.2, 0), 3.2).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT).set_delay(1.1); await conversa(["j47", 2.0]); sobe.kill(); tela.preto = 1.0; m.olhar = null; pi.queue_free(); linha.queue_free(); tr.queue_free(); await seg(0.35)
	# 5 de outubro: a hora de dormir
	Voz.some(ver, 0.6); clima.mudar_hora("noite"); var casa: Node3D = mundo.nomeados.Casa; var cama := casa.to_global(Vector3(-3.0, 0.95, -1.75)); m = _memoria("5 OUT 1985", cama, casa.rotation.y + 0.9); m.modo = June.JOELHOS; m.joelhos = 1.0; m.cara.sorriso = 0.75; m.olhar = func() -> Vector3: return op.global_position
	var lu := OmniLight3D.new(); casa.add_child(lu); _lixo.append(lu); lu.position = Vector3(-2.0, 1.75, -0.7); lu.light_color = Color(1.0, 0.80, 0.56); lu.light_energy = 1.25; lu.omni_range = 5.5; lu.shadow_enabled = true; op.global_position = casa.to_global(Vector3(-2.36, 1.62, -1.02)); _alvo_vista = m.global_position + Vector3(0, 0.55, 0); c.treme = 0.004; await quadro(); await quadro(); _alvo_vista = m.cabeca() - Vector3(0, 0.05, 0); c.fov = 44.0; tela.escurecer(0.0, 0.6)
	await conversa([0.8, "j48", 1.4, "e41", 1.0]); create_tween().tween_property(lu, "light_energy", 0.12, 1.6); await seg(1.8); await tela.escurecer(1.0, 0.8); m.olhar = null; lu.queue_free(); _mem.visible = false; _mem.queue_free(); op.queue_free(); tela.fita_kasseta = 0.0; tela.data(""); Voz.musica("", -8.0, 1.0)
	# de volta
	jg.lanterna_ligada = tinha; jg._chama = 1.0 if tinha else 0.0; for q: Dictionary in mundo.postes: q.alvo = 1.0; q.ligado = 1.0
	june.visible = true; Voz.fontes["JUNE"] = june.corpo; mundo.farol.ligar(true); mundo.farol.forca = 1.0; Ilha.tempestade = antes[0]; Ilha.tempestade_alvo = 1.0; sair_de_cena(antes[1], antes[2], antes[3]); jg.travado = true; Voz.calar_mundo(0.0, 1.0); await seg(0.4)

var _perto_dela := 2.4
func _segue_ela(op: Node3D, c: CenaCamera, m: June, v: float) -> void:
	_perto_dela = 2.4
	while is_instance_valid(op) and is_instance_valid(m) and is_instance_valid(c):
		var dt := get_process_delta_time(); var d := m.global_position - op.global_position; d.y = 0.0; if d.length() > _perto_dela: op.global_position += d.normalized() * minf(v * dt * clampf(d.length() / 2.0, 0.6, 2.0), d.length() - _perto_dela)
		op.global_position.y = lerpf(op.global_position.y, _chao(op.global_position.x, op.global_position.z).y + 1.42 + 0.03 * sin(Ilha.tempo * 11.0), 1.0 - exp(-dt * 7.0)); var o := m.cabeca() - Vector3(0, 0.12, 0) - op.global_position; c.frente = lerp_angle(c.frente, atan2(-o.x, -o.z), 1.0 - exp(-dt * 6.0)); c.inclina = lerpf(c.inclina, atan2(o.y, Vector2(o.x, o.z).length()), 1.0 - exp(-dt * 5.0)); await quadro()
var _alvo_vista := Vector3.ZERO
func _segue_pts(op: Node3D, c: CenaCamera) -> void:
	var pula := true
	while is_instance_valid(op) and is_instance_valid(c):
		var o := _alvo_vista - op.global_position; var k := 1.0 if pula or tela.preto > 0.98 else 1.0 - exp(-get_process_delta_time() * 4.0); pula = false; c.frente = lerp_angle(c.frente, atan2(-o.x, -o.z), k); c.inclina = lerpf(c.inclina, atan2(o.y, Vector2(o.x, o.z).length()), k); await quadro()
func _empina(pi: Node3D, linha: MeshInstance3D, m: June, op: Node3D) -> void:
	var nasce := Ilha.tempo
	while is_instance_valid(pi) and is_instance_valid(m):
		var t := Ilha.tempo; var topo := mundo.farol.global_position + Vector3(0, 25.0, 0) - op.global_position; pi.global_position = op.global_position + topo.normalized() * 17.0 + Vector3(sin(t * 0.7) * 0.5 + 0.5, sin(t * 1.1) * 0.3 - 2.0 * smoothstep(4.5, 0.5, t - nasce), 0); var a := m.corpo.onde("mao.D"); var d := pi.global_position + Vector3(0, 0.1, 0) - a; pi.look_at(op_de(m), Vector3.UP); pi.rotate_object_local(Vector3.BACK, sin(t * 1.7) * 0.28); pi.rotate_object_local(Vector3.RIGHT, 0.35)
		linha.global_transform = Transform3D(Basis(Quaternion(Vector3.UP, d.normalized())).scaled_local(Vector3(1, d.length(), 1)), a + d * 0.5); await quadro()
func op_de(m: June) -> Vector3: return m.global_position + Vector3(0, 1.0, 0)

# ------------------------------------------------------------------ final 1: queimar tudo
func final_1() -> void:
	var u := june; var al: Node3D = mundo.alavanca; jg.travado = true; bicho_para(); await encara(func() -> Vector3: return al.global_position + Vector3(0, 0.12, 0), 0.9, 3.0)
	if j.volta_em == "covas1": await _covas(); return
	if j.volta_em != "queima1": await _lembrar()
	u.da_mao = false; u.por_em(_na_torre(JUNTO_DA_LENTE), 1.2); u.cara = {"medo": 0.25, "dor": 0.0, "sorriso": 0.1}; u.luz_doi = false; u.olhar = (func() -> Vector3: return jg.camera.global_position); await tela.escurecer(0.0, 0.9)
	Voz.som("alca_3", al, 2.0); Voz.som("cadeado", al, 0.0, 4.0, 0.7); create_tween().tween_property(al, "rotation_degrees:x", 62.0, 0.9).set_trans(Tween.TRANS_BACK); await seg(0.8); jg.tremer(1.4); var q: Variant = Voz.som("queima", mundo.farol, -7.0, 30.0); create_tween().tween_property(mundo.farol, "queima", 1.0, 15.0 / Voz.ritmo).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD); Voz.musica("musica_despedida", -15.0, 4.0)
	encara(u.cabeca, 2.0, 2.2); await conversa([1.6, "j43", 0.7]); u.cara.medo = 0.0; await conversa(["e42", 1.0]); create_tween().tween_property(tela, "branco", 0.45, 9.0 / Voz.ritmo); await conversa(["e28", 0.7]); u.cara.sorriso = 0.7; await conversa(["j17", 1.4]); create_tween().tween_property(tela, "branco", 1.0, 5.0 / Voz.ritmo).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD); await conversa(["j44", 1.6])
	Voz.som("grito", bicho, 6.0, 60.0, 0.8); jg.tremer(3.0); await seg(2.4)
	# e depois nada
	Voz.some(q, 0.05); Voz.musica("", -8.0, 0.1); Voz.calar_mundo(1.0, 0.05); mundo.farol.queima = 0.0; mundo.apagar_tudo(); _ilha_vazia("noite", 0.0); jg.sem_luz = true; jg.agacha = 0.75; await seg(1.6); tela.preto = 1.0; tela.branco = 0.0
	var cp := _capa_no_chao(_na_torre(JUNTO_DA_LENTE)); var lu := SpotLight3D.new(); mundo.farol.add_child(lu); _lixo.append(lu); lu.position = JUNTO_DA_LENTE + Vector3(-0.7, 2.6, -0.5); lu.look_at(cp.global_position); lu.spot_range = 5.0; lu.spot_angle = 30.0; lu.light_color = Color(0.52, 0.66, 0.90); lu.light_energy = 2.0; lu.shadow_enabled = true
	await seg(2.2); jg.travado = true; await tela.escurecer(0.0, 4.0); await conversa([0.8, "e43", 1.2]); var ergue := create_tween(); ergue.tween_property(jg, "agacha", 0.0, 2.2).set_trans(Tween.TRANS_SINE); jg.travado = false; jg.limite_vel = 1.1
	var t := toque(cp, Vector3(0, 0.15, 0), Vector3(0.9, 0.5, 0.9), "A capa dela", Callable(), 0.0); get_tree().create_timer(14.0, false).timeout.connect(func() -> void: if is_instance_valid(t) and not t.is_queued_for_deletion(): objetivo("Procure por ela")); await t.usado; t.queue_free(); objetivo(""); jg.travado = true; Voz.som("casaco_4", jg, -4.0); ergue.kill(); create_tween().tween_property(jg, "agacha", 1.0, 1.8).set_trans(Tween.TRANS_SINE); encara(func() -> Vector3: return cp.global_position + Vector3(0, 0.1, 0), 2.0, 2.0); await conversa([2.2, "e46", 2.4, "e44", 2.6]); await tela.escurecer(1.0, 3.0); cp.queue_free()
	await _covas()

## Amanhece: duas covas na grama. E, à noite, o farol aceso.
func _covas() -> void:
	_ilha_vazia("amanhecer", 0.06); Voz.calar_mundo(0.0, 3.0); var frente := Vector3(-0.8, 0, 0.6); var lado := Vector3(0.6, 0, 0.8); var me := _chao(20.0, -24.0); var gr := rad_to_deg(atan2(frente.x, frente.z))
	var a := _chao(me.x - lado.x * 0.95, me.z - lado.z * 0.95); var b := _chao(me.x + lado.x * 0.95, me.z + lado.z * 0.95); por("cruz", self, a, Vector3(0, gr + 4.0, 0)); por("cruz", self, b, Vector3(0, gr - 3.0, 0))
	var ca := por("capa_aberta", self, Vector3.ZERO, Vector3(88, gr - 3.0, 0)); ca.scale = Vector3(0.76, 0.70, 0.52); ca.global_position = b + Vector3(0, 0.50, 0) + frente * 0.055 # pendurada na cruz pela gola, murcha
	var pe := b + frente * 0.72; var laje := por("pedra_chata", self, _chao(pe.x, pe.z) + Vector3(0, 0.06, 0), Vector3(0, gr + 12.0, 0)); laje.scale = Vector3(0.34, 0.5, 0.34); await get_tree().physics_frame; await get_tree().physics_frame; por("lata_june", self, _chao(pe.x + 0.13, pe.z + 0.06), Vector3(0, gr + 24.0, 0)); por("toca_fitas", self, _chao(pe.x - 0.14, pe.z - 0.16), Vector3(0, gr - 20.0, 0))
	var c := _vista(me + frente * 5.2 + Vector3(0, 1.45, 0), me + Vector3(0, 0.72, 0), 42.0); create_tween().tween_property(c.preso, "global_position", me + frente * 3.7 + lado * 0.35 + Vector3(0, 1.2, 0), 12.0); var m: Variant = Voz.laco("manha", null, -8.0); await seg(0.8); await tela.escurecer(0.0, 3.0); await seg(7.0); await tela.escurecer(1.0, 2.5); Voz.some(m, 2.0)
	# e à noite, a luz
	_ilha_vazia("noite", 0.10); mundo.energia_ja(true, true); mundo.farol.forca = 1.0; var fl: Vector3 = mundo.farol.global_position; var tr := (me - fl) * Vector3(1, 0, 1); var ob := _chao(me.x + tr.normalized().x * 5.5, me.z + tr.normalized().z * 5.5); _vista(ob + Vector3(0, 1.5, 0), fl + Vector3(0, 10.5, 0), 60.0); Voz.musica("musica_despedida", -13.0, 3.0); await seg(1.2); await tela.escurecer(0.0, 3.0); await conversa([1.6, "e29", 3.0]); await tela.escurecer(1.0, 3.0); await tela.frase("Você manteve a luz.", 4.0)

func bicho_para() -> void:
	if not is_instance_valid(bicho): soltar(mundo.portas.farol.global_position, Criatura.PARADA); bicho.entrar_na_escada(mundo.farol, 17.0); bicho.subida = 0.0
	bicho.visible = true
func _de_la(n: Node3D) -> void: for g: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false): g.material_override = load("res://materiais/mao_casaco.tres")
func _capa_no_chao(p: Vector3) -> Node3D:
	var n := Node3D.new(); add_child(n); n.global_position = p; var ca: Node3D = load("res://modelos/capa_aberta.glb").instantiate(); n.add_child(ca); ca.position = Vector3(0.10, 0.0, -0.06); ca.rotation.y = -0.5; ca.scale = Vector3(1.10, 0.30, 1.05); _de_la(ca) # o casaco dele, embaixo da capa dela
	for b: StaticBody3D in ca.find_children("*", "StaticBody3D", true, false): b.collision_layer = 0
	var c: Node3D = load("res://modelos/capa_aberta.glb").instantiate(); n.add_child(c); c.position.y = 0.012; c.scale = Vector3(0.84, 0.42, 0.80)
	for b: StaticBody3D in c.find_children("*", "StaticBody3D", true, false): b.collision_layer = 0
	n.rotation.y = 0.7; return n

# ------------------------------------------------------------------ final 2: apagar a luz
func _abaixa(a: Node) -> void: await seg(2.6); if is_instance_valid(a): create_tween().tween_property(a, "volume_db", -16.0, 1.2) # a queda da luz passa e deixa ele falar
func final_2() -> void:
	var u := june; var cv: Node3D = mundo._chave_luz; jg.travado = true; bicho_para(); await encara(func() -> Vector3: return cv.global_position, 0.7, 3.0); Voz.som("interruptor", cv, 3.0); create_tween().tween_property(cv, "rotation_degrees:x", 60.0, 0.12); await seg(0.15)
	mundo.apagar_tudo(); jg.lanterna_ligada = false; _abaixa(Voz.som("apagao", mundo.farol, -1.0, 30.0)); Voz.calar_mundo(0.8, 2.5); Ilha.tempestade_alvo = 0.35; u.cara = {"medo": 0.0, "dor": 0.0, "sorriso": 0.45}; bicho.apagada = true; bicho.visible = false; bicho.modo = Criatura.PARADA; Ilha.perigo = 0.0
	encara(u.cabeca, 1.6, 2.2); await seg(1.8); u.da_mao = true; jg.segurando_mao = 1.0; u.modo = June.VAI; u.rapidez = 0.9; var f := u.global_position - jg.global_position; f.y = 0.0; u.destino = jg.global_position + f.normalized() * 0.75; create_tween().tween_property(jg, "agacha", 0.55, 1.6); await conversa([1.2, "e16", 1.0, "j4", 1.6]); await tela.escurecer(1.0, 3.2); jg.segurando_mao = 0.0
	# os dois, longe, num barco pequeno
	_ilha_vazia("noite", 0.03); jg.agacha = 0.0; Voz.calar_mundo(0.0, 2.0); var bar := BarcoCena.new(); add_child(bar); bar.montar(mundo, Vector3(70, 0, 330), 0.6, "ellis", false); bar.ritmo = 0.0; bar.set_process(false); bar.rumo = Vector3(0.35, 0, 1).normalized(); bar.vel = 0.5
	var fi := Corpo.new(); bar.casco.add_child(fi); fi.montar("june"); _de_blusa(bar.quem); _no_barco(bar, fi); Voz.fontes["JUNE"] = fi
	var c := entrar_em_cena(bar.casco, Vector3(-2.55, 1.18, 1.35), 0.0, 40.0); c.firme = 0.75; c.limite = Vector2(0.10, 0.06); c.frente = atan2(-(0.05 + 2.55), -(-0.1 - 1.35)); c.inclina = -0.17; var lu := SpotLight3D.new(); bar.casco.add_child(lu); lu.position = Vector3(-3.4, 3.2, 1.0); lu.look_at(bar.casco.to_global(Vector3(-0.1, 0.5, 0))); lu.spot_range = 9.0; lu.spot_angle = 24.0; lu.light_color = Color(0.55, 0.68, 0.92); lu.light_energy = 3.4; lu.shadow_enabled = true; lu.light_volumetric_fog_energy = 0.0
	Voz.musica("musica_despedida", -16.0, 4.0); await seg(1.0); await tela.escurecer(0.0, 3.6); await conversa([2.4, "j45", 1.6, "e45", 3.0])
	# a câmera desce até a água; lá embaixo, uma luzinha
	var g := _luz_no_fundo(bar.casco); var w := create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT).set_parallel(); w.tween_property(c, "pos", Vector3(-2.9, 1.02, 1.95), 9.0 / Voz.ritmo); w.tween_property(c, "inclina", -0.74, 9.0 / Voz.ritmo); w.tween_property(c, "frente", c.frente + 0.30, 9.0 / Voz.ritmo); w.tween_property(g, "transparency", 0.0, 5.0 / Voz.ritmo).set_delay(4.0 / Voz.ritmo); await w.finished; Voz.som("garganta", bar.casco, -14.0, 6.0, 0.6); await seg(3.4)
	await tela.escurecer(1.0, 3.0); await tela.frase("Naquela noite, a luz se apagou em Carrow Rock.", 4.2); await seg(0.8); await tela.frase("Talvez exista um lugar longe o bastante do mar.", 4.6); bar.desmontar()

## O corpo inteiro dele, depois de dar o casaco: a mesma roupa, de tricô.
func _de_blusa(c: Corpo) -> void:
	for me: MeshInstance3D in c.malhas: for i in me.mesh.get_surface_count(): var mt := me.mesh.surface_get_material(i); if mt and mt.resource_path.ends_with("casaco_pesado.tres"): me.set_surface_override_material(i, load("res://materiais/la_escura.tres"))

## Abraçados no banco: ele segura, ela encosta a cabeça e vai ficando mole de sono.
func _no_barco(bar: BarcoCena, fi: Corpo) -> void:
	var ca := CasacoDado.new(); ca.sentada = true; ca.quem = null; fi.add_child(ca); var pronto := false; var mg := fi.parte("_capa_mangas"); if mg: mg.visible = false # os braços dela estão por baixo da lã
	var el := bar.quem; fi.rotation.y = -PI / 2; fi.position = Vector3(-0.09, 0.545 - fi.rest("quadril").y, 0.285); el.position = Vector3(-0.07, 0.52 - el.rest("quadril").y, -0.10); var sono := 0.0
	while is_instance_valid(bar) and is_instance_valid(fi):
		var dt := get_process_delta_time(); var t := Ilha.tempo; bar._mexer_remos_parados(dt); sono = move_toward(sono, 1.0, dt / 14.0); var r := sin(t * 1.25)
		el.gira("quadril", Vector3(4, 0, 0)); el.gira("coluna", Vector3(9 + r * 0.8, 0, -4)); el.gira("peito", Vector3(8 + r, 8, -5)); el.gira("pescoco", Vector3(10, 18, -8)); el.gira("cabeca", Vector3(10 + sin(t * 0.4) * 2.0, 16, -9)); el.aplicar(); fi.gira("quadril", Vector3(5, 0, 2)); fi.gira("coluna", Vector3(6, 0, 4)); fi.gira("peito", Vector3(4 + r * 1.2, 2, 5 + 2.0 * sono)); fi.gira("pescoco", Vector3(lerpf(0.0, 6.0, sono), 4, 7)); fi.gira("cabeca", Vector3(lerpf(-2.0, 6.0, sono), 8, 11)); fi.aplicar()
		for l: String in ["E", "D"]: var s := 1.0 if l == "E" else -1.0; el.alcanca("coxa." + l, "canela." + l, "pe." + l, el.rest("quadril") + Vector3(s * 0.15, -0.39, 0.50), Vector3(s * 0.25, 1, 0.5)); fi.alcanca("coxa." + l, "canela." + l, "pe." + l, fi.rest("quadril") + Vector3(s * 0.08, -0.25, 0.36), Vector3(s * 0.15, 1, 0.5))
		el.aplicar(); fi.aplicar(); for l: String in ["E", "D"]: el.firma("pe." + l, Quaternion(Vector3.RIGHT, -0.15)); fi.firma("pe." + l, Quaternion(Vector3.RIGHT, 0.35))
		# o braço dele em volta dela, a outra mão por cima da mão dela
		var inv := el.global_transform.affine_inverse(); var costas := inv * fi.ponto("peito", Vector3(-0.10, 0.02, 0.10)); var colo := inv * fi.ponto("quadril", Vector3(0.02, 0.12, 0.20)); var li := fi.global_transform.affine_inverse(); var perto := "E" if (inv * fi.global_position).x > 0.0 else "D"; var outra := "D" if perto == "E" else "E"; var sp := 1.0 if perto == "E" else -1.0; var fora := "E" if el.global_position.distance_squared_to(fi.onde("braco.E")) > el.global_position.distance_squared_to(fi.onde("braco.D")) else "D"
		var no_ombro := inv * (fi.onde("braco." + fora) + fi.global_basis * Vector3(0.125 if fora == "E" else -0.125, -0.030, 0.015)) # passa por trás dela e descansa no ombro de fora
		el.alcanca("braco." + perto, "antebraco." + perto, "mao." + perto, no_ombro, Vector3(0.3 * sp, 0.1, -1)); el.alcanca("braco." + outra, "antebraco." + outra, "mao." + outra, colo, Vector3(-0.8 * sp, -0.8, -0.3)); el.aplicar(); el.mao_para(perto, Vector3(0.15 * sp, -0.75, 0.65), Vector3(-sp, -0.35, 0.1)); el.mao_para(outra, Vector3(0.7 * sp, -0.2, 0.7), Vector3(0, -1, 0)); el.dedos(perto, 0.4); el.dedos(outra, 0.45); el.aplicar()
		for l: String in ["E", "D"]: fi.alcanca("braco." + l, "antebraco." + l, "mao." + l, li * el.to_global(colo) + Vector3((0.05 if l == "E" else -0.05), -0.03, 0.02), Vector3(0.5 if l == "E" else -0.5, -1, -0.3))
		fi.aplicar(); for l: String in ["E", "D"]: fi.mao_para(l, Vector3(-0.4 if l == "E" else 0.4, -0.2, 1), Vector3(0, -1, 0)); fi.dedos(l, 0.45)
		ca.chao = fi.to_global(Vector3(0, 0.05, 0)).y; if not pronto: pronto = true; ca.pronto(fi)
		else: ca.mover(fi, dt)
		fi.forma("sorriso", 0.25); fi.rosto(dt, Voz.falando != "" and Voz.falas[Voz.falando].quem == "JUNE"); fi.forma("pisca", maxf(sono * 0.9, 0.0) if sono > 0.35 else 0.0); el.rosto(dt, Voz.falando != "" and Voz.falas[Voz.falando].quem == "ELLIS"); el.forma("dor", 0.35); el.aplicar(); fi.aplicar(); await quadro()

func _luz_no_fundo(casco: Node3D) -> GeometryInstance3D:
	var m := MeshInstance3D.new(); var q := QuadMesh.new(); q.size = Vector2(3.4, 3.4); m.mesh = q; var mt := StandardMaterial3D.new(); mt.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; mt.blend_mode = BaseMaterial3D.BLEND_MODE_ADD; mt.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; mt.no_depth_test = true; mt.disable_fog = true; var gt := GradientTexture2D.new(); gt.fill = GradientTexture2D.FILL_RADIAL; gt.width = 256; gt.height = 256; gt.fill_from = Vector2(0.5, 0.5); gt.fill_to = Vector2(1.0, 0.5); var gr := Gradient.new(); gr.offsets = PackedFloat32Array([0.0, 0.05, 0.22, 1.0]); gr.colors = PackedColorArray([Color(1.0, 0.95, 0.65), Color(0.50, 0.52, 0.26), Color(0.09, 0.13, 0.09), Color(0, 0, 0)]); gt.gradient = gr; mt.albedo_texture = gt; mt.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED; m.material_override = mt
	casco.add_child(m); m.top_level = true; m.transparency = 1.0; _nada(m, casco); return m
func _nada(m: MeshInstance3D, casco: Node3D) -> void:
	while is_instance_valid(m) and is_instance_valid(casco): var t := Ilha.tempo; m.global_position = casco.global_transform * Vector3(-1.1 + sin(t * 0.5) * 0.35, 0, 1.25 + cos(t * 0.37) * 0.25); m.global_position.y = Ilha.altura_mar(m.global_position.x, m.global_position.z) - 1.6 + sin(t * 0.8) * 0.15; (m.material_override as StandardMaterial3D).albedo_color = Color.WHITE * (0.78 + 0.22 * sin(t * 2.3) * sin(t * 3.7)); await quadro()

# ------------------------------------------------------------------ final 3: largar a lanterna
func final_3() -> void:
	if j.volta_em != "cais3": await _solta_ela()
	await _cais_e_pedras()

func _solta_ela() -> void:
	var u := june; jg.travado = true; bicho_para(); var b := bicho; b.subida = 0.0; await encara(func() -> Vector3: return _na_torre(BEIRA + Vector3(-0.38, 0.1, -0.72)), 0.9, 3.0); create_tween().tween_property(jg, "agacha", 0.8, 0.9); await seg(0.9); jg.sem_luz = true; jg.mao_nua = true
	var la := por("lampiao_solto", mundo.farol, BEIRA + Vector3(-0.38, 0.4, -0.72), Vector3(0, 40, 0), true); Voz.som("lata", la, -6.0, 3.0, 0.7); var fo: OmniLight3D = mundo._lampiao(la, Vector3(0, 0.15, 0), 1.3, 6.5, true, false, ""); fo.shadow_enabled = true; Voz.musica("", -8.0, 1.5); Voz.calar_mundo(0.55, 2.5); Ilha.tempestade_alvo = 0.55; escolha = 3
	await seg(0.8); create_tween().tween_property(jg, "agacha", 0.35, 1.4); u.luz_doi = false; u.cara = {"medo": 0.2, "dor": 0.15, "sorriso": 0.0}; u.olhar = (func() -> Vector3: return jg.camera.global_position); u.modo = June.VAI; u.rapidez = 0.8; u.destino = jg.global_position + (_na_torre(Vector3(0.3, 22.42, -1.75)) - jg.global_position).limit_length(1.35); encara(u.cabeca, 3.0, 2.0); await conversa([2.4, "e52", 1.6]); u.cara.medo = 0.0; u.cara.sorriso = 0.2; await conversa(["j52", 1.8])
	# ela aparece no alto da escada e não ataca
	b.furia = 0.0; b.presenca = 0.5; create_tween().tween_property(jg, "global_position", _na_torre(Vector3(1.15, 22.45, -1.30)), 5.0).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT); b._alto = 18.6; b.subida = 1.05; b.mansa = true; Voz.fontes["???"] = b; encara(func() -> Vector3: return b.corpo.onde("cabeca"), 6.5, 1.6); u.olhar = func() -> Vector3: return b.corpo.onde("cabeca")
	while b._alto < 22.25: await quadro()
	b.modo = Criatura.GUIADA; b.subida = -1.0; b.ereto_alvo = 0.70; b.destino = _na_torre(Vector3(1.50, 22.42, 0.62)); b.rapidez = 0.34; Ilha.perigo = 0.0; b.presenca = 0.0; await conversa([1.0, "e53", 1.8]); await Voz.falar("c51", b, 4.0); await seg(1.6); await conversa(["e54", 1.2])
	# de joelhos, a mão dela na dele
	u.modo = June.VAI; u.rapidez = 0.8; var f := u.global_position - jg.global_position; f.y = 0.0; u.destino = jg.global_position + f.normalized() * 0.82; u.olhar = (func() -> Vector3: return jg.camera.global_position); create_tween().tween_property(jg, "agacha", 1.0, 1.8).set_trans(Tween.TRANS_SINE); encara(u.cabeca, 6.0, 2.0); await seg(1.7); u.modo = June.PARADA; u.da_mao = true; jg.segurando_mao = 1.0; await seg(1.0)
	Voz.musica("musica_caixinha", -22.0, 5.0); await conversa(["j53", 1.4, "e55", 1.8])
	await _ultimo_abraco(u, fo)
	await seg(4.2); b.destino = jg.mao_fixa + (b.global_position - jg.mao_fixa).normalized() * 0.94; b.destino.y = b.global_position.y; b.ereto_alvo = 0.55; b.rapidez = 0.45; await seg(1.6); var vem := b.global_position - jg.mao_fixa; vem.y = 0.0; b.mao_em = jg.mao_fixa + vem.normalized() * 0.09 + Vector3(0, 0.110, 0); # pousa por cima da luva
	await seg(5.0); await tela.escurecer(1.0, 4.0); jg.mao_fixa = Vector3.INF; jg.segurando_mao = 0.0; b.mao_em = null; await seg(1.4)
	la.queue_free()
	u.visible = false
	for n in _aderecos_abraco: n.queue_free()

## Na despedida a June decide quando soltar a mão e vir para o colo.
func _ultimo_abraco(u: June, luz: OmniLight3D) -> void:
	u.da_mao = false
	u.despedida = true
	u.cara = {"medo": 0.12, "dor": 0.18, "sorriso": 0.32}
	jg.mao_fixa = jg.mao_dada
	var abrir := create_tween().set_trans(Tween.TRANS_SINE).set_parallel()
	if u.casaco: u.casaco.cai = true; Voz.som("casaco_5", u, -9.0) # abriu os braços: o casaco dele escorrega para o chão
	abrir.tween_property(u, "abrir_bracos", 1.0, 1.05)
	abrir.tween_property(jg, "mao_fixa", jg.to_global(Vector3(-0.39,0.61,-0.41)), 0.9)
	abrir.tween_property(jg, "agacha", 0.60, 1.55)
	abrir.tween_property(jg.camera, "rotation:x", -0.21, 1.5)
	await seg(1.45)
	await conversa(["j54", 0.5])
	# A mão direita está livre desde que ele pousou o lampião.
	var direita := por("mao_direita", jg, Vector3(0.42,0.26,-0.12), Vector3.ZERO)
	direita.rotation = Vector3(0.4,-0.38,0.85)
	var manga: Node3D = direita.find_child("*_manga*", true, false)
	jg.blusa(direita)
	var pulso := Node3D.new()
	direita.add_child(pulso)
	pulso.position = Jogador.PULSO
	manga.reparent(pulso)
	# Recalcula a direção da manga enquanto a mão gira para envolver a June.
	_ajustar_manga(direita, pulso)
	u.modo = June.VAI
	u.destino = jg.to_global(Vector3(-0.105,0,-0.42))
	u.rapidez = 0.54
	u.cara.medo = 0.0
	u.cara.dor = 0.0
	u.cara.sorriso = 0.6
	var acolher := create_tween().set_parallel().set_trans(Tween.TRANS_SINE)
	acolher.tween_property(direita, "position", Vector3(0.19,0.85,-0.47), 1.4)
	acolher.tween_property(direita, "rotation", Vector3(-0.16,0.46,0.88), 1.4)
	acolher.tween_property(jg, "mao_fixa", jg.to_global(Vector3(-0.36,0.90,-0.54)), 1.25)
	acolher.tween_property(u, "abrir_bracos", 0.0, 0.95).set_delay(0.32)
	acolher.tween_property(jg.camera, "rotation:x", -0.23, 1.6)
	await seg(0.43)
	u.abraco_alvo = 1.0
	Voz.som("casaco_3", jg, -6.0)
	await conversa(["e56", 1.0])
	u.modo = June.PARADA
	u.vel = Vector3.ZERO
	u.cara.sorriso = 0.43
	# Encosta a cabeça no ombro dele enquanto fecha os olhos.
	var encostar := create_tween().set_parallel().set_trans(Tween.TRANS_SINE)
	encostar.tween_property(u,"global_position",jg.to_global(Vector3(-0.215,0,-0.44)),1.65)
	encostar.tween_property(u.corpo,"position",Vector3(0,-0.13,0),1.65) # a cabeça dela fica no peito dele, não na vista
	encostar.tween_property(jg.camera,"rotation:x",-0.31,1.65)
	create_tween().set_trans(Tween.TRANS_SINE).tween_property(u,"olhos_fechados",1.0,1.15)
	await conversa(["j17", 1.2])
	Voz.musica("", -8.0, 0.8)
	Voz.calar_mundo(1.0, 0.75)
	get_tree().create_timer(3.2, false).timeout.connect(func() -> void: Voz.calar_mundo(0.86, 6.0)) # o silêncio pesa um instante; depois volta um fio de vento, senão parece defeito
	# O tecido perde o volume devagar, preso entre os dois antebraços.
	# Baixa o olhar até os braços antes que a silhueta perca a opacidade.
	var olhar_colo := create_tween().set_trans(Tween.TRANS_SINE)
	olhar_colo.tween_property(jg.camera,"rotation:x",-1.04,1.95)
	await olhar_colo.finished
	# Mantém a capa vestida no mesmo esqueleto, inclusive mangas e botões.
	var olhinhos := u.corpo.parte("_olhos"); if olhinhos: olhinhos.visible = false # já estão fechados: por dentro da pálpebra não se vê nada
	var nada := ShaderMaterial.new(); nada.shader = Shader.new(); nada.shader.code = "shader_type spatial; void fragment() { discard; }"
	for m: MeshInstance3D in u.corpo.malhas:
		for i in m.mesh.get_surface_count():
			var mt := m.mesh.surface_get_material(i)
			if mt and mt.resource_path.get_file() in ["mucosa.tres", "dentes.tres"]: m.set_surface_override_material(i, nada)
	var some := create_tween().set_parallel().set_trans(Tween.TRANS_SINE)
	for m in u.corpo.malhas:
		if not String(m.name).contains("_capa"): some.tween_property(m,"transparency",1.0,1.55)
	some.tween_property(u,"ceder",1.0,2.2).set_delay(0.4)
	some.tween_property(u.corpo,"scale",Vector3(0.74,0.92,0.28),2.1).set_delay(0.55)
	some.tween_property(u.corpo,"rotation:x",0.21,2.25).set_delay(0.5)
	some.tween_property(u.corpo,"position",u.to_local(jg.to_global(Vector3(-0.09,-0.10,-0.57))),2.25).set_delay(0.5)
	some.tween_property(jg,"mao_fixa",jg.to_global(Vector3(-0.18,0.80,-0.415)),2.5)
	some.tween_property(direita,"position",Vector3(-0.032,0.774,-0.405),2.5)
	some.tween_property(jg.camera,"rotation:x",-0.85,3.4)
	some.tween_property(luz,"light_energy",luz.light_energy*0.48,2.5)
	await some.finished
	for m in u.corpo.malhas:
		if not String(m.name).contains("_capa"): m.visible = false
	Voz.som("casaco_6", jg, -10.0)
	# A capa fica no colo. Ele oferece a mão esquerda à criatura.
	await seg(1.65)
	var solta := create_tween().set_parallel().set_trans(Tween.TRANS_SINE)
	solta.tween_property(jg,"mao_fixa",jg.to_global(Vector3(-0.34,0.88,-0.54)),1.8)
	solta.tween_property(jg.camera,"rotation:x",-0.40,2.2)
	# O lado que perdeu o apoio cai, girando em torno da mão direita.
	var apoio := direita.global_position
	var eixo_pano := jg.global_basis.z
	var pano := u.corpo.global_transform
	solta.tween_method(func(a: float) -> void:
		var giro := Basis(eixo_pano,a)
		u.corpo.global_transform = Transform3D(giro*pano.basis,apoio+giro*(pano.origin-apoio))
	,0.0,0.34,1.35).set_delay(0.2)
	await solta.finished
	# Os acessórios são retirados já no preto, antes do amanhecer.
	_aderecos_abraco = [direita]

func _ajustar_manga(mao: Node3D, pulso: Node3D) -> void:
	while is_instance_valid(mao):
		var eixo := mao.transform.affine_inverse() * Vector3(0.34,0.72,0.13) - pulso.position
		pulso.basis = Basis(Quaternion(Jogador.MANGA.normalized(), eixo.normalized()))
		await quadro()

var _aderecos_abraco: Array[Node3D] = []

func _cais_e_pedras() -> void:
	_ilha_vazia("amanhecer", 0.10); mundo.apagar_tudo(); if mundo.barco: mundo.barco.visible = false
	Voz.calar_mundo(0.0, 3.0); var bar := BarcoCena.new(); add_child(bar); bar.montar(mundo, Vector3(6.4, 0, 138.5), -PI / 2, "harlan", false); bar.ritmo = 0.0; Voz.fontes["HARLAN"] = bar.quem; var pd := por("pedra_chata", self, _chao(-6.5, 119.5) - Vector3(0, 0.10, 0), Vector3(0, 30, 0)); await get_tree().physics_frame; await get_tree().physics_frame; var tp := _chao(pd.global_position.x, pd.global_position.z); var cd := por("capa_dobrada", self, tp + Vector3(-0.12, 0, 0), Vector3(0, 12, 0)); cd.scale = Vector3(1.15, 0.8, 1.15); _de_la(cd); por("capa_dobrada", self, tp + Vector3(-0.12, 0.055, 0), Vector3(0, 24, 0)); _apagado(por("lampiao_solto", self, tp + Vector3(0.24, 0, 0.05), Vector3(0, -30, 0)))
	bar.olhar = (func() -> Vector3: return Vector3(-6, 3, 119)); var c := _vista(tp + Vector3(-1.1, 0.75, -1.9), tp + Vector3(0.35, 0.08, 0.6), 42.0); var ma: Variant = Voz.laco("manha", null, -10.0); await seg(1.0); await tela.escurecer(0.0, 3.0); await seg(2.6); await tela.escurecer(1.0, 0.5); var v2 := bar.casco.global_position; _vista(v2 + Vector3(-3.3, 1.5, -2.6), v2 + Vector3(0, 0.75, 0), 40.0); tela.escurecer(0.0, 0.7); await _fala_de(bar, "h52"); await seg(1.4); chiado(true, -12.0, get_viewport().get_camera_3d()); await conversa(["e57", 0.6]); chiado(false, -12.0, get_viewport().get_camera_3d())
	bar.olhar = (func() -> Vector3: return Vector3(84, 22, -16)); await seg(3.2); bar.olhar = (func() -> Vector3: return bar.casco.to_global(Vector3(-0.6, 0.1, 0.25))); await seg(2.6); bar.rumo = Vector3(0.02, 0, 1).normalized(); bar.vel = 1.4; create_tween().tween_property(bar, "ritmo", 1.0, 1.0); await seg(5.0); await tela.escurecer(1.0, 2.6); Voz.some(ma, 1.5); bar.desmontar()
	# noite, maré baixa: uma luzinha e duas sombras
	_ilha_vazia("noite", 0.0); mundo.apagar_tudo(); mundo.farol.forca = 0.0; mundo.boias(false); var pr := _chao(-108.0, 22.0); await _duas_sombras(pr); await seg(1.0); await tela.escurecer(0.0, 4.0); await seg(2.0); await Voz.falar("e58", _homem); await seg(3.0); await tela.escurecer(1.0, 4.0); await tela.frase("Dessa vez, ele não soltou.", 4.6)

func _apagado(l: Node3D) -> void:
	for g: GeometryInstance3D in l.find_children("*", "GeometryInstance3D", true, false): g.set_instance_shader_parameter("ligado", 0.0)

func _fala_de(bar: BarcoCena, cod: String) -> void: bar.falando = true; await Voz.falar(cod); bar.falando = false
var _homem: Corpo
func _duas_sombras(p: Vector3) -> void:
	var pd := por("pedra_chata", self, p - Vector3(0, 0.05, 0), Vector3(0, 70, 0)); pd.scale = Vector3.ONE * 1.5; await get_tree().physics_frame; await get_tree().physics_frame; var tp := _chao(p.x, p.z); var mar := Vector3(-1, 0, 0.12).normalized(); var lado := Vector3(-mar.z, 0, mar.x)
	_homem = gente("ellis", self, Vector3.ZERO, 0.0); _de_blusa(_homem); _homem.global_position = tp + lado * 0.45 + Vector3(0, 0.12 - _homem.rest("quadril").y, 0); _homem.rotation.y = atan2(mar.x, mar.z); var b := soltar(tp - lado * 0.75, Criatura.PARADA); b.global_position.y = tp.y; b._giro = atan2(mar.x, mar.z); b.ereto = 0.62; b.ereto_alvo = 0.62; b.apagada = true; b.presenca = 0.0; b.olhar_para = tp + mar * 30.0 + Vector3(0, 1.0, 0); b.mao_em = null; var la := por("lampiao_solto", self, tp + mar * 0.55 + lado * 0.05, Vector3.ZERO, true); var fo: OmniLight3D = mundo._lampiao(la, Vector3(0, 0.15, 0), 1.3, 7.0, true, false, ""); fo.shadow_enabled = true
	_sentado(_homem); var c := _vista(tp - mar * 11.5 + lado * 1.6 + Vector3(0, 1.9, 0), tp + Vector3(0, 0.9, 0), 26.0); c.limite = Vector2(0.05, 0.03); create_tween().tween_property(c.preso, "global_position", tp - mar * 14.0 + lado * 2.0 + Vector3(0, 2.3, 0), 26.0)
func _sentado(c: Corpo) -> void:
	while is_instance_valid(c):
		var r := sin(Ilha.tempo * 1.2); c.gira("quadril", Vector3(6, 0, 0)); c.gira("coluna", Vector3(14 + r, 0, 0)); c.gira("peito", Vector3(10 + r, 0, -2)); c.gira("cabeca", Vector3(4, 8.0 * sin(Ilha.tempo * 0.21), 0)); c.aplicar()
		for l: String in ["E", "D"]: var s := 1.0 if l == "E" else -1.0; c.alcanca("coxa." + l, "canela." + l, "pe." + l, c.rest("quadril") + Vector3(s * 0.13, -0.28, 0.52), Vector3(s * 0.2, 1, 0.6)); c.alcanca("braco." + l, "antebraco." + l, "mao." + l, c.rest("quadril") + Vector3(s * 0.05, 0.22, 0.42), Vector3(s, -0.5, -0.4))
		c.aplicar(); await quadro()

# ------------------------------------------------------------------ depois de qualquer um
func _depois(n: int) -> void:
	tela.preto = 1.0; Ilha.ver_final(n); Ilha.esquecer_noite(); Voz.calar_mundo(0.7, 1.0); await seg(1.2); await tela.frase("Para quem ainda deixa uma luz acesa.", 4.6, 30); Voz.musica("musica_menu", -10.0, 2.0); await tela.creditos(); j.voltar_ao_menu()
