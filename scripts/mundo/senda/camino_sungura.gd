extends Node2D
## EL BANCAL DE SUNGURA (Senda de los Surcos): está sembrado, no se ve dónde, y en la otra punta hay tres mazorcas. Sungura
## lo cruza corriendo y hay que REPETIR SU CAMINO DE MEMORIA:
##   - Sungura espera junto al PALO DE LA CINTA. Al llegar Maisha, corre: cada montón que pisa se enciende un momento y suena
##     con su nota (más aguda cuanto más arriba), así que también se puede recordar de oído.
##   - Luego se repite, del palo al maíz. Si se olvida, se tira de la cinta (Acción) y Sungura corre otra vez.
##   - Si se pisa un montón que no es, se rompe una semilla y bajan dos CUERVOS DE ÓXIDO. Al espantarlos se vuelve a empezar;
##     ese montón se queda pisado (una pista) y, con cada fallo, Sungura corre más despacio y la huella dura más.
##   - Son tres caminos, cada vez más largos. El tercero lo enseña empezando por el final, que es como le gusta contar las cosas.
## Empieza al hablar con Sungura (marca «encargo_sungura»). Lo que se lleva hecho son las mazorcas de la mochila (así las
## partidas guardadas de cuando estaban repartidas por el suelo también valen); con «sungura_mazorcas» el bancal ha brotado.
## Dibujos: arte/mundos/raiz/senda/ monton, maiz y palo (herramientas/pintar_senda.py) y
## arte/personajes/aldeanos/sungura_corre.png (dibujar_aldeanos.py): 0-2 corre, 3 tiesa, 4 brinca, 5 se tapa.

const CUERVO := preload("res://scripts/enemigos/cuervo.gd")
const PIEL := preload("res://scripts/interfaz/piel.gd")
const FUENTE := preload("res://fuentes/pixelify_sans.woff")
const MONTON := preload("res://arte/mundos/raiz/senda/monton.png")
const MAIZ := preload("res://arte/mundos/raiz/senda/maiz.png")
const PALO := preload("res://arte/mundos/raiz/senda/palo.png")
const MAZORCA := preload("res://arte/mundos/raiz/objetos/mazorca.png")
const CORRE := preload("res://arte/personajes/aldeanos/sungura_corre.png")
const CARA := preload("res://arte/personajes/aldeanos/sungura_anim.png")

const LADO := 24.0
const BANCAL := Rect2(68, 1188, 264, 168)             # 11 × 7 montones
const NOTAS := [14, 12, 9, 7, 4, 2, 0]                # semitonos de cada fila (de arriba abajo)
const MARGEN := 5.0                                   # lo que se perdona al rozar un montón de al lado
const DURA := 1.1                                     # lo que tarda en apagarse cada huella

## «camino»: las esquinas, del palo al maíz · «sale» y «acaba»: dónde se pone Sungura junto a cada uno · «paso»: montones por segundo
const RONDAS: Array[Dictionary] = [
	{"camino": [Vector2i(10, 5), Vector2i(7, 5), Vector2i(7, 3), Vector2i(4, 3), Vector2i(4, 1), Vector2i(0, 1)],
		"palo": Vector2(344, 1322), "maiz": Vector2(56, 1230), "sale": Vector2(350, 1302), "acaba": Vector2(52, 1206), "paso": 4.2},
	{"camino": [Vector2i(0, 5), Vector2i(2, 5), Vector2i(2, 1), Vector2i(4, 1), Vector2i(4, 5), Vector2i(6, 5), Vector2i(6, 3), Vector2i(8, 3), Vector2i(8, 6)],
		"palo": Vector2(56, 1322), "maiz": Vector2(272, 1370), "sale": Vector2(50, 1302), "acaba": Vector2(294, 1370), "paso": 5.0},
	{"camino": [Vector2i(5, 6), Vector2i(5, 4), Vector2i(9, 4), Vector2i(9, 2), Vector2i(3, 2), Vector2i(3, 4), Vector2i(1, 4), Vector2i(1, 0)],
		"palo": Vector2(200, 1370), "maiz": Vector2(104, 1187), "sale": Vector2(178, 1370), "acaba": Vector2(126, 1186), "paso": 5.0, "al_reves": true},
]

const FRASES := {
	"ven": ["¡Aquí! ¡En el palo! ¡El de la cinta!", "¡Otro palo! ¡Este! ¡Corre, corre!", "¡Al palo de abajo! ¡Yo salgo desde aquí!"],
	"mira": ["¡Mira, mira, mira! ¡Que voy!", "¿Miras? ¡Voy!", "Esta te la cuento empezando por el final. ¡Mucho mejor!"],
	"turno": ["¡Ya! ¡Tú! ¡Despacio! Bueno, despacio no. ¡Tú!", "¡Te toca! ¿Te acuerdas? ¡Di que sí!", "¡Yo del maíz al palo, tú del palo al maíz!"],
	"espera": ["¡No, no, espérate! ¡Que me lías los pies!", "¡Primero yo! ¡Luego tú! ¡Ahora yo!"],
	"pisa": ["¡Por ahí no! ¡Se empieza en el palo!", "¡Ay, ay, ay! ¡Que está sembrado!"],
	"final": ["¡Eso es el final! A mí también me pasa."],
	"mal": ["¡Ahí había una! ¡Ha hecho crac!", "¡Cuervos! ¡Me tapo!", "¡Esa era de las buenas! Todas son de las buenas."],
	"otra": ["¿Otra vez? ¡Claro! ¡Me encanta correr!", "¡Más despacio! Lo intento. No prometo nada.", "¡Otra, otra, otra!"],
	"bien": ["¡Una! ¡Tienes una! ¡A por la otra!", "¡Dos! ¡No respiro! ¡Queda una!"],
}

enum Fase { QUIETO, BRINCA, ESPERA, MUESTRA, TURNO, GANA, CUERVOS, FIN }


## El palo de la cinta: al tirar, Sungura vuelve a correr
class Palo extends Sprite2D:
	signal tirado
	var radio_interaccion := 26.0
	var altura_bocadillo := 30.0

	func interactuar() -> void:
		tirado.emit()


var fase := Fase.QUIETO
var fallos := 0                           # cuántas semillas se han pisado en todo el encargo
var camino: Array[Vector2i] = []          # los montones buenos del camino que toca, del palo al maíz
var hecho := -1                           # hasta qué montón del camino ha llegado Maisha
var _ronda := 0
var _fallos_ronda := 0
var _por := 0.0                           # por dónde va Sungura en «_puntos»
var _puntos: Array[Vector2] = []
var _luz := {}                            # montón -> cuándo lo ha pisado Sungura
var _pisados := {}                        # los que ha roto Maisha
var _brotado := INF                       # cuándo brota el bancal (INF: todavía no)
var _palo: Palo
var _matas: Array[Sprite2D] = []
var _capa: Node2D
var _lienzo: Control
var _sungura: StaticBody2D
var _su_dibujo: Sprite2D
var _su_casa := Vector2.ZERO
var _maisha: CharacterBody2D
var _dialogo: Node
var _cuervos: Array = []
var _brinco: Tween
var _t := 0.0
var _tiempo := 0.0
var _frase := ""
var _frase_dura := 0.0
var _dichas := {}


func _ready() -> void:
	y_sort_enabled = true
	_capa = Node2D.new()
	_capa.z_index = -6
	_capa.draw.connect(_dibujar_bancal)
	add_child(_capa)
	for i in RONDAS.size():
		var m := Sprite2D.new()
		m.texture = MAIZ
		m.hframes = 2
		m.offset = Vector2(0, -21)
		m.position = RONDAS[i]["maiz"]
		m.frame = 1 if i < sacadas() or Estado.tiene("sungura_mazorcas") else 0
		add_child(m)
		_matas.append(m)
	_palo = Palo.new()
	_palo.texture = PALO
	_palo.offset = Vector2(0, -12)
	_palo.visible = not Estado.tiene("sungura_mazorcas") and sacadas() < 3
	_palo.position = RONDAS[mini(2, sacadas())]["palo"]
	_palo.tirado.connect(_repetir)
	add_child(_palo)
	if not _palo.visible:
		_brotado = -100.0
	var capa := CanvasLayer.new()
	capa.layer = 11
	add_child(capa)
	_lienzo = Control.new()
	_lienzo.set_anchors_preset(Control.PRESET_FULL_RECT)
	_lienzo.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_lienzo.draw.connect(_dibujar_marcador)
	capa.add_child(_lienzo)
	_preparar.call_deferred()


func _preparar() -> void:
	_maisha = get_tree().get_first_node_in_group("maisha")
	_dialogo = get_tree().get_first_node_in_group("dialogo")
	for n in get_tree().get_nodes_in_group("aldeanos"):
		if n.id == "sungura":
			_sungura = n
	_sungura.ha_hablado.connect(_al_hablar)
	_su_dibujo = _sungura.get("_sprite")
	_su_casa = _sungura.global_position
	if _toca():
		_empezar()


func sacadas() -> int:
	return mini(3, Estado.cuantos("mazorca"))


func _toca() -> bool:
	return Estado.tiene("encargo_sungura") and not Estado.tiene("sungura_mazorcas") and sacadas() < 3


func _al_hablar() -> void:
	if fase == Fase.QUIETO and _toca():
		_empezar()
	elif fase == Fase.FIN and Estado.tiene("sungura_mazorcas"):
		fase = Fase.QUIETO
		_vestir_de_correr()
		_brincar(_su_casa, _ponerla_de_frente)


func _empezar() -> void:
	_vestir_de_correr()
	_a_la_ronda()


func _vestir_de_correr() -> void:
	_sungura.set_process(false)                                   # (desde aquí la muevo yo)
	_sungura.collision_layer = 0
	_sungura.remove_from_group("interactuables")
	_su_dibujo.texture = CORRE
	_su_dibujo.hframes = 6
	_su_dibujo.scale = Vector2.ONE


func _ponerla_de_frente() -> void:
	_su_dibujo.texture = CARA
	_su_dibujo.hframes = 4
	_su_dibujo.frame = 0
	_su_dibujo.flip_h = false
	_su_dibujo.position = Vector2.ZERO
	_sungura.collision_layer = 1
	_sungura.set_process(true)
	_sungura.add_to_group("interactuables")


## Prepara el camino que toca: el palo en su sitio y Sungura, de un brinco, a donde vaya a salir
func _a_la_ronda() -> void:
	if _ronda != sacadas():
		_fallos_ronda = 0
	_ronda = sacadas()
	var r := RONDAS[_ronda]
	camino.clear()
	var esquinas: Array = r["camino"]
	for i in esquinas.size() - 1:
		var paso := (esquinas[i + 1] - esquinas[i] as Vector2i).sign()
		var c: Vector2i = esquinas[i]
		while c != esquinas[i + 1]:
			camino.append(c)
			c += paso
	camino.append(esquinas[-1])
	_puntos.assign([r["sale"]] + camino.map(centro) + [r["acaba"]])
	if r.has("al_reves"):
		_puntos.reverse()
	hecho = -1
	_luz.clear()
	_palo.position = r["palo"]
	_cambiar(Fase.BRINCA)
	_brincar(_puntos[0], _cambiar.bind(Fase.ESPERA))


static func centro(c: Vector2i) -> Vector2:
	return BANCAL.position + (Vector2(c) + Vector2(0.5, 0.5)) * LADO


static func monton_en(p: Vector2) -> Vector2i:
	return Vector2i(((p - BANCAL.position) / LADO).floor())


func _cambiar(nueva: Fase) -> void:
	fase = nueva
	_t = 0.0
	_en_grupo(_sungura, "interactuables", nueva == Fase.ESPERA)
	_en_grupo(_palo, "interactuables", nueva == Fase.TURNO)
	# adonde apunta la misión: al palo y, cuando le toca a Maisha, al maíz
	_en_grupo(_palo, "camino_sungura", nueva in [Fase.BRINCA, Fase.ESPERA, Fase.MUESTRA])
	for i in 3:
		_en_grupo(_matas[i], "camino_sungura", nueva == Fase.TURNO and i == _ronda)


func _en_grupo(n: Node, grupo: String, dentro: bool) -> void:
	if dentro:
		n.add_to_group(grupo)
	elif n.is_in_group(grupo):
		n.remove_from_group(grupo)


## Sungura salta por encima de lo que haga falta
func _brincar(hasta: Vector2, al_caer: Callable) -> void:
	if _brinco:
		_brinco.kill()
	var desde := _sungura.global_position
	var lejos := desde.distance_to(hasta)
	_su_dibujo.flip_h = hasta.x < desde.x
	_brinco = create_tween()
	_brinco.tween_method(func(f: float) -> void:
		_sungura.global_position = desde.lerp(hasta, f)
		_su_dibujo.position.y = -sin(f * PI) * minf(56.0, lejos * 0.4)
		_su_dibujo.frame = 1 if f < 0.8 else 2, 0.0, 1.0, clampf(lejos / 190.0, 0.15, 1.2))
	_brinco.tween_callback(al_caer)


func _process(_delta: float) -> void:
	_lienzo.queue_redraw()
	_capa.queue_redraw()


func _physics_process(delta: float) -> void:
	_tiempo += delta
	_frase_dura -= delta
	_encuadrar(delta)
	if _maisha == null or fase in [Fase.QUIETO, Fase.FIN] or _dialogo.hablando:
		return
	var antes := _t
	_t += delta
	var pies := _maisha.global_position
	var dentro := BANCAL.grow(-MARGEN).has_point(pies)
	match fase:
		Fase.ESPERA:
			_su_dibujo.frame = 4 if fmod(_t, 1.6) > 1.3 else 3
			_su_dibujo.position.y = -absf(sin((fmod(_t, 1.6) - 1.3) / 0.3 * PI)) * 7.0 if fmod(_t, 1.6) > 1.3 else 0.0
			_su_dibujo.flip_h = pies.x < _sungura.global_position.x
			if dentro and _frase_dura <= 0.0:
				_decir("pisa")
			elif not dentro and _t > 0.7 and pies.distance_to(_palo.position) < 40.0:
				_decir("mira", _ronda)
				_por = 0.0
				_cambiar(Fase.MUESTRA)
			elif antes <= 0.3 and _t > 0.3 and _frase_dura <= 0.0:
				_decir("ven", _ronda)
		Fase.MUESTRA:
			if dentro:
				_decir("espera")
				_a_la_ronda()
			elif _t > 0.6:
				_correr(delta)
		Fase.TURNO:
			_su_dibujo.frame = 3
			_pisar(pies)
		Fase.CUERVOS:
			_su_dibujo.frame = 5
			_cuervos = _cuervos.filter(func(c: Variant) -> bool: return is_instance_valid(c) and not c.get("_muriendo"))
			if _t > 1.0 and (_cuervos.is_empty() or _t > 30.0):        # (si nadie los espanta, se aburren)
				for c in _cuervos:
					c.queue_free()
				_decir("otra")
				_a_la_ronda()


## Mientras se juega junto al bancal, la cámara lo enseña entero
func _encuadrar(delta: float) -> void:
	var hacia := Vector2.ZERO
	if _maisha and not fase in [Fase.QUIETO, Fase.FIN] and BANCAL.grow(70).has_point(_maisha.global_position):
		hacia = BANCAL.get_center() + Vector2(0, 8) - _maisha.global_position
	if hacia != Vector2.ZERO or Impacto.encuadre != Vector2.ZERO:
		Impacto.encuadre = Impacto.encuadre.lerp(hacia, clampf(delta * 3.0, 0.0, 1.0)).round()


func _exit_tree() -> void:
	Impacto.encuadre = Vector2.ZERO


## Sungura, montón a montón
func _correr(delta: float) -> void:
	var antes := int(_por)
	_por = minf(_por + _ritmo() * delta, _puntos.size() - 1.0)
	var i := mini(int(_por), _puntos.size() - 2)
	var f := _por - i
	if int(_por) != antes and int(_por) < _puntos.size() - 1:
		var c := monton_en(_puntos[int(_por)])
		_luz[c] = _tiempo
		_nota(c)
	_sungura.global_position = _puntos[i].lerp(_puntos[i + 1], f)
	_su_dibujo.position.y = -sin(f * PI) * 9.0
	_su_dibujo.frame = 0 if f < 0.2 else (1 if f < 0.75 else 2)
	if absf(_puntos[i + 1].x - _puntos[i].x) > 1.0:
		_su_dibujo.flip_h = _puntos[i + 1].x < _puntos[i].x
	if _por >= _puntos.size() - 1.0:
		_su_dibujo.position.y = 0.0
		_decir("turno", _ronda)
		_cambiar(Fase.TURNO)


func _ritmo() -> float:
	return float(RONDAS[_ronda]["paso"]) * (1.0 - 0.15 * mini(_fallos_ronda, 3))


func _nota(c: Vector2i) -> void:
	Sonido.efecto("paso_surco", 0.0, null, 0.0, pow(2.0, NOTAS[c.y] / 12.0) * 0.8)


## Le toca a Maisha: ¿el montón que pisa es del camino?
func _pisar(pies: Vector2) -> void:
	if not BANCAL.has_point(pies):
		return
	var c := monton_en(pies)
	var i := camino.find(c)
	if i < 0:
		for bueno in camino:                                      # (rozar el borde de uno de al lado no cuenta)
			if Rect2(BANCAL.position + Vector2(bueno) * LADO, Vector2(LADO, LADO)).grow(MARGEN).has_point(pies):
				return
		if not BANCAL.grow(-MARGEN).has_point(pies):
			return
		if hecho >= 0:
			_fallar(c)
		elif _frase_dura <= 0.0:                                  # (sin haber empezado, solo se avisa)
			_decir("pisa")
	elif i > hecho + 2:                                           # (dos: al doblar una esquina se puede saltar uno)
		if _frase_dura <= 0.0:
			_decir("final")
	elif i > hecho:
		hecho = i
		_nota(c)
		if hecho == camino.size() - 1:
			_ganar()


func _fallar(c: Vector2i) -> void:
	fallos += 1
	_fallos_ronda += 1
	_pisados[c] = true
	hecho = -1
	_cambiar(Fase.CUERVOS)
	_decir("mal")
	Sonido.efecto("zanahoria_arrancar", 2.0)
	Impacto.temblar(1.5, 0.15)
	for lado: float in [-1.0, 1.0]:
		var cuervo: Node2D = CUERVO.new()
		cuervo.zona = self
		cuervo.position = limitar(centro(c) + Vector2(lado * 84.0, -40.0))
		get_parent().add_child(cuervo)
		_cuervos.append(cuervo)


## (lo pide el cuervo: por dónde puede volar)
func limitar(p: Vector2) -> Vector2:
	return p.clamp(BANCAL.position - Vector2(44, 0), BANCAL.end + Vector2(44, 40))


## Tirar de la cinta: que corra otra vez
func _repetir() -> void:
	if fase == Fase.TURNO:
		_decir("otra")
		_a_la_ronda()


func _ganar() -> void:
	_cambiar(Fase.GANA)
	_su_dibujo.frame = 4
	_maisha.set("puede_actuar", false)
	_matas[_ronda].frame = 1
	Sonido.efecto("zanahoria_arrancar")
	var m := Sprite2D.new()
	m.texture = MAZORCA
	m.hframes = 2
	m.position = _matas[_ronda].position
	add_child(m)
	var desde := m.position
	var vuelo := create_tween()
	vuelo.tween_method(func(f: float) -> void:
		m.position = desde.lerp(_maisha.global_position, f)
		m.offset.y = -22.0 + f * 12.0 - sin(f * PI) * 26.0, 0.0, 1.0, 0.6)
	await vuelo.finished
	m.queue_free()
	Estado.dar("mazorca")
	Sonido.efecto("recoger")
	var hud := get_tree().get_first_node_in_group("hud")
	if hud:
		hud.mostrar_mensaje(Estado.texto_recogido("mazorca"))
	_maisha.set("puede_actuar", true)
	if sacadas() < 3:
		_decir("bien", sacadas() - 1)
		_a_la_ronda()
	else:
		_acabar()


## Con las tres, brota el bancal entero desde donde está Maisha y Sungura viene a por ellas
func _acabar() -> void:
	_cambiar(Fase.FIN)
	_frase_dura = 0.0
	_palo.visible = false
	_brotado = _tiempo
	Sonido.efecto("brotes")
	_brincar(_maisha.global_position + Vector2(26, 2), func() -> void:
		_ponerla_de_frente()
		Sonido.fanfarria("tarea")
		_sungura.interactuar())


func _decir(clase: String, cual := -1) -> void:
	var n: int = _dichas.get(clase, 0) if cual < 0 else cual
	_dichas[clase] = n + 1
	_frase = FRASES[clase][n % FRASES[clase].size()]
	_frase_dura = 2.2


func _dibujar_bancal() -> void:
	var dura := DURA * (1.0 + 0.4 * mini(_fallos_ronda, 3))
	for y in 7:
		for x in 11:
			var c := Vector2i(x, y)
			var sitio := Rect2(BANCAL.position + Vector2(c) * LADO, Vector2(LADO, LADO))
			var dibujo := 2 if _pisados.has(c) else 0
			if _tiempo > _brotado + (0.0 if _brotado < 0.0 else centro(c).distance_to(RONDAS[2]["maiz"]) * 0.005):
				dibujo = 3
			_capa.draw_texture_rect_region(MONTON, sitio, Rect2(dibujo * 24, 0, 24, 24))
			var luz := 0.0
			if fase == Fase.MUESTRA or fase == Fase.TURNO:
				luz = clampf(1.0 - (_tiempo - float(_luz.get(c, -100.0))) / dura, 0.0, 1.0)
			if hecho >= 0 and fase in [Fase.TURNO, Fase.GANA] and camino.find(c) in range(hecho + 1):
				luz = 1.0
			if luz > 0.0:
				_capa.draw_texture_rect_region(MONTON, sitio, Rect2(24, 0, 24, 24), Color(1, 1, 1, sqrt(luz)))


## Arriba, cuánto camino llevas y las mazorcas; en grande, a quién le toca; abajo, lo que dice Sungura
func _dibujar_marcador() -> void:
	if fase in [Fase.QUIETO, Fase.FIN] or _dialogo == null or _dialogo.hablando:
		return
	if _maisha.global_position.distance_to(BANCAL.get_center()) > 330.0:
		return
	PIEL.caja(_lienzo, Rect2(228, 6, 184, 30), "cristal", 0.92, true)
	_letrero("Camino", 264.0, 26.0, 16)
	PIEL.medidor(_lienzo, Rect2(296, 17, 58, 8), (hecho + 1.0) / camino.size(), Color("e6a852"))
	for i in 3:
		_lienzo.draw_texture_rect_region(MAZORCA, Rect2(360 + i * 15, 14, 12, 12), Rect2(0, 0, 12, 12),
			Color.WHITE if i < sacadas() else Color(0.1, 0.1, 0.12, 0.6))
	if fase == Fase.MUESTRA:
		_letrero("¡Mira!", 320.0, 72.0, 32)
	elif fase == Fase.TURNO and _t < 1.5:
		_letrero("¡Te toca!", 320.0, 72.0, 32)
	if _frase_dura > 0.0:
		PIEL.frase(_lienzo, CARA, _frase, FUENTE)


func _letrero(texto: String, cx: float, y: float, tam: int) -> void:
	var x := roundf(cx - FUENTE.get_string_size(texto, HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x / 2.0)
	_lienzo.draw_string(FUENTE, Vector2(x + 1, y + 1), texto, HORIZONTAL_ALIGNMENT_LEFT, -1, tam, Color(0, 0, 0, 0.8))
	_lienzo.draw_string(FUENTE, Vector2(x, y), texto, HORIZONTAL_ALIGNMENT_LEFT, -1, tam, PIEL.CREMA)
