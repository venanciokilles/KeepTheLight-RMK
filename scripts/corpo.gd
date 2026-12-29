class_name Corpo
extends Node3D
## Um boneco com esqueleto, mexido por conta e não por animação pronta. Cada osso guarda um giro nos eixos do modelo
## (frente +Z, esquerda de quem veste +X), em relação ao osso de que ele sai.

var esq: Skeleton3D
var malhas: Array[MeshInstance3D] = []
var q := {} ## osso -> giro pedido
var raiz := Vector3.ZERO ## deslocamento do quadril
var _i := {}
var _pai := {}
var _rest := {} ## transform de descanso no modelo
var _D := {} ## giro acumulado no modelo
var _pos := {} ## onde a cabeça de cada osso está agora, no modelo
var _formas := {}
var _pisca := 2.0
var piscar := true

func montar(modelo: String) -> void:
	var m: Node3D = load("res://modelos/%s.glb" % modelo).instantiate(); add_child(m); esq = m.find_child("Skeleton3D", true, false)
	for g: MeshInstance3D in m.find_children("*", "MeshInstance3D", true, false):
		malhas.append(g); g.extra_cull_margin = 1.5
		for k in g.mesh.get_blend_shape_count(): _formas.get_or_add(String(g.mesh.get_blend_shape_name(k)), []).append([g, k])
	for b in esq.get_bone_count(): var n := esq.get_bone_name(b).replace("_", "."); _i[n] = b; q[n] = Quaternion.IDENTITY; _rest[n] = esq.get_bone_global_rest(b); _pai[n] = "" if esq.get_bone_parent(b) < 0 else esq.get_bone_name(esq.get_bone_parent(b)).replace("_", ".")
	aplicar()

func parte(sufixo: String) -> MeshInstance3D:
	for g in malhas: if String(g.name).ends_with(sufixo): return g
	return null

func forma(nome: String, v: float) -> void:
	for f: Array in _formas.get(nome, []): (f[0] as MeshInstance3D).set_blend_shape_value(f[1], v)

func gira(osso: String, graus: Vector3) -> void: q[osso] = Quaternion.from_euler(graus * (PI / 180.0))
func rest(osso: String) -> Vector3: return (_rest[osso] as Transform3D).origin

## Põe todos os ossos no lugar. A ordem do esqueleto já vem de pai para filho.
func aplicar() -> void:
	for b in esq.get_bone_count():
		var n: String = esq.get_bone_name(b).replace("_", "."); var p: String = _pai[n]; var R: Transform3D = _rest[n]; var dp: Quaternion = _D.get(p, Quaternion.IDENTITY); var g: Quaternion = q[n]; _D[n] = dp * g
		var br := R.basis.get_rotation_quaternion(); var pr := (_rest[p] as Transform3D).basis.get_rotation_quaternion() if p != "" else Quaternion.IDENTITY; esq.set_bone_pose_rotation(b, pr.inverse() * g * br)
		if p == "": _pos[n] = R.origin + raiz; esq.set_bone_pose_position(b, R.origin + raiz)
		else: _pos[n] = (_pos[p] as Vector3) + dp * (R.origin - rest(p))

## Onde está o osso agora, no mundo.
func onde(osso: String) -> Vector3: return to_global(_pos[osso])
func ponto(osso: String, desl: Vector3) -> Vector3: return to_global((_pos[osso] as Vector3) + (_D[osso] as Quaternion) * desl)

## Dois ossos em cadeia até o alvo (no modelo); `polo` diz para que lado o cotovelo ou o joelho aponta. Usa a pose do último aplicar().
func alcanca(a: String, b: String, c: String, alvo: Vector3, polo: Vector3, peso := 1.0) -> void:
	var p: String = _pai[a]; var dp: Quaternion = _D.get(p, Quaternion.IDENTITY); var o: Vector3 = (_pos[p] as Vector3) + dp * (rest(a) - rest(p)) if p != "" else _pos[a]
	var l1 := rest(a).distance_to(rest(b)); var l2 := rest(b).distance_to(rest(c)); var d := alvo - o; var L := clampf(d.length(), absf(l1 - l2) + 0.01, (l1 + l2) * 0.998); d = d.normalized()
	var x := (l1 * l1 + L * L - l2 * l2) / (2.0 * L); var h := sqrt(maxf(l1 * l1 - x * x, 0.0)); var pl := (polo - d * polo.dot(d)).normalized(); var joe := o + d * x + pl * h; var fim := o + d * L
	var d1 := _para((rest(b) - rest(a)).normalized(), (joe - o).normalized()); var d2 := _para((rest(c) - rest(b)).normalized(), (fim - joe).normalized())
	q[a] = (q[a] as Quaternion).slerp(dp.inverse() * d1, peso); q[b] = (q[b] as Quaternion).slerp(d1.inverse() * d2, peso)

func _para(de: Vector3, ate: Vector3) -> Quaternion: return Quaternion(de, ate) if de.dot(ate) > -0.9999 else Quaternion(Vector3.RIGHT, PI)

## Faz o osso ficar com este giro no modelo, seja qual for a pose do pai.
func firma(osso: String, giro: Quaternion, peso := 1.0) -> void: var dp: Quaternion = _D.get(_pai[osso], Quaternion.IDENTITY); q[osso] = (q[osso] as Quaternion).slerp(dp.inverse() * giro, peso)

## Vira a mão inteira: `dedos_para` é para onde os dedos apontam e `palma` para onde a palma olha, nos eixos do modelo.
func mao_para(lado: String, dedos_para: Vector3, palma: Vector3, peso := 1.0) -> void:
	var s := 1.0 if lado == "E" else -1.0; var d0 := (rest("dedo2A." + lado) - rest("mao." + lado)).normalized(); var f0 := (Vector3(0, 0, 1) - d0 * d0.z).normalized(); var d1 := dedos_para.normalized(); var c1 := (palma - d1 * palma.dot(d1)).normalized(); var f1 := (c1.cross(d1) * s).normalized()
	var b0 := Basis(d0, f0, d0.cross(f0)); var b1 := Basis(d1, f1, d1.cross(f1)); firma("mao." + lado, (b1 * b0.transposed()).get_rotation_quaternion(), peso)

## Dedos: 0 abertos, 1 fechados. `lado` "E" ou "D".
func dedos(lado: String, f: float, pol := -1.0) -> void:
	var s := 1.0 if lado == "E" else -1.0; var d := (rest("dedo2A." + lado) - rest("mao." + lado)).normalized(); var eixo := (Vector3(0, 0, 1) - d * d.z).normalized() * -s
	for i in 4: # cada dedo fecha um pouco depois do vizinho, como numa mão de verdade
		var g := clampf(f * (1.0 + 0.06 * float(i)) - 0.04 * float(i) * (1.0 - f), 0.0, 1.05); var n := "dedo%d" % (i + 1); q[n + "A." + lado] = Quaternion(eixo, g * 1.25); q[n + "B." + lado] = Quaternion(eixo, g * 1.45); q[n + "C." + lado] = Quaternion(eixo, g * 0.85)
	var p := f if pol < 0.0 else pol; q["polegar." + lado] = Quaternion(eixo, p * 0.45) * Quaternion(d, -s * p * 0.55); q["polegarB." + lado] = Quaternion(eixo, p * 0.55)

## Olha para um ponto do mundo com o pescoço e a cabeça, até onde o pescoço deixa.
func olha(alvo: Vector3, peso := 1.0, lim := 62.0) -> void:
	var c: Vector3 = _pos["cabeca"]; var dp: Quaternion = _D["peito"]; var d := dp.inverse() * (to_local(alvo) - c); var y := clampf(atan2(d.x, d.z), -deg_to_rad(lim), deg_to_rad(lim)); var x := clampf(-atan2(d.y, Vector2(d.x, d.z).length()), -0.6, 0.75); y *= smoothstep(0.15, 0.6, Vector2(d.x, d.z).length() / maxf(d.length(), 0.001)) # curvada, com o alvo na linha da coluna, o giro para o lado não quer dizer nada: torcia o pescoço
	q["pescoco"] = Quaternion.from_euler(Vector3(x * 0.4, y * 0.4, 0) * peso); q["cabeca"] = Quaternion.from_euler(Vector3(x * 0.6, y * 0.6, 0) * peso)

var _boca := 0.0
## Boca acompanha a fala; os olhos piscam sozinhos.
func rosto(dt: float, falando: bool) -> void:
	var t := Ilha.tempo; _boca = lerpf(_boca, (0.12 + 0.46 * absf(sin(t * 9.3) * sin(t * 5.7 + 1.0))) if falando else 0.0, 1.0 - exp(-dt * 16.0)); forma("fala", _boca)
	_pisca -= dt; if _pisca < -0.16: _pisca = randf_range(1.8, 5.5)
	forma("pisca", (1.0 - absf(_pisca + 0.08) / 0.08 if _pisca < 0.0 else 0.0) if piscar else 0.0)
