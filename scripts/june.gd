class_name June
extends Node3D
## A June. Senta no chão, corre para o abraço, anda no passo dela de mão dada e, quando precisa, puxa.

enum {PARADA, JOELHOS, VAI, MAO, PUXA}
const PES := [["coxa.E", "canela.E", "pe.E"], ["coxa.D", "canela.D", "pe.D"]]

var corpo := Corpo.new()
var modo := PARADA
var destino := Vector3.ZERO
var rapidez := 2.0
var joelhos := 0.0 ## 1 sentada nos calcanhares
var abraco := 0.0 ## 1 agarrada na cintura do Ellis
var abraco_alvo := 0.0
var abrigo := 0.0
var proteger := false
var olhos_fechados := 0.0
var abrir_bracos := 0.0
var despedida := false
var ceder := 0.0
var casaco: CasacoDado ## o do pai, nos ombros dela
var frio := 0.0 ## encolhida, tremendo, com os braços em volta de si
var _colada := false
var escreve := 0.0 ## 1 riscando a parede
var cara := {"medo": 0.0, "dor": 0.0, "sorriso": 0.0} ## o que o rosto procura
var olhar: Variant = null ## ponto, Callable ou null (ela escolhe)
var guia: Array[Vector3] = [] ## por onde ela puxa
var com_capa := false
var da_mao := false ## segura a mão dele mesmo parada
var pipa := 0.0 ## 1 = braços no alto, segurando a linha
var luz_doi := true ## a lanterna e o facho machucam; os postes não
var doendo := 0.0
var giro := 0.0
var na_escada := false
var jg: Jogador
var mundo: Mundo
var vel := Vector3.ZERO
var _r := {"medo": 0.0, "dor": 0.0, "sorriso": 0.0}
var _pe: Array[Vector3] = [Vector3.ZERO, Vector3.ZERO]
var _de: Array[Vector3] = [Vector3.ZERO, Vector3.ZERO]
var _ar := [false, false]
var _fase := 0.0
var _y := INF
var _t := 0.0
var _mao := 0.0 ## 1 de mão dada
var _rastro: Array[Vector3] = []
var _atras := 0.0
var _prox_olhar := 3.0
var de_re := false ## afasta-se sem dar as costas
var _olha_ele := 1.0
var _pas := 0

static func criar(pai: Node, j: Node, p: Vector3, g: float) -> June:
	var u := June.new(); u.jg = j.jogador; u.mundo = j.mundo; pai.add_child(u); u.global_position = p; u.giro = g; u.rotation.y = g; return u

func _ready() -> void: add_child(corpo); corpo.montar("june"); _solido(); vestir(false); _plantar()
## Ninguém atravessa ela enquanto está parada.
var _corpo_fis := StaticBody3D.new()
func _solido() -> void: var c := CollisionShape3D.new(); var f := CapsuleShape3D.new(); f.radius = 0.17; f.height = 1.15; c.shape = f; c.position.y = 0.62; _corpo_fis.add_child(c); add_child(_corpo_fis)
func _raio(a: Vector3, b: Vector3) -> Dictionary: return get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a, b, 1, [_corpo_fis.get_rid()]))
func vestir(sim: bool) -> void:
	com_capa = sim; var c := corpo.parte("_capa")
	if c: c.visible = sim
	var mg := corpo.parte("_capa_mangas"); if mg: mg.visible = sim
	for me: MeshInstance3D in corpo.malhas: if me != c and me != mg: me.set_instance_shader_parameter("vestida", 1.0 if sim else 0.0)
## Como ela era antes do mar: malha inteira e limpa.
func limpa() -> void:
	for me: MeshInstance3D in corpo.malhas: for i in me.mesh.get_surface_count(): var mt := me.mesh.surface_get_material(i); if mt and mt.resource_path.ends_with("meshy_june.tres"): var lim: ShaderMaterial = mt.duplicate(); lim.set_shader_parameter("sujo", 0.0); me.set_surface_override_material(i, lim)
func cabeca() -> Vector3: return corpo.onde("cabeca") + Vector3(0, 0.08, 0)
func por_em(p: Vector3, g: float) -> void: global_position = p; giro = g; rotation.y = g; _y = INF; vel = Vector3.ZERO; _rastro.clear(); _plantar()

func _chao(p: Vector3) -> float:
	var r := _raio(p + Vector3(0, 0.75, 0), p - Vector3(0, 1.6, 0)); return r.position.y if r else (p.y if na_escada or p.y > Ilha.altura(p.x, p.z) + 1.5 else Ilha.altura(p.x, p.z))

## O lado da mão está livre? Porta e trilha estreita fazem ela ir atrás.
func _cabe(p: Vector3) -> bool:
	var a := jg.global_position + Vector3(0, 0.7, 0); var b := Vector3(p.x, a.y, p.z); return _raio(a, b + (b - a).normalized() * 0.25).is_empty()

## Na torre ela sobe uns degraus à frente, puxando: o ponto da escada a um passo dele, ou INF fora dela.
func _degrau(jp: Vector3) -> Vector3:
	if not na_escada: return Vector3.INF
	var t: Node3D = mundo.farol; var l := t.to_local(jp); if l.y < 0.12 or l.y > 21.7 or Vector2(l.x, l.z).length() > 3.9: return Vector3.INF
	var z := l.y + 0.27; var u := z / 22.4; var a := deg_to_rad(-42.0 + u * 1832.0); var r := clampf(Vector2(l.x, l.z).length(), 1.6, 3.85 - 1.25 * pow(u, 0.85) - 0.42); return t.to_global(Vector3(r * cos(a), z, -r * sin(a)))

## Andam abraçados, no mesmo passo: `proteger` pede, `abrigo` conta quanto já aconteceu.
const COLADA := Vector3(-0.250, 0.0, -0.330)
var _de_olho := 0.0 ## ele baixou a vista para ela
func _agasalhar(dt: float) -> void:
	abrigo = move_toward(abrigo, 1.0 if proteger else 0.0, dt / (2.6 if proteger else 1.6)); jg.cuidado = smoothstep(0.0, 0.6, abrigo)
	_de_olho = lerpf(_de_olho, smoothstep(-0.38, -0.72, jg.camera.rotation.x) if modo != PUXA else 0.0, 1.0 - exp(-dt * 1.8))
	if casaco: casaco.quem = jg; casaco.braco_fora = _mao * (1.0 - abrigo); casaco.chao = _y; casaco.mover(corpo, dt)
	var mg := corpo.parte("_capa_mangas"); if mg and com_capa: mg.visible = not (casaco and not casaco.cai and casaco.fecha > 0.7 and _mao * (1.0 - abrigo) < 0.15) # braço por baixo da lã: só as mãos aparecem na beirada

func por_casaco(nas_maos := false) -> void:
	if not casaco: casaco = CasacoDado.new(); add_child(casaco)
	if nas_maos: casaco.veste = 0.0; casaco.fecha = 0.0
	else: casaco.quem = null; casaco.chao = global_position.y; casaco.pronto(corpo)
func tirar_casaco() -> void: if casaco: casaco.queue_free(); casaco = null

## A vista corre entre um passo e outro da física; quem está colado nele corre junto, senão treme.
func _process(_dt: float) -> void:
	var k := smoothstep(0.0, 0.7, abrigo)
	if k > 0.0: _colada = true; corpo.position = global_basis.inverse() * (jg.desvio() * k)
	elif _colada: _colada = false; corpo.position = Vector3.ZERO
	if casaco and _colada: casaco.global_position = casaco._T.origin + jg.desvio() * k

func _physics_process(dt: float) -> void:
	if not visible: return
	if _colada: corpo.position = Vector3.ZERO
	_t += dt; _corpo_fis.collision_layer = 1 if modo <= JOELHOS and abraco_alvo < 0.5 and abraco < 0.1 else 0; var p := global_position; var quer := Vector3.ZERO; var v := 0.0; var para := Vector3.ZERO; var jp := jg.global_position; var jv := Vector3(jg.velocity.x, 0, jg.velocity.z)
	var junto := smoothstep(0.04, 0.62, abrigo); var perto := jg.to_global(COLADA)
	match modo:
		VAI: quer = destino - p; quer.y = 0.0; v = minf(rapidez, quer.length() * 4.0); para = (jp - p) * Vector3(1, 0, 1) if de_re else quer if quer.length() > 0.15 else Vector3.ZERO
		MAO, PUXA:
			if _rastro.is_empty() or _rastro[-1].distance_to(jp) > 0.25: _rastro.append(jp); if _rastro.size() > 14: _rastro.pop_front()
			var f := -jg.global_basis.z; f.y = 0.0; f = f.normalized(); if jv.length() > 0.6: f = f.lerp(jv.normalized(), 0.75).normalized()
			if modo == PUXA and not guia.is_empty():
				while guia.size() > 1 and Vector2(guia[0].x - jp.x, guia[0].z - jp.z).length() < 2.2: guia.pop_front()
				var g := guia[0] - jp; g.y = 0.0; f = g.normalized()
			var deg := _degrau(jp); if deg != Vector3.INF: f = (deg - jp) * Vector3(1, 0, 1); f = f.normalized()
			var esq := Vector3(f.z, 0, -f.x); var alvo := jp + f * (1.02 if modo == PUXA else 0.62) + esq * (0.34 if modo == PUXA else 0.58)
			if deg != Vector3.INF: alvo = deg
			_atras = move_toward(_atras, 0.0 if deg != Vector3.INF or _cabe(alvo) else 1.0, dt * 2.5)
			if _atras > 0.5: alvo = _rastro[maxi(_rastro.size() - 4, 0)] if _rastro[0].distance_to(jp) > 0.5 else jp - f * 0.7
			alvo = alvo.lerp(perto, junto)
			quer = alvo - p; quer.y = 0.0; v = minf(quer.length() * 5.0 + jv.length() * 0.6, 5.6); if quer.length() < 0.10 and jv.length() < 0.2: v = 0.0
			para = jv if jv.length() > 0.5 else Vector3.ZERO
			if quer.length() > 4.0: por_em(alvo, atan2(f.x, f.z)); return
	vel = vel.lerp(quer.normalized() * v if v > 0.0 else Vector3.ZERO, 1.0 - exp(-dt * 9.0)); var vl := vel.length(); global_position.x += vel.x * dt; global_position.z += vel.z * dt
	if para.length() > 0.1: giro = lerp_angle(giro, atan2(para.x, para.z), 1.0 - exp(-dt * 7.0))
	elif olhar != null and modo != JOELHOS: var o := _alvo_olhar() - global_position; if absf(wrapf(atan2(o.x, o.z) - giro, -PI, PI)) > 0.7: giro = lerp_angle(giro, atan2(o.x, o.z), 1.0 - exp(-dt * 3.0))
	if junto > 0.0:
		global_position.x = lerpf(global_position.x, perto.x, junto)
		global_position.z = lerpf(global_position.z, perto.z, junto)
		giro = lerp_angle(giro, jg.rotation.y + PI - lerpf(0.16, 0.72, _de_olho), 1.0 - exp(-dt * 6.0 * junto))
		vl = lerpf(vl, jv.length(), junto)
	rotation.y = giro; var h := _chao(Vector3(global_position.x, jp.y if na_escada and modo >= MAO else global_position.y, global_position.z)); if _y == INF: _y = h; _plantar()
	_y = lerpf(_y, lerpf(h, jp.y, junto*0.85), 1.0 - exp(-dt * 13.0)); global_position.y = _y; joelhos = move_toward(joelhos, 1.0 if modo == JOELHOS else 0.0, dt / 0.9); abraco = lerpf(abraco, abraco_alvo, 1.0 - exp(-dt * 6.0))
	_mao = move_toward(_mao, 1.0 if (modo >= MAO or da_mao) and jg.segurando_mao > 0.0 and _atras < 0.6 else 0.0, dt * 2.2); _luz(dt); _pisar(dt, vl); _posar(dt, vl); _agasalhar(dt)

## A lanterna acesa na cara dela, ou o facho passando: dói.
func _luz(dt: float) -> void:
	var L := 0.0
	if luz_doi:
		var d := cabeca() - jg.camera.global_position; var perto := smoothstep(5.0, 1.2, d.length()); var fr := smoothstep(0.35, 0.85, -jg.camera.global_basis.z.dot(d.normalized()))
		if jg.lanterna_ligada and not jg.na_velha or jg.velha_ligada and jg.na_velha: L = perto * fr * (0.8 if modo < MAO else 0.12)
		if mundo.farol.ilumina(global_position) and Vector2(global_position.x - mundo.farol.global_position.x, global_position.z - mundo.farol.global_position.z).length() > 6.0 and jg.clima_dentro() < 0.5: L = 1.0
	doendo = move_toward(doendo, L, dt * (3.0 if L > doendo else 1.2))

func _plantar() -> void:
	for i in 2: var s := 1.0 - 2.0 * i; var c := global_position + Basis(Vector3.UP, giro) * Vector3(0.075 * s, 0, 0); c.y = _chao(c) if is_inside_tree() else c.y; _pe[i] = c; _ar[i] = false

func _pisar(dt: float, v: float) -> void:
	var corre := smoothstep(1.9, 3.6, v); var passada := lerpf(0.80, 1.75, corre); _fase += v * dt / passada;
	if abrigo > 0.4: _fase += wrapf(jg._fase * 0.5 - _fase, -0.5, 0.5) * minf(dt * 5.0 * abrigo, 1.0) # no mesmo passo que ele
	var no_ar := lerpf(0.42, 0.62, corre)
	for i in 2:
		var s := 1.0 - 2.0 * i; var casa := global_position + global_basis * Vector3(0.07 * s, 0, 0); var u := fposmod(_fase + 0.5 * i, 1.0)
		if v < 0.12:
			if not _ar[i] and not _ar[1 - i] and Vector2(_pe[i].x - casa.x, _pe[i].z - casa.z).length() > 0.13: _ar[i] = true; casa.y = _chao(casa); _de[i] = casa
			if _ar[i]: _pe[i] = _pe[i].move_toward(_de[i], dt * 1.1); if _pe[i].distance_to(_de[i]) < 0.02: _ar[i] = false
			continue
		if u < no_ar:
			if not _ar[i]: _ar[i] = true; _de[i] = _pe[i]
			var k := u / no_ar; var fim := casa + vel / maxf(v, 0.2) * passada * (1.0 - no_ar) * 0.5; fim.y = _chao(fim) if k > 0.4 else lerpf(_de[i].y, _y, k); _pe[i] = _de[i].lerp(fim, smoothstep(0.0, 1.0, k)) + Vector3(0, sin(k * PI) * lerpf(0.06, 0.17, corre), 0)
		elif _ar[i]:
			_ar[i] = false; _pe[i].y = _chao(_pe[i]); _pas = (_pas + 1) % 8; var piso := "madeira" if na_escada or jg.clima_dentro() > 0.5 else "neve"; Voz.som("passos_%s_%d" % [piso, _pas], self, -13.0 + 4.0 * corre - 4.0 * abrigo, 2.5, randf_range(1.25, 1.4))
		if _pe[i].distance_to(casa) > 1.3: _pe[i] = casa; _pe[i].y = _chao(casa)

func _alvo_olhar() -> Vector3: return (olhar as Callable).call() if olhar is Callable else olhar if olhar != null else jg.camera.global_position
func _posar(dt: float, v: float) -> void:
	var c := corpo; var w := _fase * TAU; var corre := smoothstep(1.9, 3.6, v); var anda := smoothstep(0.1, 0.9, v); var k := smoothstep(0.0, 1.0, joelhos); var ab := abraco; var resp := sin(_t * lerpf(1.7, 3.6, corre)); var hq := c.rest("quadril").y; var falando: bool = Voz.falando != "" and Voz.falas[Voz.falando].quem == "JUNE"
	c.raiz = Vector3(sin(w) * 0.014 * anda, lerpf(-0.018 * anda - 0.045 * corre + cos(w * 2.0) * 0.014 * (anda + corre), 0.235 - hq, k), lerpf(0.0, -0.05, k) + 0.02 * ab)
	c.gira("quadril", Vector3(lerpf(3.0 * anda + 9.0 * corre, -6.0, k) + 5.0 * ab, sin(w) * 6.0 * anda, sin(w) * 2.5 * anda)); c.gira("coluna", Vector3(2.0 * anda + 5.0 * corre + 7.0 * k + 8.0 * ab + 6.0 * doendo, -sin(w) * 5.0 * anda, 0)); c.gira("peito", Vector3(resp * 1.1 + 3.0 * corre + 4.0 * k + 9.0 * doendo, -sin(w) * 5.0 * anda, sin(_t * 0.8) * 0.8)); c.aplicar()
	if abrigo > 0.0: # encosta o ombro nele e encolhe; de vez em quando um arrepio
		var ju := smoothstep(0.35, 1.0, abrigo); c.gira("coluna", Vector3(5.0 + 2.0 * anda + 3.0 * doendo, -sin(w) * 4.0 * anda, 4.5) * ju); c.gira("peito", Vector3(6.0 + resp * 1.3 + 7.0 * doendo, -sin(w) * 3.0 * anda, 6.0) * ju); c.aplicar()
	if frio > 0.0: var tr := sin(_t * 51.0) * (0.45 + 0.55 * smoothstep(-0.2, 0.7, sin(_t * 1.9))) * frio; c.gira("coluna", Vector3(5.0 * frio + tr * 0.4, tr * 0.5, 0)); c.gira("peito", Vector3(8.0 * frio + resp * 1.3 + tr * 0.6, tr * 0.7, 0)); c.gira("pescoco", Vector3(4.0 * frio, 0, tr * 0.6)); c.aplicar()
	var inv := global_transform.affine_inverse()
	for i in 2:
		var o: Array = PES[i]; var s := 1.0 - 2.0 * i; var alt := c.rest(o[2]).y; var p := inv * _pe[i] + Vector3(0, alt, 0); p = p.lerp(Vector3(0.10 * s, 0.075, -0.17), k); c.alcanca(o[0], o[1], o[2], p, Vector3(s * lerpf(0.10, 0.22, k), lerpf(0.1, 0.2, k), 1.0))
	c.aplicar()
	for i in 2:
		var l := "E" if i == 0 else "D"; var s := 1.0 - 2.0 * i; var solta := 0.5 if _ar[i] and v > 0.2 else 0.0; c.firma("pe." + l, Quaternion.from_euler(Vector3(lerpf(solta, 2.15, k), s * 0.10, 0)))
	_braco(c, inv, w, anda, corre, k, ab, resp); c.aplicar()
	# rosto e olhar: anda olhando o caminho, de vez em quando confere se ele ainda está ali
	_prox_olhar -= dt; if _prox_olhar < 0.0: _olha_ele = 1.0 - _olha_ele; _prox_olhar = randf_range(1.4, 2.6) if _olha_ele > 0.5 else randf_range(2.5, 6.0)
	var alvo := _alvo_olhar(); var frente := global_position + global_basis * Vector3(sin(_t * 0.31) * 1.2, 1.0 + sin(_t * 0.23) * 0.25, 4.0)
	if olhar == null: alvo = alvo if falando or _olha_ele > 0.5 and corre < 0.4 or modo == PARADA else frente
	_foco = _foco.lerp(alvo, 1.0 - exp(-dt * 4.5)) if _foco != Vector3.ZERO else alvo
	if modo == JOELHOS and olhar == null: c.gira("pescoco", Vector3(10, 4.0 * sin(_t * 0.5), 0)); c.gira("cabeca", Vector3(9 + 2.0 * sin(_t * 0.9), 0, 3.0 * sin(_t * 0.37)))
	else: c.olha(_foco, 1.0 - 0.75 * ab, 68.0)
	if abrigo > 0.0:
		var ju := smoothstep(0.3, 1.0, abrigo); var sobe := maxf(_de_olho, (0.30 if falando else 0.0) * (1.0 - corre)); _rosto_pai = lerpf(_rosto_pai, sobe, 1.0 - exp(-dt * 2.2)); var qp: Quaternion = c.q["pescoco"]; var qc: Quaternion = c.q["cabeca"]
		c.olha(jg.camera.global_position, 1.0, 74.0); c.q["pescoco"] = qp.slerp(c.q["pescoco"], _rosto_pai * ju); c.q["cabeca"] = qc.slerp(c.q["cabeca"], _rosto_pai * ju); c.q["pescoco"] = Quaternion(Vector3(0, 0, 1), 0.20 * ju * (1.0 - 0.6 * _rosto_pai)) * (c.q["pescoco"] as Quaternion) # a cabeça descansa no lado dele
	if ab > 0.05: c.q["cabeca"] = Quaternion.from_euler(Vector3(0.42, 0.85, 0.10) * ab) * (c.q["cabeca"] as Quaternion)
	if doendo > 0.05: c.q["cabeca"] = Quaternion.from_euler(Vector3(0.30, -0.55, 0) * doendo) * (c.q["cabeca"] as Quaternion)
	for n: String in _r: _r[n] = lerpf(_r[n], maxf(cara[n], doendo if n == "dor" else 0.0), 1.0 - exp(-dt * 2.4)); c.forma(n, minf(_r[n], 1.0) * (1.15 if n == "sorriso" else 1.0))
	c.rosto(dt, falando); var fecha := maxf(olhos_fechados, maxf(0.75 * smoothstep(0.3, 0.8, doendo), 0.10 * _r.sorriso + 0.12 * abrigo * (1.0 - _r.medo) + 0.45 * smoothstep(0.4, 1.0, ab))); var pis := clampf(1.0 - absf(c._pisca + 0.08) / 0.08, 0.0, 1.0) if c._pisca < 0.0 else 0.0; c.forma("pisca", maxf(fecha, pis))
	c.aplicar(); _olhos(c, dt, falando)
	c.aplicar()
var _rosto_pai := 0.0
## Olho de gente não fica cravado: pula de um ponto a outro, foge um instante e volta.
var _pulo := Vector2.ZERO
var _prox_pulo := 0.0
var _foge_olho := 0.0
var _mira := Vector2.ZERO
func _olhos(c: Corpo, dt: float, falando: bool) -> void:
	_prox_pulo -= dt; _foge_olho = maxf(_foge_olho - dt, 0.0)
	if _prox_pulo < 0.0:
		_prox_pulo = randf_range(0.35, 1.7)
		if _foge_olho <= 0.0 and randf() < (0.30 if falando else 0.20): _foge_olho = randf_range(0.5, 1.3); _pulo = Vector2([-1.0, 1.0].pick_random() * randf_range(0.12, 0.24), randf_range(0.04, 0.16)); _prox_pulo = _foge_olho
		else: _pulo = Vector2(randf_range(-0.035, 0.035), randf_range(-0.025, 0.025))
	var al := jg.camera.global_position if _rosto_pai > 0.35 else _foco; var d: Vector3 = (c._D["cabeca"] as Quaternion).inverse() * (c.to_local(al) - (c._pos["olho.E"] as Vector3).lerp(c._pos["olho.D"], 0.5)); var alvo := Vector2(clampf(atan2(d.x, d.z), -0.26, 0.26), clampf(-atan2(d.y, Vector2(d.x, d.z).length()), -0.17, 0.17)) if d.length() > 0.05 else Vector2.ZERO
	alvo = (alvo + _pulo).clamp(Vector2(-0.30, -0.18), Vector2(0.30, 0.20)); _mira = _mira.lerp(alvo, 1.0 - exp(-dt * 26.0)); for n: String in ["olho.E", "olho.D"]: c.q[n] = Quaternion.from_euler(Vector3(_mira.y, _mira.x, 0))
var _foco := Vector3.ZERO

func _braco(c: Corpo, inv: Transform3D, w: float, anda: float, corre: float, k: float, ab: float, resp: float) -> void:
	for l: String in ["E", "D"]:
		var s := 1.0 if l == "E" else -1.0; var o := inv * c.onde("braco." + l); var bal := sin(w + (PI if l == "E" else 0.0)); var L := c.rest("braco." + l).distance_to(c.rest("antebraco." + l)) + c.rest("antebraco." + l).distance_to(c.rest("mao." + l))
		var p := o + Vector3(s * 0.075, -L * 0.96 + 0.15 * corre + resp * 0.003, 0.035 + bal * (0.12 * anda + 0.12 * corre)); var polo := Vector3(s * 0.5, 0.0, -1.0); var ded := Vector3(-s * 0.05, -1.0, 0.20 + 0.7 * corre); var palma := Vector3(-s, 0, -0.2); var f := 0.30 + 0.35 * corre
		p = p.lerp(Vector3(s * 0.10, 0.335, 0.20), k); ded = ded.lerp(Vector3(-s * 0.3, -0.25, 1.0), k); palma = palma.lerp(Vector3(0, -1, 0), k)
		if ab > 0.02: var m := smoothstep(0.0, 1.0, ab); p = p.lerp(Vector3(s * 0.19, o.y - 0.04, 0.40), m); polo = polo.lerp(Vector3(s, -0.3, 0), m); ded = ded.lerp(Vector3(-s * 0.8, 0.1, 0.6), m); palma = palma.lerp(Vector3(-s * 0.5, 0, -1), m); f = lerpf(f, 0.25, m)
		if l == "D" and escreve > 0.02: p = p.lerp(Vector3(-0.10 + sin(_t * 0.4) * 0.05, 0.62 + 0.035 * sin(_t * 4.2) * smoothstep(-0.2, 0.3, sin(_t * 0.9)), 0.33), escreve); ded = ded.lerp(Vector3(0.1, 0.5, 1), escreve); palma = palma.lerp(Vector3(0.6, -0.6, 0), escreve); f = lerpf(f, 0.7, escreve)
		if pipa > 0.02: p = p.lerp(Vector3(s * 0.05, o.y + 0.20 + (0.05 if l == "D" else -0.03) + sin(_t * 2.1 + s) * 0.03, 0.25), pipa); polo = polo.lerp(Vector3(s, -0.8, 0), pipa); ded = ded.lerp(Vector3(-s * 0.4, 0.8, 0.5), pipa); palma = palma.lerp(Vector3(-s, 0, 0.3), pipa); f = lerpf(f, 0.85, pipa)
		if l == "E" and doendo > 0.05: p = p.lerp(o + Vector3(-0.03, 0.20, 0.17), doendo); polo = polo.lerp(Vector3(0.9, -0.5, 0.2), doendo); ded = ded.lerp(Vector3(-0.8, 0.7, 0), doendo); palma = palma.lerp(Vector3(0.1, 0, 1), doendo); f = lerpf(f, 0.12, doendo)
		if l == "D" and _mao > 0.01: # a mão dela dentro da dele
			var m := smoothstep(0.0, 1.0, _mao); var alvo := jg.ponto_mao(self); var lp := inv * alvo; p = p.lerp(o + (lp - o).limit_length(L * 0.985), m); jg.mao_dada = to_global(o + (lp - o).limit_length(L * 0.985)); polo = polo.lerp(Vector3(-0.8, -0.6, -0.4), m); var dl := (lp - o).normalized(); ded = ded.lerp(dl + Vector3(0, 0.25, 0), m); palma = palma.lerp(Vector3(-0.6, -0.5, 0), m); f = lerpf(f, 0.55, m)
		var abr := maxf(frio, smoothstep(0.15, 0.85, casaco.fecha) if casaco and not casaco.cai else 0.0) * (1.0 - _mao * (1.0 - abrigo) if l == "D" else 1.0)
		if abr > 0.0: # braços cruzados no peito: abraçada em si mesma, ou no casaco, que ela fecha com as duas mãos
			var com := smoothstep(0.15, 0.85, casaco.fecha) if casaco else 0.0; var pt := inv * c.ponto("peito", (Vector3(-0.105, 0.015, 0.125) if l == "E" else Vector3(0.105, -0.010, 0.140)).lerp(Vector3(0.040, 0.078, 0.188) if l == "E" else Vector3(-0.026, 0.102, 0.194), com)); p = p.lerp(pt, abr); polo = polo.lerp(Vector3(s * lerpf(0.7, 0.42, com), -1.0, lerpf(0.1, -0.15, com)), abr); ded = ded.lerp(Vector3(-s, 0.35, 0.15), abr); palma = palma.lerp(Vector3(0, -0.1, -1), abr); f = lerpf(f, lerpf(0.40, 0.97, com), abr)
		if abrir_bracos > 0.0:
			p = p.lerp(o + Vector3(s*0.28,0.035,0.25), abrir_bracos)
			polo = polo.lerp(Vector3(s,-0.7,0), abrir_bracos)
			ded = ded.lerp(Vector3(s*0.2,0.1,1), abrir_bracos)
			f = lerpf(f,0.12,abrir_bracos)
		if ceder > 0.0:
			# As mangas vazias pendem dos ombros, com um pequeno atraso nos punhos.
			var cai := smoothstep(0.02,1.0,ceder)
			p = p.lerp(o + Vector3(s*0.065,-L*0.94,0.08+0.11*sin(PI*ceder)),cai)
			polo = polo.lerp(Vector3(s,-0.4,-0.5),cai)
		c.alcanca("braco." + l, "antebraco." + l, "mao." + l, p, polo); c.aplicar(); c.mao_para(l, ded, palma); c.dedos(l, f)
	if abrigo > 0.0: # o braço dele em volta dela, a mão no ombro de lá
		var om := c.onde("braco.E") + global_basis * Vector3(0.072, 0.086 + 0.004 * sin(_t * 1.1), 0.004); var k2 := smoothstep(0.0, 0.5, abrigo); jg.mao_dada = jg.mao_dada.lerp(om, k2) if jg.mao_dada.is_finite() else om
	elif despedida: pass # as duas mãos seguem as costas e depois a capa
	elif abraco > 0.35: jg.mao_dada = to_global(Vector3(-0.03, 0.80, -0.10)) # a mão dele nas costas dela
	elif _mao <= 0.01: jg.mao_dada = Vector3.INF
