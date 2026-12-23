extends Node2D
## FUKO, PERDIDO (Camino Cobrizo): está en el prado, enfrente de su madriguera pero al otro lado del arroyo, y no ve.
## Hay que llevarlo a su casa HACIENDO RUIDO:
##   - Un golpe del cetro se oye cerca; el Latido y las semillas al estallar, desde lejos. Fuko va derecho al último
##     ruido que ha oído y ahí se para. No rodea nada: si en medio hay un árbol, choca; si hay agua, no pasa.
##   - Los TOPOS DE PIEDRA de alrededor también oyen el ruido, y van más deprisa que él. Si uno sale a su lado, Fuko se
##     asusta y sale corriendo. (No se le puede hacer daño.) Se les puede engañar con un ruido lejos o vencerlos.
##   - Cerca de su puerta ya huele la sopa y va él solo.
## Empieza al hablar con Fuko (marca «fuko_guia»). «fuko_puente» recuerda que ya ha cruzado y «fuko_en_casa», que ha
## llegado. («fuko_campanillas» = encargo hecho: se llama así desde que lo que había que buscar eran sus campanillas, y
## las partidas guardadas ya la llevan.)
## Dibujo: arte/personajes/aldeanos/fuko_anda.png (herramientas/dibujar_aldeanos.py): 0-3 anda a tientas, 4 escucha,
## 5 se asusta.

const REGION := preload("res://scripts/mundo/region.gd")
const TOPO := preload("res://scripts/enemigos/topo.gd")
const PIEL := preload("res://scripts/interfaz/piel.gd")
const FUENTE := preload("res://fuentes/pixelify_sans.woff")
const ANDA := preload("res://arte/personajes/aldeanos/fuko_anda.png")
const CARA := preload("res://arte/personajes/aldeanos/fuko_anim.png")

const PERDIDO := Vector2(856, 816)        # dónde está al principio
const PASADO_EL_PUENTE := Vector2(424, 976)
const PUERTA := Vector2(776, 1088)        # la de su madriguera
const TOPOS: Array[Vector2] = [Vector2(712, 792), Vector2(520, 856), Vector2(488, 1040), Vector2(632, 1064)]
const OYE_GOLPE := 105.0                  # hasta dónde oye un golpe del cetro
const OYE_FUERTE := 210.0                 # y el Latido o una semilla que estalla
const PASO := 38.0                        # (Maisha anda a 70)
const PASO_ASUSTADO := 92.0
const SE_ASUSTA := 42.0                   # si un topo sale a esta distancia
const HUELE_SU_CASA := 84.0

const FRASES := {
	"solo": ["¿Hola? ¿Hay alguien? ¿Estoy en mi casa?", "Huelo mi cama. La huelo. ¿Por qué no la toco?", "Buenas noches. ¿Es de noche?"],
	"va": ["¿Ahí? Voy.", "Eso ha sido a la derecha. ¿O a la izquierda? Voy.", "Suenas a cazo. Voy.", "Te oigo, te oigo. No me metas prisa.",
		"Un paso, otro paso. Ese era un caracol.", "¡Tolón! Me gusta más el tilín, pero voy."],
	"llega": ["¿Ya? ¿Dónde estoy?", "Aquí huele a ti. ¿Y ahora?", "Otro golpe, venga, que me enfrío.", "Muy bien. No tengo ni idea de dónde es esto."],
	"no_oye": ["¿Has dicho algo?", "Eso ha sonado lejísimos. O era mi barriga."],
	"agua": ["¡Agua! ¡Eso moja! Por ahí no.", "Chof. No. Chof no.", "Los topos nadamos muy bien. Yo no."],
	"choca": ["Perdón, señora. ...Es un árbol.", "¿Sungura? No. Corteza.", "¡Au! ¿Quién ha puesto esto aquí?"],
	"susto": ["¡AY! ¡Eso no eras tú!", "¡Me ha mordido la sombra!", "¡QUE VIENE! ¿Por dónde viene?"],
	"callado": ["¿Maisha? ...Qué callado está esto.", "¿Sigues ahí? Haz un ruido. El que quieras.", "Si te has ido, dímelo."],
	"puente": ["Esto suena a hueco. ¿Es el puente? No me lo digas. No quiero saberlo."],
	"casa": ["¡Mi sopa! ¡Eso que huele es MI sopa!"],
}

var filas: PackedStringArray = []
var sustos := 0
var _fuko: StaticBody2D
var _dibujo: Sprite2D
var _maisha: CharacterBody2D
var _dialogo: Node
var _puerta: Node2D
var _suelo: Node2D
var _lienzo: Control
var _topos: Array[Node2D] = []
var _semillas := {}                       # las que aún no han estallado: nodo -> dónde están
var _ondas: Array[Dictionary] = []        # lo que se ve de cada ruido
var _guiando := false
var _meta := Vector2.INF                  # adonde va (Vector2.INF = parado)
var _huye := Vector2.ZERO
var _asustado := 0.0
var _atasco := 0.0
var _callado := 0.0
var _tiempo := 0.0
var _con_golpe := false
var _con_latido := false
var _frase := ""
var _frase_dura := 0.0
var _dichas := {}                         # qué frase toca de cada clase


func _ready() -> void:
	_suelo = Node2D.new()
	_suelo.z_index = -3
	_suelo.draw.connect(_dibujar_ondas)
	add_child(_suelo)
	_puerta = Node2D.new()
	_puerta.position = PUERTA
	add_child(_puerta)
	var capa := CanvasLayer.new()
	capa.layer = 11
	add_child(capa)
	_lienzo = Control.new()
	_lienzo.set_anchors_preset(Control.PRESET_FULL_RECT)
	_lienzo.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_lienzo.draw.connect(_dibujar_frase)
	capa.add_child(_lienzo)
	_preparar.call_deferred()


func _preparar() -> void:
	_maisha = get_tree().get_first_node_in_group("maisha")
	_dialogo = get_tree().get_first_node_in_group("dialogo")
	for n in get_tree().get_nodes_in_group("aldeanos"):
		if n.id == "fuko":
			_fuko = n
	_fuko.ha_hablado.connect(_al_hablar)
	_fuko.add_to_group("guia_fuko")
	if Estado.tiene("fuko_en_casa"):
		return
	_dibujo = _fuko.get("_sprite")
	_fuko.global_position = PASADO_EL_PUENTE if Estado.tiene("fuko_puente") else PERDIDO
	if Estado.tiene("fuko_guia"):
		_empezar()


func _al_hablar() -> void:
	if Estado.tiene("fuko_guia") and not Estado.tiene("fuko_en_casa") and not _guiando:
		_empezar()


func _empezar() -> void:
	_guiando = true
	_fuko.set_process(false)                                      # (desde aquí lo muevo yo)
	_fuko.collision_layer = 0                                     # que no tape el puente
	_dibujo.texture = ANDA
	_dibujo.hframes = 6
	_dibujo.frame = 4
	_dibujo.scale = Vector2.ONE
	for p in TOPOS:
		var t: Node2D = TOPO.new()
		t.solo_ruido = true
		t.zona = self
		t.position = p
		get_parent().add_child(t)
		_topos.append(t)


## (lo pide el topo: por dónde puede ir bajo tierra. Si se mete en el agua o en la peña, a la orilla más cercana)
func limitar(p: Vector2) -> Vector2:
	for r in range(0, 64, 4):
		for k in 8:
			var q := p + Vector2.from_angle(TAU * k / 8.0) * r
			if not _letra(q) in "~0":
				return q
	return p


func _letra(p: Vector2) -> String:
	var q := Vector2i((p / 16.0).floor())
	return filas[q.y][q.x] if q.y >= 0 and q.y < filas.size() and q.x >= 0 and q.x < filas[q.y].length() else "0"


func _se_puede(p: Vector2) -> bool:
	for dx: float in [-4.0, 4.0]:
		var letra := _letra(p + Vector2(dx, -2))
		if REGION.FIJOS.has(letra) or letra in "~0\"":
			return false
	return true


func _physics_process(delta: float) -> void:
	if _fuko == null or not is_instance_valid(_fuko) or _maisha == null:
		return
	_tiempo += delta
	_frase_dura -= delta
	_ondas = _ondas.filter(func(o: Dictionary) -> bool: return _tiempo - float(o["t"]) < 0.7)
	_suelo.queue_redraw()
	_lienzo.queue_redraw()
	if _dialogo.hablando or Estado.tiene("fuko_en_casa"):
		return
	_escuchar()
	var lejos := _maisha.global_position.distance_to(_fuko.global_position)
	if not _guiando:
		if lejos < 190.0 and _frase_dura < -4.0:
			_decir("solo")
		return
	(_puerta if lejos < 150.0 else _fuko).add_to_group("guia_fuko")          # adonde apunta la flecha de la misión
	(_fuko if lejos < 150.0 else _puerta).remove_from_group("guia_fuko")
	for t in _topos:
		if is_instance_valid(t) and t.fase == t.Fase.SALE and _asustado <= 0.0 \
				and t.global_position.distance_to(_fuko.global_position) < SE_ASUSTA:
			_asustar(t)
	if _asustado > 0.0:
		_asustado -= delta
		_dar_paso(_huye, PASO_ASUSTADO, delta)
		_dibujo.position.y = -absf(sin(_tiempo * 18.0)) * 5.0
		_dibujo.frame = 5
		return
	_dibujo.position.y = 0.0
	var pos := _fuko.global_position
	if pos.distance_to(PUERTA) < HUELE_SU_CASA:
		if _meta != PUERTA:
			_meta = PUERTA
			_decir("casa")
		if pos.distance_to(PUERTA) < 22.0:
			_llegar()
			return
	if not Estado.tiene("fuko_puente") and _letra(pos) == "=":
		if not _dichas.has("puente"):
			_decir("puente")
	if not Estado.tiene("fuko_puente") and pos.y > PASADO_EL_PUENTE.y - 16.0:
		Estado.marcar("fuko_puente")
	if not _meta.is_finite():
		_callado += delta
		if _callado > 14.0:
			_callado = 0.0
			_decir("callado")
		_dibujo.frame = 4
		return
	_callado = 0.0
	if pos.distance_to(_meta) < 6.0:
		_meta = Vector2.INF
		_decir("llega")
		return
	var rumbo := pos.direction_to(_meta)
	if _dar_paso(rumbo, PASO, delta) < PASO * 0.3 * delta:
		_atasco += delta
		if _atasco > 0.35:
			_atasco = 0.0
			if _meta != PUERTA:
				_meta = Vector2.INF
			Sonido.efecto("golpe_acierto", -8.0, pos)
			_decir("agua" if "~" in _letra(pos + rumbo * 12.0) + _letra(pos + rumbo * 20.0) else "choca")
	else:
		_atasco = 0.0
	_dibujo.frame = int(_tiempo * 7.0) % 4


## Lo que ha avanzado. No rodea: solo resbala por los bordes, como quien va tocando la pared
func _dar_paso(rumbo: Vector2, rapidez: float, delta: float) -> float:
	var pos := _fuko.global_position
	var paso := rumbo * rapidez * delta
	if absf(rumbo.x) > 0.15:
		_dibujo.flip_h = rumbo.x < 0.0
	for p: Vector2 in [paso, Vector2(paso.x, 0), Vector2(0, paso.y)]:
		if _se_puede(pos + p):
			_fuko.global_position = pos + p
			return p.length()
	return 0.0


## ¿Ha hecho ruido Maisha? El cetro al golpear, el Latido o una semilla que acaba de estallar
func _escuchar() -> void:
	var golpe: bool = _maisha.get("_golpeando")
	var latido: bool = float(_maisha.get("_espera_latido")) > 0.0
	if golpe and not _con_golpe:
		sonar(_maisha.global_position, OYE_GOLPE)
	if latido and not _con_latido:
		sonar(_maisha.global_position, OYE_FUERTE)
	_con_golpe = golpe
	_con_latido = latido
	for s in _semillas.keys():
		if not is_instance_valid(s) or not s.is_in_group("semillas"):
			sonar(_semillas[s], OYE_FUERTE)
			_semillas.erase(s)
	for s in get_tree().get_nodes_in_group("semillas"):
		_semillas[s] = s.global_position


func sonar(donde: Vector2, alcance: float) -> void:
	if not _guiando:
		return
	_ondas.append({"pos": donde, "alcance": alcance, "t": _tiempo})
	for t in _topos:
		if is_instance_valid(t) and t.global_position.distance_to(donde) < alcance:
			t.oir(donde)
	if _asustado > 0.0 or _meta == PUERTA:
		return
	var lejos := _fuko.global_position.distance_to(donde)
	if lejos < alcance:
		if not _meta.is_finite() and lejos > 6.0:
			_decir("va")
		_meta = donde
		_atasco = 0.0
	elif lejos < alcance + 130.0:
		_decir("no_oye")


func _asustar(t: Node2D) -> void:
	sustos += 1
	_asustado = 0.8
	_huye = t.global_position.direction_to(_fuko.global_position)
	if _huye == Vector2.ZERO:
		_huye = Vector2.RIGHT
	_meta = Vector2.INF
	Sonido.efecto("murcielago_chillido", -4.0, _fuko.global_position, 0.1)
	_decir("susto")


func _llegar() -> void:
	_guiando = false
	_frase_dura = 0.0
	for t in _topos:
		if is_instance_valid(t):
			t.queue_free()                                        # (ya no hay ruido que seguir: se van)
	_topos.clear()
	_puerta.remove_from_group("guia_fuko")
	_fuko.add_to_group("guia_fuko")
	_dibujo.texture = CARA
	_dibujo.hframes = 4
	_dibujo.frame = 0
	_dibujo.flip_h = false
	_fuko.collision_layer = 1
	_fuko.set_process(true)
	Estado.marcar("fuko_en_casa")
	_fuko.interactuar()


func _decir(clase: String) -> void:
	var n: int = _dichas.get(clase, 0)
	_dichas[clase] = n + 1
	_frase = FRASES[clase][n % FRASES[clase].size()]
	_frase_dura = 2.8


## En el suelo: la onda de cada ruido, que llega hasta donde se oye
func _dibujar_ondas() -> void:
	for o in _ondas:
		var f := (_tiempo - float(o["t"])) / 0.7
		for k in 3:
			var r: float = float(o["alcance"]) * f - k * 9.0
			if r > 4.0:
				_suelo.draw_arc(o["pos"], r, 0, TAU, 64, Color(PIEL.ORO, (1.0 - f * f) * (1.0 - k * 0.3)), 3.0 - k)


func _dibujar_frase() -> void:
	if _frase_dura <= 0.0 or _dialogo == null or _dialogo.hablando:
		return
	var ancho := FUENTE.get_string_size(_frase, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x + 50.0
	var x := roundf(320.0 - ancho / 2.0)
	PIEL.caja(_lienzo, Rect2(x, 266, roundf(ancho), 26), "terciopelo", 0.94)
	_lienzo.draw_texture_rect_region(CARA, Rect2(x + 6, 264, 24, 24), Rect2(0, 0, 24, 24))
	_lienzo.draw_string(FUENTE, Vector2(x + 37, 285), _frase, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, Color(0, 0, 0, 0.8))
	_lienzo.draw_string(FUENTE, Vector2(x + 36, 284), _frase, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, PIEL.CREMA)
