class_name Interagivel
extends StaticBody3D
## Coisa em que se aperta E. Se `segurar` > 0, a tecla precisa ficar apertada.

signal usado

var texto := "Usar"
var segurar := 0.0
var condicao := Callable()
var recusa := Callable() ## devolve o motivo quando ainda não dá ("" = dá)
var alcance := 0.0 ## distância máxima do olho (0 = a normal, 2,3 m)
var atras_nao := false ## true: não responde através de janela ou parede

static func criar(pai: Node3D, pos: Vector3, tamanho: Vector3, rotulo: String, acao: Callable, tempo := 0.0, quando := Callable()) -> Interagivel:
	var i := Interagivel.new()
	var c := CollisionShape3D.new(); var b := BoxShape3D.new()
	b.size = tamanho; c.shape = b
	i.add_child(c)
	i.collision_layer = 2; i.collision_mask = 0
	i.texto = rotulo; i.segurar = tempo; i.condicao = quando
	pai.add_child(i)
	i.position = pos
	if acao.is_valid(): i.usado.connect(acao)
	return i

func motivo() -> String: return recusa.call() if recusa.is_valid() else ""
func espera() -> float: return 0.0 if motivo() != "" else segurar
func pode() -> bool: return is_visible_in_tree() and (motivo() != "" or not condicao.is_valid() or condicao.call())
func usar() -> void:
	var m := motivo()
	if m != "": Ilha.aviso.emit(m)
	else: usado.emit()
