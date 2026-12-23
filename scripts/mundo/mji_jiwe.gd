extends "res://scripts/mundo/escena_mundo.gd"
## MJI-JIWE, LA CIUDAD DEL CRÁTER (Asterhaul): un anfiteatro de tres terrazas tallado en el cráter. Se llega por la
## Puerta del Cráter del Desfiladero del Meteorito (suroeste). Las forjas están frías y los artesanos, en gris.
##   - MHUNZI, la maestra fundidora, ante su GRAN FORJA (norte): cuenta lo que pasó, despierta el ARTE DE LA
##     TIERRA («arte_tierra») y da el MAPA DE ASTERHAUL («mapa_asterhaul»). MAUTI anda cerca.
##   - LOS ARTESANOS EN GRIS (sigilia/escriba.gd con «_gris» y «_pulso»): a cada uno se le devuelve el pulso con una
##     ESQUIRLA DE ESTRELLA cualquiera (hay dos escondidas en la ciudad). Por cada pulso despierta un YUNQUE DE
##     MEMORIA de los doce de la terraza baja (asterhaul/yunques.gd).
##     Cada uno vive y trabaja en SU CASA (CASAS): está fría hasta que despierta; entonces se enciende y echa humo. Las
##     demás casas (VECINDARIO) y las farolas se van encendiendo con los yunques.
##   - LOS HORNOS-DIAPASÓN de calle (asterhaul/pilar_diapason.gd con su dibujo): se encienden con la Carga Sísmica.
##     Con los cuatro de la terraza media, CHUMA abre el MERCADO DE LA ESCORIA («mercado_escoria»); con los seis
##     («hornos_mji_jiwe»), MWAMBA lo agradece (y la tienda da 3 Cristales: datos/tienda.json).
##   - EL GRAN DIAPASÓN, en la LOSA DEL NÚCLEO, sellada por tres cadenas. Con las tres rotas y los doce yunques
##     cantando se abre el POZO («nucleo_abierto»): baja a EL NÚCLEO DE LA ESTRELLA.
##   - La salida del oeste lleva a LAS GALERÍAS DE ÁMBAR (la verja se abre con «arte_tierra»); la del este, a LA
##     FUNDICIÓN DE ESCORIA (con «cadena_oeste_rota»); y la del norte, a LA AGUJA CAÍDA (con «aguja_abierta»: las
##     dos primeras cadenas rotas).

const CHARLA_SCRIPT := preload("res://scripts/mundo/charla.gd")
const ESCRIBA := preload("res://scripts/mundo/sigilia/escriba.gd")
const VECINO := preload("res://scripts/mundo/sigilia/vecino.gd")
const RECOGIBLE := preload("res://scripts/mundo/objetos/recogible.gd")
const LECTURA := preload("res://scripts/mundo/sigilia/lectura.gd")
const HORNO := preload("res://scripts/mundo/asterhaul/pilar_diapason.gd")
const YUNQUES := preload("res://scripts/mundo/asterhaul/yunques.gd")
const HUMO := preload("res://scripts/mundo/asterhaul/humo_chimenea.gd")
const YUNQUE := preload("res://arte/mundos/asterhaul/mji_jiwe/yunque.png")
const ARTE := "res://arte/mundos/asterhaul/"
const CENTRO := Vector2(37.5, 28.5)
const RADIOS := Vector2(36.0, 27.0)
## (todo en casillas) adorno: [dibujo, casilla, ancho de su caja, fotograma (-1: no es tira)]
const ADORNOS := [
	["mji_jiwe/diapason", Vector2i(37, 29), 44, -1],
]
## lo que tiene chimenea: dónde le cae la boca, contando desde el pie de la casa
const GRAN_FORJA := [Vector2i(28, 14), Vector2(0, -142)]
const TALLER_MWAMBA := [Vector2i(30, 44), Vector2(26, -100)]
## la casa de cada artesano: [casilla, boca de la chimenea] (el dibujo es casa_<nombre>)
const CASAS := {
	"jabali": [Vector2i(10, 15), Vector2(-24, -100)], "kokoto": [Vector2i(18, 10), Vector2(24, -100)],
	"tofali": [Vector2i(65, 15), Vector2(-24, -100)], "mlio": [Vector2i(57, 10), Vector2(-26, -100)],
	"cheche": [Vector2i(8, 38), Vector2(-20, -100)], "sauti": [Vector2i(67, 38), Vector2(26, -100)],
	"makaa": [Vector2i(17, 22), Vector2(26, -100)], "bati": [Vector2i(58, 22), Vector2(24, -100)],
}
## las demás casas: [dibujo, casilla, boca de la chimenea], en el orden en que se encienden
const VECINDARIO := [["casa", Vector2i(31, 5), Vector2(18, -84)], ["casa_doble", Vector2i(50, 6), Vector2(-20, -124)],
	["casa", Vector2i(44, 5), Vector2(18, -84)], ["casa_doble", Vector2i(25, 6), Vector2(-20, -124)]]
## las farolas, en el orden en que se encienden (una por yunque)
const FAROLAS := [Vector2i(34, 11), Vector2i(41, 11), Vector2i(9, 43), Vector2i(17, 41), Vector2i(13, 26), Vector2i(13, 31),
	Vector2i(62, 26), Vector2i(62, 31), Vector2i(35, 45), Vector2i(40, 45), Vector2i(26, 51), Vector2i(49, 51)]
## lo que hay por las calles: dibujo → [dónde..., ancho y fondo de lo que ocupa]
const CALLE := {
	"carretilla": [[Vector2i(13, 15), Vector2i(60, 35), Vector2i(31, 52)], Vector2(44, 8)],
	"lingotes": [[Vector2i(46, 14), Vector2i(51, 44), Vector2i(17, 35)], Vector2(44, 8)],
	"banco": [[Vector2i(36, 53), Vector2i(40, 53), Vector2i(5, 32), Vector2i(70, 32), Vector2i(17, 32)], Vector2(42, 6)],
	"cristales": [[Vector2i(22, 51), Vector2i(53, 51), Vector2i(4, 25), Vector2i(71, 25), Vector2i(43, 53)], Vector2(28, 6)],
	"pila": [[Vector2i(49, 15), Vector2i(58, 33), Vector2i(12, 40)], Vector2(44, 8)],
	"mandiles": [[Vector2i(27, 53), Vector2i(58, 13), Vector2i(17, 38)], Vector2(62, 4)],
	"barriles": [[Vector2i(62, 17), Vector2i(48, 52), Vector2i(24, 43)], Vector2(40, 8)],
	"carbon": [[Vector2i(14, 24), Vector2i(35, 43), Vector2i(63, 41)], Vector2(44, 8)],
}
const MERCADO := Vector2i(45, 44)
## el pozo del Núcleo, en la Losa, al pie del Gran Diapasón
const POZO := Vector2i(37, 33)
## vecino: [dibujo, conversación, casilla, marca que hace falta]
const VECINOS := [
	["mhunzi", "mhunzi", Vector2i(33, 15), ""],
	["mauti", "mauti_mji_jiwe", Vector2i(41, 15), "mauti_desfiladero_libre"],
	["chuma", "chuma", Vector2i(47, 45), ""],
	["mwamba", "mwamba_ciudad", Vector2i(33, 45), "mwamba_pulso"],
]
## artesano en gris: [nombre, casilla]
const ARTESANOS := [
	["jabali", Vector2i(11, 17)], ["kokoto", Vector2i(20, 12)], ["tofali", Vector2i(64, 17)], ["cheche", Vector2i(10, 40)],
	["makaa", Vector2i(19, 24)], ["bati", Vector2i(56, 24)], ["mlio", Vector2i(55, 12)], ["sauti", Vector2i(65, 40)],
]
## horno: [casilla, terraza]
const HORNOS := [[Vector2i(22, 17), "media"], [Vector2i(53, 17), "media"], [Vector2i(53, 40), "media"], [Vector2i(22, 40), "media"],
	[Vector2i(67, 22), "alta"], [Vector2i(8, 22), "alta"]]
## las dos Esquirlas de Estrella escondidas en la ciudad: [casilla, marca]
const ESQUIRLAS := [[Vector2i(58, 48), "esquirla/mji_jiwe_sur"], [Vector2i(8, 33), "esquirla/mji_jiwe_oeste"]]
## verja: [casilla, lo que se lee]
## (las que llevan a un camino ya construido: además, la marca que la abre, el nombre de su puerta, la escena, la puerta de llegada y hacia dónde sale Maisha al volver)
const VERJAS := [
	[Vector2i(3, 28), "mji_verja_oeste", "arte_tierra", "galerias", "galerias_ambar", "este", Vector2.RIGHT],
	[Vector2i(72, 28), "mji_verja_este", "cadena_oeste_rota", "fundicion", "fundicion_escoria", "oeste", Vector2.LEFT],
	[Vector2i(37, 3), "mji_verja_norte", "aguja_abierta", "aguja", "aguja_caida", "sur", Vector2.DOWN],
]

var _yunques: Array[Sprite2D] = []
var _mercado: Sprite2D
## artesano → [el dibujo de su casa, su humo]; lo mismo el vecindario, y los dibujos de las farolas
var _casas := {}
var _vecindario := []
var _farolas: Array[Sprite2D] = []
var _pozo: Node2D = null
## marca que abre una verja → [la verja, su cartel]
var _verjas := {}


func _ready() -> void:
	# con las dos primeras cadenas rotas, el ascensor de la Aguja vuelve a tirar
	if Estado.tiene("cadena_oeste_rota") and Estado.tiene("cadena_este_rota"):
		Estado.marcar("aguja_abierta")
	_mirar_losa()
	# el pozo del Núcleo, en la Losa (se abre con las tres cadenas rotas y los doce yunques)
	var pozo: Area2D = preload("res://scripts/mundo/puerta.gd").new()
	pozo.id = "nucleo"
	pozo.destino = "nucleo_estrella"
	pozo.destino_puerta = "pozo"
	pozo.salida = Vector2.DOWN
	pozo.tam = Vector2(32, 16)
	pozo.cerrada_hasta = "nucleo_abierto"
	pozo.position = _sitio(POZO)
	add_child(pozo)
	pozo.cerrada.connect(func() -> void: CHARLA_SCRIPT.hablar(self, "mji_losa_cerrada"))
	# (antes de super(): al volver de un camino, su puerta tiene que estar ya)
	for v in VERJAS:
		if v.size() < 7:
			continue
		var sale: Vector2 = v[6]
		var paso: Area2D = preload("res://scripts/mundo/puerta.gd").new()
		paso.id = v[3]
		paso.destino = v[4]
		paso.destino_puerta = v[5]
		paso.salida = sale
		paso.tam = Vector2(12, 36) if sale.x != 0.0 else Vector2(36, 12)
		paso.cerrada_hasta = v[2]
		paso.position = _sitio(v[0]) + (Vector2(-2.0 * sale.x, -6) if sale.x != 0.0 else Vector2(0, -8))
		add_child(paso)
	super()
	Estado.marcar("mji_jiwe")
	_poner_cosas()
	_poner_casas()
	if not Estado.tiene("mji_jiwe_llegada"):
		_pensar_al_llegar.call_deferred()


func _sitio(c: Vector2i) -> Vector2:
	return Vector2(c) * 16.0 + Vector2(8, 14)


func _poner_cosas() -> void:
	for a in ADORNOS:
		_poner_adorno(a[0], a[1], a[2], a[3])
	_mercado = _poner_adorno("mji_jiwe/mercado", MERCADO, 100, 1 if Estado.tiene("mercado_escoria") else 0).get_child(0)
	_leer("mji_diapason", _sitio(Vector2i(37, 29)) + Vector2(0, 6))
	for v in VERJAS:
		if v.size() >= 7 and Estado.tiene(v[2]):
			continue                                   # (ya abierta: es la puerta a su camino)
		var verja := _poner_adorno("mji_jiwe/verja", v[0], 44, -1)
		var cartel := _leer(v[1], _sitio(v[0]) + Vector2(0, 6))
		if v.size() >= 7:
			_verjas[v[2]] = [verja, cartel]
	for v in VECINOS:
		if v[3] != "" and not Estado.tiene(v[3]):
			continue
		var n: StaticBody2D = VECINO.new()
		n.id = v[0]
		n.charla = v[1]
		n.position = _sitio(v[2])
		$Entidades.add_child(n)
	for a in ARTESANOS:
		var artesano: StaticBody2D = ESCRIBA.new()
		artesano.nombre = a[0]
		artesano.dibujo = a[0]
		artesano.sufijo_apagado = "_gris"
		artesano.sufijo_marca = "_pulso"
		artesano.position = _sitio(a[1])
		$Entidades.add_child(artesano)
	for i in HORNOS.size():
		var horno: StaticBody2D = HORNO.new()
		horno.dibujo = "mji_jiwe/horno"
		horno.marca = "mji_jiwe/horno_%d" % (i + 1)
		horno.position = _sitio(HORNOS[i][0])
		$Entidades.add_child(horno)
		horno.add_to_group("hornos_diapason")
		horno.sonando.connect(_al_encender_horno)
	for e in ESQUIRLAS:
		var esquirla: Node2D = RECOGIBLE.new()
		esquirla.objeto = "esquirla_estrella"
		esquirla.marca = e[1]
		esquirla.dibujo = ARTE + "desfiladero/esquirla.png"
		esquirla.color_halo = Color(1.0, 0.75, 0.3)
		esquirla.position = _sitio(e[0])
		$Entidades.add_child(esquirla)
	# los doce Yunques de Memoria, en corro en la terraza baja (uno por artesano, en su orden)
	for i in YUNQUES.ARTESANOS.size():
		var a := -PI / 2.0 + i * TAU / 12.0
		var yunque := StaticBody2D.new()
		yunque.position = ((CENTRO + Vector2(cos(a), sin(a)) * RADIOS * 0.335) * 16.0 + Vector2(8, 14)).round()
		var sprite := Sprite2D.new()
		sprite.texture = YUNQUE
		sprite.hframes = 2
		sprite.offset = Vector2(0, -9)
		yunque.add_child(sprite)
		var forma := CollisionShape2D.new()
		var caja := RectangleShape2D.new()
		caja.size = Vector2(12, 6)
		forma.shape = caja
		forma.position = Vector2(0, -3)
		yunque.add_child(forma)
		yunque.add_to_group("yunques_memoria")
		$Entidades.add_child(yunque)
		_yunques.append(sprite)
	_despertar_yunques()
	_poner_pozo()


## Las casas de los artesanos, el vecindario, las farolas y lo que hay por las calles
func _poner_casas() -> void:
	_poner_casa("gran_forja", GRAN_FORJA[0], GRAN_FORJA[1], 164, false)[1].encendida = true
	_poner_casa("taller_mwamba", TALLER_MWAMBA[0], TALLER_MWAMBA[1], 100, false)[1].encendida = Estado.tiene("mwamba_pulso")
	for nombre: String in CASAS:
		_casas[nombre] = _poner_casa("casa_" + nombre, CASAS[nombre][0], CASAS[nombre][1], 100, true)
		_leer("mji_casa_" + nombre, _sitio(CASAS[nombre][0]) + Vector2(0, 4))
	for v: Array in VECINDARIO:
		_vecindario.append(_poner_casa(v[0], v[1], v[2], 84, true))
		_leer("mji_casa", _sitio(v[1]) + Vector2(0, 4))
	for c: Vector2i in FAROLAS:
		_farolas.append(_poner_adorno("mji_jiwe/farola", c, 10, 0, 6).get_child(0))
	for cosa: String in CALLE:
		for c: Vector2i in CALLE[cosa][0]:
			_poner_adorno("mji_jiwe/" + cosa, c, CALLE[cosa][1].x, -1, CALLE[cosa][1].y)
	_encender_casas()
	_sacar_de_las_casas.call_deferred()


## Una casa con su humo: [su dibujo, su humo]
func _poner_casa(dibujo: String, casilla: Vector2i, boca: Vector2, ancho: float, con_luz: bool) -> Array:
	var cuerpo := _poner_adorno("mji_jiwe/" + dibujo, casilla, ancho, 0 if con_luz else -1, 36)
	var humo: Node2D = HUMO.new()
	humo.boca = boca
	cuerpo.add_child(humo)
	return [cuerpo.get_child(0), humo]


func _encender_casas() -> void:
	var despiertas := []
	for nombre: String in _casas:
		despiertas.append([_casas[nombre], Estado.tiene(nombre + "_pulso")])
	for i in _vecindario.size():
		despiertas.append([_vecindario[i], YUNQUES.cuantos() >= (i + 1) * 3])
	for d: Array in despiertas:
		d[0][0].frame = 1 if d[1] else 0
		d[0][1].encendida = d[1]
	for i in _farolas.size():
		_farolas[i].frame = 1 if YUNQUES.cuantos() > i else 0


## (una partida guardada antes de que estuvieran estas casas puede dejar a Maisha dentro de una)
func _sacar_de_las_casas() -> void:
	await get_tree().physics_frame
	if is_inside_tree() and _maisha.test_move(_maisha.global_transform, Vector2.ZERO):
		_maisha.global_position = _sitio(Vector2i(17, 29))


## Las tres cadenas rotas y los doce yunques: la Losa se abre
func _mirar_losa() -> void:
	if not Estado.tiene("nucleo_abierto") and Estado.tiene("yunques_completos") \
			and Estado.tiene("cadena_oeste_rota") and Estado.tiene("cadena_este_rota") and Estado.tiene("cadena_norte_rota"):
		Estado.marcar("nucleo_abierto")


func _poner_pozo() -> void:
	if _pozo != null or not Estado.tiene("nucleo_abierto"):
		return
	_pozo = Sprite2D.new()
	_pozo.texture = load(ARTE + "nucleo/pozo.png")
	_pozo.z_index = -3
	_pozo.position = _sitio(POZO) + Vector2(0, -12)
	add_child(_pozo)


## Un adorno que no se atraviesa: su dibujo de pie (o un fotograma de su tira de dos) y una caja en la base
func _poner_adorno(dibujo: String, casilla: Vector2i, ancho: float, fotograma: int, fondo := 14.0) -> StaticBody2D:
	var cuerpo := StaticBody2D.new()
	cuerpo.position = _sitio(casilla)
	var sprite := Sprite2D.new()
	sprite.texture = load(ARTE + dibujo + ".png")
	if fotograma >= 0:
		sprite.hframes = 2
		sprite.frame = fotograma
	sprite.offset = Vector2(0, -sprite.texture.get_height() / 2.0 + 2)
	cuerpo.add_child(sprite)
	var forma := CollisionShape2D.new()
	var caja := RectangleShape2D.new()
	caja.size = Vector2(ancho, fondo)
	forma.shape = caja
	forma.position = Vector2(0, -fondo / 2.0)
	cuerpo.add_child(forma)
	$Entidades.add_child(cuerpo)
	return cuerpo


func _leer(charla: String, donde: Vector2) -> Node2D:
	var lectura: Node2D = LECTURA.new()
	lectura.charla = charla
	lectura.position = donde
	$Entidades.add_child(lectura)
	return lectura


func _despertar_yunques() -> void:
	for i in _yunques.size():
		_yunques[i].frame = 1 if Estado.tiene(YUNQUES.marca(YUNQUES.ARTESANOS[i])) else 0


## Cuántos hornos de una terraza («» = todas) están encendidos, y de cuántos
func hornos(terraza := "") -> Vector2i:
	var n := Vector2i.ZERO
	for i in HORNOS.size():
		if terraza == "" or HORNOS[i][1] == terraza:
			n.y += 1
			if Estado.tiene("mji_jiwe/horno_%d" % (i + 1)):
				n.x += 1
	return n


func _al_encender_horno() -> void:
	var media := hornos("media")
	var todos := hornos()
	if todos.x == todos.y and not Estado.tiene("hornos_mji_jiwe"):
		Estado.marcar("hornos_mji_jiwe")
	if media.x == media.y and not Estado.tiene("mercado_escoria"):
		Estado.marcar("mercado_escoria")
	elif todos.x < todos.y:
		_hud.mostrar_mensaje("Hornos encendidos: %d de %d" % [todos.x, todos.y])


func _al_poner_marca(marca: String) -> void:
	super(marca)
	if marca.ends_with("_pulso"):
		_despertar_yunques()
		_encender_casas()
		if YUNQUES.completo():
			Estado.marcar("yunques_completos")
			_mirar_losa()
		_hud.mostrar_mensaje("Yunques de Memoria: %d de %d" % [YUNQUES.cuantos(), YUNQUES.ARTESANOS.size()])
	elif marca == "mercado_escoria":
		_mercado.frame = 1
		Sonido.efecto("arte_sube", -4.0, _sitio(MERCADO))
		_hud.mostrar_mensaje("Chuma abre el Mercado de la Escoria")
	elif marca == "nucleo_abierto":
		_poner_pozo()
		Sonido.efecto("pozo_abre", 0.0, _sitio(POZO))
		Impacto.temblar(5.0, 1.0)
		_hud.mostrar_mensaje("La Losa del Núcleo se abre")
	elif marca == "hornos_mji_jiwe":
		_hud.mostrar_mensaje("Todos los hornos de Mji-Jiwe arden")
	elif marca == "arte_tierra":
		_hud.mostrar_mensaje("Ha despertado el Arte de la Tierra")
	for n in _verjas.get(marca, []):
		if is_instance_valid(n):
			n.queue_free()


func _pensar_al_llegar() -> void:
	await get_tree().create_timer(1.4).timeout
	if not is_inside_tree() or Estado.tiene("mji_jiwe_llegada"):
		return
	await CHARLA_SCRIPT.hablar(self, "mji_jiwe_llegada")
	Estado.marcar("mji_jiwe_llegada")
