extends Node2D
## LA CARRERA DE KASIA (Orilla de Juncos): ella rema por el río en «la Rápida» y Maisha corre por la orilla. Se sale de
## la raya de los banderines, se toca el POSTE DEL NORTE, luego el DEL SUR y se vuelve a la raya.
##   - Kasia sube despacio (contra la corriente) y baja deprisa. Cada vez que gana, la siguiente la rema más cansada.
##   - Los CANGREJOS DE ARENA cruzan la orilla en hileras y no se apartan: con Acción se saltan. Si no, tropezón.
##   - Mientras dura no se puede hablar con nadie y la zona corrupta duerme.
## Empieza al acabar de hablar con Kasia (marca «kasia_reto»). Ganarla deja «kasia_carrera». («kasia_remos» = encargo
## hecho: se llama así desde que lo que había que buscar eran sus remos, y las partidas guardadas ya la llevan.)
## Dibujos: arte/mundos/raiz/orilla/ kasia_rema, cangrejitos, poste y meta (herramientas/pintar_orilla.py).

const CHARLA := preload("res://scripts/mundo/charla.gd")
const REGION := preload("res://scripts/mundo/region.gd")
const PIEL := preload("res://scripts/interfaz/piel.gd")
const FUENTE := preload("res://fuentes/pixelify_sans.woff")
const REMA := preload("res://arte/mundos/raiz/orilla/kasia_rema.png")
const CANGREJOS := preload("res://arte/mundos/raiz/orilla/cangrejitos.png")
const POSTE := preload("res://arte/mundos/raiz/orilla/poste.png")
const META := preload("res://arte/mundos/raiz/orilla/meta.png")
const CARA_KASIA := preload("res://arte/personajes/aldeanos/kasia_anim.png")

const RAYA := Vector2(472, 712)                                   # la salida y la llegada
const POSTES: Array[Vector2] = [Vector2(520, 192), Vector2(456, 1450)]
const TOCA := 26.0                                                # a qué distancia se toca un poste
const HILERAS := [17, 24, 30, 35, 51, 57, 63, 85]             # en qué filas del mapa cruzan los cangrejos
const HUECO := 40.0                                               # píxeles entre un cangrejo y el siguiente
const SUBE := 88.0                                                # lo que rema Kasia (Maisha corre a 115)
const BAJA := 135.0
const CANSANCIO := 0.06                                           # lo que afloja por cada carrera que gana
const SALTO := 0.5                                                # segundos en el aire
const ALTO_SALTO := 22.0

enum Fase { NADA, SALIDA, CORRE, FIN }

var filas: PackedStringArray = []
var fase := Fase.NADA
var derrotas := 0
var tramo := 0                    # el de Maisha: 0 al poste del norte, 1 al del sur, 2 a la raya
var tramo_kasia := 0
var tiempo := 0.0                 # lo que dura la carrera
var _pos_kasia := Vector2.ZERO
var _reloj := 0.0
var _aire := 0.0
var _tropezo := 0.0
var _rotulo := ""
var _grito := ""                  # lo que va soltando Kasia
var _grito_dura := 0.0
var _estela: Array[Vector3] = []  # x, y, segundos de vida
var _cangrejos: Array[Dictionary] = []
var _postes: Array[Node2D] = []   # norte, sur y la raya
var _guardados := {}              # lo que se aparta durante la carrera: nodo -> cómo estaba
var _remera: Node2D
var _dibujo_estela: Node2D
var _lienzo: Control
var _cara_maisha: Texture2D
var _maisha: CharacterBody2D
var _cuerpo: Node2D               # el dibujo de Maisha: lo que sube al saltar (la ropa lo sigue)
var _suelo_cuerpo := 0.0
var _kasia: Node2D
var _balsa: Node2D
var _hud: CanvasLayer


func _ready() -> void:
	y_sort_enabled = true
	for i in 3:
		var p: Vector2 = ([POSTES[0], POSTES[1], RAYA] as Array[Vector2])[i]
		_postes.append(_dibujo(META if i == 2 else POSTE, p, 1, 1))
	for y: int in HILERAS:
		var x := 22.0 * 16.0 + float(y % 3) * 9.0
		while x < _orilla(y) - 20.0:
			if not REGION.FIJOS.has(filas[y][int(x / 16.0)]):
				var s := _dibujo(CANGREJOS, Vector2(x, y * 16.0 + 10.0), 4, 1)
				_cangrejos.append({"s": s, "x": x, "y": y, "pisado": 0.0})
			x += HUECO
	_remera = _dibujo(REMA, Vector2.ZERO, 4, 2)
	_remera.visible = false
	_dibujo_estela = Node2D.new()
	_dibujo_estela.z_index = -6                                   # (bajo la balsa)
	_dibujo_estela.draw.connect(_dibujar_estela)
	add_child(_dibujo_estela)
	var capa := CanvasLayer.new()
	capa.layer = 11
	add_child(capa)
	_lienzo = Control.new()
	_lienzo.set_anchors_preset(Control.PRESET_FULL_RECT)
	_lienzo.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_lienzo.draw.connect(_dibujar_marcador)
	capa.add_child(_lienzo)
	_preparar.call_deferred()


func _dibujo(textura: Texture2D, pos: Vector2, columnas: int, alturas: int) -> Sprite2D:
	var s := Sprite2D.new()
	s.texture = textura
	s.hframes = columnas
	s.vframes = alturas
	s.centered = false
	s.offset = Vector2(-textura.get_width() / columnas / 2, -textura.get_height() / alturas + 2)
	s.position = pos
	add_child(s)
	return s


func _preparar() -> void:
	_maisha = get_tree().get_first_node_in_group("maisha")
	_cuerpo = _maisha.get_node("Sprite")
	_suelo_cuerpo = _cuerpo.position.y
	_cara_maisha = (_cuerpo as AnimatedSprite2D).sprite_frames.get_frame_texture("reposo_abajo", 0)
	_hud = get_tree().get_first_node_in_group("hud")
	_balsa = get_tree().get_first_node_in_group("balsas")
	for n in get_tree().get_nodes_in_group("aldeanos"):
		if n.id == "kasia":
			_kasia = n
	_kasia.ha_hablado.connect(_al_hablar)
	_apuntar(_kasia)


## La casilla donde empieza el agua en esa fila, en píxeles
func _orilla(fila: int) -> float:
	var f := filas[clampi(fila, 0, filas.size() - 1)]
	for x in range(30, f.length()):
		if f[x] in "~\"":
			return x * 16.0
	return f.length() * 16.0


## A quién señala la flecha de la misión
func _apuntar(a: Node2D) -> void:
	for n in _postes + [_kasia]:
		if n == a:
			n.add_to_group("meta_carrera")
		elif n.is_in_group("meta_carrera"):
			n.remove_from_group("meta_carrera")


func _al_hablar() -> void:
	if fase == Fase.NADA and Estado.tiene("kasia_reto") and not Estado.tiene("kasia_carrera"):
		empezar()


func empezar() -> void:
	fase = Fase.SALIDA
	_maisha.set("puede_actuar", false)
	_apartar()
	_hud.set("_ayuda", false)                                      # (la barra de siempre estorba: aquí J, K y L no pintan nada)
	_hud.fundido(_a_la_raya)
	await get_tree().create_timer(1.8).timeout
	for n in ["Tres...", "Dos...", "Una..."]:
		_rotulo = n
		Sonido.efecto("campanilla", -6.0)
		await get_tree().create_timer(0.65).timeout
	_rotulo = "¡Ya!"
	Sonido.efecto("campanilla", 2.0)
	_maisha.set("puede_actuar", true)
	fase = Fase.CORRE
	await get_tree().create_timer(0.8).timeout
	_rotulo = ""


## Durante la carrera no se habla con nadie (Acción es saltar) ni se despierta la zona corrupta
func _apartar() -> void:
	_guardados.clear()
	for n in get_tree().get_nodes_in_group("interactuables"):
		_guardados[n] = true
		n.remove_from_group("interactuables")
	for z in get_tree().get_nodes_in_group("zonas"):
		_guardados[z] = z.activa
		z.activa = false


func _devolver() -> void:
	for n in _guardados:
		if not is_instance_valid(n):
			continue
		if n.is_in_group("zonas"):
			n.activa = _guardados[n]
		else:
			n.add_to_group("interactuables")


func _a_la_raya() -> void:
	tramo = 0
	tramo_kasia = 0
	tiempo = 0.0
	_grito_dura = 0.0
	_maisha.global_position = RAYA + Vector2(0, 10)
	_maisha.call("mirar", Vector2.UP)
	_pos_kasia = Vector2(_orilla(44) + 30.0, RAYA.y + 10.0)
	_kasia.visible = false
	_remera.visible = true
	_colocar_kasia(0.0)
	_apuntar(_postes[0])


func _a_casa() -> void:
	_remera.visible = false
	_kasia.visible = true
	_estela.clear()
	_dibujo_estela.queue_redraw()
	_balsa.volver()
	_maisha.global_position = _kasia.global_position + Vector2(-20, 6)
	_maisha.call("mirar", Vector2.RIGHT)
	_apuntar(_kasia)


func _acabar(gana: bool) -> void:
	fase = Fase.FIN
	_aire = 0.0
	_cuerpo.position.y = _suelo_cuerpo
	_maisha.set("puede_actuar", false)
	if gana:
		Estado.marcar("kasia_carrera")
		Sonido.fanfarria("tarea")
		_maisha.call("celebrar")
	else:
		derrotas += 1
		Sonido.efecto("campanilla")
	_rotulo = "¡La raya es tuya!" if gana else "¡Gana Kasia!"
	await get_tree().create_timer(1.5).timeout
	_rotulo = ""
	_hud.fundido(_a_casa)
	await get_tree().create_timer(1.7).timeout
	_devolver()
	fase = Fase.NADA
	_maisha.set("puede_actuar", true)
	if gana:
		_kasia.interactuar()
	else:
		CHARLA.hablar(self, "kasia_gana")


func _physics_process(delta: float) -> void:
	_reloj += delta
	if _maisha == null:
		return
	_mover_cangrejos(delta)
	if fase != Fase.CORRE:
		return
	tiempo += delta
	_grito_dura = maxf(0.0, _grito_dura - delta)
	_saltar(delta)
	_remar(delta)
	if fase == Fase.CORRE:
		_mirar_meta()


func _mover_cangrejos(delta: float) -> void:
	_tropezo = maxf(0.0, _tropezo - delta)
	for c in _cangrejos:
		var s: Sprite2D = c["s"]
		c["pisado"] = maxf(0.0, c["pisado"] - delta)
		s.position.x = c["x"] + sin(_reloj * 0.9 + c["y"]) * 15.0
		s.frame = 3 if c["pisado"] > 0.0 else int(_reloj * 7.0 + c["x"]) % 3
		if fase != Fase.CORRE or _tropezo > 0.0:
			continue
		var lejos := (_maisha.global_position - s.global_position).abs()
		if lejos.x < 11.0 and lejos.y < 6.0 and _suelo_cuerpo - _cuerpo.position.y < 4.0:
			_tropezar(c)


func _tropezar(c: Dictionary) -> void:
	c["pisado"] = 0.8
	_tropezo = 1.0
	_maisha.set("lentitud", 0.2)
	_maisha.call("recuperar_lentitud", 0.8)
	Sonido.efecto("cangrejo_chasca", 0.0, _maisha.global_position)
	Impacto.temblar(1.5, 0.15)


func _saltar(delta: float) -> void:
	if _aire <= 0.0 and Input.is_action_just_pressed("accion") and _maisha.get("puede_actuar"):
		_aire = SALTO
		Sonido.efecto("rana_salta", -4.0, _maisha.global_position)
	if _aire > 0.0:
		_aire = maxf(0.0, _aire - delta)
		_cuerpo.position.y = _suelo_cuerpo - roundf(sin(PI * _aire / SALTO) * ALTO_SALTO)
		if _aire == 0.0:
			Impacto.polvo_pisada(_maisha.global_position)


func _remar(delta: float) -> void:
	var meta: float = [POSTES[0].y, POSTES[1].y, RAYA.y][tramo_kasia]
	var baja := meta > _pos_kasia.y
	var ritmo := (BAJA if baja else SUBE) * (1.0 - minf(0.3, derrotas * CANSANCIO))
	_pos_kasia.y = move_toward(_pos_kasia.y, meta, ritmo * delta)
	_pos_kasia.x = lerpf(_pos_kasia.x, _orilla(int(_pos_kasia.y / 16.0)) + 30.0, minf(1.0, delta * 1.6))
	_colocar_kasia(delta)
	if absf(_pos_kasia.y - meta) > 0.5:
		return
	if tramo_kasia == 2:
		_acabar(false)
		return
	_tocar(tramo_kasia, true)
	tramo_kasia += 1


func _colocar_kasia(delta: float) -> void:
	_balsa.llevar(_pos_kasia)
	_remera.position = _pos_kasia + Vector2(0, 3)
	(_remera as Sprite2D).frame = int(_reloj * 5.0) % 4 + (0 if tramo_kasia == 1 else 4)       # (al norte, de espaldas)
	if int(_reloj * 2.5) != int((_reloj - delta) * 2.5):
		Sonido.efecto("rana_salta", -14.0, _pos_kasia)
	if _estela.is_empty() or Vector2(_estela[-1].x, _estela[-1].y).distance_to(_pos_kasia) > 9.0:
		_estela.append(Vector3(_pos_kasia.x, _pos_kasia.y, 1.6))
	for i in _estela.size():
		_estela[i].z -= delta
	while _estela[0].z <= 0.0 and _estela.size() > 1:
		_estela.pop_front()
	_dibujo_estela.queue_redraw()


func _mirar_meta() -> void:
	var yo := _maisha.global_position
	if tramo == 2:
		if yo.y <= RAYA.y and absf(yo.x - RAYA.x) < 110.0:
			_acabar(true)
	elif yo.distance_to(POSTES[tramo]) < TOCA:
		_tocar(tramo, false)
		tramo += 1
		_apuntar(_postes[tramo])


func _tocar(cual: int, es_kasia: bool) -> void:
	var p := _postes[cual]
	Sonido.efecto("campanilla", 0.0, p.global_position)
	var t := create_tween()
	for giro: float in [0.14, -0.10, 0.05, 0.0]:
		t.tween_property(p, "rotation", giro, 0.09)
	var va_delante := (tramo if es_kasia else tramo_kasia) <= cual
	var gritos := (["Kasia: ¡Poste! ¡Mío! ¡Hasta luego!", "Kasia: ¡Y dos! ¿Vienes o mando a alguien?"] if va_delante
		else ["Kasia: ¡Eh, eh, eh! ¡Espera, que ahora bajo!", "Kasia: ¡Voy! ¡Es que he saludado a un pez!"]) if es_kasia \
		else (["Kasia: ¡Oye! ¡Que eso era mío!", "Kasia: ¡No vale! ¡Tienes piernas!"] if va_delante else [])
	if not gritos.is_empty():
		_grito = gritos[cual]
		_grito_dura = 2.2


## Cuánto lleva recorrido, de 0 a 1
func _recorrido(y: float, t: int) -> float:
	var norte := RAYA.y - POSTES[0].y
	var sur := POSTES[1].y - POSTES[0].y
	var vuelta := POSTES[1].y - RAYA.y
	var hecho: float = [RAYA.y - y, norte + y - POSTES[0].y, norte + sur + POSTES[1].y - y][t]
	return clampf(hecho / (norte + sur + vuelta), 0.0, 1.0)


func _dibujar_estela() -> void:
	for p in _estela:
		var abre := (1.6 - p.z) * 14.0 + 12.0
		var color := Color(0.86, 0.97, 0.95, 0.5 * p.z / 1.6)
		for lado: float in [-1.0, 1.0]:
			_dibujo_estela.draw_rect(Rect2((Vector2(p.x + lado * abre, p.y) - Vector2(2, 0)).round(), Vector2(4, 1)), color)


## Arriba, por dónde va cada cual; en grande, la cuenta atrás; abajo, las teclas
func _dibujar_marcador() -> void:
	if fase == Fase.NADA or _maisha == null:
		return
	if fase == Fase.CORRE:
		var caja := Rect2(132, 6, 260, 38)
		PIEL.caja(_lienzo, caja, "cristal", 0.92, true)
		var x0 := caja.position.x + 18.0
		var largo := caja.size.x - 36.0
		_lienzo.draw_rect(Rect2(x0, 24, largo, 2), Color(PIEL.CREMA, 0.35))
		for corte in [0.0, _recorrido(POSTES[0].y, 0), _recorrido(POSTES[1].y, 1), 1.0]:
			_lienzo.draw_rect(Rect2(roundf(x0 + largo * corte) - 1.0, 20, 2, 10), PIEL.ORO)
		var kx := roundf(x0 + largo * _recorrido(_pos_kasia.y, tramo_kasia))
		_lienzo.draw_texture_rect_region(CARA_KASIA, Rect2(kx - 8, 25, 16, 16), Rect2(4, 2, 16, 16))
		var mx := roundf(x0 + largo * _recorrido(_maisha.global_position.y, tramo))
		_lienzo.draw_texture_rect_region(_cara_maisha, Rect2(mx - 8, 8, 16, 16), Rect2(8, 2, 16, 16))
		var texto: String = ["Toca el poste del norte", "Ahora, el poste del sur", "¡A la raya!"][tramo]
		_letrero(texto, 262.0, 60.0, 16)
		PIEL.barra_teclas(_lienzo, 320.0, 322.0, [["C", "Correr"], ["E", "Saltar"]], FUENTE)
		if _grito_dura > 0.0:
			var ancho := FUENTE.get_string_size(_grito, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x + 28.0
			PIEL.caja(_lienzo, Rect2(roundf(320.0 - ancho / 2.0), 276, roundf(ancho), 24), "terciopelo", 0.94)
			_letrero(_grito, 320.0, 293.0, 16)
	if _rotulo != "":
		_letrero(_rotulo, 320.0, 140.0, 48)


func _letrero(texto: String, cx: float, y: float, tam: int) -> void:
	var x := roundf(cx - FUENTE.get_string_size(texto, HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x / 2.0)
	_lienzo.draw_string(FUENTE, Vector2(x + 1, y + 1), texto, HORIZONTAL_ALIGNMENT_LEFT, -1, tam, Color(0, 0, 0, 0.8))
	_lienzo.draw_string(FUENTE, Vector2(x, y), texto, HORIZONTAL_ALIGNMENT_LEFT, -1, tam, PIEL.CREMA)


func _process(_delta: float) -> void:
	_lienzo.queue_redraw()
