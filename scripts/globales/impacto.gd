extends Node
## IMPACTO: lo que hace que un golpe «se sienta». Se usa desde cualquier sitio:
##   Impacto.pausa(0.05)              congela el juego un instante (al acertar un golpe)
##   Impacto.temblar(2.0, 0.2)        tiembla la cámara
##   Impacto.chispa(pos, direccion)   estrella de chispas donde acierta el cetro
##   Impacto.onda(pos)                destello, onda, humo y chispas de una explosión
##   Impacto.fogonazo(color, a)       la pantalla entera se tiñe un instante (daño, Corazón roto)
##   Impacto.poner_lenta(0.35)        cámara lenta (1.0 = velocidad normal)
## La velocidad del juego (Engine.time_scale) solo la toca este script: cámara lenta × parón de impacto. Así un parón
## que empieza durante la cámara lenta no puede dejar el juego lento para siempre al terminar.
## Todo se puede apagar con «activo = false» (para quien se maree con los temblores).

const CHISPA := preload("res://scripts/efectos/chispa_golpe.gd")
const ONDA := preload("res://scripts/efectos/onda_explosion.gd")
const POLVO_PISADA := preload("res://scripts/efectos/polvo_pisada.gd")

var activo := true
var temblores := true

var _pausas := 0
var _lenta := 1.0                  # la cámara lenta (1.0 = normal)
var _base := 1.0                   # la velocidad sin efectos (las pruebas la suben para ir más deprisa)
## hacia dónde se corre la cámara (lo pone una escena, p. ej. para que se vea un jefe); el temblor va encima
var encuadre := Vector2.ZERO
## desplazamiento instantáneo de sacudida + impulso direccional (lo lee también la Camera3D de espejo_hd2d.gd)
var sacudida := Vector2.ZERO
var _impulso := Vector2.ZERO
var _temblor := 0.0
var _temblor_dura := 0.0
var _temblor_tiempo := 0.0
var _capa: CanvasLayer
var _velo: Control
var _velo_col := Color(1, 1, 1, 0)
var _lenta_desde := 0.0            # segundos reales en cámara lenta (si se olvida quitarla, se quita sola)


const AJUSTES := "user://ajustes.cfg"


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	var cfg := ConfigFile.new()
	if cfg.load(AJUSTES) == OK:
		temblores = bool(cfg.get_value("juego", "temblores", true))
	_capa = CanvasLayer.new()
	_capa.layer = 12
	add_child(_capa)
	_velo = Control.new()
	_velo.set_anchors_preset(Control.PRESET_FULL_RECT)
	_velo.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_velo.draw.connect(_dibujar_velo)
	_capa.add_child(_velo)


## Activa o quita los temblores de pantalla (se guarda)
func poner_temblores(si: bool) -> void:
	temblores = si
	if not si:
		_temblor = 0.0
	var cfg := ConfigFile.new()
	cfg.load(AJUSTES)
	cfg.set_value("juego", "temblores", si)
	cfg.save(AJUSTES)


## Congela el juego unos instantes (en tiempo real, aunque el juego vaya más rápido o más lento)
func pausa(segundos: float) -> void:
	if not activo or segundos <= 0.0:
		return
	_tomar_base()
	_pausas += 1
	_aplicar_velocidad()
	await get_tree().create_timer(segundos, true, false, true).timeout
	_pausas = maxi(0, _pausas - 1)
	_aplicar_velocidad()


## Cámara lenta (1.0 = velocidad normal)
func poner_lenta(factor: float) -> void:
	_tomar_base()
	_lenta = clampf(factor, 0.05, 1.0)
	_aplicar_velocidad()


## Todo a velocidad normal (al cambiar de escena, por si algo se quedó a medias)
func restablecer_velocidad() -> void:
	if _pausas == 0 and is_equal_approx(_lenta, 1.0):
		return                         # (no hay nada a medias: no se toca)
	_lenta = 1.0
	_pausas = 0
	_aplicar_velocidad()


## Si no hay ningún efecto en marcha, la velocidad que haya ahora es la de base
func _tomar_base() -> void:
	if _pausas == 0 and is_equal_approx(_lenta, 1.0):
		_base = Engine.time_scale


func _aplicar_velocidad() -> void:
	Engine.time_scale = _base * _lenta * (0.05 if _pausas > 0 else 1.0)


func temblar(fuerza: float, segundos: float) -> void:
	if not activo or not temblores:
		return
	# si ya está temblando más fuerte, no lo rebaja
	var queda := _temblor * (1.0 - _temblor_tiempo / maxf(_temblor_dura, 0.001))
	if fuerza >= queda:
		_temblor = fuerza
		_temblor_dura = segundos
		_temblor_tiempo = 0.0


func chispa(pos: Vector2, direccion: Vector2, color := Color("fff3c4"), escala := 1.0, tipo := "normal") -> void:
	if not activo:
		return
	var nodo: Node2D = CHISPA.new()
	nodo.global_position = pos
	nodo.direccion = direccion
	nodo.color = color
	nodo.escala = escala
	nodo.tipo = tipo
	_al_mundo(nodo)
	if temblores and direccion.length_squared() > 0.001:
		impulso(direccion.normalized(), 1.6 * clampf(escala, 0.7, 2.2))


func impulso(direccion: Vector2, fuerza := 2.0) -> void:
	if not activo or not temblores:
		return
	_impulso = (direccion.normalized() * fuerza).limit_length(6.5)


func polvo_pisada(pos: Vector2, color := Color(0.86, 0.80, 0.66, 0.5)) -> void:
	if not activo:
		return
	var nodo: Node2D = POLVO_PISADA.new()
	nodo.global_position = pos
	nodo.color = color
	_al_mundo(nodo)


func onda(pos: Vector2, fuerza := 1.0) -> void:
	if not activo:
		return
	var nodo: Node2D = ONDA.new()
	nodo.global_position = pos
	nodo.fuerza = fuerza
	_al_mundo(nodo)


func fogonazo(color: Color, alfa := 0.35, segundos := 0.25) -> void:
	if not activo:
		return
	_velo_col = Color(color.r, color.g, color.b, alfa)
	_velo.queue_redraw()
	var t := create_tween()
	t.tween_method(_poner_alfa_velo, alfa, 0.0, segundos)


func _poner_alfa_velo(a: float) -> void:
	_velo_col.a = a
	if _velo:
		_velo.queue_redraw()


func _dibujar_velo() -> void:
	if _velo_col.a <= 0.004:
		return
	var r := _velo.get_rect()
	# Centro sutil para no cegar el combate y viñeta periférica intensa de impacto
	_velo.draw_rect(r, Color(_velo_col.r, _velo_col.g, _velo_col.b, _velo_col.a * 0.36))
	var bandas := 5
	for i in bandas:
		var m := float(i) * 8.0
		var grosor := 9.0
		var a_b := _velo_col.a * (1.0 - float(i) / float(bandas)) * 0.42
		var col_b := Color(_velo_col.r, _velo_col.g, _velo_col.b, a_b)
		_velo.draw_rect(Rect2(m, m, r.size.x - m * 2.0, grosor), col_b)
		_velo.draw_rect(Rect2(m, r.size.y - m - grosor, r.size.x - m * 2.0, grosor), col_b)
		_velo.draw_rect(Rect2(m, m + grosor, grosor, maxf(0.0, r.size.y - (m + grosor) * 2.0)), col_b)
		_velo.draw_rect(Rect2(r.size.x - m - grosor, m + grosor, grosor, maxf(0.0, r.size.y - (m + grosor) * 2.0)), col_b)


func _al_mundo(nodo: Node2D) -> void:
	var escena := get_tree().current_scene
	if escena:
		escena.add_child(nodo)


func _process(delta: float) -> void:
	# seguridad: una cámara lenta no dura nunca tanto; si alguien olvidó quitarla, se quita
	if _lenta < 1.0:
		_lenta_desde += delta / maxf(Engine.time_scale, 0.001)
		if _lenta_desde > 8.0:
			push_warning("Impacto: la cámara lenta llevaba demasiado tiempo puesta; se quita")
			_lenta = 1.0
			_aplicar_velocidad()
	else:
		_lenta_desde = 0.0
	var real := delta / maxf(Engine.time_scale, 0.001)
	_impulso = _impulso.lerp(Vector2.ZERO, clampf(1.0 - exp(-22.0 * real), 0.0, 1.0))
	if _impulso.length_squared() < 0.02:
		_impulso = Vector2.ZERO
	var camara := get_viewport().get_camera_2d()
	if _temblor <= 0.0:
		sacudida = _impulso.round() if temblores else Vector2.ZERO
		if camara:
			camara.offset = encuadre + sacudida
		return
	# el temblor corre en tiempo real (no se para con la pausa del golpe)
	_temblor_tiempo += real
	var resto := 1.0 - _temblor_tiempo / maxf(_temblor_dura, 0.001)
	if resto <= 0.0:
		_temblor = 0.0
		sacudida = _impulso.round() if temblores else Vector2.ZERO
		if camara:
			camara.offset = encuadre + sacudida
		return
	var decay := resto * resto
	var f := _temblor * decay
	sacudida = (_impulso + Vector2(randf_range(-f, f), randf_range(-f, f))).round() if temblores else Vector2.ZERO
	if camara:
		camara.offset = encuadre + sacudida
