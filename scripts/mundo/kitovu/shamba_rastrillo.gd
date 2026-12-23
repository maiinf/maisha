extends "res://scripts/mundo/aldea/aldeano.gd"
## MZEE SHAMBA CON EL RASTRILLO, la noche del asalto: a los Petrinos que se le acercan los aparta de un rastrillazo.
## No les hace daño (eso es cosa de Maisha). Mientras hay pelea no se para a hablar.

const RASTRILLO := preload("res://arte/mundos/kitovu/rastrillo.png")
const ALCANCE := 30.0
const GRITOS := ["¡Fuera!", "¡Esa col no!", "¡Que pica, ¿eh?!", "¡Ay, mi espalda!"]

var _rastrillo: Sprite2D
var _descanso := 1.0
var _golpes := 0


func _ready() -> void:
	super()
	remove_from_group("interactuables")
	_tiene_novedad = false
	_rastrillo = Sprite2D.new()
	_rastrillo.texture = RASTRILLO
	_rastrillo.offset = Vector2(0, -10)            # gira por donde lo agarra
	_rastrillo.position = Vector2(13, -9)
	add_child(_rastrillo)


func _process(delta: float) -> void:
	super(delta)
	_descanso -= delta
	if _descanso > 0.0:
		return
	for e in get_tree().get_nodes_in_group("enemigos"):
		if e.global_position.distance_to(global_position) < ALCANCE:
			blandir()
			e.empujar((e.global_position - global_position).normalized() * 200.0)
			get_tree().get_first_node_in_group("dialogo").susurrar(self, GRITOS[_golpes % GRITOS.size()], 1.4)
			_golpes += 1
			return


func blandir() -> void:
	_descanso = 1.6
	Sonido.efecto("cetro_golpe", -4.0, global_position)
	var t := create_tween()
	t.tween_property(_rastrillo, "rotation", 1.3, 0.12)
	t.tween_property(_rastrillo, "rotation", 0.0, 0.35).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
