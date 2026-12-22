extends Node
## Prueba automática de Maandiko, la Ciudad-Archivo (Sigilia): se llega desde el Paso de la Escarcha, están la plaza
## con su fuente, el Gran Archivo, las casas y los vecinos (Kalamu, Wino, Mauti, Taa y los escribas en blanco), Kalamu
## da el trozo del norte del mapa, los charcos de Tinta Quieta tapan las salidas y se derriten con el sigilo, la
## música y la misión.
## Se ejecuta sin abrir el editor:  godot --headless --path . res://pruebas/ejecutar.tscn -- prueba_maandiko

var _fallos := 0


func _comprobar(condicion: bool, mensaje: String) -> void:
	if condicion:
		print("  bien: ", mensaje)
	else:
		_fallos += 1
		print("  FALLO: ", mensaje)


func _esperar(s: float) -> void:
	await get_tree().create_timer(s).timeout


func _escena() -> String:
	var e := get_tree().current_scene
	return e.name if e else ""


func _leer_dialogo() -> void:
	var dialogo := get_tree().get_first_node_in_group("dialogo")
	for i in 160:
		if not dialogo.hablando:
			await _esperar(0.3)
			if not dialogo.hablando:
				return
		dialogo.pasar()
		await _esperar(0.08)


func _vecino(id: String) -> Node:
	for a in get_tree().get_nodes_in_group("aldeanos"):
		if a.id == id:
			return a
	return null


## Las casillas a las que se llega andando (de una a otra, sin chocar)
func _alcanzables(m: CharacterBody2D, desde: Vector2i) -> Dictionary:
	var vistas := {desde: true}
	var cola: Array[Vector2i] = [desde]
	while not cola.is_empty():
		var c: Vector2i = cola.pop_back()
		var aqui := Transform2D(0.0, Vector2(c) * 16.0 + Vector2(8, 8))
		for d: Vector2i in [Vector2i.UP, Vector2i.DOWN, Vector2i.LEFT, Vector2i.RIGHT]:
			if not vistas.has(c + d) and Rect2i(0, 0, 72, 56).has_point(c + d) and not m.test_move(aqui, Vector2(d) * 16.0):
				vistas[c + d] = true
				cola.append(c + d)
	return vistas


func _cerca(vistas: Dictionary, donde: Vector2) -> bool:
	var c := Vector2i(donde / 16.0)
	for x in range(-2, 3):
		for y in range(-1, 3):
			if vistas.has(c + Vector2i(x, y)):
				return true
	return false


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	Estado.olvidar_todo()
	for m in ["cetro_recibido", "visto/cuna_de_musgo", "primer_arbol_libre", "mauti_libre", "paso_escarcha",
			"escarcha_llegada", "escarcha_racha", "taa_nombre", "sigilo_fuego", "puerta_sellada_abierta"]:
		Estado.marcar(m)
	Estado.jugando = true
	_comprobar(Misiones.estado(Misiones.buscar("maandiko")) == "activa", "con la Puerta Sellada abierta aparece la misión «La Ciudad-Archivo»")

	print("La llegada:")
	Estado.ir_a("maandiko", "paso")
	for i in 300:
		if _escena() == "Maandiko" and not Estado.cambiando:
			break
		await get_tree().process_frame
	await _esperar(1.0)
	_comprobar(_escena() == "Maandiko" and Estado.tiene("maandiko"), "se llega a Maandiko por el sur")
	_comprobar(Sonido.musica_actual == "maandiko", "suena «Las calles del Índice»")
	await _esperar(1.0)
	await _leer_dialogo()
	_comprobar(Estado.tiene("maandiko_llegada"), "Maisha ve la ciudad en blanco al llegar")

	print("La ciudad:")
	var region := get_tree().current_scene.get_node("Region")
	var filas: PackedStringArray = region._filas
	var cuenta := {}
	for f in filas:
		for c in f:
			cuenta[c] = cuenta.get(c, 0) + 1
	_comprobar(cuenta.get("ḃ", 0) == 1 and cuenta.get("ḟ", 0) == 1, "el Gran Archivo y la fuente de la plaza")
	var ciudad := get_tree().current_scene
	_comprobar(ciudad._casas.size() == 8 and cuenta.get("ḱ", 0) == 1, "una casa para cada escriba y la de Kalamu")
	_comprobar(ciudad._casas.values().all(func(s: Sprite2D) -> bool: return s.frame == 0), "y las ocho a oscuras")
	_comprobar(cuenta.get("ṗ", 0) >= 4 and cuenta.get("ṫ", 0) == 1, "los puestos del mercado y el taller de Taa")
	for id in ["kalamu", "mauti", "wino", "taa"]:
		_comprobar(_vecino(id) != null, "%s está en la ciudad" % id)
	var blancos := get_tree().get_nodes_in_group("aldeanos").filter(func(a: Node) -> bool: return a.is_in_group("escribas") and String(a.id).ends_with("_blanco"))
	_comprobar(blancos.size() >= 5, "escribas en blanco por las calles (%d)" % blancos.size())

	var m := get_tree().get_first_node_in_group("maisha") as CharacterBody2D
	var andando := _alcanzables(m, Vector2i(36, 32))
	for n: Node2D in get_tree().get_nodes_in_group("aldeanos") + get_tree().get_nodes_in_group("faroles_runicos") + get_tree().get_nodes_in_group("charcos_tinta"):
		_comprobar(_cerca(andando, n.global_position), "se llega andando a la casilla %s" % Vector2i(n.global_position / 16.0))
	for c: Vector2i in ciudad.CASAS.values() + ciudad.VECINDARIO.map(func(v: Array) -> Vector2i: return v[1]) + ciudad.FICHAS.map(func(f: Array) -> Vector2i: return f[1]) + [ciudad.ARCHIVO, Vector2i(36, 54)]:
		_comprobar(_cerca(andando, Vector2(c) * 16.0 + Vector2(8, 24)), "y a la puerta, la ficha o la salida de %s" % c)
	var donde := m.global_position
	m.global_position = Vector2(8, 18) * 16.0
	await ciudad._sacar_de_las_casas()
	_comprobar(m.global_position.distance_to(Vector2(36, 32) * 16.0) < 30.0, "una partida guardada dentro de una casa nueva sale a la plaza")
	m.global_position = donde
	Estado.marcar("chapa_nombre")
	_comprobar(ciudad._casas["chapa"].frame == 1 and ciudad._casas["wimbo"].frame == 0, "al volver el nombre de Chapa se enciende su casa, y solo la suya")

	print("Kalamu y el mapa:")
	var kalamu := _vecino("kalamu")
	m.global_position = (kalamu as Node2D).global_position + Vector2(-18, 6)
	kalamu.interactuar()
	await _leer_dialogo()
	await _esperar(0.5)
	_comprobar(Estado.tiene("mapa_norte") and Estado.tiene("kalamu_conocida"), "Kalamu da el trozo del norte del mapa")
	_comprobar(Misiones.estado(Misiones.buscar("maandiko")) == "hecha", "y la misión se cumple")

	print("La Tinta Quieta de las salidas:")
	var charcos := get_tree().get_nodes_in_group("charcos_tinta")
	_comprobar(charcos.size() == 3, "tres charcos tapan las salidas (%d)" % charcos.size())
	var charco: Node2D = charcos[0]
	for i in 3:
		m.global_position = charco.global_position + Vector2(24, 0)
		m.mirar(Vector2.LEFT)
		m.aliento = m.aliento_maximo()
		await _esperar(0.8)
		m.sigilo()
		await _esperar(0.5)
	await _esperar(0.7)
	_comprobar(not is_instance_valid(charco) or not charco.is_in_group("charcos_tinta"), "con tres sigilos de fuego, el charco se derrite")
	var marca := "charco/maandiko/4,25/3"
	_comprobar(Estado.tiene(marca), "y no vuelve")

	_comprobar(Estado.tiene("calle_deshelada"), "con la primera calle deshelada...")

	print("La tienda de Wino:")
	var wino := _vecino("wino")
	m.global_position = (wino as Node2D).global_position + Vector2(-18, 6)
	wino.interactuar()
	var tienda: CanvasLayer = null
	for i in 200:
		tienda = get_tree().get_first_node_in_group("tienda") as CanvasLayer
		if tienda and tienda.abierto:
			break
		var d := get_tree().get_first_node_in_group("dialogo")
		if d.hablando:
			d.pasar()
		await _esperar(0.08)
	_comprobar(tienda != null and tienda.abierto and tienda.tendero == "wino", "...Wino abre su tienda")
	if tienda:
		var lista: Array = tienda._lista()
		var ids := lista.map(func(a: Dictionary) -> String: return String(a["id"]))
		_comprobar(ids.size() == 3 and "pluma_ligera" in ids and "tinta_viva" in ids and "raquetas" in ids, "vende la pluma, la tinta viva y las raquetas (%s)" % [ids])
		tienda.cerrar()
		await _esperar(0.6)
	Estado.marcar("pluma_ligera")
	m.aliento = m.aliento_maximo()
	var antes: float = m.aliento
	await _esperar(0.8)
	m.sigilo()
	_comprobar(absf((antes - m.aliento) - 12.0) < 0.5, "con la pluma de Wino, el sigilo gasta menos Aliento (%.1f)" % (antes - m.aliento))

	print("Los faroles y Taa:")
	var faroles := get_tree().get_nodes_in_group("faroles_runicos")
	_comprobar(faroles.size() >= 8 and faroles.all(func(f: Node) -> bool: return not f.encendido), "faroles rúnicos apagados por las calles (%d)" % faroles.size())
	var cristales_antes: int = Tienda.cristales()
	for f in faroles:
		f.encender_runa()
	await _esperar(0.3)
	_comprobar(Estado.tiene("faroles_maandiko"), "con todos encendidos, la ciudad se ilumina")
	var taa := _vecino("taa")
	m.global_position = (taa as Node2D).global_position + Vector2(-18, 6)
	taa.interactuar()
	await _leer_dialogo()
	await _esperar(0.3)
	_comprobar(Estado.tiene("taa_premio") and Tienda.cristales() == cristales_antes + 3, "Taa lo agradece: +3 Cristales del Nexo")

	print()
	print("RESULTADO: todo correcto" if _fallos == 0 else "RESULTADO: %d fallos" % _fallos)
	get_tree().quit(1 if _fallos else 0)
