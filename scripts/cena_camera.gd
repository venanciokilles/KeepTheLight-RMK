class_name CenaCamera
extends Camera3D
## Câmera das cenas em que não se anda: presa a um ponto, mas quem joga ainda vira a cabeça, dentro de um limite.

var preso: Node3D ## o que carrega a câmera (barco, chão)
var pos := Vector3.ZERO ## no espaço de `preso`
var frente := 0.0 ## giro de repouso, em radianos, no espaço de `preso`
var inclina := 0.0 ## repouso para cima ou para baixo
var limite := Vector2(1.2, 0.7) ## quanto se vira para os lados e para cima
var solta := Vector2.ZERO ## para onde está olhando
var firme := 0.55 ## 1 = o horizonte não balança com o barco
var treme := 0.0
var _alvo := Vector2.ZERO
var _acaso := FastNoiseLite.new()

static func criar(pai: Node, em: Node3D, p: Vector3, giro: float, campo := 62.0) -> CenaCamera:
	var c := CenaCamera.new(); c.preso = em; c.pos = p; c.frente = giro; c.fov = campo; c.near = 0.04; c.far = 1500.0; pai.add_child(c); c._segue(1.0); c.make_current(); return c

func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventMouseMotion and current and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		var s: float = 0.0019 * float(Ilha.opcoes.sensibilidade); _alvo -= (e as InputEventMouseMotion).screen_relative * s; _alvo = _alvo.clamp(-limite, limite)

func virar(giro: float, alto: float) -> void: _alvo = Vector2(giro, alto).clamp(-limite, limite)

func _process(dt: float) -> void: _segue(dt)
func _segue(dt: float) -> void:
	if not is_instance_valid(preso) or not preso.is_inside_tree(): return
	solta = solta.lerp(_alvo, 1.0 - exp(-dt * 14.0)); var t := Ilha.tempo; var m := float(Ilha.opcoes.balanco); var b := preso.global_basis.orthonormalized(); var reto := Basis(Vector3.UP, atan2(b.z.x, b.z.z))
	var der := Vector3(_acaso.get_noise_1d(t * 22.0), _acaso.get_noise_1d(t * 19.0 + 80.0), _acaso.get_noise_1d(t * 15.0 + 160.0)) * (0.010 * m + treme)
	global_basis = b.slerp(reto, firme) * Basis.from_euler(Vector3(inclina + solta.y + der.x, frente + solta.x + der.y, der.z)); global_position = preso.global_transform * (pos + Vector3(0, sin(t * 1.3) * 0.006, 0) * m)
