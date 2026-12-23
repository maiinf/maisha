extends Node3D
## EL ESPEJO HD-2D: dibuja en 3D la escena 2D que se está jugando, sin cambiar nada del juego.
## El juego sigue siendo 2D por dentro (física, enemigos, zonas, diálogos...); esto solo cambia CÓMO SE VE:
##   - EL SUELO: cerca de Maisha, la capa de suelo (abajo); más lejos, el suelo pintado del mapa
##     (arte/mundos/<mundo>/suelos/<mapa>_suelo.png).
##   - LAS PEÑAS («0» del mapa) se levantan como bloques de roca, con el suelo pintado encima.
##   - CADA DIBUJO del mundo (Sprite2D y AnimatedSprite2D) tiene su gemelo 3D DE PIE (Sprite3D que mira a la cámara),
##     en su sitio del suelo y con SOMBRA real; lo que va pegado al suelo (z por debajo de -4) se tumba en el suelo.
##     Las capas de un mismo personaje (cuerpo, ropa, cetro) se apoyan en el mismo punto del suelo.
##   - LO QUE SE DIBUJA CON CÓDIGO (_draw) va por capas (el «canal» visibility_layer de cada dibujo):
##       · lo del suelo y los efectos (zonas de Giza, hierba, brotes, avisos, golpes...): se pinta en una CAPA DE
##         SUELO (un SubViewport que mira la misma escena 2D) que se tumba sobre el suelo 3D alrededor de Maisha;
##       · lo de pantalla (niebla, hojas, nevada, ventisca, rayos de sol): CAPA DE PANTALLA, delante, como en 2D;
##       · lo que va de pie (llamas, halos, el «!»...: DE_PIE): en una VENTANITA de pie sobre su objeto;
##       · las sombras ovaladas pintadas (sombra.gd): no se ven (ya hay sombras de verdad).
##     Los dibujos pegados al suelo (z por debajo de -4) también van a la capa de suelo.
##   - UNA CÁMARA en perspectiva que sigue a Maisha, el sol (con el reloj del día) y algo de niebla.
## La escena 2D no se oculta: solo deja de pintarse en la pantalla principal (canvas_cull_mask); la interfaz
## (CanvasLayer) sigue igual. Medidas: 16 px = 1 m (una casilla).

const PX := 1.0 / 16.0
const ALTO_PENA := 1.25            # metros que se levanta una peña (lo que mide su pared pintada: unos 20 px)
## Mapas en los que la pared pintada es el doble de alta (gargantas y montaña: pintar_suelo, «cara=2»)
const PARED_DOBLE := ["canada_eco", "paso_piedra", "sendero_olvidado", "ruinas_primer_arbol", "paso_escarcha", "maandiko", "canal_tinta"]
## Mapas con altura de pared propia en casillas (p. ej. Sección Prohibida: estanterías de 24 px = 1,5 casillas)
const ALTO_MAPA := {
	"seccion_prohibida": 1.5,
	"desfiladero_meteorito": 1.625,
	"mji_jiwe": 0.75,
	"galerias_ambar": 1.625,
	"fundicion_escoria": 1.625,
	"nucleo_estrella": 1.625,
	"dunas_penumbra": 1.25,
}
## Mapas en los que «0» no es peña sino cielo o vacío (no se levantan bloques de roca)
const SIN_PENAS := ["observatorio_aurora", "aguja_caida", "mirador_ocaso", "jioni", "calzada_obeliscos", "horizonte_inmovil"]
const SUELO_BAJO := -4             # dibujos con z_index <= SUELO_BAJO: se tumban en el suelo
const PLATAFORMAS := ["barcaza.gd", "penasco.gd"] # plataformas elevadas sobre vacío o escoria
const CAMARA_INCLINACION := -48.0  # grados (mirando hacia abajo)
const CAMARA_DISTANCIA := 30.0     # metros hasta Maisha (se ve más o menos lo mismo que en 2D)
const CAMARA_FOV := 30.0
const LEJOS := 30.0                # metros: más allá de esto (de la cámara), los gemelos no se copian
## Los canales de dibujo (visibility_layer) del mundo; la interfaz se queda en el 1, el de siempre. La pantalla
## principal deja de pintar estos canales y las capas pintan solo el suyo.
const CANAL_SUELO := 1 << 12
const CANAL_GEMELO := 1 << 13
const CANAL_PANTALLA := 1 << 14
const CANAL_NADA := 1 << 15
const CANAL_PIE := 1 << 16
## Un bit distinto por cada ventanita de pie (14 bits libres en 0..19) para que un objeto cercano no se cuele en la ventana de otro
const PIE_BITS: Array[int] = [
	1 << 16, 1 << 17, 1 << 18, 1 << 19,
	1 << 2, 1 << 3, 1 << 4, 1 << 5, 1 << 6, 1 << 7, 1 << 8, 1 << 9, 1 << 10, 1 << 11,
]
const CANAL_PIE_TODOS := (1 << 16) | (1 << 17) | (1 << 18) | (1 << 19) \
	| (1 << 2) | (1 << 3) | (1 << 4) | (1 << 5) | (1 << 6) | (1 << 7) \
	| (1 << 8) | (1 << 9) | (1 << 10) | (1 << 11)
const CANALES_MUNDO := CANAL_SUELO | CANAL_GEMELO | CANAL_PANTALLA | CANAL_NADA | CANAL_PIE_TODOS
## Los que dibujan con código algo que va DE PIE (llamas, halos, el «!» de los aldeanos, la niebla de un arco):
## lo que dibujan ellos (o sus hijos sin script) se ve en una VENTANITA de pie sobre ellos (_ventanas)
const DE_PIE := ["brasero.gd", "fogata.gd", "farol.gd", "farol_runico.gd", "eco_perdido.gd", "esencia.gd",
	"recogible.gd", "arco_ruinas.gd", "portal.gd", "aldeano.gd", "taa.gd", "vecino.gd", "escriba.gd",
	"bobina.gd", "saa.gd", "grimorio_tinta.gd", "rasgos_maisha.gd", "kimya.gd", "roca_mineral.gd", "escarcha.gd",
	"piedra_recuerdo.gd", "primer_arbol.gd", "buibui.gd", "guardian.gd", "kambare.gd", "mamba.gd",
	"cangrejo.gd", "rescoldo.gd", "espinas_paso.gd", "gallina_perdida.gd", "barca_bata.gd", "chispa_golpe.gd",
	"nyundo.gd", "popo.gd", "pluma_cuchilla.gd", "corazon_meteorito.gd", "puerta_triple.gd", "poste_farol.gd",
	"kengele.gd", "kifaru.gd", "kipanga.gd", "humo_chimenea.gd"]
const VENTANA := Vector2i(320, 288)       # píxeles de cada ventanita (cubre tenazas de Nyundo y ondas de Popo)
const VENTANA_PIE := Vector2(160, 176)     # dónde cae el pie del objeto dentro de la ventanita
const VENTANAS := 14                      # como mucho, las de los 14 objetos de pie más cerca de la cámara
const LADO_CAPA := 1024            # píxeles de la capa de suelo (64 m alrededor de Maisha)
## El suelo cercano: la capa de suelo, con luz (para las sombras)
## Con «hundido» = 0 es el suelo, con un agujero donde hay agua o escoria; con 1, el agua o la escoria fundida.
## «agua» es la máscara del mapa (1 píxel por casilla).
const SOMBREADOR_CAPA := """
shader_type spatial;
render_mode diffuse_lambert;
uniform sampler2D capa : filter_nearest, source_color;   // (sin source_color, con Vulkan el suelo salía lavado)
uniform sampler2D agua : filter_linear;
uniform sampler2D penas_mask : filter_linear;
uniform vec2 origen = vec2(0.0);
uniform vec2 casillas = vec2(1.0);
uniform float lado = 1024.0;
uniform float hundido = 0.0;
uniform float hay_agua = 1.0;
uniform float hay_penas_mask = 0.0;
uniform float es_escoria = 0.0;
uniform float tipo_liquido = 0.0; // 0: agua clara, 1: escoria, 2: tinta, 3: estanque ocaso
void fragment() {
	vec3 c = texture(capa, UV).rgb;
	vec3 emision = vec3(0.0);
	float rugosidad = 0.94;
	float especular = 0.08;
	vec2 px = origen + UV * lado;
	vec2 uv_mapa = px / 16.0 / casillas;
	if (hundido < 0.5 && hay_penas_mask > 0.5) {
		float cerca_pena = texture(penas_mask, uv_mapa).r;
		c *= mix(1.0, 0.78, smoothstep(0.04, 0.52, cerca_pena));
	}
	if (hay_agua > 0.5) {
		// (la máscara, suavizada y con un temblor, para que la orilla sea curva como la pintada y no en escalones)
		float temblor = sin(px.x * 0.37 + px.y * 0.21) * 0.06 + sin(px.y * 0.53 - px.x * 0.17) * 0.05;
		float es_agua = texture(agua, uv_mapa).r + temblor;
		if (hundido < 0.5 && es_agua > 0.5) { discard; }
		if (hundido > 0.5 && es_agua <= 0.04) { discard; }
		if (hundido < 0.5) {
			// Labio del terreno junto al agua o resplandor incandescente sobre el pretil de la escoria
			if (es_escoria > 0.5) {
				float calidez = smoothstep(0.24, 0.50, es_agua);
				float latido_borde = 0.85 + 0.15 * sin(TIME * 2.2 + px.x * 0.04);
				c += vec3(0.22, 0.08, 0.01) * calidez * latido_borde;
				emision += vec3(0.14, 0.045, 0.005) * calidez * latido_borde;
			} else {
				float filo_piedra = smoothstep(0.32, 0.45, es_agua) * (1.0 - smoothstep(0.45, 0.50, es_agua));
				float humedad = smoothstep(0.45, 0.50, es_agua);
				c = c * (1.0 + 0.08 * filo_piedra) * mix(1.0, 0.84, humedad);
			}
		} else {
			if (es_agua < 0.51) {
				// Talud / canto vertical sumergido entre la cota 0 y el líquido (-0.35 m), eliminando huecos negros
				float h_muro = clamp((es_agua - 0.14) / 0.37, 0.0, 1.0);
				if (es_escoria > 0.5) {
					vec3 roca_forja = mix(vec3(0.16, 0.08, 0.06), vec3(0.48, 0.18, 0.05), h_muro * h_muro);
					c = mix(c * 0.32, roca_forja, 0.78);
					emision = vec3(0.26, 0.07, 0.01) * pow(h_muro, 2.2);
				} else if (tipo_liquido > 2.5) {
					vec3 sillar_ocaso = mix(vec3(0.28, 0.18, 0.22), vec3(0.16, 0.10, 0.16), h_muro);
					c = mix(c * 0.48, sillar_ocaso, 0.68);
				} else if (tipo_liquido > 1.5) {
					vec3 sillar_tinta = mix(vec3(0.22, 0.22, 0.30), vec3(0.08, 0.08, 0.15), h_muro);
					c = mix(c * 0.45, sillar_tinta, 0.72);
				} else {
					vec3 ribera = mix(vec3(0.24, 0.22, 0.18), vec3(0.10, 0.15, 0.16), h_muro);
					c = mix(c * 0.52, ribera, 0.62);
				}
				rugosidad = 0.88;
				especular = 0.12;
			} else {
				float orilla = smoothstep(0.51, 0.76, es_agua);
				float onda_orilla = 0.5 + 0.5 * sin(es_agua * 26.0 - TIME * 2.4 + sin(px.x * 0.12 + px.y * 0.09) * 2.0);
				float espuma = (1.0 - smoothstep(0.51, 0.62, es_agua)) * step(0.46, onda_orilla);
				if (es_escoria > 0.5) {
					float lum_e = dot(c, vec3(0.299, 0.587, 0.114));
					float es_magma = smoothstep(0.36, 0.68, lum_e);
					float pulso = 0.5 + 0.5 * sin(px.x * 0.055 + TIME * 1.3) * cos(px.y * 0.065 - TIME * 0.95);
					vec3 magma = c * (1.0 + 0.18 * pulso) + vec3(0.18, 0.06, 0.0) * smoothstep(0.45, 1.0, pulso);
					vec3 costra = c * 0.82;
					c = mix(costra, magma, es_magma) * mix(0.68, 1.0, orilla);
					c += vec3(0.32, 0.12, 0.02) * espuma * 0.55;
					emision = (c * 0.34 * es_magma + vec3(0.14, 0.04, 0.0) * espuma) * mix(0.55, 1.0, orilla);
					rugosidad = mix(0.90, 0.48, es_magma);
					especular = mix(0.10, 0.28, es_magma);
				} else if (tipo_liquido > 2.5) {
					// Estanque del Valle del Ocaso: reflejo crepuscular ámbar-malva y estelas horizontales suaves
					float u_onda = px.x * 0.045 + sin(px.y * 0.24 + TIME * 0.9) * 1.8;
					float v_onda = px.y * 0.34 - TIME * 1.15;
					float rizo = 0.5 + 0.5 * sin(v_onda + sin(u_onda) * 2.2);
					float destello = smoothstep(0.86, 0.99, rizo) * (0.5 + 0.5 * sin(px.x * 0.11 - TIME * 1.6));
					c = mix(c, vec3(0.28, 0.14, 0.26), 0.18) + vec3(0.20, 0.13, 0.06) * destello;
					c = mix(c, vec3(0.98, 0.84, 0.62), espuma * 0.36);
					c *= mix(0.62, 1.0, orilla);
					emision = vec3(0.07, 0.04, 0.02) * destello;
					rugosidad = 0.22;
					especular = 0.50;
				} else if (tipo_liquido > 1.5) {
					// Tinta viva de Sigilia: corriente horizontal satinada índigo-plata sin manchas redondas
					float flujo = px.y * 0.38 + sin(px.x * 0.06 - TIME * 1.4 + sin(px.y * 0.19) * 1.5) * 1.7;
					float hebra = smoothstep(0.88, 0.995, 0.5 + 0.5 * sin(flujo)) * (0.45 + 0.55 * cos(px.x * 0.09 - TIME * 1.8));
					c = mix(c, vec3(0.06, 0.07, 0.16), 0.16) + vec3(0.14, 0.16, 0.26) * hebra;
					c = mix(c, vec3(0.68, 0.72, 0.88), espuma * 0.32);
					c *= mix(0.58, 1.0, orilla);
					rugosidad = 0.24;
					especular = 0.48;
				} else {
					// Agua cristalina de ríos y lagos: rizos horizontales fluidos y espuma nacarada en la orilla
					float r1 = sin(px.y * 0.32 - TIME * 1.35 + sin(px.x * 0.07 + TIME * 0.8) * 1.9);
					float r2 = cos(px.x * 0.10 - TIME * 1.1 + px.y * 0.18);
					float brillo = smoothstep(0.80, 0.99, r1 * 0.72 + r2 * 0.28);
					c = mix(c, vec3(0.06, 0.22, 0.30), 0.20) + vec3(0.16, 0.21, 0.23) * brillo;
					c = mix(c, vec3(0.88, 0.97, 1.0), espuma * 0.46);
					c *= mix(0.58, 1.0, orilla);
					rugosidad = 0.20;
					especular = 0.54;
				}
			}
		}
	} else if (hundido > 0.5) {
		discard;
	}
	ALBEDO = c;
	EMISSION = emision;
	ROUGHNESS = rugosidad;
	SPECULAR = especular;
}
"""
## Ventanita de pie (Rasgos / efectos con código): deshace el alfa premultiplicado del SubViewport para no oscurecer brillos
const SOMBREADOR_PIE := """
shader_type spatial;
render_mode unshaded, depth_draw_never, cull_disabled, blend_mix;
uniform sampler2D ventana : filter_nearest;
void vertex() {
	vec3 cam_z = normalize(vec3(INV_VIEW_MATRIX[2].x, 0.0, INV_VIEW_MATRIX[2].z));
	vec3 cam_x = normalize(cross(vec3(0.0, 1.0, 0.0), cam_z));
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(
		vec4(cam_x, 0.0),
		vec4(0.0, 1.0, 0.0, 0.0),
		vec4(cam_z, 0.0),
		MODEL_MATRIX[3]
	);
}
void fragment() {
	vec4 c = texture(ventana, UV);
	if (c.a <= 0.002) { discard; }
	ALBEDO = clamp(c.rgb / c.a, 0.0, 1.0);
	ALPHA = c.a;
}
"""
## El suelo lejano (todo el mapa): igual, pero con el suelo pintado y la máscara a la medida del mapa
const SOMBREADOR_LEJANO := """
shader_type spatial;
render_mode diffuse_lambert;
uniform sampler2D suelo : filter_nearest, source_color;
uniform sampler2D agua : filter_linear;
uniform sampler2D penas_mask : filter_linear;
uniform float hundido = 0.0;
uniform float hay_penas_mask = 0.0;
uniform float es_escoria = 0.0;
uniform float tipo_liquido = 0.0;
uniform vec4 tinte : source_color = vec4(1.0);
void fragment() {
	float es_agua = texture(agua, UV).r;
	if (hundido < 0.5 && es_agua > 0.5) { discard; }
	if (hundido > 0.5 && es_agua <= 0.04) { discard; }
	vec3 c = texture(suelo, UV).rgb * tinte.rgb;
	vec3 emision = vec3(0.0);
	float rugosidad = 0.94;
	float especular = 0.08;
	if (hundido < 0.5 && hay_penas_mask > 0.5) {
		float cerca_pena = texture(penas_mask, UV).r;
		c *= mix(1.0, 0.78, smoothstep(0.04, 0.52, cerca_pena));
	}
	if (hundido > 0.5) {
		if (es_agua < 0.51) {
			float h_muro = clamp((es_agua - 0.14) / 0.37, 0.0, 1.0);
			if (es_escoria > 0.5) {
				c = mix(c * 0.32, mix(vec3(0.16, 0.08, 0.06), vec3(0.48, 0.18, 0.05), h_muro * h_muro) * tinte.rgb, 0.78);
				emision = vec3(0.24, 0.06, 0.01) * pow(h_muro, 2.2);
			} else {
				c *= mix(0.42, 0.68, h_muro);
			}
		} else {
			float orilla = smoothstep(0.51, 0.76, es_agua);
			if (es_escoria > 0.5) {
				float lum_e = dot(c, vec3(0.299, 0.587, 0.114));
				float es_magma = smoothstep(0.32, 0.64, lum_e);
				c = c * mix(0.86, 1.12, es_magma) * mix(0.66, 1.0, orilla);
				emision = c * 0.30 * es_magma * orilla;
				rugosidad = 0.55;
			} else if (tipo_liquido > 2.5) {
				c = mix(c, vec3(0.26, 0.14, 0.28) * tinte.rgb, 0.20) * mix(0.62, 1.0, orilla);
				rugosidad = 0.24;
				especular = 0.45;
			} else if (tipo_liquido > 1.5) {
				c = mix(c, vec3(0.07, 0.08, 0.18) * tinte.rgb, 0.18) * mix(0.58, 1.0, orilla);
				rugosidad = 0.26;
				especular = 0.44;
			} else {
				c = mix(c, vec3(0.07, 0.20, 0.28) * tinte.rgb, 0.22) * mix(0.58, 1.0, orilla);
				rugosidad = 0.22;
				especular = 0.48;
			}
		}
	}
	ALBEDO = c;
	EMISSION = emision;
	ROUGHNESS = rugosidad;
	SPECULAR = especular;
}
"""
## Relieve pixel-art, oclusión vertical y bisel superior para las peñas, muros de roca y setos («0»)
const SOMBREADOR_PENAS := """
shader_type spatial;
render_mode diffuse_lambert;
uniform sampler2D suelo : filter_nearest, source_color;
uniform vec4 tinte : source_color = vec4(1.0);
uniform float alto_pena = 1.25;
varying float v_altura;
varying vec3 v_norm_local;
varying vec3 v_tan_vista;
varying vec3 v_bitan_vista;
void vertex() {
	v_altura = VERTEX.y;
	v_norm_local = NORMAL;
	vec3 eje_u = (abs(NORMAL.y) > 0.5) ? vec3(1.0, 0.0, 0.0) : normalize(cross(vec3(0.0, 1.0, 0.0), NORMAL));
	vec3 eje_v = (abs(NORMAL.y) > 0.5) ? vec3(0.0, 0.0, 1.0) : vec3(0.0, 1.0, 0.0);
	v_tan_vista = normalize((MODELVIEW_MATRIX * vec4(eje_u, 0.0)).xyz);
	v_bitan_vista = normalize((MODELVIEW_MATRIX * vec4(eje_v, 0.0)).xyz);
}
void fragment() {
	vec3 c = texture(suelo, UV).rgb;
	vec2 paso = 1.0 / vec2(textureSize(suelo, 0));
	float lx0 = dot(texture(suelo, UV - vec2(paso.x, 0.0)).rgb, vec3(0.333));
	float lx1 = dot(texture(suelo, UV + vec2(paso.x, 0.0)).rgb, vec3(0.333));
	float ly0 = dot(texture(suelo, UV - vec2(0.0, paso.y)).rgb, vec3(0.333));
	float ly1 = dot(texture(suelo, UV + vec2(0.0, paso.y)).rgb, vec3(0.333));
	float dx = clamp((lx0 - lx1) * 1.8, -0.65, 0.65);
	float dy = clamp((ly0 - ly1) * 1.8, -0.65, 0.65);
	NORMAL = normalize(NORMAL + (v_tan_vista * dx + v_bitan_vista * dy) * 0.34);
	float h_rel = clamp(v_altura / max(alto_pena, 0.25), 0.0, 1.0);
	float ao_muro = (abs(v_norm_local.y) < 0.5) ? mix(0.80, 1.04, pow(h_rel, 0.72)) : 1.03;
	float micro_rel = clamp(1.0 + (dx * 0.06 + dy * 0.08), 0.90, 1.10);
	ALBEDO = c * tinte.rgb * ao_muro * micro_rel;
	ROUGHNESS = 0.88;
	SPECULAR = 0.14;
}
"""
const SOMBREADOR_MOTA := """
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled;
void vertex() {
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(
		INV_VIEW_MATRIX[0],
		INV_VIEW_MATRIX[1],
		INV_VIEW_MATRIX[2],
		MODEL_MATRIX[3]
	);
	MODELVIEW_MATRIX = MODELVIEW_MATRIX * mat4(
		vec4(length(MODEL_MATRIX[0].xyz), 0.0, 0.0, 0.0),
		vec4(0.0, length(MODEL_MATRIX[1].xyz), 0.0, 0.0),
		vec4(0.0, 0.0, length(MODEL_MATRIX[2].xyz), 0.0),
		vec4(0.0, 0.0, 0.0, 1.0)
	);
}
void fragment() {
	float d = length(UV * 2.0 - 1.0);
	if (d > 1.0) { discard; }
	float nucleo = smoothstep(0.48, 0.0, d);
	float halo = pow(1.0 - d, 2.2);
	ALBEDO = mix(COLOR.rgb, vec3(1.0, 0.99, 0.94), nucleo * 0.65);
	ALPHA = COLOR.a * (halo * 0.65 + nucleo * 0.55);
}
"""
const SOMBREADOR_HAZ := """
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled;
void fragment() {
	float fx = pow(sin(clamp(UV.x, 0.0, 1.0) * 3.14159265), 1.8);
	float fy = pow(sin(clamp(UV.y, 0.0, 1.0) * 3.14159265), 1.35);
	float v = fx * fy;
	if (v <= 0.003) { discard; }
	ALBEDO = COLOR.rgb;
	ALPHA = COLOR.a * v;
}
"""
const HONDO_AGUA := 0.35             # metros que baja el agua
const LETRAS_AGUA := "~\\"
## Dibujos de pantalla (por su script): van a la capa de pantalla, con sus hijos
const DE_PANTALLA := ["ambiente.gd", "nevada.gd", "ventisca.gd", "luz_sol.gd"]
const EDIFICIOS := preload("res://scripts/mundo/hd2d/edificios_hd2d.gd")
const COLOSOS := preload("res://scripts/mundo/hd2d/colosos_hd2d.gd")

var escena: Node2D
var region: Node2D
var camara: Camera3D
var sol: DirectionalLight3D
var _gemelos := {}                 # id del dibujo 2D -> [nodo, gemelo 3D, ancla, z, edificio]
var _edificios: EDIFICIOS = EDIFICIOS.new()
var _colosos: COLOSOS = COLOSOS.new()
var _maisha: Node2D
var _foco := Vector3.ZERO
var _alto_pena := ALTO_PENA
var _mats_capa: Array[ShaderMaterial] = []
var _plano_agua: MeshInstance3D
var _mascara_agua: ImageTexture
var _mascara_penas: ImageTexture
var _es_escoria := false
var _tipo_liquido := 0.0
var _suelos_lejanos: Array[ShaderMaterial] = []
var _mat_penas: ShaderMaterial
var _entorno: Environment
var _fondo_base := Color.BLACK
var _mod_escena := Color.WHITE
var _moduladores: Array[CanvasModulate] = []
var _luces_2d: Array[PointLight2D] = []
var _luces_3d: Array[OmniLight3D] = []
var _luz_muros: OmniLight3D
var _canales := {}                 # id de cada dibujo -> [dibujo, su canal de antes] (para devolverlo al apagar)
var _capa_suelo: SubViewport
var _plano_capa: MeshInstance3D
var _capa_pantalla: SubViewport
var _ventanas: Array = []          # [SubViewport, MeshInstance3D] (se reparten entre los objetos de pie más cercanos)
var _de_pie := {}                  # id del objeto de pie (su cuerpo) -> el cuerpo
var _de_pie_nodos := {}            # id del objeto de pie (su cuerpo) -> Array[CanvasItem] que dibuja de pie
var _velo_pantalla: CanvasLayer
var _mascara_antes := 0xFFFFFFFF
var _motas_mm: MultiMesh
var _motas_datos: Array = []
var _motas_t := 0.0
var _haces_mm: MultiMesh = null
var _haces_datos: Array = []
var _haces_col := Color.WHITE
var _sol_ocaso: Node = null
var _rayos_mesh: ImmediateMesh = null
var _rayos_mi: MeshInstance3D = null
var _rayos_empezado := false
var _pasarelas_mesh: ImmediateMesh = null
var _pasarelas_mi: MeshInstance3D = null
var _pasarelas_nodos: Array[Node] = []
var _es_jioni_noche := false
var _estrellas_mm: MultiMesh = null
var _estrellas_datos: Array = []
var _luna_noche: Sprite3D = null


func _ready() -> void:
	region = escena.get_node_or_null("Region")
	_maisha = escena.get_tree().get_first_node_in_group("maisha") as Node2D
	_sol_ocaso = escena.get_node_or_null("Sol") if (region != null and String(region.get("mundo")) == "ocaso") else null
	_es_jioni_noche = region != null and String(region.get("mapa")) == "jioni" and Estado.tiene("ocaso_libre")
	_crear_ambiente()
	_crear_suelo()
	_crear_camara()
	_crear_capas()
	_crear_motas()
	_crear_haces()
	_crear_efectos_jardin()
	_crear_noche_jioni()
	for n in _todos(escena):
		_registrar(n)
	# la raíz de la escena, en los canales de las dos capas (si no, se llevaría por delante a todos sus hijos)
	_canales[escena.get_instance_id()] = [escena, escena.visibility_layer]
	escena.visibility_layer = escena.visibility_layer | CANAL_SUELO | CANAL_PANTALLA | CANAL_PIE_TODOS
	escena.get_tree().node_added.connect(_registrar)
	escena.get_tree().node_removed.connect(_quitar)


func _todos(nodo: Node) -> Array:
	var lista := [nodo]
	for h in nodo.get_children():
		lista.append_array(_todos(h))
	return lista


# --- El ambiente: sol, cielo, niebla -------------------------------------------------------------------------

func _crear_ambiente() -> void:
	var entorno := Environment.new()
	entorno.background_mode = Environment.BG_COLOR
	_fondo_base = Color(0.11, 0.14, 0.34) if _es_jioni_noche else (Color.BLACK if region == null else RenderingServer.get_default_clear_color())
	entorno.background_color = _fondo_base
	_entorno = entorno
	var mundo_n := String(region.get("mundo")) if region != null and region.get("mundo") else "raiz"
	var mapa_n := String(region.get("mapa")) if region != null else ""
	entorno.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	if _es_jioni_noche:
		entorno.ambient_light_color = Color(0.78, 0.86, 1.0)
		entorno.ambient_light_energy = 0.38
	elif mundo_n == "ocaso":
		entorno.ambient_light_color = Color(0.99, 0.92, 0.96)
		entorno.ambient_light_energy = 0.39
	elif mundo_n == "sigilia":
		entorno.ambient_light_color = Color(0.93, 0.96, 1.0)
		entorno.ambient_light_energy = 0.39
	elif mundo_n == "asterhaul":
		entorno.ambient_light_color = Color(1.0, 0.94, 0.89) if mapa_n in ["fundicion_escoria", "nucleo_estrella"] else Color(0.99, 0.96, 0.93)
		entorno.ambient_light_energy = 0.39
	else:
		entorno.ambient_light_color = Color(0.96, 0.99, 0.96)
		entorno.ambient_light_energy = 0.39
	entorno.tonemap_mode = Environment.TONE_MAPPER_LINEAR      # (los colores del pixel art, tal cual)
	entorno.fog_enabled = false        # (la niebla aclaraba los oscuros: la del juego ya la pinta la capa de pantalla)
	entorno.glow_enabled = false
	var mundo := WorldEnvironment.new()
	mundo.environment = entorno
	add_child(mundo)
	sol = DirectionalLight3D.new()
	sol.shadow_enabled = true
	sol.shadow_blur = 1.35
	sol.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	sol.directional_shadow_blend_splits = true
	var es_ocaso := mundo_n == "ocaso"
	if _es_jioni_noche:
		sol.light_energy = 0.23
		sol.light_color = Color(0.64, 0.76, 1.0)
		sol.rotation_degrees = Vector3(-44.0, 28.0, 0.0)
	elif es_ocaso:
		sol.light_energy = 0.28
		sol.light_color = Color(1.0, 0.86, 0.68)
		sol.rotation_degrees = _angulo_sol_ocaso()
	elif mundo_n == "sigilia":
		sol.light_energy = 0.28
		sol.light_color = Color(0.96, 0.98, 1.0)
		sol.rotation_degrees = Vector3(-50, -35, 0)
	elif mundo_n == "asterhaul":
		sol.light_energy = 0.28
		sol.light_color = Color(1.0, 0.90, 0.76) if mapa_n in ["fundicion_escoria", "nucleo_estrella"] else Color(1.0, 0.93, 0.82)
		sol.rotation_degrees = Vector3(-50, -35, 0)
	else:
		sol.light_energy = 0.28
		sol.light_color = Color(1.0, 0.96, 0.85)
		sol.rotation_degrees = Vector3(-50, -35, 0)          # (desde arriba a la izquierda y algo por detrás: sombras hacia delante y a la derecha, como las pintadas)
	sol.directional_shadow_max_distance = 52.0
	add_child(sol)
	# (en cuevas o de noche, un resplandor suave alrededor de Maisha solo sobre los muros para que la roca cercana se distinga)
	_luz_muros = OmniLight3D.new()
	_luz_muros.light_cull_mask = 2
	_luz_muros.omni_range = 7.5
	_luz_muros.omni_attenuation = 1.6
	_luz_muros.light_color = Color(1.0, 0.9, 0.72)
	_luz_muros.light_energy = 0.65
	_luz_muros.visible = false
	add_child(_luz_muros)
	# Pool de luces puntuales 3D reales (solo en capa 2: peñas, edificios 3D y reflejo de agua, sin sobreexponer _capa_suelo)
	for _i in 6:
		var ol := OmniLight3D.new()
		ol.light_cull_mask = 2
		ol.omni_attenuation = 1.45
		ol.shadow_enabled = false
		ol.visible = false
		add_child(ol)
		_luces_3d.append(ol)


# --- El suelo y las peñas -------------------------------------------------------------------------------------

func _textura_suelo() -> Texture2D:
	var mundo := String(region.get("mundo")) if region and region.get("mundo") else "raiz"
	var ruta := "res://arte/mundos/%s/suelos/%s_suelo.png" % [mundo, String(region.get("mapa"))]
	return load(ruta) if region and ResourceLoader.exists(ruta) else null


func _crear_suelo() -> void:
	if region == null:
		return
	var tex := _textura_suelo()
	var mapa_n := String(region.get("mapa"))
	var mundo_n := String(region.get("mundo")) if region.get("mundo") else "raiz"
	_es_escoria = mapa_n in ["fundicion_escoria", "nucleo_estrella"]
	if _es_escoria:
		_tipo_liquido = 1.0
	elif mundo_n == "ocaso":
		_tipo_liquido = 3.0
	elif mapa_n == "canal_tinta":
		_tipo_liquido = 2.0
	else:
		_tipo_liquido = 0.0
	_alto_pena = float(ALTO_MAPA.get(mapa_n, ALTO_PENA * (2.0 if mapa_n in PARED_DOBLE else 1.0)))
	var filas: PackedStringArray = region.get("_filas")
	var ancho: float = filas[0].length()
	var alto: float = filas.size()
	var sh_penas := Shader.new()
	sh_penas.code = SOMBREADOR_PENAS
	var mat := ShaderMaterial.new()
	mat.shader = sh_penas
	mat.set_shader_parameter("suelo", tex)
	mat.set_shader_parameter("alto_pena", _alto_pena)
	_mat_penas = mat
	var tiene_penas := not (mapa_n in SIN_PENAS)
	var img_penas := Image.create(int(ancho), int(alto), false, Image.FORMAT_L8)
	if tiene_penas:
		for py in filas.size():
			for px in filas[py].length():
				if _es_pena(filas, px, py):
					img_penas.set_pixel(px, py, Color.WHITE)
	_mascara_penas = ImageTexture.create_from_image(img_penas)
	# el suelo: una sola malla del tamaño del mapa con el suelo pintado (con el agujero del agua o escoria) y, debajo, lo hundido
	var plano := PlaneMesh.new()
	plano.size = Vector2(ancho, alto)
	var lejano := Shader.new()
	lejano.code = SOMBREADOR_LEJANO
	_suelos_lejanos.clear()
	for hundido in [0.0, 1.0]:
		var m := ShaderMaterial.new()
		m.shader = lejano
		m.set_shader_parameter("suelo", tex)
		m.set_shader_parameter("hundido", hundido)
		m.set_shader_parameter("es_escoria", 1.0 if _es_escoria else 0.0)
		m.set_shader_parameter("tipo_liquido", _tipo_liquido)
		m.set_shader_parameter("penas_mask", _mascara_penas)
		m.set_shader_parameter("hay_penas_mask", 1.0 if tiene_penas else 0.0)
		_suelos_lejanos.append(m)
		var suelo := MeshInstance3D.new()
		suelo.mesh = plano
		suelo.material_override = m
		suelo.position = Vector3(ancho / 2.0, -HONDO_AGUA if hundido > 0.5 else 0.0, alto / 2.0)
		add_child(suelo)
	# el agua / escoria fundida: una máscara (1 píxel por casilla) para hundirla
	var img := Image.create(int(ancho), int(alto), false, Image.FORMAT_L8)
	for y in filas.size():
		for x in filas[y].length():
			var c := filas[y][x]
			var hundir := (c == "≈" or (mapa_n == "fundicion_escoria" and c == "=" and y >= 32 and y <= 46 and x >= 36 and x <= 48)) if _es_escoria else (LETRAS_AGUA.contains(c) or (mapa_n == "jardin_faroles" and c == "="))
			if not hundir:
				continue
			img.set_pixel(x, y, Color.WHITE)
	_mascara_agua = ImageTexture.create_from_image(img)
	for m in _suelos_lejanos:
		m.set_shader_parameter("agua", _mascara_agua)
	# las peñas: bloques que se levantan, con el suelo pintado encima y los lados de roca oscura
	# (salvo en mapas como observatorio_aurora o aguja_caida donde «0» es el cielo o el vacío)
	if not String(region.get("mapa")) in SIN_PENAS:
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var lados := SurfaceTool.new()
		lados.begin(Mesh.PRIMITIVE_TRIANGLES)
		for y in filas.size():
			var x := 0
			var fila := filas[y]
			while x < fila.length():
				if not _es_pena(filas, x, y):
					x += 1
					continue
				var x0 := x
				while x < fila.length() and _es_pena(filas, x, y):
					x += 1
				_bloque(st, lados, x0, x, y, ancho, alto, filas)
		var techo := MeshInstance3D.new()
		techo.mesh = st.commit()
		techo.material_override = mat
		techo.layers = 2
		add_child(techo)
		# las paredes: la del sur, con la pared de roca que ya está pintada en el suelo; las demás, de roca oscura
		var paredes := MeshInstance3D.new()
		paredes.mesh = lados.commit()
		paredes.material_override = mat
		paredes.layers = 2
		add_child(paredes)


func _es_pena(filas: PackedStringArray, x: int, y: int) -> bool:
	if y < 0 or y >= filas.size() or x < 0 or x >= filas[y].length():
		return false
	if _es_escoria and x >= 59 and x <= 80 and y >= 34 and y <= 48:
		return false
	return filas[y][x] == "0"


## Un tramo de peña de x0 a x1 (casillas) en la fila y: techo con el suelo pintado y paredes donde no hay peña al lado
func _bloque(st: SurfaceTool, lados: SurfaceTool, x0: int, x1: int, y: int, ancho: float, alto: float, filas: PackedStringArray) -> void:
	# En el dibujo 2D (vista 3/4) la peña ya está pintada como se vería: su pared del sur ocupa una franja de
	# «h» casillas dentro de la peña, y lo de encima está corrido hacia el norte esa misma altura. Por eso, en 3D:
	# el techo (a «h» de alto) toma el dibujo de «h» casillas más al norte, y la pared del sur, la franja pintada.
	var h := _alto_pena
	var uv := func(px: float, pz: float) -> Vector2: return Vector2(px / ancho, clampf(pz, 0.0, alto) / alto)
	var z_top := float(y) - h
	var z_bot := float(y + 1) - h
	if z_bot <= 0.0:
		# Cerca del borde norte: refleja hacia dentro para conservar la escala 1:1 sin estirar la fila 0
		z_top = clampf(-z_top, 0.0, alto)
		z_bot = clampf(-z_bot, 0.0, alto)
	elif z_top < 0.0:
		z_top = 0.0
	_cuad(st, Vector3(x0, h, y), Vector3(x1, h, y), Vector3(x1, h, y + 1), Vector3(x0, h, y + 1),
		uv.call(x0, z_top), uv.call(x1, z_top), uv.call(x1, z_bot), uv.call(x0, z_bot))
	for x in range(x0, x1):
		if y + 1 >= filas.size() or not _es_pena(filas, x, y + 1):
			_cuad(lados, Vector3(x, h, y + 1), Vector3(x + 1, h, y + 1), Vector3(x + 1, 0, y + 1), Vector3(x, 0, y + 1),
				uv.call(x, y + 1 - h), uv.call(x + 1, y + 1 - h), uv.call(x + 1, y + 1), uv.call(x, y + 1))
		if y == 0 or not _es_pena(filas, x, y - 1):
			_cuad(lados, Vector3(x + 1, h, y), Vector3(x, h, y), Vector3(x, 0, y), Vector3(x + 1, 0, y),
				uv.call(x + 1, y - h), uv.call(x, y - h), uv.call(x, y), uv.call(x + 1, y))
	# los lados este y oeste: la pared pintada de la casilla de la esquina, estirada (se ven poco)
	if x0 > 0:
		_cuad(lados, Vector3(x0, h, y), Vector3(x0, h, y + 1), Vector3(x0, 0, y + 1), Vector3(x0, 0, y),
			uv.call(x0, y + 1 - h), uv.call(x0 + 1, y + 1 - h), uv.call(x0 + 1, y + 1), uv.call(x0, y + 1))
	if x1 < filas[y].length():
		_cuad(lados, Vector3(x1, h, y + 1), Vector3(x1, h, y), Vector3(x1, 0, y), Vector3(x1, 0, y + 1),
			uv.call(x1 - 1, y + 1 - h), uv.call(x1, y + 1 - h), uv.call(x1, y + 1), uv.call(x1 - 1, y + 1))


func _cuad(st: SurfaceTool, a: Vector3, b: Vector3, c: Vector3, d: Vector3, ua := Vector2.ZERO, ub := Vector2.ZERO, uc := Vector2.ZERO, ud := Vector2.ZERO) -> void:
	var n := (b - a).cross(c - a).normalized() * -1.0
	for p in [[a, ua], [b, ub], [c, uc], [a, ua], [c, uc], [d, ud]]:
		st.set_normal(n)
		st.set_uv(p[1])
		st.add_vertex(p[0])


# --- Las capas de lo que se dibuja con código -----------------------------------------------------------------

func _crear_capas() -> void:
	var vista := escena.get_viewport()
	# la capa de suelo: mira la escena 2D alrededor de Maisha y se tumba sobre el suelo
	_capa_suelo = SubViewport.new()
	_capa_suelo.size = Vector2i(LADO_CAPA, LADO_CAPA)
	_capa_suelo.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	_capa_suelo.world_2d = vista.world_2d
	_capa_suelo.canvas_cull_mask = CANAL_SUELO
	_capa_suelo.canvas_item_default_texture_filter = Viewport.DEFAULT_CANVAS_ITEM_TEXTURE_FILTER_NEAREST
	add_child(_capa_suelo)
	# (el suelo cercano ES esta capa: el suelo pintado, con el gris de Giza donde lo hay, y todo lo que se dibuja
	# encima; con luz, para que reciba las sombras de verdad)
	var sombreador := Shader.new()
	sombreador.code = SOMBREADOR_CAPA
	var plano := PlaneMesh.new()
	plano.size = Vector2(LADO_CAPA * PX, LADO_CAPA * PX)
	var hay_agua := _mascara_agua != null
	var agua_tex: Texture2D = _mascara_agua if hay_agua else ImageTexture.create_from_image(Image.create(1, 1, false, Image.FORMAT_L8))
	var tiene_penas_c := region != null and not (String(region.get("mapa")) in SIN_PENAS) and _mascara_penas != null
	var penas_tex: Texture2D = _mascara_penas if tiene_penas_c else ImageTexture.create_from_image(Image.create(1, 1, false, Image.FORMAT_L8))
	var capas_hundido: Array = [0.0, 1.0] if hay_agua else [0.0]
	for hundido: float in capas_hundido:
		var mat := ShaderMaterial.new()
		mat.shader = sombreador
		mat.set_shader_parameter("capa", _capa_suelo.get_texture())
		mat.set_shader_parameter("agua", agua_tex)
		mat.set_shader_parameter("penas_mask", penas_tex)
		mat.set_shader_parameter("casillas", Vector2(_mascara_agua.get_width(), _mascara_agua.get_height()) if hay_agua else Vector2.ONE)
		mat.set_shader_parameter("lado", float(LADO_CAPA))
		mat.set_shader_parameter("hundido", hundido)
		mat.set_shader_parameter("hay_agua", 1.0 if hay_agua else 0.0)
		mat.set_shader_parameter("hay_penas_mask", 1.0 if tiene_penas_c else 0.0)
		mat.set_shader_parameter("es_escoria", 1.0 if _es_escoria else 0.0)
		mat.set_shader_parameter("tipo_liquido", _tipo_liquido)
		_mats_capa.append(mat)
		var p := MeshInstance3D.new()
		p.mesh = plano
		p.material_override = mat
		p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(p)
		if hundido > 0.5:
			p.layers = 3
			_plano_agua = p
		else:
			_plano_capa = p
	# la capa de pantalla: lo mismo que verían los ojos en 2D, delante del 3D (y detrás de la interfaz)
	_capa_pantalla = SubViewport.new()
	_capa_pantalla.size = vista.get_visible_rect().size
	_capa_pantalla.transparent_bg = true
	_capa_pantalla.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	_capa_pantalla.world_2d = vista.world_2d
	_capa_pantalla.canvas_cull_mask = CANAL_PANTALLA
	_capa_pantalla.canvas_item_default_texture_filter = Viewport.DEFAULT_CANVAS_ITEM_TEXTURE_FILTER_NEAREST
	add_child(_capa_pantalla)
	_velo_pantalla = CanvasLayer.new()
	_velo_pantalla.layer = 5
	var cuadro := TextureRect.new()
	cuadro.texture = _capa_pantalla.get_texture()
	cuadro.set_anchors_preset(Control.PRESET_FULL_RECT)
	cuadro.mouse_filter = Control.MOUSE_FILTER_IGNORE
	cuadro.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_velo_pantalla.add_child(cuadro)
	add_child(_velo_pantalla)
	# las ventanitas de lo que va de pie (malla doblada: la mitad superior de pie y el borde inferior a ras del suelo)
	var sombreador_pie := Shader.new()
	sombreador_pie.code = SOMBREADOR_PIE
	var malla_pie := _malla_pie()
	for i in VENTANAS:
		var v := SubViewport.new()
		v.size = VENTANA
		v.transparent_bg = true
		v.world_2d = vista.world_2d
		v.canvas_cull_mask = PIE_BITS[i]
		v.render_target_update_mode = SubViewport.UPDATE_DISABLED
		v.canvas_item_default_texture_filter = Viewport.DEFAULT_CANVAS_ITEM_TEXTURE_FILTER_NEAREST
		add_child(v)
		var g := MeshInstance3D.new()
		g.mesh = malla_pie
		var mat_pie := ShaderMaterial.new()
		mat_pie.shader = sombreador_pie
		mat_pie.set_shader_parameter("ventana", v.get_texture())
		g.material_override = mat_pie
		g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		g.visible = false
		add_child(g)
		_ventanas.append([v, g])
	# la pantalla principal deja de pintar el mundo 2D (sigue vivo y viéndose en las capas); la interfaz, sí
	if vista.has_meta("_hd2d_mascara_antes"):
		_mascara_antes = int(vista.get_meta("_hd2d_mascara_antes"))
	else:
		_mascara_antes = vista.canvas_cull_mask
		vista.set_meta("_hd2d_mascara_antes", _mascara_antes)
	vista.canvas_cull_mask = _mascara_antes & ~CANALES_MUNDO


func _malla_pie() -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var x_l := -VENTANA_PIE.x * PX
	var x_r := (VENTANA.x - VENTANA_PIE.x) * PX
	var y_pie := 0.02
	var y_top := y_pie + VENTANA_PIE.y * PX
	var z_bot := (VENTANA.y - VENTANA_PIE.y) * PX
	var v_pie := VENTANA_PIE.y / float(VENTANA.y)
	_cuad(st, Vector3(x_l, y_top, 0.0), Vector3(x_r, y_top, 0.0), Vector3(x_r, y_pie, 0.0), Vector3(x_l, y_pie, 0.0),
		Vector2(0.0, 0.0), Vector2(1.0, 0.0), Vector2(1.0, v_pie), Vector2(0.0, v_pie))
	_cuad(st, Vector3(x_l, y_pie, 0.0), Vector3(x_r, y_pie, 0.0), Vector3(x_r, y_pie, z_bot), Vector3(x_l, y_pie, z_bot),
		Vector2(0.0, v_pie), Vector2(1.0, v_pie), Vector2(1.0, 1.0), Vector2(0.0, 1.0))
	return st.commit()


func _mover_capas() -> void:
	# la capa de suelo, centrada en el foco (a píxeles enteros, para que no tiemble)
	var centro := Vector2(roundf(_foco.x / PX), roundf(_foco.z / PX))
	_capa_suelo.canvas_transform = Transform2D(0.0, -(centro - Vector2(LADO_CAPA, LADO_CAPA) / 2.0))
	_plano_capa.position = Vector3(centro.x * PX, 0.005, centro.y * PX)
	if _plano_agua:
		_plano_agua.position = Vector3(centro.x * PX, -HONDO_AGUA + 0.005, centro.y * PX)
	for mat in _mats_capa:
		mat.set_shader_parameter("origen", centro - Vector2(LADO_CAPA, LADO_CAPA) / 2.0)
	_capa_pantalla.canvas_transform = escena.get_viewport().canvas_transform
	# las ventanitas: para los objetos de pie más cercanos a la cámara, cada una mirando SOLO a su objeto (bit propio)
	var cerca := []
	for id in _de_pie.keys():
		# (comprobarlo antes de guardarlo en una variable Node2D: guardar uno ya borrado da error y corta la función)
		if not is_instance_valid(_de_pie[id]):
			_de_pie.erase(id)
			_de_pie_nodos.erase(id)
			continue
		var c: Node2D = _de_pie[id]
		var d := _al_suelo(c.global_position).distance_to(_foco)
		if d < LEJOS * 0.7:
			cerca.append([d, c, id])
	cerca.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])
	var activos := {}
	for i in _ventanas.size():
		var v: SubViewport = _ventanas[i][0]
		var g: MeshInstance3D = _ventanas[i][1]
		if i >= cerca.size():
			g.visible = false
			v.render_target_update_mode = SubViewport.UPDATE_DISABLED
			continue
		v.render_target_update_mode = SubViewport.UPDATE_ALWAYS
		var c: Node2D = cerca[i][1]
		var cid: int = cerca[i][2]
		var bit_i: int = PIE_BITS[i]
		activos[cid] = bit_i
		v.canvas_cull_mask = bit_i
		var pie := c.global_position.round()
		v.canvas_transform = Transform2D(0.0, -(pie - VENTANA_PIE))
		g.position = _al_suelo(pie) + Vector3(0, 0, 0.11)        # (por delante de su dibujo o marco 3D)
		g.visible = true
	for cid in _de_pie_nodos.keys():
		var capa_obj: int = activos.get(cid, CANAL_NADA)
		var lista: Array = _de_pie_nodos[cid]
		for j in range(lista.size() - 1, -1, -1):
			if not is_instance_valid(lista[j]):
				lista.remove_at(j)
				continue
			var ci: CanvasItem = lista[j]
			if ci.visibility_layer != capa_obj:
				ci.visibility_layer = capa_obj
		if lista.is_empty():
			_de_pie_nodos.erase(cid)


func _exit_tree() -> void:
	# todo como estaba: solo restauramos la máscara si no queda otro espejo activo (evita carrera al pulsar H rápido)
	var otro_activo := false
	for h in get_tree().root.get_children():
		if h != self and not h.is_queued_for_deletion() and h.get_script() == get_script():
			otro_activo = true
			break
	if not otro_activo:
		var v := escena.get_viewport() if is_instance_valid(escena) and escena.is_inside_tree() else get_viewport()
		if v:
			v.canvas_cull_mask = _mascara_antes
			v.remove_meta("_hd2d_mascara_antes")
	for par in _canales.values():
		if is_instance_valid(par[0]):
			(par[0] as CanvasItem).visibility_layer = par[1]
	_suelos_lejanos.clear()
	_mats_capa.clear()
	_luces_3d.clear()
	_mat_penas = null
	_mascara_agua = null
	_mascara_penas = null
	_motas_mm = null
	_haces_mm = null
	_estrellas_mm = null
	_edificios.limpiar()
	_colosos.limpiar()


# --- La cámara ------------------------------------------------------------------------------------------------

func _objetivo_camara() -> Vector2:
	if region == null and is_instance_valid(escena):
		var cam := escena.get_viewport().get_camera_2d()
		if cam and (not is_instance_valid(_maisha) or not _maisha.is_ancestor_of(cam)):
			return cam.get_screen_center_position() + Impacto.encuadre
	if is_instance_valid(_maisha):
		return _maisha.global_position + Impacto.encuadre
	return Vector2.ZERO


func _crear_camara() -> void:
	camara = Camera3D.new()
	camara.fov = CAMARA_FOV
	camara.rotation_degrees = Vector3(CAMARA_INCLINACION, 0, 0)
	add_child(camara)
	camara.current = true
	_foco = _al_suelo(_objetivo_camara())
	_colocar_camara(1.0)


func _colocar_camara(suave: float) -> void:
	var objetivo := _objetivo_camara()
	if objetivo != Vector2.ZERO or is_instance_valid(_maisha):
		_foco = _foco.lerp(_al_suelo(objetivo), suave)
	# sin salirse del mapa (como la cámara 2D): cubre la proyección completa (-33° norte ~ 14.5m, -63° sur ~ 9m)
	if region:
		var tam: Vector2 = region.get("tam") * PX
		var mx := 15.0
		_foco.x = tam.x / 2.0 if mx * 2.0 >= tam.x else clampf(_foco.x, mx, tam.x - mx)
		var z_min := 14.5
		var z_max := tam.y - 9.0
		_foco.z = tam.y / 2.0 if z_min >= z_max else clampf(_foco.z, z_min, z_max)
	var atras := camara.global_transform.basis.z * CAMARA_DISTANCIA
	var sac := Impacto.sacudida * PX
	camara.global_position = _foco + Vector3(sac.x, 0.0, sac.y) + atras


func _al_suelo(p: Vector2) -> Vector3:
	return Vector3(p.x * PX, 0.0, p.y * PX)


# --- Los gemelos de los dibujos -------------------------------------------------------------------------------

func _registrar(n: Node) -> void:
	if n is CanvasModulate:
		var cm := n as CanvasModulate
		if escena.is_ancestor_of(cm) and not _moduladores.has(cm):
			_moduladores.append(cm)
	elif n is PointLight2D:
		var luz := n as PointLight2D
		if escena.is_ancestor_of(luz) and not _luces_2d.has(luz):
			_luces_2d.append(luz)
	if not (n is CanvasItem) or not escena.is_ancestor_of(n) or _en_interfaz(n):
		return
	var ci := n as CanvasItem
	if not _canales.has(ci.get_instance_id()):
		_canales[ci.get_instance_id()] = [ci, ci.visibility_layer]
	# ¿a qué capa va?
	if n.get_script() and String(n.get_script().resource_path).ends_with("sombra.gd"):
		ci.visibility_layer = CANAL_NADA
		return
	if n.get_script() and String(n.get_script().resource_path).ends_with("luz_jardin.gd"):
		ci.visibility_layer = CANAL_NADA
		return
	if n.get_script() and String(n.get_script().resource_path).ends_with("pasarela_espejo.gd"):
		ci.visibility_layer = CANAL_NADA
		if not _pasarelas_nodos.has(n):
			_pasarelas_nodos.append(n)
		return
	if n.get_parent() and n.get_parent().get_script() and (String(n.get_parent().get_script().resource_path).ends_with("espejo_alto.gd") or String(n.get_parent().get_script().resource_path).ends_with("saa_mchanga.gd") or String(n.get_parent().get_script().resource_path).ends_with("jua_giza.gd")) and _dibuja(n):
		ci.visibility_layer = CANAL_NADA
		return
	if _de_pantalla(n):
		ci.visibility_layer = CANAL_PANTALLA
		return
	var plat := (n is Sprite2D or n is AnimatedSprite2D) and _es_plataforma(n)
	var ruta_tex := String((n as Sprite2D).texture.resource_path) if (n is Sprite2D and (n as Sprite2D).texture != null) else ""
	var plano_suelo := ruta_tex.ends_with("/placa.png") or ruta_tex.ends_with("/pozo.png")
	if not plat and (plano_suelo or not (n is Sprite2D or n is AnimatedSprite2D) or _z(n) <= SUELO_BAJO):
		var dueno := _dueno_de_pie(n)
		if _contenedor(n):
			# un contenedor (no pinta nada): en todos los canales, para que sus hijos se vean en su capa
			ci.visibility_layer = CANAL_SUELO | CANAL_PIE_TODOS
		elif dueno and _dibuja(n):
			# lo que pinta (con código) de pie: espera su bit exclusivo en _mover_capas()
			ci.visibility_layer = CANAL_NADA
			var cuerpo := _ancla(dueno as Node2D)
			var cid := cuerpo.get_instance_id()
			_de_pie[cid] = cuerpo
			if not _de_pie_nodos.has(cid):
				_de_pie_nodos[cid] = []
			var lista: Array = _de_pie_nodos[cid]
			if not lista.has(ci):
				lista.append(ci)
		else:
			ci.visibility_layer = CANAL_SUELO
		return
	ci.visibility_layer = CANAL_GEMELO
	if _gemelos.has(n.get_instance_id()):
		return
	var edif := "__plataforma__" if plat else _edificios.nombre_catalogo(n as Node2D)
	if edif == "" and COLOSOS.es_coloso(n):
		edif = "__coloso__"
	var g: GeometryInstance3D
	if plat:
		g = _crear_plataforma_gemelo()
	elif edif == "__coloso__":
		g = _colosos.crear_gemelo()
	elif edif != "":
		g = _edificios.crear_gemelo()
	else:
		g = _crear_sprite_gemelo()
	add_child(g)
	# (lo que no cambia: el cuerpo en el que se apoya y su orden de dibujo; se calcula una vez)
	_gemelos[n.get_instance_id()] = [n, g, null, _z(n), edif]


func _es_plataforma(n: Node) -> bool:
	var p := n.get_parent()
	if p == null or p.get_script() == null:
		return false
	var s: Script = p.get_script()
	while s:
		var ruta := String(s.resource_path)
		for nombre in PLATAFORMAS:
			if ruta.ends_with("/" + nombre):
				return true
		s = s.get_base_script()
	return false


func _crear_plataforma_gemelo() -> MeshInstance3D:
	var g := MeshInstance3D.new()
	var plano := PlaneMesh.new()
	plano.size = Vector2.ONE
	g.mesh = plano
	var mat := StandardMaterial3D.new()
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
	mat.alpha_scissor_threshold = 0.5
	mat.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	mat.roughness = 1.0
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	g.material_override = mat
	g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	return g


func _crear_sprite_gemelo() -> Sprite3D:
	var g := Sprite3D.new()
	g.pixel_size = PX
	g.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	g.alpha_cut = SpriteBase3D.ALPHA_CUT_DISCARD
	g.shaded = false                 # (sus colores de pixel art; de noche se oscurecen con «_tinte»)
	g.double_sided = true
	g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	g.billboard = BaseMaterial3D.BILLBOARD_FIXED_Y
	return g


## ¿Cuelga de una CanvasLayer (la interfaz: el HUD, los diálogos, la mochila...)? Eso no se toca.
func _en_interfaz(n: Node) -> bool:
	var c: Node = n
	while c and c != escena:
		if c is CanvasLayer:
			return true
		c = c.get_parent()
	return false


## ¿No pinta nada él mismo? (un Node2D, un cuerpo, una forma de choque, una luz... sin _draw)
func _contenedor(n: Node) -> bool:
	if _dibuja(n):
		return false
	return n.get_class() == "Node2D" or n is CollisionObject2D or n is CollisionShape2D or n is CollisionPolygon2D \
		or n is Light2D or n is LightOccluder2D or n is Marker2D or n is RemoteTransform2D or n is CanvasModulate


## ¿Dibuja algo con código? (_draw en su script, o alguien conectado a su señal «draw»)
func _dibuja(n: Node) -> bool:
	return (n.get_script() != null and n.has_method("_draw")) or not n.get_signal_connection_list("draw").is_empty()


## El objeto de pie al que pertenece este dibujo (él mismo o su padre, si es de los DE_PIE), o null
func _dueno_de_pie(n: Node) -> Node:
	var candidatos: Array[Node] = [n]
	# Un hijo «top_level» (rastros o capas en el suelo) vive en el mundo, no sobre el cuerpo del padre
	if not (n is Node2D and (n as Node2D).top_level):
		candidatos.append(n.get_parent())
	for c in candidatos:
		if c and c != escena and c.get_script():
			var s: Script = c.get_script()
			while s:
				var ruta := String(s.resource_path)
				for nombre in DE_PIE:
					if ruta.ends_with("/" + nombre):
						return c
				s = s.get_base_script()
	return null


## ¿Es un dibujo de pantalla (o cuelga de uno)?
func _de_pantalla(n: Node) -> bool:
	var c: Node = n
	while c and c != escena:
		if c.get_script():
			var ruta := String(c.get_script().resource_path)
			for nombre in DE_PANTALLA:
				if ruta.ends_with(nombre):
					return true
		c = c.get_parent()
	return false


func _quitar(n: Node) -> void:
	if n is CanvasModulate:
		_moduladores.erase(n)
	elif n is PointLight2D:
		_luces_2d.erase(n)
	var id := n.get_instance_id()
	_canales.erase(id)
	_de_pie.erase(id)
	_de_pie_nodos.erase(id)
	if _gemelos.has(id):
		(_gemelos[id][1] as Node).queue_free()
		_gemelos.erase(id)


## El z_index de verdad de un dibujo (sumando el de sus padres, si es relativo)
func _z(n: CanvasItem) -> int:
	var z := 0
	var c: Node = n
	while c and c is CanvasItem and c != escena:
		z += (c as CanvasItem).z_index
		if not (c as CanvasItem).z_as_relative:
			break
		c = c.get_parent()
	return z


## El punto del suelo en el que se apoya un dibujo: el de su «cuerpo» (el hijo directo de Entidades, que se
## ordena por altura), o el suyo propio
func _ancla(n: Node2D) -> Node2D:
	var c: Node = n
	while c and c.get_parent() and c.get_parent() != escena:
		var p := c.get_parent()
		if p is CanvasItem and (p as CanvasItem).y_sort_enabled:
			return c as Node2D
		c = p
	return n


## ¿Se ve? (su visibilidad hasta la escena, sin contar la escena, que está oculta)
func _visible(n: CanvasItem) -> bool:
	var c: Node = n
	while c and c != escena:
		if c is CanvasItem and not (c as CanvasItem).visible:
			return false
		c = c.get_parent()
	return true


func _process(_delta: float) -> void:
	for id in _gemelos.keys():
		var par: Array = _gemelos[id]
		var n: Node2D = par[0]
		var g: GeometryInstance3D = par[1]
		if not is_instance_valid(n):
			g.queue_free()
			_gemelos.erase(id)
			continue
		# (solo los que están cerca de la cámara: los demás, ocultos y sin copiar; así no pesa en los mapas grandes)
		var p := n.global_position * PX
		if absf(p.x - _foco.x) > LEJOS or absf(p.y - _foco.z) > LEJOS:
			g.visible = false
			continue
		if par[2] == null or not is_instance_valid(par[2]):
			par[2] = _ancla(n)
		var edif := String(par[4])
		if edif == "__plataforma__":
			_copiar_plataforma(n, g as MeshInstance3D)
		elif edif == "__coloso__":
			_colosos.copiar(n, g as MeshInstance3D, par[2], par[3], _visible(n), _al_suelo(par[2].global_position), _tinte_sprite(n), _alfa_efectiva(n))
		elif edif != "":
			_edificios.copiar(n, g as MeshInstance3D, par[2], par[3], _visible(n), _al_suelo(par[2].global_position), _tinte_sprite(n))
		else:
			_copiar(n, g as Sprite3D, par[2], par[3])
	_colocar_camara(0.12)
	_mover_capas()
	_actualizar_motas(_delta)
	_actualizar_haces()
	_actualizar_luces_3d()
	_actualizar_efectos_jardin()
	_actualizar_noche_jioni()
	if sol and is_instance_valid(_sol_ocaso):
		sol.rotation_degrees = sol.rotation_degrees.lerp(_angulo_sol_ocaso(), clampf(_delta * 5.0, 0.0, 1.0))
	# La capa 2D del suelo y las ventanitas ya reciben LuzDelDia / Penumbra; aquí igualamos el suelo lejano, las peñas y los gemelos
	var mod := Color.WHITE
	for i in range(_moduladores.size() - 1, -1, -1):
		var cm: CanvasModulate = _moduladores[i]
		if not is_instance_valid(cm):
			_moduladores.remove_at(i)
			continue
		if cm.is_visible_in_tree():
			mod *= cm.color
	_mod_escena = mod
	if _entorno:
		_entorno.background_color = _fondo_base * mod
	for m in _suelos_lejanos:
		m.set_shader_parameter("tinte", mod)
	if _mat_penas:
		_mat_penas.set_shader_parameter("tinte", mod)
	if _luz_muros:
		var oscuro := clampf((0.8 - mod.get_luminance()) * 1.4, 0.0, 1.0)
		_luz_muros.visible = oscuro > 0.05 and is_instance_valid(_maisha)
		if _luz_muros.visible:
			_luz_muros.light_energy = 0.75 * oscuro
			_luz_muros.global_position = _al_suelo(_maisha.global_position) + Vector3(0.0, 1.4, 0.2)


func _tinte_sprite(n: Node2D) -> Color:
	if n.material is CanvasItemMaterial and (n.material as CanvasItemMaterial).light_mode == CanvasItemMaterial.LIGHT_MODE_UNSHADED:
		return Color.WHITE
	if _mod_escena.r >= 0.99 and _mod_escena.g >= 0.99 and _mod_escena.b >= 0.99:
		return Color.WHITE
	var luz := _mod_escena
	for i in range(_luces_2d.size() - 1, -1, -1):
		var l: PointLight2D = _luces_2d[i]
		if not is_instance_valid(l):
			_luces_2d.remove_at(i)
			continue
		if not l.enabled or not l.is_visible_in_tree() or l.texture == null:
			continue
		var radio := l.texture.get_width() * 0.5 * l.texture_scale
		if radio <= 1.0:
			continue
		var d := n.global_position.distance_to(l.global_position)
		if d >= radio:
			continue
		var f := clampf(1.0 - d / radio, 0.0, 1.0)
		f = f * f * (3.0 - 2.0 * f) * l.energy
		luz += l.color * f
	return Color(minf(luz.r, 1.0), minf(luz.g, 1.0), minf(luz.b, 1.0), 1.0)


func _alfa_efectiva(n: Node2D) -> float:
	var a := n.self_modulate.a
	var c: Node = n
	while c and c != escena:
		if c is CanvasItem:
			a *= (c as CanvasItem).modulate.a
		c = c.get_parent()
	return a


func _copiar_plataforma(n: Node2D, g: MeshInstance3D) -> void:
	g.visible = _visible(n)
	if not g.visible:
		return
	var tex: Texture2D = null
	var region_rect := Rect2()
	var usar_region := false
	var cols := 1
	var filas_f := 1
	var offset_sprite := Vector2.ZERO
	var centrado := true
	if n is AnimatedSprite2D:
		var a := n as AnimatedSprite2D
		offset_sprite = a.offset
		centrado = a.centered
		if a.sprite_frames:
			tex = a.sprite_frames.get_frame_texture(a.animation, a.frame)
	else:
		var s := n as Sprite2D
		tex = s.texture
		offset_sprite = s.offset
		centrado = s.centered
		usar_region = s.region_enabled
		region_rect = s.region_rect
		cols = maxi(s.hframes, 1)
		filas_f = maxi(s.vframes, 1)
	if tex is CanvasTexture:
		tex = (tex as CanvasTexture).diffuse_texture
	if tex == null:
		g.visible = false
		return
	var mat := g.material_override as StandardMaterial3D
	if mat.albedo_texture != tex:
		mat.albedo_texture = tex
	var mod := n.modulate * n.self_modulate * _tinte_sprite(n)
	var alfa := _alfa_efectiva(n)
	mat.albedo_color = Color(mod.r, mod.g, mod.b, alfa)
	var tam := region_rect.size if usar_region else Vector2(tex.get_width() / float(cols), tex.get_height() / float(filas_f))
	var escala := n.global_scale.abs()
	var plano := g.mesh as PlaneMesh
	var mundo_tam := Vector2(tam.x * escala.x * PX, tam.y * escala.y * PX)
	if not plano.size.is_equal_approx(mundo_tam):
		plano.size = mundo_tam
	var desplazamiento: Vector2 = (offset_sprite - (tam * 0.5 if centrado else Vector2.ZERO)) * escala
	var centro: Vector2 = n.global_position + desplazamiento + Vector2(tam.x * escala.x, tam.y * escala.y) * 0.5
	g.position = Vector3(centro.x * PX, 0.015, centro.y * PX)
	g.rotation = Vector3(0.0, -n.global_rotation, 0.0)


func _copiar(n: Node2D, g: Sprite3D, ancla: Node2D, z: int) -> void:
	g.visible = _visible(n)
	if not g.visible:
		return
	var tex: Texture2D = null
	if n is AnimatedSprite2D:
		var a := n as AnimatedSprite2D
		if a.sprite_frames:
			tex = a.sprite_frames.get_frame_texture(a.animation, a.frame)
		g.hframes = 1
		g.vframes = 1
		g.frame = 0
		g.region_enabled = false
	else:
		var s := n as Sprite2D
		tex = s.texture
		g.hframes = s.hframes
		g.vframes = s.vframes
		g.frame = mini(s.frame, s.hframes * s.vframes - 1)
		g.region_enabled = s.region_enabled
		g.region_rect = s.region_rect
	if tex is CanvasTexture:
		tex = (tex as CanvasTexture).diffuse_texture          # (en 3D, sin el relieve 2D)
	g.texture = tex
	g.flip_h = n.flip_h
	g.flip_v = n.flip_v
	g.centered = n.centered
	var rgb := n.modulate * n.self_modulate * _tinte_sprite(n)
	var alfa := _alfa_efectiva(n)
	g.modulate = Color(rgb.r, rgb.g, rgb.b, alfa)
	g.transparent = true
	g.alpha_cut = SpriteBase3D.ALPHA_CUT_DISABLED if alfa < 0.99 else SpriteBase3D.ALPHA_CUT_DISCARD
	var escala := n.global_scale
	g.scale = Vector3(escala.x, escala.y, 1.0)
	var rot := n.global_rotation
	if absf(rot) > 0.001:
		g.billboard = BaseMaterial3D.BILLBOARD_DISABLED
		g.rotation = Vector3(0.0, 0.0, -rot)
	else:
		g.billboard = BaseMaterial3D.BILLBOARD_FIXED_Y
		g.rotation = Vector3.ZERO
	# de pie: apoyado en el suelo de su cuerpo; lo que en 2D está más arriba que el cuerpo, en 3D está más alto
	var sube: Vector2 = n.global_position - ancla.global_position
	# (en 2D la «y» crece hacia abajo y en 3D hacia arriba: sin centrar, el dibujo va de offset.y a offset.y + alto en 2D,
	# así que en 3D su borde de abajo está en -(offset.y + alto); centrado, se queda donde está, solo cambia el signo)
	var alto := 0.0
	if not g.centered and tex:
		alto = (g.region_rect.size.y if g.region_enabled else tex.get_height() / float(maxi(g.vframes, 1)))
	g.offset = Vector2(n.offset.x, -(n.offset.y + alto))
	# si gira hacia abajo (p. ej. un tentáculo hacia el sur), lo alzamos lo justo para que no se hunda bajo el suelo
	var alza := (1.0 - cos(rot)) * maxf(0.0, -(n.offset.y + (alto * 0.5 if not g.centered else 0.0)))
	# (las capas de un mismo cuerpo, un pelín hacia la cámara según su orden de dibujo, para que no parpadeen)
	var orden := z * 0.008 + _orden_en_ancla(n, ancla)
	g.position = _al_suelo(ancla.global_position) + Vector3(sube.x * PX, (-sube.y + alza) * PX, orden)


## Orden de dibujo de `n` respecto a `ancla`: respeta grupos hermanos como RopaDetras < Sprite < Ropa.
static func _orden_en_ancla(n: Node, ancla: Node) -> float:
	if n == ancla:
		return 0.0
	var pasos: Array[int] = []
	var cur := n
	while cur != null and cur != ancla:
		pasos.append(cur.get_index())
		cur = cur.get_parent()
	if cur != ancla:
		return float(n.get_index()) * 0.0015
	var peso := 0.0015
	var total := 0.0
	for i in range(pasos.size() - 1, -1, -1):
		var paso := pasos[i] + (0 if i == pasos.size() - 1 else 1)
		total += float(paso) * peso
		peso *= 0.12
	return total


func _angulo_sol_ocaso() -> Vector3:
	var val: Variant = _sol_ocaso.get("hora") if is_instance_valid(_sol_ocaso) else null
	var h := int(val) if val != null else 0
	match h % 3:
		0:
			return Vector3(-36.0, -78.0, 0.0)   # sol al oeste -> sombras hacia el este
		1:
			return Vector3(-36.0, 0.0, 0.0)     # sol al sur -> sombras hacia el norte
		_:
			return Vector3(-36.0, 78.0, 0.0)    # sol al este -> sombras hacia el oeste


## Partículas atmosféricas suaves por bioma en HD-2D (esporas, nieve fina, chispas de fragua o motas crepusculares)
func _crear_motas() -> void:
	if region == null:
		return
	var mapa := String(region.get("mapa"))
	var mundo := String(region.get("mundo")) if region.get("mundo") else "raiz"
	var col_a := Color("f6e694")
	var col_b := Color("a8e674")
	var vel_y := 0.24
	if mapa in ["paso_escarcha", "sendero_olvidado", "ruinas_primer_arbol"]:
		col_a = Color("f2f7ff")
		col_b = Color("acd0f4")
		vel_y = -0.38
	elif mapa == "observatorio_aurora":
		col_a = Color("94eeff")
		col_b = Color("ffe894")
		vel_y = 0.22
	elif mundo == "sigilia":
		col_a = Color("f2dc9c")
		col_b = Color("bca8ec")
		vel_y = 0.18
	elif _es_escoria:
		col_a = Color("ffda78")
		col_b = Color("ff7434")
		vel_y = 0.88
	elif mundo == "asterhaul":
		col_a = Color("ffcf78")
		col_b = Color("df8852")
		vel_y = 0.30
	elif _es_jioni_noche:
		col_a = Color("ffe48a")
		col_b = Color("a6d6ff")
		vel_y = 0.20
	elif mundo == "ocaso":
		col_a = Color("ffc672")
		col_b = Color("ee7e94")
		vel_y = 0.17
	var sh := Shader.new()
	sh.code = SOMBREADOR_MOTA
	var mat := ShaderMaterial.new()
	mat.shader = sh
	var quad := QuadMesh.new()
	quad.size = Vector2(0.18, 0.18)
	quad.material = mat
	_motas_mm = MultiMesh.new()
	_motas_mm.transform_format = MultiMesh.TRANSFORM_3D
	_motas_mm.use_colors = true
	_motas_mm.mesh = quad
	var total := 52
	_motas_mm.instance_count = total
	var inst := MultiMeshInstance3D.new()
	inst.multimesh = _motas_mm
	inst.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	inst.extra_cull_margin = 40.0
	add_child(inst)
	var rng := RandomNumberGenerator.new()
	rng.seed = 20261114
	for i in total:
		var c := col_a.lerp(col_b, rng.randf())
		var esc := rng.randf_range(0.55, 1.35)
		_motas_datos.append({
			"off": Vector3(rng.randf_range(-13.5, 13.5), rng.randf_range(0.25, 3.8), rng.randf_range(-10.5, 10.5)),
			"vy": vel_y * rng.randf_range(0.6, 1.45),
			"vx": rng.randf_range(-0.35, 0.35),
			"fase": rng.randf() * TAU,
			"esc": esc,
			"col": c,
		})
	_actualizar_motas(0.0)


func _actualizar_motas(delta: float) -> void:
	if _motas_mm == null or _motas_datos.is_empty():
		return
	_motas_t += delta
	for i in _motas_datos.size():
		var d: Dictionary = _motas_datos[i]
		var off: Vector3 = d["off"]
		var fase: float = float(d["fase"])
		var esc: float = float(d["esc"])
		var y := fposmod(off.y + _motas_t * float(d["vy"]), 3.6) + 0.22
		var x := wrapf(off.x + _motas_t * float(d["vx"]) + sin(_motas_t * 0.9 + fase) * 0.45, -13.5, 13.5)
		var z := wrapf(off.z + cos(_motas_t * 0.7 + fase) * 0.35, -10.5, 10.5)
		var pulso := 0.32 + 0.56 * (0.5 + 0.5 * sin(_motas_t * 2.1 + fase))
		var alt_a := clampf(minf(y - 0.22, 3.82 - y) * 1.35, 0.0, 1.0)
		var col: Color = d["col"]
		_motas_mm.set_instance_transform(i, Transform3D(Basis().scaled(Vector3.ONE * esc), _foco + Vector3(x, y, z)))
		_motas_mm.set_instance_color(i, Color(col.r, col.g, col.b, pulso * alt_a))


## Haces volumétricos 3D suaves de sol, aurora, fragua o atardecer según el bioma
func _crear_haces() -> void:
	if region == null or _es_jioni_noche:
		return
	var mapa := String(region.get("mapa"))
	var mundo := String(region.get("mundo")) if region.get("mundo") else "raiz"
	if mapa in ["cueva_setas", "gruta_raices", "cueva_eco", "seccion_prohibida"]:
		return
	var alfa_base := 0.13
	if mapa in ["paso_escarcha", "sendero_olvidado", "ruinas_primer_arbol"]:
		_haces_col = Color(0.80, 0.92, 1.0, 0.11)
	elif mapa == "observatorio_aurora":
		_haces_col = Color(0.56, 0.95, 0.98, 0.14)
	elif mundo == "sigilia":
		_haces_col = Color(0.86, 0.88, 1.0, 0.10)
	elif _es_escoria:
		_haces_col = Color(1.0, 0.62, 0.22, 0.12)
	elif mundo == "asterhaul":
		_haces_col = Color(1.0, 0.80, 0.44, 0.11)
	elif mundo == "ocaso":
		_haces_col = Color(1.0, 0.78, 0.44, 0.15)
	else:
		_haces_col = Color(1.0, 0.95, 0.66, alfa_base)
	var sh := Shader.new()
	sh.code = SOMBREADOR_HAZ
	var mat := ShaderMaterial.new()
	mat.shader = sh
	var quad := QuadMesh.new()
	quad.size = Vector2(2.35, 11.5)
	quad.material = mat
	_haces_mm = MultiMesh.new()
	_haces_mm.transform_format = MultiMesh.TRANSFORM_3D
	_haces_mm.use_colors = true
	_haces_mm.mesh = quad
	var n_haces := 11
	_haces_mm.instance_count = n_haces
	var inst := MultiMeshInstance3D.new()
	inst.multimesh = _haces_mm
	inst.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	inst.extra_cull_margin = 50.0
	add_child(inst)
	var rng := RandomNumberGenerator.new()
	rng.seed = 20261125
	for i in n_haces:
		_haces_datos.append({
			"off": Vector3(rng.randf_range(-13.0, 13.0), rng.randf_range(2.2, 3.4), rng.randf_range(-8.5, 7.5)),
			"ancho": rng.randf_range(0.85, 1.55),
			"fase": rng.randf() * TAU,
			"vel": rng.randf_range(0.35, 0.75),
		})
	_actualizar_haces()


func _actualizar_haces() -> void:
	if _haces_mm == null or _haces_datos.is_empty():
		return
	var inclinacion_z := deg_to_rad(-28.0)
	if is_instance_valid(_sol_ocaso):
		var h_sol := int(_sol_ocaso.get("hora")) if _sol_ocaso.get("hora") != null else 0
		match h_sol % 3:
			0: inclinacion_z = deg_to_rad(-34.0)
			1: inclinacion_z = deg_to_rad(-6.0)
			_: inclinacion_z = deg_to_rad(34.0)
	elif _es_escoria:
		inclinacion_z = deg_to_rad(-10.0)
	var base_rot := Basis().rotated(Vector3(1, 0, 0), deg_to_rad(-18.0)).rotated(Vector3(0, 0, 1), inclinacion_z)
	var lum_mod := clampf(_mod_escena.get_luminance(), 0.25, 1.0)
	for i in _haces_datos.size():
		var d: Dictionary = _haces_datos[i]
		var off: Vector3 = d["off"]
		var fase: float = float(d["fase"])
		var ancho_s: float = float(d["ancho"])
		var x := wrapf(off.x + sin(_motas_t * 0.18 + fase) * 1.4, -14.5, 14.5)
		var z := wrapf(off.z + cos(_motas_t * 0.14 + fase) * 0.9, -10.0, 9.0)
		var respiro := 0.45 + 0.55 * (0.5 + 0.5 * sin(_motas_t * float(d["vel"]) + fase))
		var b := base_rot.scaled(Vector3(ancho_s, 1.0, 1.0))
		_haces_mm.set_instance_transform(i, Transform3D(b, _foco + Vector3(x, off.y, z)))
		_haces_mm.set_instance_color(i, Color(_haces_col.r, _haces_col.g, _haces_col.b, _haces_col.a * respiro * lum_mod))


## Sincroniza hasta 6 OmniLight3D con las luces puntuales 2D o fuentes cálidas cercanas para iluminar muros, edificios 3D y agua
func _actualizar_luces_3d() -> void:
	if _luces_3d.is_empty():
		return
	var candidatas: Array = []
	for i in range(_luces_2d.size() - 1, -1, -1):
		var l: PointLight2D = _luces_2d[i]
		if not is_instance_valid(l):
			_luces_2d.remove_at(i)
			continue
		if not l.enabled or not l.is_visible_in_tree() or l.texture == null:
			continue
		var p3 := _al_suelo(l.global_position)
		var dist := p3.distance_to(_foco)
		if dist > 24.0:
			continue
		var radio_m := clampf(l.texture.get_width() * 0.5 * l.texture_scale * PX, 2.2, 10.5)
		candidatas.append([dist, p3 + Vector3(0.0, 1.15, 0.22), l.color, clampf(l.energy * 0.55, 0.18, 0.72), radio_m])
	if candidatas.size() < _luces_3d.size():
		for par in _gemelos.values():
			var n: Node2D = par[0]
			if not is_instance_valid(n) or not _visible(n):
				continue
			var edif := String(par[4])
			var col_f := Color.BLACK
			if edif in ["olvidado/brasero.png", "mji_jiwe/horno.png", "jardin/fuente.png", "horizonte/pilar.png"]:
				col_f = Color(1.0, 0.76, 0.36)
			elif edif == "observatorio/bobina.png":
				col_f = Color(0.56, 0.90, 1.0)
			elif edif == "galerias/geoda.png":
				col_f = Color(1.0, 0.80, 0.34)
			if col_f == Color.BLACK:
				continue
			var pf := _al_suelo(n.global_position)
			var df := pf.distance_to(_foco)
			if df <= 22.0:
				candidatas.append([df, pf + Vector3(0.0, 1.05, 0.20), col_f, 0.42, 5.2])
	for jf in escena.get_tree().get_nodes_in_group("jefes"):
		if not is_instance_valid(jf) or not (jf is Node2D):
			continue
		var fj_v: Variant = jf.get("fase")
		if fj_v != null and int(fj_v) == 0:
			continue
		var pj := _al_suelo((jf as Node2D).global_position)
		var dj := pj.distance_to(_foco)
		if dj <= 25.0:
			candidatas.append([dj * 0.5, pj + Vector3(0.0, 1.8, 0.25), Color(0.95, 0.68, 1.0), 0.52, 8.5])
	candidatas.sort_custom(func(a: Array, b: Array) -> bool: return float(a[0]) < float(b[0]))
	var pulso := 0.93 + 0.07 * sin(_motas_t * 4.2)
	for idx in _luces_3d.size():
		var ol: OmniLight3D = _luces_3d[idx]
		if idx >= candidatas.size():
			ol.visible = false
			continue
		var item: Array = candidatas[idx]
		ol.visible = true
		ol.global_position = item[1]
		ol.light_color = item[2]
		ol.light_energy = float(item[3]) * pulso
		ol.omni_range = float(item[4])


## Rayos y efectos volumétricos 3D (luz_jardin.gd, espejo_alto.gd, todos los jefes de los 4 mundos, faroles de Jioni de noche y pasarelas)
func _crear_efectos_jardin() -> void:
	if region == null:
		return
	var mapa_n := String(region.get("mapa"))
	_rayos_mesh = ImmediateMesh.new()
	var mat_r := StandardMaterial3D.new()
	mat_r.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat_r.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat_r.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	mat_r.vertex_color_use_as_albedo = true
	mat_r.cull_mode = BaseMaterial3D.CULL_DISABLED
	mat_r.depth_draw_mode = BaseMaterial3D.DEPTH_DRAW_DISABLED
	_rayos_mi = MeshInstance3D.new()
	_rayos_mi.mesh = _rayos_mesh
	_rayos_mi.material_override = mat_r
	_rayos_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_rayos_mi.extra_cull_margin = 100.0
	add_child(_rayos_mi)

	if mapa_n != "jardin_faroles":
		return
	_pasarelas_mesh = ImmediateMesh.new()
	var mat_p := StandardMaterial3D.new()
	mat_p.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat_p.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat_p.vertex_color_use_as_albedo = true
	mat_p.cull_mode = BaseMaterial3D.CULL_DISABLED
	_pasarelas_mi = MeshInstance3D.new()
	_pasarelas_mi.mesh = _pasarelas_mesh
	_pasarelas_mi.material_override = mat_p
	_pasarelas_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_pasarelas_mi.extra_cull_margin = 100.0
	add_child(_pasarelas_mi)


func _asegurar_superficie(m: ImmediateMesh) -> void:
	if m == _rayos_mesh and not _rayos_empezado:
		_rayos_empezado = true
		_rayos_mesh.surface_begin(Mesh.PRIMITIVE_TRIANGLES)


func _cinta_3d(m: ImmediateMesh, a: Vector3, b: Vector3, ancho: float, col: Color, vertical := false) -> void:
	var dir := b - a
	dir.y = 0.0
	if dir.length_squared() < 0.0001:
		return
	_asegurar_superficie(m)
	var n := dir.normalized()
	var off := Vector3(0.0, ancho * 0.5, 0.0) if vertical else Vector3(-n.z, 0.0, n.x) * (ancho * 0.5)
	var v0 := a - off
	var v1 := a + off
	var v2 := b + off
	var v3 := b - off
	for v in [v0, v1, v2, v0, v2, v3]:
		m.surface_set_color(col)
		m.surface_add_vertex(v)


func _rect_suelo_3d(m: ImmediateMesh, x0: float, z0: float, x1: float, z1: float, y: float, col: Color) -> void:
	_asegurar_superficie(m)
	var a := Vector3(x0, y, z0)
	var b := Vector3(x1, y, z0)
	var c := Vector3(x1, y, z1)
	var d := Vector3(x0, y, z1)
	for v in [a, b, c, a, c, d]:
		m.surface_set_color(col)
		m.surface_add_vertex(v)


func _disco_suelo_3d(m: ImmediateMesh, centro: Vector3, radio: float, col_centro: Color, col_borde: Color, segs := 16) -> void:
	if segs <= 0:
		return
	_asegurar_superficie(m)
	for i in segs:
		var a0 := float(i) / float(segs) * TAU
		var a1 := float(i + 1) / float(segs) * TAU
		var p0 := centro + Vector3(cos(a0) * radio, 0.0, sin(a0) * radio)
		var p1 := centro + Vector3(cos(a1) * radio, 0.0, sin(a1) * radio)
		m.surface_set_color(col_centro)
		m.surface_add_vertex(centro)
		m.surface_set_color(col_borde)
		m.surface_add_vertex(p0)
		m.surface_set_color(col_borde)
		m.surface_add_vertex(p1)


func _halo_vertical_3d(m: ImmediateMesh, centro: Vector3, radio: float, col_centro: Color, col_borde: Color, segs := 16) -> void:
	if segs <= 0:
		return
	_asegurar_superficie(m)
	for i in segs:
		var a0 := float(i) / float(segs) * TAU
		var a1 := float(i + 1) / float(segs) * TAU
		var p0 := centro + Vector3(cos(a0) * radio, sin(a0) * radio, 0.0)
		var p1 := centro + Vector3(cos(a1) * radio, sin(a1) * radio, 0.0)
		m.surface_set_color(col_centro)
		m.surface_add_vertex(centro)
		m.surface_set_color(col_borde)
		m.surface_add_vertex(p0)
		m.surface_set_color(col_borde)
		m.surface_add_vertex(p1)


func _haz_libre_3d(m: ImmediateMesh, a: Vector3, b: Vector3, ancho: float, col: Color) -> void:
	var dir := b - a
	if dir.length_squared() < 0.0001:
		return
	_asegurar_superficie(m)
	var n := dir.normalized()
	var ref := Vector3(0.0, 0.0, 1.0) if absf(n.z) < 0.9 else Vector3(1.0, 0.0, 0.0)
	var e1 := n.cross(ref).normalized() * (ancho * 0.5)
	var e2 := n.cross(e1.normalized()).normalized() * (ancho * 0.5)
	for off: Vector3 in [e1, e2]:
		var v0 := a - off
		var v1 := a + off
		var v2 := b + off
		var v3 := b - off
		for v in [v0, v1, v2, v0, v2, v3]:
			m.surface_set_color(col)
			m.surface_add_vertex(v)


func _anillo_3d(m: ImmediateMesh, centro: Vector3, radio: float, ancho: float, col: Color, segs := 28, inclinacion := Vector3.ZERO) -> void:
	if segs <= 0:
		return
	_asegurar_superficie(m)
	var b_rot := Basis.from_euler(inclinacion)
	var r0 := maxf(0.02, radio - ancho * 0.5)
	var r1 := radio + ancho * 0.5
	for i in segs:
		var a0 := float(i) / float(segs) * TAU
		var a1 := float(i + 1) / float(segs) * TAU
		var d0 := b_rot * Vector3(cos(a0), 0.0, sin(a0))
		var d1 := b_rot * Vector3(cos(a1), 0.0, sin(a1))
		var p0 := centro + d0 * r0
		var p1 := centro + d0 * r1
		var p2 := centro + d1 * r1
		var p3 := centro + d1 * r0
		for v in [p0, p1, p2, p0, p2, p3]:
			m.surface_set_color(col)
			m.surface_add_vertex(v)


func _arco_ola_color_3d(m: ImmediateMesh, centro2: Vector2, radio_px: float, ang_ini: float, ang_fin: float,
		col_base: Color, col_cresta: Color, col_tope: Color, alto_cresta := 0.44, ancho_w := 0.30) -> void:
	var segs := 36
	_asegurar_superficie(m)
	var r := radio_px * PX
	var cx := centro2.x * PX
	var cz := centro2.y * PX
	var y0 := 0.06
	for i in segs:
		var t0 := lerpf(ang_ini, ang_fin, float(i) / float(segs))
		var t1 := lerpf(ang_ini, ang_fin, float(i + 1) / float(segs))
		var c0 := cos(t0); var s0 := sin(t0)
		var c1 := cos(t1); var s1 := sin(t1)
		var g0 := Vector3(cx + c0 * (r - ancho_w), y0, cz + s0 * (r - ancho_w))
		var g1 := Vector3(cx + c0 * (r + ancho_w), y0, cz + s0 * (r + ancho_w))
		var g2 := Vector3(cx + c1 * (r + ancho_w), y0, cz + s1 * (r + ancho_w))
		var g3 := Vector3(cx + c1 * (r - ancho_w), y0, cz + s1 * (r - ancho_w))
		for v in [g0, g1, g2, g0, g2, g3]:
			m.surface_set_color(col_base)
			m.surface_add_vertex(v)
		var b0 := Vector3(cx + c0 * r, y0, cz + s0 * r)
		var b1 := Vector3(cx + c1 * r, y0, cz + s1 * r)
		var u0 := Vector3(cx + c0 * r, alto_cresta, cz + s0 * r)
		var u1 := Vector3(cx + c1 * r, alto_cresta, cz + s1 * r)
		m.surface_set_color(col_cresta); m.surface_add_vertex(b0)
		m.surface_set_color(col_cresta); m.surface_add_vertex(b1)
		m.surface_set_color(col_tope); m.surface_add_vertex(u1)
		m.surface_set_color(col_cresta); m.surface_add_vertex(b0)
		m.surface_set_color(col_tope); m.surface_add_vertex(u1)
		m.surface_set_color(col_tope); m.surface_add_vertex(u0)


func _arco_ola_3d(m: ImmediateMesh, centro2: Vector2, radio_px: float, ang_ini: float, ang_fin: float, alfa: float) -> void:
	var segs := 44
	_asegurar_superficie(m)
	var r := radio_px * PX
	var cx := centro2.x * PX
	var cz := centro2.y * PX
	var col_base := Color(0.55, 0.24, 0.88, 0.42 * alfa + 0.16)
	var col_cresta := Color(0.92, 0.70, 1.0, 0.78 * alfa + 0.18)
	var col_tope := Color(0.76, 0.44, 1.0, 0.08 * alfa)
	var w := 0.32
	var y0 := 0.06
	var y1 := 0.44
	for i in segs:
		var t0 := lerpf(ang_ini, ang_fin, float(i) / float(segs))
		var t1 := lerpf(ang_ini, ang_fin, float(i + 1) / float(segs))
		var c0 := cos(t0)
		var s0 := sin(t0)
		var c1 := cos(t1)
		var s1 := sin(t1)
		# Franja de peligro en el suelo
		var g0 := Vector3(cx + c0 * (r - w), y0, cz + s0 * (r - w))
		var g1 := Vector3(cx + c0 * (r + w), y0, cz + s0 * (r + w))
		var g2 := Vector3(cx + c1 * (r + w), y0, cz + s1 * (r + w))
		var g3 := Vector3(cx + c1 * (r - w), y0, cz + s1 * (r - w))
		for v in [g0, g1, g2, g0, g2, g3]:
			m.surface_set_color(col_base)
			m.surface_add_vertex(v)
		# Cresta vertical luminosa de la ola de penumbra
		var b0 := Vector3(cx + c0 * r, y0, cz + s0 * r)
		var b1 := Vector3(cx + c1 * r, y0, cz + s1 * r)
		var u0 := Vector3(cx + c0 * r, y1, cz + s0 * r)
		var u1 := Vector3(cx + c1 * r, y1, cz + s1 * r)
		m.surface_set_color(col_cresta)
		m.surface_add_vertex(b0)
		m.surface_set_color(col_cresta)
		m.surface_add_vertex(b1)
		m.surface_set_color(col_tope)
		m.surface_add_vertex(u1)
		m.surface_set_color(col_cresta)
		m.surface_add_vertex(b0)
		m.surface_set_color(col_tope)
		m.surface_add_vertex(u1)
		m.surface_set_color(col_tope)
		m.surface_add_vertex(u0)


func _actualizar_efectos_jardin() -> void:
	if _rayos_mesh != null:
		_rayos_mesh.clear_surfaces()
		_rayos_empezado = false
		var hay_trazos := _es_jioni_noche
		var luz_n := escena.get_node_or_null("Luz")
		var segs: Array = luz_n.get("segmentos") if luz_n != null else []
		var altos := escena.get_tree().get_nodes_in_group("espejos_altos")
		var saas := escena.get_tree().get_nodes_in_group("saa_mchanga")
		var juas := escena.get_tree().get_nodes_in_group("jua_giza")
		var jefes_todos := escena.get_tree().get_nodes_in_group("jefes")
		var arboles_p := escena.get_tree().get_nodes_in_group("primer_arbol")
		var tentaculos_p := escena.get_tree().get_nodes_in_group("tentaculos")
		var mapa_actual := String(region.get("mapa")) if region != null else ""
		var latido := 0.80 + 0.16 * sin(_motas_t * 4.2)
		if not segs.is_empty() or not tentaculos_p.is_empty():
			hay_trazos = true
		if not hay_trazos:
			for pa_n in arboles_p:
				if is_instance_valid(pa_n) and (bool(pa_n.get("corazon_abierto")) or bool(pa_n.get("curado"))):
					hay_trazos = true
					break
		if not hay_trazos:
			for jf_n in jefes_todos:
				if not is_instance_valid(jf_n):
					continue
				var fj_any: Variant = jf_n.get("fase")
				if fj_any == null or int(fj_any) > 0:
					hay_trazos = true
					break
		if not hay_trazos:
			for e in altos:
				if is_instance_valid(e) and e.call("activo"):
					hay_trazos = true
					break
		if not hay_trazos:
			for s_j in saas:
				if not is_instance_valid(s_j):
					continue
				var f_saa := int(s_j.get("fase"))
				if f_saa == 2 or (f_saa == 1 and float(s_j.get("_t")) > 2.2 * 0.6):
					hay_trazos = true
					break
		if not hay_trazos:
			for jg in juas:
				if not is_instance_valid(jg):
					continue
				var fj := int(jg.get("fase"))
				var olas_chk: Array = jg.get("_olas")
				if bool(jg.get("_aviso")) or fj == 3 or not olas_chk.is_empty() or (fj == 2 and bool(jg.call("expuesto"))):
					hay_trazos = true
					break
		if hay_trazos:
			for s in segs:
				var p0: Vector2 = s[0]
				var p1: Vector2 = s[1]
				var cid: int = int(s[2])
				var col := Color(1.0, 0.84, 0.44) if cid == 1 else Color(0.82, 0.52, 1.0)
				var a := Vector3(p0.x * PX, 0.62, p0.y * PX)
				var b := Vector3(p1.x * PX, 0.62, p1.y * PX)
				var a0 := Vector3(p0.x * PX, 0.04, p0.y * PX)
				var b0 := Vector3(p1.x * PX, 0.04, p1.y * PX)
				# Mancha luminosa en el suelo + haz volumétrico en cruz a la altura de los espejos
				_cinta_3d(_rayos_mesh, a0, b0, 0.56, Color(col, 0.22 * latido), false)
				_cinta_3d(_rayos_mesh, a, b, 0.46, Color(col, 0.34 * latido), false)
				_cinta_3d(_rayos_mesh, a, b, 0.40, Color(col, 0.30 * latido), true)
				_cinta_3d(_rayos_mesh, a, b, 0.15, Color(col.lerp(Color.WHITE, 0.65), 0.92 * latido), false)
				_cinta_3d(_rayos_mesh, a, b, 0.13, Color(col.lerp(Color.WHITE, 0.65), 0.88 * latido), true)
			for e in altos:
				if not is_instance_valid(e) or not e.call("activo"):
					continue
				var t_rest := float(e.get("_t"))
				var dura_v: Variant = e.get("dura")
				var dura := float(dura_v) if dura_v != null else 2.4
				var f := minf(1.0, t_rest / 0.3) * minf(1.0, (dura - t_rest) / 0.12 + 0.2)
				var o2: Vector2 = e.call("_origen")
				var d2: Vector2 = e.get("apunta")
				var a := Vector3(o2.x * PX, 1.05, o2.y * PX)
				var b := Vector3(d2.x * PX, 2.85 if mapa_actual == "horizonte_inmovil" else 1.05, d2.y * PX)
				var a0 := Vector3(o2.x * PX, 0.04, o2.y * PX)
				var b0 := Vector3(d2.x * PX, 0.04, d2.y * PX)
				var col := Color(1.0, 0.86, 0.50)
				_cinta_3d(_rayos_mesh, a0, b0, 0.90, Color(col, 0.24 * f), false)
				_cinta_3d(_rayos_mesh, a, b, 0.72, Color(col, 0.36 * f), false)
				_cinta_3d(_rayos_mesh, a, b, 0.62, Color(col, 0.32 * f), true)
				_cinta_3d(_rayos_mesh, a, b, 0.18, Color(1.0, 1.0, 0.94, 0.95 * f), false)
				_cinta_3d(_rayos_mesh, a, b, 0.16, Color(1.0, 1.0, 0.94, 0.90 * f), true)
			for s_j in saas:
				if not is_instance_valid(s_j):
					continue
				var f_saa := int(s_j.get("fase"))
				var orig2: Vector2 = s_j.call("_origen")
				var ojo := Vector3(orig2.x * PX, 2.88, orig2.y * PX + 0.12)
				var col_saa := Color(1.0, 0.86, 0.44)
				# Chorro volumétrico 3D de arena solar cayendo dentro de las ampollas de Saa-Mchanga
				if f_saa in [1, 2]:
					var top_a := Vector3(orig2.x * PX, 3.65, orig2.y * PX + 0.08)
					var bot_a := Vector3(orig2.x * PX, 1.35, orig2.y * PX + 0.08)
					_haz_libre_3d(_rayos_mesh, top_a, bot_a, 0.18, Color(1.0, 0.92, 0.52, 0.65 * latido))
					_anillo_3d(_rayos_mesh, Vector3(orig2.x * PX, 0.07, orig2.y * PX), 2.1, 0.18, Color(col_saa, 0.28 * latido), 24)
				elif f_saa == 4:
					_halo_vertical_3d(_rayos_mesh, Vector3(orig2.x * PX, 1.15, orig2.y * PX + 0.14), 1.35, Color(1.0, 0.94, 0.62, 0.62 * latido), Color(col_saa, 0.0), 16)
				if f_saa == 1 and float(s_j.get("_t")) > 2.2 * 0.6:
					var r_ojo := 0.55 + 0.16 * sin(_motas_t * 28.0)
					_halo_vertical_3d(_rayos_mesh, ojo, r_ojo, Color(1.0, 0.96, 0.76, 0.85), Color(col_saa, 0.0), 16)
				var puntas: Array = s_j.call("rayos")
				for punta: Vector2 in puntas:
					var fin2 := orig2 + punta
					var b_ojo := Vector3(fin2.x * PX, 0.52, fin2.y * PX)
					var a_suelo := Vector3(orig2.x * PX, 0.05, orig2.y * PX)
					var b_suelo := Vector3(fin2.x * PX, 0.05, fin2.y * PX)
					# Franja de peligro en el suelo (hitbox exacto) + rayo monumental desde el ojo del coloso
					_cinta_3d(_rayos_mesh, a_suelo, b_suelo, 1.25, Color(col_saa, 0.24 * latido), false)
					_cinta_3d(_rayos_mesh, a_suelo, b_suelo, 0.42, Color(1.0, 0.94, 0.66, 0.50 * latido), false)
					_cinta_3d(_rayos_mesh, ojo, b_ojo, 0.82, Color(col_saa, 0.36 * latido), false)
					_cinta_3d(_rayos_mesh, ojo, b_ojo, 0.70, Color(col_saa, 0.32 * latido), true)
					_cinta_3d(_rayos_mesh, ojo, b_ojo, 0.22, Color(1.0, 0.99, 0.88, 0.96), false)
					_cinta_3d(_rayos_mesh, ojo, b_ojo, 0.18, Color(1.0, 0.99, 0.88, 0.90), true)
			for jg in juas:
				if not is_instance_valid(jg):
					continue
				var pos_j: Vector2 = jg.global_position
				var centro_sol := Vector3(pos_j.x * PX, 3.85, pos_j.y * PX + 0.14)
				var col_sol := Color(1.0, 0.86, 0.45)
				var vida_j := int(jg.get("vida"))
				var fase_j := int(jg.get("fase"))
				# Cadenas astrales 3D tensadas desde Jua-Giza hasta los anclajes aún sin romper
				if fase_j in [1, 2, 3]:
					var col_cad := Color(0.76, 0.46, 1.0, 0.48 * latido)
					var cp_n: Node2D = jg.get("contrapeso") as Node2D
					if vida_j > 8 and is_instance_valid(cp_n):
						var p_cp := cp_n.global_position
						_haz_libre_3d(_rayos_mesh, centro_sol + Vector3(-1.4, -0.4, 0.0), Vector3(p_cp.x * PX, 1.1, p_cp.y * PX), 0.24, col_cad)
					if vida_j > 4:
						_haz_libre_3d(_rayos_mesh, centro_sol + Vector3(1.4, -0.4, 0.0), centro_sol + Vector3(6.5, -2.6, 2.2), 0.22, col_cad)
					var cd_n: Node2D = jg.get("candado") as Node2D
					if vida_j > 0 and is_instance_valid(cd_n):
						var p_cd := cd_n.global_position
						_haz_libre_3d(_rayos_mesh, centro_sol + Vector3(0.0, -1.1, 0.2), Vector3(p_cd.x * PX, 0.85, p_cd.y * PX), 0.24, col_cad)
				if fase_j == 2 and not bool(jg.call("expuesto")):
					_anillo_3d(_rayos_mesh, centro_sol, 2.35, 0.22, Color(0.74, 0.36, 1.0, 0.38 * latido), 24, Vector3(0.55, _motas_t * 0.9, 0.25))
					_anillo_3d(_rayos_mesh, centro_sol, 2.15, 0.18, Color(0.92, 0.62, 1.0, 0.30 * latido), 24, Vector3(-0.45, -_motas_t * 1.1, -0.35))
				if bool(jg.get("_aviso")):
					var r_av := 2.4 + 0.45 * sin(_motas_t * 24.0)
					_halo_vertical_3d(_rayos_mesh, centro_sol, r_av, Color(1.0, 0.96, 0.78, 0.58), Color(col_sol, 0.0), 20)
					_disco_suelo_3d(_rayos_mesh, Vector3(pos_j.x * PX, 0.06, pos_j.y * PX), 3.6 + 0.4 * sin(_motas_t * 16.0), Color(1.0, 0.84, 0.44, 0.26), Color(1.0, 0.72, 0.28, 0.0), 20)
				if int(jg.get("fase")) == 2 and bool(jg.call("expuesto")):
					var broche := Vector3(pos_j.x * PX, 2.35, pos_j.y * PX + 0.18)
					var rb := 1.05 + 0.20 * sin(_motas_t * 14.0)
					_halo_vertical_3d(_rayos_mesh, broche, rb, Color(1.0, 0.96, 0.72, 0.75), Color(1.0, 0.84, 0.36, 0.0), 16)
				var olas_j: Array = jg.get("_olas")
				for o in olas_j:
					var r_o := float(o["r"])
					var h_o := float(o["hueco"])
					var a_o := clampf(1.0 - r_o / 240.0, 0.0, 1.0)
					_arco_ola_3d(_rayos_mesh, pos_j, r_o, h_o + 0.6, h_o + TAU - 0.6, a_o)
				var puntas_j: Array = jg.call("_rayos")
				for punta_j: Vector2 in puntas_j:
					var fin_j := pos_j + punta_j
					var b_j := Vector3(fin_j.x * PX, 0.45, fin_j.y * PX)
					var a_s := Vector3(pos_j.x * PX, 0.05, pos_j.y * PX)
					var b_s := Vector3(fin_j.x * PX, 0.05, fin_j.y * PX)
					_cinta_3d(_rayos_mesh, a_s, b_s, 1.15, Color(col_sol, 0.22 * latido), false)
					_cinta_3d(_rayos_mesh, a_s, b_s, 0.36, Color(1.0, 0.95, 0.72, 0.48 * latido), false)
					_cinta_3d(_rayos_mesh, centro_sol, b_j, 0.76, Color(col_sol, 0.34 * latido), false)
					_cinta_3d(_rayos_mesh, centro_sol, b_j, 0.64, Color(col_sol, 0.30 * latido), true)
					_cinta_3d(_rayos_mesh, centro_sol, b_j, 0.20, Color(1.0, 0.99, 0.90, 0.95), false)
					_cinta_3d(_rayos_mesh, centro_sol, b_j, 0.16, Color(1.0, 0.99, 0.90, 0.88), true)
			if _es_jioni_noche:
				var postes := escena.get_tree().get_nodes_in_group("postes_farol")
				for pf in postes:
					if not is_instance_valid(pf) or not bool(pf.call("encendido")):
						continue
					var p2: Vector2 = pf.global_position
					var pul := 0.86 + 0.14 * sin(_motas_t * 3.1 + p2.x * 0.05)
					_disco_suelo_3d(_rayos_mesh, Vector3(p2.x * PX, 0.055, p2.y * PX), 2.15, Color(1.0, 0.78, 0.36, 0.24 * pul), Color(1.0, 0.64, 0.22, 0.0), 16)
					var llama := Vector3(p2.x * PX + 0.20, 1.72, p2.y * PX + 0.14)
					_halo_vertical_3d(_rayos_mesh, llama, 0.85, Color(1.0, 0.88, 0.48, 0.56 * pul), Color(1.0, 0.66, 0.20, 0.0), 14)
				for fa: Node2D in escena.get_tree().get_nodes_in_group("farolas_jioni"):
					var f2 := fa.global_position
					_disco_suelo_3d(_rayos_mesh, Vector3(f2.x * PX, 0.055, f2.y * PX), 2.0, Color(1.0, 0.78, 0.36, 0.22 * latido), Color(1.0, 0.64, 0.22, 0.0), 16)
					_halo_vertical_3d(_rayos_mesh, Vector3(f2.x * PX, 2.8, f2.y * PX + 0.14), 0.85, Color(1.0, 0.88, 0.48, 0.5 * latido), Color(1.0, 0.66, 0.20, 0.0), 14)
				var casas_v: Variant = escena.get("_casas")
				if casas_v is Dictionary:
					for sp in (casas_v as Dictionary).values():
						if not is_instance_valid(sp):
							continue
						var c2: Vector2 = (sp as Node2D).global_position
						_disco_suelo_3d(_rayos_mesh, Vector3(c2.x * PX, 0.05, c2.y * PX + 0.85), 2.0, Color(1.0, 0.72, 0.34, 0.22 * latido), Color(1.0, 0.56, 0.22, 0.0), 14)
						var vent := Vector3(c2.x * PX, 1.05, c2.y * PX + 0.22)
						_halo_vertical_3d(_rayos_mesh, vent, 0.95, Color(1.0, 0.82, 0.44, 0.36 * latido), Color(1.0, 0.62, 0.22, 0.0), 14)
				if is_instance_valid(_maisha):
					var mp := _maisha.global_position
					var radio_m := 2.35 if Tienda.lleva("capa_farolillero") else 1.45
					var col_m := Color(1.0, 0.84, 0.46, 0.22) if Tienda.lleva("capa_farolillero") else Color(0.75, 0.86, 1.0, 0.16)
					_disco_suelo_3d(_rayos_mesh, Vector3(mp.x * PX, 0.05, mp.y * PX), radio_m, col_m, Color(col_m.r, col_m.g, col_m.b, 0.0), 16)
			_dibujar_efectos_jefes_3d(jefes_todos, arboles_p, tentaculos_p, latido)
		if _rayos_empezado:
			_rayos_mesh.surface_end()
			_rayos_empezado = false
	if _pasarelas_mesh != null:
		_pasarelas_mesh.clear_surfaces()
		var vivas := false
		for p in _pasarelas_nodos:
			if is_instance_valid(p):
				vivas = true
				break
		if not vivas:
			return
		_pasarelas_mesh.surface_begin(Mesh.PRIMITIVE_TRIANGLES)
		for p in _pasarelas_nodos:
			if not is_instance_valid(p):
				continue
			var cas: Rect2i = p.get("casillas")
			var fantasma := bool(p.get("falsa")) and bool(p.call("delatada"))
			var y_deck := 0.025
			for cy in range(cas.position.y, cas.end.y):
				for cx in range(cas.position.x, cas.end.x):
					if fantasma:
						var a := 0.24 + 0.10 * sin(_motas_t * 3.5 + float(cx) * 0.7)
						_rect_suelo_3d(_pasarelas_mesh, cx + 0.05, cy + 0.05, cx + 0.95, cy + 0.95, y_deck, Color(0.78, 0.55, 1.0, a))
						_rect_suelo_3d(_pasarelas_mesh, cx + 0.12, cy + 0.45, cx + 0.88, cy + 0.55, y_deck + 0.005, Color(1.0, 0.92, 1.0, a + 0.22))
					else:
						for k in 4:
							var tx0 := float(cx) + float(k) * 0.25
							var c_mad := Color(0.50, 0.32, 0.22, 1.0) if (cx + k) % 3 else Color(0.43, 0.27, 0.19, 1.0)
							_rect_suelo_3d(_pasarelas_mesh, tx0 + 0.02, float(cy), tx0 + 0.25, float(cy + 1), y_deck, c_mad)
							_rect_suelo_3d(_pasarelas_mesh, tx0, float(cy), tx0 + 0.02, float(cy + 1), y_deck + 0.003, Color(0.20, 0.11, 0.08, 1.0))
						_rect_suelo_3d(_pasarelas_mesh, float(cx), float(cy) + 0.10, float(cx + 1), float(cy) + 0.16, y_deck + 0.004, Color(0.72, 0.50, 0.34, 1.0))
			if not fantasma:
				# Canto lateral de madera sobre el agua hundida
				var x0 := float(cas.position.x)
				var x1 := float(cas.end.x)
				var z_frente := float(cas.end.y)
				var col_canto := Color(0.24, 0.13, 0.10, 1.0)
				for v in [
					Vector3(x0, y_deck, z_frente), Vector3(x1, y_deck, z_frente), Vector3(x1, -HONDO_AGUA, z_frente),
					Vector3(x0, y_deck, z_frente), Vector3(x1, -HONDO_AGUA, z_frente), Vector3(x0, -HONDO_AGUA, z_frente),
				]:
					_pasarelas_mesh.surface_set_color(col_canto)
					_pasarelas_mesh.surface_add_vertex(v)
		_pasarelas_mesh.surface_end()


## Cielo de la Primera Noche en Jioni (tras «ocaso_libre»): estrellas centelleantes y luna creciente fina en 3D
func _crear_noche_jioni() -> void:
	if not _es_jioni_noche or region == null:
		return
	var filas: PackedStringArray = region.get("_filas")
	var ancho := filas[0].length() if not filas.is_empty() else 64
	var alto := filas.size() if not filas.is_empty() else 44
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	mat.vertex_color_use_as_albedo = true
	mat.depth_draw_mode = BaseMaterial3D.DEPTH_DRAW_DISABLED
	var quad := QuadMesh.new()
	quad.size = Vector2(0.11, 0.11)
	quad.material = mat
	var rng := RandomNumberGenerator.new()
	rng.seed = 20261121
	var cols := [Color("f6f9ff"), Color("b8d8ff"), Color("fff0c2"), Color("d8e6ff")]
	var pos_lista: Array[Dictionary] = []
	# Estrellas en el cielo norte sobre el horizonte y tras la Torre
	for _i in 185:
		var sx := rng.randf_range(-4.0, float(ancho) + 4.0)
		var sz := rng.randf_range(-6.0, 9.2)
		if sz > -0.3 and sx > 28.5 and sx < 35.5:
			continue
		if sz > 0.0 and sz < float(alto) and sx >= 0.0 and sx < float(ancho):
			var cy := clampi(int(floor(sz)), 0, alto - 1)
			var cx := clampi(int(floor(sx)), 0, ancho - 1)
			if filas[cy][cx] != "0":
				continue
		var sy := rng.randf_range(0.18, 2.4) if sz >= 0.0 else rng.randf_range(0.25, 4.2)
		pos_lista.append({
			"pos": Vector3(sx, sy, sz),
			"esc": rng.randf_range(0.50, 1.45),
			"fase": rng.randf() * TAU,
			"vel": rng.randf_range(1.4, 3.6),
			"col": cols[rng.randi() % cols.size()],
		})
	# Estrellas reflejadas en el abismo nocturno al sur, oeste y este
	for _j in 80:
		var sx := rng.randf_range(-4.0, float(ancho) + 4.0)
		var sz := rng.randf_range(39.2, float(alto) + 8.0) if rng.randf() < 0.7 else rng.randf_range(8.0, 39.0)
		if sz >= 0.0 and sz < float(alto) and sx >= 0.0 and sx < float(ancho):
			var cy := clampi(int(floor(sz)), 0, alto - 1)
			var cx := clampi(int(floor(sx)), 0, ancho - 1)
			if filas[cy][cx] != "0":
				continue
			# Evitar el talud rocoso justo debajo del suelo
			if cy >= 2 and filas[cy - 2][cx] != "0":
				continue
		pos_lista.append({
			"pos": Vector3(sx, rng.randf_range(0.12, 0.55), sz),
			"esc": rng.randf_range(0.45, 1.15),
			"fase": rng.randf() * TAU,
			"vel": rng.randf_range(1.2, 3.2),
			"col": cols[rng.randi() % cols.size()],
		})
	_estrellas_datos = pos_lista
	_estrellas_mm = MultiMesh.new()
	_estrellas_mm.transform_format = MultiMesh.TRANSFORM_3D
	_estrellas_mm.use_colors = true
	_estrellas_mm.mesh = quad
	_estrellas_mm.instance_count = _estrellas_datos.size()
	var inst := MultiMeshInstance3D.new()
	inst.multimesh = _estrellas_mm
	inst.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	inst.extra_cull_margin = 100.0
	add_child(inst)

	# Luna creciente fina (estilo 26_primera_noche.png) en el cielo norte despejado
	var img := Image.create_empty(48, 48, false, Image.FORMAT_RGBA8)
	var centro := Vector2(24.0, 24.0)
	var recorte := Vector2(29.5, 20.5)
	for py in 48:
		for px in 48:
			var p := Vector2(float(px) + 0.5, float(py) + 0.5)
			var d_luna := p.distance_to(centro)
			var d_corte := p.distance_to(recorte)
			if d_luna <= 13.0 and d_corte >= 10.6:
				var brillo := clampf(1.0 - (d_luna / 14.0) * 0.15, 0.85, 1.0)
				img.set_pixel(px, py, Color(1.0 * brillo, 0.96 * brillo, 0.80 * brillo, 1.0))
			elif d_luna <= 22.0:
				var halo := pow(clampf(1.0 - (d_luna - 10.0) / 12.0, 0.0, 1.0), 2.2) * 0.28
				if halo > 0.01:
					img.set_pixel(px, py, Color(0.84, 0.90, 1.0, halo))
	var tex_luna := ImageTexture.create_from_image(img)
	_luna_noche = Sprite3D.new()
	_luna_noche.texture = tex_luna
	_luna_noche.pixel_size = 0.072
	_luna_noche.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	_luna_noche.shaded = false
	_luna_noche.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	_luna_noche.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_luna_noche.position = Vector3(25.5, 0.95, 3.6)
	add_child(_luna_noche)
	_actualizar_noche_jioni()


func _actualizar_noche_jioni() -> void:
	if _estrellas_mm == null or _estrellas_datos.is_empty():
		return
	for i in _estrellas_datos.size():
		var d: Dictionary = _estrellas_datos[i]
		var esc: float = float(d["esc"])
		var centelleo := 0.40 + 0.60 * (0.5 + 0.5 * sin(_motas_t * float(d["vel"]) + float(d["fase"])))
		var col: Color = d["col"]
		_estrellas_mm.set_instance_transform(i, Transform3D(Basis().scaled(Vector3.ONE * esc), d["pos"]))
		_estrellas_mm.set_instance_color(i, Color(col.r, col.g, col.b, centelleo))


## Efectos volumétricos 3D dedicados para los jefes de los 4 mundos (auras, telegrafías, anillos orbitales, ondas y rayos)
func _dibujar_efectos_jefes_3d(jefes: Array, arboles: Array, tentaculos: Array, latido: float) -> void:
	var m := _rayos_mesh
	if m == null:
		return
	# Primer Árbol (Ruinas)
	for pa in arboles:
		if not is_instance_valid(pa) or not (pa is Node2D):
			continue
		var ppa := (pa as Node2D).global_position
		if bool(pa.get("corazon_abierto")):
			var c_pa := Vector3(ppa.x * PX, 2.6, ppa.y * PX + 0.16)
			_halo_vertical_3d(m, c_pa, 1.35 + 0.22 * sin(_motas_t * 7.0), Color(0.88, 0.45, 1.0, 0.52 * latido), Color(0.55, 0.18, 0.85, 0.0), 16)
			_anillo_3d(m, Vector3(ppa.x * PX, 0.07, ppa.y * PX), 2.4, 0.22, Color(0.76, 0.36, 1.0, 0.28 * latido), 24)
		elif bool(pa.get("curado")):
			var c_cur := Vector3(ppa.x * PX, 3.2, ppa.y * PX + 0.14)
			_halo_vertical_3d(m, c_cur, 2.2, Color(1.0, 0.90, 0.52, 0.36 * latido), Color(1.0, 0.78, 0.30, 0.0), 18)
	# Tentáculos de Pweza (Canal de Tinta): géiser de tinta al avisar y prisma cristalino de hielo al congelarse
	for tn in tentaculos:
		if not is_instance_valid(tn) or not (tn is Node2D):
			continue
		var pt := (tn as Node2D).global_position
		var ft := int(tn.get("fase")) if tn.get("fase") != null else -1
		var c_t := Vector3(pt.x * PX, 0.06, pt.y * PX)
		if ft == 0: # AVISO
			var r_av := 0.55 + fmod(_motas_t * 1.4, 0.75)
			_anillo_3d(m, c_t, r_av, 0.14, Color(0.68, 0.52, 1.0, 0.45 * (1.3 - r_av)), 18)
		elif ft == 5: # HELADO
			_halo_vertical_3d(m, c_t + Vector3(0.0, 1.15, 0.12), 1.15, Color(0.68, 0.96, 1.0, 0.48 * latido), Color(0.36, 0.80, 1.0, 0.0), 14)
			_anillo_3d(m, c_t + Vector3(0.0, 0.10, 0.0), 0.95, 0.16, Color(0.62, 0.94, 1.0, 0.42), 16)
	for jf in jefes:
		if not is_instance_valid(jf) or not (jf is Node2D) or jf.get_script() == null:
			continue
		var sc := String(jf.get_script().resource_path).get_file()
		if sc in ["saa_mchanga.gd", "jua_giza.gd"]:
			continue
		var f_v: Variant = jf.get("fase")
		var f := int(f_v) if f_v != null else 1
		if f <= 0:
			continue
		var pj: Vector2 = (jf as Node2D).global_position
		var base := Vector3(pj.x * PX, 0.06, pj.y * PX)
		match sc:
			"mzizi.gd":
				if f in [3, 4, 5]:
					_anillo_3d(m, base, 1.35 + 0.15 * sin(_motas_t * 6.0), 0.20, Color(0.76, 0.34, 1.0, 0.38 * latido), 20)
					_halo_vertical_3d(m, base + Vector3(0.0, 1.1, 0.12), 0.95, Color(0.88, 0.48, 1.0, 0.40 * latido), Color(0.55, 0.20, 0.90, 0.0), 14)
			"pembe.gd":
				if f in [3, 4]: # PREPARA, EMBISTE
					var dir_p: Variant = jf.get("_dir")
					var d2 := (dir_p as Vector2) if dir_p is Vector2 and (dir_p as Vector2).length_squared() > 0.01 else Vector2.RIGHT
					var fin_p := base + Vector3(d2.x * 7.5, 0.0, d2.y * 7.5)
					_cinta_3d(m, base, fin_p, 1.15, Color(0.95, 0.32, 0.58, 0.26 * latido), false)
					_cinta_3d(m, base, fin_p, 0.28, Color(1.0, 0.72, 0.88, 0.52 * latido), false)
				elif f == 6: # ATURDIDO
					_halo_vertical_3d(m, base + Vector3(0.0, 1.4, 0.12), 1.1, Color(1.0, 0.90, 0.48, 0.48 * latido), Color(1.0, 0.75, 0.25, 0.0), 14)
			"konokono.gd":
				if f in [5, 6]: # PREPARA_RUEDA, RUEDA
					_anillo_3d(m, base + Vector3(0.0, 0.35, 0.0), 1.55, 0.24, Color(0.86, 0.46, 0.95, 0.42 * latido), 20, Vector3(0.0, _motas_t * 6.0, 0.2))
			"cosechadora.gd":
				var ira_c := float(jf.get("ira")) if jf.get("ira") != null else 0.0
				var calor := clampf(ira_c / 100.0, 0.15, 1.0)
				_halo_vertical_3d(m, base + Vector3(0.0, 3.8, 0.10), 0.95 + 0.45 * calor, Color(1.0, 0.56, 0.18, 0.36 * calor * latido), Color(0.75, 0.24, 0.85, 0.0), 14)
				if f in [6, 7]: # PREPARA, EMBISTE
					var mira_c := float(jf.get("_mira")) if jf.get("_mira") != null else 1.0
					var fin_c := base + Vector3(mira_c * 14.0, 0.0, 0.0)
					_cinta_3d(m, base, fin_c, 2.4, Color(1.0, 0.36, 0.12, 0.26 * latido), false)
					_cinta_3d(m, base, fin_c, 0.55, Color(1.0, 0.86, 0.42, 0.58 * latido), false)
				if f == 9: # CORAZON
					var ab: bool = bool(jf.has_method("corazon_abierto")) and bool(jf.call("corazon_abierto"))
					var col_cor := Color(1.0, 0.88, 0.44) if ab else Color(0.82, 0.38, 1.0)
					_halo_vertical_3d(m, base + Vector3(0.0, 2.1, 0.18), 1.45, Color(col_cor, 0.58 * latido), Color(col_cor, 0.0), 16)
					var anillos_v: Variant = jf.get("_anillos")
					if anillos_v is Array:
						for an_d in (anillos_v as Array):
							if an_d is Dictionary:
								var r_an := float(an_d.get("r", 0.0))
								var h_an := float(an_d.get("hueco", 0.0))
								var v_an := clampf((460.0 - r_an) / 100.0, 0.0, 1.0)
								for mit in 2:
									var a_ini := h_an + float(mit) * PI + 0.42
									var a_fin := h_an + float(mit + 1) * PI - 0.42
									_arco_ola_color_3d(m, pj, r_an, a_ini, a_fin,
										Color(0.95, 0.38, 0.12, 0.38 * v_an),
										Color(1.0, 0.84, 0.36, 0.80 * v_an),
										Color(0.75, 0.26, 0.95, 0.08 * v_an), 0.52, 0.34)
			"kambare.gd":
				if f in [3, 4, 5]: # APUNTA, SALTO, VARADO
					_anillo_3d(m, base, 1.75, 0.20, Color(0.56, 0.84, 1.0, 0.36 * latido), 22)
			"mamba.gd":
				if f in [3, 4]: # AVISA, EMBISTE
					var h_m: Variant = jf.get("_hacia")
					if h_m is Vector2:
						var p_hm := Vector3((h_m as Vector2).x * PX, 0.06, (h_m as Vector2).y * PX)
						_cinta_3d(m, base, p_hm, 1.15, Color(0.95, 0.38, 0.44, 0.28 * latido), false)
				elif f == 8: # SUJETO
					_halo_vertical_3d(m, base + Vector3(0.0, 1.0, 0.12), 1.35, Color(1.0, 0.88, 0.44, 0.50 * latido), Color(1.0, 0.72, 0.22, 0.0), 16)
			"kuvu.gd":
				_halo_vertical_3d(m, base + Vector3(0.0, 2.4, 0.12), 1.55, Color(0.82, 0.40, 1.0, 0.36 * latido), Color(0.54, 0.18, 0.84, 0.0), 16)
				var nun_v: Variant = jf.get("nungu")
				if nun_v is Node2D and is_instance_valid(nun_v):
					var fn_v: Variant = (nun_v as Node).get("fase")
					if fn_v != null and int(fn_v) <= 2:
						var pn := (nun_v as Node2D).global_position
						_haz_libre_3d(m, base + Vector3(0.0, 2.5, 0.10), Vector3(pn.x * PX, 0.85, pn.y * PX), 0.16, Color(0.88, 0.48, 1.0, 0.58 * latido))
			"guardian.gd":
				if f in [3, 4]: # ESCARBA, EMBISTE
					var hg_v: Variant = jf.get("_hacia")
					if hg_v is Vector2:
						_cinta_3d(m, base, Vector3((hg_v as Vector2).x * PX, 0.06, (hg_v as Vector2).y * PX), 1.3, Color(0.84, 0.36, 1.0, 0.28 * latido), false)
				elif f == 5: # ATURDIDO
					_halo_vertical_3d(m, base + Vector3(0.0, 1.6, 0.14), 1.35, Color(1.0, 0.90, 0.48, 0.52 * latido), Color(1.0, 0.72, 0.24, 0.0), 16)
			"bibliotecario.gd":
				var c_bib := base + Vector3(0.0, 1.55, 0.10)
				_anillo_3d(m, c_bib, 1.85, 0.14, Color(0.80, 0.54, 1.0, 0.38 * latido), 24, Vector3(0.18, _motas_t * 1.6, 0.0))
				if f == 3: # DISPARANDO
					_halo_vertical_3d(m, c_bib + Vector3(0.0, 0.4, 0.06), 1.25, Color(0.92, 0.62, 1.0, 0.52 * latido), Color(0.58, 0.24, 0.92, 0.0), 16)
			"pweza.gd":
				_anillo_3d(m, base, 1.95 + 0.12 * sin(_motas_t * 3.0), 0.22, Color(0.68, 0.52, 1.0, 0.34 * latido), 24)
				if f == 3: # VOLCADO
					_halo_vertical_3d(m, base + Vector3(0.0, 1.2, 0.14), 1.35, Color(1.0, 0.90, 0.50, 0.52 * latido), Color(1.0, 0.72, 0.24, 0.0), 16)
			"kengele.gd":
				var ondas_k: Variant = jf.get("_ondas")
				if ondas_k is Array:
					for ok in (ondas_k as Array):
						if ok is Dictionary:
							var orig_k: Vector2 = ok.get("origen", pj)
							var ang_k := float(ok.get("angulo", 0.0))
							var anc_k := float(ok.get("ancho", 0.5))
							var rk := float(ok.get("r", 20.0))
							var ak := clampf(1.0 - rk / 260.0, 0.0, 1.0)
							_arco_ola_color_3d(m, orig_k, rk, ang_k - anc_k, ang_k + anc_k,
								Color(0.38, 0.44, 0.86, 0.34 * ak),
								Color(0.82, 0.90, 1.0, 0.78 * ak),
								Color(0.55, 0.70, 1.0, 0.06 * ak), 0.48, 0.28)
				if f == 5: # ATURDIDA
					_halo_vertical_3d(m, base + Vector3(0.0, 1.5, 0.16), 1.65, Color(0.68, 0.96, 1.0, 0.58 * latido), Color(1.0, 0.88, 0.42, 0.0), 18)
			"grimorio_tinta.gd":
				var cap_s := String(jf.get("capitulo"))
				var col_g := Color(1.0, 0.50, 0.22) if cap_s == "fuego" else (Color(0.52, 0.92, 1.0) if cap_s == "hielo" else Color(1.0, 0.90, 0.40))
				_anillo_3d(m, base + Vector3(0.0, 0.08, 0.0), 2.35, 0.20, Color(col_g, 0.36 * latido), 28, Vector3(0.0, _motas_t * 1.2, 0.0))
				_halo_vertical_3d(m, base + Vector3(0.0, 2.1, 0.14), 1.55, Color(col_g, 0.44 * latido), Color(col_g, 0.0), 16)
			"kifaru.gd":
				if f in [2, 3]: # AVISA, EMBISTE
					var rk_v: Variant = jf.get("_rumbo")
					var d_k := (rk_v as Vector2) if rk_v is Vector2 and (rk_v as Vector2).length_squared() > 0.01 else Vector2.RIGHT
					var fk := base + Vector3(d_k.x * 9.0, 0.0, d_k.y * 9.0)
					_cinta_3d(m, base, fk, 1.55, Color(1.0, 0.72, 0.24, 0.28 * latido), false)
					_cinta_3d(m, base, fk, 0.38, Color(1.0, 0.94, 0.58, 0.58 * latido), false)
				elif f == 5: # ABIERTO
					_halo_vertical_3d(m, base + Vector3(0.0, 1.9, 0.16), 1.45, Color(1.0, 0.86, 0.34, 0.65 * latido), Color(1.0, 0.62, 0.16, 0.0), 16)
			"nyundo.gd":
				_anillo_3d(m, base, 2.25, 0.22, Color(1.0, 0.48, 0.14, 0.34 * latido), 24)
				if f in [2, 3]: # AVISA, TENAZA
					var p_ny: Variant = jf.get("_punta")
					if p_ny is Vector2:
						var g_ny := pj + (p_ny as Vector2)
						var p3_ny := Vector3(g_ny.x * PX, 0.95, g_ny.y * PX)
						_haz_libre_3d(m, base + Vector3(0.0, 2.4, 0.10), p3_ny, 0.26, Color(1.0, 0.58, 0.18, 0.65 * latido))
						_disco_suelo_3d(m, Vector3(p3_ny.x, 0.06, p3_ny.z), 1.15, Color(1.0, 0.45, 0.12, 0.34 * latido), Color(1.0, 0.28, 0.05, 0.0), 14)
				elif f == 5: # ABIERTO
					_halo_vertical_3d(m, base + Vector3(0.0, 2.2, 0.18), 1.55, Color(1.0, 0.92, 0.46, 0.68 * latido), Color(1.0, 0.56, 0.14, 0.0), 16)
			"kipanga.gd":
				var alt_k := float(jf.get("altura")) * PX if jf.get("altura") != null else 0.0
				if alt_k > 0.2:
					_anillo_3d(m, base + Vector3(0.0, alt_k + 1.2, 0.0), 1.75, 0.14, Color(0.56, 0.92, 1.0, 0.34 * latido), 20, Vector3(0.25, _motas_t * 2.2, 0.0))
				if f in [3, 4]: # AVISA_PICADO, PICADO
					_anillo_3d(m, base, 1.85, 0.24, Color(1.0, 0.42, 0.36, 0.46 * latido), 22)
					_disco_suelo_3d(m, base, 1.75, Color(1.0, 0.50, 0.34, 0.24 * latido), Color(1.0, 0.25, 0.18, 0.0), 18)
			"corazon_meteorito.gd":
				var alt_cm := float(jf.get("altura")) * PX if jf.get("altura") != null else 2.125
				var c_cm := Vector3(pj.x * PX, alt_cm + 0.12, pj.y * PX + 0.10)
				var n_aros: int = maxi(0, 3 - int(jf.call("aro"))) if bool(jf.has_method("aro")) else 3
				for ia in n_aros:
					var inc := Vector3(0.48 + float(ia) * 0.42, _motas_t * (1.3 + float(ia) * 0.45), float(ia) * 0.6)
					_anillo_3d(m, c_cm, 1.55 + float(ia) * 0.34, 0.14, Color(1.0, 0.78, 0.36, 0.42 * latido), 24, inc)
				_halo_vertical_3d(m, c_cm, 1.25, Color(1.0, 0.88, 0.46, 0.45 * latido), Color(1.0, 0.62, 0.18, 0.0), 16)
			"kivuli_jefe.gd":
				if f in [2, 3, 4]: # EMERGE, ACECHA, AVISA
					_anillo_3d(m, base, 1.95, 0.24, Color(0.74, 0.36, 1.0, 0.38 * latido), 22)
				elif f == 5: # VOLCADO
					_halo_vertical_3d(m, base + Vector3(0.0, 1.15, 0.16), 1.45, Color(1.0, 0.90, 0.44, 0.65 * latido), Color(1.0, 0.72, 0.22, 0.0), 16)
			"mondo.gd":
				_anillo_3d(m, base, 1.25, 0.14, Color(1.0, 0.84, 0.42, 0.36 * latido), 18)
				if f == 2: # ATURDIDO
					_halo_vertical_3d(m, base + Vector3(0.0, 1.1, 0.14), 1.35, Color(1.0, 0.94, 0.56, 0.64 * latido), Color(1.0, 0.76, 0.26, 0.0), 16)
				for rm in escena.get_tree().get_nodes_in_group("reflejos_mondo"):
					if is_instance_valid(rm) and rm is Node2D:
						var pr := (rm as Node2D).global_position
						_anillo_3d(m, Vector3(pr.x * PX, 0.06, pr.y * PX), 1.05, 0.12, Color(0.86, 0.62, 1.0, 0.32 * latido), 16)
