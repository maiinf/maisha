extends Node
## Graba en vídeo un tráiler: recorre los sitios más vistosos de los cuatro mundos en HD-2D, con Maisha andando.
## (Los diálogos que salgan se pasan solos; luego herramientas/montar_trailer.sh corta, funde y pone música.)
## En el Mac, desde la carpeta del proyecto:
##   godot --path . --always-on-top --fixed-fps 30 --write-movie kitovu.avi res://pruebas/ejecutar.tscn -- grabar_trailer kitovu
## (Mejor un sitio por grabación: si la ventana queda tapada, macOS deja de dibujar y ese trozo sale corto.
##  En un Mac con Intel hace falta además  --rendering-method gl_compatibility --rendering-driver opengl3.)
## Con «jefe:<escena>» graba una pelea: Maisha aparece junto al jefe de esa escena y le pelea (sin caer: es una grabación).

const ESCENAS := ["kitovu", "prados_del_eco", "lago_espejo", "la_travesia", "gruta_raices", "sendero_olvidado",
	"ruinas_primer_arbol", "paso_escarcha", "maandiko", "canal_tinta", "observatorio_aurora", "mji_jiwe",
	"galerias_ambar", "fundicion_escoria", "aguja_caida", "mirador_ocaso", "jioni", "jardin_faroles",
	"dunas_penumbra", "horizonte_inmovil"]
const SEGUNDOS := 8.0
const SEGUNDOS_PELEA := 12.0
## Paseo de Maisha en cada sitio: [dirección, segundos]
const PASEO := [[Vector2.RIGHT, 1.6], [Vector2.DOWN, 0.9], [Vector2.LEFT, 2.2], [Vector2.UP, 1.3], [Vector2.RIGHT, 1.0]]

var _lista: Array = []
var _i := -1
var _t := 0.0
var _lee := 0.0
var _fotograma0 := 0
var _pelea := false
var _jefe: Node2D
var _golpe := 0.0
var _rodeo := 1.0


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
	_pelea = String(_lista[_i]).begins_with("jefe:")
	_jefe = null
	_fotograma0 = Engine.get_frames_drawn()
	print("tráiler: ", _lista[_i], " desde el fotograma ", Engine.get_frames_drawn())
	Estado.llegada = ""
	get_tree().change_scene_to_file(Estado.ruta_de(String(_lista[_i]).trim_prefix("jefe:")))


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
	if _t > (SEGUNDOS_PELEA if _pelea else SEGUNDOS):
		_siguiente()
		return
	var d = get_tree().get_first_node_in_group("dialogo")
	if d and d.hablando:
		# se pasa por fotogramas: en la presentación de un jefe el juego va a cámara lenta y la línea no acabaría
		_suelta()
		_lee += 1.0 / 30.0
		if _lee > 0.4:
			_lee = 0.0
			d.pasar()
		return
	_lee = 0.0
	if _pelea:
		_pelear(delta)
		return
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


## Pelea de tráiler: Maisha se pone junto al jefe, lo rodea a media distancia y golpea; no cae.
func _pelear(delta: float) -> void:
	var m := get_tree().get_first_node_in_group("maisha") as Node2D
	if m == null:
		return
	if _jefe == null or not is_instance_valid(_jefe):
		_jefe = get_tree().get_first_node_in_group("jefes") as Node2D
		if _jefe == null:
			return
		print("  jefe: ", _jefe.name)
		m.global_position = _jefe.global_position + Vector2(-90, 30)
	m.set("vida", m.call("vida_maxima"))
	_suelta()
	var v := _jefe.global_position - m.global_position
	var lejos := v.length()
	var dir := Vector2.ZERO
	if lejos > 95.0:
		dir = v.normalized()
	elif lejos < 45.0:
		dir = -v.normalized()
	else:
		dir = v.normalized().orthogonal() * _rodeo
	if randf() < delta * 0.4:
		_rodeo = -_rodeo
	if absf(dir.x) > 0.3:
		Input.action_press("mover_derecha" if dir.x > 0 else "mover_izquierda")
	if absf(dir.y) > 0.3:
		Input.action_press("mover_abajo" if dir.y > 0 else "mover_arriba")
	_golpe -= delta
	if _golpe <= 0.0 and lejos < 110.0:
		_golpe = 0.45
		_pulsa("golpe" if randf() < 0.8 else "explosivo")
