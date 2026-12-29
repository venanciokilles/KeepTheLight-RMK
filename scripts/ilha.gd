extends Node
## Estado da noite: em que ponto da história estamos, o que já pode ser descoberto,
## a força da tempestade, a energia da ilha e as contas do relevo e do mar.

signal capitulo_mudou(capitulo: int)
signal marco_atingido(nome: StringName)
signal objetivo_mudou(texto: String)
signal aviso(texto: String)

const LADO := 320.0
const N := 401
const PASSO := LADO / (N - 1)

## Tempestade por cena do roteiro. A caminhada com a June (11) é a trégua; a escolha (12) é o auge.
const TEMPESTADE := {1: 0.10, 2: 0.10, 3: 0.14, 4: 0.20, 5: 0.27, 6: 0.36, 7: 0.52, 8: 0.56, 9: 0.62, 10: 0.66, 11: 0.12, 12: 1.0}

## Cada descoberta só existe no mundo depois do seu marco. Quem monta a cena pergunta liberado().
const LIBERA := {
	&"bolsa": &"cap2", &"radio_casa": &"cap3", &"galao": &"cap4", &"lata_june": &"cap4",
	&"gerador": &"galao_na_mao", &"desenho_june": &"cap6", &"fita_farol": &"cap6", &"interruptor": &"gerador_ligado",
	&"figura": &"procurar_figura", &"capa": &"viu_figura", &"fita_galpao": &"perseguicao1", &"pell": &"cap8",
	&"chave": &"fita_pell", &"casa_sirene": &"chave_na_mao", &"lanterna_velha": &"casa_sirene_aberta", &"june": &"casa_sirene_aberta", &"fita_final": &"cap12", &"alavanca": &"escolha",
}

## As mesmas ondas de shaders/ondas.gdshaderinc: direção xz, comprimento, amplitude.
const ONDAS: Array[Vector4] = [
	Vector4(0.50, -0.866, 62.0, 1.00), Vector4(0.75, -0.661, 41.0, 0.62), Vector4(0.20, -0.980, 29.0, 0.42), Vector4(0.94, -0.341, 19.0, 0.27),
	Vector4(-0.24, -0.971, 13.0, 0.17), Vector4(0.60, -0.800, 8.3, 0.10), Vector4(0.98, 0.199, 5.1, 0.055), Vector4(0.0, -1.0, 3.3, 0.032)]

var alturas: PackedFloat32Array
var tex_alturas: ImageTexture
var superficies: Image
var tex_superficies: ImageTexture

var capitulo := 2
var marcos := {}
var objetivo := ""
var tempestade := 0.10 ## valor atual, anda devagar até o alvo
var tempestade_alvo := 0.10
var tempo := 0.0
var mar_forca := 0.6
var neve := 0.34 ## 0..1, o quanto já assentou; cresce com a tempestade
var energia := false ## gerador ligado
var rede := 1.0 ## 0..1, oscila quando a tempestade derruba a tensão
var perigo := 0.0 ## proximidade da criatura (etapas seguintes)

var opcoes := {"sensibilidade": 1.0, "volume": 0.9, "brilho": 1.0, "balanco": 1.0, "reduzir_clarao": false, "tela_cheia": false, "legendas": true, "idioma": "pt"}

var _ruido := FastNoiseLite.new()
var _queda := 0.0
var _cheia := false

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_volta = FileAccess.get_file_as_bytes("res://mundo/volta.bin")
	alturas = FileAccess.get_file_as_bytes("res://mundo/alturas.bin").to_float32_array()
	tex_alturas = ImageTexture.create_from_image(Image.create_from_data(N, N, false, Image.FORMAT_RF, alturas.to_byte_array()))
	superficies = Image.new()
	superficies.load_png_from_buffer(FileAccess.get_file_as_bytes("res://mundo/superficies.bin"))
	superficies.convert(Image.FORMAT_RGBA8)
	var com_mip: Image = superficies.duplicate()
	com_mip.generate_mipmaps()
	tex_superficies = ImageTexture.create_from_image(com_mip)
	_ruido.frequency = 0.9
	opcoes.idioma = "pt" if OS.get_locale_language() == "pt" else "en"
	var tr_en := Translation.new(); tr_en.locale = "en"; var tx: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://mundo/textos.json"))
	for k: String in tx: tr_en.add_message(k, tx[k])
	TranslationServer.add_translation(tr_en)
	carregar_opcoes()

func _process(dt: float) -> void:
	if get_tree().paused: return
	tempo += dt
	tempestade = move_toward(tempestade, tempestade_alvo, dt * 0.02)
	mar_forca = lerpf(0.50, 1.55, tempestade)
	# a rede elétrica sofre com o vento: quedas curtas, mais fundas no auge
	_queda = maxf(_queda - dt * 1.4, 0.0)
	var n := _ruido.get_noise_1d(tempo * 6.0) * 0.5 + 0.5
	var falha := smoothstep(0.80 - tempestade * 0.38, 0.92, n) * smoothstep(0.30, 1.0, tempestade)
	rede = clampf(1.0 - falha * 0.9 - _queda, 0.0, 1.0) * (0.96 + 0.04 * sin(tempo * 47.0))
	RenderingServer.global_shader_parameter_set("tempo_mar", tempo)
	RenderingServer.global_shader_parameter_set("mar_forca", mar_forca)
	neve = lerpf(0.32, 0.92, smoothstep(0.08, 0.95, tempestade)) if neve_fixa < 0.0 else neve_fixa; RenderingServer.global_shader_parameter_set("neve", neve)
	RenderingServer.global_shader_parameter_set("tempestade", tempestade)
	RenderingServer.global_shader_parameter_set("vento", lerpf(0.65, 2.0, tempestade))
	RenderingServer.global_shader_parameter_set("umidade", lerpf(0.72, 1.0, smoothstep(0.1, 0.6, tempestade)) if neve_fixa < 0.0 else 0.12)

## Raio perto: derruba a tensão por um instante.
func abalar_rede(forca: float) -> void: _queda = maxf(_queda, forca)

# ------------------------------------------------------------------ história
func definir_capitulo(c: int, imediato := false) -> void:
	capitulo = c
	for i in range(1, c + 1): marcos[StringName("cap%d" % i)] = true
	tempestade_alvo = TEMPESTADE.get(c, 0.3)
	if imediato: tempestade = tempestade_alvo
	capitulo_mudou.emit(c)

func marcar(nome: StringName) -> void:
	if marcos.has(nome): return
	marcos[nome] = true
	marco_atingido.emit(nome)

## O texto na língua escolhida. Tudo que é escrito no jogo existe nas duas.
func lg(d: Dictionary) -> String: return d.get(opcoes.idioma, d.pt)

# ------------------------------------------------------------------ noite guardada
## Guarda no começo de cada cena: capítulo, o que já aconteceu fora do caminho e o que foi lido. Os finais vistos ficam para sempre.
const NOITE := "user://noite.cfg"
var guarda := true ## os testes não mexem na noite de quem joga
var neve_fixa := -1.0 ## nas memórias não há neve
var finais: Array = []
var guardada := {} ## a última noite em aberto ({} = nenhuma)
func gravar_noite(extra := {}) -> void:
	guardada = {"cap": capitulo, "marcos": marcos.keys().map(func(k: StringName) -> String: return String(k))}; guardada.merge(extra); _escreve()
func esquecer_noite() -> void: guardada = {}; _escreve()
func ver_final(n: int) -> void: if not finais.has(n): finais.append(n); finais.sort()
func _escreve() -> void:
	if not guarda: return
	var c := ConfigFile.new(); c.set_value("noite", "guardada", guardada); c.set_value("noite", "finais", finais); c.save(NOITE)
func ler_noite() -> void:
	var c := ConfigFile.new(); if c.load(NOITE) != OK: return
	var g: Variant = c.get_value("noite", "guardada", {}); var f: Variant = c.get_value("noite", "finais", [])
	guardada = g if g is Dictionary and int((g as Dictionary).get("cap", 0)) in range(1, 13) else {}; finais = (f as Array).filter(func(x: Variant) -> bool: return x in [1, 2, 3]) if f is Array else []

## Noite nova: nada aconteceu ainda.
func zerar() -> void:
	neve_fixa = -1.0; marcos.clear(); capitulo = 2; objetivo = ""; energia = false; perigo = 0.0; rede = 1.0; tempestade = 0.10; tempestade_alvo = 0.10; _queda = 0.0

func tem(nome: StringName) -> bool: return marcos.has(nome)
func liberado(coisa: StringName) -> bool: return not LIBERA.has(coisa) or marcos.has(LIBERA[coisa])

func dar_objetivo(texto: String) -> void:
	objetivo = texto
	objetivo_mudou.emit(texto)

# ------------------------------------------------------------------ relevo e mar
func altura(x: float, z: float) -> float:
	var u := (x / LADO + 0.5) * (N - 1); var v := (z / LADO + 0.5) * (N - 1)
	if u < 0.0 or v < 0.0 or u >= N - 1 or v >= N - 1: return -15.0
	var i := int(u); var j := int(v); var fu := u - i; var fv := v - j; var a := j * N + i
	return lerpf(lerpf(alturas[a], alturas[a + 1], fu), lerpf(alturas[a + N], alturas[a + N + 1], fu), fv)

## A mesma conta de manchas de neve dos shaders, para saber se o pé afunda. 0 = chão limpo, 1 = coberto.
func neve_em(p: Vector3, terreno: bool, n := Vector3.UP) -> float:
	if _mancha == null: _mancha = (load("res://texturas/mascara.png") as Texture2D).get_image(); _mancha.decompress(); _mancha.resize(256, 256, Image.INTERPOLATE_LANCZOS)
	var m := func(x: float, z: float) -> Color: return _mancha.get_pixel(posmod(int(floorf(x * 256.0)), 256), posmod(int(floorf(z * 256.0)), 256))
	var q := 0.0; var c := 1.0
	if terreno:
		var a: Color = m.call(p.x * 0.021, p.z * 0.021); var b: Color = m.call(p.x * 0.23, p.z * 0.23); q = a.r * 0.42 + b.r * 0.33 + b.g * 0.25 - superficie(p.x, p.z).r * 0.08; c = smoothstep(0.72, 0.90, n.y) * smoothstep(1.9, 3.4, p.y + a.g)
	else: var a: Color = m.call(p.x * 0.11, p.z * 0.11); var b: Color = m.call(p.x * 0.47 + 0.3, p.z * 0.47 + 0.3); q = b.r * 0.42 + a.r * 0.38 + b.g * 0.20; c = smoothstep(0.40, 0.75, n.y)
	return smoothstep(0.93 - neve, 1.10 - neve, q) * c
var _mancha: Image

## Chão de onde não se volta a pé (mar fundo, pé de barranco). Calculado em arte/python/sem_volta.py.
func sem_volta(x: float, z: float) -> bool:
	var i := int(roundf((x / LADO + 0.5) * (N - 1))); var j := int(roundf((z / LADO + 0.5) * (N - 1)))
	return i < 0 or j < 0 or i >= N or j >= N or _volta[j * N + i] == 0
var _volta: PackedByteArray

func superficie(x: float, z: float) -> Color:
	var t := superficies.get_width()
	return superficies.get_pixel(clampi(int((x / LADO + 0.5) * t), 0, t - 1), clampi(int((z / LADO + 0.5) * t), 0, t - 1))

func _desloca(p: Vector2, at: float) -> Vector3:
	var d := Vector3.ZERO
	for o in ONDAS:
		var k := TAU / o.z; var f := k * (o.x * p.x + o.y * p.y) - sqrt(9.8 * k) * tempo; var a := o.w * at
		d += Vector3(-o.x * a * 0.72 * sin(f), a * cos(f), -o.y * a * 0.72 * sin(f))
	return d

func altura_mar(x: float, z: float) -> float:
	var fundo := -altura(x, z); var at := lerpf(0.10, 1.0, smoothstep(2.5, 14.0, fundo)) * mar_forca
	var p := Vector2(x, z); var d := Vector3.ZERO
	for i in 3:
		d = _desloca(p, at)
		p = Vector2(x - d.x, z - d.z)
	return d.y

func normal_mar(x: float, z: float, e := 1.2) -> Vector3:
	return Vector3(altura_mar(x - e, z) - altura_mar(x + e, z), 2.0 * e, altura_mar(x, z - e) - altura_mar(x, z + e)).normalized()

# ------------------------------------------------------------------ opções
func carregar_opcoes() -> void:
	var c := ConfigFile.new()
	if c.load("user://opcoes.cfg") == OK:
		for k in opcoes: opcoes[k] = c.get_value("opcoes", k, opcoes[k])
	aplicar_opcoes()

func salvar_opcoes() -> void:
	var c := ConfigFile.new()
	for k in opcoes: c.set_value("opcoes", k, opcoes[k])
	c.save("user://opcoes.cfg")
	aplicar_opcoes()

func aplicar_opcoes() -> void:
	if TranslationServer.get_locale() != opcoes.idioma: TranslationServer.set_locale(opcoes.idioma)
	AudioServer.set_bus_volume_db(0, linear_to_db(maxf(opcoes.volume, 0.0001)))
	if opcoes.tela_cheia != _cheia and DisplayServer.get_name() != "headless" and not OS.get_cmdline_user_args().has("foto"):
		_cheia = opcoes.tela_cheia; DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN if opcoes.tela_cheia else DisplayServer.WINDOW_MODE_WINDOWED)
