extends CharacterBody2D
## MAISHA: movimiento libre, animaciones y combate.
##   Golpe con el cetro (gratis, recarga un poco de Aliento)
##   Semilla (gasta Aliento; cae en la casilla de sus pies y estalla en cruz)
##   Latido (gasta Aliento; empuja lo que está cerca y da un instante de invulnerabilidad)
## Todos los números están en scripts/combate/reglas_combate.gd

signal herida(vida: int)
signal caida

const HUNDIDA_FRENA := 0.55     # en la nieve honda anda a poco más de la mitad
const HUNDIDA_FRENA_RAQUETAS := 0.8   # (con las raquetas de nieve de Wino, mucho menos)
const R := preload("res://scripts/combate/reglas_combate.gd")
const VELOCIDAD := 70.0        # píxeles por segundo
const CORRER := 1.65           # al correr (C o LB), va así de rápido
const ZONA_MUERTA := 0.2       # ignora toques mínimos del stick del mando
const MARGEN_GIRO := 0.15      # en diagonal, evita que el dibujo cambie de dirección sin parar
const ESCENA_SEMILLA := preload("res://scripts/combate/semilla.gd")
const ESCENA_GOLPE := preload("res://scripts/combate/golpe_efecto.gd")
const ESCENA_LATIDO := preload("res://scripts/combate/latido_efecto.gd")
const SIGILO_FUEGO := preload("res://scripts/combate/sigilo_fuego.gd")
const SIGILO_HIELO := preload("res://scripts/combate/sigilo_hielo.gd")
const SIGILO_RAYO := preload("res://scripts/combate/sigilo_rayo.gd")
const SIGILOS := {"fuego": "Sigilo de Fuego", "hielo": "Sigilo de Hielo", "rayo": "Sigilo de Rayo"}   # (en el orden en que se cambian con R)
const SIGILO_COSTE := 20.0      # Aliento que gasta trazar un sigilo
const ESCENA_CARGA := preload("res://scripts/combate/carga_sismica.gd")
const CARGA_COSTE := 20.0       # Aliento que gasta la Carga Sísmica
const CARGA_ESPERA := 0.9       # segundos entre carga y carga
const CARGA_IMPULSO := 240.0    # el empujón de la embestida (unos 48 px)
const ESCENA_PULSO := preload("res://scripts/combate/pulso_magnetico.gd")
const PULSO_COSTE := 15.0       # Aliento que gasta el Pulso Magnético
const PULSO_ESPERA := 0.6       # segundos entre pulso y pulso
const ESCENA_RESONANCIA := preload("res://scripts/combate/resonancia_ambar.gd")
const RESONANCIA_COSTE := 18.0  # Aliento que gasta la Resonancia de Ámbar
const RESONANCIA_ESPERA := 0.8  # segundos entre una y otra
const SIGILO_ESPERA := 0.7      # segundos entre sigilo y sigilo
const RELIEVE := preload("res://scripts/mundo/relieve.gd")
const RASGOS := preload("res://scripts/personajes/rasgos_maisha.gd")

## Hacia dónde mira: "abajo", "arriba" o "lado"
var mirando := "abajo"
var vida: int = R.VIDA_MAXIMA
var aliento: float = R.ALIENTO_MAXIMO
var agotada := false
var esta_caida := false
var puede_actuar := true
var combate_activo := true     # en la aldea y en las casas no se lucha
var lentitud := 1.0            # menos de 1: anda más despacio (al despertar, entumecida)
var _lentitud_vuelve := 0.0    # cuánto se recupera por segundo (recuperar_lentitud); nunca se queda lenta para siempre
var _lenta_sin_motivo := 0.0
var corriendo := false
var pegajoso := 0.0            # segundos que le queda pisando óxido de babosa (anda más despacio)
var hundida := 0.0             # segundos que le queda en la nieve honda (Sigilia): anda más despacio y no corre
var viento := Vector2.ZERO     # el empuje del viento (lo pone la ventisca cada fotograma; si no, se apaga solo)

var _invulnerable := 0.0
var _espera_golpe := 0.0
var _espera_latido := 0.0
var _espera_sigilo := 0.0
var _espera_carga := 0.0
var _espera_pulso := 0.0
var _espera_resonancia := 0.0
var _golpeando := false
var _tiempo_agotada := 0.0
var _desde_ultima_semilla := 99.0
var _empuje := Vector2.ZERO
var _ultimo_danio := -100000.0
var mareo := 0.0                 # mareada por las esporas de Kuvu: los controles van al revés mientras dura
var escudo := false            # con el Escudo de corteza: J mantenida (para lo que viene de frente)
var _j_mantenida := 0.0
var _escudo_dibujo: Sprite2D
var _emocion := 0.0           # mientras dure, se ve una expresión (sorpresa, daño, celebrar...) y no se pisa
var _paso_polvo := 0.0
var _bloqueada_antes := false

@onready var _sprite: AnimatedSprite2D = $Sprite
@onready var _ropa: Node = $Ropa


func _ready() -> void:
	vida = vida_maxima()
	aliento = aliento_maximo()
	Artes.arte_subida.connect(func(_id: String, _n: int) -> void:
		vida = vida_maxima()
		aliento = aliento_maximo())
	add_to_group("maisha")
	add_to_group("daniables")
	var rasgos: Node2D = RASGOS.new()
	rasgos.name = "Rasgos"
	add_child(rasgos)
	_sprite.play("reposo_abajo")
	_sprite.animation_finished.connect(_al_terminar_animacion)


func _physics_process(delta: float) -> void:
	_espera_golpe = maxf(0.0, _espera_golpe - delta)
	_espera_latido = maxf(0.0, _espera_latido - delta)
	_espera_sigilo = maxf(0.0, _espera_sigilo - delta)
	_espera_carga = maxf(0.0, _espera_carga - delta)
	_espera_pulso = maxf(0.0, _espera_pulso - delta)
	_espera_resonancia = maxf(0.0, _espera_resonancia - delta)
	_invulnerable = maxf(0.0, _invulnerable - delta)
	pegajoso = maxf(0.0, pegajoso - delta)
	hundida = maxf(0.0, hundida - delta)
	mareo = maxf(0.0, mareo - delta)
	_desde_ultima_semilla += delta
	_recuperar_entumecimiento(delta)
	if _emocion > 0.0:
		_emocion -= delta
		if _emocion <= 0.0:
			_fin_emocion()

	if esta_caida or not puede_actuar:
		velocity = Vector2.ZERO
		if not _bloqueada_antes:
			_bloqueada_antes = true
			modulate.a = 1.0
		return
	_bloqueada_antes = false

	var direccion := Input.get_vector("mover_izquierda", "mover_derecha", "mover_arriba", "mover_abajo")
	if direccion.length() < ZONA_MUERTA:
		direccion = Vector2.ZERO
	if mareo > 0.0:
		direccion = -direccion                  # (las esporas: arriba es abajo y la izquierda es la derecha)

	_actualizar_aliento(delta, direccion)

	var rapidez := VELOCIDAD * lentitud
	corriendo = Input.is_action_pressed("correr") and direccion != Vector2.ZERO and not agotada and lentitud > 0.95 and hundida <= 0.0
	if corriendo:
		rapidez *= CORRER * (1.1 if Estado.tiene("botas_arena") else 1.0)     # (las botas de arena firme de Kikombe)
	if agotada:
		rapidez *= R.VELOCIDAD_AGOTADA
	if _golpeando:
		rapidez *= R.GOLPE_FRENA
	if pegajoso > 0.0:
		rapidez *= 0.55
	if hundida > 0.0:
		rapidez *= HUNDIDA_FRENA_RAQUETAS if Estado.tiene("raquetas") else HUNDIDA_FRENA
	if escudo:
		rapidez *= 0.5
	velocity = direccion * rapidez + _empuje + viento
	_empuje = _empuje.move_toward(Vector2.ZERO, 600.0 * delta)
	viento = viento.move_toward(Vector2.ZERO, 900.0 * delta)
	move_and_slide()
	if corriendo and velocity.length_squared() > 900.0:
		_paso_polvo -= delta
		if _paso_polvo <= 0.0:
			_paso_polvo = 0.17
			Impacto.polvo_pisada(global_position + Vector2(0, -1), _color_polvo_paso())
	else:
		_paso_polvo = minf(_paso_polvo, 0.05)

	if combate_activo:
		# tocar J golpea; mantenerla (con el Escudo de corteza) levanta el escudo
		if Input.is_action_pressed("golpe") and Estado.tiene("escudo_corteza"):
			_j_mantenida += delta
		else:
			_j_mantenida = 0.0
		_poner_escudo(_j_mantenida >= R.ESCUDO_MANTENER)
		if Input.is_action_just_pressed("golpe"):
			golpear()
		if Input.is_action_just_pressed("explosivo"):
			lanzar_semilla()
		if Input.is_action_just_pressed("latido"):
			latido()
		if Input.is_action_just_pressed("sigilo"):
			sigilo()
		if Input.is_action_just_pressed("cambiar_sigilo"):
			cambiar_sigilo()
		if Input.is_action_just_pressed("carga"):
			carga()
		if Input.is_action_just_pressed("pulso"):
			pulso()
		if Input.is_action_just_pressed("resonancia"):
			resonancia()

	if Input.is_action_just_pressed("usar"):
		tomar_sopa()

	if direccion != Vector2.ZERO and _emocion > 0.0:
		_emocion = 0.0                 # si se mueve, la expresión se corta
	if not _golpeando and _emocion <= 0.0:
		_actualizar_animacion(direccion)
	# parpadeo mientras es invulnerable tras un daño
	var parpadea := _invulnerable > 0.0 and segundos_desde_danio() < R.INVULNERABLE_TRAS_DANIO
	modulate.a = 0.35 if parpadea and fmod(_invulnerable, 0.16) < 0.08 else 1.0


# --- Acciones de combate ---------------------------------------------------------

func golpear() -> void:
	if _golpeando or _espera_golpe > 0.0:
		return
	_golpeando = true
	_emocion = 0.0                     # (si la expresión acabase a mitad del golpe, lo cortaría y no podría volver a golpear)
	_espera_golpe = Artes.golpe_espera()
	Sonido.efecto("cetro_golpe")
	_sprite.play("golpe_" + mirando)
	var cetro: String = _ropa.puestas().get("arma", "")
	if cetro != "":
		_ropa.ocultar_zona("arma", true)
	var efecto: Node2D = ESCENA_GOLPE.new()
	efecto.direccion = direccion_mirada()
	efecto.con_cetro = cetro != ""
	efecto.cetro = cetro if cetro != "" else "cetro_raiz"
	add_child(efecto)
	if mirando == "arriba":
		move_child(efecto, _sprite.get_index())   # de espaldas, el cetro pasa por detrás
	RELIEVE.destello(self, direccion_mirada() * 10.0 + Vector2(0, -12), Color(0.75, 1.0, 0.6), 0.5, 0.6, 0.18)
	# el golpe acierta en el segundo fotograma
	get_tree().create_timer(0.07).timeout.connect(_comprobar_golpe)


func _comprobar_golpe() -> void:
	var centro := global_position + Vector2(0, -8)
	var mira := direccion_mirada()
	var aciertos := 0
	var alcance := Artes.golpe_alcance() * (R.CETRO_TEMPLADO_ALCANCE if Estado.tiene("cetro_templado") else 1.0)
	for nodo in get_tree().get_nodes_in_group("golpeables"):
		var objetivo := nodo as Node2D
		if objetivo == null or not is_instance_valid(objetivo):
			continue
		var hacia := (objetivo.global_position + Vector2(0, -5)) - centro
		if hacia.length() > alcance:
			continue
		if hacia.length() > 4.0 and rad_to_deg(abs(mira.angle_to(hacia))) > Artes.golpe_angulo():
			continue
		if objetivo.call("recibir_golpe", Artes.golpe_danio(), mira):
			aciertos += 1
			Impacto.chispa(objetivo.global_position + Vector2(0, -6) - mira * 4.0, mira)
		else:
			Impacto.chispa(objetivo.global_position + Vector2(0, -10) - mira * 6.0, -mira, Color("a3a4a6"), 1.0, "rebote")   # rebota (clinc)
	if aciertos > 0:
		Impacto.pausa(0.045)
		Impacto.temblar(1.5, 0.12)
		Sonido.efecto("golpe_acierto")
		aliento = minf(aliento_maximo(), aliento + Artes.golpe_recarga() * aciertos)


func lanzar_semilla() -> bool:
	if agotada or aliento < Artes.semilla_coste():
		return false
	var casilla := R.casilla_de(global_position)
	for s in get_tree().get_nodes_in_group("semillas"):
		if s.casilla == casilla:
			return false
	var semilla: Node2D = ESCENA_SEMILLA.new()
	semilla.casilla = casilla
	get_parent().add_child(semilla)
	aliento -= Artes.semilla_coste()
	_desde_ultima_semilla = 0.0
	Sonido.efecto("semilla_plantar")
	if aliento < 1.0:
		_agotarse()
	return true


func latido() -> bool:
	if _espera_latido > 0.0 or agotada or aliento < Artes.latido_coste():
		return false
	aliento -= Artes.latido_coste()
	_espera_latido = R.LATIDO_ESPERA
	Sonido.efecto("latido")
	_invulnerable = maxf(_invulnerable, R.LATIDO_INVULNERABLE)
	var centro := global_position + Vector2(0, -8)
	for nodo in get_tree().get_nodes_in_group("golpeables"):
		var objetivo := nodo as Node2D
		if objetivo and objetivo.has_method("empujar"):
			var hacia := objetivo.global_position - global_position
			if hacia.length() <= Artes.latido_radio():
				objetivo.call("empujar", hacia.normalized() * R.LATIDO_EMPUJE)
	# las ondas de los murciélagos de eco se deshacen
	for onda in get_tree().get_nodes_in_group("ondas"):
		if (onda as Node2D).global_position.distance_to(global_position) <= Artes.latido_radio() + 8.0:
			onda.call("disipar")
	for s in get_tree().get_nodes_in_group("semillas"):
		var hacia: Vector2 = s.global_position - global_position
		if hacia.length() <= Artes.latido_radio() and hacia.length() > 1.0:
			s.call("desplazar", _direccion_cardinal(hacia))
	var efecto: Node2D = ESCENA_LATIDO.new()
	efecto.position = Vector2(0, -12)
	add_child(efecto)
	RELIEVE.destello(self, Vector2(0, -12), Color("e6a852"), 1.2, 0.9, 0.35)
	if aliento < 1.0:
		_agotarse()
	return true


## El sigilo elegido (se cambia con R): «fuego», «hielo» o «rayo». Solo los aprendidos (marca «sigilo_<nombre>»).
func sigilo_elegido() -> String:
	var elegido := String(Estado.extra.get("sigilo", "fuego"))
	return elegido if Estado.tiene("sigilo_" + elegido) else "fuego"


## Con R, el siguiente sigilo aprendido (si hay más de uno); lo dice arriba
func cambiar_sigilo() -> bool:
	var sabidos: Array[String] = []
	for s in SIGILOS:
		if Estado.tiene("sigilo_" + s):
			sabidos.append(s)
	if sabidos.size() < 2:
		return false
	var siguiente := sabidos[(sabidos.find(sigilo_elegido()) + 1) % sabidos.size()]
	Estado.extra["sigilo"] = siguiente
	Sonido.efecto("pluma", -8.0, global_position, 0.1)
	var hud := get_tree().get_first_node_in_group("hud")
	if hud:
		hud.mostrar_mensaje(SIGILOS[siguiente])
	return true


## El sigilo (arte Runa, Sigilia): traza delante la runa elegida. La de fuego enciende, derrite y quema (se la
## enseña Taa en el Paso de la Escarcha); la de hielo congela y endurece la tinta (Mfereji, en el Canal de Tinta);
## la de rayo carga bobinas, diapasones y autómatas (Nyota, en el Observatorio de la Aurora).
func sigilo() -> bool:
	var coste := (SIGILO_COSTE - Artes.valor("sigilo_coste")) * (0.6 if Estado.tiene("pluma_ligera") else 1.0)     # (la pluma de Wino: gasta menos)
	var elegido := sigilo_elegido()
	if not Estado.tiene("sigilo_" + elegido) or _espera_sigilo > 0.0 or agotada or aliento < coste:
		return false
	aliento -= coste
	_espera_sigilo = SIGILO_ESPERA - Artes.valor("sigilo_espera")
	var efecto: Node2D = ({"hielo": SIGILO_HIELO, "rayo": SIGILO_RAYO}.get(elegido, SIGILO_FUEGO) as GDScript).new()
	efecto.position = global_position + direccion_mirada() * 18.0 + Vector2(0, -6)
	get_parent().add_child(efecto)
	if aliento < 1.0:
		_agotarse()
	aliento = minf(aliento_maximo(), aliento + Artes.valor("sigilo_devuelve"))     # (Runa 4: el sello de lacre)
	return true


## La Carga Sísmica (arte Tierra, Asterhaul; la enseña Mwamba en el Desfiladero del Meteorito): Maisha embiste
## hacia donde mira con una onda de ámbar por delante (combate/carga_sismica.gd). Rompe muros agrietados, empuja
## vagonetas, hace sonar los pilares-diapasón y vuelca a los Kaa-Jiwe. Mientras embiste no le hacen daño.
func carga() -> bool:
	var coste := CARGA_COSTE - Artes.valor("carga_coste")
	if not Estado.tiene("carga_sismica") or _espera_carga > 0.0 or agotada or escudo or aliento < coste:
		return false
	aliento -= coste
	_espera_carga = CARGA_ESPERA - Artes.valor("carga_espera")
	# (el cinto de ámbar la alarga; la piedra de amolar de Chuma, también)
	_empuje = direccion_mirada() * CARGA_IMPULSO * (1.0 + Artes.valor("tierra_alcance")) * (1.15 if Estado.tiene("piedra_amolar") else 1.0)
	_invulnerable = maxf(_invulnerable, 0.4)
	var efecto: Node2D = ESCENA_CARGA.new()
	efecto.maisha = self
	efecto.direccion = direccion_mirada()
	get_parent().add_child(efecto)
	if aliento < 1.0:
		_agotarse()
	return true


## El Pulso Magnético (arte Tierra, Asterhaul; lo enseña Moto en la Fundición de Escoria): un latido del cetro
## que tira del hierro meteórico. Todo lo que es «magneticos» recibe `recibir_pulso(dónde está Maisha)` y decide
## qué hace: lo quieto VIENE (las barcazas, los bloques-imán, los Kovu); lo que viene SE VA (las tenazas de Nyundo).
func pulso() -> bool:
	if not Estado.tiene("pulso_magnetico") or _espera_pulso > 0.0 or agotada or escudo or aliento < PULSO_COSTE:
		return false
	aliento -= PULSO_COSTE
	_espera_pulso = PULSO_ESPERA
	var efecto: Node2D = ESCENA_PULSO.new()
	efecto.position = global_position
	get_parent().add_child(efecto)
	for nodo in get_tree().get_nodes_in_group("magneticos"):
		nodo.call("recibir_pulso", global_position)
	if aliento < 1.0:
		_agotarse()
	return true


## La Resonancia de Ámbar (arte Tierra, Asterhaul; la enseña Pigo en la Aguja Caída): una nota del cetro que hace
## CANTAR a los monolitos-diapasón que alcanza (combate/resonancia_ambar.gd). Maisha solo despierta monolitos: son
## ellos, cantando, los que sostienen el cristal, llaman a los peñascos y rompen el vuelo de lo que pasa cerca.
func resonancia() -> bool:
	if not Estado.tiene("resonancia_ambar") or _espera_resonancia > 0.0 or agotada or escudo or aliento < RESONANCIA_COSTE:
		return false
	aliento -= RESONANCIA_COSTE
	_espera_resonancia = RESONANCIA_ESPERA
	var efecto: Node2D = ESCENA_RESONANCIA.new()
	efecto.position = global_position
	get_parent().add_child(efecto)
	if aliento < 1.0:
		_agotarse()
	return true


## (la onda de la carga la para en seco al chocar con algo)
func frenar_carga() -> void:
	_empuje = Vector2.ZERO


# --- Daño, caída y vuelta ----------------------------------------------------------

## Devuelve true si el daño se aplicó (false si era invulnerable o ya había caído)
func recibir_danio(cantidad: int, desde: Vector2, tipo: String) -> bool:
	if esta_caida or _invulnerable > 0.0:
		return false
	# el escudo para lo que viene de frente (no las explosiones)
	if escudo and tipo != "explosion":
		var hacia := (desde - global_position)
		if hacia.length() < 1.0 or hacia.normalized().dot(direccion_mirada()) > 0.15:
			Sonido.efecto("clinc", 0.0, global_position)
			Impacto.chispa(global_position + direccion_mirada() * 10.0 + Vector2(0, -10), -direccion_mirada(), Color("f9d77a"))
			_empuje = -direccion_mirada() * 50.0
			return false
	if tipo == "explosion":
		cantidad = R.EXPLOSION_AUTODANIO
	vida = maxi(0, vida - cantidad)
	_invulnerable = R.INVULNERABLE_TRAS_DANIO
	_ultimo_danio = Time.get_ticks_msec()
	var lejos := global_position - desde
	if lejos.length() > 0.1:
		_empuje = lejos.normalized() * 140.0
	herida.emit(vida)
	Sonido.efecto("maisha_cae" if vida <= 0 else "maisha_herida")
	Impacto.pausa(0.07)
	Impacto.temblar(3.0, 0.22)
	Impacto.fogonazo(Color("b03a44"), 0.15, 0.3)
	if vida > 0 and not _golpeando:
		expresar("danio", 0.4)
	if vida <= 0:
		esta_caida = true
		_sprite.play("reposo_" + mirando)
		caida.emit()
	return true


## Pierde una hoja de Vida sin golpe (el frío del Sendero Olvidado): ni el escudo la para ni la empuja
func perder_hoja() -> void:
	if esta_caida:
		return
	vida = maxi(0, vida - 1)
	_invulnerable = R.INVULNERABLE_TRAS_DANIO
	_ultimo_danio = Time.get_ticks_msec()
	herida.emit(vida)
	Sonido.efecto("maisha_cae" if vida <= 0 else "maisha_herida")
	Impacto.temblar(2.0, 0.18)
	if vida <= 0:
		esta_caida = true
		_sprite.play("reposo_" + mirando)
		caida.emit()


func es_invulnerable() -> bool:
	return _invulnerable > 0.0


func revivir(posicion: Vector2) -> void:
	global_position = posicion
	mareo = 0.0
	vida = vida_maxima()
	aliento = aliento_maximo()
	agotada = false
	esta_caida = false
	_empuje = Vector2.ZERO
	_invulnerable = 1.0
	# (y todo lo que frena, por si algo se quedó a medias)
	lentitud = 1.0
	pegajoso = 0.0
	hundida = 0.0
	viento = Vector2.ZERO
	_golpeando = false
	_poner_escudo(false)
	Impacto.restablecer_velocidad()


## Vuelve poco a poco a andar normal tras estar entumecida (al despertar en el Kitovu): la recuperación la lleva
## Maisha y no una animación de fuera, que podía cortarse y dejarla lenta para siempre
func recuperar_lentitud(segundos: float) -> void:
	_lentitud_vuelve = (1.0 - lentitud) / maxf(segundos, 0.1)


func _recuperar_entumecimiento(delta: float) -> void:
	if lentitud >= 1.0:
		_lenta_sin_motivo = 0.0
		return
	if _lentitud_vuelve <= 0.0:
		# lenta sin que nadie la esté recuperando: a los 20 s, se recupera sola (seguridad)
		_lenta_sin_motivo += delta
		if _lenta_sin_motivo > 20.0:
			_lentitud_vuelve = 0.1
	lentitud = minf(1.0, lentitud + _lentitud_vuelve * delta)
	if lentitud >= 1.0:
		_lentitud_vuelve = 0.0


## Levanta o baja el escudo de corteza (se dibuja delante de Maisha, hacia donde mira)
func _poner_escudo(si: bool) -> void:
	if si == escudo:
		if escudo:
			_colocar_escudo()
		return
	escudo = si
	if si:
		if _escudo_dibujo == null:
			_escudo_dibujo = Sprite2D.new()
			_escudo_dibujo.texture = load("res://arte/mundos/raiz/gruta/escudo.png")
			add_child(_escudo_dibujo)
		Sonido.efecto("tablas_coger", -6.0, global_position)
		_colocar_escudo()
	if _escudo_dibujo:
		_escudo_dibujo.visible = si


func _colocar_escudo() -> void:
	var d := direccion_mirada()
	# (de espaldas, el escudo asoma por encima del hombro, para que se vea que está levantado)
	_escudo_dibujo.position = Vector2(d.x * 9.0, -11.0 + d.y * 4.0) if mirando != "arriba" else Vector2(5, -21)
	_escudo_dibujo.z_index = 1
	_escudo_dibujo.scale = Vector2(0.75 if mirando == "lado" else 1.0, 1.0)


## Se toma una sopa de Juncia (tecla F o desde la mochila): devuelve hojas de vida.
## Devuelve false si no hay sopa o ya tiene toda la vida.
func tomar_sopa() -> bool:
	var hud := get_tree().get_first_node_in_group("hud")
	if esta_caida:
		return false
	if Estado.cuantos("sopa") <= 0:
		if hud and Estado.tiene("receta_sopa"):
			hud.mostrar_mensaje("No te queda sopa. Juncia cocina más con bayas y junco.")
		return false
	if vida >= vida_maxima():
		if hud:
			hud.mostrar_mensaje("Ya tienes todas las hojas.")
		return false
	Estado.quitar("sopa")
	vida = mini(vida_maxima(), vida + Estado.SOPA_CURA)
	herida.emit(vida)
	Sonido.efecto("sorber")
	Impacto.fogonazo(Color("8fd06a"), 0.12, 0.25)
	if not _golpeando:
		expresar("celebrar", 0.5)
	if hud:
		hud.mostrar_mensaje("¡Sopa caliente! +%d hojas" % Estado.SOPA_CURA)
	return true


## Pisa óxido de babosa: anda más despacio un rato
func pisar_oxido(segundos := 0.4) -> void:
	pegajoso = maxf(pegajoso, segundos)


## Está en nieve honda (fuera del sendero pisado): anda más despacio y no puede correr mientras dure
func hundirse(segundos := 0.15) -> void:
	hundida = maxf(hundida, segundos)


## Con las Artes del Árbol de la Vida aplicadas
func vida_maxima() -> int:
	return Artes.vida_maxima()


func aliento_maximo() -> float:
	return Artes.aliento_maximo()


func segundos_desde_danio() -> float:
	return (Time.get_ticks_msec() - _ultimo_danio) / 1000.0


# --- Aliento --------------------------------------------------------------------

func _actualizar_aliento(delta: float, direccion: Vector2) -> void:
	if agotada:
		_tiempo_agotada -= delta
		if _tiempo_agotada <= 0.0:
			agotada = false
	var ritmo := R.ALIENTO_RECUPERA
	if _desde_ultima_semilla > R.SEGUNDOS_SIN_LANZAR:
		ritmo = R.ALIENTO_RECUPERA_QUIETA if direccion == Vector2.ZERO else R.ALIENTO_RECUPERA_SIN_LANZAR
	aliento = minf(aliento_maximo(), aliento + ritmo * Artes.ritmo_aliento() * delta)


func _agotarse() -> void:
	aliento = 0.0
	agotada = true
	_tiempo_agotada = R.DURACION_AGOTAMIENTO


# --- Animación ------------------------------------------------------------------

## Gira a Maisha hacia una dirección (al llegar por una puerta, por ejemplo)
func mirar(direccion: Vector2) -> void:
	if absf(direccion.x) > absf(direccion.y):
		mirando = "lado"
		_sprite.flip_h = direccion.x < 0.0
	else:
		mirando = "arriba" if direccion.y < 0.0 else "abajo"
		_sprite.flip_h = false
	_reproducir("reposo_" + mirando)


func direccion_mirada() -> Vector2:
	match mirando:
		"arriba":
			return Vector2.UP
		"abajo":
			return Vector2.DOWN
	return Vector2.LEFT if _sprite.flip_h else Vector2.RIGHT


func _direccion_cardinal(v: Vector2) -> Vector2i:
	if abs(v.x) > abs(v.y):
		return Vector2i(int(sign(v.x)), 0)
	return Vector2i(0, int(sign(v.y)))


## Una expresión: "sorpresa", "celebrar", "despertar" (de frente) o "danio" (hacia donde mira).
## segundos = cuánto dura (0 = lo que dure la animación).
func expresar(nombre: String, segundos := 0.0) -> void:
	var anim := nombre + "_" + mirando
	if not _sprite.sprite_frames.has_animation(anim):
		anim = nombre + "_abajo"
		mirando = "abajo"
		_sprite.flip_h = false
	if not _sprite.sprite_frames.has_animation(anim):
		return
	# si corta un golpe a medias, el golpe se da por acabado (celebrar se repite en bucle y nunca avisaría
	# de que el golpe terminó: Maisha se quedaba celebrando para siempre)
	if _golpeando:
		_golpeando = false
		_ropa.ocultar_zona("arma", false)
	_sprite.play(anim)
	if segundos <= 0.0:
		var marcos := _sprite.sprite_frames
		var total := 0.0
		for i in marcos.get_frame_count(anim):
			total += marcos.get_frame_duration(anim, i)
		segundos = total / marcos.get_animation_speed(anim) + 0.15
	_emocion = segundos


func celebrar() -> void:
	expresar("celebrar", 1.6)


func _fin_emocion() -> void:
	_emocion = 0.0
	_reproducir("reposo_" + mirando)


func _al_terminar_animacion() -> void:
	if _golpeando:
		_golpeando = false
		_ropa.ocultar_zona("arma", false)


func _actualizar_animacion(direccion: Vector2) -> void:
	if direccion == Vector2.ZERO:
		_reproducir("reposo_" + mirando)
		return

	var ax: float = abs(direccion.x)
	var ay: float = abs(direccion.y)
	# Solo cambia de dirección si la nueva domina con claridad (o si la actual ya no sirve)
	if mirando == "lado":
		if ay > ax + MARGEN_GIRO or ax < 0.01:
			mirando = "arriba" if direccion.y < 0.0 else "abajo"
	else:
		if ax > ay + MARGEN_GIRO or ay < 0.01:
			mirando = "lado"
		else:
			mirando = "arriba" if direccion.y < 0.0 else "abajo"

	if mirando == "lado" and ax > 0.01:
		_sprite.flip_h = direccion.x < 0.0
	elif mirando != "lado":
		_sprite.flip_h = false
	_reproducir(("correr_" if corriendo else "andar_") + mirando)


func _reproducir(animacion: String) -> void:
	if _sprite.animation != animacion:
		_sprite.play(animacion)


func _color_polvo_paso() -> Color:
	var sc := Estado.escena_actual
	if sc in ["paso_escarcha", "sendero_olvidado", "ruinas_primer_arbol"]:
		return Color(0.86, 0.90, 0.98, 0.55)
	if sc in ["maandiko", "canal_tinta", "estanterias_colgantes", "observatorio_aurora", "seccion_prohibida"]:
		return Color(0.76, 0.72, 0.86, 0.45)
	if sc in ["desfiladero_meteorito", "mji_jiwe", "galerias_ambar", "fundicion_escoria"]:
		return Color(0.88, 0.68, 0.44, 0.55)
	return Color(0.84, 0.78, 0.62, 0.48)
