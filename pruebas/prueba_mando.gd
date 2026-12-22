extends Node
## Prueba automática del mando: toda acción del juego tiene tecla y botón, ningún botón hace dos cosas, los nombres de
## Mando.BOTON son los de project.godot, las ayudas cambian según lo último que se usa y no queda ninguna tecla escrita
## a pelo en los textos de datos/ (van entre llaves: {J}).
## Se ejecuta sin abrir el editor:  godot --headless --path . res://pruebas/ejecutar.tscn -- prueba_mando

const BOTONES := {0: "A", 1: "B", 2: "X", 3: "Y", 4: "Select", 6: "Start", 7: "L3", 8: "R3", 9: "LB", 10: "RB"}
const EJES := {"0+": "Stick", "0-": "Stick", "1+": "Stick", "1-": "Stick", "2+": "RS→", "4+": "LT", "5+": "RT"}
const TECLAS := {"Space": "Espacio", "Escape": "Esc", "W": "WASD", "A": "WASD", "S": "WASD", "D": "WASD"}

var _fallos := 0


func _comprobar(condicion: bool, mensaje: String) -> void:
	if condicion:
		print("  bien: ", mensaje)
	else:
		_fallos += 1
		print("  FALLO: ", mensaje)


func _enviar(evento: InputEvent) -> void:
	Input.parse_input_event(evento)
	Input.flush_buffered_events()
	await get_tree().process_frame


func _textos(ruta: String) -> Array:
	var lista := []
	for d in DirAccess.get_directories_at(ruta):
		if d != "mapas":
			lista.append_array(_textos(ruta + "/" + d))
	for f in DirAccess.get_files_at(ruta):
		if f.ends_with(".json"):
			lista.append(ruta + "/" + f)
	return lista


func _ready() -> void:
	print("Tecla y botón para todo:")
	var de_quien := {}
	for accion in InputMap.get_actions():
		if not ProjectSettings.has_setting("input/" + accion) or String(accion).begins_with("ui_"):
			continue
		var teclas := []
		var botones := []
		for e in InputMap.action_get_events(accion):
			var clave := ""
			if e is InputEventKey:
				var nombre := OS.get_keycode_string(e.physical_keycode)
				teclas.append(TECLAS.get(nombre, nombre))
			elif e is InputEventJoypadButton:
				clave = "botón %d" % e.button_index
				botones.append(BOTONES.get(e.button_index, ""))
			elif e is InputEventJoypadMotion:
				clave = "%d%s" % [e.axis, "+" if e.axis_value > 0.0 else "-"]
				botones.append(EJES.get(clave, ""))
			if clave != "":
				_comprobar(not de_quien.has(clave), "%s: %s es solo suyo" % [accion, clave])
				de_quien[clave] = accion
		_comprobar(not teclas.is_empty() and not botones.is_empty(), "%s tiene tecla y botón" % accion)
		_comprobar(teclas.any(func(t: String) -> bool: return Mando.BOTON.get(t, "?") in botones),
			"%s: la ayuda enseña su botón %s" % [accion, botones])

	print("Lo último que se usa:")
	var stick := InputEventJoypadMotion.new()
	stick.axis = JOY_AXIS_RIGHT_X
	stick.axis_value = 1.0
	await _enviar(stick)
	_comprobar(Input.is_action_pressed("cambiar_sigilo"), "el stick derecho cambia de sigilo")
	_comprobar(Mando.tecla("J") == "X" and Mando.tecla("E / Clic") == "A" and Mando.tecla("↑↓ / Ratón") == "↑↓", "con el mando, las ayudas enseñan botones")
	_comprobar(Mando.texto("Pulsa {J} o {R}") == "Pulsa X o RS→", "y los textos también")
	var roce := InputEventJoypadMotion.new()
	roce.axis = JOY_AXIS_RIGHT_X
	roce.axis_value = 0.1
	var letra := InputEventKey.new()
	letra.physical_keycode = KEY_J
	letra.pressed = true
	await _enviar(letra)
	await _enviar(roce)
	_comprobar(not Input.is_action_pressed("cambiar_sigilo"), "al soltar el stick, se suelta")
	_comprobar(Mando.tecla("J") == "J" and Mando.texto("Pulsa {J}") == "Pulsa J", "con el teclado, teclas (y un roce del stick no cuenta)")

	print("Los textos:")
	var suelta := RegEx.create_from_string("\\([A-Z]\\)|\\btecla [A-Z0-9]\\b|, [A-Z]\\)|\\b[Pp]ulsa [A-Z]\\b|\\b[Mm]antén [A-Z]\\b|\\bcon [B-Z]\\b|\\bTab\\b(?!\\})")
	var rutas := _textos("res://datos")
	_comprobar(rutas.size() > 5, "se leen los textos de datos/ (%d archivos)" % rutas.size())
	for ruta: String in rutas:
		var mal := suelta.search(FileAccess.get_file_as_string(ruta))
		_comprobar(mal == null, "%s: sin teclas a pelo%s" % [ruta.get_file(), "" if mal == null else " («%s»)" % mal.get_string()])

	print()
	print("RESULTADO: todo correcto" if _fallos == 0 else "RESULTADO: %d fallos" % _fallos)
	get_tree().quit(1 if _fallos else 0)
