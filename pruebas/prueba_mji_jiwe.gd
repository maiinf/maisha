extends Node
## Prueba automática de Mji-Jiwe, la Ciudad del Cráter (Asterhaul): se llega por la Puerta del Cráter del
## Desfiladero, suena su música, Maisha piensa al llegar, los muros entre terrazas, Mhunzi (el Arte de la Tierra y el
## mapa), los artesanos en gris y las Esquirlas (cualquiera vale), los Yunques de Memoria, los hornos-diapasón (los
## de la terraza media abren el Mercado de Chuma; todos, los Cristales de Mwamba), las misiones y la vuelta.
## Se ejecuta sin abrir el editor:  godot --headless --path . res://pruebas/ejecutar.tscn -- prueba_mji_jiwe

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
	for i in 200:
		if not dialogo.hablando:
			await _esperar(0.4)
			if not dialogo.hablando:
				return
		dialogo.pasar()
		await _esperar(0.08)


func _ir(escena: String, puerta: String, nombre: String) -> void:
	Estado.ir_a(escena, puerta)
	for i in 300:
		if _escena() == nombre and not Estado.cambiando:
			break
		await get_tree().process_frame
	await _esperar(1.0)


func _sitio(x: int, y: int) -> Vector2:
	return Vector2(x, y) * 16.0 + Vector2(8, 14)


## El nodo de `grupo` más cercano a una casilla
func _cerca(grupo: String, x: int, y: int) -> Node2D:
	var mejor: Node2D = null
	for n in get_tree().get_nodes_in_group(grupo):
		if mejor == null or (n as Node2D).global_position.distance_to(_sitio(x, y)) < mejor.global_position.distance_to(_sitio(x, y)):
			mejor = n
	return mejor


## Maisha se pone junto a `algo`, lo mira y embiste
func _cargar(m: CharacterBody2D, algo: Node2D, desde: Vector2) -> bool:
	m.global_position = algo.global_position + desde
	m.mirar(-desde.normalized())
	m.aliento = m.aliento_maximo()
	m.set("_espera_carga", 0.0)
	var si: bool = m.carga()
	await _esperar(0.6)
	return si


func _hablar(m: CharacterBody2D, quien: Node2D) -> void:
	m.global_position = quien.global_position + Vector2(0, 14)
	quien.interactuar()
	await _leer_dialogo()


func _vecino(id: String) -> Node2D:
	for n in get_tree().get_nodes_in_group("interactuables"):
		if n.get("id") == id:
			return n
	return null


func _artesano(nombre: String) -> Node2D:
	for n in get_tree().get_nodes_in_group("escribas"):
		if n.nombre == nombre:
			return n
	return null


func _yunques_despiertos() -> int:
	var n := 0
	for y in get_tree().get_nodes_in_group("yunques_memoria"):
		if (y.get_child(0) as Sprite2D).frame == 1:
			n += 1
	return n


## Las casillas a las que se llega andando desde una
func _alcanzables(m: CharacterBody2D, desde: Vector2i) -> Dictionary:
	var vistas := {desde: true}
	var cola: Array[Vector2i] = [desde]
	while not cola.is_empty():
		var c: Vector2i = cola.pop_back()
		var aqui := Transform2D(0.0, Vector2(c) * 16.0 + Vector2(8, 8))
		for d: Vector2i in [Vector2i.UP, Vector2i.DOWN, Vector2i.LEFT, Vector2i.RIGHT]:
			if not vistas.has(c + d) and Rect2i(1, 0, 75, 58).has_point(c + d) and not m.test_move(aqui, Vector2(d) * 16.0):
				vistas[c + d] = true
				cola.append(c + d)
	return vistas


func _se_llega(vistas: Dictionary, c: Vector2i) -> bool:
	for x in range(-2, 3):
		for y in range(-1, 3):
			if vistas.has(c + Vector2i(x, y)):
				return true
	return false


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	Estado.olvidar_todo()
	for marca in ["cetro_recibido", "sigilia_libre", "cetro_nexo", "desfiladero_llegada", "carga_sismica", "mwamba_pulso", "mwamba_hablado",
			"mauti_desfiladero_libre", "desfiladero/muro_puerta", "puerta_crater_abierta"]:
		Estado.marcar(marca)
	Estado.dar("esquirla_estrella")
	Estado.jugando = true

	print("Llegar a Mji-Jiwe:")
	await _ir("desfiladero_meteorito", "oeste", "DesfiladeroMeteorito")
	var m := get_tree().get_first_node_in_group("maisha") as CharacterBody2D
	var paso: Node2D = null
	for p in get_tree().get_nodes_in_group("puertas"):
		if p.id == "crater":
			paso = p
	_comprobar(paso != null and paso.destino == "mji_jiwe", "la Puerta del Cráter lleva a la ciudad")
	m.global_position = paso.global_position + Vector2(0, 26)
	Input.action_press("mover_arriba")
	for i in 200:
		if _escena() == "MjiJiwe":
			break
		await get_tree().process_frame
	Input.action_release("mover_arriba")
	await _esperar(1.0)
	_comprobar(_escena() == "MjiJiwe", "andando por ella se llega a Mji-Jiwe (%s)" % _escena())
	_comprobar(Sonido.musica_actual == "mji_jiwe", "suena «La ciudad dentro del cráter» (%s)" % Sonido.musica_actual)
	m = get_tree().get_first_node_in_group("maisha") as CharacterBody2D
	_comprobar(m.global_position.x < 80.0, "Maisha aparece en la entrada del suroeste (%s)" % m.global_position)
	await _esperar(1.0)
	await _leer_dialogo()
	_comprobar(Estado.tiene("mji_jiwe_llegada"), "piensa al llegar")
	m.global_position = _sitio(37, 19)
	Input.action_press("mover_arriba")
	await _esperar(1.0)
	Input.action_release("mover_arriba")
	_comprobar(m.global_position.y > 17.0 * 16.0, "el muro entre terrazas no se atraviesa (%.0f)" % m.global_position.y)
	m.global_position = _sitio(26, 20)
	Input.action_press("mover_abajo")
	Input.action_press("mover_derecha")
	await _esperar(1.2)
	Input.action_release("mover_abajo")
	Input.action_release("mover_derecha")
	_comprobar(m.global_position.y > _sitio(26, 22).y, "por los pasos de las diagonales sí se baja (%s)" % m.global_position)

	print("Mhunzi:")
	_comprobar(get_tree().get_nodes_in_group("yunques_memoria").size() == 12 and _yunques_despiertos() == 1, "doce Yunques de Memoria; el de Mwamba ya canta (%d)" % _yunques_despiertos())
	await _hablar(m, _vecino("mhunzi"))
	_comprobar(Estado.tiene("arte_tierra") and Estado.tiene("mapa_asterhaul"), "despierta el Arte de la Tierra y da el mapa de Asterhaul")
	_comprobar(Misiones.estado(Misiones.buscar("yunques_memoria")) == "activa", "empieza el encargo de los doce yunques")
	_comprobar(_vecino("mauti") != null and _vecino("mwamba") != null and _vecino("chuma") != null, "Mauti, Mwamba y Chuma están en la ciudad")

	print("Las casas y las calles:")
	var ciudad := get_tree().current_scene
	var andando := _alcanzables(m, Vector2i(3, 45))
	var sitios: Array = ciudad.VECINDARIO.map(func(v: Array) -> Vector2i: return v[1]) + ciudad.VERJAS.map(func(v: Array) -> Vector2i: return v[0]) \
		+ ciudad.CASAS.values().map(func(v: Array) -> Vector2i: return v[0]) + [ciudad.POZO, ciudad.MERCADO, ciudad.GRAN_FORJA[0], ciudad.TALLER_MWAMBA[0]]
	for grupo in ["aldeanos", "hornos_diapason", "yunques_memoria", "recogibles"]:
		sitios += get_tree().get_nodes_in_group(grupo).map(func(n: Node2D) -> Vector2i: return Vector2i(n.global_position / 16.0))
	var lejos := sitios.filter(func(c: Vector2i) -> bool: return not _se_llega(andando, c))
	_comprobar(sitios.size() > 45 and lejos.is_empty(), "se llega andando a las %d cosas de la ciudad (sin llegar: %s)" % [sitios.size(), lejos])
	var filas: PackedStringArray = ciudad.get_node("Region")._filas
	var en_muro := []
	for c: Vector2i in ciudad.FAROLAS + ciudad.CALLE.values().reduce(func(a: Array, v: Array) -> Array: return a + v[0], []):
		if filas[c.y][c.x] == "0":
			en_muro.append(c)
	_comprobar(en_muro.is_empty(), "nada de la calle está encima de un muro (%s)" % [en_muro])
	var donde := m.global_position
	m.global_position = _sitio(10, 14)
	await ciudad._sacar_de_las_casas()
	_comprobar(m.global_position.distance_to(_sitio(17, 29)) < 30.0, "una partida guardada dentro de una casa nueva sale a la terraza")
	m.global_position = donde

	print("Los artesanos en gris:")
	_comprobar(get_tree().get_nodes_in_group("escribas").size() == 8, "hay ocho artesanos en la ciudad")
	var jabali := _artesano("jabali")
	_comprobar(jabali.id == "jabali_gris", "Jabali está en gris")
	await _hablar(m, jabali)
	_comprobar(Estado.tiene("jabali_pulso") and Estado.cuantos("esquirla_estrella") == 0, "con una Esquirla recupera el pulso")
	await _esperar(1.2)
	await _leer_dialogo()
	_comprobar(jabali.id == "jabali" and Estado.tiene("jabali_hablado"), "le vuelve el color y habla")
	_comprobar(ciudad._casas["jabali"][0].frame == 1 and ciudad._casas["jabali"][1].encendida and ciudad._casas["kokoto"][0].frame == 0,
			"se enciende su casa (y echa humo), y solo la suya")
	_comprobar(ciudad._farolas.filter(func(f: Sprite2D) -> bool: return f.frame == 1).size() == 2, "y una farola por yunque")
	_comprobar(_yunques_despiertos() == 2, "y canta otro yunque (%d)" % _yunques_despiertos())
	var kokoto := _artesano("kokoto")
	await _hablar(m, kokoto)
	_comprobar(not Estado.tiene("kokoto_pulso"), "sin Esquirla, Kokoto sigue en gris")
	m.global_position = _cerca("recogibles", 58, 48).global_position
	await _esperar(0.5)
	_comprobar(Estado.cuantos("esquirla_estrella") == 1 and Estado.tiene("esquirla/mji_jiwe_sur"), "hay una Esquirla escondida al sur")
	await _hablar(m, kokoto)
	await _esperar(1.2)
	await _leer_dialogo()
	_comprobar(Estado.tiene("kokoto_pulso") and _yunques_despiertos() == 3, "cualquier Esquirla vale: Kokoto despierta (%d yunques)" % _yunques_despiertos())

	print("Los hornos-diapasón:")
	var hornos := get_tree().get_nodes_in_group("hornos_diapason")
	_comprobar(hornos.size() == 6, "hay seis hornos de calle")
	await _hablar(m, _vecino("chuma"))
	_comprobar(not Estado.tiene("mercado_escoria"), "el Mercado está cerrado")
	for i in 3:
		await _cargar(m, hornos[i], Vector2(0, 20))
	_comprobar(hornos[0].encendido and not Estado.tiene("mercado_escoria"), "con tres de la terraza media, aún no")
	await _cargar(m, hornos[3], Vector2(0, 20))
	await _esperar(0.3)
	_comprobar(Estado.tiene("mercado_escoria"), "con los cuatro, Chuma abre el Mercado de la Escoria")
	_comprobar(Misiones.estado(Misiones.buscar("mji_jiwe")) == "hecha", "misión «La Ciudad del Cráter» cumplida")
	await _hablar(m, _vecino("mwamba"))
	_comprobar(not Estado.tiene("mwamba_cristales"), "Mwamba pide los seis")
	for i in [4, 5]:
		await _cargar(m, hornos[i], Vector2(0, 20))
	_comprobar(Estado.tiene("hornos_mji_jiwe"), "los seis hornos arden")
	var cristales := Tienda.cristales()
	await _hablar(m, _vecino("mwamba"))
	_comprobar(Estado.tiene("mwamba_cristales") and Tienda.cristales() == cristales + 3, "Mwamba da 3 Cristales (%d → %d)" % [cristales, Tienda.cristales()])

	print("El Mercado de la Escoria:")
	_vecino("chuma").interactuar()
	var tienda: CanvasLayer = null
	for i in 60:
		for n in get_tree().current_scene.get_children():
			if n.get("tendero") == "chuma":
				tienda = n
		if tienda != null:
			break
		await get_tree().process_frame
		var dialogo := get_tree().get_first_node_in_group("dialogo")
		if dialogo.hablando:
			dialogo.pasar()
		await _esperar(0.08)
	_comprobar(tienda != null and tienda.abierto and Estado.tiene("chuma_abierto"), "con el Mercado abierto, Chuma abre su tienda")
	var lista: Array = tienda.call("_lista")
	_comprobar(lista.size() == 4, "vende cuatro cosas (%d)" % lista.size())
	Estado.extra["cristales_gastados"] = 0
	Estado.marcar("rango/oro/prueba_chuma")
	var antes := Artes.ritmo_aliento()
	_comprobar(Tienda.comprar("fuelle_rescoldo") == "ok" and Estado.tiene("fuelle_rescoldo"), "se compra el Fuelle de rescoldo")
	_comprobar(is_equal_approx(Artes.ritmo_aliento(), antes * 1.15), "y el Aliento se recupera un 15 % más rápido")
	tienda.cerrar()
	await _esperar(0.6)

	print("Volver:")
	await _ir("mji_jiwe", "desfiladero", "MjiJiwe")
	_comprobar(_artesano("jabali").id == "jabali" and _yunques_despiertos() == 3, "al volver, los artesanos y los yunques siguen despiertos")
	_comprobar(get_tree().get_nodes_in_group("hornos_diapason").all(func(h: Node) -> bool: return h.encendido), "y los hornos, encendidos")
	await _ir("desfiladero_meteorito", "crater", "DesfiladeroMeteorito")
	m = get_tree().get_first_node_in_group("maisha") as CharacterBody2D
	_comprobar(m.global_position.distance_to(_sitio(73, 8)) < 48.0, "de vuelta al Desfiladero se sale por la Puerta del Cráter (%s)" % m.global_position)

	print("RESULTADO: ", "todo correcto" if _fallos == 0 else "%d fallos" % _fallos)
	get_tree().quit(_fallos)
