extends Node2D
## EL PEZ GORDO (Las Pasarelas): se ha tragado las tres nasas de Korongo y las lleva detrás, flotando de su cuerda. Hay que
## seguir su sombra desde las pasarelas SIN HACER RUIDO, con Korongo delante:
##   - Nada a ratos y a ratos se para a ESCUCHAR. Korongo avisa quedándose tiesa sobre una pata: entonces, ni un paso.
##   - Hacen ruido: correr, moverse mientras escucha y pisar las TABLAS SUELTAS (más claras). El ruido se va pasando si
##     se anda despacio. Un golpe, el Latido o una semilla lo asustan de golpe.
##   - Si se asusta, vuelve al principio del tramo y despiertan dos RANAS DE PIEDRA. Si se le deja ir muy lejos, también se
##     vuelve, pero sin ranas.
##   - Al final de cada tramo se queda dormido junto a la orilla: con Acción se tira de la cuerda y se saca una nasa.
## Empieza al hablar con Korongo (marca «encargo_korongo»). Lo que se lleva hecho son las nasas de la mochila (así las
## partidas guardadas de cuando estaban repartidas por el suelo también valen); «korongo_nasas» = encargo hecho.
## Dibujos: arte/mundos/raiz/pasarelas/ pez_sombra, pez_salta y tabla_suelta (herramientas/pintar_pasarelas.py) y
## arte/personajes/aldeanos/korongo_anda.png (dibujar_aldeanos.py): 0-3 anda, 4 tiesa, 5-6 vuela.

const RANA := preload("res://scripts/enemigos/rana.gd")
const PIEL := preload("res://scripts/interfaz/piel.gd")
const FUENTE := preload("res://fuentes/pixelify_sans.woff")
const PEZ := preload("res://arte/mundos/raiz/pasarelas/pez_sombra.png")
const PEZ_SALTA := preload("res://arte/mundos/raiz/pasarelas/pez_salta.png")
const TABLA := preload("res://arte/mundos/raiz/pasarelas/tabla_suelta.png")
const NASA := preload("res://arte/mundos/raiz/objetos/nasa.png")
const ANDA := preload("res://arte/personajes/aldeanos/korongo_anda.png")
const CARA := preload("res://arte/personajes/aldeanos/korongo_anim.png")

## Por dónde nada (en el agua) y, a la vez, por dónde va Korongo (por las tablas): cada punto de uno va con el del otro
const RUTA: Array[Vector2] = [Vector2(1130, 332), Vector2(940, 330), Vector2(890, 268), Vector2(654, 268), Vector2(654, 404),
	Vector2(542, 404), Vector2(546, 510), Vector2(574, 600)]
const TABLAS: Array[Vector2] = [Vector2(1110, 262), Vector2(990, 262), Vector2(900, 226), Vector2(608, 226), Vector2(608, 362),
	Vector2(496, 362), Vector2(496, 520), Vector2(536, 596)]
const REMANSOS := [2, 4, 7]               # en qué puntos de la ruta se duerme (uno por nasa)
## Las que crujen (en casillas): siempre dejan sitio para pasar por la otra mitad
const SUELTAS: Array[Vector2i] = [Vector2i(53, 13), Vector2i(52, 13), Vector2i(48, 14), Vector2i(47, 14), Vector2i(43, 13), Vector2i(40, 14),
	Vector2i(37, 17), Vector2i(38, 20), Vector2i(34, 23), Vector2i(32, 22), Vector2i(31, 25), Vector2i(30, 28), Vector2i(31, 31)]
const FILAS_DE_PIE := [13, 14, 22, 23]    # (en las pasarelas que bajan, las tablas van atravesadas)

const RAPIDEZ := 42.0                        # (Maisha anda a 70)
const LEJOS := 190.0
const EMPIEZA := 96.0                     # a qué distancia de él echa a nadar
const AVISO := 0.75                       # lo que Korongo avisa antes de que escuche
const RUIDO_CORRER := 1.5                 # lo que sube el ruido por segundo (con 1 se asusta)
const RUIDO_ESCUCHA := 2.2
const RUIDO_TABLA := 0.42
const SE_PASA := 0.22
const OYE_GOLPE := 260.0

enum Fase { QUIETO, ESPERA, NADA, AVISA, ESCUCHA, DUERME, TIRA, HUYE, FIN }

const FRASES := {
	"espera": ["Ahí está. Despacito.", "Cuando quieras. Sin prisa. Sobre todo, sin prisa.", "Mmm. Otra vez."],
	"chsss": ["Chsss.", "Ahora no.", "Ni respires.", "Nos oye.", "Mmm."],
	"sigue": ["Ya.", "Vamos. De puntillas.", "Sigue nadando.", "Bien. Bien callado."],
	"cruje": ["Esa tabla no.", "Las claras cantan. Pisa las otras.", "Crac. Muy bien. Estupendo."],
	"ruido": ["Oigo tus pies. Y él también.", "Más flojo.", "Eso es correr. No se corre."],
	"huye": ["...Se ha ido.", "Un pez así de gordo. Hala. Adiós.", "Volvemos atrás. Y encima, ranas."],
	"lejos": ["Se nos ha ido. Más cerca, la próxima."],
	"duerme": ["Se ha dormido. Tira de la cuerda. Despacito.", "Otra siesta. Qué vida. Tira.", "La última. Esa la tiene bien tragada."],
}

## Lo que se agarra con Acción cuando el pez duerme
class Cuerda extends Node2D:
	signal tirada
	var radio_interaccion := 44.0
	var altura_bocadillo := 16.0
	var punto := Vector2.ZERO             # desde dónde se alcanza: el borde de las tablas

	func punto_interaccion() -> Vector2:
		return punto

	func interactuar() -> void:
		tirada.emit()


var fase := Fase.QUIETO
var ruido := 0.0
var asustado := 0                         # cuántas veces se ha asustado
var filas: PackedStringArray = []
var _pos := 0.0                           # por qué parte de la ruta va: 2,5 = a medio camino entre el punto 2 y el 3
var _pez: Sprite2D
var _salto: Sprite2D
var _capa: Node2D
var _cuerda: Cuerda
var _nasas: Array[Sprite2D] = []
var _estela: Array[Vector2] = []          # por dónde ha pasado, para que las nasas le sigan
var _korongo: StaticBody2D
var _su_dibujo: Sprite2D
var _su_casa := Vector2.ZERO
var _maisha: CharacterBody2D
var _dialogo: Node
var _lienzo: Control
var _ranas: Array[Node2D] = []
var _ondas: Array[Dictionary] = []
var _t := 0.0
var _dura := 0.0
var _tiempo := 0.0
var _pisada := Vector2i(-1, -1)
var _con_golpe := false
var _con_latido := false
var _frase := ""
var _frase_dura := 0.0
var _dichas := {}


func _ready() -> void:
	y_sort_enabled = true
	for c in SUELTAS:
		var s := _dibujo(TABLA, 2, Vector2(c) * 16.0 + Vector2(8, 8))
		s.frame = 0 if FILAS_DE_PIE.has(c.y) else 1
		s.z_index = -5
	_capa = Node2D.new()
	_capa.z_index = -6
	_capa.draw.connect(_dibujar_agua)
	add_child(_capa)
	_pez = _dibujo(PEZ, 4, RUTA[0])
	_pez.z_index = -6
	_pez.modulate = Color(0.75, 0.9, 0.95, 0.0)
	for i in 3:
		var n := _dibujo(NASA, 2, RUTA[0])
		n.offset = Vector2(0, -1)
		n.visible = false
		_nasas.append(n)
	_cuerda = Cuerda.new()
	_cuerda.tirada.connect(_tirar)
	add_child(_cuerda)
	_salto = _dibujo(PEZ_SALTA, 1, Vector2.ZERO)
	_salto.visible = false
	_salto.flip_h = true                                          # (mirando a Maisha, que está en la orilla)
	var capa := CanvasLayer.new()
	capa.layer = 11
	add_child(capa)
	_lienzo = Control.new()
	_lienzo.set_anchors_preset(Control.PRESET_FULL_RECT)
	_lienzo.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_lienzo.draw.connect(_dibujar_marcador)
	capa.add_child(_lienzo)
	_preparar.call_deferred()


func _dibujo(textura: Texture2D, columnas: int, donde: Vector2) -> Sprite2D:
	var s := Sprite2D.new()
	s.texture = textura
	s.hframes = columnas
	s.position = donde
	add_child(s)
	return s


func _preparar() -> void:
	_maisha = get_tree().get_first_node_in_group("maisha")
	_dialogo = get_tree().get_first_node_in_group("dialogo")
	for n in get_tree().get_nodes_in_group("aldeanos"):
		if n.id == "korongo":
			_korongo = n
	_korongo.ha_hablado.connect(_al_hablar)
	_su_dibujo = _korongo.get("_sprite")
	_su_casa = _korongo.global_position
	(_pez if Estado.tiene("encargo_korongo") and sacadas() < 3 else _korongo).add_to_group("pez_gordo")      # adonde apunta la misión
	if Estado.tiene("encargo_korongo") and sacadas() < 3:
		_empezar()


func sacadas() -> int:
	return mini(3, Estado.cuantos("nasa"))


func _al_hablar() -> void:
	if fase == Fase.QUIETO and Estado.tiene("encargo_korongo") and not Estado.tiene("korongo_nasas") and sacadas() < 3:
		_empezar()
	elif Estado.tiene("korongo_nasas") and _korongo.global_position.distance_to(_su_casa) > 4.0:
		_volar_a_casa()


func _empezar() -> void:
	_korongo.remove_from_group("pez_gordo")
	_pez.add_to_group("pez_gordo")
	_korongo.set_process(false)                                   # (desde aquí la muevo yo)
	_korongo.collision_layer = 0
	_su_dibujo.texture = ANDA
	_su_dibujo.hframes = 7
	_su_dibujo.scale = Vector2.ONE
	_al_tramo()


func _principio() -> int:
	return 0 if sacadas() == 0 else REMANSOS[sacadas() - 1]


## El pez, al principio del tramo que toca, dando vueltas hasta que llegue Maisha
func _al_tramo() -> void:
	_pos = float(_principio())
	_estela.clear()
	ruido = 0.0
	_cambiar(Fase.ESPERA)


func _cambiar(nueva: Fase) -> void:
	fase = nueva
	_t = 0.0
	if nueva == Fase.DUERME:                                      # (a Korongo, mientras, no: que no se la coja a ella con Acción)
		_cuerda.position = _nasas[sacadas()].position
		_cuerda.punto = _en(TABLAS, _pos)
		_cuerda.add_to_group("interactuables")
		_korongo.remove_from_group("interactuables")
	elif _cuerda.is_in_group("interactuables"):
		_cuerda.remove_from_group("interactuables")
		_korongo.add_to_group("interactuables")
	if nueva == Fase.NADA:
		_dura = randf_range(1.9, 3.2)
	elif nueva == Fase.ESCUCHA:
		_dura = randf_range(1.1, 1.8)


func _en(puntos: Array[Vector2], pos: float) -> Vector2:
	var i := clampi(int(pos), 0, puntos.size() - 2)
	return puntos[i].lerp(puntos[i + 1], clampf(pos - i, 0.0, 1.0))


func _process(_delta: float) -> void:
	_lienzo.queue_redraw()
	_capa.queue_redraw()


func _physics_process(delta: float) -> void:
	_tiempo += delta
	_frase_dura -= delta
	_ondas = _ondas.filter(func(o: Dictionary) -> bool: return _tiempo - float(o["t"]) < 1.0)
	if _maisha == null or fase == Fase.QUIETO or fase == Fase.FIN or _dialogo.hablando:
		return
	_t += delta
	var pez := _en(RUTA, _pos)
	var lejos := _maisha.global_position.distance_to(pez)
	_oir(delta, lejos)
	match fase:
		Fase.ESPERA:
			if lejos < EMPIEZA and _t > 1.0 and ruido < 0.3:
				_cambiar(Fase.NADA)
			elif lejos < 170.0 and _t - delta <= 0.5 and _t > 0.5:
				_decir("espera")
		Fase.NADA:
			_nadar(RAPIDEZ, delta)
			if _pos >= REMANSOS[sacadas()]:
				_pos = REMANSOS[sacadas()]
				_cambiar(Fase.DUERME)
				_decir("duerme", sacadas())
			elif _t > _dura:
				_cambiar(Fase.AVISA)
				_decir("chsss")
			elif lejos > LEJOS:
				_decir("lejos")
				_cambiar(Fase.HUYE)
		Fase.AVISA:
			_nadar(RAPIDEZ * 0.4 * (1.0 - _t / AVISO), delta)
			if _t > AVISO:
				_cambiar(Fase.ESCUCHA)
				_ondas.append({"pos": _en(RUTA, _pos), "t": _tiempo})
		Fase.ESCUCHA:
			if _t > _dura:
				_cambiar(Fase.NADA)
				_decir("sigue")
		Fase.HUYE:
			if _t > 2.2:
				_al_tramo()
	_mover_pez(delta)
	_mover_korongo(delta)


func _nadar(rapidez: float, delta: float) -> void:
	var i := clampi(int(_pos), 0, RUTA.size() - 2)
	_pos += rapidez * delta / RUTA[i].distance_to(RUTA[i + 1])


## El ruido que hace Maisha. Con 1, el pez se va
func _oir(delta: float, lejos: float) -> void:
	var golpe: bool = _maisha.get("_golpeando")
	var latido: bool = float(_maisha.get("_espera_latido")) > 0.0
	var estallido := (golpe and not _con_golpe) or (latido and not _con_latido) or not get_tree().get_nodes_in_group("semillas").is_empty()
	_con_golpe = golpe
	_con_latido = latido
	if fase == Fase.HUYE or fase == Fase.TIRA:
		return
	if estallido and lejos < OYE_GOLPE and fase != Fase.ESPERA:
		_asustar()
		return
	var anda := _maisha.velocity.length() > 8.0
	var casilla := Vector2i((_maisha.global_position / 16.0).floor())
	if casilla != _pisada:
		_pisada = casilla
		if anda and SUELTAS.has(casilla):
			Sonido.efecto("contrapeso_cruje", -4.0, _maisha.global_position, 0.15)
			_ondas.append({"pos": _maisha.global_position, "t": _tiempo})
			ruido += RUIDO_TABLA
			_decir("cruje")
	if fase == Fase.ESPERA:
		ruido = maxf(0.0, ruido - SE_PASA * delta)
		return
	if anda and _maisha.get("corriendo"):
		ruido += RUIDO_CORRER * delta
		if _frase_dura <= 0.0:
			_decir("ruido")
	elif anda and fase == Fase.ESCUCHA:
		ruido += RUIDO_ESCUCHA * delta
	else:
		ruido = maxf(0.0, ruido - SE_PASA * delta)
	if ruido >= 1.0:
		_asustar()


func _asustar() -> void:
	asustado += 1
	ruido = 1.0
	_salpicar(_en(RUTA, _pos), 1.0)
	Sonido.efecto("pesca_escapa", 2.0)
	_cambiar(Fase.HUYE)
	_decir("huye")
	_ranas = _ranas.filter(func(r: Variant) -> bool: return is_instance_valid(r) and not r.get("_muriendo"))
	for lado: float in [-1.0, 1.0]:
		if _ranas.size() >= 2:
			break
		var r: Node2D = RANA.new()
		r.zona = self
		r.position = limitar(_maisha.global_position + Vector2(64.0 * lado, 0))
		get_parent().add_child(r)
		_salpicar(r.position, 0.4)
		_ranas.append(r)


## (lo pide la rana: por dónde puede saltar. Si cae en el agua, a la tabla o la orilla más cercana)
func limitar(p: Vector2) -> Vector2:
	for r in range(0, 96, 6):
		for k in 12:
			var q := p + Vector2.from_angle(TAU * k / 12.0) * r
			var c := Vector2i((q / 16.0).floor())
			if c.y >= 0 and c.y < filas.size() and c.x >= 0 and c.x < filas[c.y].length() and not filas[c.y][c.x] in "~*\"":
				return q
	return p


func _salpicar(donde: Vector2, fuerza: float) -> void:
	Impacto.onda(donde, fuerza)
	for k in 3:
		_ondas.append({"pos": donde, "t": _tiempo + k * 0.14})


## Acción junto al pez dormido: sale la última nasa de la cuerda
func _tirar() -> void:
	if fase != Fase.DUERME:
		return
	_cambiar(Fase.TIRA)
	var n := _nasas[sacadas()]
	var pez := _en(RUTA, _pos)
	var ultima := sacadas() == 2
	_maisha.set("puede_actuar", false)
	_maisha.call("mirar", n.global_position - _maisha.global_position)
	Sonido.efecto("pesca_saca")
	_salpicar(pez, 0.6)
	var desde := n.global_position
	var vuelo := create_tween()
	vuelo.tween_method(func(f: float) -> void:
		n.global_position = desde.lerp(_maisha.global_position, f)
		n.offset.y = -1.0 - sin(f * PI) * 44.0, 0.0, 1.0, 0.7)
	if ultima:
		_saltar(pez)
	await vuelo.finished
	n.visible = false
	if ultima:
		await get_tree().create_timer(0.9).timeout
	Estado.dar("nasa")
	Sonido.efecto("recoger")
	var hud := get_tree().get_first_node_in_group("hud")
	if hud:
		hud.mostrar_mensaje(Estado.texto_recogido("nasa"))
	_maisha.set("puede_actuar", true)
	if ultima:
		_acabar()
	else:
		_cambiar(Fase.NADA)


## Con la última sale el pez entero: da un salto delante de Maisha y se va
func _saltar(pez: Vector2) -> void:
	_pez.visible = false
	_salto.visible = true
	Impacto.temblar(2.5, 0.3)
	var t := create_tween()
	t.tween_method(func(f: float) -> void:
		_salto.global_position = pez + Vector2(18.0 - f * 32.0, 6.0)
		_salto.offset.y = -14.0 - sin(f * PI) * 40.0
		_salto.rotation = lerpf(0.7, -0.8, f), 0.0, 1.0, 1.15)
	t.tween_callback(func() -> void:
		_salto.visible = false
		_salpicar(pez + Vector2(-8, 6), 1.4)
		Sonido.efecto("pesca_escapa", 4.0))


func _acabar() -> void:
	fase = Fase.FIN
	_frase_dura = 0.0
	for r in _ranas:
		if is_instance_valid(r):
			r.queue_free()                                        # (sin pez que guardar, al agua)
	_ranas.clear()
	_korongo.global_position = _maisha.global_position + Vector2(-22, 0)
	_ponerla_de_frente()
	Sonido.fanfarria("tarea")
	_korongo.interactuar()


func _ponerla_de_frente() -> void:
	_su_dibujo.texture = CARA
	_su_dibujo.hframes = 4
	_su_dibujo.frame = 0
	_su_dibujo.flip_h = false
	_su_dibujo.position = Vector2.ZERO
	_korongo.collision_layer = 1
	_korongo.set_process(true)


func _volar_a_casa() -> void:
	_korongo.set_process(false)
	_korongo.collision_layer = 0
	_korongo.remove_from_group("interactuables")
	_su_dibujo.texture = ANDA
	_su_dibujo.hframes = 7
	var desde := _korongo.global_position
	var t := create_tween()
	t.tween_method(func(f: float) -> void:
		_korongo.global_position = desde.lerp(_su_casa, f)
		_su_dibujo.flip_h = _su_casa.x < desde.x
		_su_dibujo.frame = 5 + int(_tiempo * 7.0) % 2
		_su_dibujo.position.y = -minf(1.0, minf(f, 1.0 - f) * 6.0) * 70.0, 0.0, 1.0, desde.distance_to(_su_casa) / 130.0)
	t.tween_callback(func() -> void:
		_korongo.add_to_group("interactuables")
		_ponerla_de_frente())


func _mover_pez(delta: float) -> void:
	var antes := _pez.position
	var p := _en(RUTA, _pos)
	var rumbo := (_en(RUTA, minf(_pos + 0.04, RUTA.size() - 1.0)) - _en(RUTA, _pos - 0.04)).angle()
	var alfa := 0.82
	if fase == Fase.ESPERA:                                       # da vueltas en su sitio
		p += Vector2(cos(_tiempo * 1.3) * 16.0, sin(_tiempo * 1.3) * 7.0)
		rumbo = Vector2(-sin(_tiempo * 1.3) * 16.0, cos(_tiempo * 1.3) * 7.0).angle()
		alfa = clampf(_t, 0.0, 0.82)
	elif fase == Fase.HUYE:                                       # sale disparado hacia atrás y se hunde
		p -= Vector2.from_angle(rumbo) * _t * 190.0
		rumbo += PI
		alfa = clampf(0.82 - _t * 1.4, 0.0, 0.82)
	else:
		p += Vector2(sin(_tiempo * 2.0), cos(_tiempo * 1.6)) * 1.5
	_pez.position = p
	_pez.rotation = lerp_angle(_pez.rotation, rumbo, minf(1.0, delta * (14.0 if fase == Fase.HUYE else 4.0)))
	_pez.modulate.a = alfa
	var ritmo := 2.0 if fase in [Fase.ESCUCHA, Fase.DUERME] else (16.0 if fase == Fase.HUYE else 7.0)
	_pez.frame = int(_tiempo * ritmo) % 4
	# las nasas, detrás, por donde ha pasado
	if fase == Fase.ESPERA or _estela.is_empty() or antes.distance_to(p) > 0.05:
		_estela.push_front(p - Vector2.from_angle(_pez.rotation) * 34.0)
		if _estela.size() > 400:
			_estela.resize(400)
	for i in 3:
		var n := _nasas[i]
		n.visible = i >= sacadas() and fase != Fase.FIN
		if fase == Fase.TIRA and i == sacadas():
			continue
		n.modulate.a = clampf(alfa * 1.3, 0.0, 1.0)
		n.position = _atras(14.0 + (2 - i) * 15.0) + Vector2(0, sin(_tiempo * 3.0 + i) * 1.2)
		n.offset.y = -1.0


## El punto de la estela a esa distancia de la cola
func _atras(distancia: float) -> Vector2:
	var queda := distancia
	for i in range(1, _estela.size()):
		var d := _estela[i - 1].distance_to(_estela[i])
		if d >= queda:
			return _estela[i - 1].lerp(_estela[i], queda / maxf(d, 0.001))
		queda -= d
	return _estela[-1] - Vector2.from_angle(_pez.rotation) * queda


## Korongo va por las tablas un poco por delante; cuando el pez escucha se queda tiesa
func _mover_korongo(delta: float) -> void:
	var delante := minf(_pos + 0.25, float(RUTA.size() - 1))
	if fase == Fase.ESPERA or fase == Fase.DUERME or fase == Fase.TIRA:
		delante = minf(_pos + 0.12, float(RUTA.size() - 1))
	var meta := _en(TABLAS, delante)
	var de_aqui_alli := meta - _korongo.global_position
	if fase in [Fase.AVISA, Fase.ESCUCHA]:
		_su_dibujo.frame = 4
		return
	var volando := de_aqui_alli.length() > 90.0 or (_su_dibujo.position.y < 0.0 and de_aqui_alli.length() > 6.0)
	if de_aqui_alli.length() > 3.0:
		_korongo.global_position += de_aqui_alli.limit_length((150.0 if volando else 58.0) * delta)
		_su_dibujo.flip_h = de_aqui_alli.x < -0.5
		_su_dibujo.frame = 5 + int(_tiempo * 7.0) % 2 if volando else int(_tiempo * 6.0) % 4
	else:
		_su_dibujo.frame = 4 if fase == Fase.DUERME else 1
		_su_dibujo.flip_h = _pez.position.x < _korongo.global_position.x
	_su_dibujo.position.y = move_toward(_su_dibujo.position.y, -26.0 if volando else 0.0, 110.0 * delta)


func _decir(clase: String, cual := -1) -> void:
	var n: int = _dichas.get(clase, 0) if cual < 0 else cual
	_dichas[clase] = n + 1
	_frase = FRASES[clase][n % FRASES[clase].size()]
	_frase_dura = 2.2


## En el agua: la cuerda, las ondas y las burbujas de quien duerme
func _dibujar_agua() -> void:
	if fase == Fase.QUIETO:
		return
	for o in _ondas:
		var f := (_tiempo - float(o["t"])) / 1.0
		if f > 0.0:
			_capa.draw_arc(o["pos"], 6.0 + f * 40.0, 0, TAU, 40, Color(0.92, 1.0, 0.98, (1.0 - f) * 0.7), 2.0)
	if fase == Fase.FIN or _estela.is_empty():
		return
	var a := _pez.position - Vector2.from_angle(_pez.rotation) * 30.0
	for i in range(2, sacadas() - 1, -1):
		if not (fase == Fase.TIRA and i == sacadas()):
			_capa.draw_line(a, _nasas[i].position, Color(0.95, 0.88, 0.66, _pez.modulate.a), 1.0)
			a = _nasas[i].position
	if fase == Fase.DUERME:
		for k in 3:
			var f := fmod(_tiempo * 0.5 + k / 3.0, 1.0)
			_capa.draw_arc(_pez.position + Vector2.from_angle(_pez.rotation) * 34.0 + Vector2(k * 5 - 5, -f * 8.0), 1.0 + f * 4.0, 0, TAU, 12,
				Color(0.92, 1.0, 0.98, 1.0 - f), 1.0)


## Arriba, el ruido que llevas y las nasas; cuando escucha, en grande; abajo, lo que dice Korongo
func _dibujar_marcador() -> void:
	if fase == Fase.QUIETO or fase == Fase.FIN or _dialogo == null or _dialogo.hablando:
		return
	if fase != Fase.TIRA and _maisha.global_position.distance_to(_pez.position) < LEJOS + 60.0:
		PIEL.caja(_lienzo, Rect2(234, 6, 172, 30), "cristal", 0.92, true)
		_letrero("Ruido", 266.0, 26.0, 16)
		var color := Color("7fb069") if ruido < 0.45 else (Color("e6a852") if ruido < 0.75 else Color("d53946"))
		PIEL.medidor(_lienzo, Rect2(292, 17, 58, 8), ruido, color)
		for i in 3:
			_lienzo.draw_texture_rect_region(NASA, Rect2(356 + i * 14, 14, 12, 12), Rect2(0, 0, 12, 12),
				Color.WHITE if i < sacadas() else Color(0.1, 0.1, 0.12, 0.6))
		if fase == Fase.ESCUCHA or fase == Fase.AVISA:
			_letrero("Chsss...", 320.0, 72.0, 32)
	if _frase_dura > 0.0:
		PIEL.frase(_lienzo, CARA, _frase, FUENTE)


func _letrero(texto: String, cx: float, y: float, tam: int) -> void:
	var x := roundf(cx - FUENTE.get_string_size(texto, HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x / 2.0)
	_lienzo.draw_string(FUENTE, Vector2(x + 1, y + 1), texto, HORIZONTAL_ALIGNMENT_LEFT, -1, tam, Color(0, 0, 0, 0.8))
	_lienzo.draw_string(FUENTE, Vector2(x, y), texto, HORIZONTAL_ALIGNMENT_LEFT, -1, tam, PIEL.CREMA)
