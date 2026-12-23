extends CanvasLayer
## Para jugar a mano los cinco caminos de Raíz que se cambiaron, entrando directamente en cada uno:
##   godot --path . res://pruebas/probar_caminos.tscn
## Del 1 al 5 se elige camino (siempre desde cero) y con el 0 se vuelve a esta lista.
## Guarda en su propio archivo, no en la partida de verdad, y apunta lo que se tarda en TIEMPOS.

const PIEL := preload("res://scripts/interfaz/piel.gd")
const FUENTE := preload("res://fuentes/pixelify_sans.woff")
const TIEMPOS := "user://tiempos_caminos.txt"
## Lo que ya habría hecho quien llega hasta aquí jugando
const ANTES := ["kitovu_despierta", "kuku_devuelta", "cetro_recibido", "mapa_partido", "portal_raiz", "visto/prados_del_eco",
	"visto/cuna_de_musgo", "bibi_conocida", "bibi_aldea_viva", "camino_bosque", "camino_cienaga", "camino_campo"]
## título, escena, con quién se habla, marca del encargo, marca de haberlo entregado y misión
const CAMINOS := [
	["Las cabras de Mbuzi", "canada_eco", "mbuzi", "encargo_mbuzi", "mbuzi_cencerros", "cabras_mbuzi"],
	["La carrera de Kasia", "orilla_juncos", "kasia", "encargo_kasia", "kasia_remos", "carrera_kasia"],
	["Fuko, perdido", "camino_cobrizo", "fuko", "encargo_fuko", "fuko_campanillas", "fuko_perdido"],
	["El pez gordo de Korongo", "las_pasarelas", "korongo", "encargo_korongo", "korongo_nasas", "nasas_korongo"],
	["Por donde pisa Sungura", "senda_surcos", "sungura", "encargo_sungura", "sungura_mazorcas", "mazorcas_sungura"],
]

var _camino := -1
var _empezo := 0.0
var _tardado := {}
var _lienzo := Control.new()


func _ready() -> void:
	layer = 90
	process_mode = Node.PROCESS_MODE_ALWAYS
	Estado.ruta_partida = "user://partida_probar.json"
	get_tree().current_scene = null          # así sobrevive a los cambios de escena
	RenderingServer.set_default_clear_color(PIEL.NOCHE_FONDO)
	_lienzo.set_anchors_preset(Control.PRESET_FULL_RECT)
	_lienzo.draw.connect(_dibujar)
	add_child(_lienzo)
	Estado.marca_puesta.connect(_al_poner_marca)


func _input(ev: InputEvent) -> void:
	if not (ev is InputEventKey and ev.pressed and not ev.echo) or Estado.cambiando:
		return
	var n: int = ev.keycode - KEY_0
	if n == 0 and _camino >= 0 and (visible or not get_tree().paused):
		visible = not visible
		get_tree().paused = visible
		_lienzo.queue_redraw()
	elif visible and n >= 1 and n <= CAMINOS.size():
		ir(n - 1)
	else:
		return
	get_viewport().set_input_as_handled()


func ir(i: int) -> void:
	_camino = i
	Estado.jugando = false
	Estado.olvidar_todo()
	for m in ANTES:
		Estado.marcar(m)
	Estado.extra["mision_seguida"] = CAMINOS[i][5]
	Estado.ir_a(CAMINOS[i][1], "")
	await get_tree().scene_changed
	visible = false
	await get_tree().physics_frame
	await get_tree().physics_frame
	var maisha: CharacterBody2D = get_tree().get_first_node_in_group("maisha")
	for a in get_tree().get_nodes_in_group("aldeanos"):
		if a.id == CAMINOS[i][2]:
			for hueco in [Vector2(0, 40), Vector2(-40, 8), Vector2(40, 8), Vector2(0, -40)]:
				if not maisha.test_move(Transform2D(0.0, a.global_position + hueco), Vector2.ZERO):
					maisha.global_position = a.global_position + hueco
					break
	get_viewport().get_camera_2d().reset_smoothing()


func _al_poner_marca(marca: String) -> void:
	if _camino < 0:
		return
	var c: Array = CAMINOS[_camino]
	if marca == c[3]:
		_empezo = Estado.tiempo_jugado
	elif marca == c[4]:
		var s := int(Estado.tiempo_jugado - _empezo)
		_tardado[_camino] = "%d:%02d" % [s / 60, s % 60]
		var f := FileAccess.open(TIEMPOS, FileAccess.READ_WRITE if FileAccess.file_exists(TIEMPOS) else FileAccess.WRITE)
		f.seek_end()
		f.store_line("%s  %s  %s" % [Time.get_datetime_string_from_system(false, true), c[1], _tardado[_camino]])


func _dibujar() -> void:
	PIEL.caja(_lienzo, Rect2(130, 50, 380, 260))
	_texto(Vector2(154, 84), "¿Qué camino pruebas?", PIEL.ROJO)
	for i in CAMINOS.size():
		_texto(Vector2(154, 122 + i * 28), "%d   %s" % [i + 1, CAMINOS[i][0]], PIEL.TINTA)
		_texto(Vector2(440, 122 + i * 28), _tardado.get(i, ""), PIEL.VERDE)
	_texto(Vector2(154, 280), "0   volver a esta lista cuando quieras", PIEL.TINTA_SUAVE)


func _texto(pos: Vector2, texto: String, color: Color) -> void:
	_lienzo.draw_string(FUENTE, pos, texto, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, color)
