extends "res://scripts/mundo/escena_mundo.gd"
## CAÑADA DEL ECO: el camino del Bosque Cobrizo al Lago Espejo (el quinto de los caminos de Raíz).
## Una garganta entre dos paredes de peña, con mesetas de hierba encima; un arroyo baja hacia el lago y el camino
## lo cruza por un puentecito y un vado. MBUZI, la cabra montés pastora, vive en su aprisco del norte (encargo:
## llevarle sus doce cabras al corral, ver canada/cabras.gd; después descuelga la ESCALA DE CUERDA hasta la cornisa del
## quinto ECO PERDIDO). Una zona corrupta en el ensanche del sur y un secreto tras un matorral al noroeste.
## Al oeste, el paso al Lago Espejo (aún cerrado).

const CHARLA_SCRIPT := preload("res://scripts/mundo/charla.gd")
const PEDREGAL := preload("res://scripts/mundo/canada/pedregal.gd")
const CABRAS := preload("res://scripts/mundo/canada/cabras.gd")
const CORRAL := preload("res://scripts/mundo/canada/corral.gd")


func _ready() -> void:
	super()
	var filas: PackedStringArray = $Region.get("_filas")
	var pedregal: Node2D = PEDREGAL.new()
	pedregal.name = "Pedregal"
	pedregal.preparar(filas)
	$Region.add_child(pedregal)
	get_tree().get_first_node_in_group("corrupcion").aplicar_a(pedregal)
	_poner_cabras(filas)
	_maisha.caida.connect(_al_caer_fuera_de_zona)
	$Corrupcion.region_purgada.connect(_al_purgar_region)
	if not Estado.tiene("canada_llegada"):
		_pensar_al_llegar.call_deferred()


func _pensar_al_llegar() -> void:
	await get_tree().create_timer(2.0).timeout
	if not is_inside_tree() or Estado.tiene("canada_llegada"):
		return
	Estado.marcar("canada_llegada")
	await CHARLA_SCRIPT.hablar(self, "canada_llegada")


func _al_caer_fuera_de_zona() -> void:
	for zona in get_tree().get_nodes_in_group("zonas"):
		if zona.estado == zona.Estado.CERRADA:
			return
	var punto := _maisha.global_position
	_hud.fundido(func() -> void: _maisha.revivir(punto))


func _al_purgar_region() -> void:
	await get_tree().create_timer(2.5).timeout
	_hud.mostrar_mensaje("¡La Cañada del Eco vuelve a sonar a agua y a viento!")


## Las doce cabras, sueltas por el prado en tres grupos (Tumbo, la última, sola y mirando), y su corral, junto a la casa
func _poner_cabras(filas: PackedStringArray) -> void:
	var corral: Node2D = CORRAL.new()
	corral.name = "Corral"
	$Entidades.add_child(corral)
	var cabras: Node2D = CABRAS.new()
	cabras.name = "Cabras"
	cabras.filas = filas
	cabras.casillas.assign([Vector2(27, 12), Vector2(29, 14), Vector2(31, 11), Vector2(54, 11), Vector2(56, 14), Vector2(52, 16),
		Vector2(58, 16), Vector2(64, 16), Vector2(66, 18), Vector2(68, 16), Vector2(63, 19), Vector2(53, 9)])
	$Entidades.add_child(cabras)
