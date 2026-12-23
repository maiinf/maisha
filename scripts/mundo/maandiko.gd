extends "res://scripts/mundo/escena_mundo.gd"
## MAANDIKO, la Ciudad-Archivo (Sigilia): la ciudad de los escribas armiños, con sus calles nevadas, la Plaza del
## Índice, el Gran Archivo, el Barrio de los Copistas y el Mercado de Tinta. Se llega por la Puerta Sellada del Paso
## de la Escarcha. La Tinta Quieta ha dejado a casi todos en blanco.
##   - KALAMU, la archivera mayor (junto a su casa): cuenta lo que pasó y da el TROZO DEL NORTE del mapa («mapa_norte»).
##   - MAUTI, en la plaza, junto a la fuente (si ya es libre: «mauti_libre»); WINO, en el mercado; TAA, en su taller.
##   - LOS ESCRIBAS EN BLANCO por las calles (cada uno con su ficha del Índice perdida por los caminos).
##   - LAS CASAS: una por oficio (`CASAS`), a oscuras hasta que su escriba recupera el nombre; las del vecindario se van
##     encendiendo con cada nombre que vuelve al Índice.
##   - Tres salidas tapadas por CHARCOS DE TINTA QUIETA (sigilia/charco_tinta.gd): se derriten con el sigilo de fuego.
##     Al deshelar la primera, Wino abre su tienda («calle_deshelada»).
##   - LOS FAROLES RÚNICOS de las calles («ƒ»), apagados: con todos encendidos («faroles_maandiko»), Taa lo agradece
##     (y la tienda da 3 Cristales del Nexo por ello: datos/tienda.json).

const CHARLA_SCRIPT := preload("res://scripts/mundo/charla.gd")
const NEVADA := preload("res://scripts/mundo/olvidado/nevada.gd")
const VECINO := preload("res://scripts/mundo/sigilia/vecino.gd")
const CHARCO := preload("res://scripts/mundo/sigilia/charco_tinta.gd")
const ESCRIBA := preload("res://scripts/mundo/sigilia/escriba.gd")
## los escribas con nombre (los que se pueden curar con su ficha del Índice)
const ESCRIBAS := ["daftari", "karatasi", "chapa", "darubini", "mlinzi", "kurasa", "muhuri", "wimbo"]
const INDICE := preload("res://scripts/mundo/sigilia/indice.gd")
const PUERTA := preload("res://scripts/mundo/puerta.gd")
const RECOGIBLE := preload("res://scripts/mundo/objetos/recogible.gd")
## las tres fichas del Índice que el viento dejó dentro de la ciudad, en sus rincones: [objeto, casilla]
const FICHAS := [["ficha_kurasa", Vector2i(4, 6)], ["ficha_muhuri", Vector2i(66, 50)], ["ficha_wimbo", Vector2i(5, 50)]]
## la puerta del Gran Archivo (baja a la Sección Prohibida con los doce nombres)
const ARCHIVO := Vector2i(36, 15)
const FAROL := preload("res://scripts/mundo/sigilia/farol_runico.gd")
## vecino: [id del dibujo, conversación, casilla, marca que hace falta]
const VECINOS := [
	["kalamu", "", Vector2i(21, 21), ""],
	["mauti", "mauti_maandiko", Vector2i(39, 29), "mauti_libre"],
	["wino", "", Vector2i(55, 22), ""],
	["taa", "taa_ciudad", Vector2i(41, 47), "taa_nombre"],
	["daftari", "", Vector2i(30, 30), ""],
	["karatasi", "", Vector2i(44, 24), ""],
	["chapa", "", Vector2i(10, 22), ""],
	["darubini", "", Vector2i(14, 36), ""],
	["mlinzi", "", Vector2i(58, 35), ""],
	["kurasa", "", Vector2i(34, 44), ""],
	["muhuri", "", Vector2i(48, 40), ""],
	["wimbo", "", Vector2i(24, 38), ""],
]
const LECTURA := preload("res://scripts/mundo/sigilia/lectura.gd")
const ARTE := "res://arte/mundos/sigilia/maandiko/"
## la casa de cada escriba (la casilla de su puerta; sus sendas pisadas están en el suelo: pintar_suelo.py)
const CASAS := {"chapa": Vector2i(8, 19), "karatasi": Vector2i(42, 18), "daftari": Vector2i(23, 32), "darubini": Vector2i(7, 35),
	"mlinzi": Vector2i(60, 41), "kurasa": Vector2i(29, 47), "muhuri": Vector2i(52, 41), "wimbo": Vector2i(19, 39)}
## las demás casas: [dibujo, dónde, del revés], en el orden en que se encienden
const VECINDARIO := [["casa_torreta", Vector2i(26, 19), false], ["casa_alta", Vector2i(62, 48), false],
	["casa_torreta", Vector2i(55, 12), false], ["casa_alta", Vector2i(7, 46), true], ["casa_torreta", Vector2i(8, 11), true],
	["casa_alta", Vector2i(23, 50), true], ["casa_torreta", Vector2i(53, 49), true], ["casa_alta", Vector2i(48, 8), false],
	["casa_torreta", Vector2i(14, 52), false], ["casa_alta", Vector2i(63, 12), true]]
## lo que hay por las calles: dibujo → [dónde..., ancho y fondo de lo que ocupa]
const CALLE := {
	"hojas": [[Vector2i(31, 36), Vector2i(43, 36), Vector2i(13, 9)], Vector2(68, 4)],
	"carro": [[Vector2i(31, 16), Vector2i(49, 30)], Vector2(52, 10)],
	"lena": [[Vector2i(13, 12), Vector2i(40, 50), Vector2i(67, 42)], Vector2(44, 8)],
	"barriles": [[Vector2i(13, 20), Vector2i(52, 20), Vector2i(60, 33)], Vector2(40, 8)],
	"muneco": [[Vector2i(7, 29), Vector2i(40, 38), Vector2i(48, 14)], Vector2(26, 8)],
	"banco": [[Vector2i(31, 25), Vector2i(41, 25), Vector2i(17, 31)], Vector2(42, 6)],
	"tablon": [[Vector2i(31, 20), Vector2i(32, 51)], Vector2(44, 6)],
	"brasero": [[Vector2i(47, 22), Vector2i(59, 30), Vector2i(32, 42), Vector2i(19, 29)], Vector2(20, 8)],
	"monton": [[Vector2i(15, 34), Vector2i(52, 23), Vector2i(66, 22), Vector2i(5, 28), Vector2i(65, 29), Vector2i(47, 52)], Vector2(40, 8)],
}
## los charcos de Tinta Quieta que tapan las salidas: casilla (el centro de la calle, junto a la muralla)
const CHARCOS := [Vector2i(4, 25), Vector2i(67, 25), Vector2i(15, 3)]
const FUENTE_DORADA := preload("res://arte/mundos/sigilia/maandiko/fuente_dorada.png")
const CHARCO_DORADO := preload("res://arte/mundos/sigilia/maandiko/charco_dorado.png")
const CHARCOS_PLAZA := [Vector2i(34, 29), Vector2i(38, 31)]

var _tinta_dorada := false
var _casas := {}                         # nombre del escriba → el sprite de su casa
var _vecindario: Array[Sprite2D] = []


func _ready() -> void:
	_poner_archivo()             # (antes de super(): al volver de la Sección Prohibida, la puerta tiene que estar ya)
	super()
	Estado.marcar("maandiko")
	add_child(NEVADA.new())
	_poner_casas()
	_poner_vecinos()
	_poner_charcos()
	_poner_faroles()
	_poner_fichas()
	if Estado.tiene("sigilia_libre"):
		_dorar_tinta()
	if not Estado.tiene("maandiko_llegada"):
		_pensar_al_llegar.call_deferred()


func _poner_vecinos() -> void:
	for v in VECINOS:
		if v[3] != "" and not Estado.tiene(v[3]):
			continue
		var n: StaticBody2D
		if v[0] in ESCRIBAS:
			n = ESCRIBA.new()
			n.nombre = v[0]
			n.dibujo = v[0]
		else:
			n = VECINO.new()
			n.id = v[0]
			n.charla = v[1]
		n.position = Vector2(v[2]) * 16.0 + Vector2(8, 14)
		$Entidades.add_child(n)


func _poner_casas() -> void:
	for nombre: String in CASAS:
		_casas[nombre] = _poner_adorno("casa_" + nombre, CASAS[nombre], 88, 40)
		_leer("maandiko_casa_" + nombre, CASAS[nombre])
	for v: Array in VECINDARIO:
		var sprite := _poner_adorno(v[0], v[1], 68 if v[0] == "casa_alta" else 96, 40)
		sprite.flip_h = v[2]
		_vecindario.append(sprite)
		_leer("maandiko_casa", v[1])
	for s: Sprite2D in _casas.values() + _vecindario:
		s.hframes = 2
	_encender_casas()
	for cosa: String in CALLE:
		for c: Vector2i in CALLE[cosa][0]:
			_poner_adorno(cosa, c, CALLE[cosa][1].x, CALLE[cosa][1].y)
	_sacar_de_las_casas.call_deferred()


func _encender_casas() -> void:
	for nombre: String in _casas:
		(_casas[nombre] as Sprite2D).frame = 1 if Estado.tiene(nombre + "_nombre") else 0
	for i in _vecindario.size():
		_vecindario[i].frame = 1 if INDICE.cuantos() >= i + 3 else 0


## Un adorno que no se atraviesa: su dibujo de pie y una caja en la base
func _poner_adorno(dibujo: String, casilla: Vector2i, ancho: float, fondo: float) -> Sprite2D:
	var cuerpo := StaticBody2D.new()
	cuerpo.position = Vector2(casilla) * 16.0 + Vector2(8, 14)
	var sprite := Sprite2D.new()
	sprite.texture = load(ARTE + dibujo + ".png")
	sprite.offset = Vector2(0, -sprite.texture.get_height() / 2.0 + 2)
	cuerpo.add_child(sprite)
	var forma := CollisionShape2D.new()
	var caja := RectangleShape2D.new()
	caja.size = Vector2(ancho, fondo)
	forma.shape = caja
	forma.position = Vector2(0, -fondo / 2.0)
	cuerpo.add_child(forma)
	$Entidades.add_child(cuerpo)
	return sprite


func _leer(charla: String, casilla: Vector2i) -> void:
	var lectura: Node2D = LECTURA.new()
	lectura.charla = charla
	lectura.radio_interaccion = 30.0
	lectura.position = Vector2(casilla) * 16.0 + Vector2(8, 16)
	$Entidades.add_child(lectura)


## Una partida guardada antes de que hubiera estas casas puede dejar a Maisha dentro de una: vuelve a la plaza
func _sacar_de_las_casas() -> void:
	await get_tree().physics_frame
	if is_inside_tree() and _maisha.test_move(_maisha.global_transform, Vector2.ZERO):
		_maisha.global_position = Vector2(36, 32) * 16.0 + Vector2(8, 8)


func _poner_charcos() -> void:
	if Estado.tiene("sigilia_libre"):
		return
	for c in CHARCOS:
		var charco: StaticBody2D = CHARCO.new()
		charco.marca = "charco/maandiko/%d,%d" % [c.x, c.y]
		charco.position = Vector2(c) * 16.0 + Vector2(8, 14)
		$Entidades.add_child(charco)
		charco.derretido.connect(func() -> void: Estado.marcar("calle_deshelada"))


func _dorar_tinta() -> void:
	if _tinta_dorada:
		return
	_tinta_dorada = true
	for hijo in $Entidades.get_children():
		for sub in hijo.get_children():
			if not (sub is Sprite2D):
				continue
			var sp := sub as Sprite2D
			var ct := sp.texture as CanvasTexture
			var ruta := ct.diffuse_texture.resource_path if ct and ct.diffuse_texture else (sp.texture.resource_path if sp.texture else "")
			if not ruta.ends_with("fuente.png"):
				continue
			if ct:
				var ct_d := CanvasTexture.new()
				ct_d.diffuse_texture = FUENTE_DORADA
				ct_d.normal_texture = ct.normal_texture
				ct_d.specular_color = ct.specular_color
				ct_d.specular_shininess = ct.specular_shininess
				sp.texture = ct_d
			else:
				sp.texture = FUENTE_DORADA
			var luz := PointLight2D.new()
			luz.position = Vector2(0, -18)
			luz.color = Color("ffd25a")
			luz.energy = 0.65
			luz.texture = FAROL._textura_luz()
			luz.texture_scale = 2.4
			luz.height = 24.0
			hijo.add_child(luz)
	for c in get_tree().get_nodes_in_group("charcos_tinta"):
		if is_instance_valid(c):
			c.queue_free()
	for casilla in CHARCOS:
		_poner_charco_dorado(casilla, 1)
	for casilla in CHARCOS_PLAZA:
		_poner_charco_dorado(casilla, 2)


func _poner_charco_dorado(casilla: Vector2i, marco: int) -> void:
	var sp := Sprite2D.new()
	sp.texture = CHARCO_DORADO
	sp.hframes = 3
	sp.frame = marco
	sp.centered = false
	sp.offset = Vector2(-24, -26)
	sp.z_index = -5
	sp.position = Vector2(casilla) * 16.0 + Vector2(8, 14)
	$Entidades.add_child(sp)


func _poner_faroles() -> void:
	var filas: PackedStringArray = $Region._filas
	for y in filas.size():
		for x in filas[y].length():
			if filas[y][x] != "ƒ":
				continue
			var f: StaticBody2D = FAROL.new()
			f.marca = "farol/maandiko/%d,%d" % [x, y]
			f.position = Vector2(x, y) * 16.0 + Vector2(8, 14)
			$Entidades.add_child(f)
			f.encendido_ahora.connect(_al_encender_farol)


func _al_encender_farol() -> void:
	for f in get_tree().get_nodes_in_group("faroles_runicos"):
		if not f.encendido:
			return
	if not Estado.tiene("faroles_maandiko"):
		Estado.marcar("faroles_maandiko")
		_hud.mostrar_mensaje("Todos los faroles de Maandiko están encendidos")


func _poner_fichas() -> void:
	for f in FICHAS:
		var ficha: Node2D = RECOGIBLE.new()
		ficha.objeto = f[0]
		ficha.marca = "ficha/" + String(f[0]).trim_prefix("ficha_")
		ficha.dibujo = "res://arte/mundos/sigilia/paso/ficha.png"
		ficha.color_halo = Color(0.85, 0.7, 1.0)
		ficha.position = Vector2(f[1]) * 16.0 + Vector2(8, 14)
		$Entidades.add_child(ficha)


## La puerta del Gran Archivo: cerrada hasta que el Índice tiene sus doce nombres («indice_completo»)
func _poner_archivo() -> void:
	if INDICE.completo():
		Estado.marcar("indice_completo")
	var puerta: Area2D = PUERTA.new()
	puerta.id = "archivo"
	puerta.destino = "seccion_prohibida"
	puerta.destino_puerta = "archivo"
	puerta.salida = Vector2.DOWN
	puerta.tam = Vector2(32, 12)
	puerta.cerrada_hasta = "indice_completo"
	puerta.position = Vector2(ARCHIVO) * 16.0 + Vector2(0, 8)
	add_child(puerta)
	puerta.cerrada.connect(func() -> void:
		_hud.mostrar_mensaje("Nombres del Índice: %d de %d" % [INDICE.cuantos(), INDICE.NOMBRES.size()])
		CHARLA_SCRIPT.hablar(self, "archivo_cerrado"))


## Cada nombre que vuelve: si ya están los doce, el Gran Archivo se abre
func _al_poner_marca(marca: String) -> void:
	super(marca)
	if marca in INDICE.NOMBRES:
		_encender_casas()
	if marca == "sigilia_libre":
		_dorar_tinta()
	if marca in INDICE.NOMBRES and INDICE.completo() and not Estado.tiene("indice_completo"):
		Estado.marcar("indice_completo")
		_hud.mostrar_mensaje("Los doce nombres han vuelto: el Gran Archivo se abre")
		Sonido.efecto("arte_sube", 0.0, Vector2(ARCHIVO) * 16.0)


func _pensar_al_llegar() -> void:
	await get_tree().create_timer(1.6).timeout
	if not is_inside_tree() or Estado.tiene("maandiko_llegada"):
		return
	await CHARLA_SCRIPT.hablar(self, "maandiko_llegada")
	Estado.marcar("maandiko_llegada")
