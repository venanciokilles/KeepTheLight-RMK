class_name CasacoDado
extends MeshInstance3D
## O casaco do Ellis nos ombros da June: pano simulado, grande demais para ela, com as mangas vazias penduradas.
## A conta anda em outra linha, um passo atrás; a placa de vídeo alisa os pontos e faz as dobras miúdas (pano_vivo.gdshader).

const NU := 25 ## colunas: da beirada direita dela, por trás, até a esquerda
const NV := 13 ## linhas: 0 a beira da gola, 1 o pescoço, 3 a ponta do ombro, 12 a barra
const MEIO := 12 ## a coluna da nuca; as 6 e 18 são os ombros
const ALT := 1.04
## Largura do pano em cada linha: estreito no pescoço, abre no ombro e sobra na barra. É esse corte que faz o casaco cair em vez de virar tubo.
const CORTE: Array[float] = [0.94, 0.68, 0.98, 1.20, 1.32, 1.41, 1.49, 1.56, 1.62, 1.68, 1.73, 1.78, 1.82]
const VOLTAS := 4
static var _molde: ArrayMesh
static var _molde_m: ArrayMesh

var veste := 1.0 ## 0 nas mãos dele, 1 nos ombros dela
var fecha := 1.0 ## 1 fechado no peito
var cai := false ## escorregou para o chão
var chao := -INF
var maos: Array[Vector3] = [Vector3.INF, Vector3.INF] ## por onde ele segura: esquerda e direita, no mundo
var braco_fora := 0.0 ## a mão direita dela saiu para dar a mão
var quem: Jogador ## encosta nele quando os dois andam juntos
var sentada := false
var _p := PackedVector3Array()
var _q := PackedVector3Array()
var _w := PackedFloat32Array()
var _ca := PackedInt32Array()
var _cb := PackedInt32Array()
var _cl := PackedFloat32Array()
var _ck := PackedFloat32Array()
var _pi := PackedInt32Array()
var _pt := PackedVector3Array()
var _pf := PackedFloat32Array()
var _ka := PackedVector3Array()
var _kb := PackedVector3Array()
var _kr := PackedVector2Array()
var _T := Transform3D()
var _dt := 1.0 / 60.0
var _vj := Vector3.ZERO
var _vento := Vector3.ZERO
var _saida := PackedFloat32Array()
var _tarefa := -1
var _tex: ImageTexture
var _botoes: Array[MeshInstance3D] = []
var _vazias: Array[MeshInstance3D] = []
var _t := 0.0

func _ready() -> void:
	top_level = true; mesh = _fazer_molde(); custom_aabb = AABB(Vector3(-1.6, -1.6, -1.6), Vector3(3.2, 3.6, 3.2)); layers = 1 | Jogador.CAMADA_MAO
	var m := ShaderMaterial.new(); m.shader = load("res://shaders/pano_vivo.gdshader"); m.set_shader_parameter("cor_tex", load("res://texturas/la_lisa.png")); m.set_shader_parameter("normal_tex", load("res://texturas/la_normal.png")); m.set_shader_parameter("mascara", load("res://texturas/mascara.png"))
	_saida.resize(NU * NV * 4); _tex = ImageTexture.create_from_image(Image.create_from_data(NU, NV, false, Image.FORMAT_RGBAF, _saida.to_byte_array())); m.set_shader_parameter("pontos", _tex); m.set_shader_parameter("alto", ALT); m.set_shader_parameter("corte", PackedFloat32Array(CORTE)); material_override = m
	_w.resize(NU * NV); _w.fill(1.0); var dv := ALT / (NV - 1)
	for j in NV:
		var du := CORTE[j] / (NU - 1); var dq := CORTE[mini(j + 1, NV - 1)] / (NU - 1); var di := sqrt(pow((du + dq) * 0.5, 2.0) + dv * dv)
		for i in NU:
			if i + 1 < NU: _liga(i, j, i + 1, j, du, 1.0)
			if j + 1 < NV: _liga(i, j, i, j + 1, dv, 1.0)
			if i + 1 < NU and j + 1 < NV: _liga(i, j, i + 1, j + 1, di, 0.25); _liga(i + 1, j, i, j + 1, di, 0.25)
			if i + 2 < NU: _liga(i, j, i + 2, j, du * 2.0, 0.030) # lã grossa: dobra larga, não amassa como papel
			if j + 2 < NV: _liga(i, j, i, j + 2, dv * 2.0, 0.10)
	var disco := CylinderMesh.new(); disco.top_radius = 0.0105; disco.bottom_radius = 0.0125; disco.height = 0.0045; disco.radial_segments = 16; disco.rings = 1
	for k in 3: _botoes.append(_peca(disco, "borracha_preta"))
	for k in 2: _vazias.append(_peca(_fazer_manga(), "mao_casaco"))
	var lisa: ShaderMaterial = _vazias[0].material_override.duplicate(); lisa.set_shader_parameter("cor_tex", load("res://texturas/la_lisa.png")); for v in _vazias: v.material_override = lisa

func _peca(m: Mesh, mat: String) -> MeshInstance3D: var b := MeshInstance3D.new(); b.mesh = m; b.material_override = load("res://materiais/%s.tres" % mat); b.layers = layers; add_child(b); return b
func _liga(a: int, b: int, c: int, d: int, l: float, k: float) -> void: _ca.append(b * NU + a); _cb.append(d * NU + c); _cl.append(l); _ck.append(k)
func _exit_tree() -> void: _espera()
func _espera() -> void: if _tarefa >= 0: WorkerThreadPool.wait_for_task_completion(_tarefa); _tarefa = -1

## Aparece já vestido e assentado.
func pronto(c: Corpo) -> void:
	_espera(); for v in _vazias: v.visible = not sentada # sentada, o braço dele passa por cima delas
	_p.clear(); veste = 1.0; fecha = 1.0; cai = false; for i in 45: mover(c, 1.0 / 60.0)
	_espera()

func mover(c: Corpo, dt: float) -> void:
	_espera(); _t += dt; var T := Transform3D(Basis(Vector3.UP, c.global_rotation.y), c.global_position); var antes := _T
	if not _p.is_empty():
		if T.origin.distance_to(_T.origin) > 1.0: var M := T * _T.affine_inverse(); for i in _p.size(): _p[i] = M * _p[i]; _q[i] = M * _q[i]
		else: _mostrar()
		if T.origin.distance_to(_T.origin) > 1.0: antes = T
	else: antes = T
	visible = true; global_transform = T; (material_override as ShaderMaterial).set_shader_parameter("caido", 1.0 if cai else 0.0)
	_pi.clear(); _pt.clear(); _pf.clear(); _w.fill(1.0); var dv := ALT / (NV - 1); var up := Vector3.UP; var fr := T.basis.z; var esq := T.basis.x; var pes := c.onde("pescoco"); var ome := c.onde("braco.E"); var omd := c.onde("braco.D"); var gola := pes + up * 0.045
	var no: Array[Vector3] = []; no.resize(NU)
	for i in NU: # o decote: alto na nuca, assenta no pescoço e desce para a frente
		var an := (i - MEIO) / float(MEIO) * PI * 1.04; var fre := 0.5 - 0.5 * cos(an); no[i] = pes - fr * cos(an) * lerpf(0.098, 0.118, fre) + esq * sin(an) * 0.104 + up * lerpf(0.052, -0.030, fre)
	var k := smoothstep(0.0, 1.0, veste)
	if not cai:
		if k < 1.0:
			var me := (maos[0] + maos[1]) * 0.5; var ao := (maos[0] - maos[1]).normalized(); var segura := 0.97 * smoothstep(1.0, 0.72, k)
			for i in range(4, 21):
				var na_mao := me + ao * (float(i - MEIO) / (NU - 1) * CORTE[1]) + up * 0.035; no[i] = na_mao.lerp(no[i], k) + up * 0.05 * sin(PI * k); _alfinete(NU + i, no[i], 0.9)
			for x: Array in [[6, 1], [18, 0]]: _alfinete(3 * NU + x[0], maos[x[1]], segura); _alfinete(2 * NU + x[0], maos[x[1]] + up * 0.03, segura * 0.5)
			for l in 2: # as duas frentes caem para a frente, longe das costas do pano
				for j: int in [2, 4, 7, 10]: for q in 5: _alfinete(j * NU + (q if l == 0 else NU - 1 - q), me + ao * ((-1.0 if l == 0 else 1.0) * (0.27 - 0.020 * (4 - q))) + fr * (0.05 + 0.035 * (4 - q)) - up * dv * (j - 1) * 0.95, 0.30 * smoothstep(0.55, 0.15, k))
		else: for i in range(4, 21): _alfinete(NU + i, no[i], 0.95 if absi(i - MEIO) < 7 else 0.6)
		var punho := c.ponto("peito", Vector3(0.012, 0.086, 0.148))
		for l in 2: # a frente: ela junta as beiradas na mão; dali para baixo o pano cai solto e abre
			var fo := fecha * (1.0 - braco_fora if l == 0 else 1.0); if fo <= 0.0: continue
			var s := -1.0 if l == 0 else 1.0; var ff := smoothstep(0.0, 1.0, fo); var forca := smoothstep(0.0, 0.3, fo); var a := 0 if l == 0 else NU - 1; var d := 1 if l == 0 else -1; var lado := (omd if l == 0 else ome) + esq * s * 0.13 + fr * 0.13
			var ca := punho - esq * s * 0.022 + fr * (0.012 if l == 1 else 0.0) # uma beirada passa por cima da outra
			_alfinete(2 * NU + a, lado.lerp(ca, ff), 0.92 * forca); _alfinete(2 * NU + a + d, lado.lerp(ca + esq * s * 0.034, ff), 0.80 * forca)
			_alfinete(3 * NU + a, lado.lerp(ca + fr * 0.016 - up * 0.070, ff) , 0.45 * forca); _alfinete(4 * NU + a, lado.lerp(ca + fr * 0.026 - up * 0.150 + esq * s * 0.012, ff), 0.16 * forca)
			for q in 3: _alfinete(NU + a + d * q, lado.lerp(no[a + d * q], ff), 0.75 * forca)
		if k >= 1.0: for l in 2: var s := -1.0 if l == 0 else 1.0; var om := omd if l == 0 else ome; _alfinete(3 * NU + (6 if l == 0 else 18), om + up * 0.064 + esq * s * 0.058, 0.55 if sentada else 0.30) # a costura do ombro não escorrega
	if _p.is_empty(): _nascer(no, k, pes, T)
	# a primeira linha é a beira da gola: tomba para fora e deita no ombro
	if not cai: for i in NU: var a := _p[NU + i]; var fora := (a - pes) * Vector3(1, 0, 1); _alfinete(i, a + fora.normalized() * 0.062 - up * 0.050, 0.6)
	_ka.clear(); _kb.clear(); _kr.clear()
	_corpo(c.onde("quadril") - up * (0.05 if sentada else 0.30), c.onde("peito"), 0.172, 0.140); _corpo(ome, omd, 0.092 if sentada else 0.076, 0.092 if sentada else 0.076); _corpo(pes - up * 0.05, pes + up * 0.02, 0.092, 0.072); var gr := lerpf(0.080, 0.058, smoothstep(0.5, 0.8, fecha * (1.0 - braco_fora))) # fechado, a manga da capa some por baixo: braço fino
	for l: String in ["E", "D"]: var ct := c.onde("antebraco." + l); _corpo(c.onde("braco." + l), ct, gr, gr); _corpo(ct, ct.lerp(c.onde("mao." + l), 0.80), gr, gr * 0.9)
	var ab := c.onde("cabeca"); if veste > 0.9: _corpo(ab + up * 0.045, ab + up * 0.12, 0.100, 0.112)
	for l: String in ["E", "D"]: var cx := c.onde("coxa." + l); var cn := c.onde("canela." + l); _corpo(cx, cn if sentada else cx.lerp(cn, 1.15), 0.095 if sentada else 0.140, 0.085 if sentada else 0.164)
	if quem: var J := Transform3D(Basis(up, quem.global_rotation.y), quem.global_position); _corpo(J * Vector3(-0.02, 0.35, 0.02), J * Vector3(-0.02, 1.15, 0.02), 0.150, 0.145)
	_vj = _vj.lerp((T.origin - antes.origin).limit_length(0.12) * Vector3(1, 0, 1), 0.35); var rj := 0.0 if quem and quem.coberto else 0.25 + Ilha.tempestade * 1.5; _vento = Vector3(0.8, 0.12, 0.5) * rj * (0.55 + 0.45 * sin(_t * 1.7) + 0.35 * sin(_t * 4.3 + 1.0)); _T = T; _dt = minf(dt, 0.02)
	_tarefa = WorkerThreadPool.add_task(_simular, true, "casaco")

## Pano recém-criado: já no corte, com as dobras começadas — nos ombros dela ou aberto nas mãos dele.
func _nascer(no: Array[Vector3], k: float, pes: Vector3, T: Transform3D) -> void:
	_p.resize(NU * NV); var dv := ALT / (NV - 1); var y := dv; var fr := T.basis.z; var esq := T.basis.x
	for j in NV:
		if j > 0: var dr := (CORTE[j] - CORTE[j - 1]) / TAU; y -= sqrt(maxf(dv * dv - dr * dr, 0.0)) * (0.55 if j in [2, 3] else 1.0)
		for i in NU:
			var x := (i - MEIO) / float(MEIO)
			if k < 0.5: var an := x * 1.1; var R := CORTE[j] / 2.2; var me := (maos[0] + maos[1]) * 0.5 + Vector3.UP * 0.035; _p[j * NU + i] = me + (maos[0] - maos[1]).normalized() * sin(an) * R + fr * (1.0 - cos(an)) * R * 0.6 + Vector3.UP * y; continue
			var an := x * PI * 1.02; var R := CORTE[j] / TAU * (1.0 + 0.16 * sin(an * 5.0 + 0.8) * smoothstep(3.0, 9.0, j)); _p[j * NU + i] = Vector3(no[i].x, no[i].y + y, no[i].z) if j == 1 else pes + Vector3.UP * (y + 0.02) + (esq * sin(an) * 1.12 - fr * cos(an) * 0.92) * R
	_q = _p.duplicate()

func _alfinete(i: int, p: Vector3, f: float) -> void: if f > 0.0: _pi.append(i); _pt.append(p); _pf.append(f)
func _corpo(a: Vector3, b: Vector3, ra: float, rb: float) -> void: _ka.append(a); _kb.append(b); _kr.append(Vector2(ra, rb))

func _simular() -> void:
	var p := _p; var q := _q; var w := _w; var g := Vector3(0, -9.0, 0) * _dt * _dt; var vj := _vj; var n := p.size(); var nc := _ca.size(); var piso := chao + 0.012
	for i in n: var v := (p[i] - q[i] - vj).limit_length(0.045) * 0.945; var solto := float(i / NU) / NV; q[i] = p[i]; p[i] += vj + v + g + _vento * _dt * _dt * solto * (1.0 + 0.6 * sin(_t * 5.0 + i * 0.7))
	for volta in VOLTAS:
		for c in nc: var a := _ca[c]; var b := _cb[c]; var d := p[b] - p[a]; var l := d.length(); var x := l - _cl[c]; d *= x / maxf(l, 0.0001) * _ck[c] * (0.5 if x > 0.0 else 0.16); p[a] += d; p[b] -= d
		for a in _pi.size(): p[_pi[a]] = p[_pi[a]].lerp(_pt[a], _pf[a])
		if volta % 2 == 0 and volta < VOLTAS - 1: continue
		for k in _ka.size():
			var a := _ka[k]; var e := _kb[k] - a; var ee := maxf(e.length_squared(), 0.0001); var r0 := _kr[k].x; var r1 := _kr[k].y; var rm := maxf(r0, r1) + 0.014; var ba := minf(a.y, _kb[k].y) - rm; var al := maxf(a.y, _kb[k].y) + rm
			for i in n:
				var x := p[i]
				if x.y < ba or x.y > al: continue
				var f := clampf((x - a).dot(e) / ee, 0.0, 1.0); var d := x - a - e * f; var r := lerpf(r0, r1, f) + 0.014; var l := d.length_squared()
				if l < r * r: p[i] = x + d * (r / maxf(sqrt(l), 0.001) - 1.0); q[i] = q[i].lerp(p[i] - vj, 0.30) # a lã agarra na capa
		for i in n: if p[i].y < piso: p[i].y = piso; q[i] = q[i].lerp(p[i], 0.7)
	_p = p; _q = q; var I := _T.affine_inverse()
	for i in n: var x := I * p[i]; _saida[i * 4] = x.x; _saida[i * 4 + 1] = x.y; _saida[i * 4 + 2] = x.z

func _mostrar() -> void:
	_tex.update(Image.create_from_data(NU, NV, false, Image.FORMAT_RGBAF, _saida.to_byte_array()))
	for k in _botoes.size():
		var j := 4 + k * 3; var b := _base(1, j); if b != Basis(): _botoes[k].transform = Transform3D(b, _loc(0, j).lerp(_loc(1, j), 0.7) + b.y * 0.0085)
	for k in 2: # a manga vazia segue a linha do ombro e pende por cima do pano
		var i := 6 if k == 0 else 18; var a := _loc(i, 2).lerp(_loc(i, 3), 0.55); var b := _base(i, 5); if b == Basis(): continue
		var d := (a - _loc(i, 8) - b.y * 0.016).normalized(); var n := (b.y - d * b.y.dot(d)).normalized(); var x := d.cross(n); _vazias[k].transform = Transform3D(Basis(x, d, n), a + n * 0.003)
func _base(i: int, j: int) -> Basis: var u := _loc(mini(i + 1, NU - 1), j) - _loc(maxi(i - 1, 0), j); var v := _loc(i, j + 1) - _loc(i, j - 1); var n := u.cross(v); return Basis() if n.length() < 0.0001 else Basis(u.normalized(), n.normalized(), u.normalized().cross(n.normalized()).normalized())
func _loc(i: int, j: int) -> Vector3: var k := (j * NU + i) * 4; return Vector3(_saida[k], _saida[k + 1], _saida[k + 2])

## Manga vazia, murcha: um tubo achatado com as pregas do cotovelo e a boca aberta.
static func _fazer_manga() -> ArrayMesh:
	if _molde_m: return _molde_m
	var s := SurfaceTool.new(); s.begin(Mesh.PRIMITIVE_TRIANGLES); var a := 20; var b := 26; var ru := FastNoiseLite.new(); ru.frequency = 1.0; ru.seed = 4
	for dentro in 2:
		for j in b + 1:
			for i in a + 1:
				var v := float(j) / b; var an := TAU * i / a; var nasce := smoothstep(0.0, 0.16, v); var lx := lerpf(0.074, 0.054, v) * lerpf(0.75, 1.0, nasce); var lz := lerpf(0.030, 0.023, v) * lerpf(0.35, 1.0, nasce)
				var prega := 0.0032 * sin(v * 40.0 + 1.6 * cos(an)) * smoothstep(0.30, 0.42, v) * smoothstep(0.70, 0.52, v) + 0.005 * ru.get_noise_3d(cos(an) * 0.8, v * 4.0, sin(an) * 0.8)
				if v > 0.90: prega += 0.0025 * smoothstep(0.90, 0.905, v)
				if dentro == 1: lx -= 0.004; lz -= 0.004
				s.set_uv(Vector2(float(i) / a * 0.34, v * 0.50)); s.set_smooth_group(dentro); s.add_vertex(Vector3(cos(an) * (lx + prega), 0.012 - 0.50 * v, sin(an) * (lz + prega) + 0.030 * sin(v * 2.4) - 0.018 * (1.0 - nasce)))
		for j in b:
			for i in a:
				var x := dentro * (a + 1) * (b + 1) + j * (a + 1) + i; var y := x + a + 1
				for t: int in ([x, x + 1, y, x + 1, y + 1, y] if dentro == 0 else [x, y, x + 1, x + 1, y, y + 1]): s.add_index(t)
	s.generate_normals(); s.generate_tangents(); _molde_m = s.commit(); return _molde_m

## Duas faces e a beirada arredondada entre elas. UV = lugar no pano; UV2.x = lado (1 fora, -1 dentro); COLOR = para onde a beirada estufa.
static func _fazer_molde() -> ArrayMesh:
	if _molde: return _molde
	var a := 132; var b := 64; var V := PackedVector3Array(); var U := PackedVector2Array(); var U2 := PackedVector2Array(); var C := PackedColorArray(); var N := PackedVector3Array(); var I := PackedInt32Array()
	for lado: float in [1.0, -1.0]:
		var o := V.size()
		for j in b + 1: for i in a + 1: V.append(Vector3.ZERO); N.append(Vector3.UP); U.append(Vector2(float(i) / a, float(j) / b)); U2.append(Vector2(lado, 0)); C.append(Color(0.5, 0.5, 0))
		for j in b:
			for i in a:
				var x := o + j * (a + 1) + i; var y := x + 1; var z := x + a + 1; var w := z + 1
				I.append_array(PackedInt32Array([x, w, y, x, z, w] if lado > 0.0 else [x, y, w, x, w, z]))
	var volta: Array[Vector2] = []; var para: Array[Vector2] = []
	for i in a: volta.append(Vector2(float(i) / a, 0)); para.append(Vector2(0, -1))
	for j in b: volta.append(Vector2(1, float(j) / b)); para.append(Vector2(1, 0))
	for i in a: volta.append(Vector2(1.0 - float(i) / a, 1)); para.append(Vector2(0, 1))
	for j in b: volta.append(Vector2(0, 1.0 - float(j) / b)); para.append(Vector2(-1, 0))
	var o := V.size(); var n := volta.size()
	for c in 5:
		var an := PI * c / 4.0
		for i in n: V.append(Vector3.ZERO); N.append(Vector3.UP); U.append(volta[i]); U2.append(Vector2(cos(an), sin(an))); C.append(Color(para[i].x * 0.5 + 0.5, para[i].y * 0.5 + 0.5, 1))
	for c in 4: for i in n: var x := o + c * n + i; var y := o + c * n + (i + 1) % n; I.append_array(PackedInt32Array([x, y, y + n, x, y + n, x + n]))
	var d := []; d.resize(Mesh.ARRAY_MAX); d[Mesh.ARRAY_VERTEX] = V; d[Mesh.ARRAY_NORMAL] = N; d[Mesh.ARRAY_TEX_UV] = U; d[Mesh.ARRAY_TEX_UV2] = U2; d[Mesh.ARRAY_COLOR] = C; d[Mesh.ARRAY_INDEX] = I
	_molde = ArrayMesh.new(); _molde.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, d); return _molde
