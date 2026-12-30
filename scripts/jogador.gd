class_name Jogador
extends CharacterBody3D
## Ellis: anda, corre até perder o fôlego, segura a lanterna de sinal do barco.

const MAO := Vector3(0.275, -0.120, -0.475) ## onde o punho que segura o lampião descansa, em relação ao olho
const MAO_VELHA := Vector3(0.235, -0.205, -0.40) ## idem, para a lanterna de pilha
const PULSO := Vector3(0.0259, -0.0234, 0.1497) ## onde a manga começa em cada mão (mao.py imprime)
const PULSO_VELHA := Vector3(0.0496, -0.0259, 0.1431)
const PILHA := 150.0 ## segundos de luz com a pilha cheia
const CAMADA_MAO := 1 << 9 ## a mão e o lampião só recebem o clarão próprio, senão estouram de tão perto
const ANDAR := 2.3
const CORRER := 4.7
const PASSADA := 1.02 ## metros entre um pé e o outro, andando
const PASSADA_CORRE := 1.55
const COTOVELO := Vector3(0.38, -0.42, 0.0) ## em torno de onde o braço gira, em relação ao olho
const ALTURA_OLHO := 1.54
const DEGRAU := 0.42

signal mirando(alvo: Interagivel)
signal segurando(parte: float)

## Mola: puxa um valor para o alvo e passa um pouco do ponto, como peso de verdade.
class Mola:
	var x := Vector3.ZERO
	var v := Vector3.ZERO
	var k: float
	var c: float
	func _init(rigidez: float, freio: float) -> void: k = rigidez; c = freio
	func passo(alvo_: Vector3, dt: float) -> Vector3:
		var n := maxi(ceili(dt / 0.008), 1); var h := minf(dt, 0.08) / n
		for i in n: v += ((alvo_ - x) * k - v * c) * h; x += v * h
		return x

var camera := Camera3D.new()
var _cabeca := Node3D.new() ## carrega a câmera: tudo que é corpo (passada, respiração, tranco) mexe aqui, nunca na mira
var lanterna := OmniLight3D.new() ## a chama: ilumina em volta, não para a frente
var velha := SpotLight3D.new() ## a lanterna de pilha da casa da sirene: estreita, fraca e com pouco tempo
var tem_velha := false
var na_velha := false ## qual das duas está na mão
var velha_ligada := false
var pilha := 0.62 ## 0..1; descansando apagada, recupera um resto
var folego := 1.0
var cansado := false
var travado := false
var vista_solta := false: ## travado, mas ainda pode olhar um pouco em volta
	set(v): vista_solta = v; _vista_c = rotation.y
var _vista_c := 0.0
var _do_foco := 0.0 ## acabou de apertar os olhos: a vista abre devagar
var lanterna_ligada := true
var alvo: Interagivel
var _tinha := false ## havia alvo no quadro anterior: ele pode ter deixado de existir
## Usado pelos testes: quando não é nulo, substitui o teclado (direção no mundo, xz).
var piloto: Variant = null
var piloto_corre := false
## Mãos vazias: antes de abrir a bolsa ele não tem luz nenhuma.
var sem_luz := false:
	set(v): sem_luz = v; _baixo = 1.0 if v else 0.0; if v: lanterna_ligada = false; _chama = 0.0
## 0..1: a mão livre segura a mão da June (o corpo dela diz onde ela está).
var segurando_mao := 0.0
var sem_acender := false ## a cena pede escuro
var cuidado := 0.0 ## 0..1: com a June no casaco, pisa curto e manso
var limite_vel := INF ## no passo de quem vai junto
var puxado := 0.0 ## a June puxa: cansa menos
var olhar_casaco := 0.0
var agacha := 0.0 ## 0 em pé, 1 ajoelhado
var mao_abre := -1.0 ## abertura dos dedos da mão estendida; negativo = a de sempre
var mao_no: Node3D ## a mão livre segura isto, e vai junto
var mao_fixa := Vector3.INF ## a mão continua estendida depois que a outra se foi
var mao_nua := false ## sem lampião, mas com a mão estendida
var mao_dada := Vector3.INF ## onde a mão da June está, no mundo
var foco := 0.0 ## campo de visão forçado (0 = normal)

var pegadas: Pegadas ## quem guarda as marcas no chão
var coberto := false ## debaixo de teto
var _mao := Node3D.new()
var _halo := OmniLight3D.new()
var _rebate := OmniLight3D.new()
var _com_lampiao := Node3D.new()
var _com_velha := Node3D.new()
var _vidro_velha: MeshInstance3D
var _brilho_velha := OmniLight3D.new() ## o que vaza em volta da lente
var _fil := 0.0 ## calor do filamento
var _baixo := 0.0 ## 1 = mão fora da tela, trocando
var _trocando := false
var _vidro: MeshInstance3D
var _lampiao := Node3D.new() ## pendurado na mão, balança
var _pend := Vector2.ZERO
var _pend_v := Vector2.ZERO
var _mao_ant := Vector3.INF
var _mao_vel := Vector3.ZERO
var _chama := 1.0 ## 0 apagada, 1 cheia
var _fase := 0.0 ## a passada: cada inteiro é um pé tocando o chão
var _amp := 0.0 ## 0 parado, 1 andando, 1.5 correndo
var _p_ant := Vector3.INF ## o corpo anda na física (60 por segundo); a vista corre entre um passo e outro da física
var _p_atu := Vector3.INF
var _fase_ant := 0.0
var _y := INF ## altura da vista, alisada nos degraus (dois estágios: nem o tranco aparece)
var _y1 := 0.0
var _solto_t := 0.0 ## há quanto tempo saiu do chão: lombada não conta como queda
var _giro := Vector2.ZERO ## quanto o mouse girou desde o último quadro
var _giro_v := Vector2.ZERO
var _vel_ant := Vector3.ZERO
var _tranco := Mola.new(210.0, 17.0) ## x cabeceio, y afunda, z tomba
var _inclina := Mola.new(46.0, 11.0)
var _braco := Mola.new(90.0, 17.5) ## giro do braço inteiro em torno do cotovelo
var _mao_p := Mola.new(120.0, 20.0) ## deslocamento da mão
var _manga_m := Mola.new(85.0, 17.0) ## a manga chega depois da mão
var _mangas: Array[Node3D] = []
## Deu o casaco para a June: fica só a blusa de tricô, mais justa no braço.
var sem_casaco := false:
	set(v): sem_casaco = v; for e in _mangas: blusa(e, v)
func blusa(e: Node3D, sim := true) -> void:
	for m: MeshInstance3D in e.find_children("*", "MeshInstance3D", true, false):
		if not m.has_meta("veio"): m.set_meta("veio", m.transform)
		m.material_override = a_frente(load("res://materiais/mao_blusa.tres")) if sim else null; var a := MANGA.normalized(); var f := 0.84 if sim else 1.0; var g := 1.0 - f
		m.transform = (Transform3D(Basis(Vector3(f + g * a.x * a.x, g * a.x * a.y, g * a.x * a.z), Vector3(g * a.x * a.y, f + g * a.y * a.y, g * a.y * a.z), Vector3(g * a.x * a.z, g * a.y * a.z, f + g * a.z * a.z)), Vector3.ZERO) if m.get_parent() == e else Transform3D()) * (m.get_meta("veio") as Transform3D)
## Braço, mão e lampião são desenhados à frente do cenário: encostado na parede, nada deles entra nela.
static var _da_frente := {}
static func a_frente(m: Material) -> Material:
	if not m is ShaderMaterial: return m
	if _da_frente.has(m): return _da_frente[m]
	var sh: Shader = (m as ShaderMaterial).shader
	if not _da_frente.has(sh):
		var c := sh.code; var i := c.find("void vertex()"); var f := c.find("{", i); var ab := 1
		while ab > 0: f += 1; ab += int(c[f] == "{") - int(c[f] == "}") # o fecho do vertex
		var novo := Shader.new(); novo.code = c.substr(0, i) + "instance uniform float a_frente : instance_index(5) = 1.0;\n" + c.substr(i, f - i) + "\n\tvec4 pc = PROJECTION_MATRIX * MODELVIEW_MATRIX * vec4(VERTEX, 1.0); pc.z = mix(pc.z, 0.5 * (pc.z + pc.w), a_frente); POSITION = pc;\n" + c.substr(f); _da_frente[sh] = novo
	var n: ShaderMaterial = m.duplicate(); n.shader = _da_frente[sh]; _da_frente[m] = n; return n
func _por_a_frente(g: GeometryInstance3D) -> void:
	if g is MeshInstance3D: for s in (g as MeshInstance3D).get_surface_override_material_count(): (g as MeshInstance3D).set_surface_override_material(s, a_frente((g as MeshInstance3D).get_active_material(s)))
var _solta := [false, false]
## A mão que toca em alguma coisa do mundo volta a obedecer à profundidade: os dedos passam por trás do que ela segura.
func _toca_no_mundo(i: int, sim: bool) -> void:
	if _solta[i] == sim: return
	_solta[i] = sim; for g: GeometryInstance3D in _maos[i].find_children("*", "GeometryInstance3D", true, false): g.set_instance_shader_parameter("a_frente", 0.0 if sim else 1.0)
var _perto := 0.0 ## parede na frente: recolhe o braço
var _parado := 0.0
var _ar := 0.0 ## respiração
var _acaso := FastNoiseLite.new()
var _seg := 0.0
var _usou := false
var _respira := AudioStreamPlayer.new()
var _pes: Array[AudioStreamPlayer3D] = [] ## um por vez, em rodízio: o fim de um passo não corta o outro
var _pano := AudioStreamPlayer.new()
var _ultimo := {}
var _clique := AudioStreamPlayer.new()
var _sons := {}
var _range_t := 1.0
var _alca := AudioStreamPlayer.new()
var _quer := Vector3.ZERO
var _toque := false ## E apertado e solto entre dois quadros também conta
var _pe := 1.0 ## 1 direito, -1 esquerdo
var _solado := 0 ## passos que ainda saem molhados depois de pisar na neve
var _bafo := GPUParticles3D.new()
var _sopro := -1.0
var aquecido := false ## perto do fogão não sai fumaça da boca

func _ready() -> void:
	add_to_group("jogador"); collision_layer = 4; collision_mask = 1; floor_max_angle = deg_to_rad(52); floor_snap_length = 0.45; safe_margin = 0.02
	var c := CollisionShape3D.new(); var cap := CapsuleShape3D.new(); cap.radius = 0.28; cap.height = 1.66; c.shape = cap; c.position.y = 0.83; add_child(c)
	_cabeca.position.y = ALTURA_OLHO; add_child(_cabeca); camera.fov = 70; camera.near = 0.05; camera.far = 1500; _cabeca.add_child(camera); camera.make_current(); _acaso.frequency = 1.0
	camera.add_child(_mao); _mao.position = MAO
	_mao.add_child(_com_lampiao); _com_lampiao.add_child(_lampiao)
	camera.add_child(_livre)
	for i in 2: # a esquerda é a direita no espelho
		var esp := Node3D.new(); _com_lampiao.add_child(esp); esp.scale.x = 1.0 - 2.0 * i; var n: Node3D = load("res://modelos/mao_direita.glb").instantiate(); esp.add_child(n); _maos.append(n); n.visible = i == 0
	_mao.add_child(_com_velha); _com_velha.visible = false; var mv: Node3D = load("res://modelos/mao_lanterna.glb").instantiate(); _com_velha.add_child(mv); _vidro_velha = mv.find_child("*_vidro*", true, false); var m: Node3D = load("res://modelos/mao_lampiao.glb").instantiate(); _lampiao.add_child(m); _vidro = m.find_child("*_vidro*", true, false)
	for par: Array in [[_maos[0], PULSO], [_maos[1], PULSO], [mv, PULSO_VELHA]]: # a manga gira no pulso; os dedos são formas da luva
		var mg: Node3D = par[0].find_child("*_manga*", true, false); var eixo := Node3D.new(); par[0].add_child(eixo); eixo.position = par[1]; mg.reparent(eixo); _mangas.append(eixo)
		_luvas.append(par[0].find_child("*_luva*", true, false)); _dedos.append(PackedFloat32Array([0, 0, 0, 0, 0]))
	for g: GeometryInstance3D in _mao.find_children("*", "GeometryInstance3D", true, false): g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; g.layers = CAMADA_MAO; _por_a_frente(g)
	lanterna.light_color = Color(1.0, 0.66, 0.34); lanterna.omni_range = 24.0; lanterna.omni_attenuation = 0.75; lanterna.shadow_enabled = true; lanterna.shadow_bias = 0.05; lanterna.light_size = 0.03; lanterna.light_volumetric_fog_energy = 0.20; lanterna.light_cull_mask = 0xFFFFF & ~CAMADA_MAO; lanterna.position = Vector3(0, -0.165, 0); _lampiao.add_child(lanterna)
	_halo.light_color = Color(1.0, 0.62, 0.30); _halo.omni_range = 1.4; _halo.omni_attenuation = 0.8; _halo.position = Vector3(0, -0.165, 0); _halo.light_volumetric_fog_energy = 0.0; _halo.light_cull_mask = CAMADA_MAO; _lampiao.add_child(_halo)
	_rebate.light_color = Color(0.86, 0.90, 1.0); _rebate.omni_range = 1.6; _rebate.omni_attenuation = 0.6; _rebate.light_energy = 0.30; _rebate.light_specular = 0.3; _rebate.light_volumetric_fog_energy = 0.0; _rebate.light_cull_mask = CAMADA_MAO; _rebate.position = Vector3(-0.42, 0.34, -0.12); _mao.add_child(_rebate) # claridade da neve, rasante: é ela que mostra a trama do pano
	velha.light_color = Color(1.0, 0.72, 0.40); velha.light_projector = load("res://texturas/facho_velho.png"); velha.spot_range = 24.0; velha.spot_angle = 19.0; velha.spot_attenuation = 0.9; velha.spot_angle_attenuation = 0.4; velha.shadow_enabled = true; velha.shadow_bias = 0.04; velha.light_volumetric_fog_energy = 0.28; velha.light_cull_mask = 0xFFFFF & ~CAMADA_MAO; velha.position = Vector3(0, 0.113, -0.045); velha.rotation_degrees = Vector3(0.6, 1.6, 0); velha.visible = false; _com_velha.add_child(velha)
	_brilho_velha.light_color = Color(1.0, 0.70, 0.38); _brilho_velha.omni_range = 3.2; _brilho_velha.omni_attenuation = 1.3; _brilho_velha.light_volumetric_fog_energy = 0.0; _brilho_velha.light_cull_mask = 0xFFFFF & ~CAMADA_MAO; _brilho_velha.position = Vector3(0, 0.113, -0.12); _brilho_velha.visible = false; _com_velha.add_child(_brilho_velha)
	Ilha.marco_atingido.connect(func(m: StringName) -> void: if m == &"lanterna_velha": tem_velha = true; trocar_luz())
	_criar_bafo()
	_respira.stream = load("res://sons/respiracao.ogg"); _respira.stream.loop = true; _respira.volume_db = -60; add_child(_respira)
	_clique.volume_db = -14; _clique.bus = "Corpo"; add_child(_clique); _pano.bus = "Corpo"; add_child(_pano); _alca.bus = "Corpo"; add_child(_alca); _respira.bus = "Corpo"
	for i in 4: var q := AudioStreamPlayer3D.new(); q.attenuation_model = AudioStreamPlayer3D.ATTENUATION_DISABLED; q.attenuation_filter_cutoff_hz = 20500.0; q.panning_strength = 0.55; q.bus = "Corpo"; add_child(q); _pes.append(q)
	for n: String in ["passos_terra", "passos_madeira", "passos_pedra", "passos_neve", "passos_areia", "casaco", "alca"]: _sons[n] = range(16).filter(func(i: int) -> bool: return ResourceLoader.exists("res://sons/%s_%d.ogg" % [n, i])).map(func(i: int) -> AudioStream: return load("res://sons/%s_%d.ogg" % [n, i]))
	for q: Node in _pes + [_pano, _alca]: q.stream = _sorteia("casaco"); q.volume_db = -80.0; q.play() # a primeira vez de cada tocador custa caro: gasta agora, em silêncio

## Sorteia sem repetir os últimos três.
func _sorteia(n: String) -> AudioStream:
	var l: Array = _sons[n]; var u: Array = _ultimo.get_or_add(n, []); var i := randi() % l.size()
	while u.has(i) and l.size() > 4: i = randi() % l.size()
	u.append(i); if u.size() > 3: u.pop_front()
	return l[i]

func _tocar_clique(n: String) -> void: _clique.stream = load("res://sons/%s.ogg" % n); _clique.pitch_scale = randf_range(0.96, 1.04); _clique.play()

func _unhandled_input(e: InputEvent) -> void:
	if Input.mouse_mode != Input.MOUSE_MODE_CAPTURED or travado and not (vista_solta and e is InputEventMouseMotion): return
	if e is InputEventMouseMotion:
		var s: float = 0.0021 * float(Ilha.opcoes.sensibilidade) * minf(camera.fov / 70.0, 1.0); var mv: Vector2 = e.screen_relative; rotate_y(-mv.x * s); camera.rotation.x = clampf(camera.rotation.x - mv.y * s, -1.45, 1.45); _giro += mv * s
		if travado: rotation.y = _vista_c + clampf(wrapf(rotation.y - _vista_c, -PI, PI), -0.75, 0.75); camera.rotation.x = clampf(camera.rotation.x, -0.80, 0.45)
	elif e.is_action_pressed("lanterna"): alternar_lanterna()
	elif e.is_action_pressed("trocar_luz"): trocar_luz()
	elif e.is_action_pressed("interagir") and not e.is_echo(): _toque = true

func alternar_lanterna() -> void:
	if sem_acender and not _trocando and not sem_luz and not (velha_ligada if na_velha else lanterna_ligada): Ilha.aviso.emit("Ela pediu para deixar apagada.")
	if _trocando or sem_luz or sem_acender and not (velha_ligada if na_velha else lanterna_ligada): return
	if na_velha: velha_ligada = not velha_ligada and pilha > 0.03; _tocar_clique("chave_velha")
	else: lanterna_ligada = not lanterna_ligada; _tocar_clique("lampiao_acende" if lanterna_ligada else "lampiao_apaga")
	_mao_p.v += Vector3(-0.10, 0.12, 0.10); _braco.v += Vector3(-0.5, 0.2, 0.3)

## Tira o lampião da bolsa e acende.
func pegar_lampiao() -> void:
	sem_luz = false; _baixo = 1.0; var t := create_tween(); t.tween_property(self, "_baixo", 0.0, 1.1).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT); await t.finished; lanterna_ligada = true; _tocar_clique("lampiao_acende")

## Guarda uma luz e tira a outra: só dá para usar uma de cada vez.
func trocar_luz() -> void:
	if not tem_velha or _trocando or sem_luz: return
	if _passa >= 0.0 or _porta != null: _troca_luz_depois = true; return # as duas mãos estão no lampião: termina e já troca
	_trocando = true; var acesa := velha_ligada if na_velha else lanterna_ligada; var t := create_tween(); t.tween_property(self, "_baixo", 1.0, 0.30).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN)
	await t.finished; na_velha = not na_velha; _com_velha.visible = na_velha; _com_lampiao.visible = not na_velha; velha_ligada = false; _ativa = 0; _lado = 1.0; _seg_mao = 0.0; _maos[0].visible = true; _maos[1].visible = false; _mao_ant = Vector3.INF
	t = create_tween(); t.tween_property(self, "_baixo", 0.0, 0.42).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT); await t.finished; _trocando = false
	if sem_acender and not acesa: pass
	elif na_velha: velha_ligada = pilha > 0.03; _tocar_clique("chave_velha")
	elif acesa: lanterna_ligada = true

func _physics_process(dt: float) -> void:
	var dir := Vector3.ZERO; var quer_correr := false
	if piloto != null: dir = piloto; quer_correr = piloto_corre
	elif not travado:
		var i := Input.get_vector("esquerda", "direita", "frente", "tras"); dir = global_basis * Vector3(i.x, 0, i.y); quer_correr = Input.is_action_pressed("correr") and i.y < 0.2
	if _porta != null and not _ab_fez and piloto == null and dir.length() < 0.1: # meio passo à frente se a maçaneta ficou longe do braço
		var falta := _porta.to_global(_ab_ponto) - global_position; falta.y = 0.0; if falta.length() > 0.88: dir = falta.normalized() * (0.5 if falta.length() < 1.0 else 0.85)
	elif _porta != null and _ab_puxa and piloto == null and dir.length() < 0.1: # e meio para trás quando a folha vem para cima dele
		var sai := global_position - _porta.global_position; sai.y = 0.0; if sai.length() < 1.55: dir = (sai.normalized() * 0.4 - _porta.get_parent().global_basis.z).normalized() * 0.9
	_quer = dir; var andando := dir.length() > 0.1; var corre := quer_correr and andando and limite_vel > ANDAR and not cansado and folego > 0.0
	if corre:
		folego = maxf(folego - dt / lerpf(7.0, 15.0, puxado), 0.0)
		if folego == 0.0: cansado = true
	else:
		folego = minf(folego + dt / (9.0 if andando else 5.5), 1.0)
		if folego > 0.35: cansado = false
	# pesa mais de costas, de lado e ladeira acima; arranca devagar e para em um passo
	var v := (CORRER if corre else ANDAR * (0.82 if cansado else 1.0)); if andando: v *= lerpf(0.78, 1.0, smoothstep(-0.8, 0.3, dir.normalized().dot(-global_basis.z))) if piloto == null else 1.0
	v = minf(v, limite_vel); if cuidado > 0.0: v *= lerpf(1.0, 0.84 if corre else 1.0 - 0.20 * (0.5 + 0.5 * cos(TAU * _fase)), cuidado) # apoia, espera, apoia
	var fundo := Ilha.altura(global_position.x, global_position.z)
	if global_position.y - fundo < 0.9: v *= 1.0 - 0.45 * smoothstep(0.35, -0.5, fundo) # a água pesa nas pernas
	_quis = v
	if andando and is_on_floor(): v *= 1.0 - 0.30 * clampf(-get_floor_normal().dot(dir.normalized()) * 1.6, 0.0, 1.0)
	var h := Vector3(velocity.x, 0, velocity.z).lerp(dir.limit_length(1.0) * v, 1.0 - exp(-dt * ((lerpf(5.5, 3.0, cuidado) if andando else lerpf(8.0, 5.0, cuidado)) if is_on_floor() else 1.5)))
	velocity.x = h.x; velocity.z = h.z; velocity.y = -0.5 if is_on_floor() and velocity.y <= 0.0 else velocity.y - 18.0 * dt
	_limite(dt); _subir_degrau(dt); move_and_slide()
	var vel := Vector2(velocity.x, velocity.z).length()
	_fase_ant = _fase
	if is_on_floor() and vel > 0.35:
		_fase += vel * dt / lerpf(PASSADA * clampf(vel / ANDAR, 0.62, 1.0) * lerpf(1.0, 0.88, cuidado), PASSADA_CORRE, smoothstep(ANDAR, CORRER, vel)); if floorf(_fase) > floorf(_fase_ant): _pisar(vel > ANDAR * 1.25)
	elif fposmod(_fase, 1.0) > 0.02: _fase = move_toward(_fase, roundf(_fase), dt * 1.8); _fase_ant = minf(_fase, _fase_ant) # junta os pés ao parar, sem som
	if _p_atu == Vector3.INF or _p_atu.distance_to(global_position) > 1.5: _p_atu = global_position; _y = INF
	_p_ant = _p_atu; _p_atu = global_position

## Ellis não entra no mar fundo nem desce barranco de onde não dá para voltar: para na beira e desliza por ela.
signal perdido ## foi parar onde não devia (alguém traz de volta)
var seguro := Vector3.ZERO
var _fora := 0.0
var _quis := 0.0 ## velocidade que as pernas pedem agora
var _afundou := false
func _limite(dt: float) -> void:
	var p := global_position; var chao := Ilha.altura(p.x, p.z)
	if p.y > -0.5: _afundou = false
	elif p.y < -1.3: # caiu na água funda, de onde quer que tenha sido
		if not _afundou: _afundou = true; perdido.emit()
		velocity.y = maxf(velocity.y, -1.2); return
	if p.y - chao > 0.9: _fora = 0.0; return # em cima de piso construído
	if Ilha.sem_volta(p.x, p.z):
		_fora += dt; if _fora > 5.0: _fora = -99.0; perdido.emit()
		return
	_fora = 0.0; if is_on_floor() and chao > 0.3: seguro = p
	var v := Vector2(velocity.x, velocity.z); if v.length() < 0.05: return
	if _beira(p, v):
		var melhor := Vector2.ZERO
		for g: float in [0.6, -0.6, 1.1, -1.1, 1.5, -1.5]: var t := v.rotated(g).normalized() * minf(v.length(), _quis * maxf(cos(g), 0.35)); if t.length() > melhor.length() + 0.05 and not _beira(p, t): melhor = t
		v = melhor
	velocity.x = v.x; velocity.z = v.y
func _beira(p: Vector3, v: Vector2) -> bool: var d := v.normalized() * 0.55; return Ilha.sem_volta(p.x + d.x, p.z + d.y)

## Degraus baixos: se algo na canela trava e há chão logo acima, sobe.
func _subir_degrau(dt: float) -> void:
	var m := Vector3(velocity.x, 0, velocity.z) * dt; if _quer.length() > 0.1: m = _quer.normalized() * maxf(m.length(), 0.01) # parado no batente a velocidade é quase zero: vale para onde se quer ir
	if not is_on_floor() or m.length() < 0.004 or not test_move(global_transform, m.normalized() * maxf(m.length(), safe_margin + 0.02)): return
	var alto := global_transform.translated(Vector3(0, DEGRAU, 0)); var f := m.normalized() * maxf(m.length(), 0.20)
	if test_move(global_transform, Vector3(0, DEGRAU, 0)): return
	var b := KinematicCollision3D.new()
	if test_move(alto, f, b): # pegou o batente junto com o degrau: sobe escorregando por ele
		var n := b.get_normal(); n.y = 0.0; var d := m.normalized().slide(n.normalized()); if d.length() < 0.25: return
		f = d.normalized() * 0.20; if test_move(alto, f): return
		global_position += f * minf(dt * 6.0, 1.0)
	var r := KinematicCollision3D.new()
	if test_move(alto.translated(f), Vector3(0, -DEGRAU, 0), r) and r.get_normal().y > 0.7: global_position.y += maxf(DEGRAU - absf(r.get_travel().y), 0.0) + 0.005

## Um solavanco de fora: trovão perto, porta batendo, susto.
func tremer(forca: float) -> void: _tranco.v += Vector3(randf_range(-0.25, 0.12), -0.22, randf_range(-0.18, 0.18)) * forca

## A cabeça: passada casada com o som do pé, peso no contato, respiração, inércia e vento.
func _camera(dt: float) -> void:
	if _p_atu == Vector3.INF: return
	var f := Engine.get_physics_interpolation_fraction(); var p := _p_ant.lerp(_p_atu, f); var vh := Vector3(velocity.x, 0, velocity.z); _solto_t = 0.0 if is_on_floor() else _solto_t + dt; var no_chao := _solto_t < 0.15; var vel := vh.length() if no_chao else 0.0
	if _y == INF: _y = p.y; _y1 = p.y
	var rap := 1.0 - exp(-dt * (lerpf(24.0, 13.0, smoothstep(0.14, 0.34, absf(p.y - _y))) if no_chao else 60.0)); # degrau alto: a cabeça acompanha mais devagar
	_y1 = clampf(lerpf(_y1, p.y, rap), p.y - 0.36, p.y + 0.36); _y = lerpf(_y, _y1, rap); p.y = _y
	var m := float(Ilha.opcoes.balanco); _amp = lerpf(_amp, clampf(vel / ANDAR, 0.0, 1.0) + 0.55 * smoothstep(ANDAR * 1.15, CORRER, vel), 1.0 - exp(-dt * 6.0)); var a := _amp * m; var cu := cuidado * (1.0 - smoothstep(ANDAR * 1.15, CORRER, vel)); var c := lerpf(_fase_ant, _fase, f)
	_ar += dt * lerpf(3.9, 1.25, smoothstep(0.05, 0.8, folego)); var ar := lerpf(2.6, 1.0, smoothstep(0.05, 0.8, folego)) * m; var t := Ilha.tempo
	# passada: mais baixa logo depois do contato, mais alta no meio, e o peso vai para o pé que ficou
	var lado := sin(PI * c); var pos := Vector3(lado * (0.017 + 0.007 * cu) * a, -cos(TAU * (c - 0.10)) * 0.020 * (1.0 - 0.35 * cu) * a + sin(_ar) * 0.0045 * ar, cos(TAU * (c - 0.2)) * 0.006 * a)
	var gir := Vector3(sin(TAU * (c - 0.05)) * 0.0042 * a + sin(_ar + 0.7) * 0.0022 * ar, -lado * 0.0035 * a, -lado * 0.0068 * a)
	# ninguém fica imóvel: a mira deriva um nada, e o vento forte empurra
	var solto := 0.0 if coberto else smoothstep(0.35, 1.0, Ilha.tempestade); var der := (0.0022 + 0.0075 * solto * (0.6 + 0.4 * sin(t * 0.7))) * m; gir += Vector3(_acaso.get_noise_1d(t * 0.55), _acaso.get_noise_1d(t * 0.47 + 90.0), _acaso.get_noise_1d(t * 0.62 + 200.0) * 1.3) * der
	if Ilha.perigo > 0.1: gir += Vector3(_acaso.get_noise_1d(t * 9.0), _acaso.get_noise_1d(t * 8.0 + 40.0), 0) * 0.006 * Ilha.perigo * m
	# inércia: o corpo inclina ao arrancar, ao frear, ao andar de lado e ao virar
	var ac := (global_basis.inverse() * ((vh - _vel_ant) / maxf(dt, 0.001))).limit_length(16.0); _vel_ant = vh; var lv := global_basis.inverse() * vh; _giro_v = _giro_v.lerp(_giro / maxf(dt, 0.001), 1.0 - exp(-dt * 22.0)); _giro = Vector2.ZERO
	var inc := _inclina.passo(Vector3(ac.z * 0.0023, 0, -lv.x * 0.0085 - clampf(_giro_v.x, -5.0, 5.0) * 0.0035) * m, dt); var tr := _tranco.passo(Vector3.ZERO, dt) * m
	_cabeca.position = global_basis.inverse() * (p - global_position) + Vector3(0, ALTURA_OLHO - 0.62 * smoothstep(0.0, 1.0, agacha), 0) + pos + Vector3(0, tr.y * 0.22, 0); _cabeca.rotation = gir + Vector3(inc.x + tr.x * 0.06, 0, inc.z + tr.z * 0.05)
	if olhar_casaco > 0.0: # espia a June sem mexer na mira
		var pe := olhar_casaco * (1.0 - smoothstep(0.55, 1.05, absf(camera.rotation.x))); _cabeca.rotation.x += minf(-0.62 - camera.rotation.x, 0.0) * pe; _cabeca.rotation.y += 0.30 * pe
	_do_foco = 1.0 if foco > 0.0 else move_toward(_do_foco, 0.0, dt / 3.0)
	camera.fov = lerpf(camera.fov, foco if foco > 0.0 else 70.0 + 6.0 * smoothstep(ANDAR * 1.2, CORRER, vel), 1.0 - exp(-dt * (1.2 if foco > 0.0 else lerpf(3.2, 1.1, smoothstep(0.0, 0.5, _do_foco)))))
	_mexer_braco(dt, c, lado, lv); _dar_mao(dt)

## O braço é do corpo, não da tela: atrasa quando se vira, balança contra a passada, recolhe diante da parede e descansa parado.
func _mexer_braco(dt: float, c: float, lado: float, lv: Vector3) -> void:
	var acesa := velha_ligada if na_velha else lanterna_ligada; var t := Ilha.tempo; var corr := smoothstep(ANDAR * 1.15, CORRER, lv.length()); var a := minf(_amp, 1.0) * lerpf(1.0, 1.75, corr)
	var o := camera.global_position; var b := camera.global_basis; var r := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(o, o + b * Vector3(0.24 * _lado, -0.16, -1.05), 1))
	var pt := 0.0 if r.is_empty() else smoothstep(1.05, 0.45, o.distance_to(r.position))
	var ld := o + b * Vector3(0.46 * _lado, -0.30, -0.42); var rl := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(o, ld, 1)); if rl: pt = maxf(pt, 0.85 * smoothstep(1.0, 0.55, o.distance_to(rl.position) / o.distance_to(ld))) # a parede do lado também empurra o braço
	for i in 2: _toca_no_mundo(i, _porta != null and i == _ab_mao or _tem_dada and i == 1)
	_perto = lerpf(_perto, pt, 1.0 - exp(-dt * (16.0 if pt > _perto else 6.0))) # recolhe depressa, solta sem pressa
	_parado = _parado + dt if _amp < 0.08 and _giro_v.length() < 0.25 else maxf(_parado - dt * 6.0, 0.0); var desc := smoothstep(2.5, 6.0, _parado)
	var gv := _giro_v.clamp(Vector2(-6, -6), Vector2(6, 6)); var pit := camera.rotation.x; _passar(dt, corr); gv.x *= _lado; lv.x *= _lado; lado *= _lado # daqui para baixo é a conta da mão direita; a esquerda é o espelho
	# as molas só respondem ao que é de repente (virar, parar, parede). A passada NÃO passa por elas: no mesmo ritmo, uma alimenta a outra e o braço rebola
	var g := _braco.passo(Vector3(
		gv.y * 0.012 - pit * 0.16 - 0.10 * desc - 0.14 * corr - (0.0 if acesa else 0.10) + 0.05 * _perto,
		gv.x * 0.012 + 0.10 * _perto + _acaso.get_noise_1d(t * 0.35 + 300.0) * 0.010,
		gv.x * 0.005 - lv.x * 0.004), dt)
	var d := _mao_p.passo(Vector3(-lv.x * 0.003 - 0.03 * _perto, sin(_ar - 0.7) * 0.0035 + _acaso.get_noise_1d(t * 0.4 + 500.0) * 0.004 - 0.075 * _perto - (0.0 if acesa else 0.03), lv.z * -0.003 + 0.035 * _perto + 0.03 * corr), dt)
	# a passada: o braço firme só sobe e desce com o peso do corpo, um tico atrasado em relação à vista
	var sobe := -cos(TAU * (c - 0.20)); d += Vector3(lado * 0.0018, sobe * 0.0045, sin(PI * c + 0.4) * 0.004) * a; g.x += sobe * 0.006 * a
	if Ilha.perigo > 0.1: d += Vector3(_acaso.get_noise_1d(t * 14.0), _acaso.get_noise_1d(t * 13.0 + 70.0), 0) * 0.010 * Ilha.perigo
	var q := Basis.from_euler(g); var mao := MAO_VELHA if na_velha else MAO; _mao.position = COTOVELO + q * (mao - COTOVELO) + d + Vector3(0, -0.44, 0.10) * _baixo + Vector3(0, -0.055 * _junta - 0.012 * smoothstep(35.0, 100.0, _seg_mao), 0.015 * _junta); _mao.position.x *= _lado
	# o pulso cede: compensa parte do giro do braço e sente o peso do lampião
	var e := (q * Basis.from_euler(Vector3(0.02 - g.x * 0.35 + _pend.x * 0.05 - 0.5 * _baixo, 0.035 - g.y * 0.25, -g.z * 0.3 + _pend.y * 0.04))).get_euler(); _mao.basis = Basis.from_euler(Vector3(e.x, e.y * _lado, e.z * _lado)); _rebate.position.x = -0.42 * _lado
	var mg := _manga_m.passo(Vector3(-gv.y * 0.008 - g.x * 0.15, -gv.x * 0.008 - g.y * 0.15, 0.0), dt).clamp(Vector3(-0.08, -0.08, 0.0), Vector3(0.08, 0.08, 0.0)); mg.x += sin(_ar - 1.2) * 0.003 - sobe * 0.004 * a
	for i in 3: _mangas[i].rotation = mg + Vector3(0, 0.62 * _cruza(i), 0) if i < 2 else mg
	_abrir(dt)
	_mexer_dedos(dt, corr)

## Quanto a mão i passou do seu lado do corpo (0 = no lugar, 0,5 = no meio, 1 = do outro lado): o antebraço entorta para o cotovelo.
func _cruza(i: int) -> float: return clampf(0.5 - 0.5 * _lado * (1.0 - 2.0 * i), 0.0, 1.0)

## Cansou o braço: as mãos se encontram na frente do corpo, a outra segura, esta solta e vai descansar.
const PASSA := 2.5 ## segundos da troca
var _maos: Array[Node3D] = []
var _luvas: Array[MeshInstance3D] = []
var _ativa := 0 ## 0 direita, 1 esquerda
var _lado := 1.0 ## 1 direita ... -1 esquerda
var _junta := 0.0
var _passa := -1.0
var _seg_mao := 0.0 ## há quanto tempo a mesma mão carrega o lampião
var _aguenta := 85.0
var _troca_luz_depois := false
func passar_de_mao() -> void: if _passa < 0.0 and not na_velha and not _trocando: _passa = 0.0
func _passar(dt: float, corr: float) -> void:
	if _passa < 0.0:
		_seg_mao += 0.0 if na_velha else dt * (1.0 + corr)
		if not na_velha and (_seg_mao > _aguenta or (_seg_mao > 45.0 and _parado > 5.0)) and corr < 0.05 and _perto < 0.15 and Ilha.perigo < 0.15 and not travado and not sem_luz and segurando_mao == 0.0 and alvo == null and _porta == null and absf(camera.rotation.x) < 0.6: passar_de_mao()
		if _passa < 0.0: return
	var antes := _passa / PASSA; _passa += dt * (1.5 if _troca_luz_depois else 1.0); var u := minf(_passa / PASSA, 1.0); var de := 1.0 - 2.0 * _ativa; var outra := 1 - _ativa
	_lado = de * (1.0 - smoothstep(0.02, 0.44, u) - smoothstep(0.62, 1.0, u)); _junta = smoothstep(0.0, 0.40, u) * (1.0 - smoothstep(0.64, 1.0, u)); _maos[outra].visible = true
	_por_mao(outra, 1.0 - smoothstep(0.10, 0.45, u), 1.0 - smoothstep(0.72, 1.0, u)); _por_mao(_ativa, smoothstep(0.66, 0.96, u), smoothstep(0.18, 0.44, u))
	if antes < 0.48 and u >= 0.48: _alca.volume_db = -17.0; _alca.pitch_scale = randf_range(0.92, 1.05); _alca.stream = _sorteia("alca"); _alca.play(); _pano.stream = _sorteia("casaco"); _pano.volume_db = -14.0; _pano.play()
	if u >= 1.0:
		_maos[_ativa].visible = false; _ativa = outra; _lado = 1.0 - 2.0 * _ativa; _junta = 0.0; _passa = -1.0; _seg_mao = 0.0; _aguenta = randf_range(75.0, 130.0); _por_mao(_ativa, 0.0, 0.0)
		if _troca_luz_depois: _troca_luz_depois = false; trocar_luz()
func _por_mao(i: int, longe: float, ao_lado: float) -> void:
	_maos[i].position = Vector3(0.060 * ao_lado + 0.17 * longe, -0.40 * longe, 0.26 * longe); _maos[i].rotation = Vector3(-0.35 * longe, 0.50 * _cruza(i), 0.0)

## A mão que está livre abre a porta: vai até a maçaneta, segura, gira, empurra ou puxa junto com a folha e volta.
const PEGA := 0.42 ## segundos até segurar
const MANGA := Vector3(0.096, -0.25, 0.385) ## do pulso ao fim da manga, no modelo
const BRACO := 0.98 ## do ombro até onde a mão alcança
var _livre := Node3D.new() ## carrega a mão livre, solta do braço do lampião
var _porta: Porta
var _ponto_mira := Vector3.ZERO
var _ab := 0.0
var _ab_mao := 1
var _ab_ponto := Vector3.ZERO ## onde a mão encosta, na folha
var _ab_palma := false ## sem maçaneta ao alcance: empurra com a mão espalmada
var _ab_fez := false
var _ab_chega := 0.0 ## tempo gasto chegando perto
var _ab_puxa := false
var _ab_pega := 0.0
var _ab_solta := INF
var _ab_fim := Vector3.ZERO
var _ab_dedos := 0.0
func abrir_porta(p: Porta) -> bool:
	if _porta != null: return true # já está com a mão nela
	if _passa >= 0.0 or _trocando: return false
	_ab_mao = 1 if na_velha else 1 - _ativa; var sd := 1.0 - 2.0 * _ab_mao; var o := camera.global_position; var face := signf(p.to_local(o).z); if face == 0.0: face = 1.0
	_ab_ponto = p.macaneta * Vector3(1, 1, face) + Vector3(0, 0.012, 0.014 * face); var h := p.to_global(_ab_ponto) - o; _ab_palma = p.aberta and (Vector2(h.x, h.z).length() > 1.10 or camera.to_local(p.to_global(_ab_ponto)).z > -0.25); _ab_chega = 0.0
	if _ab_palma: var l := p.to_local(_ponto_mira); _ab_ponto = Vector3(clampf(l.x, 0.18, p.macaneta.x), clampf(l.y, 1.05, 1.42), (p.meia + 0.045) * face)
	_porta = p; _ab = 0.0; _ab_fez = false; _ab_solta = INF; _maos[_ab_mao].get_parent().reparent(_livre, false); _maos[_ab_mao].transform = Transform3D.IDENTITY; _maos[_ab_mao].visible = true; _livre.position = Vector3(0.42 * sd, -0.70, -0.10)
	_pano.stream = _sorteia("casaco"); _pano.volume_db = -13.0; _pano.play(); return true
func _abrir(dt: float) -> void:
	if _porta == null: return
	var sd := 1.0 - 2.0 * _ab_mao; var longe := _porta.to_global(_ab_ponto) - global_position; longe.y = 0.0
	if not _ab_fez and _ab > 0.15 and longe.length() > 0.98 and _ab_chega < 0.8: _ab_chega += dt # a mão já vai no ar enquanto ele chega
	else: _ab += dt * (1.7 if Ilha.perigo > 0.2 or _amp > 1.2 else 1.0)
	if not _ab_fez and _ab >= PEGA: _ab_fez = true; var noarco := (_porta.get_parent() as Node3D).to_local(global_position) - _porta.position; _ab_puxa = not _porta.trancada and noarco.z < 0.0 and Vector2(noarco.x, noarco.z).length() < 1.55; _porta._usar(1.7 if _ab_puxa else 1.1)
	var onde := _porta.to_global(_ab_ponto); var ombro := global_position + global_basis * Vector3(0.20 * sd, 1.27, 0.0); var vai := smoothstep(0.0, PEGA * 0.86, _ab); var repouso := camera.global_transform * Vector3(0.42 * sd, -0.70, -0.10)
	var braco := (onde - ombro).limit_length(BRACO); var pos := repouso.lerp(ombro + braco, vai) + global_basis * Vector3(0.05 * sd, 0.04, 0) * sin(PI * vai)
	if _ab_solta == INF and _ab_fez and (_ab > PEGA + (0.62 if not _porta.trancada else 0.50) or ombro.distance_to(onde) > BRACO + 0.05 or camera.to_local(onde).z > -0.24): _ab_solta = _ab; _ab_fim = camera.to_local(pos)
	var volta := 0.0
	if _ab_solta < INF: volta = smoothstep(0.0, 0.48, _ab - _ab_solta); pos = (camera.global_transform * _ab_fim).lerp(repouso, volta)
	# o antebraço aponta para onde a mão vai; a palma sobe para encarar a porta e o pulso gira a maçaneta
	var f := braco.normalized() * Vector3(1, 0.5, 1); var pega := vai * (1.0 - volta); var sobe := lerpf(-0.25, 1.05 if _ab_palma else 0.62, pega); var gira := 0.0 if _ab_palma else -0.60 * sd * smoothstep(PEGA * 0.80, PEGA * 1.15, _ab) * (1.0 - smoothstep(0.0, 0.2, _ab - _ab_solta))
	_livre.global_transform = Transform3D(Basis.looking_at(f.normalized(), Vector3.UP) * Basis(Vector3.BACK, gira) * Basis(Vector3.RIGHT, sobe), pos); _ab_pega = pega
	# a manga vai do pulso até o cotovelo, que fica fora da vista: gira e estica para nunca aparecer cortada
	var mg := _mangas[_ab_mao]; var ate := (mg.get_parent() as Node3D).global_transform.affine_inverse() * (ombro + global_basis * Vector3(0.10 * sd, -0.30, 0.10)) - mg.position; var mole := Basis(Quaternion(MANGA.normalized(), ate.normalized())); var e := MANGA.normalized(); var est := maxf(ate.length() / MANGA.length(), 1.0) - 1.0
	mg.basis = mole * Basis(Vector3(1.08 + est * e.x * e.x, est * e.x * e.y, est * e.x * e.z), Vector3(est * e.x * e.y, 1.08 + est * e.y * e.y, est * e.y * e.z), Vector3(est * e.x * e.z, est * e.y * e.z, 1.08 + est * e.z * e.z))
	_ab_dedos = (0.95 if _ab_palma else lerpf(0.75, 0.30, smoothstep(PEGA * 0.72, PEGA, _ab))) if _ab_solta == INF else lerpf(0.75, 0.25, volta)
	if volta >= 1.0:
		_maos[_ab_mao].visible = false; _maos[_ab_mao].get_parent().reparent(_com_lampiao, false); _mangas[_ab_mao].basis = Basis.IDENTITY; _porta = null; _ab_puxa = false; _ab_pega = 0.0
		if _troca_luz_depois: _troca_luz_depois = false; trocar_luz()

## De mãos dadas: a mão livre do Ellis desce até a da June e fica com ela. Abrir porta pega a mão emprestada e devolve.
var _dada := 0.0
var _tem_dada := false
func clima_dentro() -> float: return 1.0 if coberto else 0.0
## Onde as duas mãos se encontram: entre os dois, um pouco à frente, na altura do ombro dela.
func ponto_mao(u: Node3D) -> Vector3:
	var o := global_position + global_basis * Vector3(-0.21, 1.24 - 0.62 * agacha, -0.02); var de_frente := smoothstep(0.2, -0.5, u.global_basis.z.dot(-global_basis.z)); var h := u.global_position + u.global_basis * Vector3(-0.21, 0.66, 0.10).lerp(Vector3(-0.07, 0.76, 0.30), de_frente); return o + (h - o).limit_length(0.74) # a mão dela, do lado do corpo ou estendida entre os dois
## Quanto a vista está adiante do corpo entre dois passos da física.
func desvio() -> Vector3: return _p_ant.lerp(_p_atu, Engine.get_physics_interpolation_fraction()) - global_position if _p_atu != Vector3.INF else Vector3.ZERO
func _dar_mao(dt: float) -> void:
	if is_instance_valid(mao_no): mao_fixa = mao_no.global_position
	if mao_fixa != Vector3.INF: mao_dada = mao_fixa
	var quer := segurando_mao > 0.0 and mao_dada != Vector3.INF and (not sem_luz or mao_nua)
	if _porta != null: _dada = 0.0; _tem_dada = false; return
	if quer and _ativa == 1 and not na_velha and _passa < 0.0 and not _trocando: passar_de_mao()
	_dada = move_toward(_dada, 1.0 if quer and _passa < 0.0 and not _trocando and (na_velha or _ativa == 0) else 0.0, dt * 2.2)
	if _dada <= 0.0:
		if _tem_dada: _tem_dada = false; _maos[1].visible = false; _maos[1].get_parent().reparent(_com_lampiao, false); _mangas[1].basis = Basis.IDENTITY
		return
	if not _tem_dada: _tem_dada = true; _maos[1].get_parent().reparent(_livre, false); _maos[1].transform = Transform3D.IDENTITY; _maos[1].visible = true
	var ombro := global_position + global_basis * Vector3(-0.20, 1.27 - 0.62 * agacha, 0.0); var k := smoothstep(0.0, 1.0, _dada); var onde := mao_dada if mao_dada != Vector3.INF else _onde_dada; _onde_dada = onde; if cuidado > 0.0: onde += desvio() * cuidado; ombro += desvio() * cuidado
	var pos := (camera.global_transform * Vector3(-0.42, -0.78, -0.02)).lerp(onde + Vector3(0, 0.035, 0) - (onde - ombro).normalized() * 0.05, k); var f := (pos - ombro).normalized(); f = (f * Vector3(1, 0.85, 1)).normalized()
	_livre.global_transform = Transform3D(Basis.looking_at(f, Vector3.UP) * Basis(Vector3.BACK, -0.95) * Basis(Vector3.RIGHT, -0.18), pos)
	var mg := _mangas[1]; var ate := (mg.get_parent() as Node3D).global_transform.affine_inverse() * (ombro + global_basis * Vector3(-0.10, -0.12, 0.16)) - mg.position; mg.basis = estica_manga(ate)
## Vira a manga para o ombro e estica o que faltar, para ela nunca acabar no ar.
static func estica_manga(ate: Vector3) -> Basis:
	var e := MANGA.normalized(); var est := maxf(ate.length() / MANGA.length(), 1.0) - 1.0
	return Basis(Quaternion(e, ate.normalized())) * Basis(Vector3(1.08 + est * e.x * e.x, est * e.x * e.y, est * e.x * e.z), Vector3(est * e.x * e.y, 1.08 + est * e.y * e.y, est * e.y * e.z), Vector3(est * e.x * e.z, est * e.y * e.z, 1.08 + est * e.z * e.z))
var _onde_dada := Vector3.ZERO

## Mão viva: de tempos em tempos um dedo alivia, a pegada se ajeita do mindinho ao indicador ou o punho aperta. 0 = fechada, 1 = aberta, negativo = apertando.
var _dedos: Array[PackedFloat32Array] = []
var _gestos: Array[Vector4] = [] ## dedo, começo, duração, quanto
var _prox_gesto := 4.0
var dedos_teste: Variant = null
func _gesto(d: int, espera_: float, dura: float, quanto: float) -> void: _gestos.append(Vector4(d, Ilha.tempo + espera_, dura, quanto))
func _mexer_dedos(dt: float, corr: float) -> void:
	var t := Ilha.tempo; _prox_gesto -= dt
	if _prox_gesto <= 0.0 and _passa < 0.0:
		_prox_gesto = randf_range(4.0, 11.0) * lerpf(1.0, 0.6, smoothstep(30.0, 90.0, _seg_mao)); var x := randf() # mão cansada se ajeita mais
		if x < 0.34: # ajeita a pegada, um dedo atrás do outro
			for i in 4: _gesto(3 - i, i * 0.11, 0.55, randf_range(0.32, 0.46)); _gesto(3 - i, 0.42 + i * 0.09, 0.9, -0.09)
			_gesto(4, 0.30, 0.6, 0.28)
		elif x < 0.62: var d := randi() % 4; _gesto(d, 0.0, randf_range(0.6, 1.1), randf_range(0.30, 0.48)); if d < 3: _gesto(d + 1, 0.07, 0.7, randf_range(0.12, 0.22))
		elif x < 0.86: for i in 5: _gesto(i, randf() * 0.08, randf_range(0.9, 1.4), -0.11)
		else: _gesto(4, 0.0, 0.9, 0.42)
	var aperta := -0.07 * maxf(corr, clampf(Ilha.perigo * 1.5, 0.0, 1.0)) - clampf(_tranco.v.length() * 0.05, 0.0, 0.05); var u := _passa / PASSA
	_gestos = _gestos.filter(func(g: Vector4) -> bool: return t < g.y + g.z)
	for m in 3:
		if m == 2 and not na_velha or m < 2 and (not _maos[m].visible or na_velha and _porta == null and not _tem_dada): continue
		for d in 5:
			var q := aperta + _acaso.get_noise_1d(t * 0.6 + d * 37.0) * 0.025; for g in _gestos: if int(g.x) == d and t > g.y: q += g.w * pow(sin(PI * (t - g.y) / g.z), 2.0)
			var at := (d if d < 4 else 1) * 0.018
			if _passa >= 0.0 and m < 2: q = (0.62 * smoothstep(0.58 + at, 0.68 + at, u) * (1.0 - 0.35 * smoothstep(0.75, 1.0, u))) if m == _ativa else 0.85 * (1.0 - smoothstep(0.42 + at, 0.53 + at, u))
			if _porta != null and m == _ab_mao: q = _ab_dedos
			elif _tem_dada and m == 1: q = (mao_abre if mao_abre >= 0.0 else -0.05 if mao_no != null else 0.44 if d < 4 else 0.34) + 0.05 * sin(t * 0.9)
			if dedos_teste != null: q = dedos_teste[d]
			_dedos[m][d] = lerpf(_dedos[m][d], q, 1.0 - exp(-dt * 16.0)); _luvas[m].set_blend_shape_value(d, _dedos[m][d])

## O lampião é um peso pendurado: atrasa quando se anda, passa do ponto quando se para e procura sempre o chão.
func _balancar(dt: float) -> void:
	var p := _mao.global_position; if _mao_ant == Vector3.INF or p.distance_to(_mao_ant) > 1.5: _mao_ant = p; _mao_vel = Vector3.ZERO
	var v := (p - _mao_ant) / maxf(dt, 0.001); var a := ((v - _mao_vel) / maxf(dt, 0.001)).limit_length(14.0); _mao_ant = p; _mao_vel = _mao_vel.lerp(v, 1.0 - exp(-dt * 12.0))
	a = global_basis.inverse() * a; var sopro := 0.0 if coberto else Ilha.tempestade * 2.2 * (sin(Ilha.tempo * 1.9) + 0.6 * sin(Ilha.tempo * 4.3))
	_pend_v += (Vector2(a.z * 1.3, -a.x * 0.8 + sopro) - _pend * 58.0 - _pend_v * 5.0) * dt; _pend = (_pend + _pend_v * dt).limit_length(0.26)
	var incl := clampf(camera.rotation.x, -0.95, 0.75); _lampiao.global_basis = (global_basis * Basis(Vector3.RIGHT, camera.rotation.x - incl) * Basis.from_euler(Vector3(_pend.x, 0.0, _pend.y))).orthonormalized() # prumo de verdade: não segue a mão nem a cabeça
	var bate := _pend_v.length(); _range_t -= dt
	if bate > 0.9 and _range_t <= 0.0 and not na_velha: _range_t = randf_range(0.45, 1.3); _alca.volume_db = lerpf(-34.0, -17.0, smoothstep(0.8, 3.2, bate)); _alca.pitch_scale = randf_range(0.9, 1.1); _alca.stream = _sorteia("alca"); _alca.play()

func _pisar(corre: bool) -> void:
	var tipo := "terra"; _pe = 1.0 if int(floorf(_fase)) % 2 == 0 else -1.0; var e := get_world_3d().direct_space_state; var r := e.intersect_ray(PhysicsRayQueryParameters3D.create(global_position + Vector3(0, 0.4, 0), global_position - Vector3(0, 0.6, 0), 1)); var tom := 1.0
	if r:
		var p: String = r.collider.get_meta("piso", "terra")
		if p == "terreno": var s := Ilha.superficie(global_position.x, global_position.z); tipo = "pedra" if s.b > 0.55 else "areia" if s.g > 0.5 else "terra"
		else: tipo = p
	if r: _marcar(r, corre, tipo)
	if _na_neve: tipo = "neve"
	var q := _pes[0]; _pes.push_back(_pes.pop_front()); q.position = Vector3(0.22 * _pe, 0.9, -0.1); q.stream = _sorteia("passos_" + tipo); q.pitch_scale = tom * randf_range(0.94, 1.05) * (1.05 if corre else 1.0)
	if not corre: q.pitch_scale *= lerpf(1.0, 0.93, cuidado)
	q.volume_db = (-0.5 if corre else -4.0 - 5.0 * cuidado) + randf_range(-1.8, 0.8) + (0.0 if coberto else 3.5 * Ilha.tempestade); q.play() # na tempestade a gente ouve o próprio passo por dentro
	_pano.stream = _sorteia("casaco"); _pano.pitch_scale = randf_range(0.92, 1.08) * (1.12 if corre else 1.0); _pano.volume_db = (-9.0 if corre else -15.0) + randf_range(-2.0, 1.0); _pano.play()
	_tranco.v += Vector3(-0.10, -0.16, 0.05 * _pe) * (1.9 if corre else 1.0) * (0.7 if tipo == "neve" or tipo == "areia" else 1.0) * lerpf(1.0, 0.5, cuidado)

## Deixa a pegada: funda na neve, molhada nos primeiros passos depois de entrar em casa.
var _na_neve := false
func _marcar(r: Dictionary, corre: bool, tipo: String) -> void:
	var frente := Vector3(velocity.x, 0, velocity.z).normalized(); if frente.length() < 0.5: return
	var p: Vector3 = r.position + frente.cross(Vector3.UP) * 0.095 * _pe + frente * 0.10; var n := Ilha.neve_em(p, r.collider.get_meta("piso", "") == "terreno", r.normal) if not coberto and global_position.y < 40.0 else 0.0 # na galeria do farol o vento não deixa a neve assentar
	_na_neve = n > 0.35
	if _na_neve: _solado = 9; pegadas.pisar(p, r.normal, frente, _pe, lerpf(0.72, 1.0, n), corre)
	elif _solado > 0 and (tipo == "madeira" or tipo == "pedra"): _solado -= 1; pegadas.molhar(p, r.normal, frente, _pe, _solado / 9.0)
	elif _solado > 0: _solado -= 1

func _process(dt: float) -> void:
	# lampião: a chama respira, encolhe com a rajada e quase morre com o que chega perto
	var t := Ilha.tempo; var n := 0.94 + 0.05 * sin(t * 11.0) + 0.04 * sin(t * 23.7 + 1.3) + 0.03 * sin(t * 5.3) - 0.06 * Ilha.tempestade * maxf(sin(t * 2.1) + sin(t * 3.7), 0.0)
	if Ilha.perigo > 0.2: n *= 0.55 + 0.45 * signf(sin(t * 23.0) + sin(t * 17.3) + 1.4 - Ilha.perigo)
	var quente := lanterna_ligada and not na_velha; _chama = move_toward(_chama, 1.0 if quente else 0.0, dt * (1.6 if quente else 5.0)); var f := n * _chama
	lanterna.light_energy = 3.4 * f; lanterna.visible = _chama > 0.01; _halo.light_energy = 1.1 * f; _vidro.set_instance_shader_parameter("ligado", _chama * clampf(n, 0.4, 1.1))
	_rebate.light_energy = lerpf(0.10, 0.34, maxf(_chama, _fil * 0.55)) * (0.92 + 0.08 * n) * (1.0 - 0.55 * _ab_pega); _halo.omni_range = 1.4 + 0.9 * _ab_pega # a mão que vai longe pega menos claridade e mais fogo
	lanterna.position = Vector3(sin(t * 7.1) * 0.006, -0.165 + sin(t * 11.0) * 0.004, sin(t * 8.7 + 2.0) * 0.006) # as sombras tremem junto
	if _perto > 0.02: lanterna.global_position = lanterna.global_position.lerp(camera.to_global(Vector3(0.10, -0.22, 0.06)), _perto) # de cara na parede, a chama não pode ir parar do outro lado dela
	var ol := camera.global_position; var rz := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(ol, lanterna.global_position, 1)); if rz: lanterna.global_position = rz.position.lerp(ol, 0.35) # nem de lado
	lanterna.light_volumetric_fog_energy = lerpf(0.20, 0.045, smoothstep(6.0, 1.5, Ilha.altura(global_position.x, global_position.z)) if not coberto else 0.0) # na praia a névoa é tão densa que o lampião cegaria
	_camera(dt); _pilha(dt); _balancar(minf(dt, 0.05))
	var quer := -7.0 if cansado else lerpf(-60.0, -13.0, smoothstep(0.65, 0.1, folego)); _respira.volume_db = move_toward(_respira.volume_db, quer, dt * 45.0); if _respira.volume_db > -45.0 and not _respira.playing: _respira.play()
	elif _respira.volume_db <= -55.0: _respira.stop()
	# bafo no ar frio: um sopro por respiração, mais curto e mais cheio quando cansa
	var ciclo := floorf((_ar - 1.2) / TAU) # solta o ar quando o peito desce, junto com a câmera
	if ciclo != _sopro: _sopro = ciclo; if not aquecido: _bafo.amount_ratio = lerpf(1.0, 0.55, folego); _bafo.restart()
	_mirar(dt)

## Pilha velha no frio: rende pouco, amarela antes de morrer, falha, e descansando devolve um resto.
func _pilha(dt: float) -> void:
	if velha_ligada: pilha = maxf(pilha - dt / PILHA, 0.0)
	elif tem_velha and pilha < 0.30: pilha = minf(pilha + dt / 260.0, 0.30)
	if pilha <= 0.0: velha_ligada = false
	var t := Ilha.tempo; var forca := 0.0
	if velha_ligada and na_velha:
		forca = lerpf(0.22, 1.0, smoothstep(0.0, 0.55, pilha)); var ruim := smoothstep(0.32, 0.05, pilha) + 0.12 + Ilha.perigo * 0.8
		if sin(t * 13.0) + sin(t * 7.3 + 1.0) + sin(t * 31.0) * 0.6 > 2.45 - ruim * 1.5: forca *= 0.28 # mau contato
	_fil = lerpf(_fil, forca, 1.0 - exp(-dt * (16.0 if forca > _fil else 9.0))); var acesa := _fil > 0.01; velha.visible = acesa; _brilho_velha.visible = acesa
	velha.light_energy = 13.0 * _fil; velha.light_color = Color(1.0, lerpf(0.46, 0.74, _fil), lerpf(0.14, 0.42, _fil)); _brilho_velha.light_energy = 0.10 * _fil; _vidro_velha.set_instance_shader_parameter("ligado", _fil)

func _criar_bafo() -> void:
	var p := ParticleProcessMaterial.new(); p.direction = Vector3(0.05, -0.05, -1); p.spread = 11.0; p.initial_velocity_min = 0.35; p.initial_velocity_max = 0.75; p.damping_min = 0.4; p.damping_max = 0.6; p.gravity = Vector3(0.12, 0.10, 0.03); p.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE; p.emission_sphere_radius = 0.03
	var c := Curve.new(); c.add_point(Vector2(0, 0.25)); c.add_point(Vector2(1, 1)); var ct := CurveTexture.new(); ct.curve = c; p.scale_curve = ct; var g := Gradient.new(); g.set_color(0, Color(1, 1, 1, 0)); g.set_color(1, Color(1, 1, 1, 0)); g.add_point(0.18, Color.WHITE); g.add_point(0.45, Color(1, 1, 1, 0.45)); var gt := GradientTexture1D.new(); gt.gradient = g; p.color_ramp = gt
	var m := ShaderMaterial.new(); m.shader = load("res://shaders/chuva.gdshader"); m.set_shader_parameter("mascara", load("res://texturas/mascara.png")); m.set_shader_parameter("nevoa", true); m.set_shader_parameter("alfa", 0.050); m.set_shader_parameter("propria", 0.02)
	var q := QuadMesh.new(); q.size = Vector2(0.46, 0.46); q.material = m; _bafo.process_material = p; _bafo.draw_pass_1 = q; _bafo.amount = 9; _bafo.lifetime = 1.7; _bafo.explosiveness = 0.55; _bafo.one_shot = true; _bafo.emitting = false; _bafo.local_coords = false; _bafo.position = Vector3(-0.02, -0.20, -0.30); _bafo.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; camera.add_child(_bafo)

var _perdeu := 0.0
func _mirar(dt: float) -> void:
	var e := get_world_3d().direct_space_state; var o := camera.global_position; var fora: Array[RID] = []; var r := {}
	for k in 4: # o que não responde agora não tapa o que está atrás
		var pq := PhysicsRayQueryParameters3D.create(o, o - camera.global_basis.z * (2.3 if alvo == null else 2.65), 1 | 2); pq.exclude = fora; r = e.intersect_ray(pq)
		if r and r.collider is Interagivel and not (r.collider as Interagivel).pode(): fora.append(r.rid); continue
		break
	# o que já está na mira não escapa com o balanço da respiração
	if alvo != null and alvo.is_queued_for_deletion(): alvo = null; _seg = 0.0; segurando.emit(0.0); mirando.emit(null)
	elif _tinha and not is_instance_valid(alvo): alvo = null; _seg = 0.0; segurando.emit(0.0); mirando.emit(null)
	var a: Interagivel = null
	if r and r.collider is Interagivel and r.collider.pode(): a = r.collider; _ponto_mira = r.position
	elif r: # porta e bancada têm corpo próprio na frente: olha só a camada de interação, logo atrás
		var pq2 := PhysicsRayQueryParameters3D.create(o, r.position - camera.global_basis.z * 0.35, 2); pq2.exclude = fora; var r2 := e.intersect_ray(pq2); if r2 and r2.collider is Interagivel and r2.collider.pode(): a = r2.collider; _ponto_mira = r2.position
	if a and a.alcance > 0.0 and o.distance_to(_ponto_mira) > a.alcance * (1.12 if a == alvo else 1.0): a = null
	if a and not _a_vista(e, o, a): a = null
	if _porta != null: a = null # com a mão ocupada não mira em nada
	if a == null and alvo != null and _seg > 0.0 and _perdeu < 0.3 and alvo.pode() and Input.is_action_pressed("interagir"): _perdeu += dt; a = alvo # um solavanco não faz perder o que já estava pela metade
	elif a == alvo: _perdeu = 0.0
	if a != alvo:
		_perdeu = 0.0
		if _seg > 0.0: segurando.emit(0.0)
		alvo = a; _seg = 0.0; mirando.emit(a)
	_tinha = alvo != null; var toque := _toque; _toque = false
	if alvo == null or travado: return
	if Input.is_action_pressed("interagir") or (toque and alvo.espera() <= 0.0):
		if _usou: return
		_seg += dt; segurando.emit(_seg / alvo.espera() if alvo.espera() > 0.0 else 0.0)
		if _seg >= alvo.espera(): _usou = true; _seg = 0.0; segurando.emit(0.0); alvo.usar(); mirando.emit(alvo if alvo.pode() and _porta == null else null); if not alvo.pode() or _porta != null: alvo = null
	else:
		if _seg > 0.0: segurando.emit(0.0)
		_seg = 0.0; _usou = false

## O objeto só responde se nada sólido, fora ele mesmo e o móvel em que está, ficar entre ele e o olho (janela e parede tapam).
func _a_vista(e: PhysicsDirectSpaceState3D, o: Vector3, a: Interagivel) -> bool:
	var c := a.global_position; var r := e.intersect_ray(PhysicsRayQueryParameters3D.create(o, c, 1))
	return r.is_empty() or r.position.distance_to(c) < 0.45 or not a.atras_nao
