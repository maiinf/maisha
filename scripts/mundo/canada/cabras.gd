extends Node2D
## LAS CABRAS DE MBUZI (doce, y una negra: Tumbo). Se han escapado del corral y andan por el prado de la cañada: hay
## que PASTOREARLAS.
##   - Huyen de Maisha: si te pones detrás y andas despacio, van delante de ti y se arrastran unas a otras.
##   - Si corres, das un golpe o usas el Latido, la peña lo repite: se asustan más y cada una tira por su lado.
##   - Cerca del corral oyen a Mbuzi y entran solas (marca «cabra/<n>», así que se puede hacer a ratos).
##   - TUMBO, la última, hace lo contrario: si la miras se planta y si la persigues se va. Si le das la espalda, te sigue.
## Con las doce dentro queda la marca «cabras_dentro». («mbuzi_cencerros» = encargo hecho: se llama así desde que lo que
## había que buscar eran sus cencerros, y las partidas guardadas ya la llevan.)
## Dibujo: arte/mundos/raiz/canada/cabras.png (herramientas/pintar_canada.py): una fila por pelaje (la 4.ª, Tumbo) y en
## cada una 0 pastando, 1-4 andando, 5 mirando. No se vuelven grises con la cañada: hay que verlas bien.

const TEXTURA := preload("res://arte/mundos/raiz/canada/cabras.png")
const REGION := preload("res://scripts/mundo/region.gd")
const CORRAL := preload("res://scripts/mundo/canada/corral.gd")
const CASA := Rect2(576, 86, 234, 70)     # la casa y el corral: por ahí no pasan (se entra por el portillo)
const PRADO := Rect2i(24, 8, 52, 17)      # de donde no salen (en casillas)
const TUMBO := 11
const SUSTO_CERCA := 34.0                 # a qué distancia les asusta Maisha sin moverse, andando y corriendo
const SUSTO_ANDANDO := 58.0
const SUSTO_CORRIENDO := 92.0
const SUSTO_RUIDO := 130.0                # un golpe o el Latido
const PASO_HUIDA := 64.0                  # (Maisha anda a 70 y corre a 115)
const PASO_ESPANTADA := 105.0
const OYE_A_MBUZI := 96.0                 # desde aquí ya se acercan solas al corral
const ENTRA := 30.0

var casillas: Array[Vector2] = []         # en cuál empieza cada una
var entrada := CORRAL.ENTRADA
var filas: PackedStringArray = []

var _cabras: Array[Dictionary] = []
var _tiempo := 0.0
var _con_ruido := false


func _ready() -> void:
	y_sort_enabled = true                                         # (se ordenan entre ellas)
	for i in casillas.size():
		var s := Sprite2D.new()
		s.texture = TEXTURA
		s.hframes = 6
		s.vframes = 4
		s.centered = false
		s.offset = Vector2(-15, -24)
		add_child(s)
		var dentro := Estado.tiene("mbuzi_cencerros") or Estado.tiene("cabra/%d" % i)
		var pos := _en_corral(i) if dentro else casillas[i] * 16.0 + Vector2(8, 12)
		if not dentro and (i != TUMBO or Estado.tiene("cabras_once")):         # (a las de este grupo apunta la flecha de la misión)
			s.add_to_group("cabras_sueltas")
		_cabras.append({"s": s, "i": i, "pos": pos, "meta": pos, "origen": pos, "vel": Vector2.ZERO, "dentro": dentro,
			"pose": 0, "espera": randf_range(0.5, 3.0), "mira": 1.0 if i % 2 == 0 else -1.0, "susto": 0.0, "espantada": 0.0,
			"huye": Vector2.ZERO})


func dentro() -> int:
	return _cabras.filter(func(c: Dictionary) -> bool: return c["dentro"]).size()


func _en_corral(i: int) -> Vector2:
	return CORRAL.DENTRO.position + Vector2(_azar(i * 7, 3) * CORRAL.DENTRO.size.x, _azar(3, i * 11) * CORRAL.DENTRO.size.y)


func _process(delta: float) -> void:
	_tiempo += delta
	var maisha := get_tree().get_first_node_in_group("maisha") as CharacterBody2D
	if maisha == null:
		return
	var ruido: bool = maisha.get("_golpeando") or float(maisha.get("_espera_latido")) > 0.0
	var pastoreo := Estado.tiene("encargo_mbuzi")
	for c in _cabras:
		if c["dentro"]:
			_pastar(c, delta, 45.0)
		elif c["i"] == TUMBO:
			_tumbo(c, maisha, pastoreo, delta)
		else:
			_suelta(c, maisha, ruido and not _con_ruido, pastoreo, delta)
		var s: Sprite2D = c["s"]
		s.position = (c["pos"] as Vector2).round()
		s.flip_h = c["mira"] < 0.0
		s.frame = int(c["pose"]) + (3 if c["i"] == TUMBO else int(c["i"]) % 3) * 6
	_con_ruido = ruido


## Una cabra del rebaño: huye de Maisha, sin separarse de las de al lado
func _suelta(c: Dictionary, maisha: CharacterBody2D, ruido: bool, pastoreo: bool, delta: float) -> void:
	var pos: Vector2 = c["pos"]
	var de_maisha := pos - maisha.global_position
	var radio := SUSTO_CERCA
	if pastoreo and maisha.velocity.length() > 5.0:
		radio = SUSTO_CORRIENDO if maisha.get("corriendo") else SUSTO_ANDANDO
	if ruido and de_maisha.length() < SUSTO_RUIDO:
		c["espantada"] = 1.1
		c["huye"] = de_maisha.normalized().rotated(randf_range(-1.0, 1.0))
		Sonido.efecto("balido", 0.0, pos, 0.15)
	c["espantada"] -= delta
	c["susto"] -= delta
	if de_maisha.length() < radio:
		if c["susto"] <= 0.0 and randf() < 0.3:
			Sonido.efecto("balido", -4.0, pos, 0.15)
		c["susto"] = 0.5
		if c["espantada"] <= 0.0:
			c["huye"] = de_maisha.normalized()
	var a_entrada := entrada - pos
	if pastoreo and a_entrada.length() < ENTRA:
		_entra(c)
		return
	if c["susto"] <= 0.0 and c["espantada"] <= 0.0:
		var contagio := _contagio(c)
		if contagio == Vector2.ZERO:
			c["vel"] = Vector2.ZERO
			if pastoreo and a_entrada.length() < OYE_A_MBUZI:
				_andar(c, a_entrada.normalized(), 30.0, delta)
			else:
				_pastar(c, delta, 14.0 if pastoreo else 40.0)
			return
		c["huye"] = contagio
	var rumbo: Vector2 = c["huye"]
	var centro := Vector2.ZERO
	var cerca := 0
	for o in _cabras:
		if o == c or o["dentro"] or o["i"] == TUMBO:
			continue
		var d: Vector2 = pos - o["pos"]
		if d.length() < 18.0:
			rumbo += d.normalized() * 0.5
		elif d.length() < 84.0:
			centro += o["pos"]
			cerca += 1
	if cerca > 0 and c["espantada"] <= 0.0:
		rumbo += (centro / cerca - pos).limit_length(40.0) / 40.0 * 0.45
	if pastoreo and a_entrada.length() < OYE_A_MBUZI:
		rumbo += a_entrada.normalized() * 0.8
	_andar(c, rumbo.normalized(), PASO_ESPANTADA if c["espantada"] > 0.0 or maisha.get("corriendo") else PASO_HUIDA, delta)


## Si una de al lado huye de Maisha, van detrás de ella
func _contagio(c: Dictionary) -> Vector2:
	for o in _cabras:
		if o != c and not o["dentro"] and o["i"] != TUMBO and o["susto"] > 0.0 and (o["pos"] as Vector2).distance_to(c["pos"]) < 36.0:
			return o["huye"]
	return Vector2.ZERO


## Tumbo: hasta que no están las otras once, solo mira. Después, sigue a quien no le hace caso
func _tumbo(c: Dictionary, maisha: CharacterBody2D, pastoreo: bool, delta: float) -> void:
	var pos: Vector2 = c["pos"]
	var de_maisha := pos - maisha.global_position
	var lejos := de_maisha.length()
	var la_mira: bool = (maisha.call("direccion_mirada") as Vector2).dot(de_maisha.normalized()) > 0.35
	c["susto"] -= delta
	if lejos < SUSTO_CERCA and la_mira and c["susto"] <= 0.0:
		c["susto"] = 0.9
		# por donde peor venga: lejos de Maisha y lejos del corral
		c["huye"] = (de_maisha.normalized() + (pos - entrada).normalized() * 0.8).normalized()
		Sonido.efecto("balido", 0.0, pos, 0.05)
	if c["susto"] > 0.0:
		_andar(c, c["huye"], PASO_ESPANTADA, delta)
		return
	var sola := pastoreo and Estado.tiene("cabras_once")
	if sola and pos.distance_to(entrada) < ENTRA + 30.0 and maisha.global_position.distance_to(entrada) < 90.0:
		_entra(c)
	elif sola and not la_mira and lejos > 26.0 and lejos < 260.0:
		_andar(c, -de_maisha.normalized(), minf(66.0, lejos * 1.6), delta)
	else:
		c["vel"] = Vector2.ZERO
		c["pose"] = 5 if lejos < 200.0 else 0                         # se planta y te mira
		c["mira"] = -signf(de_maisha.x) if absf(de_maisha.x) > 2.0 else c["mira"]


func _entra(c: Dictionary) -> void:
	c["dentro"] = true
	c["meta"] = Vector2(entrada.x, CORRAL.DENTRO.end.y)             # primero, el portillo; luego, a su sitio
	c["pasa"] = true
	(c["s"] as Sprite2D).remove_from_group("cabras_sueltas")
	Sonido.efecto("cencerro", -4.0, c["pos"], 0.12)
	Estado.marcar("cabra/%d" % c["i"])
	var n := dentro()
	var hud := get_tree().get_first_node_in_group("hud")
	if hud:
		hud.mostrar_mensaje("Solo falta Tumbo" if n == TUMBO else ("¡Las doce en el corral!" if n > TUMBO else "Cabras en el corral: %d de 12" % n))
	if n == TUMBO:
		Estado.marcar("cabras_once")
		var tumbo: Dictionary = _cabras[TUMBO]
		(tumbo["s"] as Sprite2D).add_to_group("cabras_sueltas")
		tumbo["susto"] = 1.8                                          # se ve sola y sale corriendo, lejos del corral
		tumbo["huye"] = (Vector2(944, 232) - (tumbo["pos"] as Vector2)).normalized()
	elif n > TUMBO:
		Estado.marcar("cabras_dentro")


## Da un paso hacia «rumbo»; si por ahí no se puede, por donde más se le parezca
func _andar(c: Dictionary, rumbo: Vector2, rapidez: float, delta: float) -> void:
	var pos: Vector2 = c["pos"]
	var mejor := Vector2.ZERO
	var nota := -INF
	for k in 16:
		var d := Vector2.from_angle(TAU * k / 16.0)
		if not _se_puede(pos + d * 7.0) or not _se_puede(pos + d * 15.0):
			continue
		var n := d.dot(rumbo) + 0.25 * d.dot((c["vel"] as Vector2).normalized())      # (sin dudar entre dos lados)
		if n > nota:
			nota = n
			mejor = d
	c["vel"] = (c["vel"] as Vector2).lerp(mejor * rapidez, minf(1.0, 9.0 * delta))
	var paso: Vector2 = c["vel"] * delta
	for p in [paso, Vector2(paso.x, 0), Vector2(0, paso.y)]:                          # (en una esquina, resbala por el borde)
		if _se_puede(pos + p) or not _se_puede(pos):
			c["pos"] = pos + p
			break
	c["meta"] = c["pos"]
	if absf(c["vel"].x) > 6.0:
		c["mira"] = signf(c["vel"].x)
	c["pose"] = 1 + int(_tiempo * (14.0 if rapidez > 50.0 else 8.0)) % 4


func _se_puede(p: Vector2) -> bool:
	var q := Vector2i((p / 16.0).floor())
	if not PRADO.has_point(q) or CASA.has_point(p):
		return false
	var letra := filas[q.y][q.x]
	return not REGION.FIJOS.has(letra) and not letra in "0~{}"


## Tranquila: pasta, da unos pasos y levanta la cabeza (en el corral o suelta)
func _pastar(c: Dictionary, delta: float, rapidez: float) -> void:
	var pos: Vector2 = c["pos"]
	var meta: Vector2 = c["meta"]
	if pos.distance_to(meta) > 1.0:
		c["mira"] = signf(meta.x - pos.x) if absf(meta.x - pos.x) > 0.5 else c["mira"]
		c["pose"] = 1 + int(_tiempo * 9.0) % 4
		if c["dentro"]:
			c["pos"] = pos.move_toward(meta, rapidez * delta)
		else:
			_andar(c, pos.direction_to(meta), minf(rapidez, pos.distance_to(meta) * 3.0), delta)
			c["meta"] = meta if c["espera"] > -4.0 else c["pos"]       # (si no llega, lo deja)
			c["espera"] -= delta
		return
	if c.get("pasa", false):
		c["pasa"] = false
		c["meta"] = _en_corral(c["i"])
		return
	c["espera"] -= delta
	if c["espera"] > 0.0:
		return
	c["espera"] = randf_range(1.5, 4.5)
	var r := randf()
	if r < 0.45:
		c["pose"] = 0                                 # pasta
	elif r < 0.7:
		c["pose"] = 5                                 # levanta la cabeza
	elif c["dentro"]:
		c["meta"] = (pos + Vector2(randf_range(-14, 14), randf_range(-6, 6))).clamp(CORRAL.DENTRO.position, CORRAL.DENTRO.end)
	else:
		# antes de hablar con Mbuzi vuelven a su sitio; después, donde las dejes
		var cerca: Vector2 = pos if Estado.tiene("encargo_mbuzi") else c["origen"]
		var a := cerca + Vector2(randf_range(-20, 20), randf_range(-12, 12))
		c["meta"] = a if _se_puede(a) else pos


static func _azar(x: int, y: int) -> float:
	var h := int(x) * 374761393 + int(y) * 668265263
	h = (h ^ (h >> 13)) * 1274126177
	h = h ^ (h >> 16)
	return float(h & 0xFFFF) / 65535.0
