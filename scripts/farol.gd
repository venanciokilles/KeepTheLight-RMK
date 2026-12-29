class_name Farol
extends Node3D
## A lâmpada de Carrow Rock: lente girando, dois fachos na neblina e uma pausa apontando para a cerca branca do oeste.

const ALTURA := 22.4
const VOLTA := 26.0
const PAUSA := 5.0

var acesa := false
var forca := 0.0
var queima := 0.0 ## 0 normal, 1 queima total (final 1)
var direcao := 0.0 ## para onde o facho A aponta, em radianos (0 = +Z)
var _lente: Node3D
var _luzes: Array[SpotLight3D] = []
var _cones: Array[MeshInstance3D] = []
var _sala := OmniLight3D.new()
var _mat: ShaderMaterial
var _vidros: MeshInstance3D
var _som := AudioStreamPlayer3D.new()
var segura := false ## o facho para em cima do alvo enquanto alguém fala dele
var _parado := 0.0
var _descansa := 0.0
var _alvo := Vector3.ZERO
var _incl := -9.0

func montar(alvo: Vector3) -> void:
	_alvo = alvo
	_lente = load("res://modelos/lente.glb").instantiate()
	add_child(_lente); _lente.position = Vector3(0, ALTURA + 0.7, 0)
	_vidros = _lente.find_child("lente_vidro*", true, false)
	_mat = load("res://materiais/facho.tres").duplicate()
	for i in 2:
		var eixo := Node3D.new(); eixo.name = "Facho%d" % i; add_child(eixo); eixo.position = Vector3(0, ALTURA + 1.6, 0)
		var l := SpotLight3D.new()
		l.light_color = Color(1.0, 0.80, 0.52); l.spot_range = 230.0; l.spot_angle = 9.0; l.spot_angle_attenuation = 0.7; l.spot_attenuation = 0.35
		l.shadow_enabled = true; l.shadow_bias = 0.15; l.shadow_normal_bias = 2.0; l.light_volumetric_fog_energy = 0.10; l.light_size = 0.2
		l.position = Vector3(0, 0, -5.2) # fora da galeria, para o parapeito não cortar o facho
		eixo.add_child(l); _luzes.append(l)
		var c := MeshInstance3D.new(); c.mesh = _cone(0.42, 11.5, 175.0); c.material_override = _mat; c.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		c.position.z = -0.9
		eixo.add_child(c); _cones.append(c)
	_sala.position = Vector3(0, ALTURA + 1.7, 0); _sala.omni_range = 9.0; _sala.light_color = Color(1.0, 0.74, 0.42); _sala.shadow_enabled = false; add_child(_sala)
	_som.stream = load("res://sons/farol_motor.ogg"); _som.stream.loop = true; _som.position = Vector3(0, ALTURA + 1, 0); _som.max_distance = 28.0; _som.unit_size = 3.0; _som.bus = "Mundo"; add_child(_som)
	direcao = PI
	_aplicar()

func _cone(r0: float, r1: float, comp: float) -> ArrayMesh:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var lados := 40; var aneis := 14
	for j in aneis + 1:
		var t := pow(float(j) / aneis, 1.8); var r := lerpf(r0, r1, t)
		for i in lados + 1:
			var a := TAU * i / lados; var d := Vector3(cos(a), sin(a), 0)
			st.set_normal((d + Vector3(0, 0, (r1 - r0) / comp)).normalized()); st.set_uv(Vector2(float(i) / lados, t)); st.add_vertex(d * r + Vector3(0, 0, -comp * t))
	for j in aneis:
		for i in lados:
			var a := j * (lados + 1) + i
			for k: int in [a, a + lados + 1, a + 1, a + 1, a + lados + 1, a + lados + 2]: st.add_index(k)
	return st.commit()

func ligar(sim := true) -> void:
	acesa = sim
	if sim: _som.play()
	else: _som.stop()

## Onde o facho descansa a cada volta: a cerca da descida ou, enquanto ela está lá, a figura na praia.
func mirar(p: Vector3) -> void:
	_alvo = p; var d := p - (global_position + Vector3(0, ALTURA + 1.6, 0)); _baixo = maxf(-25.0, -rad_to_deg(atan2(-d.y, Vector2(d.x, d.z).length())))
var _baixo := -25.0

func angulo_cerca() -> float:
	var d := _alvo - global_position
	return atan2(d.x, d.z)

func _process(dt: float) -> void:
	var quer := (1.0 if acesa else 0.0) * lerpf(Ilha.rede, 1.0, queima)
	forca = move_toward(forca, quer, dt * (0.45 if quer > forca and forca < 0.3 else 6.0)) if quer > 0 else move_toward(forca, 0.0, dt * 1.5)
	if acesa:
		var vel := TAU / VOLTA * lerpf(1.0, 1.7, smoothstep(0.7, 1.0, Ilha.tempestade)); var baixa := 0.0; _descansa -= dt
		var falta := absf(wrapf(direcao - angulo_cerca(), -PI, PI)); var falta2 := absf(wrapf(direcao + PI - angulo_cerca(), -PI, PI)); var f := minf(falta, falta2)
		baixa = smoothstep(0.5, 0.05, f)
		vel *= lerpf(1.0, 0.25, baixa)
		if f < 0.02 and _descansa <= 0.0: _parado = PAUSA; _descansa = PAUSA + 4.0
		if _parado > 0.0: _parado -= dt; vel = 0.0
		if segura and f < 0.06: vel = 0.0
		direcao = wrapf(direcao + vel * dt, -PI, PI)
		_incl = lerpf(_incl, lerpf(-9.0, _baixo, baixa), 1.0 - exp(-dt * 1.6))
	_aplicar()

func _aplicar() -> void:
	_lente.rotation.y = direcao
	var perto_a := absf(wrapf(direcao - angulo_cerca(), -PI, PI)) < PI / 2
	for i in 2:
		var e: Node3D = _luzes[i].get_parent(); var inc := _incl if (i == 0) == perto_a else -9.0
		e.rotation = Vector3(deg_to_rad(inc), direcao + PI + i * PI, 0)
		_luzes[i].light_energy = forca * lerpf(34.0, 260.0, queima); _luzes[i].visible = forca > 0.01
		_cones[i].visible = forca > 0.01
	_mat.set_shader_parameter("forca", forca * lerpf(0.30, 1.4, queima) * lerpf(1.0, 1.35, Ilha.tempestade))
	_sala.light_energy = forca * lerpf(1.6, 9.0, queima); _sala.visible = forca > 0.01
	if _vidros: _vidros.set_instance_shader_parameter("ligado", forca)

## O facho está passando por este ponto?
func ilumina(p: Vector3) -> bool:
	if forca < 0.3: return false
	var d := p - (global_position + Vector3(0, ALTURA + 1.6, 0)); var a := atan2(d.x, d.z)
	return absf(wrapf(direcao - a, -PI, PI)) < 0.16 or absf(wrapf(direcao + PI - a, -PI, PI)) < 0.16
