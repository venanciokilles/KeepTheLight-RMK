class_name Achados
extends Node3D
## Coisas escondidas fora do caminho. Nenhum objetivo aponta para elas e nenhuma responde a pergunta do jogo:
## cada uma puxa para um lado e ajuda quem procura a decidir o final. Textos em mundo/achados.json.

signal lido(titulo: String, texto: String)
signal achou(id: String)

var itens: Array = []
var nos := {}
var encontrados: Array[String] = []

func montar(mundo: Mundo) -> void:
	itens = JSON.parse_string(FileAccess.get_file_as_string("res://mundo/achados.json"))
	var e := get_world_3d().direct_space_state
	for a: Dictionary in itens:
		var no := Node3D.new(); no.name = a.id; add_child(no)
		var p := Vector3(a.pos[0], a.pos[1], a.pos[2]); var base := Basis.from_euler(Vector3(deg_to_rad(a.rot[0]), deg_to_rad(a.rot[1]), deg_to_rad(a.rot[2])))
		if a.em != "": var pai: Node3D = mundo.nomeados[a.em]; p = pai.to_global(p); base = pai.global_basis.orthonormalized() * base
		if a.raio: # pousa em cima do que houver embaixo e acompanha a inclinação
			var r := e.intersect_ray(PhysicsRayQueryParameters3D.create(p, p - Vector3(0, 7, 0), 1))
			if r: p = r.position; base = Basis(Quaternion(Vector3.UP, r.normal)) * base
		no.global_transform = Transform3D(base, p + Vector3(0, a.sobe, 0))
		if a.modelo != "": no.add_child(load("res://modelos/%s.glb" % a.modelo).instantiate())
		var cx := Vector3(a.caixa[0], a.caixa[1], a.caixa[2]); var alto := cx.y / 2 if a.raio else 0.5 if a.id == "marcas" else 0.0
		Interagivel.criar(no, Vector3(0, alto, 0), cx, a.rotulo, ler.bind(a)); nos[a.id] = no
	Ilha.marco_atingido.connect(func(_n: StringName) -> void: _atualizar()); Ilha.capitulo_mudou.connect(func(_c: int) -> void: _atualizar()); _atualizar()

func _atualizar() -> void:
	for a: Dictionary in itens: (nos[a.id] as Node3D).visible = a.libera == "" or Ilha.tem(StringName(a.libera))

func ler(a: Dictionary) -> void:
	if not encontrados.has(a.id): encontrados.append(a.id)
	lido.emit(Ilha.lg(a.titulo), Ilha.lg(a.texto)); achou.emit(a.id)
