class_name RoteiroBase
extends Node3D
## Ferramentas de quem conduz a história. Tudo que uma cena põe no mundo é filho deste nó: jogá-lo fora encerra a cena pela metade sem deixar rastro.

var j: Node; var jg: Jogador; var mundo: Mundo; var clima: Clima; var tela: Tela
var radio: Node3D ## o rádio de mão, no peito do Ellis
var _lixo: Array[Node] = [] ## o que ficou pendurado em outros nós
var _pulou := false

func _ready() -> void:
	j = get_parent(); jg = j.jogador; mundo = j.mundo; clima = j.clima; tela = j.tela
	radio = Node3D.new(); jg.camera.add_child(radio); radio.position = Vector3(-0.16, -0.30, -0.12); _lixo.append(radio); Voz.fontes["NORA"] = radio
func _exit_tree() -> void:
	for n in _lixo: if is_instance_valid(n): n.queue_free()

# ------------------------------------------------------------------ tempo
## Cena que saiu do jogo (voltou ao menu, morreu, acabou) para aqui para sempre: nada do que ela esperava acontece mais.
signal _nunca
func _ainda() -> void:
	if not is_inside_tree() or is_queued_for_deletion(): await _nunca
func seg(t: float) -> void:
	await _ainda(); await get_tree().create_timer(maxf(t / Voz.ritmo, 0.02), false).timeout; await _ainda()
func quadro() -> void:
	await _ainda(); await get_tree().process_frame; await _ainda()
func ate(f: Callable) -> void:
	await _ainda()
	while not f.call(): await quadro()
func marco(m: StringName) -> void: await ate(func() -> bool: return Ilha.tem(m))
func longe(p: Vector3) -> float: return Vector2(jg.global_position.x - p.x, jg.global_position.z - p.z).length()
func dentro(nome: String) -> bool: return clima.dentro > 0.7 and clima.tipo_teto == nome
func olhando(p: Vector3, folga := 0.9) -> bool: var c := get_viewport().get_camera_3d(); return -c.global_basis.z.dot((p - c.global_position).normalized()) > folga

# ------------------------------------------------------------------ fala e objetivo
func objetivo(t: String) -> void: Ilha.dar_objetivo(t)
## Várias falas em seguida, com um respiro entre elas. Número na lista = pausa.
var calma := 1.0 ## com a June, as pausas são mais longas
func conversa(l: Array, onde: Node3D = null) -> void:
	for x: Variant in l:
		if x is String: await ate(func() -> bool: return not tela.lendo); await Voz.falar(x, onde); await seg(0.35 * calma)
		else: await seg(float(x) * calma)
var _chia: Node ## a estática que está no ar: some quando ele solta o botão
func chiado(liga: bool, db := -21.0, onde: Node3D = radio) -> void:
	Voz.some(_chia, 0.12); _chia = null
	if liga: _chia = Voz.som("radio_chiado", onde, db, 2.0)
	else: Voz.som("fita_desliga", onde, db - 4.0, 2.0)

## Chamada no rádio de mão: estala, fala, corta.
func chamada(l: Array) -> void: chiado(true); await seg(0.7); await conversa(l); chiado(false)

# ------------------------------------------------------------------ coisas no mundo
func por(modelo: String, pai: Node3D, pos: Vector3, rot := Vector3.ZERO, pousa := false) -> Node3D:
	var n: Node3D = load("res://modelos/%s.glb" % modelo).instantiate(); pai.add_child(n); n.position = pos; n.rotation_degrees = rot; if pai != self: _lixo.append(n)
	if pousa:
		var ig: Array[RID] = []; for b: StaticBody3D in n.find_children("*", "StaticBody3D", true, false): ig.append(b.get_rid())
		var o := n.global_position; var q := PhysicsRayQueryParameters3D.create(o + Vector3(0, 0.45, 0), o - Vector3(0, 1.2, 0), 1); q.exclude = ig; var r := get_world_3d().direct_space_state.intersect_ray(q); if r: n.global_position = r.position
	return n
func toque(pai: Node3D, pos: Vector3, tam: Vector3, rotulo: String, acao: Callable, tempo := 0.0, quando := Callable()) -> Interagivel:
	var i := Interagivel.criar(pai, pos, tam, rotulo, acao, tempo, quando); if pai != self: _lixo.append(i)
	return i
## Parede que não se vê, com um aviso para quem encosta.
func parede(p: Vector3, tam: Vector3) -> StaticBody3D:
	var b := StaticBody3D.new(); var c := CollisionShape3D.new(); var f := BoxShape3D.new(); f.size = tam; c.shape = f; b.add_child(c); add_child(b); b.global_position = p; return b

## Gravador com uma fita dentro. Toca na mesa em que está; dá para ouvir de novo.
var prende := false ## a cena está com o jogador na mão: quem termina de clarear a tela não o solta
var em_cena := false ## conversa em andamento: fita nenhuma toca por cima
func gravador(pai: Node3D, pos: Vector3, giro: float, falas: Array, ouvida: StringName, depois := Callable(), pousa := true) -> Node3D:
	var g := por("toca_fitas", pai, pos, Vector3(0, giro, 0), pousa); var i := toque(g, Vector3(0, 0.05, 0), Vector3(0.26, 0.16, 0.34), "Ouvir a fita", Callable(), 0.0, func() -> bool: return Voz.livre() and not em_cena); i.atras_nao = true
	i.usado.connect(func() -> void: _ouvir(i, g, falas, ouvida, depois)); return g
func _ouvir(i: Interagivel, g: Node3D, falas: Array, ouvida: StringName, depois: Callable) -> void:
	if not await tocar_fita(falas, g): return
	var nova := not Ilha.tem(ouvida); Ilha.marcar(ouvida); i.texto = "Ouvir a fita de novo"
	if nova and depois.is_valid(): depois.call()
## Devolve falso se alguma coisa cortou a fita no meio.
func tocar_fita(falas: Array, onde: Node3D) -> bool:
	Voz.fita = true; Voz.som("fita_liga", onde, -4.0, 3.0); await seg(0.5); var c := Voz.laco("fita_chiado", onde, -20.0, 3.0); await seg(0.7)
	for f: String in falas:
		await Voz.falar(f, onde); await seg(0.5)
		if not Voz.fita: Voz.some(c, 0.1); Voz.som("fita_desliga", onde, -4.0, 3.0); return false
	await seg(0.6); Voz.some(c, 0.25); Voz.som("fita_desliga", onde, -4.0, 3.0); await seg(0.3); Voz.fita = false; return true

# ------------------------------------------------------------------ cenas sem andar
var cena: CenaCamera
func entrar_em_cena(preso: Node3D, pos: Vector3, giro: float, campo := 62.0) -> CenaCamera:
	jg.travado = true; jg.visible = false; jg.process_mode = Node.PROCESS_MODE_DISABLED; if is_instance_valid(cena): cena.queue_free()
	cena = CenaCamera.criar(self, preso, pos, giro, campo); return cena
func sair_de_cena(pos: Vector3, giro: float, alto := 0.0) -> void:
	if is_instance_valid(cena): cena.queue_free()
	cena = null; jg.process_mode = Node.PROCESS_MODE_INHERIT; jg.visible = true; colocar(pos, giro, alto); jg.camera.make_current()
func colocar(pos: Vector3, giro := 0.0, alto := 0.0) -> void:
	jg.global_position = pos; jg.velocity = Vector3.ZERO; jg.rotation.y = giro; jg.camera.rotation.x = alto; jg.seguro = pos; jg._p_atu = Vector3.INF

## O mundo como ele está no começo da cena n: serve para continuar a noite, para voltar da morte e para os testes.
const FEITO := {3: [&"bolsa_aberta"], 4: [&"radio_atendido"], 5: [&"galao_na_mao"], 6: [&"gerador_ligado"], 7: [&"lampada_ligada", &"procurar_figura", &"na_galeria", &"viu_figura"], 8: [&"capa_na_mao", &"perseguicao1"], 9: [&"fita_galpao_ouvida"], 10: [&"fita_pell", &"chave_na_mao"], 11: [&"casa_sirene_aberta", &"june_solta", &"capa_dada"], 12: [&"no_farol"]}
func preparar(n: int) -> void:
	var guarda := Ilha.marcos.keys().filter(func(m: StringName) -> bool: return String(m).begins_with("x_") or m == &"lanterna_velha")
	Ilha.marcos.clear(); for m: StringName in guarda: Ilha.marcos[m] = true
	for k: int in FEITO: if k <= n: for m: StringName in FEITO[k]: Ilha.marcos[m] = true
	Ilha.perigo = 0.0; Voz.calar(); Voz.fita = false; Voz.quieto = false; Voz.calar_mundo(0.0, 0.2); Voz.musica("", -8.0, 1.0); tela.fita_kasseta = 0.0; tela.branco = 0.0; tela.data(""); tela.sem_pausa = false; mundo.farol.segura = false; jg.vista_solta = false; jg.foco = 0.0; jg.segurando_mao = 0.0; jg.limite_vel = INF; jg.puxado = 0.0; jg.agacha = 0.0; jg.olhar_casaco = 0.0; jg.cuidado = 0.0; jg.sem_casaco = false; calma = 1.0; jg.sem_acender = false; jg.mao_nua = false; jg.mao_fixa = Vector3.INF; mundo.farol.queima = 0.0; mundo.alavanca.rotation_degrees.x = 0.0; clima.mudar_hora("noite")
	mundo.energia_ja(n >= 6, n >= 7); Ilha.definir_capitulo(maxi(n, 2), true); jg.sem_luz = n < 3; if n >= 3 and not jg.na_velha: jg.lanterna_ligada = true
	mundo.portas_galpao(n != 8 or j.volta_em != "", 0.01); jg.tem_velha = Ilha.tem(&"lanterna_velha"); var ps: Porta = mundo.portas.sirene; ps.trancada = n < 11; ps.aviso_trancada = "Trancada. O cadeado é novo." if n < 11 else ""
