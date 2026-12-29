class_name Mundo
extends Node3D
## Monta a ilha a partir de mundo/mapa.json: relevo, relva, construções, portas, luzes, fios e o que boia.

signal gerador_ligou
signal lampada_ligou
signal aceso(luz: Light3D) ## o jogador acendeu um lampião ou o fogão

const MADEIRA := ["casa", "casa_barcos", "cais", "caixa", "barco"]
const PEDRA := ["farol", "casa_sirene", "galpao", "antena", "lapide", "pedra"]
const RELVA := ["relva_a", "relva_b", "relva_seca", "junco"]

var do_painel: Array[Interagivel] = [] ## alavanca e interruptor de todo dia
var clima: Clima
var mar := Mar.new()
var farol: Farol
var lugares := {}
var nomeados := {}
var postes: Array[Dictionary] = []
var chamas: Array[Dictionary] = []
var portas := {}
var velha: Node3D
var fogo: OmniLight3D ## o fogão da casa: enquanto não for aceso, sai bafo da boca lá dentro também
var galao: Node3D
var capa: Node3D
var figura: Node3D
var brilho_figura: OmniLight3D
var brilho_capa: OmniLight3D ## quanto mais longe, mais a capa se destaca da areia: é ela que chama da descida
var figura_presente := false: ## só existe para quem olha lá de cima
	set(v):
		if v != figura_presente: figura_presente = v; _atualizar_segredos()
var alavanca: Node3D ## a vermelha: queima total
var barco: Node3D ## o que está amarrado no cais
var achados := Achados.new()
var _mapa: Dictionary
var _gerador_som := AudioStreamPlayer3D.new()
var _emergencia: OmniLight3D
var _chave_luz: Node3D

func montar(c: Clima) -> void:
	clima = c
	_mapa = JSON.parse_string(FileAccess.get_file_as_string("res://mundo/mapa.json"))
	for k in _mapa.lugares: var l: Array = _mapa.lugares[k]; lugares[k] = Vector3(l[0], l[1], l[2])
	_relevo(); _relva(); _objetos(); _fios()
	add_child(mar); add_child(Maresia.new())
	Ilha.neve_em(Vector3.ZERO, true) # carrega o mapa da neve agora, não na primeira pisada
	_montes(); _casa(); _galpao(); _casa_barcos(); _sirene(); _farol(); _historia(); _no_mar()
	await get_tree().physics_frame
	await get_tree().physics_frame
	for cs: CollisionShape3D in find_children("*", "CollisionShape3D", true, false):
		if cs.shape is ConcavePolygonShape3D: (cs.shape as ConcavePolygonShape3D).backface_collision = true # guarda-corpo segura dos dois lados
	_pousar(); add_child(achados); achados.montar(self)

# ------------------------------------------------------------------ terreno
func _relevo() -> void:
	var mat: ShaderMaterial = load("res://materiais/terreno.tres"); mat.set_shader_parameter("superficies", Ilha.tex_superficies)
	var n := Ilha.N; var a := Ilha.alturas; var passo := Ilha.PASSO; var m0 := -Ilha.LADO / 2; var bl := 50
	for bz in range(0, n - 1, bl):
		for bx in range(0, n - 1, bl):
			var v := PackedVector3Array(); var nn := PackedVector3Array(); var idx := PackedInt32Array(); var alto := -99.0
			for j in range(bz, bz + bl + 1):
				for i in range(bx, bx + bl + 1):
					var h := a[j * n + i]; alto = maxf(alto, h); v.append(Vector3(m0 + i * passo, h, m0 + j * passo))
					nn.append(Vector3(a[j * n + maxi(i - 1, 0)] - a[j * n + mini(i + 1, n - 1)], 2.0 * passo, a[maxi(j - 1, 0) * n + i] - a[mini(j + 1, n - 1) * n + i]).normalized())
			if alto < -9.0: continue
			for j in bl:
				for i in bl: var q := j * (bl + 1) + i; idx.append_array([q, q + 1, q + bl + 1, q + 1, q + bl + 2, q + bl + 1])
			var ar := []; ar.resize(Mesh.ARRAY_MAX); ar[Mesh.ARRAY_VERTEX] = v; ar[Mesh.ARRAY_NORMAL] = nn; ar[Mesh.ARRAY_INDEX] = idx
			var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, ar); var mi := MeshInstance3D.new(); mi.mesh = m; mi.material_override = mat; add_child(mi)
	var corpo := StaticBody3D.new(); corpo.name = "Terreno"; corpo.set_meta("piso", "terreno"); var cs := CollisionShape3D.new(); var hm := HeightMapShape3D.new(); hm.map_width = n; hm.map_depth = n
	var esc := PackedFloat32Array(a); for i in esc.size(): esc[i] /= passo
	hm.map_data = esc; cs.shape = hm; cs.scale = Vector3.ONE * passo; corpo.add_child(cs); add_child(corpo)

func _malha(modelo: String) -> Mesh:
	var c: Node = load("res://modelos/%s.glb" % modelo).instantiate(); var m: Mesh = (c.find_children("*", "MeshInstance3D")[0] as MeshInstance3D).mesh; c.free(); return m

func _relva() -> void:
	var f := FileAccess.open("res://mundo/relva.bin", FileAccess.READ); var q := f.get_32(); var cab: Array[Vector4i] = []
	for i in q: cab.append(Vector4i(f.get_32(), f.get_32(), f.get_32(), f.get_32()))
	var malhas: Array[Mesh] = []; for r in RELVA: malhas.append(_malha(r))
	for c in cab:
		var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = malhas[c.x]; mm.instance_count = c.w; mm.buffer = f.get_buffer(c.w * 48).to_float32_array()
		var i := MultiMeshInstance3D.new(); i.multimesh = mm; i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; i.layers = 8; i.visibility_range_end = 62.0; i.visibility_range_end_margin = 8.0; i.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF; add_child(i)

# ------------------------------------------------------------------ peças do mapa
func _objetos() -> void:
	var cenas := {}
	for o: Dictionary in _mapa.objetos:
		var n: String = o.cena
		if not cenas.has(n): cenas[n] = load("res://modelos/%s.glb" % n)
		var i: Node3D = cenas[n].instantiate(); add_child(i)
		i.position = Vector3(o.pos[0], o.pos[1], o.pos[2]); i.basis = (Basis(Vector3.UP, deg_to_rad(o.rot)) * Basis(Vector3.BACK, deg_to_rad(o.get("inc", 0.0)))).scaled(Vector3.ONE * float(o.esc))
		_assentar(i, o)
		if o.has("nome"): i.name = o.nome; nomeados[o.nome] = i
		var piso := "madeira" if n in MADEIRA else "pedra" if PEDRA.any(func(x: String) -> bool: return n.begins_with(x)) else "terra"
		for b in i.find_children("*", "StaticBody3D"): b.set_meta("piso", piso)
		if n.begins_with("arbusto") or n.begins_with("cerca") or n.begins_with("covo"):
			for m: GeometryInstance3D in i.find_children("*", "GeometryInstance3D"): m.visibility_range_end = 130.0
		if n.begins_with("arbusto"):
			for b in i.find_children("*", "StaticBody3D"): b.queue_free()
			var miolo := StaticBody3D.new(); var fc := CollisionShape3D.new(); var ci := CylinderShape3D.new(); ci.radius = 0.40; ci.height = 1.1; fc.shape = ci; fc.position.y = 0.5; miolo.add_child(fc); i.add_child(miolo); miolo.set_meta("piso", "terra") # sem isto a câmera entra no meio dos galhos
		if n == "poste": _poste(i)
	var g: Vector3 = lugares.galpao; postes.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.no.position.distance_to(g) < b.no.position.distance_to(g))

## Nada fica no ar: o que é solto deita na inclinação do terreno, o que é fincado desce até o lado mais baixo tocar.
const DEITA := {"barril": [0.30, 0.30], "caixa": [0.36, 0.36], "covo": [0.48, 0.34], "ancora": [0.65, 0.85], "rolo_corda": [0.40, 0.40], "barco": [0.75, 2.0], "boia": [0.30, 0.30], "lenha": [0.90, 0.40]}
const FINCA := {"arvore": [0.42, 0.42], "arbusto": [0.10, 0.10], "cerca": [1.02, 0.06], "lapide": [0.30, 0.10], "cruz": [0.10, 0.10], "poste": [0.14, 0.14]}
func _assentar(i: Node3D, o: Dictionary) -> void:
	var p := i.position; if absf(p.y - Ilha.altura(p.x, p.z)) > 0.6 or Vector2(p.x, p.z).distance_to(Vector2(lugares.farol.x, lugares.farol.z)) < 5.0: return
	var deita := DEITA.has(o.cena); var m: Array = DEITA[o.cena] if deita else FINCA.get(String(o.cena).get_slice("_", 0), [])
	if m.is_empty(): return
	var hx: float = m[0] * float(o.esc); var hz: float = m[1] * float(o.esc); var g := Basis(Vector3.UP, deg_to_rad(o.rot)); var al := func(x: float, z: float) -> float: var q: Vector3 = p + g * Vector3(x, 0, z); return Ilha.altura(q.x, q.z)
	if deita:
		var n := (g * Vector3((al.call(-hx, 0) - al.call(hx, 0)) / (2.0 * hx), 1.0, (al.call(0, -hz) - al.call(0, hz)) / (2.0 * hz))).normalized(); i.basis = Basis(Quaternion(Vector3.UP, n)) * i.basis; g = Basis(Quaternion(Vector3.UP, n)) * g
	var falta := -9.0
	for x: float in [-1.0, -0.5, 0.0, 0.5, 1.0]:
		for z: float in [-1.0, -0.5, 0.0, 0.5, 1.0]: var q := p + g * Vector3(x * hx, 0, z * hz); falta = maxf(falta, q.y - Ilha.altura(q.x, q.z))
	i.position.y -= maxf(falta + 0.025, 0.0) if not deita else falta + 0.025

## Terra e neve que o vento junta na base das construções. [meia largura, meia fundura, raio do canto, vãos de porta [lado z, centro, meia largura]]
const BASES := {"CasaDaSirene": [2.86, 2.66, 0.1, [[1, 0.0, 0.72]]], "Galpao": [2.86, 2.36, 0.1, [[1, 0.0, 1.65]]], "CasaDeBarcos": [3.52, 4.52, 0.1, [[1, -2.05, 0.75], [-1, 0.0, 2.0]]], "Casa": [4.16, 2.96, 0.1, [[1, 0.0, 9.0]]], "Farol": [4.72, 4.72, 4.7, [[1, 0.0, 1.15]]]}
func _montes() -> void:
	var mat: ShaderMaterial = load("res://materiais/terreno.tres").duplicate(); mat.set_shader_parameter("superficies", Ilha.tex_superficies); mat.set_shader_parameter("monte", 1.0)
	var ru := FastNoiseLite.new(); ru.seed = 7; ru.frequency = 0.42
	for nome: String in BASES:
		var b: Array = BASES[nome]; var c: Node3D = nomeados[nome]; var r: float = b[2]; var ax: float = b[0] - r; var az: float = b[1] - r; var linha: Array = [] # pontos do contorno: [posição, para fora]
		var giro := func(x: float, z: float, a0: float) -> void:
			var q := maxi(int(r * 1.6 / 0.14), 7); for k in q + 1: var a := a0 + PI / 2 * k / q; var d := Vector3(cos(a), 0, sin(a)); linha.append([Vector3(x, 0, z) + d * r, d])
		var reta := func(a: Vector3, e: Vector3, d: Vector3) -> void:
			var q := int(a.distance_to(e) / 0.12); for k in range(1, q): linha.append([a.lerp(e, float(k) / q), d])
		giro.call(ax, az, 0.0); reta.call(Vector3(ax, 0, b[1]), Vector3(-ax, 0, b[1]), Vector3.BACK); giro.call(-ax, az, PI / 2); reta.call(Vector3(-b[0], 0, az), Vector3(-b[0], 0, -az), Vector3.LEFT)
		giro.call(-ax, -az, PI); reta.call(Vector3(-ax, 0, -b[1]), Vector3(ax, 0, -b[1]), Vector3.FORWARD); giro.call(ax, -az, PI * 1.5); reta.call(Vector3(b[0], 0, -az), Vector3(b[0], 0, az), Vector3.RIGHT)
		var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); st.set_smooth_group(0); var perfil := [[-0.02 if nome == "CasaDeBarcos" else -0.22, 1.0], [0.0, 1.0], [0.08, 0.92], [0.18, 0.74], [0.30, 0.53], [0.44, 0.33], [0.60, 0.17], [0.76, 0.07], [0.92, 0.01], [1.15, -0.10]]; var n := linha.size()
		for l: Array in linha:
			var p0: Vector3 = l[0]; var w0: Vector3 = c.to_global(p0); var alto := 0.17 + 0.17 * ru.get_noise_2d(w0.x * 3.0, w0.z * 3.0) + 0.10 * ru.get_noise_2d(w0.x * 0.8 + 50.0, w0.z * 0.8); var larg := 1.0 + 0.5 * ru.get_noise_2d(w0.x * 1.7, w0.z * 1.7 + 90.0)
			for v: Array in b[3]:
				if signf(p0.z) == float(v[0]) and absf(p0.z) > b[1] * 0.75: alto *= smoothstep(v[2], v[2] + 1.25, absf(p0.x - v[1]))
			alto = maxf(alto, 0.0)
			for f: Array in perfil:
				var w: Vector3 = c.to_global(p0 + (l[1] as Vector3) * f[0] * (larg if f[0] > 0.0 else 1.0)); w.y = Ilha.altura(w.x, w.z) + (alto * f[1] if f[1] > 0.0 else f[1]) - 0.06 * smoothstep(0.07, 0.01, alto) + 0.02 * ru.get_noise_2d(w.x * 9.0, w.z * 9.0) * f[1]
				st.set_color(Color(clampf(f[1] * 1.3, 0.0, 1.0) * smoothstep(0.02, 0.24, alto), 0, 0)); st.add_vertex(w)
		var m := perfil.size()
		for k in n:
			var a := k * m; var e := ((k + 1) % n) * m
			for f in m - 1: for x: int in [a + f, a + f + 1, e + f, e + f, a + f + 1, e + f + 1]: st.add_index(x)
		st.generate_normals(); var mi := MeshInstance3D.new(); mi.name = "Monte" + nome; mi.mesh = st.commit(); mi.material_override = mat; add_child(mi)

func _poste(no: Node3D) -> void:
	var l := SpotLight3D.new(); no.add_child(l); l.position = Vector3(0, 2.72, 0.66); l.rotation_degrees = Vector3(-90, 0, 0); l.light_color = Color(1.0, 0.63, 0.27); l.spot_range = 10.0; l.spot_angle = 64.0; l.spot_angle_attenuation = 0.8; l.spot_attenuation = 1.1; l.shadow_enabled = false; l.shadow_bias = 0.06; l.light_size = 0.06; l.light_volumetric_fog_energy = 0.55; l.distance_fade_enabled = true; l.distance_fade_begin = 85; l.distance_fade_length = 25; l.distance_fade_shadow = 34; l.light_energy = 0.0
	var h := OmniLight3D.new(); no.add_child(h); h.position = Vector3(0, 2.72, 0.66); h.light_color = Color(1.0, 0.60, 0.25); h.omni_range = 7.0; h.light_energy = 0.0; h.light_volumetric_fog_energy = 0.45; h.distance_fade_enabled = true; h.distance_fade_begin = 85; h.distance_fade_length = 25
	var v: MeshInstance3D = no.find_child("poste_vidro*", true, false); v.set_instance_shader_parameter("ligado", 0.0)
	postes.append({"no": no, "foco": l, "halo": h, "vidro": v, "ligado": 0.0, "alvo": 0.0, "fase": randf() * 100.0})

func _fios() -> void:
	var linhas := [[0, 1, 2, 3, 4, 5, 6, 7, 51, 8, 9, 10, 11], [7, 12, 13, 14, 15, 16, 21], [5, 52, 17, 18, 19, 20]]; var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var ponta := func(i: int, l: float) -> Vector3: return (nomeados["Poste%02d" % i if i < 50 else "Meio%d" % (i - 50)] as Node3D).to_global(Vector3(l, 3.33, 0)) # de 50 em diante: poste de passagem, sem lâmpada
	for l: Array in linhas:
		for k in l.size() - 1:
			for s: float in [-0.16, 0.16]:
				var a: Vector3 = ponta.call(l[k], s); var b: Vector3 = ponta.call(l[k + 1], s); if (ponta.call(l[k + 1], -s) as Vector3).distance_to(a) < b.distance_to(a): b = ponta.call(l[k + 1], -s)
				_fio(st, a, b, _barriga(a, b))
	var gal: Node3D = nomeados.Galpao; _fio(st, (nomeados.Poste04 as Node3D).to_global(Vector3(0, 3.3, 0)), gal.to_global(Vector3(0.4, 3.02, 2.05)), 0.35)
	var mi := MeshInstance3D.new(); mi.mesh = st.commit(); var m := StandardMaterial3D.new(); m.albedo_color = Color(0.02, 0.02, 0.022); m.roughness = 0.5; mi.material_override = m; add_child(mi)

## O fio cede com o vão, mas nunca chega à altura de quem passa.
func _barriga(a: Vector3, b: Vector3) -> float:
	var s := 0.045 * a.distance_to(b)
	for i in range(1, 20): var t := i / 20.0; var p := a.lerp(b, t); s = minf(s, maxf((p.y - Ilha.altura(p.x, p.z) - 2.35) / (4.0 * t * (1.0 - t)), 0.06))
	return s

func _fio(st: SurfaceTool, a: Vector3, b: Vector3, barriga: float) -> void:
	var lado := (b - a).cross(Vector3.UP).normalized(); var ant := a; var r := 0.011
	for i in range(1, 15):
		var t := i / 14.0; var p := a.lerp(b, t) - Vector3(0, barriga * 4.0 * t * (1.0 - t), 0); var d: Array[Vector3] = [lado * r, Vector3.UP * r, -lado * r, Vector3.DOWN * r]
		for k in 4:
			var u: Vector3 = d[k]; var w: Vector3 = d[(k + 1) % 4]; st.set_normal((u + w).normalized())
			for q: Vector3 in [ant + u, ant + w, p + u, p + u, ant + w, p + w]: st.add_vertex(q)
		ant = p

## `rotulo` != "": está apagado desde que o Pell sumiu, e quem acende é o jogador.
func _lampiao(pai: Node3D, pos: Vector3, energia := 1.0, alcance := 7.0, modelo := true, sombra := true, rotulo := "Acender o lampião") -> OmniLight3D:
	var l := OmniLight3D.new(); l.light_color = Color(1.0, 0.58, 0.24); l.omni_range = alcance; l.light_energy = energia; l.omni_attenuation = 1.2; l.shadow_enabled = sombra; l.shadow_bias = 0.04; l.light_size = 0.04; l.light_volumetric_fog_energy = 0.35; l.distance_fade_enabled = true; l.distance_fade_begin = 80; l.distance_fade_length = 20; l.distance_fade_shadow = 28
	var vidros: Array[Node] = []
	if modelo: var m: Node3D = load("res://modelos/lampiao_solto.glb").instantiate(); pai.add_child(m); m.position = pos; vidros = m.find_children("*_vidro*", "GeometryInstance3D", true, false); for g: GeometryInstance3D in m.find_children("*", "GeometryInstance3D"): g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; g.layers = 1 << 7 # a luz não queima o próprio vidro
	if modelo: l.light_cull_mask = 0xFFFFF & ~(1 << 7)
	pai.add_child(l); l.position = pos + Vector3(0, 0.15, 0) if modelo else pos
	var ch := {"luz": l, "base": energia, "fase": randf() * 100.0, "vidros": vidros, "alvo": 1.0 if rotulo == "" else 0.0, "viva": 1.0 if rotulo == "" else 0.0}; chamas.append(ch)
	if rotulo != "":
		var i := Interagivel.criar(pai, pos + (Vector3(0, 0.14, 0) if modelo else Vector3(0, 0.0, -0.10)), Vector3(0.42, 0.46, 0.42) if modelo else Vector3(0.7, 0.7, 0.3), rotulo, func() -> void: _acender(ch, l), 0.7 if modelo else 1.6, func() -> bool: return ch.alvo == 0.0); i.atras_nao = true; ch.toque = i
	return l

func _acender(ch: Dictionary, l: Light3D) -> void:
	if ch.alvo > 0.0: return
	ch.alvo = 1.0; var s := AudioStreamPlayer3D.new(); s.stream = load("res://sons/lampiao_acende.ogg"); s.volume_db = -6.0; s.unit_size = 3.0; l.add_child(s); s.play(); s.finished.connect(s.queue_free); aceso.emit(l)

## Nó com o mesmo recalque (inclinação) que a construção ganhou no Blender.
func _torto(pai: Node3D, rx: float, rz: float) -> Node3D:
	var n := Node3D.new(); n.basis = Basis(Vector3.BACK, deg_to_rad(rz)) * Basis(Vector3.RIGHT, deg_to_rad(rx)); pai.add_child(n); return n

# ------------------------------------------------------------------ construções
func _casa() -> void:
	var c: Node3D = nomeados.Casa; var t := _torto(c, -0.4, -1.15)
	portas.casa = Porta.criar(t, "porta_casa", Vector3(-2.88, 0.505, 2.82), 0.96, 2.28, 100.0)
	_lampiao(t, Vector3(-0.4, 2.12, -0.2), 1.9, 8.5); _lampiao(t, Vector3(-3.4, 0.489, 4.0), 0.9, 6.0, true)
	fogo = _lampiao(t, Vector3(2.55, 0.95, -1.15), 0.5, 1.5, false, true, "Acender o fogão"); fogo.light_color = Color(1.0, 0.36, 0.12); chamas[-1].vidros = c.find_children("*_brasa*", "GeometryInstance3D", true, false)
	chamas[-3].vidros.append_array(c.find_children("*_janela*", "GeometryInstance3D", true, false)) # por fora, a janela só brilha com o lampião da sala aceso
	for n: String in ["Farol", "CasaDaSirene"]: for g: GeometryInstance3D in (nomeados[n] as Node3D).find_children("*_vidro*", "GeometryInstance3D", true, false): g.set_instance_shader_parameter("ligado", 0.0)
	var ar := clima.abrigo(t, Vector3(8.35, 2.9, 5.95), Vector3(0, 1.95, 0), "casa", Color(0.30, 0.36, 0.46), 0.05) # fria e sem ninguém há três semanas; esquenta quando o jogador acende
	aceso.connect(func(l: Light3D) -> void: if l.get_parent() == t: await get_tree().create_timer(1.2).timeout; ar.ambient_color = Color(0.50, 0.36, 0.24); ar.ambient_color_energy = 0.10)

func _galpao() -> void:
	var g: Node3D = nomeados.Galpao; var t := _torto(g, 0, 0.8)
	for s: Array in [[-1.48, -112.0], [1.48, 292.0]]: var f: Node3D = load("res://modelos/porta_galpao.glb").instantiate(); t.add_child(f); f.position = Vector3(s[0], 0.14, 2.24); f.rotation_degrees.y = s[1]; folhas.append(f)
	var ge: Node3D = load("res://modelos/gerador.glb").instantiate(); t.add_child(ge); ge.position = Vector3(1.15, 0.099, 0.35); ge.rotation_degrees.y = -90
	for b in ge.find_children("*", "StaticBody3D"): b.set_meta("piso", "pedra")
	_emergencia = OmniLight3D.new(); t.add_child(_emergencia); _emergencia.position = Vector3(0, 2.42, -1.65); _emergencia.light_color = Color(1.0, 0.10, 0.04); _emergencia.omni_range = 8.0; _emergencia.light_energy = 1.6; _emergencia.shadow_enabled = true; _emergencia.light_volumetric_fog_energy = 2.5
	_gerador_som.stream = load("res://sons/gerador.ogg"); _gerador_som.stream.loop = true; _gerador_som.unit_size = 5; _gerador_som.max_distance = 60; _gerador_som.bus = "Mundo"; _gerador_som.volume_db = MOTOR; ge.add_child(_gerador_som)
	var ig := Interagivel.criar(ge, Vector3(0, 0.5, 0), Vector3(1.8, 1.0, 0.9), "Abastecer e dar partida", _ligar_gerador, 2.6, func() -> bool: return Ilha.liberado(&"gerador") and not Ilha.energia); ig.recusa = func() -> String: return "" if Ilha.liberado(&"gerador") or Ilha.energia else "O tanque está seco."
	Ilha.marco_atingido.connect(func(m: StringName) -> void: if m == &"capa_na_mao": ig.texto = "Religar o gerador"; ig.segurar = 1.8)
	clima.abrigo(t, Vector3(5.2, 2.6, 4.2), Vector3(0, 1.4, 0), "galpao", Color(0.34, 0.20, 0.17), 0.07)

var folhas: Array[Node3D] = [] ## as duas folhas da porta do galpão
var galpao_fechado := false
func portas_galpao(abertas: bool, t: float) -> void:
	galpao_fechado = not abertas; var w := create_tween().set_parallel().set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN if not abertas else Tween.EASE_IN_OUT); w.tween_property(folhas[0], "rotation_degrees:y", -112.0 if abertas else 0.0, t); w.tween_property(folhas[1], "rotation_degrees:y", 292.0 if abertas else 180.0, t)

func _casa_barcos() -> void:
	var t := _torto(nomeados.CasaDeBarcos, -0.7, 1.6)
	_lampiao(t, Vector3(2.85, 1.204, 2.7), 1.5, 9.0); _lampiao(t, Vector3(0.3, 2.725, -1.0), 1.3, 8.5); clima.abrigo(t, Vector3(6.8, 3.0, 8.8), Vector3(0, 2.0, 0), "casa_barcos", Color(0.40, 0.32, 0.25), 0.07)
	galao = load("res://modelos/galao.glb").instantiate(); t.add_child(galao); galao.position = Vector3(2.8, 1.24, 1.4); galao.rotation_degrees.y = 65
	var igl := Interagivel.criar(galao, Vector3(0, 0.22, 0), Vector3(0.6, 0.6, 0.6), "Pegar o combustível", func() -> void: galao.visible = false; Ilha.marcar(&"galao_na_mao"), 0.0, func() -> bool: return Ilha.liberado(&"galao")); igl.atras_nao = true; igl.recusa = func() -> String: return "" if Ilha.liberado(&"galao") else "Ainda estão falando no rádio. Melhor ouvir até o fim." if Ilha.tem(&"x_atendeu") else "Combustível. Melhor falar com o faroleiro antes de mexer."

func _sirene() -> void:
	var t := _torto(nomeados.CasaDaSirene, 0, -0.9); var p := Porta.criar(t, "porta_sirene", Vector3(-0.485, 0.205, 2.30), 0.97, 2.29, 100.0); p.trancada = true; p.aviso_trancada = "Trancada. O cadeado é novo."; portas.sirene = p
	# a lanterna que ficou com a June: em pé no chão, quase sem pilha, virada para os riscos
	velha = load("res://modelos/lanterna_velha.glb").instantiate(); t.add_child(velha); velha.position = Vector3(0.55, 0.22, -1.30); velha.rotation_degrees.y = -14
	var f := SpotLight3D.new(); velha.add_child(f); f.position = Vector3(0, 0.218, -0.05); f.rotation_degrees.x = 9; f.light_color = Color(1.0, 0.58, 0.24); f.light_projector = load("res://texturas/facho_velho.png"); f.spot_range = 5.0; f.spot_angle = 34.0; f.spot_attenuation = 0.8; f.shadow_enabled = true; f.light_volumetric_fog_energy = 0.8; chamas.append({"luz": f, "base": 4.0, "fase": 3.0})
	var iv := Interagivel.criar(velha, Vector3(0, 0.13, 0), Vector3(0.26, 0.30, 0.26), "Pegar a lanterna", func() -> void: velha.visible = false; Ilha.marcar(&"lanterna_velha"); Ilha.aviso.emit("A pilha está no fim.   Q troca com o lampião"), 0.0, func() -> bool: return Ilha.liberado(&"lanterna_velha") and not Ilha.tem(&"lanterna_velha")); iv.atras_nao = true
	var c: Node3D = load("res://modelos/cadeado.glb").instantiate(); p.add_child(c); c.position = Vector3(0.86, 1.12, 0.07)
	clima.abrigo(t, Vector3(4.8, 2.7, 4.4), Vector3(0, 1.6, 0), "sirene", Color(0.30, 0.34, 0.38), 0.05)

func _farol() -> void:
	farol = Farol.new(); (nomeados.Farol as Node3D).add_child(farol); farol.montar(lugares.cerca)
	portas.farol = Porta.criar(farol, "porta_farol", Vector3(-0.80, 0.04, 4.28), 1.62, 2.74, 100.0)
	for i in 4: # lampiões na escada, pendurados na parede
		var z := 3.4 + i * 5.2; var a := deg_to_rad(-42.0 + z / 22.4 * 1832.0 - 8.0); var r := 3.85 - 1.25 * pow(z / 22.4, 0.85) - 0.16; _lampiao(farol, Vector3(r * cos(a), z + 1.75, -r * sin(a)), 0.8, 6.5)
	var pn := Node3D.new(); farol.add_child(pn); pn.position = Vector3(0, 22.4, -2.3); pn.add_child(load("res://modelos/painel_farol.glb").instantiate())
	_chave_luz = load("res://modelos/interruptor.glb").instantiate(); pn.add_child(_chave_luz); _chave_luz.position = Vector3(-0.14, 0.75, 0.165); _chave_luz.rotation_degrees.x = 60
	var al: Node3D = load("res://modelos/alavanca.glb").instantiate(); pn.add_child(al); al.position = Vector3(0.31, 0.62, 0.04); alavanca = al
	var ia := Interagivel.criar(al, Vector3(0, 0.14, 0.10), Vector3(0.2, 0.36, 0.3), "Puxar a alavanca", func() -> void: Ilha.aviso.emit("Travada."); Voz.reagir("r_travada"), 0.0, func() -> bool: return not Ilha.tem(&"cap12"))
	var ip := Interagivel.criar(pn, Vector3(-0.05, 0.72, 0.12), Vector3(0.6, 0.6, 0.4), "Ligar a lâmpada", _ligar_lampada, 0.0, func() -> bool: return Ilha.liberado(&"interruptor") and not farol.acesa and not Ilha.tem(&"lampada_ligada")); ip.recusa = func() -> String: return "" if Ilha.liberado(&"interruptor") or farol.acesa else "Sem energia."
	do_painel = [ia, ip]
	clima.abrigo(farol, Vector3(7.9, 22.2, 7.9), Vector3(0, 11.1, 0), "farol", Color(0.36, 0.33, 0.28), 0.06, true)
	for g: GeometryInstance3D in (nomeados.Farol as Node3D).find_children("farol_fora*", "GeometryInstance3D", true, false): g.layers = 2
	clima.abrigo(farol, Vector3(4.6, 3.6, 4.6), Vector3(0, 24.4, 0), "farol", Color(0.36, 0.34, 0.30), 0.10)

func _historia() -> void:
	capa = nomeados.Capa; figura = load("res://modelos/figura.glb").instantiate(); add_child(figura); figura.position = capa.position + Vector3(0, -0.239, 0); figura.rotation_degrees.y = 95
	# luz só dela: de longe, a capa molhada devolve o facho e se separa da areia
	for g: GeometryInstance3D in figura.find_children("*", "GeometryInstance3D", true, false): g.layers |= 1 << 9
	brilho_figura = OmniLight3D.new(); figura.add_child(brilho_figura); brilho_figura.light_cull_mask = 1 << 9; brilho_figura.position = Vector3(2.2, 2.6, 0.6); brilho_figura.top_level = false; brilho_figura.omni_range = 6.0; brilho_figura.light_color = Color(1.0, 0.95, 0.72); brilho_figura.light_volumetric_fog_energy = 0.0; brilho_figura.light_energy = 0.0
	for g: GeometryInstance3D in capa.find_children("*", "GeometryInstance3D", true, false): g.layers |= 1 << 9
	brilho_capa = brilho_figura.duplicate(); capa.add_child(brilho_capa); brilho_capa.global_position = capa.global_position + Vector3(1.6, 2.4, 0.4)
	for b: StaticBody3D in figura.find_children("*", "StaticBody3D"): b.collision_layer = 8 # só a lanterna sente
	for n: String in ["Galpao", "Farol"]: _mostradores.append_array((nomeados[n] as Node3D).find_children("*mostrador*", "GeometryInstance3D", true, false))
	for v: GeometryInstance3D in (nomeados.Casa as Node3D).find_children("*mostrador*", "GeometryInstance3D", true, false): v.set_instance_shader_parameter("ligado", 0.0) # o rádio da casa espera a história
	_atualizar_segredos(); Ilha.marco_atingido.connect(func(_n: StringName) -> void: _atualizar_segredos()); Ilha.capitulo_mudou.connect(func(_c: int) -> void: _atualizar_segredos())

var _mostradores: Array[Node] = [] ## ponteiros do gerador e do painel do farol: só acendem com energia
func _atualizar_segredos() -> void:
	for v: GeometryInstance3D in _mostradores: v.set_instance_shader_parameter("ligado", 1.0 if Ilha.energia else 0.0)
	farol.mirar(figura.global_position + Vector3(0, 0.7, 0) if Ilha.liberado(&"figura") and not Ilha.liberado(&"capa") else lugares.cerca); capa.visible = Ilha.liberado(&"capa") and not Ilha.tem(&"capa_na_mao"); figura.visible = Ilha.liberado(&"figura") and not Ilha.liberado(&"capa") and figura_presente; galao.visible = not Ilha.tem(&"galao_na_mao")
	var so := capa.find_children("*", "CollisionShape3D"); for s: CollisionShape3D in so: s.disabled = not capa.visible

var _boias: Array[Node3D] = []
func boias(sim: bool) -> void: for b in _boias: b.visible = sim
func _no_mar() -> void:
	for d: Array in [["boia_mar", -14, 168, 0.0], ["boia_mar", 34, 160, 1.0], ["boia_mar", -158, 34, 2.0]]:
		var b: Node3D = load("res://modelos/%s.glb" % d[0]).instantiate(); mar.add_child(b); b.position = Vector3(d[1], 0, d[2]); mar.boiar(b, 0.1, 2.0, 0.9)
		var l := OmniLight3D.new(); b.add_child(l); l.position.y = 2.5; l.light_color = Color(1.0, 0.45, 0.16); l.omni_range = 9.0; l.light_volumetric_fog_energy = 3.0; chamas.append({"luz": l, "base": 2.2, "fase": d[3], "pisca": true, "vidro": b.find_child("*_vidro*", true, false)}); _boias.append(b)
	barco = load("res://modelos/barco.glb").instantiate(); mar.add_child(barco); barco.position = Vector3(3.6, 0, 134); barco.rotation_degrees.y = 82; mar.boiar(barco, 0.14, 3.0, 0.9); mar.casco = barco
	for i in 5: var b: Node3D = load("res://modelos/boia.glb").instantiate(); mar.add_child(b); b.position = Vector3(6.5 + i * 2.6, 0, 141 + sin(i * 2.0) * 3); mar.boiar(b, 0.12, 5.0, 1.0)
	_lampiao(nomeados.Cais, Vector3(1.38, 1.71, 21.0), 1.5, 9.0, true, true, ""); _cais = chamas[-1] # este o Harlan deixou aceso ao desembarcar o Ellis
	_lampiao(nomeados.Cais, Vector3(-1.35, 1.73, 5.0), 1.0, 7.0)

var _cais: Dictionary
## Durante a travessia ele ainda não está lá: nada aceso na ilha.
func lampiao_cais(sim: bool) -> void: _cais.alvo = 1.0 if sim else 0.0; _cais.viva = _cais.alvo; (_cais.luz as Light3D).get_parent().get_child((_cais.luz as Light3D).get_index() - 1).visible = sim

## O mostrador do rádio da casa: acende quando ele chama.
func radio_casa(sim: bool) -> void:
	for v: GeometryInstance3D in (nomeados.Casa as Node3D).find_children("*mostrador*", "GeometryInstance3D", true, false): v.set_instance_shader_parameter("ligado", 1.0 if sim else 0.0)

func _pousar() -> void: # encosta o galão no tampo da bancada
	var e := get_world_3d().direct_space_state; var o := galao.global_position; var r := e.intersect_ray(PhysicsRayQueryParameters3D.create(o + Vector3(0, 0.5, 0), o - Vector3(0, 0.8, 0), 1))
	if r: galao.global_position = r.position

# ------------------------------------------------------------------ luz da ilha
const MOTOR := -7.0
func _ligar_gerador() -> void:
	Voz.som("gerador_partida", _emergencia, -5.0, 6.0); Ilha.energia = true; _gerador_som.volume_db = -45.0; _gerador_som.play(); create_tween().tween_property(_gerador_som, "volume_db", MOTOR, 3.0).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_QUART); Ilha.marcar(&"gerador_ligado"); gerador_ligou.emit(); acender_postes(true)

func acender_postes(aos_poucos: bool) -> void:
	for i in postes.size():
		if aos_poucos: await get_tree().create_timer(0.45, false).timeout
		postes[i].alvo = 1.0

## A luz da ilha já no estado em que uma cena começa, sem esperar nada ligar.
func energia_ja(postes_: bool, lampada: bool) -> void:
	Ilha.energia = postes_; if postes_ and not _gerador_som.playing: _gerador_som.play()
	elif not postes_: _gerador_som.stop()
	for p in postes: p.alvo = 1.0 if postes_ else 0.0; p.ligado = p.alvo
	if farol.acesa != lampada: farol.ligar(lampada)
	farol.forca = 1.0 if lampada else 0.0; farol.queima = 0.0; _chave_luz.rotation_degrees.x = 0.0 if lampada else 60.0

func apagar_tudo() -> void:
	Ilha.energia = false; _gerador_som.stop(); farol.ligar(false)
	for p in postes: p.alvo = 0.0

func _ligar_lampada() -> void:
	create_tween().tween_property(_chave_luz, "rotation_degrees:x", 0.0, 0.12)
	var s := AudioStreamPlayer3D.new(); s.stream = load("res://sons/interruptor.ogg"); _chave_luz.add_child(s); s.play(); farol.ligar(true); Ilha.marcar(&"lampada_ligada"); lampada_ligou.emit()

## Só os postes próximos projetam sombra, e entra um por vez: todos juntos num quadro só davam um engasgo ao sair do galpão.
var _vez_sombra := 0.0
func _sombras(dt: float) -> void:
	_vez_sombra -= dt; if _vez_sombra > 0.0: return
	var olho := get_viewport().get_camera_3d(); if olho == null: return
	_vez_sombra = 0.12; var c := olho.global_position; var melhor: SpotLight3D = null; var m := 24.0
	for p in postes:
		var l: SpotLight3D = p.foco; var d := l.global_position.distance_to(c)
		if l.shadow_enabled and (d > 29.0 or not l.visible): l.shadow_enabled = false
		elif not l.shadow_enabled and l.visible and d < m: m = d; melhor = l
	if melhor: melhor.shadow_enabled = true

func _process(dt: float) -> void:
	var t := Ilha.tempo; var s := Ilha.tempestade
	if capa.visible and get_viewport().get_camera_3d(): var longe := smoothstep(4.0, 32.0, capa.global_position.distance_to(get_viewport().get_camera_3d().global_position)); brilho_capa.light_energy = lerpf(0.5, 24.0, longe) + (30.0 * longe if farol.ilumina(capa.global_position) else 0.0)
	_sombras(dt)
	for p in postes:
		p.ligado = move_toward(p.ligado, p.alvo, dt * 2.5); var f: float = p.ligado; var x: float = t * 9.0 + p.fase
		if f > 0.0 and f < 1.0: f *= 0.5 + 0.5 * signf(sin(x * 7.0)) # pisca ao pegar
		f *= Ilha.rede * (1.0 - 0.05 * sin(x) - s * 0.35 * smoothstep(0.72, 1.0, sin(x * 0.37) * sin(x * 0.113)))
		p.foco.light_energy = f * 11.0; p.halo.light_energy = f * 1.8; p.foco.visible = f > 0.01; p.halo.visible = f > 0.01; (p.vidro as MeshInstance3D).set_instance_shader_parameter("ligado", f)
	chamas = chamas.filter(func(x: Dictionary) -> bool: return is_instance_valid(x.luz))
	for c in chamas:
		if c.has("viva"):
			c.viva = move_toward(c.viva, c.alvo, dt * 0.9); (c.luz as Light3D).visible = c.viva > 0.01; for v: GeometryInstance3D in c.vidros: v.set_instance_shader_parameter("ligado", c.viva)
			if c.viva <= 0.01: continue
		var x: float = t * 5.0 + c.fase * 7.0; var f := 0.88 + 0.07 * sin(x) + 0.05 * sin(x * 2.7) + 0.04 * sin(x * 6.1)
		if c.has("pisca"): f = smoothstep(0.80, 0.92, sin(t * 1.4 + c.fase)); (c.vidro as MeshInstance3D).set_instance_shader_parameter("ligado", f)
		(c.luz as Light3D).light_energy = c.base * f * 1.9 * (smoothstep(0.0, 1.0, c.viva) if c.has("viva") else 1.0)
	_emergencia.light_energy = 1.7 * (0.75 + 0.25 * sin(t * 2.2))
