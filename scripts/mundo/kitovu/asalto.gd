extends Node
## EL ASALTO AL HUERTO: la primera pelea del juego, de noche (lo pone kitovu.gd entre el golpe y el amanecer).
## Los Petrinos han roto la cerca. Shamba ya está fuera con su rastrillo y Maisha sale con el cetro recién cogido.
## Primero viene uno solo (con él se aprende el golpe: la lección la da kitovu.gd) y luego tres más.
## Si Maisha cae, se levanta junto a la casa y sigue donde estaba: los que ya cayeron no vuelven.
## Al acabar, los dos entran en casa (casa_shamba.gd sigue con la mañana).

const PETRINO := preload("res://scripts/enemigos/petrino.gd")
const SHAMBA := preload("res://scripts/mundo/kitovu/shamba_rastrillo.gd")
const CHARLA := preload("res://scripts/mundo/charla.gd")
const HORA := 0.695                             # noche con luna: se ve bien la pelea
const SITIO_SHAMBA := Vector2(37.2, 26.4) * 16.0
const JUNTO_A_LA_CASA := Vector2(33.0, 26.5) * 16.0
const TANDAS := [[Vector2(41.5, 26.4)], [Vector2(44.6, 25.4), Vector2(42.4, 27.6), Vector2(46.4, 27.0)]]

var _shamba: Node2D
var _maisha: Node2D
var _tanda := 0
var _luchando := false


func _ready() -> void:
	Reloj.hora_fija = HORA
	_maisha = get_tree().get_first_node_in_group("maisha")
	_maisha.caida.connect(_al_caer)
	_shamba = SHAMBA.new()
	_shamba.id = "shamba"
	_shamba.position = SITIO_SHAMBA
	get_parent().get_node("Entidades").add_child(_shamba)
	_empezar.call_deferred()


func _exit_tree() -> void:
	Reloj.hora_fija = -1.0


func _empezar() -> void:
	if Estado.tiene("asalto_vencido"):               # se cerró el juego justo al ganar
		_acabar()
		return
	_maisha.set("puede_actuar", false)
	_soltar_tanda()
	for e in get_tree().get_nodes_in_group("enemigos"):
		e.process_mode = Node.PROCESS_MODE_DISABLED     # (espera a que acaben de hablar)
	await get_tree().create_timer(0.9).timeout
	_shamba.blandir()
	await CHARLA.hablar(_shamba, "shamba")
	for e in get_tree().get_nodes_in_group("enemigos"):
		e.process_mode = Node.PROCESS_MODE_INHERIT
	_maisha.set("puede_actuar", true)
	_luchando = true


func _soltar_tanda() -> void:
	for p: Vector2 in TANDAS[_tanda]:
		var e: Node2D = PETRINO.new()
		e.position = p * 16.0
		get_parent().get_node("Entidades").add_child(e)
	_tanda += 1


func _process(_delta: float) -> void:
	if not _luchando or not get_tree().get_nodes_in_group("enemigos").is_empty():
		return
	if _tanda < TANDAS.size():
		_soltar_tanda()
		Sonido.efecto("piedra_rompe")
		Impacto.temblar(2.0, 0.3)
		_gritar("¡Que vienen más! ¡Tres! ¡O cuatro! ¡No veo bien!")
	else:
		_luchando = false
		_acabar()


func _gritar(texto: String) -> void:
	get_tree().get_first_node_in_group("dialogo").susurrar(_shamba, texto, 3.0)


func _al_caer() -> void:
	get_tree().get_first_node_in_group("hud").fundido(func() -> void:
		_maisha.revivir(JUNTO_A_LA_CASA)
		_gritar("¡Arriba, arriba! ¡Que solo son piedras!"))


func _acabar() -> void:
	Estado.marcar("asalto_vencido")
	_maisha.set("puede_actuar", false)
	Sonido.musica("noche", 2.0)
	Sonido.fanfarria("tarea")
	await get_tree().create_timer(1.2).timeout
	await CHARLA.hablar(_shamba, "shamba")
	Estado.ir_a("casa_shamba", "salida")
	_maisha.set("puede_actuar", false)
