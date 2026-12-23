extends Node2D
## EL HUMO DE UNA CHIMENEA de Mji-Jiwe: sale mientras «encendida» esté a true. Va a los pies de la casa y «boca» dice
## dónde está la chimenea (en el HD-2D se ve en su ventanita de pie: DE_PIE en hd2d/espejo_hd2d.gd).

const TONOS := [Color("b8aeb0"), Color("948a92"), Color("d8c4b0")]

var boca := Vector2.ZERO
var encendida := false
var _humo: Array[Dictionary] = []


func _process(delta: float) -> void:
	if not encendida and _humo.is_empty():
		return
	if encendida and randf() < delta * 2.6:
		_humo.append({"p": boca + Vector2(randf_range(-2, 2), 0), "t": 0.0, "c": TONOS[randi() % 3]})
	for h in _humo:
		h["t"] += delta
		h["p"] += Vector2(3.0 + sin(h["t"] * 2.0) * 3.0, -9.0) * delta
	_humo = _humo.filter(func(h: Dictionary) -> bool: return h["t"] < 3.4)
	queue_redraw()


func _draw() -> void:
	for h in _humo:
		draw_circle((h["p"] as Vector2).round(), 2.0 + h["t"] * 1.5, Color(h["c"], 0.55 * (1.0 - h["t"] / 3.4)))
