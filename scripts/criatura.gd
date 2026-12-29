class_name Criatura
extends Node3D
## O que veio do fundo. Anda de quatro, com as mãos e os pés pousando de verdade no chão. Na luz, rasteja; no escuro, corre.

signal pegou ## alcançou o Ellis

enum {PARADA, SAI_DO_MAR, CACA, RONDA, RECUA, GUIADA, ESCADA}
const PATAS := [["braco.E", "antebraco.E", "mao.E"], ["coxa.D", "canela.D", "pe.D"], ["braco.D", "antebraco.D", "mao.D"], ["coxa.E", "canela.E", "pe.E"]]

var corpo := Corpo.new()
var modo := PARADA
var ereto := 0.0 ## 0 de quatro, 1 em pé, curvada
var ereto_alvo := 0.0
var vel := Vector3.ZERO
var ritmo := 1.0 ## dificuldade da caça
var folga := 0.95 ## colada nele, anda a esta fração da velocidade dele: acima de 1, ganha terreno
var aperta := 0.0 ## segundos colada em quem só anda até perder a paciência (0 = nunca)
var piso: Variant = null ## altura do chão quando ela está dentro de uma construção
var _colada := 0.0
var destino := Vector3.ZERO ## para onde vai quando está sendo guiada ou recuando
var rapidez := 3.0 ## velocidade quando guiada
var olhar_para: Variant = null ## ponto do mundo; sem ele, encara o Ellis
var presenca := 1.0 ## quanto pesa no medo (filtro, coração, música)
var raio_ronda := 15.0
var luz_nela := 0.0 ## 0 no escuro, 1 em cheio na lanterna ou no facho
var isca: OmniLight3D
var apagada := false ## a isca some quando ela quer
var jg: Jogador
var mundo: Mundo
var clima: Clima
var _pos_pata: Array[Vector3] = [Vector3.ZERO, Vector3.ZERO, Vector3.ZERO, Vector3.ZERO]
var _de: Array[Vector3] = [Vector3.ZERO, Vector3.ZERO, Vector3.ZERO, Vector3.ZERO]
var _no_ar := [false, false, false, false]
var _fase := 0.0
var _y := INF
var _y_terra := 0.0
var _giro := 0.0
var _ter: RID
var _patas: Node
var _desvio := 0.0
var _lado := 1.0
var _voz := 4.0
var _brava := 0.0 ## sobe quando a luz bate: ela encolhe, abre a boca e para
var furia := 0.0 ## boca aberta e corpo sacudindo, a mando da cena
var afunda := 0.0 ## quanto ainda está debaixo da água
var _t := 0.0
var _ousa := 0.0
var _fita := 0.0
var _br := 1.0
var _feito := false

static func criar(pai: Node, j: Node, p: Vector3) -> Criatura:
	var c := Criatura.new(); c.jg = j.jogador; c.mundo = j.mundo; c.clima = j.clima; pai.add_child(c); c.global_position = p; return c

func _ready() -> void:
	add_child(corpo); corpo.montar("criatura"); corpo.piscar = false; var t: StaticBody3D = mundo.find_child("Terreno", true, false); if t: _ter = t.get_rid()
	var b := BoneAttachment3D.new(); corpo.esq.add_child(b); b.bone_name = "isca"; isca = OmniLight3D.new(); b.add_child(isca); isca.light_color = Color(1.0, 0.90, 0.58); isca.omni_range = 4.2; isca.light_energy = 1.3; isca.light_volumetric_fog_energy = 0.42; isca.shadow_enabled = true; isca.shadow_bias = 0.05; isca.light_size = 0.03
	_patas = Voz.laco("patas", self, -60.0, 5.0); for l: String in ["E", "D"]: corpo.dedos(l, 0.16)

func _exit_tree() -> void: Ilha.perigo = 0.0

func dist() -> float: return Vector2(global_position.x - jg.global_position.x, global_position.z - jg.global_position.z).length()

## Chão ou água rasa: ela anda nos dois.
func _chao(p: Vector3, solido := false) -> float:
	if piso != null: return piso
	if modo == ESCADA: var u := _torre.to_local(p); var a := rad_to_deg(atan2(-u.z, u.x)) + 42.0; var z := (a + 360.0 * roundf((_alto / 22.4 * 1832.0 - a) / 360.0)) / 1832.0 * 22.4; return _torre.global_position.y + clampf(z, 0.0, 22.4)
	var h := maxf(Ilha.altura(p.x, p.z), -1.1)
	if solido: var r := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(p + Vector3(0, 1.4, 0), p - Vector3(0, 2.4, 0), 1)); if r: h = maxf(h, r.position.y)
	return h

## Quanto de luz há em cima dela.
func _luz() -> float:
	var p := global_position + Vector3(0, 0.8, 0); var v := 0.0; var o := jg.camera.global_position; var d := p - o; var L := d.length(); var f := -jg.camera.global_basis.z.dot(d / maxf(L, 0.01))
	if (jg.lanterna_ligada and not jg.na_velha and L < 10.5 and f > 0.55): v = smoothstep(10.5, 6.0, L)
	elif jg.velha_ligada and jg.na_velha and L < 13.0 and f > 0.9: v = smoothstep(13.0, 8.0, L)
	if v > 0.0: var r := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(o, p, 1)); if r and r.position.distance_to(p) > 1.2: v = 0.0
	if mundo.farol.ilumina(p): v = 1.0
	return maxf(v, 1.0 if claro(p) < 3.6 else 0.0)

## Distância até o poste aceso mais perto (INF se nenhum).
func claro(p: Vector3) -> float:
	var m := INF
	for q in mundo.postes: if q.ligado > 0.5 and Ilha.rede > 0.4: var o: Vector3 = (q.halo as Node3D).global_position; m = minf(m, Vector2(p.x - o.x, p.z - o.z).length())
	return m

## Dentro da torre ela sobe pelos degraus: anda na curva da escada, a uma volta de distância de quem foge.
var mansa := false ## desta vez ela não ataca
var larga_com_luz := false ## a caçada acaba no instante em que o gerador pega
var _calma := 0.0 ## mansa: o corpo se ergue um pouco e mostra o rosto
var _mp := 0.0
var subida := -1.0 ## metros por segundo; negativo = no passo de quem foge
var mao_em: Variant = null ## ponto do mundo que a mão esquerda segura
var _torre: Node3D
var _alto := 0.0
var degraus := 1.25 ## metros de subida por segundo
func entrar_na_escada(torre: Node3D, alto: float) -> void: _torre = torre; _alto = alto; modo = ESCADA; _y = INF
func _na_escada(z: float) -> Vector3:
	var u := clampf(z / 22.4, 0.0, 1.0); var a := deg_to_rad(-42.0 + u * 1832.0); var r := 3.85 - 1.25 * pow(u, 0.85) - 0.62; return _torre.to_global(Vector3(r * cos(a), z, -r * sin(a)))

func surgir(p: Vector3, m: int) -> void:
	piso = null; _colada = 0.0; global_position = Vector3(p.x, _chao(p), p.z); _y = INF; vel = Vector3.ZERO; modo = m; _feito = false; visible = true; var d := jg.global_position - global_position; _giro = atan2(d.x, d.z)

# ------------------------------------------------------------------ o que ela quer
func _physics_process(dt: float) -> void:
	if modo == ESCADA and visible: _sobe(dt); return
	if not visible and is_instance_valid(_patas): (_patas as AudioStreamPlayer3D).volume_db = -80.0 # sumiu: não corre mais
	if not visible: Ilha.perigo = move_toward(Ilha.perigo, 0.0, dt * 0.5); return
	_t += dt; luz_nela = lerpf(luz_nela, _luz(), 1.0 - exp(-dt * 7.0)); var alvo := jg.global_position; var quer := Vector3.ZERO; var v := 0.0; var D := dist()
	_brava = move_toward(_brava, maxf(furia, luz_nela if modo in [CACA, RONDA] else 0.0), dt * 3.4)
	match modo:
		CACA:
			quer = alvo - global_position; v = lerpf(3.5, 5.7, smoothstep(6.0, 17.0, D)) * ritmo # perto, o jogador correndo ganha; longe, ela nunca fica para trás
			v = lerpf(v, 0.85, luz_nela); if D < 6.5 and jg.velocity.length() > 1.2: v = minf(v, Vector2(jg.velocity.x, jg.velocity.z).length()* folga * (1.0 + 0.35 * smoothstep(aperta * 0.6, aperta, _colada) if aperta > 0.0 else 1.0)) # quem não para de andar sente o bafo; se nunca corre, uma hora ela alcança
			var andado := Vector2(jg.velocity.x, jg.velocity.z).length(); _colada = clampf(_colada + (dt if D < 7.5 and andado < 3.0 and luz_nela < 0.4 else -dt * 2.0), 0.0, 60.0)
			if clima.dentro > 0.7: v = minf(v, 1.0) # hesita na soleira
			var puxando: bool = clima.dentro > 0.5 and is_instance_valid(jg.alvo) and jg._seg > 0.05 # com a mão no gerador, ela para na porta; se ele largar, ela entra
			if puxando: v = 0.0 if D < 2.8 else minf(v, 0.8)
			ereto_alvo = 0.42 * _brava * smoothstep(8.0, 4.0, D)
			if D < 1.45 and not puxando and not (larga_com_luz and Ilha.energia) and absf(alvo.y - global_position.y) < 2.0 and not _feito: _feito = true; pegou.emit()
		RONDA: # dá a volta por fora da luz, sempre à vista de quem procurar
			var r := global_position - alvo; r.y = 0.0; var fr := -jg.global_basis.z; var a := atan2(r.x, r.z); a += clampf(wrapf(atan2(fr.x, fr.z) + _lado * 0.66 - a, -PI, PI), -0.42, 0.42) # no canto da vista, um pouco à frente
			var R := raio_ronda + 3.0 * sin(_t * 0.31); if luz_nela > 0.3: R += 7.0
			var escuro := claro(alvo) > 11.0 and clima.dentro < 0.4; _ousa = clampf(_ousa + (dt / 7.0 if escuro else -dt / 3.0), 0.0, 1.0)
			R = lerpf(R, 0.0, smoothstep(0.55, 1.0, _ousa)); quer = alvo + Vector3(sin(a), 0, cos(a)) * R - global_position; v = lerpf(3.1, 3.6, _ousa) if quer.length() > 1.0 else 0.0
			if quer.length() > 9.0: v = 5.0
			_fita = clampf(_fita + (dt if -jg.camera.global_basis.z.dot((global_position + Vector3(0, 1, 0) - jg.camera.global_position).normalized()) > 0.965 else -dt * 0.6), 0.0, 2.4); apagada = _fita > 1.1 # encarada, apaga a isca e some no escuro
			if randf() < dt / 16.0: _lado = -_lado
			for q in mundo.postes:
				if q.ligado > 0.5: var o: Vector3 = (q.halo as Node3D).global_position; var e := global_position - o; e.y = 0.0; if e.length() < 7.5: quer += e.normalized() * (7.5 - e.length()) * 4.0
			if luz_nela > 0.4 and _ousa > 0.5: v = 0.85
			if D < 1.45 and _ousa > 0.6 and not _feito: _feito = true; pegou.emit()
		RECUA: quer = destino - global_position; v = 6.2; if Vector2(quer.x, quer.z).length() < 2.0 or D > 60.0: visible = false; modo = PARADA
		GUIADA, SAI_DO_MAR: quer = destino - global_position; v = rapidez if Vector2(quer.x, quer.z).length() > 0.35 else 0.0
	if modo == RONDA or modo == CACA: _reaparece(dt, D)
	quer.y = 0.0; var dir := _contorna(quer.normalized(), dt) if v > 0.0 and modo != SAI_DO_MAR and modo != GUIADA else quer.normalized()
	vel = vel.lerp(dir * v, 1.0 - exp(-dt * (3.2 if luz_nela < 0.5 else 7.0))); global_position.x += vel.x * dt; global_position.z += vel.z * dt; var vl := vel.length()
	var para := vel if vl > 0.4 else (alvo - global_position) if olhar_para == null else ((olhar_para as Vector3) - global_position); if Vector2(para.x, para.z).length() > 0.1: _giro = lerp_angle(_giro, atan2(para.x, para.z), 1.0 - exp(-dt * (4.5 if vl > 0.4 else 1.4)))
	rotation.y = _giro; var h := _chao(global_position, modo == GUIADA); if _y == INF: _y = h; _plantar()
	_y = lerpf(_y, h, 1.0 - exp(-dt * 11.0)); global_position.y = _y - afunda; ereto = lerpf(ereto, ereto_alvo, 1.0 - exp(-dt * 2.8))
	Ilha.perigo = move_toward(Ilha.perigo, presenca * smoothstep(27.0, 3.5, D), dt * 1.3)
	if is_instance_valid(_patas): (_patas as AudioStreamPlayer3D).volume_db = linear_to_db(clampf(vl / 4.0, 0.0001, 1.0)) + 1.0; (_patas as AudioStreamPlayer3D).pitch_scale = clampf(0.62 + vl * 0.10, 0.6, 1.25)
	_voz -= dt * (1.0 + D * -0.02 + _brava); if _voz < 0.0 and D < 34.0: _voz = randf_range(5.0, 10.0); _rosna(0.0, 7.0)
	_andar(dt, vl)

## Ficou presa atrás de uma pedra, longe da vista: volta por outro lado, sempre fora do quadro.
var _presa := 0.0
func _reaparece(dt: float, D: float) -> void:
	_presa = _presa + dt if D > (raio_ronda + 8.0 if modo == RONDA else 13.0) and vel.length() < 2.6 else maxf(_presa - dt, 0.0)
	if _presa < 1.6: return
	var c := jg.camera; var f := -c.global_basis.z; var d := (global_position - c.global_position).normalized()
	if f.dot(d) > 0.55 and D < 34.0: return
	for k in 12:
		var a := atan2(f.x, f.z) + _lado * (1.15 + 0.16 * k); var R := raio_ronda + 1.0 if modo == RONDA else 13.0; var p := jg.global_position + Vector3(sin(a), 0, cos(a)) * R; var h := _chao(p)
		if absf(h - jg.global_position.y) > 3.5 or h < 0.0 or claro(p) < 6.0: _lado = -_lado; continue
		var q := PhysicsShapeQueryParameters3D.new(); var e := SphereShape3D.new(); e.radius = 0.6; q.shape = e; q.transform.origin = Vector3(p.x, h + 1.0, p.z); q.collision_mask = 1; if _ter.is_valid(): q.exclude = [_ter]
		if not get_world_3d().direct_space_state.intersect_shape(q, 1).is_empty(): _lado = -_lado; continue
		_presa = 0.0; global_position = Vector3(p.x, h, p.z); _y = INF; vel = Vector3.ZERO; return

## Um rosnado por vez, e nenhum quando ela está mansa.
var _gar: Node
func _rosna(db: float, uni: float) -> void:
	if not mansa and not is_instance_valid(_gar): _gar = Voz.som("garganta", self, db, uni, randf_range(0.8, 1.08))

func _sobe(dt: float) -> void:
	_t += dt; var dele := jg.global_position.y - _torre.global_position.y; var falta := dele - _alto; _alto += dt * subida if subida >= 0.0 else dt * (clampf(falta - 3.6, 0.15, 2.4) if falta > 3.2 else 0.26) * degraus; _alto = minf(_alto, 22.3)
	var p := _na_escada(maxf(_alto, 0.0)); var q := _na_escada(maxf(_alto, 0.0) + 0.25); vel = (p - global_position) / maxf(dt, 0.001) if _y != INF else Vector3.ZERO; vel.y = 0.0; vel = vel.limit_length(5.0); global_position = p; if _y == INF: _y = p.y; _plantar()
	_y = p.y; var f := q - p; _giro = lerp_angle(_giro, atan2(f.x, f.z), 1.0 - exp(-dt * 8.0)); rotation.y = _giro; ereto = lerpf(ereto, 0.12, 1.0 - exp(-dt * 3.0)); Ilha.perigo = move_toward(Ilha.perigo, presenca * smoothstep(8.0, 1.5, falta), dt)
	if is_instance_valid(_patas): (_patas as AudioStreamPlayer3D).volume_db = move_toward((_patas as AudioStreamPlayer3D).volume_db, linear_to_db(clampf(vel.length() / 2.2, 0.0001, 1.0)) + 2.0, dt * 60.0)
	_voz -= dt * 1.6; if _voz < 0.0: _voz = randf_range(4.0, 8.0); _rosna(1.0, 8.0)
	if falta < 0.9 and not _feito and not mansa: _feito = true; pegou.emit()
	_andar(dt, vel.length())

## Se há parede, pedra ou árvore na frente, tenta as saídas mais próximas.
func _contorna(d: Vector3, dt: float) -> Vector3:
	var e := get_world_3d().direct_space_state; var o := global_position + Vector3(0, 0.75, 0); _desvio = move_toward(_desvio, 0.0, dt * 1.2)
	for a: float in [_desvio, _desvio * 0.5, 0.35, -0.35, 0.75, -0.75, 1.2, -1.2, 1.7, -1.7, 2.3, -2.3]:
		var x := d.rotated(Vector3.UP, a); var q := PhysicsRayQueryParameters3D.create(o, o + x * 1.9 + Vector3(0, maxf(_chao(global_position + x * 1.9) - _y, -0.6), 0), 1); if _ter.is_valid(): q.exclude = [_ter]
		if e.intersect_ray(q).is_empty(): _desvio = a; return x
	return d

# ------------------------------------------------------------------ como ela anda
const CASA := [Vector3(0.34, 0, 0.92), Vector3(-0.27, 0, -0.10), Vector3(-0.34, 0, 0.92), Vector3(0.27, 0, -0.10)]
func _casa_de(i: int) -> Vector3:
	var c: Vector3 = CASA[i]; if i % 2 == 0: c = c.lerp(Vector3(c.x, 0, 0.42), ereto)
	return global_position + global_basis * c
func _plantar() -> void:
	for i in 4: var p := _casa_de(i); p.y = _chao(p, true); _pos_pata[i] = p; _no_ar[i] = false

func _andar(dt: float, v: float) -> void:
	var corre := smoothstep(2.0, 4.6, v); var passada := lerpf(0.75, 2.05, corre); _fase += v * dt / passada; var ar := lerpf(0.30, 0.52, corre); var alto := lerpf(0.10, 0.26, corre); var fases := [0.0, 0.0, 0.5, 0.5] if corre > 0.3 else [0.0, 0.75, 0.5, 0.25]
	for i in 4:
		if i % 2 == 0 and ereto > 0.75: continue
		var casa := _casa_de(i); var u := fposmod(_fase + fases[i], 1.0)
		if v < 0.12: # parada: só ajeita a pata que ficou longe do lugar
			if not _no_ar[i] and _pos_pata[i].distance_to(casa) > 0.42: _no_ar[i] = true; _de[i] = _pos_pata[i]; _pos_pata[i].y += 0.001; casa.y = _chao(casa, true); _de[i] = casa
			if _no_ar[i]: _pos_pata[i] = _pos_pata[i].move_toward(_de[i], dt * 1.6); if _pos_pata[i].distance_to(_de[i]) < 0.03: _no_ar[i] = false
			continue
		if u < ar:
			if not _no_ar[i]: _no_ar[i] = true; _de[i] = _pos_pata[i]
			var k := u / ar; var fim := casa + vel * (passada * (1.0 - ar) * 0.5 / maxf(v, 0.2)) + vel * ((1.0 - k) * ar * passada / maxf(v, 0.2)) * 0.0; fim.y = _chao(fim, k > 0.6); var s := smoothstep(0.0, 1.0, k); _pos_pata[i] = _de[i].lerp(fim, s) + Vector3(0, sin(k * PI) * alto, 0)
		else:
			if _no_ar[i]: _no_ar[i] = false; _pos_pata[i].y = _chao(_pos_pata[i], true)
			if _pos_pata[i].distance_to(casa) > 1.5: _pos_pata[i] = casa; _pos_pata[i].y = _chao(casa, true)
	_posar(dt, v, corre)

func _posar(dt: float, v: float, corre: float) -> void:
	var c := corpo; var e := ereto; var w := _fase * TAU; var resp := sin(_t * 1.7); var frente := global_basis.z; var hf := _chao(global_position + frente * 0.9); var ladeira := clampf(atan2(hf - _y, 0.9), -0.7, 0.7)
	var H := lerpf(lerpf(0.56, 0.68, corre), 0.90, e) + sin(w * 2.0) * 0.035 * (0.3 + corre) * minf(v, 1.0); c.raiz = Vector3(sin(w) * 0.03, H - c.rest("quadril").y, lerpf(-0.12, 0.0, e))
	_calma = move_toward(_calma, 1.0 if mansa else 0.0, dt * 0.6)
	c.gira("quadril", Vector3(lerpf(66.0 - rad_to_deg(ladeira), 20.0, e) - 14.0 * smoothstep(0.0, 1.0, _calma) + sin(w * 2.0 + 0.6) * 5.0 * corre, sin(w) * 5.0, sin(w) * 4.0)); c.gira("coluna", Vector3(lerpf(12.0, 26.0, e) + resp * 1.4 - 8.0 * _brava, -sin(w) * 6.0, 0)); c.gira("peito", Vector3(lerpf(4.0, 22.0, e) + resp * 1.8, -sin(w) * 5.0, 0)); c.aplicar()
	var inv := global_transform.affine_inverse()
	for i in 4:
		var o: Array = PATAS[i]; var s := 1.0 if (o[0] as String).ends_with("E") else -1.0; var p := inv * _pos_pata[i]
		if i % 2 == 0:
			var ombro: Vector3 = inv * c.onde(o[0]); var pend := Vector3(ombro.x + s * 0.16, ombro.y - 0.86 + sin(_t * 0.9 + i) * 0.02, ombro.z + 0.20 + sin(_t * 0.7 + i * 2.0) * 0.03); p = (p + Vector3(0, 0.085, -0.03)).lerp(pend, smoothstep(0.35, 0.85, e)); c.alcanca(o[0], o[1], o[2], p, Vector3(s * lerpf(0.95, 0.6, e), lerpf(0.55, 0.1, e), lerpf(-0.5, -1.0, e)))
		else: c.alcanca(o[0], o[1], o[2], p + Vector3(0, 0.115, 0.02), Vector3(s * lerpf(0.75, 0.25, e), lerpf(0.55, 0.1, e), 1.0))
	c.aplicar()
	if mao_em != null: _mp = move_toward(_mp, 1.0, 0.012); var me: Vector3 = inv * (mao_em as Vector3); c.alcanca("braco.E", "antebraco.E", "mao.E", (inv * c.onde("mao.E")).lerp(me, smoothstep(0.0, 1.0, _mp)) + Vector3(0, 0.26 * sin(PI * smoothstep(0.0, 1.0, _mp)), 0), Vector3(0.55, 1.0, -0.25)); c.aplicar() # cotovelo alto: a mão desce por cima
	for i in 4:
		var l := (PATAS[i][2] as String).right(1); var s := 1.0 if l == "E" else -1.0; var solta := 0.55 if _no_ar[i] else 0.0
		if i % 2 == 0: c.mao_para(l, Vector3(s * 0.28, lerpf(-0.10 - solta, -1.0, smoothstep(0.35, 0.85, e)), lerpf(1.0, 0.15, e)), Vector3(0, -1, 0.1).lerp(Vector3(-s, 0, -0.3), smoothstep(0.35, 0.85, e))); c.dedos(l, lerpf(0.10, 0.34, maxf(solta, e)), 0.05)
		else: c.firma("pe." + l, Quaternion.from_euler(Vector3(-ladeira * (1.0 - e) + solta * 0.8, s * 0.22, 0)))
	if mao_em != null: var de: Vector3 = (inv * (mao_em as Vector3) - inv * c.onde("antebraco.E")).normalized(); de.y *= 0.35; c.mao_para("E", de.normalized(), Vector3(0.1, -1, 0)); c.dedos("E", 0.46 * _mp, 0.34)
	var tomba := sin(_t * 0.43) * 0.14 + _brava * 0.25 * sin(_t * 11.0) * 0.3; c.olha(olhar_para if olhar_para != null else jg.camera.global_position, 1.0, 75.0)
	c.q["pescoco"] = Quaternion.from_euler(Vector3(deg_to_rad(lerpf(-34.0, -26.0, e)), 0, tomba * 0.5)) * (c.q["pescoco"] as Quaternion); c.q["cabeca"] = Quaternion.from_euler(Vector3(deg_to_rad(lerpf(-26.0, -16.0, e)), 0, tomba)) * (c.q["cabeca"] as Quaternion)
	c.gira("haste1", Vector3(lerpf(22.0, 0.0, e) + sin(_t * 1.3) * 5.0 + sin(w * 2.0) * 6.0 * corre, sin(_t * 0.9) * 7.0, 0)); c.gira("haste2", Vector3(sin(_t * 1.3 - 0.8) * 8.0, sin(_t * 0.9 - 0.7) * 9.0, 0)); c.gira("isca", Vector3(sin(_t * 1.9) * 12.0 - 30.0, 0, sin(_t * 1.5) * 10.0))
	c.forma("fala", clampf(0.18 + 0.12 * resp + _brava * 0.85 + corre * 0.35, 0.0, 1.0)); c.aplicar()
	_br = move_toward(_br, 0.0 if apagada and modo in [RONDA, PARADA, GUIADA, ESCADA] else 1.0, dt * 2.2); var br := _br * (0.78 + 0.22 * sin(_t * 2.3) * sin(_t * 3.7)); var fora := smoothstep(-0.15, 0.45, isca.global_position.y - Ilha.altura_mar(isca.global_position.x, isca.global_position.z)) if Ilha.altura(global_position.x, global_position.z) < 0.5 else 1.0; isca.light_energy = 1.5 * br * lerpf(0.12, 1.0, fora); # debaixo d'água só um resto de luz atravessa
	var g := c.parte("_isca_vidro"); if g: g.set_instance_shader_parameter("ligado", br)
