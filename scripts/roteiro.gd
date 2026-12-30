class_name Roteiro
extends RoteiroAto4
## A noite inteira, uma cena depois da outra. Morrer, voltar ao menu ou carregar joga este nó fora e cria outro.

const LUGAR := {2: [Vector3(0.2, 1.80, 138.0), 0.0], 3: [Vector3(0.2, 1.80, 135.0), 0.0], 4: [Vector3(21.2, 10.2, 62.9), 1.6], 5: [Vector3(-18.95, 2.9, 104.0), 0.0], 6: [Vector3(-14.6, 15.2, 33.2), -1.5], 7: [Vector3(4.0, 21.8, 0.6), PI], 8: [Vector3(-17.0, 14.95, 33.6), 0.0], 9: [Vector3(71.5, 14.6, -3.5), -0.75], 10: [Vector3(80.0, 13.0, -10.0), 0.9], 11: [Vector3(-2.3, 11.0, -83.0), PI], 12: [Vector3(4.6, 44.15, -9.6), 0.6]}

func comecar(n: int) -> void:
	preparar(n); if LUGAR.has(n): colocar(LUGAR[n][0], LUGAR[n][1])
	prende = false; mundo.achados.achou.connect(_achou); _da_mesa = n >= 4; add_child(Reacoes.new()); if n < 12: fita_muda()
	_noite(n)

func _noite(n: int) -> void:
	for c in range(n, 13):
		if c > 1: _guarda(c)
		await call("cena_%d" % c); j.mortes = 0; j.volta_em = ""; if c >= 2 and c < 12 and c + 1 > Ilha.capitulo: Ilha.definir_capitulo(c + 1)

func _achou(_id: String) -> void: _guarda(Ilha.capitulo)
func _guarda(c: int) -> void:
	Ilha.capitulo = maxi(c, Ilha.capitulo); Ilha.gravar_noite({"cena": c, "volta": j.volta_em, "lidos": mundo.achados.encontrados.duplicate(), "ditas": Voz.ditas.keys()})
