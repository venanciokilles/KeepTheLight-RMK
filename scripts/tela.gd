class_name Tela
extends CanvasLayer
## Tudo que é desenhado por cima do mundo: objetivo, dica de E, fôlego, título, pausa e o filtro de fita.

signal nova_noite
signal continuar
signal ao_menu

const TINTA := Color(0.90, 0.86, 0.76)
const AMBAR := Color(0.96, 0.72, 0.36)

var fonte: Font
var _obj := Label.new()
var _dica := Label.new()
var _aviso := Label.new()
var _titulo := Label.new()
var _sub := Label.new()
var _folego := ColorRect.new()
var _barra := ColorRect.new()
var _pausa := Control.new()
var _vhs := ShaderMaterial.new()
var _filtro := ColorRect.new()
var preto := 1.0
var branco := 0.0 ## clarão que toma a tela
var lendo := false
var jogador: Jogador
var achados: Achados
var _papel := Control.new()
var _pap_tit := Label.new()
var _pap_txt := Label.new()
var _abriu := 0
var _agora := Label.new()
var _lista := VBoxContainer.new()
var _some_aviso: Tween
var _some_obj: Tween
var _some_tit: Tween
var _sair := 0
var _leg_quem := Label.new()
var _leg := Label.new()
var _leg_t: Tween
var _fim := Label.new()
var _data := Label.new()
var _menu := Control.new()
var _menu_v := VBoxContainer.new()
var _desenhos := HBoxContainer.new()
var _gravando := Label.new()
var no_menu := false
var sem_pausa := false ## cenas em que a noite não pode ser interrompida pela metade
var fita_kasseta := 0.0 ## 1985: filtro de fita de família

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS; layer = 5; fonte = load("res://interface/CourierPrime-Regular.ttf")
	var raiz := Control.new(); raiz.set_anchors_preset(Control.PRESET_FULL_RECT); raiz.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_child(raiz)
	_rotulo(raiz, _obj, 24, Vector4(0, 0, 0, 0), Rect2(56, 48, 620, 90), HORIZONTAL_ALIGNMENT_LEFT); _obj.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; _obj.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.92)); _obj.add_theme_constant_override("outline_size", 9); _obj.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.30)); _obj.add_theme_constant_override("shadow_outline_size", 20)
	_rotulo(raiz, _dica, 25, Vector4(0.5, 0.5, 0.5, 0.5), Rect2(-300, 150, 600, 40), HORIZONTAL_ALIGNMENT_CENTER)
	_rotulo(raiz, _aviso, 26, Vector4(0.5, 1, 0.5, 1), Rect2(-500, -232, 1000, 50), HORIZONTAL_ALIGNMENT_CENTER)
	_rotulo(raiz, _titulo, 76, Vector4(0.5, 0.5, 0.5, 0.5), Rect2(-700, -80, 1400, 100), HORIZONTAL_ALIGNMENT_CENTER); _rotulo(raiz, _sub, 27, Vector4(0.5, 0.5, 0.5, 0.5), Rect2(-700, 26, 1400, 50), HORIZONTAL_ALIGNMENT_CENTER)
	_titulo.z_index = 3; _sub.z_index = 3
	for c: ColorRect in [_barra, _folego]: c.mouse_filter = Control.MOUSE_FILTER_IGNORE # senão engolem o mouse
	for r: Array in [[_barra, Color(TINTA, 0.9), Rect2(-60, 194, 0, 4)], [_folego, Color(TINTA, 0.55), Rect2(-110, -64, 220, 3)]]:
		var c: ColorRect = r[0]; c.color = r[1]; raiz.add_child(c); c.set_anchors_preset(Control.PRESET_CENTER if c == _barra else Control.PRESET_CENTER_BOTTOM); c.offset_left = r[2].position.x; c.offset_top = r[2].position.y; c.offset_right = r[2].position.x + r[2].size.x; c.offset_bottom = r[2].position.y + r[2].size.y
	_rotulo(raiz, _leg, 29, Vector4(0.5, 1, 0.5, 1), Rect2(-560, -126, 1120, 90), HORIZONTAL_ALIGNMENT_CENTER); _leg.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; _leg.vertical_alignment = VERTICAL_ALIGNMENT_TOP
	_rotulo(raiz, _leg_quem, 21, Vector4(0.5, 1, 0.5, 1), Rect2(-560, -158, 1120, 30), HORIZONTAL_ALIGNMENT_CENTER); _leg_quem.add_theme_color_override("font_color", AMBAR); _leg.z_index = 2; _leg_quem.z_index = 2
	for l: Label in [_leg, _leg_quem]: l.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.92)); l.add_theme_constant_override("outline_size", 7); l.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.22)); l.add_theme_constant_override("shadow_outline_size", 18); l.add_theme_constant_override("shadow_offset_x", 0); l.add_theme_constant_override("shadow_offset_y", 0) # lê em cima de qualquer coisa, até do amarelo da capa
	for l: Label in [_leg, _leg_quem]: l.auto_translate_mode = Node.AUTO_TRANSLATE_MODE_DISABLED
	_rotulo(raiz, _data, 34, Vector4(0, 1, 0, 1), Rect2(64, -112, 500, 50), HORIZONTAL_ALIGNMENT_LEFT); _data.auto_translate_mode = Node.AUTO_TRANSLATE_MODE_DISABLED
	_montar_pausa(raiz); _montar_papel(raiz); Voz.legenda.connect(_legenda)
	var cam := CanvasLayer.new(); cam.layer = 10; add_child(cam); _vhs.shader = load("res://shaders/vhs.gdshader"); _filtro.material = _vhs; _filtro.set_anchors_preset(Control.PRESET_FULL_RECT); _filtro.mouse_filter = Control.MOUSE_FILTER_IGNORE; cam.add_child(_filtro)
	var cima := CanvasLayer.new(); cima.layer = 11; add_child(cima); _titulo.reparent(cima); _sub.reparent(cima); _leg.reparent(cima); _leg_quem.reparent(cima); _rotulo_solto(cima) # o título e as legendas ficam por cima do preto
	_montar_menu(cima)
	Ilha.objetivo_mudou.connect(_mostrar_objetivo); Ilha.aviso.connect(avisar)

func _rotulo(pai: Control, l: Label, tam: int, anc: Vector4, r: Rect2, al: HorizontalAlignment) -> void:
	pai.add_child(l); l.anchor_left = anc.x; l.anchor_top = anc.y; l.anchor_right = anc.z; l.anchor_bottom = anc.w; l.offset_left = r.position.x; l.offset_top = r.position.y; l.offset_right = r.end.x; l.offset_bottom = r.end.y; l.horizontal_alignment = al
	l.add_theme_font_override("font", fonte); l.add_theme_font_size_override("font_size", tam); l.add_theme_color_override("font_color", TINTA); l.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.75)); l.add_theme_constant_override("outline_size", 7); l.mouse_filter = Control.MOUSE_FILTER_IGNORE; l.modulate.a = 0.0

func _rotulo_solto(cima: CanvasLayer) -> void:
	var c := Control.new(); c.set_anchors_preset(Control.PRESET_FULL_RECT); c.mouse_filter = Control.MOUSE_FILTER_IGNORE; cima.add_child(c)
	_rotulo(c, _fim, 34, Vector4(0.5, 0.5, 0.5, 0.5), Rect2(-700, -60, 1400, 120), HORIZONTAL_ALIGNMENT_CENTER); _fim.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; _fim.vertical_alignment = VERTICAL_ALIGNMENT_CENTER

const NOMES := {"ELLIS": "ELLIS", "NORA": "NORA", "HARLAN": "HARLAN", "PELL": "PELL", "JUNE": "JUNE", "JUNE (fita)": "JUNE", "JUNE (carta)": "JUNE", "???": "???"}
func _legenda(quem: String, texto: String) -> void:
	if _leg_t: _leg_t.kill()
	if texto == "" or not Ilha.opcoes.legendas: _leg_t = create_tween(); _leg_t.tween_property(_leg, "modulate:a", 0.0, 0.35); _leg_t.parallel().tween_property(_leg_quem, "modulate:a", 0.0, 0.35); return
	_leg.text = texto; _leg_quem.text = NOMES.get(quem, quem); _leg.modulate.a = 1.0; _leg_quem.modulate.a = 1.0

## Frase sozinha no meio da tela preta (mortes e finais).
func frase(texto: String, seg := 4.0, tam := 34) -> void:
	_fim.add_theme_font_size_override("font_size", tam); _fim.text = texto; var w := create_tween(); w.tween_property(_fim, "modulate:a", 1.0, 1.1); w.tween_interval(seg / Voz.ritmo); w.tween_property(_fim, "modulate:a", 0.0, 1.1); await w.finished

## Título e créditos, devagar, sobre o preto.
const CREDITOS := ["Um jogo sobre luto", "Vozes criadas com ElevenLabs e Qwen3-TTS", "Feito com Godot e Blender", "Obrigado por jogar"]
func creditos() -> void:
	var r := Voz.ritmo; _titulo.text = "KEEP THE LIGHT"; _sub.text = ""; var w := create_tween(); w.tween_property(_titulo, "modulate:a", 1.0, 2.0 / r); w.tween_interval(3.0 / r); w.tween_property(_titulo, "modulate:a", 0.0, 1.6 / r); await w.finished
	for c: String in CREDITOS: await frase(c, 2.4, 26)

func escurecer(ate: float, seg: float) -> void: var w := create_tween(); w.tween_property(self, "preto", ate, seg / Voz.ritmo); await w.finished

## Data no canto, como as câmeras de família escreviam.
func data(texto: String) -> void: _data.text = tr(texto); _data.modulate.a = 1.0 if texto != "" else 0.0

func _mostrar_objetivo(t: String) -> void:
	if _some_obj: _some_obj.kill()
	_some_obj = create_tween(); var w := _some_obj; w.tween_property(_obj, "modulate:a", 0.0, 0.4); w.tween_callback(func() -> void: _obj.text = t); w.tween_property(_obj, "modulate:a", 1.0 if t != "" else 0.0, 0.9); w.tween_interval(10.0); w.tween_property(_obj, "modulate:a", 0.0, 3.0); _agora.text = t

func avisar(t: String) -> void:
	if _some_aviso: _some_aviso.kill()
	_aviso.text = t; _some_aviso = create_tween(); _some_aviso.tween_property(_aviso, "modulate:a", 1.0, 0.2); _some_aviso.tween_interval(2.4); _some_aviso.tween_property(_aviso, "modulate:a", 0.0, 0.7)

func mirar(a: Interagivel) -> void:
	_dica.modulate.a = 1.0 if a else 0.0
	if a: _dica.text = tr("[Segure E] %s" if a.espera() > 0.0 else "[E] %s") % tr(a.texto)

func segurar(p: float) -> void: _barra.size.x = 120.0 * clampf(p, 0.0, 1.0)

func abertura() -> void:
	_titulo.text = "KEEP THE LIGHT"; _sub.text = "Carrow Rock, outubro de 1987"
	_some_tit = create_tween(); var w := _some_tit; w.tween_interval(0.8); w.tween_property(_titulo, "modulate:a", 1.0, 1.6); w.tween_property(_sub, "modulate:a", 1.0, 1.0); w.tween_interval(2.4); w.tween_property(self, "preto", 0.0, 3.5); w.parallel().tween_property(_titulo, "modulate:a", 0.0, 2.2); w.parallel().tween_property(_sub, "modulate:a", 0.0, 2.2); 
	while preto > 0.02 and w.is_valid(): await get_tree().process_frame

## O título sobre o preto, com o mar já se ouvindo, e a imagem abrindo por baixo.
func titulo_no_escuro() -> void:
	_titulo.text = "KEEP THE LIGHT"; _sub.text = "Carrow Rock, outubro de 1987"; var r := Voz.ritmo; var w := create_tween(); w.tween_interval(1.2 / r); w.tween_property(_titulo, "modulate:a", 1.0, 1.6 / r); w.tween_property(_sub, "modulate:a", 1.0, 1.0 / r); w.tween_interval(2.6 / r)
	w.tween_property(self, "preto", 0.0, 4.0 / r); w.parallel().tween_property(_titulo, "modulate:a", 0.0, 2.4 / r); w.parallel().tween_property(_sub, "modulate:a", 0.0, 3.2 / r); await w.finished

## E, Espaço, Enter ou clique adiantam o título.
func _pular() -> void:
	_some_tit.kill(); _some_tit = create_tween(); var w := _some_tit; w.tween_property(self, "preto", 0.0, 1.2); w.parallel().tween_property(_titulo, "modulate:a", 0.0, 0.7); w.parallel().tween_property(_sub, "modulate:a", 0.0, 0.7)

func folego(v: float, cansado: bool) -> void:
	_folego.size.x = 220.0 * v; _folego.color = Color(AMBAR if cansado else TINTA, move_toward(_folego.color.a, 0.0 if v > 0.995 else 0.6, 0.02))

func _process(_dt: float) -> void: _vhs.set_shader_parameter("forca", lerpf(0.30, 1.6, Ilha.perigo)); _vhs.set_shader_parameter("preto", Color(branco, branco, branco, maxf(preto, branco))); _vhs.set_shader_parameter("familia", fita_kasseta)

# ------------------------------------------------------------------ pausa
func _montar_pausa(raiz: Control) -> void:
	_pausa.set_anchors_preset(Control.PRESET_FULL_RECT); _pausa.visible = false; _pausa.z_index = 5; raiz.add_child(_pausa)
	var f := ColorRect.new(); f.color = Color(0.01, 0.015, 0.02, 0.78); f.set_anchors_preset(Control.PRESET_FULL_RECT); _pausa.add_child(f)
	var v := VBoxContainer.new(); _pausa.add_child(v); v.anchor_top = 0.5; v.anchor_bottom = 0.5; v.offset_left = 120; v.offset_top = -250; v.offset_right = 760; v.offset_bottom = 250; v.add_theme_constant_override("separation", 16)
	var tema := Theme.new(); tema.default_font = fonte; tema.default_font_size = 25; _pausa.theme = tema
	for k in ["font_color", "font_pressed_color", "font_focus_color"]: tema.set_color(k, "Button", TINTA); tema.set_color(k, "CheckButton", TINTA)
	for k in ["font_hover_color", "font_hover_pressed_color"]: tema.set_color(k, "Button", AMBAR); tema.set_color(k, "CheckButton", AMBAR)
	tema.set_color("font_color", "Label", TINTA)
	var foco := StyleBoxFlat.new(); foco.bg_color = Color(AMBAR, 0.10); foco.border_color = AMBAR; foco.border_width_left = 3; foco.content_margin_left = 14
	var vazio := StyleBoxEmpty.new(); vazio.content_margin_left = 14
	for tp in ["Button", "CheckButton"]: for e in ["normal", "pressed", "hover", "hover_pressed"]: tema.set_stylebox(e, tp, vazio); tema.set_stylebox("focus", tp, foco)
	var t := Label.new(); t.text = "Pausado"; t.add_theme_font_size_override("font_size", 46); v.add_child(t)
	_agora.add_theme_font_size_override("font_size", 22); _agora.modulate.a = 0.8; _agora.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; v.add_child(_agora)
	_lista.anchor_left = 0.5; _lista.anchor_right = 1.0; _lista.anchor_top = 0.5; _lista.offset_left = 60; _lista.offset_right = -60; _lista.offset_top = -330; _lista.add_theme_constant_override("separation", 8); _pausa.add_child(_lista)
	_botao(v, "Voltar para a ilha", func() -> void: alternar_pausa())
	_regua(v, "Volume", "volume", 0.0, 1.0); _regua(v, "Sensibilidade do mouse", "sensibilidade", 0.2, 3.0); _regua(v, "Brilho", "brilho", 0.5, 2.5); _regua(v, "Balanço da câmera", "balanco", 0.0, 1.5)
	_chave(v, "Reduzir clarões dos raios", "reduzir_clarao"); _chave(v, "Legendas", "legendas"); _chave(v, "Tela cheia", "tela_cheia"); _idioma(v)
	_botao(v, "Voltar ao menu", _pedir_menu); _botao(v, "Sair do jogo", _pedir_saida)
	var c := _teclas; c.text = "WASD anda   Shift corre   F acende e apaga   E interage"; Ilha.marco_atingido.connect(_aprende); c.add_theme_font_size_override("font_size", 20); c.modulate.a = 0.65; v.add_child(c)

## A noite volta do começo desta cena: pede um segundo aperto.
func _pedir_saida() -> void: _pedir(func() -> void: Ilha.salvar_opcoes(); get_tree().quit())
func _pedir_menu() -> void: _pedir(func() -> void: alternar_pausa(); ao_menu.emit())
func _pedir(f: Callable, frase_ := "Mesmo? A noite volta ao último ponto guardado") -> void:
	var b := get_viewport().gui_get_focus_owner() as Button; if b == null: return
	if b == _pediu and Time.get_ticks_msec() - _sair < 4000: _pediu = null; f.call(); return
	_sair = Time.get_ticks_msec(); _pediu = b; var era := b.text; b.text = frase_; await get_tree().create_timer(4.0).timeout
	if is_instance_valid(b): b.text = era
	if _pediu == b: _pediu = null
var _teclas := Label.new()
func _aprende(m: StringName) -> void: if m == &"lanterna_velha": _teclas.text = "WASD anda   Shift corre   F acende e apaga   Q troca a luz   E interage"
var _pediu: Button ## cada botão pergunta por si

func _idioma(v: Control) -> void:
	var b := Button.new(); b.alignment = HORIZONTAL_ALIGNMENT_LEFT; b.auto_translate_mode = Node.AUTO_TRANSLATE_MODE_DISABLED
	var por := func() -> void: b.text = "Idioma: português" if Ilha.opcoes.idioma == "pt" else "Language: English"
	por.call(); b.set_meta("por", por); v.add_child(b)
	b.pressed.connect(func() -> void:
		Ilha.opcoes.idioma = "en" if Ilha.opcoes.idioma == "pt" else "pt"; Ilha.salvar_opcoes()
		for x: Button in find_children("*", "Button", true, false): if x.has_meta("por"): (x.get_meta("por") as Callable).call())
func _botao(v: Control, t: String, f: Callable) -> void: var b := Button.new(); b.text = t; b.alignment = HORIZONTAL_ALIGNMENT_LEFT; b.pressed.connect(f); v.add_child(b)
func _chave(v: Control, t: String, k: String) -> void:
	var b := Button.new(); b.alignment = HORIZONTAL_ALIGNMENT_LEFT; var por := func() -> void: b.text = "%s: %s" % [tr(t), tr("ligado") if Ilha.opcoes[k] else tr("desligado")]
	por.call(); b.pressed.connect(func() -> void: Ilha.opcoes[k] = not Ilha.opcoes[k]; Ilha.salvar_opcoes(); por.call()); b.set_meta("por", por); v.add_child(b)
func _regua(v: Control, t: String, k: String, a: float, b: float) -> void:
	var h := HBoxContainer.new(); var l := Label.new(); l.text = t; l.custom_minimum_size.x = 390; h.add_child(l); var s := HSlider.new(); s.min_value = a; s.max_value = b; s.step = 0.05; s.value = Ilha.opcoes[k]; s.size_flags_horizontal = Control.SIZE_EXPAND_FILL; s.size_flags_vertical = Control.SIZE_SHRINK_CENTER; s.value_changed.connect(func(x: float) -> void: Ilha.opcoes[k] = x; Ilha.aplicar_opcoes()); h.add_child(s); v.add_child(h)

func alternar_pausa() -> void:
	var p := not get_tree().paused; get_tree().paused = p; _pausa.visible = p; Input.mouse_mode = Input.MOUSE_MODE_VISIBLE if p else Input.MOUSE_MODE_CAPTURED; _encher_lista(); _dica.visible = not p; _barra.visible = not p; _leg.visible = not p; _leg_quem.visible = not p; if not p: Ilha.salvar_opcoes()
	if p: (_pausa.find_children("*", "Button", true, false)[0] as Button).grab_focus()

## Folha aberta na mão: o jogador para, a noite continua. E ou Esc fecha.
func _montar_papel(raiz: Control) -> void:
	_papel.set_anchors_preset(Control.PRESET_FULL_RECT); _papel.visible = false; _papel.z_index = 6; raiz.add_child(_papel)
	var f := ColorRect.new(); f.color = Color(0.01, 0.012, 0.016, 0.72); f.set_anchors_preset(Control.PRESET_FULL_RECT); _papel.add_child(f)
	_rotulo(_papel, _pap_tit, 30, Vector4(0.5, 0.5, 0.5, 0.5), Rect2(-440, -290, 880, 50), HORIZONTAL_ALIGNMENT_LEFT); _pap_tit.add_theme_color_override("font_color", AMBAR)
	_rotulo(_papel, _pap_txt, 25, Vector4(0.5, 0.5, 0.5, 0.5), Rect2(-440, -225, 880, 470), HORIZONTAL_ALIGNMENT_LEFT); _pap_txt.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	var d := Label.new(); _rotulo(_papel, d, 21, Vector4(0.5, 0.5, 0.5, 0.5), Rect2(-440, 270, 880, 40), HORIZONTAL_ALIGNMENT_LEFT); d.text = "[E] Guardar"; d.modulate.a = 0.7

func ler(titulo: String, texto: String) -> void:
	_pap_tit.text = titulo; _pap_txt.text = texto; _pap_tit.modulate.a = 1.0; _pap_txt.modulate.a = 1.0; lendo = true; _abriu = Time.get_ticks_msec(); _papel.visible = true; _dica.visible = false; for c: Control in _pausa.get_children(): c.visible = c is ColorRect
	_papel.modulate.a = 0.0; create_tween().tween_property(_papel, "modulate:a", 1.0, 0.5)
	if jogador and not get_tree().paused: jogador.travado = true

func fechar_leitura() -> void:
	lendo = false; _papel.visible = false; _dica.visible = not get_tree().paused; for c: Control in _pausa.get_children(): c.visible = true
	if get_tree().paused and is_instance_valid(_relia): _relia.grab_focus()
	if jogador and not get_tree().paused: jogador.travado = false

## Na pausa, tudo que já foi achado pode ser relido. Não diz quantos faltam.
func _encher_lista() -> void:
	for c in _lista.get_children(): _lista.remove_child(c); c.queue_free()
	if achados == null or achados.encontrados.is_empty(): return
	var t := Label.new(); t.text = "O que você encontrou"; _lista.add_child(t)
	for a: Dictionary in achados.itens:
		if achados.encontrados.has(a.id): _botao(_lista, Ilha.lg(a.titulo), func() -> void: _relia = get_viewport().gui_get_focus_owner(); ler(Ilha.lg(a.titulo), Ilha.lg(a.texto)))
	_vizinhos()

var _relia: Control
## Setas para os lados passam das opções para o caderno e voltam.
func _vizinhos() -> void:
	var esq := _pausa.get_child(1).find_children("*", "Button", true, false); var dir := _lista.find_children("*", "Button", true, false); if dir.is_empty(): return
	for b: Button in esq: b.focus_neighbor_right = b.get_path_to(dir[0])
	for b: Button in dir: b.focus_neighbor_left = b.get_path_to(esq[0])

## Saiu da janela: a noite espera.
func _notification(o: int) -> void:
	if o == NOTIFICATION_APPLICATION_FOCUS_OUT and OS.get_cmdline_user_args().is_empty() and is_inside_tree() and not get_tree().paused and preto < 0.35 and jogador and not no_menu and not sem_pausa: alternar_pausa()

func _input(e: InputEvent) -> void:
	if preto > 0.6 and _some_tit and _titulo.modulate.a > 0.5 and (e.is_action_pressed("interagir") or e.is_action_pressed("ui_accept") or (e is InputEventMouseButton and e.pressed)): _pular()
	if not lendo: return
	if (e.is_action_pressed("interagir") or e.is_action_pressed("pausar")) and Time.get_ticks_msec() - _abriu > 350: fechar_leitura()
	if e is InputEventKey or e is InputEventMouseButton: get_viewport().set_input_as_handled()

func _unhandled_input(e: InputEvent) -> void:
	if e.is_action_pressed("pausar") and no_menu and _opc.visible: _sai_opcoes(); get_viewport().set_input_as_handled(); return
	if e.is_action_pressed("pausar") and preto < 0.5 and not no_menu and not sem_pausa: alternar_pausa(); get_viewport().set_input_as_handled()

# ------------------------------------------------------------------ menu do começo
var _opc := VBoxContainer.new()
func _montar_menu(cima: CanvasLayer) -> void:
	_menu.set_anchors_preset(Control.PRESET_FULL_RECT); _menu.visible = false; _menu.theme = _pausa.theme; cima.add_child(_menu)
	for v: VBoxContainer in [_menu_v, _opc]: _menu.add_child(v); v.anchor_top = 0.5; v.anchor_bottom = 0.5; v.offset_left = 120; v.offset_right = 760; v.offset_top = -60; v.offset_bottom = 330; v.add_theme_constant_override("separation", 14)
	_opc.visible = false; _opc.offset_top = -120
	_regua(_opc, "Volume", "volume", 0.0, 1.0); _regua(_opc, "Sensibilidade do mouse", "sensibilidade", 0.2, 3.0); _regua(_opc, "Brilho", "brilho", 0.5, 2.5); _regua(_opc, "Balanço da câmera", "balanco", 0.0, 1.5)
	_chave(_opc, "Reduzir clarões dos raios", "reduzir_clarao"); _chave(_opc, "Legendas", "legendas"); _chave(_opc, "Tela cheia", "tela_cheia"); _botao(_opc, "Voltar", _sai_opcoes)
	var t := Label.new(); t.text = "KEEP THE LIGHT"; t.auto_translate_mode = Node.AUTO_TRANSLATE_MODE_DISABLED; t.add_theme_font_size_override("font_size", 84); _menu.add_child(t); t.anchor_top = 0.5; t.offset_left = 114; t.offset_top = -270
	var c := Label.new(); c.text = "Este jogo fala de luto e da morte de uma criança."; c.modulate.a = 0.55; c.add_theme_font_size_override("font_size", 20); _menu.add_child(c); c.anchor_top = 1.0; c.offset_left = 122; c.offset_top = -72
	_menu.add_child(_desenhos); _desenhos.anchor_left = 1.0; _desenhos.anchor_right = 1.0; _desenhos.anchor_top = 0.5; _desenhos.offset_left = -780; _desenhos.offset_right = -70; _desenhos.offset_top = -170; _desenhos.add_theme_constant_override("separation", 22); _desenhos.alignment = BoxContainer.ALIGNMENT_END

func _sai_opcoes() -> void: Ilha.salvar_opcoes(); _opc.visible = false; _menu_v.visible = true; (_menu_v.find_children("*", "Button", true, false)[0] as Button).grab_focus()

func menu() -> void:
	no_menu = true; _menu.visible = true; _opc.visible = false; _menu_v.visible = true; _menu.modulate.a = 0.0; create_tween().tween_property(_menu, "modulate:a", 1.0, 1.6); Input.mouse_mode = Input.MOUSE_MODE_VISIBLE; Ilha.dar_objetivo(""); _obj.modulate.a = 0.0
	for b in _menu_v.get_children(): _menu_v.remove_child(b); b.queue_free()
	if not Ilha.guardada.is_empty(): _botao(_menu_v, "Continuar a noite", func() -> void: _fechar_menu(); continuar.emit())
	var nova := func() -> void: _fechar_menu(); nova_noite.emit()
	_botao(_menu_v, "Nova noite", func() -> void: if Ilha.guardada.is_empty(): nova.call() else: _pedir(nova, "Mesmo? A noite guardada se perde")); _idioma(_menu_v)
	_botao(_menu_v, "Opções", func() -> void: _menu_v.visible = false; _opc.visible = true; (_opc.find_children("*", "Button", true, false)[0] as Button).grab_focus()); _botao(_menu_v, "Sair", func() -> void: get_tree().quit())
	for d in _desenhos.get_children(): d.queue_free()
	for n: int in Ilha.finais: # um desenho da June para cada fim que já se viu
		var r := TextureRect.new(); r.texture = load("res://interface/desenho_%d.png" % n); r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; r.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED; r.custom_minimum_size = Vector2(220, 300); r.pivot_offset = Vector2(110, 0); r.rotation = [0.03, -0.035, 0.02][n - 1]; r.modulate = Color(0.86, 0.82, 0.74); _desenhos.add_child(r)
	(_menu_v.get_child(0) as Button).grab_focus()

func _fechar_menu() -> void: no_menu = false; _menu.visible = false; Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
