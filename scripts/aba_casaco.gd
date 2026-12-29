extends MeshInstance3D
## A gola acompanha o ombro. O meio do pano e a barra têm inércia própria.
const N := 32
const H := 10
const LA := preload("res://materiais/mao_casaco.tres")
var _pontos := PackedVector3Array()
var _vel := PackedVector3Array()
var _indices := PackedInt32Array()
var _uv := PackedVector2Array()
var _cor := PackedColorArray()
var _giro := 0.0
var _tempo := 0.0

func _ready() -> void:
	mesh = ArrayMesh.new()
	for j in 2*H+2:
		var v := float(mini(j,2*H+1-j))/H
		for i in N+1:
			_uv.append(Vector2(float(i)/N*1.14, v*0.85))
			_cor.append(Color(0.5,0.0,0.6,0.95 if j <= H else 0.68))
			if j and i:
				var k := j*(N+1)+i
				for idx: int in [k-N-2,k-1,k,k-N-2,k,k-N-1]: _indices.append(idx)
	_vel.resize((N+1)*(H+1))

func mover(jg: Jogador, dt: float, fecha: float, aperto: float, fase: float) -> void:
	global_transform = jg.global_transform
	_tempo += dt
	var passo := minf(dt,0.033)
	var primeira := _pontos.is_empty()
	var curva := clampf(angle_difference(_giro,jg.rotation.y)/dt,-4.0,4.0) if not primeira else 0.0
	_giro = jg.rotation.y
	var vento := global_basis.inverse()*jg.velocity
	var vertices := PackedVector3Array()
	vertices.resize(_uv.size())
	for j in H+1:
		var v := float(j)/H
		var livre := 1.0-v
		for i in N+1:
			var u := float(i)/N
			var k := j*(N+1)+i
			# A abertura se propaga da costura até a ponta, de cima para baixo.
			var peso := smoothstep(0.05 + 0.24*u + 0.10*livre, 0.94, fecha)
			var a := -1.28 + 4.05*u
			var radial := Vector3(-cos(a),0,-sin(a))
			var r := 0.284 + 0.067*livre - 0.027*aperto*v
			r += (0.009+0.015*livre)*sin(31*u + 2*v + 0.6*sin(_tempo*2.2+u*7))
			var topo := 1.21 - 0.23*u + 0.05*aperto + 0.013*sin(fase*TAU+u*3)
			var alvo := Vector3(-0.205,lerpf(0.27,topo,v),-0.325) + radial*r
			var aberta := Vector3(-0.28-0.38*u, alvo.y - 0.25*u, 0.05-0.19*u)
			alvo = aberta.lerp(alvo,peso)
			var folga := livre*livre*u
			alvo += folga*(Vector3(curva*0.032,0.035*sin(_tempo*4+5*u),0)-vento.limit_length(4)*0.038)
			if primeira: _pontos.append(alvo)
			# Molas amortecidas. A barra demora mais a assentar que o tecido junto ao braço.
			var freq := lerpf(11.0,29.0,v)
			var d := _pontos[k]-alvo
			var impulso := (_vel[k]+freq*d)*passo
			var amort := exp(-freq*passo)
			_vel[k] = (_vel[k]-freq*impulso)*amort
			_pontos[k] = alvo + ((d+impulso)*amort).limit_length(0.18)
			var esp := radial*(0.005 + 0.006*v*v)
			vertices[k] = _pontos[k]+esp
			vertices[(2*H+1-j)*(N+1)+i] = _pontos[k]-esp
	var normais := PackedVector3Array()
	var tangentes := PackedFloat32Array()
	for j in 2*H+2:
		for i in N+1:
			var k := j*(N+1)+i
			var t := (vertices[k+int(i<N)]-vertices[k-int(i>0)]).normalized()
			var b := vertices[k+(N+1)*int(j<2*H+1)]-vertices[k-(N+1)*int(j>0)]
			normais.append(t.cross(b).normalized())
			tangentes.append_array(PackedFloat32Array([t.x,t.y,t.z,1.0 if j<=H else -1.0]))
	var dados := []
	dados.resize(Mesh.ARRAY_MAX)
	dados[Mesh.ARRAY_VERTEX] = vertices
	dados[Mesh.ARRAY_NORMAL] = normais
	dados[Mesh.ARRAY_TANGENT] = tangentes
	dados[Mesh.ARRAY_TEX_UV] = _uv
	dados[Mesh.ARRAY_COLOR] = _cor
	dados[Mesh.ARRAY_INDEX] = _indices
	var pano := mesh as ArrayMesh
	pano.clear_surfaces()
	pano.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,dados)
	pano.surface_set_material(0,LA)
