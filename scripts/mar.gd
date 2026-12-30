class_name Mar
extends Node3D
## O mar: uma malha só, fina perto da ilha e larga no horizonte, sem emendas. O que boia usa a mesma conta de onda.

const DENTRO := 150.0
const PASSO := 0.75
const CRESCE := 0.06
const LONGE := 1100.0
const TRAVESSIA := 348.0 ## para o sul a malha continua fina até aqui: é por onde o barco vem

var boiando: Array[Dictionary] = []
var casco: Node3D ## o barco amarrado: o mar não é desenhado dentro dele
var _mat: ShaderMaterial

func _ready() -> void:
	var mat: ShaderMaterial = load("res://materiais/mar.tres")
	mat.set_shader_parameter("alturas", Ilha.tex_alturas); _mat = mat
	var eixo := PackedFloat32Array()
	var meio := PackedFloat32Array(); var x := 0.0
	while x < LONGE:
		meio.append(x)
		x += PASSO + maxf(x - DENTRO, 0.0) * CRESCE
	for i in range(meio.size() - 1, 0, -1): eixo.append(-meio[i])
	eixo.append_array(meio)
	var ez := eixo.slice(0, eixo.size() - meio.size()); x = 0.0
	while x < LONGE: ez.append(x); x += PASSO + minf(maxf(x - DENTRO, 0.0) * CRESCE, 0.45) if x < TRAVESSIA else PASSO + (x - TRAVESSIA) * CRESCE
	var n := eixo.size(); var nz := ez.size(); var bloco := 36
	for bz in range(0, nz - 1, bloco):
		for bx in range(0, n - 1, bloco): _bloco(eixo, ez, bx, mini(bx + bloco, n - 1), bz, mini(bz + bloco, nz - 1), mat)

func _bloco(e: PackedFloat32Array, ez: PackedFloat32Array, x0: int, x1: int, z0: int, z1: int, mat: Material) -> void:
	var w := x1 - x0 + 1; var v := PackedVector3Array(); var idx := PackedInt32Array(); var terra := PackedByteArray()
	for j in range(z0, z1 + 1):
		for i in range(x0, x1 + 1):
			v.append(Vector3(e[i], 0, ez[j]))
			terra.append(1 if Ilha.altura(e[i], ez[j]) > 3.4 else 0)
	for j in z1 - z0:
		for i in x1 - x0:
			var a := j * w + i
			if terra[a] and terra[a + 1] and terra[a + w] and terra[a + w + 1]: continue
			idx.append_array([a, a + 1, a + w, a + 1, a + w + 1, a + w])
	if idx.is_empty(): return
	var ar := []; ar.resize(Mesh.ARRAY_MAX)
	ar[Mesh.ARRAY_VERTEX] = v; ar[Mesh.ARRAY_INDEX] = idx
	var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, ar)
	m.custom_aabb = AABB(Vector3(e[x0] - 6, -7, ez[z0] - 6), Vector3(e[x1] - e[x0] + 12, 14, ez[z1] - ez[z0] + 12))
	var mi := MeshInstance3D.new(); mi.mesh = m; mi.material_override = mat; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi)

## Corpo que boia: segue a altura e a inclinação da onda com um pouco de inércia, preso a uma amarra.
func boiar(no: Node3D, calado := 0.0, inercia := 2.2, inclina := 0.8) -> void:
	boiando.append({"no": no, "casa": no.position, "rot": no.rotation.y, "calado": calado, "k": inercia, "inc": inclina, "vy": 0.0, "eixo": Vector3.UP, "fase": randf() * TAU})
	no.position.y = Ilha.altura_mar(no.position.x, no.position.z) - calado; boiando[-1].y = no.position.y; boiando[-1].sobe = 0.0

func _physics_process(dt: float) -> void:
	if casco: _mat.set_shader_parameter("barco_inv", casco.global_transform.affine_inverse())
	for b in boiando:
		var no: Node3D = b.no; var c: Vector3 = b.casa; var t: float = Ilha.tempo + b.fase
		var x := c.x + sin(t * 0.31) * 0.35 * Ilha.mar_forca; var z := c.z + cos(t * 0.23) * 0.3 * Ilha.mar_forca
		var alvo := Ilha.altura_mar(x, z) - float(b.calado)
		b.vy += ((alvo - float(b.y)) * 26.0 - b.vy * 5.0) * dt; b.y = float(b.y) + b.vy * dt
		no.position = Vector3(x, float(b.y) + float(b.sobe), z)
		var n := Vector3.UP.lerp(Ilha.normal_mar(x, z), b.inc).normalized()
		b.eixo = (b.eixo as Vector3).lerp(n, 1.0 - exp(-dt * float(b.k))).normalized()
		var frente := Vector3(sin(b.rot + sin(t * 0.17) * 0.12), 0, cos(b.rot + sin(t * 0.17) * 0.12))
		var lado := (b.eixo as Vector3).cross(frente).normalized()
		no.basis = Basis(lado, b.eixo, lado.cross(b.eixo)).scaled_local(no.scale)
		if no == casco: # a borda nunca fica debaixo da crista: o casco se levanta com ela
			var falta := 0.0
			for q: Vector3 in [Vector3(-1.8, 0.80, 0.40), Vector3(-1.8, 0.80, -0.40), Vector3(-0.9, 0.62, 0.60), Vector3(-0.9, 0.62, -0.60), Vector3(0.2, 0.58, 0.68), Vector3(0.2, 0.58, -0.68), Vector3(1.0, 0.62, 0.52), Vector3(1.0, 0.62, -0.52), Vector3(1.8, 0.86, 0.0)]:
				var w := no.global_transform * q; falta = maxf(falta, Ilha.altura_mar(w.x, w.z) + 0.05 - (w.y - float(b.sobe)))
			b.sobe = lerpf(float(b.sobe), falta, 1.0 - exp(-dt * (12.0 if falta > float(b.sobe) else 3.5)))
