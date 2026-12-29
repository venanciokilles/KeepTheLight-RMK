extends Node3D
## Monta a ilha, mostra o menu e entrega a noite ao roteiro. Morte, menu e fim passam por aqui.

var clima := Clima.new()
var mundo := Mundo.new()
var jogador := Jogador.new()
var tela := Tela.new()
var pegadas := Pegadas.new()
var roteiro: Roteiro
var _vista: CenaCamera
var _teste := false
var mortes := 0 ## seguidas na mesma cena: cada uma deixa a caçada um pouco mais mansa
var volta_em := "": set = _marca_volta ## ponto no meio de uma cena de onde se recomeça depois de morrer

func _ready() -> void:
	Voz.zerar(); Ilha.zerar(); add_child(clima); add_child(mundo); add_child(tela)
	await mundo.montar(clima); clima.abrigar(mundo)
	add_child(jogador); clima.jogador = jogador
	add_child(pegadas); jogador.pegadas = pegadas
	jogador.global_position = Vector3(0.2, 1.80, 138.0)
	tela.jogador = jogador; tela.achados = mundo.achados; mundo.achados.lido.connect(tela.ler)
	jogador.perdido.connect(_trazer)
	clima.raio.connect(func(d: float) -> void: await get_tree().create_timer(d / 340.0, false).timeout; jogador.tremer(smoothstep(520.0, 90.0, d) * (2.2 if clima.dentro < 0.5 else 1.3)))
	jogador.mirando.connect(tela.mirar); jogador.segurando.connect(tela.segurar)
	Ilha.definir_capitulo(2, true)
	tela.nova_noite.connect(func() -> void: Ilha.esquecer_noite(); volta_em = ""; _entrar(1)); tela.continuar.connect(_continuar); tela.ao_menu.connect(voltar_ao_menu)
	var args := OS.get_cmdline_user_args(); _teste = args.has("jogar") or args.has("foto") or args.has("trajeto") or args.has("lugares"); Ilha.guarda = not _teste
	if args.has("jogar"): add_child(load("res://scripts/partida_teste.gd").new()); return
	if _teste: add_child(load("res://scripts/testes.gd").new()); return
	Ilha.ler_noite(); mostrar_menu()

# ------------------------------------------------------------------ menu
## O farol apagado, visto da trilha, com a neve caindo.
func mostrar_menu() -> void:
	tela.preto = 1.0; jogador.travado = true; jogador.visible = false; jogador.process_mode = Node.PROCESS_MODE_DISABLED; jogador.sem_luz = true
	var n := Node3D.new(); add_child(n); n.global_position = Vector3(17, 21.6, 30); _vista = CenaCamera.criar(self, n, Vector3.ZERO, 0.62, 52.0); _vista.inclina = 0.24; _vista.limite = Vector2(0.05, 0.03); _vista.solta = Vector2.ZERO
	Voz.musica("musica_menu", -10.0, 3.0); tela.menu(); await tela.escurecer(0.0, 3.5)

func _continuar() -> void:
	var g := Ilha.guardada; var n := int(g.get("cena", g.get("cap", 2)))
	Ilha.marcos.clear(); for m: Variant in g.get("marcos", []): if String(m).begins_with("x_") or String(m) == "lanterna_velha": Ilha.marcos[StringName(m)] = true
	for d: Variant in g.get("ditas", []): Voz.ditas[String(d)] = true
	mundo.achados.encontrados.assign((g.get("lidos", []) as Array).map(func(x: Variant) -> String: return String(x))); volta_em = String(g.get("volta", "")); _entrar(n)

func _entrar(n: int) -> void:
	Voz.musica("", -8.0, 2.0); await tela.escurecer(1.0, 1.8); if is_instance_valid(_vista): _vista.preso.queue_free(); _vista.queue_free()
	jogador.process_mode = Node.PROCESS_MODE_INHERIT; jogador.visible = true; jogador.camera.make_current(); comecar(n)
	if n > 2: jogador.travado = true; await get_tree().create_timer(0.8).timeout; await tela.escurecer(0.0, 2.6); if not roteiro.prende: jogador.travado = false

func voltar_ao_menu() -> void:
	tela.sem_pausa = true; await tela.escurecer(1.0, 0.8); Voz.zerar(); Ilha.zerar(); get_tree().reload_current_scene()

# ------------------------------------------------------------------ a noite
## Começa (ou recomeça) a noite na cena n.
func comecar(n: int) -> void:
	if is_instance_valid(roteiro): remove_child(roteiro); roteiro.free()
	roteiro = Roteiro.new(); add_child(roteiro); roteiro.comecar(n)

## Cada ponto de volta também vai para o disco: continuar a noite recomeça dali.
func _marca_volta(v: String) -> void:
	var mudou := v != volta_em; volta_em = v
	if mudou and v != "" and is_instance_valid(roteiro) and roteiro.is_inside_tree(): roteiro._guarda(Ilha.capitulo)

var _morrendo := false
## A criatura alcançou: mais uma voz.
func morrer(n: int, atraso := 0.0) -> void:
	if _morrendo: return
	_morrendo = true; mortes = mini(mortes + 1, 5); jogador.travado = true; tela.sem_pausa = true; Voz.calar(); if atraso > 0.0: await get_tree().create_timer(atraso).timeout
	tela.preto = 1.0; Voz.quieto = true; Voz.musica("", -8.0, 0.4); Voz.calar_mundo(0.85, 0.2); await tela.frase("Mais uma voz para ele guardar.", 2.6); comecar(n)
	await get_tree().create_timer(0.6).timeout; await tela.escurecer(0.0, 1.8); if not roteiro.prende: jogador.travado = false
	tela.sem_pausa = false; _morrendo = false

## Caiu onde não dá para sair: a tela escurece e ele acorda no último lugar firme.
var _trazendo := false
func _trazer() -> void:
	if _trazendo or _morrendo: return
	_trazendo = true; jogador.travado = true; await tela.escurecer(1.0, 0.9)
	jogador.global_position = jogador.seguro + Vector3(0, 0.2, 0); jogador.velocity = Vector3.ZERO; await get_tree().create_timer(0.5).timeout; await tela.escurecer(0.0, 1.6); jogador.travado = false; _trazendo = false

func _process(_dt: float) -> void:
	if not jogador.is_inside_tree(): return
	tela.folego(jogador.folego, jogador.cansado)
	jogador.coberto = clima.dentro > 0.5; jogador.aquecido = jogador.coberto and clima.tipo_teto == "casa" and mundo.fogo.visible
