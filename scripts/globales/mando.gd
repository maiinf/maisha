extends Node
## TECLA O BOTÓN (se carga solo al arrancar): recuerda si lo último usado ha sido el mando o el teclado, para que las
## ayudas en pantalla enseñen el botón o la tecla.
##   - Mando.tecla("J") da «J» con teclado y «X» con mando (PIEL.tecla y PIEL.barra_teclas ya lo hacen solas).
##   - En los textos, la tecla va entre llaves: Mando.texto("Pulsa {J} para golpear").
## Los botones, con los nombres del mando de Xbox. La prueba prueba_mando comprueba que coinciden con project.godot.

const BOTON := {
	"WASD": "Stick", "E": "A", "Espacio": "A", "J": "X", "J (mantener)": "X (mantener)", "K": "Y", "L": "B", "C": "LB", "U": "RB",
	"I": "LT", "O": "RT", "P": "L3", "R": "RS→", "F": "R3", "Tab": "Select", "Esc": "Start",
}

var en_uso := false


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS


func _input(evento: InputEvent) -> void:
	if evento is InputEventJoypadButton or (evento is InputEventJoypadMotion and absf(evento.axis_value) > 0.5):
		en_uso = true
	elif evento is InputEventKey or evento is InputEventMouseButton:
		en_uso = false


## La etiqueta de una tecla para lo que se está usando. Con mando, «E / Clic» o «↑↓ / Ratón» se quedan sin el ratón
func tecla(etiqueta: String) -> String:
	if not en_uso:
		return etiqueta
	var sin_raton := etiqueta.get_slice(" / ", 0)
	return BOTON.get(sin_raton, sin_raton)


func texto(t: String) -> String:
	if not t.contains("{"):
		return t
	for k: String in BOTON:
		t = t.replace("{%s}" % k, tecla(k))
	return t
