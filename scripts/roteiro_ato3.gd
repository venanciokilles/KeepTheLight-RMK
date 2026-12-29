class_name RoteiroAto3
extends RoteiroAto2
## A menina que conta a luz, e o caminho de volta de mãos dadas.


func trazer_june(p: Vector3, g: float) -> June:
	if not is_instance_valid(june): june = June.criar(self, j, p, g); Voz.fontes["JUNE"] = june.corpo
	else: june.por_em(p, g)
	return june

func dar_as_maos(sim: bool) -> void:
	jg.segurando_mao = 1.0 if sim else 0.0; june.modo = June.MAO if sim else June.PARADA; jg.limite_vel = 1.55 if sim else INF

# ------------------------------------------------------------------ 10. a casa da sirene
func cena_10() -> void:
	var s: Node3D = mundo.nomeados.CasaDaSirene; var p: Porta = mundo.portas.sirene; objetivo("Abra a velha casa da sirene, ao norte da trilha"); Voz.musica("musica_tensao", -20.0, 10.0)
	var u := trazer_june(s.to_global(Vector3(-0.10, 0.24, -1.45)), PI); u.tirar_casaco(); u.modo = June.JOELHOS; u.joelhos = 1.0; u.escreve = 1.0
	if j.volta_em == "abraco":
		Ilha.marcar(&"casa_sirene_aberta"); _destrancou(); p._usar(0.1); colocar(s.to_global(Vector3(0, 0.3, 1.0)), 0.0); jg.lanterna_ligada = false; u.joelhos = 0.0; u.escreve = 0.0; u.modo = June.PARADA
		u.olhar = func() -> Vector3: return jg.camera.global_position
		_luar(s); await seg(1.0); await _reencontro(u); return
	var partida := jg.global_position; var b: Criatura = null
	while longe(s.global_position) > 24.0:
		await quadro()
		if b == null and jg.global_position.distance_to(partida) > 30.0: b = soltar(_atras(26.0), Criatura.RONDA); b.presenca = 0.75; Voz.fontes["???"] = b
	if b: b.modo = Criatura.RECUA; b.destino = b.global_position + (b.global_position - jg.global_position).normalized() * 60.0
	Voz.musica("", -8.0, 5.0); await ate(func() -> bool: return Voz.livre()); _cantarola_dentro(u)
	p._toque.collision_layer = 0; var t := toque(p, Vector3(0.80, 1.12, 0.0), Vector3(0.5, 0.6, 0.35), "Destrancar", Callable(), 2.6); var ouviu := false
	while not Ilha.tem(&"casa_sirene_aberta"):
		await quadro()
		if not ouviu and jg.alvo == t and jg._seg > 0.5: ouviu = true; Voz.som("chave_velha", p, 0.0); _nas_costas()
		if not t.usado.is_connected(_destrancou): t.usado.connect(_destrancou)
	t.queue_free(); p._toque.collision_layer = 2; objetivo("Entre devagar"); await ate(func() -> bool: return clima.tipo_teto == "sirene" and clima.dentro > 0.75 and s.to_local(jg.global_position).z < 1.75); objetivo("")
	_cala = true; u.escreve = 0.0; await seg(0.9); await conversa([0.4, "j20", 0.5])
	# a luz bate nela
	if _luz_na_mao():
		u.cara.medo = 0.7; u.olhar = jg.camera.global_position; var paciencia := [5.0]; await ate(func() -> bool: paciencia[0] -= get_process_delta_time(); return u.doendo > 0.45 or paciencia[0] < 0.0 or not _luz_na_mao()); if _luz_na_mao(): await conversa(["j21"]); objetivo("Apague a lanterna"); Ilha.aviso.emit("F   apaga e acende a luz")
		await ate(func() -> bool: return not _luz_na_mao()); objetivo("")
	jg.sem_acender = true; _luar(s); await seg(1.4); await conversa(["e32", 0.6]); u.cara.medo = 0.85; u.modo = June.PARADA; u.olhar = func() -> Vector3: return jg.camera.global_position
	await seg(1.4); await conversa(["j22", 0.8, "j23"])
	await _reencontro(u)

func _reencontro(u: June) -> void:
	calma = 1.4
	objetivo("Fale com ela"); var d := toque(u, Vector3(0, 0.8, 0), Vector3(1.2, 1.7, 0.7), "Dizer: a luz tá acesa, Juninha", Callable()); d.alcance = 0.0; await d.usado; d.queue_free(); objetivo(""); await seg(0.5); await conversa(["e20", 0.9])
	# ela corre e abraça
	jg.travado = true; u.cara.medo = 0.0; u.cara.sorriso = 0.35; Voz.falar("j24"); Voz.musica("musica_caixinha", -17.0, 4.0); await seg(2.3); u.modo = June.VAI; u.rapidez = 2.1; _corrida = Voz.som("botinhas", u, -4.0, 3.0)
	await _abraca(true); await ate(func() -> bool: return Voz.livre()); await seg(2.8); await conversa(["j25", 1.0, "e34", 1.8]); await _abraca(false); await conversa(["e33", 0.7, "j30", 0.6])
	jg.travado = false; Ilha.marcar(&"june_solta"); objetivo("Dê a capa a ela"); var c := toque(u, Vector3(0, 0.75, 0), Vector3(0.9, 1.4, 0.45), "Dar a capa", Callable(), 0.9); await c.usado; c.queue_free(); objetivo(""); await _veste(u)
	u.cara.sorriso = 0.65; encara(u.cabeca, 6.0, 1.6); await conversa(["j26", 1.6]); u.cara.sorriso = 0.15; encara(u.cabeca, 4.5, 1.3); await conversa(["j12"]); create_tween().tween_property(jg, "agacha", 0.0, 3.8).set_trans(Tween.TRANS_SINE); Voz.musica("", -8.0, 6.0)
	# ele não consegue olhar para ela
	jg.travado = true; var w := create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT); w.tween_property(jg.camera, "rotation:x", -0.85, 3.4); w.parallel().tween_property(jg, "rotation:y", jg.rotation.y + 0.75, 3.9); await seg(1.2); await conversa(["e27"]); await seg(5.0)
	await conversa(["j28", 0.4]); encara(u.cabeca, 1.8, 2.6); await seg(0.9); u.cara.sorriso = 0.35; await conversa(["e35", 0.4]); jg.travado = false; jg.sem_acender = false; Ilha.marcar(&"capa_dada")

## A claridade fria que entra pela janela: sem lanterna, é o que mostra o rosto dela.
func _luar(s: Node3D) -> void:
	var l := SpotLight3D.new(); s.add_child(l); _lixo.append(l); l.position = Vector3(2.35, 2.05, -0.55); l.look_at(s.to_global(Vector3(-0.35, 0.85, -0.75))); l.spot_range = 7.5; l.spot_angle = 40.0; l.spot_angle_attenuation = 1.6; l.light_color = Color(0.50, 0.66, 0.92); l.light_energy = 0.0; l.shadow_enabled = true; l.light_volumetric_fog_energy = 1.2
	var o := OmniLight3D.new(); s.add_child(o); _lixo.append(o); o.position = Vector3(1.4, 2.2, 1.0); o.omni_range = 4.0; o.light_color = Color(0.45, 0.60, 0.88); o.light_energy = 0.0; o.light_volumetric_fog_energy = 0.0; o.light_specular = 0.2
	# o luar que bate na parede e volta: chega de frente, acompanha o rosto dela e não clareia o quarto
	var r := SpotLight3D.new(); s.add_child(r); _lixo.append(r); r.position = Vector3(2.05, 1.85, 1.30); r.spot_range = 4.5; r.spot_angle = 24.0; r.spot_angle_attenuation = 0.8; r.spot_attenuation = 0.8; r.light_color = Color(0.56, 0.71, 1.0); r.light_energy = 0.0; r.light_volumetric_fog_energy = 0.0; r.light_specular = 0.35; r.shadow_enabled = false
	# e um resto de brasa por trás, para soltar o cabelo do escuro
	var v := OmniLight3D.new(); s.add_child(v); _lixo.append(v); v.position = Vector3(0.95, 1.15, -1.35); v.omni_range = 2.6; v.light_color = Color(1.0, 0.56, 0.26); v.light_energy = 0.0; v.light_volumetric_fog_energy = 0.0; v.light_specular = 0.4
	var w := create_tween().set_trans(Tween.TRANS_SINE); w.tween_property(l, "light_energy", 6.2, 3.5); w.parallel().tween_property(o, "light_energy", 0.70, 3.5); w.parallel().tween_property(r, "light_energy", 1.9, 4.5); w.parallel().tween_property(v, "light_energy", 0.36, 4.5)
	while is_instance_valid(r) and is_instance_valid(june): r.look_at(june.cabeca() - Vector3(0, 0.12, 0)); await quadro()

func _luz_na_mao() -> bool: return jg.velha_ligada if jg.na_velha else jg.lanterna_ligada
var _cala := false
func _cantarola_dentro(u: June) -> void:
	while not _cala and is_instance_valid(u):
		if Voz.livre(): await Voz.falar("j5", u.corpo, 7.0)
		await seg(6.0)
## De costas para o escuro, com a chave na mão: alguma coisa respira perto.
func _nas_costas() -> void:
	await seg(0.7); var n := Node3D.new(); add_child(n); var f := jg.camera.global_basis.z; n.global_position = jg.camera.global_position + Vector3(f.x, 0, f.z).normalized() * 6.0 + jg.global_basis.x * 2.0; Voz.som("garganta", n, 2.0, 5.0); await seg(9.0); n.queue_free()
func _destrancou() -> void:
	var p: Porta = mundo.portas.sirene; Voz.som("cadeado", p, 0.0); for c in p.get_children(): if c.scene_file_path.ends_with("cadeado.glb"): c.visible = false
	p.trancada = false; p._toque.texto = "Abrir"; Ilha.marcar(&"casa_sirene_aberta")

## Ela vem até ele e se agarra; ele se ajoelha.
var _corrida: Node ## os passinhos dela, até chegar nele
func _abraca(sim: bool) -> void:
	if sim:
		var f := june.global_position - jg.global_position; f.y = 0.0; f = f.normalized(); june.destino = jg.global_position + f * 0.42 - jg.global_basis.x * 0.10; encara(june.cabeca, 1.7, 3.5); var w := create_tween(); w.tween_property(jg, "agacha", 0.24, 1.7).set_trans(Tween.TRANS_SINE); var t := 0.0
		while t < 2.6 and Vector2(june.global_position.x - june.destino.x, june.global_position.z - june.destino.z).length() > 0.12: t += get_process_delta_time(); await quadro()
		Voz.some(_corrida, 0.12); june.modo = June.PARADA; june.abraco_alvo = 1.0; jg.segurando_mao = 1.0; Voz.som("casaco_3", jg, -4.0); jg.tremer(0.18); w = create_tween().set_trans(Tween.TRANS_SINE); w.tween_property(jg.camera, "rotation:x", -0.62, 2.2); w.parallel().tween_property(jg, "rotation:y", jg.rotation.y - 0.10, 2.2)
	else:
		june.abraco_alvo = 0.0; jg.segurando_mao = 0.0; var f := june.global_position - jg.global_position; f.y = 0.0; june.modo = June.VAI; june.de_re = true; june.rapidez = 0.48; june.destino = jg.global_position + f.normalized() * 0.92; encara(june.cabeca, 2.4, 1.9); await seg(2.0); june.modo = June.PARADA; june.de_re = false; june.olhar = func() -> Vector3: return jg.camera.global_position
		create_tween().tween_property(jg, "agacha", 0.55, 1.9).set_trans(Tween.TRANS_SINE)

func _veste(u: June) -> void:
	jg.travado = true; encara(u.cabeca, 1.0, 3.0); var m := por("capa_aberta", jg.camera, Vector3(0.0, -1.0, -0.62), Vector3(66, 0, 4)); m.scale = Vector3.ONE * 0.72; for b: StaticBody3D in m.find_children("*", "StaticBody3D", true, false): b.collision_layer = 0
	for g: GeometryInstance3D in m.find_children("*", "GeometryInstance3D", true, false): g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var gola := Marker3D.new(); m.add_child(gola); gola.position = Vector3(-0.115, 0.47, 0.03); jg.mao_no = gola; jg.segurando_mao = 1.0
	Voz.som("casaco_5", jg, -2.0); var w := create_tween().set_trans(Tween.TRANS_SINE); w.tween_property(m, "position", Vector3(-0.10, -0.32, -0.66), 1.4); await w.finished; await seg(1.4)
	# ele passa a capa em volta dela: o pano toma a vista inteira e, quando desce, ela já está dentro
	Voz.som("casaco_2", jg, 0.0); w = create_tween().set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN); w.tween_property(m, "position", Vector3(0.0, 0.02, -0.36), 0.85); w.parallel().tween_property(m, "rotation_degrees", Vector3(80, 0, 0), 0.85); w.parallel().tween_property(m, "scale", Vector3.ONE * 1.30, 0.85); await w.finished
	u.vestir(true); jg.segurando_mao = 0.0; w = create_tween().set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT); w.tween_property(m, "position", Vector3(0.0, -1.45, -0.62), 0.80); w.parallel().tween_property(m, "rotation_degrees", Vector3(18, 0, 0), 0.50); await w.finished; jg.mao_no = null; jg.mao_fixa = Vector3.INF; jg.mao_dada = Vector3.INF; m.queue_free(); Voz.som("casaco_3", u, -4.0); await seg(1.5)

# ------------------------------------------------------------------ 11. de mãos dadas
var _fim_conversa := false
func cena_11() -> void:
	var casa: Node3D = mundo.nomeados.Casa; var janela := casa.to_global(Vector3(-5.05, 0.0, -1.55))
	if not is_instance_valid(june): trazer_june(jg.global_position + jg.global_basis * Vector3(-0.6, 0, -0.5), jg.rotation.y + PI)
	june.vestir(true); june.olhar = null; june.modo = June.PARADA; dar_as_maos(true); june.cara = {"medo": 0.0, "dor": 0.0, "sorriso": 0.25}
	if j.volta_em in ["janela", "fuga"]: var de := casa.to_global(Vector3(-15.0, 0.0, -9.0)); de.y = Ilha.altura(de.x, de.z) + 0.5; colocar(de, 2.5 if j.volta_em == "janela" else atan2(de.x - 1.6, de.z - 46.5)); june.por_em(jg.global_position + jg.global_basis * Vector3(-0.45, 0, -0.75), jg.rotation.y + PI)
	if j.volta_em in ["janela", "fuga"]: _ja_deu()
	else: june.tirar_casaco()
	if j.volta_em != "fuga":
		objetivo("Leve a June até o cais. O Harlan volta na primeira luz"); Voz.musica("musica_despedida", -21.0, 8.0)
		if j.volta_em != "janela": _caminho()
		else: june.proteger = true; jg.limite_vel = 1.20; _fim_conversa = true
		await ate(func() -> bool: return longe(casa.global_position) < 46.0); _acende_casa(casa); await _chega_na_janela(janela)
		Voz.musica("", -8.0, 2.0); mundo.radio_casa(true); var r := Node3D.new(); casa.add_child(r); _lixo.append(r); r.position = Vector3(-3.2, 1.6, 0.0); Voz.som("radio_estatica", r, 4.0, 12.0); await seg(0.7); var c := Voz.laco("radio_chiado", r, 0.0, 9.0); june.cara.medo = 0.5; june.olhar = r.global_position; jg.limite_vel = 0.9
		await Voz.falar("n12", r, 12.0); await seg(0.8); await Voz.falar("n50", r, 12.0); Voz.some(c, 0.12); await seg(0.25)
		# a luz da casa falha; quando volta, há alguém de pé do lado de fora da janela
		for ch in mundo.chamas: if ch.has("viva") and (ch.luz as Node3D).global_position.distance_to(casa.global_position) < 8.0: ch.alvo = 0.0; ch.viva = 0.0
		Voz.som("interruptor", r, -4.0, 9.0, 0.7); await seg(0.12); var b := soltar(janela, Criatura.PARADA); _volta_luz(casa); b.apagada = true; b._br = 0.0; b.presenca = 0.35; b.ereto = 1.0; b.ereto_alvo = 1.0; Voz.fontes["???"] = b; await Voz.falar("c50", b, 9.0)
		Voz.calar_mundo(1.0, 0.08); await seg(1.1); encara_solto(func() -> Vector3: return b.corpo.onde("cabeca"), 1.6); b.apagada = false; june.cara.medo = 1.0; await seg(1.3); Voz.calar_mundo(0.0, 0.3); await Voz.falar("j32")
	else: _acende_casa(casa); soltar(janela, Criatura.PARADA)
	await _foge(casa, janela)

## O caminho do cais passa pela casa. Quem dá a volta por fora vê que ela ficou acesa e vai conferir.
func _chega_na_janela(janela: Vector3) -> void:
	var avisou := false
	while not (longe(janela) < 17.0 and _fim_conversa and Voz.livre()):
		await quadro()
		if longe(janela) < 17.0 and not _fim_conversa: _pressa = true
		if not avisou and (jg.global_position.z > 84.0 or longe((mundo.nomeados.CasaDeBarcos as Node3D).global_position) < 14.0): avisou = true; Voz.som("radio_estatica", radio, -8.0, 2.0); objetivo("A luz da casa do faroleiro acendeu sozinha. Veja quem está lá")
var _pressa := false

## Vira a vista com jeito, mas quem joga continua mandando.
func encara_solto(p: Callable, dura: float) -> void: jg.travado = true; await encara(p, dura, 2.4); jg.travado = false

func _volta_luz(casa: Node3D) -> void: await seg(0.55); _acende_casa(casa)
func _acende_casa(casa: Node3D) -> void:
	for ch in mundo.chamas: if ch.has("viva") and (ch.luz as Node3D).global_position.distance_to(casa.global_position) < 8.0: ch.alvo = 1.0

## A conversa da caminhada, no ritmo dela.
## Baixa a vista para ela sem tirar a mira de quem joga.
func _espia(ida: float, fica: float, volta: float) -> void:
	var w := create_tween().set_trans(Tween.TRANS_SINE); w.tween_property(jg, "olhar_casaco", 1.0, ida); w.tween_interval(fica); w.tween_property(jg, "olhar_casaco", 0.0, volta)

func _caminho() -> void:
	calma = 1.5; _fim_conversa = false; await seg(3.0); await ate(func() -> bool: return clima.dentro < 0.3); await seg(1.2)
	await _da_casaco()
	await seg(3.0); june.cara.sorriso = 0.15; await conversa(["j29", 3.4]); june.cara.sorriso = 0.5; await conversa(["j27", 1.0, "e36", 3.2, "s_farol", 3.0, "j31", 1.0, "e37", 3.8]); june.cara.sorriso = 0.1; await conversa(["j50", 2.0, "j51", 2.8])
	var t := 0.0
	while t < 11.0 and not _pressa and not mundo.farol.ilumina(june.global_position): t += get_process_delta_time(); await quadro()
	await seg(0.25); june.doendo = 1.0; june.cara.dor = 0.8; await conversa(["j34"]); await seg(1.0); june.cara.dor = 0.0; await conversa([1.6, "s_gelada"]); _fim_conversa = true

func _foge(casa: Node3D, janela: Vector3) -> void:
	var b := bicho; j.volta_em = "fuga"; b.apagada = false; b.ereto_alvo = 0.0; b.furia = 1.0; b.presenca = 1.0; Voz.som("grito", b, 4.0, 14.0); jg.tremer(2.0); objetivo("CORRAM para o farol. Subam"); Voz.musica("musica_perseguicao", -8.0, 0.6); Ilha.tempestade_alvo = 0.72
	jg.limite_vel = INF; jg.puxado = 1.0; jg.folego = 1.0; jg.cansado = false; june.proteger = true; june.modo = June.PUXA; june.olhar = null; june.cara.medo = 1.0; calma = 1.0; june.guia.assign(CAMINHO_FAROL.map(func(v: Vector2) -> Vector3: return Vector3(v.x, 0, v.y))); await seg(4.0 if j._morrendo else 1.5); b.furia = 0.0; b.ritmo = 0.72 * pow(0.94, j.mortes); b.folga = 0.97; b.aperta = 34.0 + 6.0 * j.mortes; b.modo = Criatura.CACA; _acha_escondido(b, "farol")
	_avisa_na_fuga(); var pf: Porta = mundo.portas.farol; await ate(func() -> bool: return longe(pf.global_position) < 6.5); if not pf.aberta: pf._usar(0.45)
	await ate(func() -> bool: return clima.tipo_teto == "farol" and clima.dentro > 0.6 and mundo.farol.to_local(jg.global_position).z < 2.9)
	# a porta bate atrás deles; não segura por muito tempo
	pf._usar(0.18); Voz.som("porta_bate", pf, -1.0, 8.0); jg.tremer(0.8); june.na_escada = true; pf._toque.collision_layer = 0; b.modo = Criatura.PARADA; b.visible = false; Voz.reagir("s_perto")
	_solta_do_casaco(); await seg(2.6)
	Voz.som("porta_bate", pf, 1.0, 10.0, 0.8); jg.tremer(0.7); await seg(0.9); if Voz.livre(): Voz.falar("j9")
	await seg(2.4); Voz.som("porta_bate", pf, 2.0, 10.0, 0.7); jg.tremer(1.0); pf._usar(0.12); await seg(0.6)
	b.surgir(pf.global_position, Criatura.PARADA); b.entrar_na_escada(mundo.farol, -1.0); var dito := false
	while jg.global_position.y - mundo.farol.global_position.y < 21.6:
		await quadro(); if not dito and jg.global_position.y - mundo.farol.global_position.y > 8.0 and Voz.livre(): dito = true; Voz.falar("c2", b, 8.0)
	b.modo = Criatura.PARADA; b.visible = false; j.volta_em = ""; Ilha.marcar(&"no_farol"); Voz.musica("", -8.0, 3.0); june.modo = June.MAO; jg.puxado = 0.0; await seg(1.0)
const CAMINHO_FAROL := [Vector2(4.5, 55), Vector2(1.6, 46.5), Vector2(4.8, 38.5), Vector2(7.6, 30), Vector2(9.0, 20), Vector2(8.6, 10), Vector2(5.5, 1.5), Vector2(4.0, -2.5), Vector2(4.2, -5.6)]
func _avisa_na_fuga() -> void:
	var m: int = j.mortes; await seg(4.5); await ate(func() -> bool: return Voz.livre()); if j.mortes != m or j._morrendo: return
	await Voz.falar("j33"); await seg(5.0); if j.mortes == m and not j._morrendo and Voz.livre() and june.modo == June.PUXA and not june.na_escada: Voz.falar("s_luz")

## Na escada não cabem os dois lado a lado: ele solta o ombro dela e dá a mão.
func _solta_do_casaco() -> void:
	await seg(0.6); june.proteger = false; june.cara.medo = 0.6; Voz.som("casaco_2", june, -8.0)

func _ja_deu() -> void: jg.sem_casaco = true; june.por_casaco()

## Ela para, de costas, olhando a neve cair, e treme. Ele pousa o lampião, tira o casaco e põe nos ombros dela.
func _da_casaco() -> void:
	var u := june; calma = 1.3; jg.travado = true; dar_as_maos(false); u.modo = June.VAI; u.rapidez = 0.75; var ceu := jg.to_global(Vector3(-0.5, 3.6, -5.0)); u.destino = jg.to_global(Vector3(-0.04, 0, -0.98)); u.cara = {"medo": 0.0, "dor": 0.0, "sorriso": 0.45}
	encara(func() -> Vector3: return u.cabeca() + Vector3(0, 0.05, 0), 4.0, 1.4); await seg(1.5); u.olhar = ceu; await conversa(["s_neve", 1.2]); create_tween().tween_property(u, "frio", 1.0, 1.4); u.cara.sorriso = 0.1; await seg(1.8)
	# o lampião no chão
	var pl := jg.to_global(Vector3(0.52, 0, -0.72)); pl.y = Ilha.altura(pl.x, pl.z); create_tween().set_trans(Tween.TRANS_SINE).tween_property(jg, "agacha", 0.6, 1.0); encara(func() -> Vector3: return pl + Vector3(0, 0.35, 0), 0.9, 1.8); await seg(1.0)
	jg.sem_luz = true; var la := por("lampiao_solto", self, pl, Vector3(0, 25, 0), true); var fo: OmniLight3D = mundo._lampiao(la, Vector3(0, 0.15, 0), 1.5, 8.0, true, false, ""); fo.shadow_enabled = true; Voz.som("lata", la, -10.0, 3.0, 0.7)
	create_tween().set_trans(Tween.TRANS_SINE).tween_property(jg, "agacha", 0.0, 1.2); encara(func() -> Vector3: return u.corpo.onde("peito") + Vector3(0, 0.10, 0), 12.0, 1.5); await seg(1.0)
	# tira o casaco: um ombro, depois o outro
	Voz.som("casaco_5", jg, -2.0); var gi := create_tween().set_trans(Tween.TRANS_SINE); gi.tween_property(jg.camera, "rotation:z", 0.055, 0.55); gi.tween_property(jg.camera, "rotation:z", -0.050, 0.75); gi.tween_property(jg.camera, "rotation:z", 0.0, 0.6); await seg(0.8); Voz.som("casaco_2", jg, -3.0); await seg(1.0); jg.sem_casaco = true
	# aparece nas mãos dele, aberto, já de blusa
	var m := {"e": Vector3(-0.24, 0.55, -0.20), "d": Vector3(0.24, 0.55, -0.20)}; var direita := por("mao_direita", jg, Vector3(0.24, 0.5, -0.2), Vector3.ZERO); jg.blusa(direita); for g: GeometryInstance3D in direita.find_children("*", "GeometryInstance3D", true, false): g.layers = Jogador.CAMADA_MAO | 1
	var pulso := Node3D.new(); direita.add_child(pulso); pulso.position = Jogador.PULSO; (direita.find_child("*_manga*", true, false) as Node3D).reparent(pulso); _segura_casaco(m, direita, pulso); await quadro(); u.por_casaco(true); u.casaco.maos = [m.oe, m.od] as Array[Vector3]; jg.mao_nua = true; jg.segurando_mao = 1.0
	var w := create_tween().set_trans(Tween.TRANS_SINE).set_parallel(); w.tween_method(func(v: Vector3) -> void: m.e = v; m.d = v * Vector3(-1, 1, 1), Vector3(-0.24, 0.55, -0.20), Vector3(-0.27, 1.27, -0.50), 1.5); Voz.som("casaco_1", jg, -3.0); await w.finished; await seg(0.5); Voz.falar("e60")
	# por cima dos ombros dela
	w = create_tween().set_trans(Tween.TRANS_SINE).set_parallel(); w.tween_property(u.casaco, "veste", 1.0, 2.4); w.tween_method(func(k: float) -> void: m.k = k, 0.0, 1.0, 2.2); await seg(1.2); Voz.som("casaco_3", u, -2.0); create_tween().tween_property(u, "frio", 0.0, 1.8); await seg(1.5); jg.tremer(0.05); await seg(0.7)
	# ela puxa as beiradas, fecha com os braços e se vira
	Voz.som("casaco_2", u, -5.0); create_tween().set_trans(Tween.TRANS_SINE).tween_property(u.casaco, "fecha", 1.0, 2.0); await seg(0.9); m.solta = true; w = create_tween().set_trans(Tween.TRANS_SINE); w.tween_method(func(k: float) -> void: m.vai = k, 0.0, 1.0, 1.1); u.olhar = func() -> Vector3: return jg.camera.global_position
	var vira := jg.global_position - u.global_position; create_tween().set_trans(Tween.TRANS_SINE).tween_property(u, "giro", u.giro + wrapf(atan2(vira.x, vira.z) - 0.12 - u.giro, -PI, PI), 1.7)
	await w.finished; jg.segurando_mao = 0.0; jg.mao_fixa = Vector3.INF; jg.mao_dada = Vector3.INF; direita.queue_free(); encara(u.cabeca, 7.0, 1.6); await seg(0.6); u.cara.dor = 0.12; await conversa(["j60", 0.6, "e61", 0.9]); u.cara.dor = 0.0; u.cara.sorriso = 0.6; await conversa(["j61", 1.8])
	# apanha o lampião e abraça ela
	create_tween().set_trans(Tween.TRANS_SINE).tween_property(jg, "agacha", 0.6, 1.0); encara(func() -> Vector3: return pl + Vector3(0, 0.35, 0), 1.0, 1.8); await seg(1.0); la.queue_free(); Voz.som("alca_3", jg, -8.0); jg.mao_nua = false; jg.pegar_lampiao(); create_tween().set_trans(Tween.TRANS_SINE).tween_property(jg, "agacha", 0.0, 1.3); await seg(0.9)
	u.olhar = null; dar_as_maos(true); jg.limite_vel = 0.5; u.proteger = true; Voz.som("casaco_4", u, -7.0); encara(func() -> Vector3: return jg.global_position - jg.global_basis.z * 6.0 + Vector3(0, 1.35, 0), 1.6, 1.6); await seg(1.8); jg.travado = false; create_tween().tween_property(jg, "limite_vel", 1.20, 2.5); calma = 1.5

## As duas mãos levam o casaco: primeiro à frente dele, depois até os ombros dela.
func _segura_casaco(m: Dictionary, direita: Node3D, pulso: Node3D) -> void:
	m.k = 0.0; m.vai = 0.0; m.solta = false
	while is_instance_valid(direita):
		var u := june; var up := Vector3.UP; var ka: float = smoothstep(0.0, 1.0, m.k); var arco := up * 0.08 * sin(PI * ka); var e := (jg.to_global(m.e)).lerp(u.corpo.onde("braco.E") + u.global_basis * Vector3(0.02, 0.115, -0.03) if not m.solta else m.oe, ka) + arco; var d := (jg.to_global(m.d)).lerp(u.corpo.onde("braco.D") + u.global_basis * Vector3(-0.02, 0.115, -0.03) if not m.solta else m.od, ka) + arco
		if not m.solta: m.oe = e; m.od = d
		if u.casaco: u.casaco.maos = [e, d] as Array[Vector3]
		var fora: float = m.vai; jg.mao_fixa = e.lerp(jg.to_global(Vector3(-0.34, 0.55, -0.15)), fora); var pd := d.lerp(jg.to_global(Vector3(0.34, 0.55, -0.15)), fora); var om := jg.global_position + jg.global_basis * Vector3(0.20, 1.27 - 0.62 * jg.agacha, 0.0); var f := ((pd - om).normalized() * Vector3(1, 0.85, 1)).normalized()
		direita.global_transform = Transform3D(Basis.looking_at(f, up) * Basis(Vector3.BACK, 0.95) * Basis(Vector3.RIGHT, -0.18), pd + up * 0.035 - (pd - om).normalized() * 0.05)
		var ate := direita.global_transform.affine_inverse() * (om + jg.global_basis * Vector3(0.10, -0.12, 0.16)) - pulso.position; pulso.basis = Jogador.estica_manga(ate); await quadro()
