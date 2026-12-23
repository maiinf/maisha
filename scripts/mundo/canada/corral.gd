extends Node2D
## EL CORRAL DE MBUZI: muro de piedra seca alrededor, con el portillo abierto al sur, y dentro el pesebre y el abrevadero.
## Va pieza a pieza (y no pintado en la casa) para que las cabras quepan dentro y el muro del sur las tape de verdad.
## Dibujos: arte/mundos/raiz/canada/ (herramientas/pintar_canada.py).

const CARPETA := "res://arte/mundos/raiz/canada/"
const SITIO := Rect2(692, 100, 112, 54)            # por la línea del muro, en píxeles del mapa
const PORTILLO := Vector2(740, 768)                # el hueco del muro del sur: de x a x
const ENTRADA := Vector2(754, 172)                 # delante del portillo
const DENTRO := Rect2(710, 122, 76, 22)            # por donde andan las cabras


func _ready() -> void:
	y_sort_enabled = true
	var gestor := get_tree().get_first_node_in_group("corrupcion")
	var suelo := Sprite2D.new()
	suelo.texture = load(CARPETA + "suelo_corral.png")
	suelo.position = SITIO.get_center() + Vector2(0, 5)
	suelo.scale = Vector2(1.16, 1.0)
	suelo.z_index = -6
	add_child(suelo)
	gestor.aplicar_a(suelo)
	var cuerpo := StaticBody2D.new()
	add_child(cuerpo)
	var fin := SITIO.end
	var k := 0
	for x in range(int(SITIO.position.x), int(fin.x), 16):
		_pieza("muro_corral", Vector2(x + 8, SITIO.position.y), 4, k)
		if x + 16 <= PORTILLO.x or x >= PORTILLO.y:
			_pieza("muro_corral", Vector2(x + 8, fin.y), 4, k + 2)
		k += 1
	for y in range(int(SITIO.position.y) + 9, int(fin.y), 9):
		_pieza("muro_corral", Vector2(SITIO.position.x + 8, y), 4, k)
		_pieza("muro_corral", Vector2(fin.x - 8, y), 4, k + 1)
		k += 3
	_pieza("portillo", Vector2(PORTILLO.y + 9, fin.y + 4))
	_pieza("pesebre", Vector2(736, 118))
	_pieza("abrevadero", Vector2(774, 116))
	for caja in [Rect2(SITIO.position + Vector2(0, -6), Vector2(SITIO.size.x, 20)), Rect2(SITIO.position + Vector2(0, -6), Vector2(16, SITIO.size.y + 6)),
			Rect2(fin.x - 16, SITIO.position.y - 6, 16, SITIO.size.y + 6), Rect2(SITIO.position.x, fin.y - 6, PORTILLO.x - SITIO.position.x, 7),
			Rect2(PORTILLO.y, fin.y - 6, fin.x - PORTILLO.y, 7)]:
		var forma := CollisionShape2D.new()
		var rect := RectangleShape2D.new()
		rect.size = caja.size
		forma.shape = rect
		forma.position = caja.get_center()
		cuerpo.add_child(forma)


func _pieza(nombre: String, pie: Vector2, fotogramas := 1, cual := 0) -> void:
	var s := Sprite2D.new()
	s.texture = load(CARPETA + nombre + ".png")
	s.hframes = fotogramas
	s.frame = cual % fotogramas
	s.centered = false
	s.offset = Vector2(-s.texture.get_width() / (2 * fotogramas), -s.texture.get_height() + 1)
	s.position = pie
	add_child(s)
	get_tree().get_first_node_in_group("corrupcion").aplicar_a(s)
