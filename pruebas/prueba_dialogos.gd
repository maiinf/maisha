extends Node
## Los TEXTOS de los diálogos: que caben en su caja, que no hay claves repetidas ni líneas calcadas,
## y que una línea «@Maisha: …» la dice Maisha.

const CHARLA := preload("res://scripts/mundo/charla.gd")
const FUENTE := preload("res://fuentes/pixelify_sans.woff")

const Dialogo := preload("res://scripts/interfaz/dialogo.gd")

var _fallos := 0


func _comprobar(cond: bool, texto: String) -> void:
	print(("  bien: " if cond else "  FALLO: ") + texto)
	if not cond:
		_fallos += 1


func _ready() -> void:
	print("Los textos:")
	var claves := {}
	var repetidas := []
	for ruta in CHARLA.ARCHIVOS:
		for k: String in (load(ruta) as JSON).data:
			if claves.has(k) and k != "_ayuda":
				repetidas.append(k)
			claves[k] = true
	_comprobar(repetidas.is_empty(), "cada personaje tiene su clave (repetidas: %s)" % [repetidas])

	var no_caben := []
	var calcadas := []
	var monologos := []
	var vistas := {}
	var total := 0
	for id: String in CHARLA.datos():
		if id == "_ayuda":
			continue
		var p: Dictionary = CHARLA.datos()[id]
		for conv: Dictionary in p["conversaciones"]:
			var estilo := String(conv.get("estilo", p.get("estilo", "normal")))
			var partes := [conv.get("lineas", []), conv.get("despues", []), conv.get("tras_historia", [])]
			for h: Dictionary in conv.get("historia", []):
				partes.append(h["lineas"])
			for i in partes.size():
				# con ilustración, el narrador habla en la caja grande de abajo
				var caja: Rect2 = Dialogo.CAJA_NARRADOR if estilo == "narrador" and i < 3 else Dialogo.CAJA
				var seguidas := 0
				for l: String in partes[i]:
					total += 1
					var texto := _limpia(l)
					var alto := FUENTE.get_multiline_string_size(texto, HORIZONTAL_ALIGNMENT_LEFT, caja.size.x - 24, 16).y
					var lineas := roundi(alto / FUENTE.get_height(16))
					if lineas * (FUENTE.get_height(16) - 1.0) > caja.size.y - 9:
						no_caben.append("%s: %s" % [id, texto])
					if texto.length() > 30 and vistas.get(texto, id) != id:
						calcadas.append("%s y %s: %s" % [id, vistas[texto], texto])
					vistas[texto] = id
					seguidas = 0 if l.begins_with("@") else seguidas + 1
					if estilo == "normal" and seguidas > 6:
						monologos.append(id)
	_comprobar(total > 1400 and no_caben.is_empty(), "las %d líneas caben en su caja (no caben: %s)" % [total, no_caben])
	_comprobar(calcadas.is_empty(), "nadie dice lo mismo que otro (%s)" % [calcadas])
	_comprobar(monologos.is_empty(), "nadie habla más de seis líneas seguidas (%s)" % [monologos])

	print("Quién habla:")
	var dialogo := Dialogo.new()
	add_child(dialogo)
	dialogo.decir("Mzee Shamba", ["[sonrisa] Hola.", "@Maisha: ¿Dónde estoy?", "En el Kitovu: aquí."], "normal", CHARLA.retrato_de("shamba"))
	await get_tree().process_frame
	_comprobar(dialogo._nombre == "Mzee Shamba" and dialogo._texto.text == "Hola." and dialogo._retrato != null, "empieza Shamba, con su retrato")
	dialogo.pasar()
	dialogo.pasar()
	_comprobar(dialogo._nombre == "Maisha" and dialogo._texto.text == "¿Dónde estoy?" and dialogo._retrato == null, "contesta Maisha, con su nombre y sin el retrato de Shamba")
	dialogo.pasar()
	dialogo.pasar()
	_comprobar(dialogo._nombre == "Mzee Shamba" and dialogo._texto.text == "En el Kitovu: aquí." and dialogo._retrato != null, "y sigue Shamba")

	print("RESULTADO: " + ("todo correcto" if _fallos == 0 else "%d fallos" % _fallos))
	get_tree().quit(1 if _fallos else 0)


## La línea como se ve en la caja: sin quién la dice, sin la cara y con un número en vez de {objeto}
func _limpia(l: String) -> String:
	var t := Mando.texto(l)
	if t.begins_with("@"):
		t = t.substr(t.find(": ") + 2)
	if t.begins_with("["):
		t = t.substr(t.find("]") + 1).strip_edges()
	return RegEx.create_from_string("\\{\\w+\\}").sub(t, "2", true)
