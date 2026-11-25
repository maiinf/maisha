extends Node
## Graba en vídeo un tráiler: recorre los sitios más vistosos de los cuatro mundos en HD-2D, con Maisha andando.
## (Los diálogos que salgan se pasan solos; luego herramientas/montar_trailer.sh corta, funde y pone música.)
## En el Mac, desde la carpeta del proyecto:
##   godot --path . --always-on-top --fixed-fps 30 --write-movie kitovu.avi res://pruebas/ejecutar.tscn -- grabar_trailer kitovu
## (Mejor un sitio por grabación: si la ventana queda tapada, macOS deja de dibujar y ese trozo sale corto.
##  En un Mac con Intel hace falta además  --rendering-method gl_compatibility --rendering-driver opengl3.)

const ESCENAS := ["kitovu", "prados_del_eco", "lago_espejo", "la_travesia", "gruta_raices", "sendero_olvidado",
	"ruinas_primer_arbol", "paso_escarcha", "maandiko", "canal_tinta", "observatorio_aurora", "mji_jiwe",
	"galerias_ambar", "fundicion_escoria", "aguja_caida", "mirador_ocaso", "jioni", "jardin_faroles",
	"dunas_penumbra", "horizonte_inmovil"]
const SEGUNDOS := 8.0
## Paseo de Maisha en cada sitio: [dirección, segundos]
const PASEO := [[Vector2.RIGHT, 1.6], [Vector2.DOWN, 0.9], [Vector2.LEFT, 2.2], [Vector2.UP, 1.3], [Vector2.RIGHT, 1.0]]

var _lista: Array = []
var _i := -1
var _t := 0.0
var _lee := 0.0
var _fotograma0 := 0


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	var pedidas := OS.get_cmdline_user_args().slice(1)
	_lista = pedidas if not pedidas.is_empty() else ESCENAS
	Estado.olvidar_todo()
	Estado.extra["hd2d"] = true
	# con el cetro en la mano y las artes despiertas, Maisha luce entera
	for m in ["kitovu_despierta", "cetro_recibido", "cetro_nexo", "nexo_despierto"]:
		Estado.marcar(m)
	Estado.extra["artes"] = {"raiz": 3, "aliento": 3, "runa": 3, "tierra": 3}
	_siguiente()


func _siguiente() -> void:
	_suelta()
	_i += 1
	if _i >= _lista.size():
		await Sonido.callar()
		get_tree().quit()
		return
	_t = 0.0
	_fotograma0 = Engine.get_frames_drawn()
	print("tráiler: ", _lista[_i], " desde el fotograma ", Engine.get_frames_drawn())
	Estado.llegada = ""
	get_tree().change_scene_to_file(Estado.ruta_de(_lista[_i]))


func _suelta() -> void:
	for a in ["mover_arriba", "mover_abajo", "mover_izquierda", "mover_derecha", "correr"]:
		Input.action_release(a)


## En el tráiler no se ve la interfaz (los nombres de los sitios los pone el montaje)
func _sin_interfaz() -> void:
	var escena := get_tree().current_scene
	if escena == null:
		return
	for capa in escena.find_children("*", "CanvasLayer", true, false):
		capa.visible = false


func _pulsa(a: String) -> void:
	Input.action_press(a)
	await get_tree().process_frame
	await get_tree().process_frame
	Input.action_release(a)


func _process(delta: float) -> void:
	if _i < 0 or _i >= _lista.size():
		return
	_t = (Engine.get_frames_drawn() - _fotograma0) / 30.0   # por fotogramas grabados (con --fixed-fps 30)
	_sin_interfaz()
	if _t > SEGUNDOS:
		_siguiente()
		return
	var d = get_tree().get_first_node_in_group("dialogo")
	if d and d.hablando:
		_suelta()
		_lee += delta
		if _lee > 0.4 and d._linea_completa():
			_lee = 0.0
			_pulsa("accion")
		return
	_lee = 0.0
	# los primeros segundos, quieta mientras aparece el nombre del sitio
	var paso := _t - 2.0
	_suelta()
	if paso < 0.0:
		return
	for tramo in PASEO:
		if paso < tramo[1]:
			var v: Vector2 = tramo[0]
			if v.x != 0.0:
				Input.action_press("mover_derecha" if v.x > 0 else "mover_izquierda")
			if v.y != 0.0:
				Input.action_press("mover_abajo" if v.y > 0 else "mover_arriba")
			return
		paso -= tramo[1]
