extends RefCounted
## EDIFICIOS 3D VOLUMÉTRICOS EN HD-2D
## Convierte cada edificio / estructura del catálogo en una malla 3D con volumen real:
## muros laterales texturados con su propio material a escala 1:1 de píxel, tejados
## inclinados a dos/cuatro aguas, cúpulas y torres cilíndricas, fachadas nítidas pixel a
## pixel y sombras 3D reales sin depender de .glb externos y respetando cambios de frame
## (ruina <-> reconstruido), tintes de noche/iluminación y transparencias (Gran Árbol).

const PX := 1.0 / 16.0

const SOMBREADOR := """
shader_type spatial;
render_mode diffuse_lambert, cull_disabled;
uniform sampler2D textura : filter_nearest, source_color;
uniform sampler2D textura_normal : filter_nearest;
uniform float usar_normal = 0.0;
uniform float mat_tipo = 0.0; // 0: piedra/muro, 1: madera, 2: metal/bronce/cristal, 3: organico/arbol
uniform vec4 tinte : source_color = vec4(1.0);
uniform vec4 uv_marco = vec4(0.0, 0.0, 1.0, 1.0);

varying vec3 v_tan_vista;
varying vec3 v_bitan_vista;
varying vec3 v_norm_local;
varying float v_altura;

void vertex() {
	v_tan_vista = normalize((MODELVIEW_MATRIX * vec4(1.0, 0.0, 0.0, 0.0)).xyz);
	v_bitan_vista = normalize((MODELVIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
	v_norm_local = NORMAL;
	v_altura = VERTEX.y;
}

void fragment() {
	vec2 uv = uv_marco.xy + UV * uv_marco.zw;
	vec4 c = texture(textura, uv);
	if (c.a < 0.5) { discard; }
	if (tinte.a < 0.99) {
		ivec2 p = ivec2(FRAGCOORD.xy) & ivec2(3);
		int idx = p.x + p.y * 4;
		float bayer = float(
			(idx == 0) ? 0 : (idx == 1) ? 8 : (idx == 2) ? 2 : (idx == 3) ? 10 :
			(idx == 4) ? 12 : (idx == 5) ? 4 : (idx == 6) ? 14 : (idx == 7) ? 6 :
			(idx == 8) ? 3 : (idx == 9) ? 11 : (idx == 10) ? 1 : (idx == 11) ? 9 :
			(idx == 12) ? 15 : (idx == 13) ? 7 : (idx == 14) ? 13 : 5
		) / 16.0;
		if (tinte.a <= bayer) { discard; }
	}
	float es_metal = step(1.5, mat_tipo) * (1.0 - step(2.5, mat_tipo));
	float es_madera = step(0.5, mat_tipo) * (1.0 - step(1.5, mat_tipo));
	float es_organico = step(2.5, mat_tipo);
	float relieve = 1.0;
	if (usar_normal > 0.5) {
		vec3 n_tex = texture(textura_normal, uv).rgb * 2.0 - 1.0;
		float sx = (uv_marco.z < 0.0) ? -1.0 : 1.0;
		float f_norm = mix(0.50, 0.56, es_metal);
		NORMAL = normalize(NORMAL + (v_tan_vista * (n_tex.x * sx) - v_bitan_vista * n_tex.y) * f_norm);
		relieve = clamp(1.0 + (-n_tex.x * sx * 0.10 - n_tex.y * 0.15), 0.85, 1.16);
	}
	// Rescate sutil de detalle en mampostería oscura sin lavar negros puros de puertas/huecos
	float lum = dot(c.rgb, vec3(0.299, 0.587, 0.114));
	vec3 base_rgb = c.rgb;
	if (lum > 0.045 && lum < 0.24) {
		float rescate = smoothstep(0.045, 0.12, lum) * (1.0 - smoothstep(0.14, 0.24, lum));
		base_rgb = mix(base_rgb, base_rgb * 1.16 + vec3(0.012, 0.012, 0.016), rescate * 0.65);
	}
	// Oclusión ambiental suave junto al suelo y bisel cálido en cornisas/cubiertas
	float ao_base = mix(0.89, 1.03, clamp(v_altura * 0.34, 0.0, 1.0));
	float bisel_top = 1.0 + max(v_norm_local.y, 0.0) * mix(0.08, 0.13, es_metal);
	float filo_lat = 1.0 - abs(v_norm_local.x) * 0.04;
	vec3 col_final = base_rgb * tinte.rgb * COLOR.rgb * relieve * ao_base * bisel_top * filo_lat;
	if (es_organico > 0.5) {
		col_final *= vec3(1.02, 1.03, 0.99);
	}
	// Emisión selectiva para bocas de horno, faroles, ventanas encendidas, runas cian/ámbar y núcleos de Giza
	float e_calido = smoothstep(0.88, 0.98, c.r) * smoothstep(0.58, 0.84, c.g) * smoothstep(0.46, 0.72, c.r - c.b);
	float e_giza = smoothstep(0.74, 0.95, c.b) * smoothstep(0.50, 0.82, c.r) * smoothstep(0.26, 0.48, min(c.r, c.b) - c.g);
	float e_cian = smoothstep(0.78, 0.96, c.b) * smoothstep(0.70, 0.92, c.g) * smoothstep(0.34, 0.56, min(c.g, c.b) - c.r);
	float pulso_em = 0.90 + 0.10 * sin(TIME * 2.5 + v_altura * 1.6);
	float lum_tinte = clamp(dot(tinte.rgb, vec3(0.333)), 0.0, 1.0);
	float ganancia_noche = mix(0.72, 0.22, lum_tinte);
	float em_f = max(e_calido * 1.0, max(e_giza * 0.95, e_cian * 0.90)) * ganancia_noche * pulso_em;
	ALBEDO = col_final;
	// El sol viene de detrás: a la fachada solo le llegaba la luz ambiente (0.39) y el dibujo salía casi negro.
	// Con su propia luz, la fachada queda como está pintada y el sol sigue marcando tejados y sombras (igual en colosos_hd2d.gd)
	EMISSION = col_final * 0.86 + c.rgb * em_f;
	ROUGHNESS = mix(mix(0.84, 0.74, es_madera), 0.44, es_metal);
	SPECULAR = mix(mix(0.16, 0.20, es_madera), 0.42, es_metal);
	METALLIC = es_metal * 0.18;
}
"""

## Catálogo de geometría 3D por nombre de archivo PNG.
const CATALOGO := {
	"casa_granja.png": {
		"tipo": "hip", "x0": 26, "x1": 170, "y_alero": 76, "y_pico": 8,
		"rx0": 80, "rx1": 114, "eave_x0": 14, "eave_x1": 180, "fondo": 4.2, "alero_z": 0.20,
		"pared_rect": [30, 62, 102, 130], "techo_rect": [44, 78, 42, 68], "cerrar_techo": true,
		"extras": [["caja", 136, 154, 0, 38, -2.1, -1.2], ["frente_z", 86, 114, 24, 52, -0.35]],
	},
	"ruina_casa.png": {
		"tipo": "bloques", "frente_z": 0.04,
		"partes": [
			["caja", 2, 14, 24, 49, 0.02, -2.6, true, [2, 13, 30, 48]],
			["caja", 44, 58, 24, 49, 0.02, -2.6, true, [45, 57, 30, 48]],
			["caja", 14, 44, 28, 49, -2.15, -2.6, true, [16, 40, 32, 48]],
		],
	},
	"aldea/taller.png": {
		"tipo": "hip", "x0": 20, "x1": 124, "y_alero": 64, "y_pico": 38,
		"rx0": 42, "rx1": 102, "eave_x0": 14, "eave_x1": 130, "fondo": 3.8, "alero_z": 0.18, "cerrar_techo": true,
		"extras": [["caja", 6, 17, 26, 144, -1.8, -0.5], ["frente_z", 124, 150, 96, 144, -0.6]],
	},
	"desfiladero/taller.png": {
		"tipo": "gable", "x0": 11, "x1": 91, "y_alero": 48, "y_pico": 14, "cx": 51,
		"eave_x0": 3, "eave_x1": 99, "fondo": 3.8, "alero_z": 0.20, "pared_rect": [14, 34, 54, 96],
		"extras": [["caja", 72, 85, 5, 34, -2.0, -1.1], ["caja", 0, 26, 78, 105, -0.5, 0.08], ["frente_z", 96, 118, 12, 105, -0.5]],
	},
	"desfiladero/puerta.png": {
		"tipo": "bloques", "frente_z": 0.08,
		"partes": [
			["caja", 2, 16, 20, 83, 0.02, -1.5, true, [3, 14, 30, 78]],
			["caja", 56, 70, 20, 83, 0.02, -1.5, true, [58, 69, 30, 78]],
			["capa", 6, 66, 3, 28, -0.45, 0.88],
			["capa", 6, 66, 3, 28, -0.95, 0.76],
		],
	},
	"nucleo/puerta_triple.png": {
		"tipo": "bloques", "frente_z": 0.08,
		"partes": [
			["caja", 2, 14, 24, 83, 0.02, -1.4, true, [3, 13, 32, 78]],
			["caja", 58, 70, 24, 83, 0.02, -1.4, true, [59, 69, 32, 78]],
			["capa", 6, 66, 3, 30, -0.45, 0.88],
			["capa", 6, 66, 3, 30, -0.95, 0.76],
		],
	},
	"mirador/arco.png": {
		"tipo": "bloques", "frente_z": 0.06,
		"partes": [
			["caja", 2, 14, 26, 67, 0.02, -1.15, true, [3, 13, 30, 64]],
			["caja", 50, 62, 26, 67, 0.02, -1.15, true, [51, 61, 30, 64]],
			["capa", 4, 60, 2, 28, -0.38, 0.88],
			["capa", 4, 60, 2, 28, -0.78, 0.76],
		],
	},
	"mirador/arco_kitovu.png": {
		"tipo": "bloques", "frente_z": 0.06,
		"partes": [
			["caja", 1, 10, 20, 51, 0.02, -0.90, true, [2, 9, 24, 48]],
			["caja", 38, 47, 20, 51, 0.02, -0.90, true, [39, 46, 24, 48]],
			["capa", 3, 45, 2, 22, -0.30, 0.88],
			["capa", 3, 45, 2, 22, -0.62, 0.76],
		],
	},
	"mirador/obelisco.png": {
		"tipo": "bloques", "frente_z": 0.04,
		"partes": [
			["caja", 4, 16, 12, 59, 0.01, -0.68, true, [5, 15, 16, 56]],
			["capa", 5, 15, 2, 16, -0.22, 0.88],
			["capa", 5, 15, 2, 16, -0.44, 0.76],
		],
	},
	"jioni/casa_kesho.png": {
		"tipo": "hip", "x0": 16, "x1": 96, "y_alero": 54, "y_pico": 13,
		"rx0": 28, "rx1": 84, "eave_x0": 6, "eave_x1": 106, "fondo": 3.2, "alero_z": 0.18,
		"pared_rect": [60, 72, 74, 88], "techo_rect": [58, 74, 26, 46],
		"extras": [["caja", 73, 84, 2, 22, -2.0, -1.3]],
	},
	"jioni/casa_mto.png": {
		"tipo": "hip", "x0": 16, "x1": 96, "y_alero": 54, "y_pico": 13,
		"rx0": 28, "rx1": 84, "eave_x0": 6, "eave_x1": 106, "fondo": 3.2, "alero_z": 0.18,
		"pared_rect": [54, 64, 68, 80], "techo_rect": [30, 50, 26, 46],
		"extras": [["caja", 29, 40, 2, 22, -2.0, -1.3]],
	},
	"jioni/casa_ndoto.png": {
		"tipo": "hip", "x0": 16, "x1": 96, "y_alero": 54, "y_pico": 13,
		"rx0": 28, "rx1": 84, "eave_x0": 6, "eave_x1": 106, "fondo": 3.2, "alero_z": 0.18,
		"pared_rect": [42, 52, 84, 90], "techo_rect": [26, 38, 26, 46],
		"extras": [["caja", 71, 82, 2, 22, -2.0, -1.3]],
	},
	"jioni/casa_pazia.png": {
		"tipo": "hip", "x0": 16, "x1": 96, "y_alero": 54, "y_pico": 13,
		"rx0": 28, "rx1": 84, "eave_x0": 6, "eave_x1": 106, "fondo": 3.2, "alero_z": 0.18,
		"pared_rect": [78, 86, 82, 90], "techo_rect": [30, 48, 26, 46],
		"extras": [["caja", 27, 38, 2, 22, -2.0, -1.3]],
	},
	"jioni/casa_norte.png": {
		"tipo": "hip", "x0": 10, "x1": 78, "y_alero": 15, "y_pico": 15,
		"rx0": 7, "rx1": 81, "eave_x0": 7, "eave_x1": 81, "fondo": 3.0, "alero_z": 0.12, "cerrar_techo": true,
		"pared_rect": [14, 40, 77, 89],
		"extras": [["frente_z", 5, 83, 5, 16, 0.10], ["frente_z", 5, 83, 5, 16, -3.05]],
	},
	"jioni/casa_sur.png": {
		"tipo": "hip", "x0": 12, "x1": 92, "y_alero": 39, "y_pico": 39,
		"rx0": 9, "rx1": 95, "eave_x0": 9, "eave_x1": 95, "fondo": 3.6, "alero_z": 0.14, "cerrar_techo": true,
		"pared_rect": [44, 60, 52, 59],
		"extras": [["domo_extra", 26, 78, 40, 10, -1.8]],
	},
	"jioni/puesto.png": {
		"tipo": "puesto", "x0": 4, "x1": 56, "y_mostrador": 33,
		"y_alero": 18, "y_pico": 4, "fondo": 2.0,
	},
	"jioni/torre.png": {
		"tipo": "bloques", "frente_z": 0.06,
		"partes": [
			["caja", 16, 80, 34, 167, 0.02, -2.5, true, [20, 76, 46, 160]],
			["capa", 14, 82, 2, 36, -0.75, 0.90],
			["capa", 14, 82, 2, 36, -1.50, 0.80],
		],
	},
	"jioni/horizonte.png": {
		"tipo": "bloques", "frente_z": 0.06,
		"partes": [
			["caja", 2, 15, 26, 83, 0.02, -1.25, true, [3, 14, 30, 78]],
			["caja", 65, 78, 26, 83, 0.02, -1.25, true, [66, 77, 30, 78]],
			["capa", 4, 76, 2, 28, -0.42, 0.88],
			["capa", 4, 76, 2, 28, -0.84, 0.76],
		],
	},
	"jardin/pabellon.png": {
		"tipo": "hip", "x0": 8, "x1": 88, "y_alero": 34, "y_pico": 5,
		"rx0": 16, "rx1": 80, "eave_x0": 1, "eave_x1": 95, "fondo": 3.4, "alero_z": 0.18,
		"pared_rect": [14, 34, 38, 66], "techo_rect": [22, 74, 12, 30],
	},
	"jardin/pergola.png": {
		"tipo": "bloques", "frente_z": 0.05,
		"partes": [
			["caja", 3, 10, 18, 57, 0.02, -1.45, true, [4, 9, 24, 52]],
			["caja", 54, 61, 18, 57, 0.02, -1.45, true, [55, 60, 24, 52]],
			["capa", 1, 63, 2, 22, -0.48, 0.90],
			["capa", 1, 63, 2, 22, -0.96, 0.80],
			["capa", 1, 63, 2, 22, -1.42, 0.72],
		],
	},
	"jardin/verja.png": {
		"tipo": "bloques", "frente_z": 0.04,
		"partes": [
			["caja", 1, 5, 4, 59, 0.02, -0.42, true, [1, 4, 10, 56]],
			["caja", 15, 19, 4, 59, 0.02, -0.42, true, [15, 18, 10, 56]],
		],
	},
	"calzada/pilar.png": {
		"tipo": "bloques", "frente_z": 0.05,
		"partes": [
			["caja", 4, 36, 47, 55, 0.02, -1.10, true, [6, 34, 48, 54]],
			["caja", 10, 30, 12, 47, -0.10, -0.88, false, [12, 28, 16, 44]],
			["caja", 6, 34, 4, 12, 0.01, -1.05, true, [8, 32, 5, 11]],
		],
	},
	"desfiladero/muro.png": {
		"tipo": "bloques", "frente_z": 0.06, "solo_marco": 0,
		"partes": [
			["caja", 6, 40, 18, 43, 0.02, -0.88, true, [8, 38, 22, 41]],
			["capa", 2, 46, 4, 43, -0.32, 0.88],
			["capa", 2, 46, 4, 43, -0.62, 0.78],
		],
	},
	"desfiladero/derrumbe.png": {
		"tipo": "bloques", "frente_z": 0.06, "solo_marco": 0,
		"partes": [
			["caja", 6, 40, 18, 43, 0.02, -0.88, true, [8, 38, 22, 41]],
			["capa", 2, 46, 4, 43, -0.32, 0.88],
			["capa", 2, 46, 4, 43, -0.62, 0.78],
		],
	},
	"galerias/barricada.png": {
		"tipo": "bloques", "frente_z": 0.06, "solo_marco": 0,
		"partes": [
			["caja", 4, 44, 14, 42, 0.02, -0.85, true, [7, 40, 20, 40]],
			["capa", 2, 46, 4, 42, -0.30, 0.88],
			["capa", 2, 46, 4, 42, -0.58, 0.78],
		],
	},
	"mji_jiwe/gran_forja.png": {
		"tipo": "hip", "x0": 30, "x1": 146, "y_alero": 74, "y_pico": 28,
		"rx0": 54, "rx1": 122, "eave_x0": 24, "eave_x1": 152, "fondo": 4.2, "alero_z": 0.20,
		"pared_rect": [124, 138, 84, 100], "techo_rect": [50, 126, 41, 60],
		"extras": [["caja", 6, 36, 28, 151, -2.4, 0.12], ["caja", 140, 170, 28, 151, -2.4, 0.12],
			["frente_z", 1, 41, 20, 37, 0.18], ["frente_z", 135, 175, 20, 37, 0.18],
			["caja", 66, 110, 17, 46, -2.5, -1.5], ["frente_z", 60, 116, 5, 19, -1.4]],
	},
	"mji_jiwe/casa_jabali.png": {
		"tipo": "hip", "x0": 16, "x1": 100, "y_alero": 58, "y_pico": 20,
		"rx0": 36, "rx1": 80, "eave_x0": 6, "eave_x1": 110, "fondo": 3.2, "alero_z": 0.18,
		"pared_rect": [47, 57, 66, 77], "techo_rect": [77, 91, 39, 52],
		"extras": [["caja", 28, 41, 4, 36, -2.1, -1.2]],
	},
	"mji_jiwe/casa_kokoto.png": {
		"tipo": "hip", "x0": 16, "x1": 100, "y_alero": 58, "y_pico": 20,
		"rx0": 36, "rx1": 80, "eave_x0": 6, "eave_x1": 110, "fondo": 3.2, "alero_z": 0.18,
		"pared_rect": [49, 60, 84, 97], "techo_rect": [64, 91, 39, 52],
		"extras": [["caja", 76, 89, 4, 36, -2.1, -1.2]],
	},
	"mji_jiwe/casa_tofali.png": {
		"tipo": "hip", "x0": 16, "x1": 100, "y_alero": 58, "y_pico": 20,
		"rx0": 36, "rx1": 80, "eave_x0": 6, "eave_x1": 110, "fondo": 3.2, "alero_z": 0.18,
		"pared_rect": [46, 60, 94, 104], "techo_rect": [77, 91, 39, 52],
		"extras": [["caja", 28, 41, 4, 36, -2.1, -1.2]],
	},
	"mji_jiwe/casa_cheche.png": {
		"tipo": "hip", "x0": 16, "x1": 100, "y_alero": 58, "y_pico": 20,
		"rx0": 36, "rx1": 80, "eave_x0": 6, "eave_x1": 110, "fondo": 3.2, "alero_z": 0.18,
		"pared_rect": [70, 94, 70, 77], "techo_rect": [78, 91, 39, 52],
		"extras": [["caja", 32, 45, 4, 36, -2.1, -1.2]],
	},
	"mji_jiwe/casa_makaa.png": {
		"tipo": "hip", "x0": 16, "x1": 100, "y_alero": 58, "y_pico": 20,
		"rx0": 36, "rx1": 80, "eave_x0": 6, "eave_x1": 110, "fondo": 3.2, "alero_z": 0.18,
		"pared_rect": [58, 98, 64, 77], "techo_rect": [40, 80, 39, 52],
		"extras": [["caja", 78, 91, 4, 36, -2.1, -1.2], ["caja", 58, 68, 9, 34, -2.0, -1.4]],
	},
	"mji_jiwe/casa_bati.png": {
		"tipo": "hip", "x0": 16, "x1": 100, "y_alero": 58, "y_pico": 20,
		"rx0": 36, "rx1": 80, "eave_x0": 6, "eave_x1": 110, "fondo": 3.2, "alero_z": 0.18,
		"pared_rect": [44, 62, 97, 105], "techo_rect": [64, 91, 39, 52],
		"extras": [["caja", 76, 89, 4, 36, -2.1, -1.2], ["frente_z", 32, 68, 0, 30, -1.5]],
	},
	"mji_jiwe/casa_mlio.png": {
		"tipo": "hip", "x0": 16, "x1": 100, "y_alero": 58, "y_pico": 20,
		"rx0": 36, "rx1": 80, "eave_x0": 6, "eave_x1": 110, "fondo": 3.2, "alero_z": 0.18,
		"pared_rect": [54, 64, 95, 105], "techo_rect": [77, 91, 39, 52],
		"extras": [["caja", 26, 39, 4, 36, -2.1, -1.2], ["frente_z", 52, 68, 0, 30, -1.5]],
	},
	"mji_jiwe/casa_sauti.png": {
		"tipo": "hip", "x0": 16, "x1": 100, "y_alero": 58, "y_pico": 20,
		"rx0": 36, "rx1": 80, "eave_x0": 6, "eave_x1": 110, "fondo": 3.2, "alero_z": 0.18,
		"pared_rect": [78, 90, 68, 78], "techo_rect": [77, 91, 39, 52],
		"extras": [["caja", 78, 91, 4, 36, -2.1, -1.2]],
	},
	"mji_jiwe/taller_mwamba.png": {
		"tipo": "hip", "x0": 16, "x1": 100, "y_alero": 58, "y_pico": 20,
		"rx0": 36, "rx1": 80, "eave_x0": 6, "eave_x1": 110, "fondo": 3.2, "alero_z": 0.18,
		"pared_rect": [68, 73, 90, 104], "techo_rect": [64, 91, 39, 52],
		"extras": [["caja", 78, 91, 4, 36, -2.1, -1.2]],
	},
	"mji_jiwe/casa.png": {
		"tipo": "hip", "x0": 12, "x1": 82, "y_alero": 50, "y_pico": 19,
		"rx0": 28, "rx1": 66, "eave_x0": 4, "eave_x1": 90, "fondo": 2.8, "alero_z": 0.18,
		"pared_rect": [46, 78, 57, 66], "techo_rect": [26, 68, 32, 44],
		"extras": [["caja", 60, 71, 4, 32, -1.9, -1.1]],
	},
	"mji_jiwe/casa_doble.png": {
		"tipo": "hip", "x0": 14, "x1": 82, "y_alero": 54, "y_pico": 18,
		"rx0": 30, "rx1": 66, "eave_x0": 5, "eave_x1": 91, "fondo": 3.0, "alero_z": 0.18,
		"pared_rect": [45, 59, 64, 88], "techo_rect": [23, 44, 37, 50],
		"extras": [["caja", 28, 40, 4, 36, -2.0, -1.2]],
	},
	"mji_jiwe/mercado.png": {
		"tipo": "puesto", "x0": 8, "x1": 104, "y_mostrador": 60,
		"y_alero": 33, "y_pico": 12, "fondo": 2.8,
	},
	"mji_jiwe/verja.png": {
		"tipo": "bloques", "frente_z": 0.06,
		"partes": [
			["caja", 3, 12, 24, 63, 0.02, -0.95, true, [4, 11, 28, 60]],
			["caja", 44, 53, 24, 63, 0.02, -0.95, true, [45, 52, 28, 60]],
			["capa", 3, 53, 3, 30, -0.34, 0.88],
			["capa", 3, 53, 3, 30, -0.68, 0.78],
		],
	},
	"cocina.png": {
		"tipo": "domo", "x0": 22, "x1": 98, "y_alero": 72, "y_pico": 26,
		"fondo": 3.4, "cono": true, "crest_x0": 52, "crest_x1": 74, "crest_y": 28,
	},
	"casa_seta.png": {
		"tipo": "domo", "x0": 32, "x1": 88, "cap_x0": 6, "cap_x1": 114,
		"y_alero": 80, "y_pico": 26, "fondo": 3.8, "cono": false,
		"crest_x0": 44, "crest_x1": 76, "crest_y": 26,
	},
	"puesto.png": {
		"tipo": "puesto", "x0": 12, "x1": 104, "y_mostrador": 72,
		"y_alero": 40, "y_pico": 22, "fondo": 2.4,
	},
	"gran_arbol.png": {
		"tipo": "arbol", "x0": 48, "x1": 128, "y_copa": 112, "y_pico": 2, "fondo": 4.8,
	},
	"granero.png": {
		"tipo": "gable", "x0": 22, "x1": 101, "y_alero": 64, "y_pico": 25, "cx": 62,
		"eave_x0": 18, "eave_x1": 104, "fondo": 4.0, "alero_z": 0.18, "crest_x0": 50, "crest_x1": 74, "crest_y": 26,
	},
	"campo/molino.png": {
		"tipo": "domo", "x0": 26, "x1": 70, "cap_x0": 24, "cap_x1": 72,
		"y_alero": 56, "y_pico": 36, "fondo": 3.0, "cono": false,
		"extras": [["frente_z", 0, 96, 16, 88, 0.18]],
	},
	"casa_bata.png": {
		"tipo": "hip", "x0": 8, "x1": 96, "y_alero": 52, "y_pico": 4,
		"rx0": 42, "rx1": 56, "eave_x0": 2, "eave_x1": 98, "fondo": 3.4, "alero_z": 0.18,
	},
	"sello_raices.png": {
		"tipo": "sello", "y_alero": 52, "y_pico": 4, "fondo": 3.4, "alero_z": 0.24,
	},
	"almacen.png": {
		"tipo": "hip", "x0": 12, "x1": 118, "y_alero": 54, "y_pico": 8,
		"rx0": 24, "rx1": 102, "eave_x0": 2, "eave_x1": 128, "fondo": 4.0, "alero_z": 0.20,
		"extras": [["frente_z", 54, 74, 2, 16, -0.3]],
	},
	"casa_juncos.png": {
		"tipo": "hip", "x0": 8, "x1": 94, "y_alero": 52, "y_pico": 4,
		"rx0": 40, "rx1": 58, "eave_x0": 2, "eave_x1": 98, "fondo": 3.4, "alero_z": 0.18,
	},
	"casa_barcas.png": {
		"tipo": "hip", "x0": 12, "x1": 114, "y_alero": 56, "y_pico": 18,
		"rx0": 38, "rx1": 90, "eave_x0": 8, "eave_x1": 120, "fondo": 3.8, "alero_z": 0.20,
		"extras": [["frente_z", 50, 74, 4, 22, -0.8]],
	},
	"aprisco.png": {
		"tipo": "hip", "x0": 14, "x1": 80, "y_alero": 74, "y_pico": 42,
		"rx0": 34, "rx1": 62, "eave_x0": 8, "eave_x1": 86, "fondo": 3.4, "alero_z": 0.18,
		"extras": [["caja", 20, 34, 28, 72, -1.5, -0.7], ["frente_z", 18, 46, 0, 30, -1.1]],
	},
	"horreo.png": {
		"tipo": "hip", "x0": 20, "x1": 90, "y_alero": 52, "y_pico": 18,
		"rx0": 46, "rx1": 66, "eave_x0": 12, "eave_x1": 98, "fondo": 3.6, "alero_z": 0.18,
		"extras": [["frente_z", 44, 68, 4, 22, -1.6]],
	},
	"madriguera.png": {
		"tipo": "domo", "x0": 12, "x1": 116, "cap_x0": 12, "cap_x1": 116,
		"y_alero": 68, "y_pico": 24, "fondo": 4.0, "cono": false,
		"extras": [["caja", 72, 84, 6, 30, -2.0, -1.2], ["frente_z", 70, 94, 0, 18, -1.6]],
	},
	"palafito.png": {
		"tipo": "hip", "x0": 26, "x1": 98, "y_alero": 54, "y_pico": 22,
		"rx0": 46, "rx1": 74, "eave_x0": 20, "eave_x1": 106, "fondo": 3.4, "alero_z": 0.18,
		"extras": [["frente_z", 44, 70, 14, 30, -1.5]],
	},
	"campamento.png": {
		"tipo": "domo", "x0": 8, "x1": 82, "cap_x0": 6, "cap_x1": 84,
		"y_alero": 72, "y_pico": 20, "fondo": 3.2, "cono": true, "crest_x0": 28, "crest_x1": 56, "crest_y": 24,
	},
	"casa_nungu.png": {
		"tipo": "hip", "x0": 24, "x1": 152, "y_alero": 68, "y_pico": 30,
		"rx0": 52, "rx1": 124, "eave_x0": 12, "eave_x1": 164, "fondo": 4.4, "alero_z": 0.22,
		"extras": [["caja", 38, 50, 14, 34, -2.1, -1.3], ["domo_extra", 114, 146, 34, 6, -2.2, 24]],
	},
	"gran_archivo.png": {
		"tipo": "hip", "x0": 32, "x1": 159, "y_alero": 74, "y_pico": 74,
		"rx0": 28, "rx1": 163, "eave_x0": 26, "eave_x1": 165, "fondo": 4.8, "alero_z": 0.20, "cerrar_techo": true,
		"pared_rect": [112, 126, 98, 144],
		"extras": [["caja", 54, 137, 52, 74, -3.9, -0.9], ["domo_extra", 52, 139, 54, 14, -2.4, 52], ["frente_z", 86, 108, 0, 16, -2.4]],
	},
	"casa_kalamu.png": {
		"tipo": "hip", "x0": 12, "x1": 96, "y_alero": 76, "y_pico": 24,
		"rx0": 28, "rx1": 74, "eave_x0": 3, "eave_x1": 100, "fondo": 3.4, "alero_z": 0.18,
		"pared_rect": [14, 21, 110, 126], "techo_rect": [22, 48, 55, 71],
		"extras": [["caja", 24, 34, 5, 50, -2.2, -1.5], ["caja", 92, 124, 44, 135, -2.8, 0.12], ["cono_extra", 88, 128, 46, 6, -1.4]],
	},
	"casa_chapa.png": {
		"tipo": "hip", "x0": 16, "x1": 96, "y_alero": 60, "y_pico": 11,
		"rx0": 34, "rx1": 78, "eave_x0": 6, "eave_x1": 106, "fondo": 3.2, "alero_z": 0.18,
		"pared_rect": [48, 58, 99, 105], "techo_rect": [66, 90, 41, 56],
		"extras": [["caja", 30, 40, 5, 30, -2.0, -1.3]],
	},
	"casa_daftari.png": {
		"tipo": "hip", "x0": 16, "x1": 96, "y_alero": 60, "y_pico": 11,
		"rx0": 34, "rx1": 78, "eave_x0": 6, "eave_x1": 106, "fondo": 3.2, "alero_z": 0.18,
		"pared_rect": [26, 44, 101, 105], "techo_rect": [22, 46, 41, 56],
		"extras": [["caja", 72, 82, 5, 30, -2.0, -1.3]],
	},
	"casa_karatasi.png": {
		"tipo": "hip", "x0": 16, "x1": 96, "y_alero": 60, "y_pico": 11,
		"rx0": 34, "rx1": 78, "eave_x0": 6, "eave_x1": 106, "fondo": 3.2, "alero_z": 0.18,
		"pared_rect": [56, 66, 92, 105], "techo_rect": [22, 46, 41, 56],
		"extras": [["caja", 74, 84, 5, 30, -2.0, -1.3]],
	},
	"casa_darubini.png": {
		"tipo": "hip", "x0": 16, "x1": 96, "y_alero": 60, "y_pico": 11,
		"rx0": 34, "rx1": 78, "eave_x0": 6, "eave_x1": 106, "fondo": 3.2, "alero_z": 0.18,
		"pared_rect": [56, 63, 100, 105], "techo_rect": [66, 90, 41, 56],
		"extras": [["caja", 30, 40, 5, 30, -2.0, -1.3]],
	},
	"casa_mlinzi.png": {
		"tipo": "hip", "x0": 16, "x1": 96, "y_alero": 60, "y_pico": 11,
		"rx0": 34, "rx1": 78, "eave_x0": 6, "eave_x1": 106, "fondo": 3.2, "alero_z": 0.18,
		"pared_rect": [62, 90, 101, 105], "techo_rect": [22, 46, 41, 56],
		"extras": [["caja", 78, 88, 5, 30, -2.0, -1.3], ["caja", 43, 69, 2, 40, -1.6, -0.7]],
	},
	"casa_kurasa.png": {
		"tipo": "hip", "x0": 16, "x1": 96, "y_alero": 60, "y_pico": 11,
		"rx0": 34, "rx1": 78, "eave_x0": 6, "eave_x1": 106, "fondo": 3.2, "alero_z": 0.18,
		"pared_rect": [62, 66, 86, 104], "techo_rect": [66, 90, 41, 56],
		"extras": [["caja", 28, 38, 5, 30, -2.0, -1.3]],
	},
	"casa_muhuri.png": {
		"tipo": "hip", "x0": 16, "x1": 96, "y_alero": 60, "y_pico": 11,
		"rx0": 34, "rx1": 78, "eave_x0": 6, "eave_x1": 106, "fondo": 3.2, "alero_z": 0.18,
		"pared_rect": [26, 40, 101, 105], "techo_rect": [22, 46, 41, 56],
		"extras": [["caja", 74, 84, 5, 30, -2.0, -1.3]],
	},
	"casa_wimbo.png": {
		"tipo": "hip", "x0": 16, "x1": 96, "y_alero": 60, "y_pico": 11,
		"rx0": 34, "rx1": 78, "eave_x0": 6, "eave_x1": 106, "fondo": 3.2, "alero_z": 0.18,
		"pared_rect": [22, 40, 101, 105], "techo_rect": [66, 90, 41, 56],
		"extras": [["caja", 30, 40, 5, 30, -2.0, -1.3]],
	},
	"casa_alta.png": {
		"tipo": "hip", "x0": 14, "x1": 74, "y_alero": 52, "y_pico": 11,
		"rx0": 30, "rx1": 58, "eave_x0": 5, "eave_x1": 83, "fondo": 2.8, "alero_z": 0.18,
		"pared_rect": [15, 21, 110, 126], "techo_rect": [26, 48, 34, 48],
		"extras": [["caja", 52, 62, 5, 32, -1.8, -1.1]],
	},
	"casa_torreta.png": {
		"tipo": "hip", "x0": 28, "x1": 104, "y_alero": 66, "y_pico": 18,
		"rx0": 46, "rx1": 86, "eave_x0": 20, "eave_x1": 112, "fondo": 3.2, "alero_z": 0.18,
		"pared_rect": [36, 43, 94, 110], "techo_rect": [70, 94, 48, 62],
		"extras": [["caja", 84, 94, 5, 34, -2.0, -1.3], ["caja", 6, 34, 42, 119, -2.4, 0.12], ["cono_extra", 2, 38, 44, 6, -1.2]],
	},
	"casa_escriba.png": {
		"tipo": "gable", "x0": 10, "x1": 61, "y_alero": 46, "y_pico": 16, "cx": 36,
		"eave_x0": 5, "eave_x1": 67, "fondo": 3.2, "alero_z": 0.18, "crest_x0": 26, "crest_x1": 46, "crest_y": 17,
	},
	"taller_taa.png": {
		"tipo": "hip", "x0": 16, "x1": 96, "y_alero": 60, "y_pico": 11,
		"rx0": 34, "rx1": 78, "eave_x0": 6, "eave_x1": 106, "fondo": 3.2, "alero_z": 0.18,
		"pared_rect": [66, 90, 98, 105], "techo_rect": [22, 46, 41, 56],
		"extras": [["caja", 74, 84, 5, 30, -2.0, -1.3]],
	},
	"puesto_tinta.png": {
		"tipo": "puesto", "x0": 5, "x1": 50, "y_mostrador": 32,
		"y_alero": 19, "y_pico": 11, "fondo": 1.8,
	},
	"cupula_nyota.png": {
		"tipo": "hip", "x0": 20, "x1": 89, "y_alero": 54, "y_pico": 50,
		"rx0": 17, "rx1": 91, "eave_x0": 17, "eave_x1": 91, "fondo": 4.0, "alero_z": 0.14, "cerrar_techo": true,
		"pared_rect": [24, 52, 92, 106],
		"extras": [["domo_extra", 18, 90, 52, 16, -2.0], ["frente_z", 58, 92, 4, 34, -1.1], ["frente_z", 40, 56, 0, 16, -2.0]],
	},
	"torre.png": {
		"tipo": "domo", "x0": 8, "x1": 34, "cap_x0": 6, "cap_x1": 36,
		"y_alero": 28, "y_pico": 12, "fondo": 1.8, "cono": true,
	},
	"pozo.png": {
		"tipo": "domo", "x0": 4, "x1": 26, "cap_x0": 2, "cap_x1": 28,
		"y_alero": 10, "y_pico": 2, "fondo": 1.4, "cono": true,
		"extras": [["frente_z", 0, 30, 0, 38, 0.12]],
	},
	"monumento.png": {
		"tipo": "domo", "x0": 10, "x1": 34, "cap_x0": 16, "cap_x1": 28,
		"y_alero": 46, "y_pico": 6, "fondo": 1.6, "cono": true,
	},
	"fuente.png": {
		"tipo": "bloques",
		"partes": [
			["cil", 7, 57, 38, 47, 0.25, -1.95, true, [29, 35, 16, 30], [9, 55, 31, 45], "disco"],
			["cil", 29, 35, 16, 38, -0.67, -1.03, false, [29, 34, 18, 34]],
			["capa", 20, 48, 4, 38, -0.85, 1.0],
		],
	},
	"seccion/sello.png": {
		"tipo": "bloques", "frente_z": 0.04,
		"partes": [
			["caja", 0, 6, 4, 47, 0.02, -0.68, true, [0, 5, 8, 44]],
			["caja", 58, 64, 4, 47, 0.02, -0.68, true, [58, 63, 8, 44]],
		],
	},
	"pedestal.png": {
		"tipo": "bloques", "frente_z": 0.04,
		"partes": [
			["caja", 5, 19, 8, 15, 0.01, -0.62, true, [6, 18, 9, 13]],
			["caja", 8, 16, 15, 30, -0.06, -0.46, false, [8, 15, 16, 29]],
			["caja", 4, 20, 30, 35, 0.02, -0.72, true, [5, 19, 31, 34]],
		],
	},
	"seccion/atril.png": {
		"tipo": "bloques", "frente_z": 0.04,
		"partes": [
			["caja", 3, 13, 6, 13, 0.01, -0.45, true, [4, 12, 6, 12]],
			["caja", 6, 10, 13, 27, -0.10, -0.34, false, [4, 12, 6, 12]],
			["caja", 3, 13, 27, 30, 0.02, -0.52, true, [4, 12, 6, 12]],
		],
	},
	"estanterias/atril.png": {
		"tipo": "bloques", "frente_z": 0.04,
		"partes": [
			["caja", 7, 33, 13, 25, 0.01, -0.82, true, [10, 30, 15, 23]],
			["caja", 18, 23, 25, 38, -0.15, -0.55, false, [18, 22, 27, 37]],
			["caja", 13, 27, 38, 44, 0.02, -0.82, true, [14, 26, 39, 43]],
		],
	},
	"altar.png": {
		"tipo": "bloques", "frente_z": 0.04,
		"partes": [
			["caja", 9, 25, 20, 30, -0.02, -0.92, true, [10, 23, 21, 29]],
			["caja", 6, 28, 30, 35, 0.02, -1.08, true, [7, 27, 31, 34]],
		],
	},
	"menhir.png": {
		"tipo": "bloques", "frente_z": 0.04,
		"partes": [
			["caja", 5, 13, 12, 34, 0.01, -0.65, true, [5, 12, 16, 32]],
			["capa", 3, 15, 2, 14, -0.22, 0.88],
			["capa", 3, 15, 2, 14, -0.44, 0.76],
		],
	},
	"arco_ruinas.png": {
		"tipo": "bloques", "frente_z": 0.04,
		"partes": [
			["caja", 16, 29, 24, 83, 0.02, -1.10, true, [17, 28, 36, 76]],
			["caja", 83, 97, 34, 83, 0.02, -1.10, true, [84, 96, 40, 76]],
			["capa", 16, 94, 0, 32, -0.28, 0.88],
			["capa", 16, 94, 0, 32, -0.56, 0.78],
			["capa", 16, 94, 0, 32, -0.84, 0.68],
		],
	},
	"estatua.png": {
		"tipo": "bloques", "frente_z": 0.04,
		"partes": [
			["caja", 6, 25, 35, 39, 0.02, -0.78, true, [8, 22, 35, 39]],
			["caja", 36, 55, 35, 39, 0.02, -0.78, true, [38, 52, 35, 39]],
			["caja", 66, 85, 35, 39, 0.02, -0.78, true, [68, 82, 35, 39]],
			["capa", 4, 89, 1, 36, -0.22, 0.88],
			["capa", 4, 89, 1, 36, -0.44, 0.78],
			["capa", 4, 89, 1, 36, -0.66, 0.70],
		],
	},
	"objetos/muro.png": {
		"tipo": "bloques",
		"partes": [
			["caja", 0, 24, 1, 12, 0.02, -0.68, true, [2, 22, 3, 10], [2, 22, 3, 8]],
		],
	},
	"columna.png": {
		"tipo": "bloques",
		"partes": [
			["cil", 1, 11, 3, 30, 0.02, -0.60, true, [2, 9, 8, 26], [2, 9, 8, 16]],
		],
	},
	"kitovu/carro.png": {
		"tipo": "bloques", "frente_z": 0.05,
		"partes": [
			["caja", 5, 38, 11, 21, 0.02, -1.08, true, [8, 34, 12, 19]],
			["caja", 8, 34, 6, 12, -0.08, -0.94, true, [10, 32, 7, 11]],
			["capa", 4, 40, 14, 27, -1.10, 0.82],
		],
	},
	"kitovu/tronco.png": {
		"tipo": "bloques", "frente_z": 0.04,
		"partes": [
			["caja", 2, 32, 7, 17, 0.01, -0.68, true, [5, 29, 8, 16]],
		],
		"por_marco": {
			0: [["caja", 5, 30, 3, 8, 0.02, -0.72, true, [6, 28, 4, 8]]],
		},
	},
	"kitovu/raiz_gigante.png": {
		"tipo": "bloques", "frente_z": 0.06,
		"partes": [
			["caja", 4, 194, 8, 28, 0.02, -1.15, true, [18, 178, 10, 26]],
			["capa", 0, 200, 3, 29, -0.58, 0.88],
			["capa", 0, 200, 3, 29, -1.18, 0.76],
		],
	},
	"aldea/yunque.png": {
		"tipo": "bloques", "frente_z": 0.04,
		"partes": [
			["caja", 6, 22, 13, 19, 0.01, -0.62, true, [8, 20, 14, 18]],
			["caja", 2, 24, 6, 13, 0.02, -0.68, true, [5, 21, 7, 12]],
		],
	},
	"aldea/estatua.png": {
		"tipo": "bloques", "frente_z": 0.04,
		"partes": [
			["caja", 4, 21, 29, 37, 0.02, -0.78, true, [6, 19, 30, 36]],
			["caja", 6, 18, 12, 29, -0.04, -0.68, true, [7, 17, 14, 28]],
			["capa", 3, 22, 2, 30, -0.26, 0.90],
			["capa", 3, 22, 2, 30, -0.52, 0.80],
		],
	},
	"embarcadero/grua.png": {
		"tipo": "bloques", "frente_z": 0.06,
		"partes": [
			["caja", 4, 48, 80, 101, 0.02, -1.50, true, [8, 44, 82, 98]],
			["caja", 20, 32, 12, 82, 0.01, -1.10, true, [21, 31, 20, 76]],
			["capa", 16, 69, 7, 78, -0.35, 0.92],
			["capa", 16, 69, 7, 78, -0.72, 0.84],
			["capa", 16, 69, 7, 78, -1.08, 0.76],
		],
	},
	"gruta/altar_corteza.png": {
		"tipo": "bloques", "frente_z": 0.05,
		"partes": [
			["caja", 3, 45, 38, 50, 0.02, -1.25, true, [6, 42, 40, 49]],
			["caja", 7, 41, 22, 38, 0.01, -1.10, true, [10, 38, 24, 36]],
		],
		"por_marco": {
			0: [
				["capa", 12, 36, 5, 22, -0.35, 0.92],
				["capa", 12, 36, 5, 22, -0.70, 0.82],
			],
		},
	},
	"olvidado/brasero.png": {
		"tipo": "bloques", "frente_z": 0.04,
		"partes": [
			["caja", 5, 17, 17, 23, 0.01, -0.64, true, [6, 16, 18, 22]],
			["cil", 3, 19, 8, 17, 0.02, -0.72, true, [5, 17, 10, 16], [5, 17, 8, 12]],
		],
	},
	"raiz/paso/armario.png": {
		"tipo": "bloques", "frente_z": 0.05,
		"partes": [
			["caja", 4, 52, 2, 10, 0.03, -1.25, true, [8, 48, 3, 9]],
			["caja", 6, 50, 10, 63, 0.01, -1.18, true, [10, 46, 16, 58]],
		],
	},
	"raiz/paso/bloque.png": {
		"tipo": "bloques", "frente_z": 0.04,
		"partes": [
			["caja", 1, 27, 6, 23, 0.02, -0.95, true, [4, 24, 9, 21], [4, 24, 7, 13]],
		],
	},
	"ruinas/primer_arbol.png": {
		"tipo": "arbol", "x0": 62, "x1": 114, "y_copa": 104, "y_pico": 2, "fondo": 4.8,
	},
	"sigilia/paso/estela.png": {
		"tipo": "bloques", "frente_z": 0.04,
		"partes": [
			["caja", 2, 20, 30, 37, 0.02, -0.68, true, [4, 18, 31, 36]],
			["caja", 4, 18, 8, 30, 0.01, -0.54, true, [6, 16, 12, 28]],
			["capa", 4, 18, 5, 12, -0.26, 0.88],
		],
	},
	"sigilia/paso/puerta.png": {
		"tipo": "bloques", "frente_z": 0.06,
		"partes": [
			["caja", 10, 30, 18, 88, 0.03, -1.65, true, [12, 28, 28, 82]],
			["caja", 74, 94, 18, 88, 0.03, -1.65, true, [76, 92, 28, 82]],
			["caja", 14, 90, 4, 24, 0.04, -1.75, true, [22, 82, 8, 22]],
			["caja", 28, 76, 22, 88, -0.18, -1.55, false, [32, 72, 30, 82]],
		],
	},
	"estanterias/escalera.png": {
		"tipo": "bloques", "frente_z": 0.04,
		"partes": [
			["caja", 5, 9, 2, 75, 0.02, -0.55, true, [5, 9, 10, 68]],
			["caja", 27, 31, 2, 75, 0.02, -0.55, true, [27, 31, 10, 68]],
			["capa", 5, 31, 1, 75, -0.26, 0.88],
			["capa", 5, 31, 1, 75, -0.52, 0.78],
		],
	},
	"observatorio/telescopio.png": {
		"tipo": "bloques", "frente_z": 0.05,
		"partes": [
			["caja", 6, 27, 37, 46, 0.02, -0.88, true, [8, 25, 38, 45]],
			["cil", 12, 24, 22, 37, 0.0, -0.78, true, [13, 22, 24, 35]],
			["capa", 3, 27, 4, 28, -0.25, 0.92],
			["capa", 3, 27, 4, 28, -0.52, 0.84],
			["capa", 3, 27, 4, 28, -0.78, 0.76],
		],
	},
	"observatorio/campanas.png": {
		"tipo": "bloques", "frente_z": 0.05,
		"partes": [
			["caja", 2, 9, 8, 47, 0.02, -0.82, true, [3, 8, 12, 44]],
			["caja", 39, 46, 8, 47, 0.02, -0.82, true, [40, 45, 12, 44]],
			["caja", 2, 46, 5, 11, 0.03, -0.85, true, [6, 42, 6, 10]],
			["capa", 8, 40, 10, 42, -0.28, 0.92],
			["capa", 8, 40, 10, 42, -0.56, 0.82],
		],
	},
	"observatorio/diapason.png": {
		"tipo": "bloques", "frente_z": 0.04,
		"partes": [
			["caja", 4, 20, 36, 47, 0.02, -0.76, true, [6, 18, 38, 45]],
			["caja", 6, 10, 4, 30, 0.01, -0.52, true, [6, 10, 8, 28]],
			["caja", 14, 18, 4, 30, 0.01, -0.52, true, [14, 18, 8, 28]],
			["caja", 9, 15, 28, 36, 0.01, -0.58, false, [9, 15, 29, 35]],
		],
	},
	"observatorio/bobina.png": {
		"tipo": "bloques", "frente_z": 0.04,
		"partes": [
			["caja", 4, 20, 30, 39, 0.02, -0.78, true, [6, 18, 31, 38]],
			["cil", 5, 19, 10, 30, 0.01, -0.72, true, [6, 18, 12, 28]],
			["cil", 9, 15, 2, 10, -0.10, -0.60, true, [9, 15, 3, 9]],
		],
	},
	"desfiladero/estela.png": {
		"tipo": "bloques", "frente_z": 0.04,
		"partes": [
			["caja", 3, 21, 29, 37, 0.02, -0.72, true, [5, 19, 30, 36]],
			["caja", 5, 19, 8, 29, 0.01, -0.58, true, [6, 18, 12, 27]],
			["capa", 6, 18, 2, 10, -0.28, 0.88],
		],
	},
	"desfiladero/pilar.png": {
		"tipo": "bloques", "frente_z": 0.04,
		"partes": [
			["caja", 4, 20, 40, 51, 0.02, -0.78, true, [6, 18, 41, 49]],
			["caja", 6, 18, 8, 40, 0.01, -0.66, true, [7, 17, 14, 38]],
			["capa", 5, 19, 2, 12, -0.32, 0.88],
		],
	},
	"desfiladero/vagoneta.png": {
		"tipo": "bloques", "frente_z": 0.05,
		"partes": [],
		"por_marco": {
			0: [
				["caja", 3, 25, 8, 22, 0.02, -0.92, true, [6, 22, 10, 20]],
				["caja", 6, 22, 4, 9, -0.06, -0.84, true, [8, 20, 5, 8]],
				["capa", 4, 24, 18, 27, -0.94, 0.82],
			],
			1: [
				["caja", 5, 23, 8, 22, 0.02, -1.10, true, [7, 21, 10, 20]],
				["caja", 7, 21, 4, 9, -0.06, -1.02, true, [8, 20, 5, 8]],
				["capa", 5, 23, 18, 27, -1.12, 0.82],
			],
		},
	},
	"mji_jiwe/diapason.png": {
		"tipo": "bloques", "frente_z": 0.06,
		"partes": [
			["caja", 8, 64, 88, 115, 0.03, -1.85, true, [14, 58, 92, 112]],
			["caja", 24, 48, 64, 88, 0.01, -1.45, true, [26, 46, 68, 86]],
			["caja", 18, 30, 6, 68, 0.02, -1.35, true, [19, 29, 14, 64]],
			["caja", 42, 54, 6, 68, 0.02, -1.35, true, [43, 53, 14, 64]],
			["capa", 18, 54, 3, 88, -0.65, 0.88],
			["capa", 18, 54, 3, 88, -1.30, 0.78],
		],
	},
	"mji_jiwe/horno.png": {
		"tipo": "bloques", "frente_z": 0.05,
		"partes": [["caja", 5, 23, 32, 47, 0.02, -0.9, true, [6, 9, 40, 46]]],
	},
	"mji_jiwe/yunque.png": {
		"tipo": "bloques", "frente_z": 0.04,
		"partes": [
			["caja", 7, 16, 20, 25, 0.02, -0.5, true, [8, 14, 21, 24]],
			["caja", 5, 16, 11, 15, 0.02, -0.34, true, [13, 16, 12, 14]],
		],
	},
	"galerias/pilar.png": {
		"tipo": "bloques", "frente_z": 0.05, "solo_marco": 0,
		"partes": [
			["caja", 4, 28, 46, 59, 0.02, -1.10, true, [6, 26, 48, 57]],
			["caja", 8, 24, 14, 46, 0.01, -0.96, false, [9, 23, 18, 44]],
			["caja", 5, 27, 4, 14, 0.02, -1.08, true, [7, 25, 6, 13]],
		],
	},
	"galerias/reja.png": {
		"tipo": "bloques", "frente_z": 0.04,
		"partes": [
			["caja", 1, 6, 4, 39, 0.02, -0.58, true, [1, 5, 8, 36]],
			["caja", 22, 27, 4, 39, 0.02, -0.58, true, [22, 26, 8, 36]],
			["caja", 0, 28, 3, 9, 0.03, -0.62, true, [3, 25, 4, 8]],
		],
		"por_marco": {
			0: [["capa", 4, 24, 8, 39, -0.26, 0.88]],
		},
	},
	"galerias/geoda.png": {
		"tipo": "bloques", "frente_z": 0.04,
		"partes": [
			["caja", 3, 25, 12, 29, 0.01, -0.88, true, [5, 23, 14, 27]],
			["capa", 4, 24, 4, 22, -0.32, 0.90],
			["capa", 5, 23, 4, 22, -0.64, 0.80],
		],
	},
	"galerias/parachoques.png": {
		"tipo": "bloques", "frente_z": 0.04,
		"partes": [
			["caja", 2, 18, 6, 20, 0.02, -0.76, true, [4, 16, 8, 19]],
		],
	},
	"fundicion/bloque.png": {
		"tipo": "bloques", "frente_z": 0.04,
		"partes": [
			["caja", 2, 22, 4, 27, 0.02, -0.96, true, [4, 20, 7, 25], [4, 20, 4, 11]],
		],
	},
	"fundicion/cabrestante.png": {
		"tipo": "bloques", "frente_z": 0.05,
		"partes": [
			["caja", 2, 26, 24, 35, 0.02, -0.92, true, [4, 24, 25, 34]],
			["cil", 4, 25, 9, 24, 0.01, -0.84, true, [6, 22, 11, 22]],
		],
	},
	"fundicion/compuerta.png": {
		"tipo": "bloques", "frente_z": 0.05,
		"partes": [
			["caja", 1, 6, 2, 63, 0.02, -0.78, true, [1, 5, 10, 58]],
			["caja", 18, 23, 2, 63, 0.02, -0.78, true, [18, 22, 10, 58]],
			["caja", 0, 24, 1, 12, 0.03, -0.84, true, [3, 21, 2, 10]],
		],
		"por_marco": {
			0: [["caja", 5, 19, 12, 62, 0.0, -0.62, false, [6, 18, 16, 58]]],
		},
	},
	"aguja/estela.png": {
		"tipo": "bloques", "frente_z": 0.04,
		"partes": [
			["caja", 3, 21, 29, 37, 0.02, -0.72, true, [5, 19, 30, 36]],
			["caja", 5, 19, 8, 29, 0.01, -0.58, true, [6, 18, 12, 27]],
			["capa", 6, 18, 2, 10, -0.28, 0.88],
		],
	},
	"aguja/monolito.png": {
		"tipo": "bloques", "frente_z": 0.05,
		"partes": [
			["caja", 3, 21, 43, 55, 0.02, -0.86, true, [5, 19, 44, 54]],
			["caja", 6, 18, 10, 43, 0.01, -0.72, true, [7, 17, 14, 41]],
			["capa", 6, 18, 2, 14, -0.28, 0.90],
			["capa", 7, 17, 2, 14, -0.54, 0.80],
		],
	},
	"mirador/reloj.png": {
		"tipo": "bloques", "frente_z": 0.05,
		"partes": [
			["caja", 12, 32, 27, 37, 0.02, -1.05, true, [14, 30, 28, 36]],
			["cil", 4, 40, 12, 27, 0.01, -1.15, true, [8, 36, 14, 25], [8, 36, 12, 22]],
			["capa", 12, 33, 4, 20, -0.45, 0.90],
		],
	},
	"mirador/espejo.png": {
		"tipo": "bloques", "frente_z": 0.04,
		"partes": [
			["cil", 8, 20, 27, 37, 0.02, -0.72, true, [10, 18, 28, 36]],
			["capa", 4, 24, 3, 28, -0.22, 0.90],
			["capa", 4, 24, 3, 28, -0.44, 0.80],
		],
	},
	"dunas/vela.png": {
		"tipo": "bloques", "frente_z": 0.05,
		"partes": [
			["caja", 8, 28, 46, 59, 0.02, -0.92, true, [10, 26, 48, 57]],
			["caja", 15, 21, 4, 46, 0.01, -0.58, true, [16, 20, 10, 44]],
			["capa", 8, 34, 2, 46, -0.26, 0.90],
			["capa", 8, 34, 2, 46, -0.52, 0.80],
		],
	},
	"jardin/fuente.png": {
		"tipo": "bloques", "frente_z": 0.04,
		"partes": [
			["caja", 3, 21, 33, 43, 0.02, -0.78, true, [5, 19, 34, 42]],
			["cil", 8, 16, 21, 33, 0.0, -0.66, false, [8, 16, 22, 32]],
			["caja", 5, 19, 4, 21, 0.01, -0.74, true, [6, 18, 6, 19]],
		],
	},
	"jardin/celosia.png": {
		"tipo": "bloques", "frente_z": 0.04,
		"partes": [
			["caja", 0, 6, 8, 43, 0.02, -0.62, true, [1, 5, 12, 41]],
			["caja", 26, 32, 8, 43, 0.02, -0.62, true, [27, 31, 12, 41]],
			["caja", 0, 32, 8, 14, 0.03, -0.66, true, [4, 28, 9, 13]],
		],
		"por_marco": {
			0: [["capa", 4, 28, 12, 43, -0.28, 0.88]],
		},
	},
	"jardin/prisma.png": {
		"tipo": "bloques", "frente_z": 0.04,
		"partes": [
			["caja", 3, 19, 18, 31, 0.02, -0.68, true, [5, 17, 20, 29]],
			["cil", 6, 16, 4, 18, 0.01, -0.58, true, [7, 15, 6, 17]],
		],
	},
	"jardin/espejo.png": {
		"tipo": "bloques", "frente_z": 0.04,
		"partes": [
			["cil", 6, 20, 24, 33, 0.02, -0.68, true, [8, 18, 25, 32]],
			["capa", 2, 24, 3, 26, -0.22, 0.90],
			["capa", 2, 24, 3, 26, -0.44, 0.80],
		],
	},
	"jardin/espejo_alto.png": {
		"tipo": "bloques", "frente_z": 0.05,
		"partes": [
			["caja", 3, 21, 33, 44, 0.02, -0.82, true, [5, 19, 34, 42]],
			["caja", 5, 19, 14, 33, 0.01, -0.72, false, [6, 18, 16, 31]],
			["caja", 3, 21, 2, 14, 0.02, -0.78, true, [5, 19, 4, 13]],
		],
	},
	"horizonte/pedestal.png": {
		"tipo": "bloques", "frente_z": 0.05,
		"partes": [
			["caja", 2, 46, 25, 33, 0.02, -1.05, true, [6, 42, 26, 32]],
			["caja", 5, 43, 19, 25, 0.01, -0.95, true, [8, 40, 20, 24]],
		],
		"por_marco": {
			1: [
				["cil", 7, 16, 6, 19, 0.0, -0.76, true, [8, 15, 8, 18]],
				["cil", 19, 29, 5, 19, 0.0, -0.78, true, [20, 28, 7, 18]],
				["cil", 32, 41, 6, 19, 0.0, -0.76, true, [33, 40, 8, 18]],
			],
		},
	},
	"horizonte/pilar.png": {
		"tipo": "bloques", "frente_z": 0.04,
		"partes": [
			["caja", 2, 18, 33, 43, 0.02, -0.76, true, [4, 16, 34, 42]],
			["caja", 5, 15, 12, 33, 0.01, -0.64, false, [6, 14, 14, 31]],
			["caja", 3, 17, 4, 12, 0.02, -0.72, true, [5, 15, 5, 11]],
		],
	},
	"horizonte/contrapeso.png": {
		"tipo": "bloques", "frente_z": 0.05, "solo_marco": 0,
		"partes": [
			["caja", 3, 33, 24, 46, 0.02, -1.15, true, [6, 30, 26, 44]],
			["caja", 4, 32, 11, 24, 0.01, -1.05, true, [7, 29, 13, 23]],
			["capa", 12, 24, 0, 12, -0.45, 0.88],
		],
	},
	"horizonte/candado.png": {
		"tipo": "bloques", "frente_z": 0.05,
		"partes": [
			["caja", 3, 29, 10, 34, 0.02, -0.96, true, [6, 26, 12, 32]],
			["caja", 7, 25, 2, 10, 0.01, -0.82, true, [9, 23, 3, 9]],
		],
	},
}

var _shader: Shader
var _mallas := {}                     # "ruta|frame" -> ArrayMesh (se libera al destruir el espejo)
var _normales := {}                   # "ruta" -> Texture2D normal map o null


func limpiar() -> void:
	_mallas.clear()
	_normales.clear()
	_shader = null


func _nombre_catalogo(tex: Texture2D) -> String:
	if tex == null:
		return ""
	var ruta := tex.resource_path
	for clave: String in [
		"desfiladero/taller.png", "desfiladero/muro.png", "desfiladero/derrumbe.png", "desfiladero/puerta.png",
		"desfiladero/estela.png", "desfiladero/pilar.png", "desfiladero/vagoneta.png",
		"galerias/barricada.png", "galerias/pilar.png", "galerias/reja.png", "galerias/geoda.png", "galerias/parachoques.png",
		"fundicion/bloque.png", "fundicion/cabrestante.png", "fundicion/compuerta.png",
		"aguja/estela.png", "aguja/monolito.png", "nucleo/puerta_triple.png",
		"mirador/arco.png", "mirador/arco_kitovu.png", "mirador/obelisco.png", "mirador/reloj.png", "mirador/espejo.png",
		"jioni/casa_kesho.png", "jioni/casa_mto.png", "jioni/casa_ndoto.png", "jioni/casa_pazia.png", "jioni/casa_norte.png", "jioni/casa_sur.png",
		"jioni/puesto.png", "jioni/torre.png", "jioni/horizonte.png",
		"dunas/vela.png",
		"jardin/pabellon.png", "jardin/pergola.png", "jardin/verja.png",
		"jardin/fuente.png", "jardin/celosia.png", "jardin/prisma.png", "jardin/espejo.png", "jardin/espejo_alto.png",
		"calzada/pilar.png",
		"horizonte/pedestal.png", "horizonte/pilar.png", "horizonte/contrapeso.png", "horizonte/candado.png",
		"mji_jiwe/gran_forja.png", "mji_jiwe/casa.png", "mji_jiwe/casa_doble.png", "mji_jiwe/taller_mwamba.png",
		"mji_jiwe/casa_jabali.png", "mji_jiwe/casa_kokoto.png", "mji_jiwe/casa_tofali.png", "mji_jiwe/casa_cheche.png", "mji_jiwe/casa_makaa.png", "mji_jiwe/casa_bati.png", "mji_jiwe/casa_mlio.png", "mji_jiwe/casa_sauti.png",
		"mji_jiwe/mercado.png", "mji_jiwe/verja.png",
		"mji_jiwe/diapason.png", "mji_jiwe/horno.png", "mji_jiwe/yunque.png",
		"aldea/taller.png", "aldea/yunque.png", "objetos/muro.png", "campo/molino.png",
		"kitovu/carro.png", "kitovu/tronco.png", "kitovu/raiz_gigante.png",
		"embarcadero/grua.png", "gruta/altar_corteza.png", "olvidado/brasero.png",
		"raiz/paso/armario.png", "raiz/paso/bloque.png", "ruinas/primer_arbol.png",
		"sigilia/paso/estela.png", "sigilia/paso/puerta.png", "estanterias/escalera.png",
		"observatorio/telescopio.png", "observatorio/campanas.png", "observatorio/diapason.png", "observatorio/bobina.png",
		"seccion/atril.png", "estanterias/atril.png", "seccion/sello.png",
	]:
		if ruta.ends_with(clave):
			return clave
	if ruta.contains("/aldea/estatua_"):
		return "aldea/estatua.png"
	if ruta.contains("/desfiladero/") or ruta.contains("/mji_jiwe/") or ruta.contains("/galerias/") or ruta.contains("/fundicion/") or ruta.contains("/aguja/") or ruta.contains("/nucleo/") or ruta.contains("/mirador/") or ruta.contains("/jioni/") or ruta.contains("/dunas/") or ruta.contains("/jardin/") or ruta.contains("/calzada/") or ruta.contains("/horizonte/"):
		return ""
	var archivo := ruta.get_file()
	if archivo == "fuente_dorada.png":
		return "fuente.png"
	return archivo if CATALOGO.has(archivo) else ""


func nombre_catalogo(n: Node2D) -> String:
	if not (n is Sprite2D):
		return ""
	return _nombre_catalogo(_textura_base((n as Sprite2D).texture))


func crear_gemelo() -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.layers = 3
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	var mat := ShaderMaterial.new()
	if _shader == null:
		_shader = Shader.new()
		_shader.code = SOMBREADOR
	mat.shader = _shader
	mi.material_override = mat
	return mi


func copiar(n: Node2D, mi: MeshInstance3D, ancla: Node2D, z: int, visible: bool, pos_suelo: Vector3, tinte: Color) -> void:
	mi.visible = visible
	if not visible:
		return
	var s := n as Sprite2D
	var tex := _textura_base(s.texture)
	if tex == null:
		mi.visible = false
		return
	var archivo := _nombre_catalogo(tex)
	if archivo.is_empty():
		mi.visible = false
		return
	var hf := maxi(s.hframes, 1)
	var vf := maxi(s.vframes, 1)
	var marco := mini(s.frame, hf * vf - 1)
	var fw := float(tex.get_width()) / float(hf)
	var fh := float(tex.get_height()) / float(vf)
	var clave := "%s|%d" % [tex.resource_path, marco]
	if not _mallas.has(clave):
		_mallas[clave] = _construir_malla(tex, archivo, marco, hf, int(fw), int(fh))
	mi.mesh = _mallas[clave]
	var col := marco % hf
	var fila := marco / hf
	var mat := mi.material_override as ShaderMaterial
	mat.set_shader_parameter("textura", tex)
	var tex_n := _textura_normal(s.texture, tex)
	mat.set_shader_parameter("usar_normal", 1.0 if tex_n != null else 0.0)
	if tex_n != null:
		mat.set_shader_parameter("textura_normal", tex_n)
	mat.set_shader_parameter("mat_tipo", _tipo_material(archivo))
	mat.set_shader_parameter("tinte", n.modulate * n.self_modulate * tinte)
	mat.set_shader_parameter("uv_marco", Vector4(float(col) / float(hf), float(fila) / float(vf), 1.0 / float(hf), 1.0 / float(vf)))
	var escala := n.global_scale
	# (del revés se da la vuelta a la malla entera, no solo al dibujo: torres y chimeneas van en su sitio)
	mi.scale = Vector3(-escala.x if s.flip_h else escala.x, escala.y, maxf(escala.x, 1.0))
	mi.rotation = Vector3(0.0, 0.0, -n.global_rotation) if absf(n.global_rotation) > 0.001 else Vector3.ZERO
	var sube: Vector2 = n.global_position - ancla.global_position
	var dx_origen := (s.offset.x if s.centered else s.offset.x + fw * 0.5)
	var dy_origen := (s.offset.y + fh * 0.5 if s.centered else s.offset.y + fh)
	var orden := z * 0.008 + _orden_en_ancla(n, ancla)
	mi.position = pos_suelo + Vector3((sube.x + dx_origen) * PX, (-sube.y - dy_origen) * PX, orden)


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


static func _textura_base(tex: Texture2D) -> Texture2D:
	if tex is CanvasTexture:
		return (tex as CanvasTexture).diffuse_texture
	return tex


static func _tipo_material(archivo: String) -> float:
	if archivo in ["gran_arbol.png", "ruinas/primer_arbol.png", "kitovu/raiz_gigante.png", "kitovu/tronco.png", "casa_seta.png", "sello_raices.png", "gruta/altar_corteza.png"]:
		return 3.0
	if archivo.ends_with("yunque.png") or archivo.ends_with("diapason.png") or archivo.ends_with("espejo.png") or archivo.ends_with("espejo_alto.png") or archivo in [
		"observatorio/telescopio.png", "observatorio/campanas.png", "observatorio/bobina.png",
		"desfiladero/vagoneta.png", "mji_jiwe/horno.png", "galerias/reja.png", "galerias/parachoques.png",
		"fundicion/bloque.png", "fundicion/cabrestante.png", "fundicion/compuerta.png",
		"mirador/reloj.png", "jardin/prisma.png", "horizonte/pilar.png", "horizonte/candado.png",
	]:
		return 2.0
	if archivo.ends_with("puesto.png") or archivo in [
		"kitovu/carro.png", "embarcadero/grua.png", "raiz/paso/armario.png", "estanterias/escalera.png",
		"granero.png", "casa_barcas.png", "palafito.png", "horreo.png", "puesto_tinta.png",
		"jardin/pergola.png", "jardin/celosia.png", "dunas/vela.png", "seccion/atril.png", "estanterias/atril.png",
	]:
		return 1.0
	return 0.0


func _textura_normal(s_tex: Texture2D, base_tex: Texture2D) -> Texture2D:
	if s_tex is CanvasTexture and (s_tex as CanvasTexture).normal_texture != null:
		return (s_tex as CanvasTexture).normal_texture
	if base_tex == null or base_tex.resource_path.is_empty():
		return null
	var ruta := base_tex.resource_path
	if _normales.has(ruta):
		return _normales[ruta] as Texture2D
	var ruta_n := ruta.trim_suffix(".png") + "_n.png"
	var tn: Texture2D = load(ruta_n) as Texture2D if ResourceLoader.exists(ruta_n) else null
	_normales[ruta] = tn
	return tn


static func _p(px: float, py: float, z: float, fw: int, fh: int) -> Vector3:
	return Vector3((px - float(fw) * 0.5) * PX, (float(fh) - py) * PX, z)


static func _uv(px: float, py: float, fw: int, fh: int) -> Vector2:
	return Vector2(clampf(px / float(fw), 0.0, 1.0), clampf(py / float(fh), 0.0, 1.0))


static func _quad(st: SurfaceTool, p0: Vector3, p1: Vector3, p2: Vector3, p3: Vector3,
		u0: Vector2, u1: Vector2, u2: Vector2, u3: Vector2, col: Color) -> void:
	var n := (p1 - p0).cross(p3 - p0)
	n = n.normalized() if n.length_squared() >= 1e-8 else Vector3.UP
	st.set_color(col)
	st.set_normal(n)
	for pair in [[p0, u0], [p1, u1], [p2, u2], [p0, u0], [p2, u2], [p3, u3]]:
		st.set_uv(pair[1])
		st.add_vertex(pair[0])


static func _tri(st: SurfaceTool, p0: Vector3, p1: Vector3, p2: Vector3,
		u0: Vector2, u1: Vector2, u2: Vector2, col: Color) -> void:
	var n := (p1 - p0).cross(p2 - p0)
	n = n.normalized() if n.length_squared() >= 1e-8 else Vector3.UP
	st.set_color(col)
	st.set_normal(n)
	for pair in [[p0, u0], [p1, u1], [p2, u2]]:
		st.set_uv(pair[1])
		st.add_vertex(pair[0])


## Subdivide un quad en azulejos espejados (ping-pong) a escala 1:1 de píxel para no estirar la textura
static func _quad_tiling(st: SurfaceTool, p0: Vector3, p1: Vector3, p2: Vector3, p3: Vector3,
		m: Rect2, fw: int, fh: int, col: Color) -> void:
	var sw := maxf(m.size.x * float(fw), 4.0)
	var sh := maxf(m.size.y * float(fh), 4.0)
	var nx := clampi(roundi((p0.distance_to(p1) / PX) / sw), 1, 10)
	var ny := clampi(roundi((p0.distance_to(p3) / PX) / sh), 1, 10)
	var u0 := m.position.x
	var u1 := m.end.x
	var v0 := m.position.y
	var v1 := m.end.y
	for ix in nx:
		var sx0 := float(ix) / float(nx)
		var sx1 := float(ix + 1) / float(nx)
		var ua := u0 if (ix % 2 == 0) else u1
		var ub := u1 if (ix % 2 == 0) else u0
		for iy in ny:
			var sy0 := float(iy) / float(ny)
			var sy1 := float(iy + 1) / float(ny)
			var va := v1 if (iy % 2 == 0) else v0
			var vb := v0 if (iy % 2 == 0) else v1
			var q0 := p0.lerp(p1, sx0).lerp(p3.lerp(p2, sx0), sy0)
			var q1 := p0.lerp(p1, sx1).lerp(p3.lerp(p2, sx1), sy0)
			var q2 := p0.lerp(p1, sx1).lerp(p3.lerp(p2, sx1), sy1)
			var q3 := p0.lerp(p1, sx0).lerp(p3.lerp(p2, sx0), sy1)
			_quad(st, q0, q1, q2, q3, Vector2(ua, va), Vector2(ub, va), Vector2(ub, vb), Vector2(ua, vb), col)


## Triángulo texturado con azulejos 1:1 (subdivide en franjas horizontales y azulejos horizontales)
static func _tri_tiling(st: SurfaceTool, p0: Vector3, p1: Vector3, apex: Vector3,
		m: Rect2, fw: int, fh: int, col: Color) -> void:
	var n_filas := clampi(roundi((p0.distance_to(apex) / PX) / maxf(m.size.y * float(fh), 6.0)), 2, 6)
	var sw := maxf(m.size.x * float(fw), 4.0)
	var u0 := m.position.x
	var u1 := m.end.x
	var v0 := m.position.y
	var v1 := m.end.y
	for r in n_filas:
		var t0 := float(r) / float(n_filas)
		var t1 := float(r + 1) / float(n_filas)
		var l0 := p0.lerp(apex, t0)
		var r0 := p1.lerp(apex, t0)
		var l1 := p0.lerp(apex, t1)
		var r1 := p1.lerp(apex, t1)
		var va := v1 if (r % 2 == 0) else v0
		var vb := v0 if (r % 2 == 0) else v1
		if r == n_filas - 1:
			_tri(st, l0, r0, apex, Vector2(u0, va), Vector2(u1, va), Vector2((u0 + u1) * 0.5, vb), col)
		else:
			var nx := clampi(roundi((l0.distance_to(r0) / PX) / sw), 1, 8)
			for ix in nx:
				var sx0 := float(ix) / float(nx)
				var sx1 := float(ix + 1) / float(nx)
				var ua := u0 if (ix % 2 == 0) else u1
				var ub := u1 if (ix % 2 == 0) else u0
				_quad(st, l0.lerp(r0, sx0), l0.lerp(r0, sx1), l1.lerp(r1, sx1), l1.lerp(r1, sx0),
					Vector2(ua, va), Vector2(ub, va), Vector2(ub, vb), Vector2(ua, vb), col)


static func _caja_texturada(st: SurfaceTool, x0: float, x1: float, y_top: float, y_bot: float,
		z_frente: float, z_fondo: float, fw: int, fh: int, m_pared: Rect2, m_top: Rect2,
		frente_original := true) -> void:
	var bl_f := _p(x0, y_bot, z_frente, fw, fh)
	var br_f := _p(x1, y_bot, z_frente, fw, fh)
	var tr_f := _p(x1, y_top, z_frente, fw, fh)
	var tl_f := _p(x0, y_top, z_frente, fw, fh)
	var bl_b := _p(x0, y_bot, z_fondo, fw, fh)
	var br_b := _p(x1, y_bot, z_fondo, fw, fh)
	var tr_b := _p(x1, y_top, z_fondo, fw, fh)
	var tl_b := _p(x0, y_top, z_fondo, fw, fh)
	if frente_original:
		_quad(st, bl_f, br_f, tr_f, tl_f,
			_uv(x0, y_bot, fw, fh), _uv(x1, y_bot, fw, fh), _uv(x1, y_top, fw, fh), _uv(x0, y_top, fw, fh), Color(1.0, 1.0, 1.0))
	else:
		_quad_tiling(st, bl_f, br_f, tr_f, tl_f, m_pared, fw, fh, Color(0.95, 0.95, 0.95))
	_quad_tiling(st, bl_b, bl_f, tl_f, tl_b, m_pared, fw, fh, Color(0.90, 0.91, 0.94))
	_quad_tiling(st, br_f, br_b, tr_b, tr_f, m_pared, fw, fh, Color(0.80, 0.82, 0.87))
	_quad_tiling(st, br_b, bl_b, tl_b, tr_b, m_pared, fw, fh, Color(0.78, 0.80, 0.85))
	if m_top.size.x > 0.0:
		_quad_tiling(st, tl_f, tr_f, tr_b, tl_b, m_top, fw, fh, Color(0.92, 0.91, 0.89))


## Comprueba si una rejilla interior de puntos de la región UV cae sobre píxeles opacos de este frame
static func _quad_opaco(img: Image, xoff: int, yoff: int, fw: int, fh: int,
		u0: Vector2, u1: Vector2, u2: Vector2, u3: Vector2) -> bool:
	if img == null:
		return true
	for iy in 4:
		var fy := float(iy) / 3.0
		var ua := u0.lerp(u3, fy)
		var ub := u1.lerp(u2, fy)
		for ix in 4:
			var fx := float(ix) / 3.0
			var u := ua.lerp(ub, fx)
			var px := xoff + clampi(roundi(u.x * float(fw)), 0, fw - 1)
			var py := yoff + clampi(roundi(u.y * float(fh)), 0, fh - 1)
			if img.get_pixel(px, py).a < 0.85:
				return false
	return true


## Busca una muestra 100% opaca dentro del rectángulo de píxeles dado (reduce tamaño hasta hallar algo sólido)
static func _muestra(img: Image, xoff: int, col_i: int, fw: int, fh: int,
		rx0: int, rx1: int, ry0: int, ry1: int) -> Rect2:
	var x0 := clampi(mini(rx0, rx1), 1, maxi(2, fw - 2))
	var x1 := clampi(maxi(rx0, rx1), mini(x0 + 1, fw - 1), fw - 1)
	var y0 := clampi(mini(ry0, ry1), 1, maxi(2, fh - 2))
	var y1 := clampi(maxi(ry0, ry1), mini(y0 + 1, fh - 1), fh - 1)
	var mejor := Rect2(float(x0) / fw, float(y0) / fh, clampf(4.0 / fw, 0.01, 0.2), clampf(4.0 / fh, 0.01, 0.2))
	if img == null:
		return mejor
	var cajas := [[x0, x1, y0, y1], [1, fw - 2, maxi(1, fh / 3), fh - 2]]
	for caja: Array in cajas:
		var cx0: int = caja[0]; var cx1: int = caja[1]; var cy0: int = caja[2]; var cy1: int = caja[3]
		for tam: int in [12, 6, 3, 1]:
			var w_muestra := mini(tam, maxi(1, cx1 - cx0))
			var h_muestra := mini(tam + 2 if tam >= 6 else tam, maxi(1, cy1 - cy0))
			var step_x := maxi(1, (cx1 - cx0) / 8)
			var step_y := maxi(1, (cy1 - cy0) / 8)
			var mejor_score := -1e9
			var encontrado := false
			for sx in range(cx0, maxi(cx0 + 1, cx1 - w_muestra + 1), step_x):
				for sy in range(cy0, maxi(cy0 + 1, cy1 - h_muestra + 1), step_y):
					var opacos := 0
					var total := 0
					var lum_luz := 0.0
					for dx in w_muestra:
						for dy in h_muestra:
							var px_x := xoff + sx + dx
							var px_y := col_i * fh + sy + dy
							if px_x < 0 or px_y < 0 or px_x >= img.get_width() or px_y >= img.get_height():
								continue
							var c := img.get_pixel(px_x, px_y)
							total += 1
							if c.a >= 0.88:
								opacos += 1
								if c.r > 0.85 and c.g > 0.72 and c.b < 0.45:
									lum_luz += 2.0
								elif c.get_luminance() < 0.07:
									lum_luz += 0.8
					if total == 0 or opacos < total:
						continue
					var score := float(opacos) * 10.0 - lum_luz * 4.0
					if score > mejor_score:
						mejor_score = score
						mejor = Rect2(float(sx) / fw, float(sy) / fh, float(w_muestra) / fw, float(h_muestra) / fh)
						encontrado = true
			if encontrado:
				return mejor
	return mejor


static func _fila_opaca(img: Image, xoff: int, y_off: int, fw: int, y: int, hint_x0: int, hint_x1: int) -> Vector2i:
	if img == null or y < 0 or y_off + y >= img.get_height():
		return Vector2i(hint_x0, hint_x1)
	var ax0 := fw
	var ax1 := -1
	var lo := maxi(0, hint_x0 - 8)
	var hi := mini(fw - 1, hint_x1 + 8)
	for x in range(lo, hi + 1):
		if img.get_pixel(xoff + x, y_off + y).a > 0.65:
			if x < ax0: ax0 = x
			if x > ax1: ax1 = x
	if ax1 <= ax0 + 2:
		return Vector2i(hint_x0, hint_x1)
	return Vector2i(ax0, ax1)


func _construir_malla(tex: Texture2D, archivo: String, marco: int, hf: int, fw: int, fh: int) -> ArrayMesh:
	var cfg: Dictionary = CATALOGO.get(archivo, {})
	var img := tex.get_image()
	var col_i := marco / hf
	var row_i := marco % hf
	var xoff := row_i * fw
	var yoff := col_i * fh

	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)

	match String(cfg.get("tipo", "frente")):
		"sello":
			_construir_sello(st, cfg, fw, fh)
		"hip":
			_construir_hip(st, img, cfg, xoff, yoff, fw, fh)
		"gable":
			_construir_gable(st, img, cfg, xoff, yoff, fw, fh)
		"domo":
			_construir_domo(st, img, cfg, xoff, yoff, fw, fh)
		"puesto":
			_construir_puesto(st, img, cfg, xoff, yoff, fw, fh)
		"arbol":
			_construir_arbol(st, img, cfg, xoff, yoff, fw, fh)
		"bloques":
			_construir_bloques(st, img, cfg, marco, xoff, yoff, fw, fh)

	return st.commit()


static func _construir_bloques(st: SurfaceTool, img: Image, cfg: Dictionary, marco: int, xoff: int, yoff: int, fw: int, fh: int) -> void:
	var tiene_frente := cfg.has("frente_z")
	if tiene_frente:
		var fz := float(cfg["frente_z"])
		_quad(st,
			_p(0, fh, fz, fw, fh), _p(fw, fh, fz, fw, fh),
			_p(fw, 0, fz, fw, fh), _p(0, 0, fz, fw, fh),
			_uv(0, fh, fw, fh), _uv(fw, fh, fw, fh), _uv(fw, 0, fw, fh), _uv(0, 0, fw, fh), Color.WHITE)
	if int(cfg.get("solo_marco", -1)) == 0 and (xoff > 0 or yoff > 0):
		return
	var col_i := yoff / fh
	var partes: Array = (cfg.get("partes", []) as Array).duplicate()
	var pm: Dictionary = cfg.get("por_marco", {})
	if pm.has(marco):
		partes.append_array(pm[marco] as Array)
	for parte_v: Variant in partes:
		var p := parte_v as Array
		var kind := String(p[0])
		if kind == "capa":
			var x0 := float(p[1]); var x1 := float(p[2]); var y0 := float(p[3]); var y1 := float(p[4])
			var z := float(p[5]); var s := float(p[6])
			_quad(st,
				_p(x0, y1, z, fw, fh), _p(x1, y1, z, fw, fh), _p(x1, y0, z, fw, fh), _p(x0, y0, z, fw, fh),
				_uv(x0, y1, fw, fh), _uv(x1, y1, fw, fh), _uv(x1, y0, fw, fh), _uv(x0, y0, fw, fh), Color(s, s, s))
			continue
		var x0 := float(p[1]); var x1 := float(p[2]); var y0 := float(p[3]); var y1 := float(p[4])
		var zf := float(p[5]); var zb := float(p[6]); var con_top := bool(p[7])
		var mr: Array = p[8] if p.size() > 8 else [int(x0) + 1, int(x1) - 1, int(y0) + 2, int(y1) - 2]
		var m_pared := _muestra(img, xoff, col_i, fw, fh, int(mr[0]), int(mr[1]), int(mr[2]), int(mr[3]))
		var m_top := Rect2()
		if con_top:
			if p.size() > 9:
				var tr_rect: Array = p[9]
				m_top = _muestra(img, xoff, col_i, fw, fh, int(tr_rect[0]), int(tr_rect[1]), int(tr_rect[2]), int(tr_rect[3]))
			else:
				m_top = m_pared
		if kind == "caja":
			_caja_texturada(st, x0, x1, y0, y1, zf, zb, fw, fh, m_pared, m_top, not tiene_frente)
		elif kind == "cil":
			var cx_m := ((x0 + x1) * 0.5 - float(fw) * 0.5) * PX
			var rx := maxf((x1 - x0) * 0.5 * PX, 0.12)
			var rz := maxf((zf - zb) * 0.5, 0.12)
			var zc := (zf + zb) * 0.5
			var y_bot_m := (float(fh) - y1) * PX
			var y_top_m := (float(fh) - y0) * PX
			var segs := 12
			var centro := Vector3(cx_m, y_top_m, zc)
			var disco := p.size() > 10 and String(p[10]) == "disco"
			var td_rect: Array = p[9] if p.size() > 9 else []
			for i in segs:
				var a0 := -PI + TAU * float(i) / float(segs)
				var a1 := -PI + TAU * float(i + 1) / float(segs)
				var b0 := Vector3(cx_m + sin(a0) * rx, y_bot_m, zc + cos(a0) * rz)
				var b1 := Vector3(cx_m + sin(a1) * rx, y_bot_m, zc + cos(a1) * rz)
				var t1 := Vector3(b1.x, y_top_m, b1.z)
				var t0 := Vector3(b0.x, y_top_m, b0.z)
				var am := (a0 + a1) * 0.5
				var sombra := 0.76 + 0.24 * clampf(cos(am), 0.0, 1.0)
				if cos(am) >= 0.0 and not disco:
					var px_s0 := lerpf(x0, x1, (sin(a0) + 1.0) * 0.5)
					var px_s1 := lerpf(x0, x1, (sin(a1) + 1.0) * 0.5)
					_quad(st, b0, b1, t1, t0,
						_uv(px_s0, y1, fw, fh), _uv(px_s1, y1, fw, fh),
						_uv(px_s1, y0, fw, fh), _uv(px_s0, y0, fw, fh),
						Color(sombra, sombra, sombra))
				else:
					_quad_tiling(st, b0, b1, t1, t0, m_pared, fw, fh, Color(sombra * 0.9, sombra * 0.92, sombra * 0.96))
				if con_top:
					if disco and td_rect.size() == 4:
						var ucx := (float(td_rect[0]) + float(td_rect[1])) * 0.5
						var ucy := (float(td_rect[2]) + float(td_rect[3])) * 0.5
						var urx := (float(td_rect[1]) - float(td_rect[0])) * 0.5
						var ury := (float(td_rect[3]) - float(td_rect[2])) * 0.5
						_tri(st, t1, t0, centro,
							_uv(ucx + sin(a1) * urx, ucy + cos(a1) * ury, fw, fh),
							_uv(ucx + sin(a0) * urx, ucy + cos(a0) * ury, fw, fh),
							_uv(ucx, ucy, fw, fh), Color(1.0, 1.0, 1.0))
					else:
						_tri_tiling(st, t1, t0, centro, m_top, fw, fh, Color(0.92, 0.92, 0.94))


static func _construir_sello(st: SurfaceTool, cfg: Dictionary, fw: int, fh: int) -> void:
	# Sigue exactamente el perfil pared + tejado de casa_bata por delante (+0.05 m)
	var y_alero := float(cfg["y_alero"])
	var y_pico := float(cfg["y_pico"])
	var fondo := float(cfg["fondo"])
	var oh_z := float(cfg["alero_z"])
	var y_alero_m := (float(fh) - y_alero) * PX
	var y_pico_m := y_alero_m + (y_alero - y_pico) * PX * 0.74
	var z_pico := -fondo * 0.48 + 0.05
	_quad(st,
		_p(0, fh, 0.06, fw, fh), _p(fw, fh, 0.06, fw, fh),
		_p(fw, y_alero, 0.06, fw, fh), _p(0, y_alero, 0.06, fw, fh),
		_uv(0, fh, fw, fh), _uv(fw, fh, fw, fh), _uv(fw, y_alero, fw, fh), _uv(0, y_alero, fw, fh), Color.WHITE)
	_quad(st,
		Vector3(-fw * 0.5 * PX, y_alero_m, oh_z), Vector3(fw * 0.5 * PX, y_alero_m, oh_z),
		Vector3(fw * 0.5 * PX, y_pico_m, z_pico), Vector3(-fw * 0.5 * PX, y_pico_m, z_pico),
		_uv(0, y_alero, fw, fh), _uv(fw, y_alero, fw, fh), _uv(fw, y_pico, fw, fh), _uv(0, y_pico, fw, fh), Color.WHITE)


static func _construir_hip(st: SurfaceTool, img: Image, cfg: Dictionary, xoff: int, yoff: int, fw: int, fh: int) -> void:
	var x0 := float(cfg["x0"])
	var x1 := float(cfg["x1"])
	var y_alero := float(cfg["y_alero"])
	var y_pico := float(cfg["y_pico"])
	var rx0 := float(cfg.get("rx0", lerpf(x0, x1, 0.25)))
	var rx1 := float(cfg.get("rx1", lerpf(x0, x1, 0.75)))
	var ex0 := float(cfg.get("eave_x0", x0))
	var ex1 := float(cfg.get("eave_x1", x1))
	var fondo := float(cfg.get("fondo", 3.6))
	var oh_z := float(cfg.get("alero_z", 0.20))

	# Fachada inferior completa (0..fw, y_alero..fh) para conservar porche, corral, barriles intactos
	_quad(st,
		_p(0, fh, 0.02, fw, fh), _p(fw, fh, 0.02, fw, fh),
		_p(fw, y_alero, 0.02, fw, fh), _p(0, y_alero, 0.02, fw, fh),
		_uv(0, fh, fw, fh), _uv(fw, fh, fw, fh), _uv(fw, y_alero, fw, fh), _uv(0, y_alero, fw, fh), Color.WHITE)

	var rect_pared: Array = cfg.get("pared_rect", [])
	var m_pared := _muestra(img, xoff, yoff / fh, fw, fh, int(rect_pared[0]), int(rect_pared[1]), int(rect_pared[2]), int(rect_pared[3])) if rect_pared.size() == 4 else _muestra(img, xoff, yoff / fh, fw, fh, int(x0) + 2, int(x0) + 18, int(y_alero) + 4, fh - 6)
	var rect_techo: Array = cfg.get("techo_rect", [])
	var m_techo := _muestra(img, xoff, yoff / fh, fw, fh, int(rect_techo[0]), int(rect_techo[1]), int(rect_techo[2]), int(rect_techo[3])) if rect_techo.size() == 4 else _muestra(img, xoff, yoff / fh, fw, fh, int(rx0), int(rx1), int(lerpf(y_pico, y_alero, 0.35)), int(y_alero) - 3)
	var m_tapa := m_techo if bool(cfg.get("cerrar_techo", false)) else m_pared
	if bool(cfg.get("cerrar_techo", false)):
		m_tapa = m_pared if rect_pared.size() == 4 else _muestra(img, xoff, yoff / fh, fw, fh, int(x0) + 8, int(x1) - 8, int(y_alero) + 6, fh - 16)
	_caja_texturada(st, x0, x1, y_alero, fh, 0.0, -fondo, fw, fh, m_pared, m_tapa, false)

	var y_alero_m := _p(0, y_alero, 0.0, fw, fh).y
	var y_pico_m := y_alero_m + (y_alero - y_pico) * PX * 0.74
	var z_frente := oh_z
	var z_pico := -fondo * 0.48
	var z_atras := -fondo - oh_z * 0.75

	# Alero inferior
	_quad_tiling(st,
		_p(ex0, y_alero, 0.0, fw, fh), _p(ex1, y_alero, 0.0, fw, fh),
		_p(ex1, y_alero, z_frente, fw, fh), _p(ex0, y_alero, z_frente, fw, fh),
		m_techo, fw, fh, Color(0.65, 0.64, 0.66))

	if y_alero - y_pico > 6.0:
		var pasos := 5
		var cols_uv := 4
		for k in pasos:
			var t0 := float(k) / float(pasos)
			var t1 := float(k + 1) / float(pasos)
			var py0 := lerpf(y_alero, y_pico, t0)
			var py1 := lerpf(y_alero, y_pico, t1)
			var lx0 := lerpf(ex0, rx0, t0)
			var lx1 := lerpf(ex0, rx0, t1)
			var px0 := lerpf(ex1, rx1, t0)
			var px1 := lerpf(ex1, rx1, t1)
			var wy0 := lerpf(y_alero_m, y_pico_m, t0)
			var wy1 := lerpf(y_alero_m, y_pico_m, t1)
			var wz0 := lerpf(z_frente, z_pico, t0)
			var wz1 := lerpf(z_frente, z_pico, t1)
			for c in cols_uv:
				var s0 := float(c) / float(cols_uv)
				var s1 := float(c + 1) / float(cols_uv)
				var ax0 := lerpf(lx0, px0, s0)
				var ax1 := lerpf(lx0, px0, s1)
				var bx0 := lerpf(lx1, px1, s0)
				var bx1 := lerpf(lx1, px1, s1)
				var bl := Vector3((ax0 - fw * 0.5) * PX, wy0, wz0)
				var br := Vector3((ax1 - fw * 0.5) * PX, wy0, wz0)
				var tr := Vector3((bx1 - fw * 0.5) * PX, wy1, wz1)
				var tl := Vector3((bx0 - fw * 0.5) * PX, wy1, wz1)
				var u0 := _uv(ax0, py0, fw, fh)
				var u1 := _uv(ax1, py0, fw, fh)
				var u2 := _uv(bx1, py1, fw, fh)
				var u3 := _uv(bx0, py1, fw, fh)
				if _quad_opaco(img, xoff, yoff, fw, fh, u0, u1, u2, u3):
					_quad(st, bl, br, tr, tl, u0, u1, u2, u3, Color(1.02, 1.01, 0.99))
				else:
					_quad_tiling(st, bl, br, tr, tl, m_techo, fw, fh, Color(0.95, 0.94, 0.92))

		var b_tl := Vector3((rx0 - fw * 0.5) * PX, y_pico_m, z_pico)
		var b_tr := Vector3((rx1 - fw * 0.5) * PX, y_pico_m, z_pico)
		var b_bl := Vector3((ex0 - fw * 0.5) * PX, y_alero_m, z_atras)
		var b_br := Vector3((ex1 - fw * 0.5) * PX, y_alero_m, z_atras)
		_quad_tiling(st, b_br, b_bl, b_tl, b_tr, m_techo, fw, fh, Color(0.80, 0.82, 0.86))

		# Limas / faldones laterales triangulares con azulejos 1:1 de píxel (cero estiramiento, unidos sin huecos)
		var f_bl := Vector3((ex0 - fw * 0.5) * PX, y_alero_m, z_frente)
		var f_br := Vector3((ex1 - fw * 0.5) * PX, y_alero_m, z_frente)
		_tri_tiling(st, b_bl, f_bl, b_tl, m_techo, fw, fh, Color(0.92, 0.92, 0.94))
		_tri_tiling(st, f_br, b_br, b_tr, m_techo, fw, fh, Color(0.78, 0.80, 0.85))
		_quad_tiling(st, _p(x0, y_alero, -fondo, fw, fh), _p(x1, y_alero, -fondo, fw, fh), b_tr, b_tl, m_pared, fw, fh, Color(0.76, 0.78, 0.82))

	_aplicar_extras(st, img, cfg, xoff, yoff, fw, fh, m_techo)


static func _construir_gable(st: SurfaceTool, img: Image, cfg: Dictionary, xoff: int, yoff: int, fw: int, fh: int) -> void:
	var x0 := float(cfg["x0"])
	var x1 := float(cfg["x1"])
	var ex0 := float(cfg.get("eave_x0", x0))
	var ex1 := float(cfg.get("eave_x1", x1))
	var cx := float(cfg.get("cx", (x0 + x1) * 0.5))
	var y_alero := float(cfg["y_alero"])
	var y_pico := float(cfg["y_pico"])
	var fondo := float(cfg.get("fondo", 3.4))
	var oh_z := float(cfg.get("alero_z", 0.18))

	var rect_pared: Array = cfg.get("pared_rect", [])
	var m_pared := _muestra(img, xoff, yoff / fh, fw, fh, int(rect_pared[0]), int(rect_pared[1]), int(rect_pared[2]), int(rect_pared[3])) if rect_pared.size() == 4 else _muestra(img, xoff, yoff / fh, fw, fh, int(x0) + 2, int(x0) + 18, int(y_alero) + 4, fh - 6)
	var rect_techo: Array = cfg.get("techo_rect", [])
	var m_techo_i := _muestra(img, xoff, yoff / fh, fw, fh, int(rect_techo[0]), int(rect_techo[1]), int(rect_techo[2]), int(rect_techo[3])) if rect_techo.size() == 4 else _muestra(img, xoff, yoff / fh, fw, fh, int(ex0) + 2, int(cx) - 4, int(lerpf(y_pico, y_alero, 0.5)), int(y_alero))
	var m_techo_d := m_techo_i if rect_techo.size() == 4 else _muestra(img, xoff, yoff / fh, fw, fh, int(cx) + 4, int(ex1) - 2, int(lerpf(y_pico, y_alero, 0.5)), int(y_alero))

	_quad(st,
		_p(0, fh, 0.02, fw, fh), _p(fw, fh, 0.02, fw, fh),
		_p(fw, y_alero, 0.02, fw, fh), _p(0, y_alero, 0.02, fw, fh),
		_uv(0, fh, fw, fh), _uv(fw, fh, fw, fh), _uv(fw, y_alero, fw, fh), _uv(0, y_alero, fw, fh), Color.WHITE)
	_tri(st,
		_p(ex0, y_alero, 0.02, fw, fh), _p(ex1, y_alero, 0.02, fw, fh), _p(cx, y_pico, 0.02, fw, fh),
		_uv(ex0, y_alero, fw, fh), _uv(ex1, y_alero, fw, fh), _uv(cx, y_pico, fw, fh), Color.WHITE)

	if cfg.has("crest_y"):
		var cy := float(cfg["crest_y"])
		var cx0 := float(cfg.get("crest_x0", cx - 16.0))
		var cx1 := float(cfg.get("crest_x1", cx + 16.0))
		_quad(st,
			_p(cx0, cy, -fondo * 0.4, fw, fh), _p(cx1, cy, -fondo * 0.4, fw, fh),
			_p(cx1, 0, -fondo * 0.4, fw, fh), _p(cx0, 0, -fondo * 0.4, fw, fh),
			_uv(cx0, cy, fw, fh), _uv(cx1, cy, fw, fh), _uv(cx1, 0, fw, fh), _uv(cx0, 0, fw, fh), Color.WHITE)

	_caja_texturada(st, x0, x1, y_alero, fh, 0.0, -fondo, fw, fh, m_pared, m_pared, false)
	_tri_tiling(st, _p(x1, y_alero, -fondo, fw, fh), _p(x0, y_alero, -fondo, fw, fh), _p(cx, y_pico, -fondo, fw, fh),
		m_pared, fw, fh, Color(0.76, 0.78, 0.83))

	var zf := oh_z
	var zb := -fondo - oh_z
	_quad_tiling(st, _p(ex0, y_alero, zb, fw, fh), _p(ex0, y_alero, zf, fw, fh), _p(cx, y_pico, zf, fw, fh), _p(cx, y_pico, zb, fw, fh),
		m_techo_i, fw, fh, Color(0.96, 0.96, 0.98))
	_quad_tiling(st, _p(cx, y_pico, zb, fw, fh), _p(cx, y_pico, zf, fw, fh), _p(ex1, y_alero, zf, fw, fh), _p(ex1, y_alero, zb, fw, fh),
		m_techo_d, fw, fh, Color(0.76, 0.78, 0.84))

	_aplicar_extras(st, img, cfg, xoff, yoff, fw, fh, m_techo_i)


static func _construir_domo(st: SurfaceTool, img: Image, cfg: Dictionary, xoff: int, yoff: int, fw: int, fh: int) -> void:
	var x0 := float(cfg["x0"])
	var x1 := float(cfg["x1"])
	var cap_x0 := float(cfg.get("cap_x0", x0))
	var cap_x1 := float(cfg.get("cap_x1", x1))
	var y_alero := float(cfg["y_alero"])
	var y_pico := float(cfg["y_pico"])
	var fondo := float(cfg.get("fondo", 3.2))
	var cono := bool(cfg.get("cono", false))

	var cx_m := ((x0 + x1) * 0.5 - fw * 0.5) * PX
	var rx := maxf((x1 - x0) * 0.5 * PX, 0.4)
	var rz := fondo * 0.5
	var zc := -rz
	var m_pared := _muestra(img, xoff, yoff / fh, fw, fh, int(x0) + 3, int(x0) + 18, int(y_alero) + 4, fh - 6)
	var m_techo := _muestra(img, xoff, yoff / fh, fw, fh, int(cap_x0) + 4, int(cap_x1) - 4, int(lerpf(y_pico, y_alero, 0.45)), int(y_alero) - 2)

	# Solo elementos del suelo/caldero por debajo de y_alero para no duplicar la cúpula
	_quad(st,
		_p(0, fh, 0.02, fw, fh), _p(fw, fh, 0.02, fw, fh),
		_p(fw, y_alero, 0.02, fw, fh), _p(0, y_alero, 0.02, fw, fh),
		_uv(0, fh, fw, fh), _uv(fw, fh, fw, fh), _uv(fw, y_alero, fw, fh), _uv(0, y_alero, fw, fh), Color.WHITE)

	var segs := 16
	var y_alero_m := (float(fh) - y_alero) * PX
	for i in segs:
		var a0 := -PI + TAU * float(i) / float(segs)
		var a1 := -PI + TAU * float(i + 1) / float(segs)
		var b0 := Vector3(cx_m + sin(a0) * rx, 0.0, zc + cos(a0) * rz)
		var b1 := Vector3(cx_m + sin(a1) * rx, 0.0, zc + cos(a1) * rz)
		var t1 := Vector3(b1.x, y_alero_m, b1.z)
		var t0 := Vector3(b0.x, y_alero_m, b0.z)
		var sombra := 0.80 + 0.20 * clampf(cos((a0 + a1) * 0.5), 0.0, 1.0)
		if cos((a0 + a1) * 0.5) >= 0.0:
			var px_s0 := lerpf(x0, x1, (sin(a0) + 1.0) * 0.5)
			var px_s1 := lerpf(x0, x1, (sin(a1) + 1.0) * 0.5)
			var u0 := _uv(px_s0, fh, fw, fh)
			var u1 := _uv(px_s1, fh, fw, fh)
			var u2 := _uv(px_s1, y_alero, fw, fh)
			var u3 := _uv(px_s0, y_alero, fw, fh)
			if _quad_opaco(img, xoff, yoff, fw, fh, u0, u1, u2, u3):
				_quad(st, b0, b1, t1, t0, u0, u1, u2, u3, Color(sombra, sombra, sombra))
			else:
				_quad_tiling(st, b0, b1, t1, t0, m_pared, fw, fh, Color(sombra, sombra, sombra))
		else:
			_quad_tiling(st, b0, b1, t1, t0, m_pared, fw, fh, Color(sombra * 0.92, sombra * 0.94, sombra * 0.97))

	var cap_rx := maxf((cap_x1 - cap_x0) * 0.5 * PX, rx)
	var cap_rz := clampf(rz * (cap_rx / maxf(rx, 0.1)), rz, rz * 1.35)
	var cap_h := maxf((y_alero - y_pico) * PX * 0.85, 0.5)
	var anillos := 5
	for r in anillos:
		var t0 := float(r) / float(anillos)
		var t1 := float(r + 1) / float(anillos)
		var rad0 := (1.0 - t0) if cono else cos(t0 * PI * 0.5)
		var rad1 := (1.0 - t1) if cono else cos(t1 * PI * 0.5)
		var h0 := y_alero_m + cap_h * (t0 if cono else sin(t0 * PI * 0.5))
		var h1 := y_alero_m + cap_h * (t1 if cono else sin(t1 * PI * 0.5))
		var py0 := lerpf(y_alero, y_pico, t0)
		var py1 := lerpf(y_alero, y_pico, t1)
		var sp0 := _fila_opaca(img, xoff, yoff, fw, int(py0), int(lerpf(cap_x0, (cap_x0 + cap_x1) * 0.5, 1.0 - rad0)), int(lerpf(cap_x1, (cap_x0 + cap_x1) * 0.5, 1.0 - rad0)))
		var sp1 := _fila_opaca(img, xoff, yoff, fw, int(py1), int(lerpf(cap_x0, (cap_x0 + cap_x1) * 0.5, 1.0 - rad1)), int(lerpf(cap_x1, (cap_x0 + cap_x1) * 0.5, 1.0 - rad1)))
		for i in segs:
			var a0 := -PI + TAU * float(i) / float(segs)
			var a1 := -PI + TAU * float(i + 1) / float(segs)
			var p00 := Vector3(cx_m + sin(a0) * cap_rx * rad0, h0, zc + cos(a0) * cap_rz * rad0)
			var p10 := Vector3(cx_m + sin(a1) * cap_rx * rad0, h0, zc + cos(a1) * cap_rz * rad0)
			var p11 := Vector3(cx_m + sin(a1) * cap_rx * rad1, h1, zc + cos(a1) * cap_rz * rad1)
			var p01 := Vector3(cx_m + sin(a0) * cap_rx * rad1, h1, zc + cos(a0) * cap_rz * rad1)
			var am := (a0 + a1) * 0.5
			var sombra := 0.82 + 0.20 * clampf(0.4 + 0.6 * cos(am) - 0.15 * sin(am), 0.0, 1.0)
			if cos(am) >= 0.0:
				var u0 := _uv(lerpf(float(sp0.x) + 1.0, float(sp0.y) - 1.0, (sin(a0) + 1.0) * 0.5), py0, fw, fh)
				var u1 := _uv(lerpf(float(sp0.x) + 1.0, float(sp0.y) - 1.0, (sin(a1) + 1.0) * 0.5), py0, fw, fh)
				var u2 := _uv(lerpf(float(sp1.x) + 1.0, float(sp1.y) - 1.0, (sin(a1) + 1.0) * 0.5), py1, fw, fh)
				var u3 := _uv(lerpf(float(sp1.x) + 1.0, float(sp1.y) - 1.0, (sin(a0) + 1.0) * 0.5), py1, fw, fh)
				if _quad_opaco(img, xoff, yoff, fw, fh, u0, u1, u2, u3):
					_quad(st, p00, p10, p11, p01, u0, u1, u2, u3, Color(sombra, sombra, sombra))
				else:
					_quad_tiling(st, p00, p10, p11, p01, m_techo, fw, fh, Color(sombra, sombra, sombra))
			else:
				_quad_tiling(st, p00, p10, p11, p01, m_techo, fw, fh, Color(sombra * 0.92, sombra * 0.94, sombra * 0.97))

	if cfg.has("crest_y"):
		var cy := float(cfg["crest_y"])
		var cx0 := float(cfg.get("crest_x0", 0.0))
		var cx1 := float(cfg.get("crest_x1", float(fw)))
		_quad(st,
			_p(cx0, cy, zc, fw, fh), _p(cx1, cy, zc, fw, fh), _p(cx1, 0, zc, fw, fh), _p(cx0, 0, zc, fw, fh),
			_uv(cx0, cy, fw, fh), _uv(cx1, cy, fw, fh), _uv(cx1, 0, fw, fh), _uv(cx0, 0, fw, fh), Color.WHITE)

	_aplicar_extras(st, img, cfg, xoff, yoff, fw, fh, m_techo)


static func _construir_puesto(st: SurfaceTool, img: Image, cfg: Dictionary, xoff: int, yoff: int, fw: int, fh: int) -> void:
	var x0 := float(cfg["x0"])
	var x1 := float(cfg["x1"])
	var y_mos := float(cfg["y_mostrador"])
	var y_alero := float(cfg["y_alero"])
	var y_pico := float(cfg["y_pico"])
	var fondo := float(cfg.get("fondo", 2.2))

	var m_madera := _muestra(img, xoff, yoff / fh, fw, fh, int(x0) + 4, int(x1) - 4, int(y_mos) + 4, fh - 4)
	var m_toldo := _muestra(img, xoff, yoff / fh, fw, fh, int(x0) + 4, int(x1) - 4, int(y_pico) + 2, int(y_alero) - 2)

	_quad(st,
		_p(0, fh, 0.02, fw, fh), _p(fw, fh, 0.02, fw, fh),
		_p(fw, y_pico, 0.02, fw, fh), _p(0, y_pico, 0.02, fw, fh),
		_uv(0, fh, fw, fh), _uv(fw, fh, fw, fh), _uv(fw, y_pico, fw, fh), _uv(0, y_pico, fw, fh), Color.WHITE)
	_caja_texturada(st, x0, x1, y_mos, fh, 0.0, -fondo * 0.65, fw, fh, m_madera, m_madera, false)

	var pw := 2.0

	# Solo construimos toldo 3D cerrado si el sprite tiene tela casi continua (en ruina son banderines calados ~50%)
	var opacos := 0
	var total := 0
	if img:
		var iw := img.get_width() - 1
		var ih := img.get_height() - 1
		for sy in range(int(y_pico) + 2, maxi(int(y_pico) + 3, int(y_alero) - 1), 3):
			for sx in range(int(x0) + 4, maxi(int(x0) + 5, int(x1) - 4), 4):
				total += 1
				if img.get_pixel(clampi(xoff + sx, 0, iw), clampi(yoff + sy, 0, ih)).a >= 0.85:
					opacos += 1
	if total == 0 or float(opacos) / float(total) >= 0.80:
		for px in [x0 + 1.0, x1 - 1.0 - pw]:
			_caja_texturada(st, px, px + pw, y_alero, y_mos, -fondo * 0.65, -fondo * 0.88, fw, fh, m_madera, Rect2(), false)
		var y_alero_m := _p(0, y_alero, 0.0, fw, fh).y
		var y_pico_m := y_alero_m + (y_alero - y_pico) * PX * 0.72
		var fl := Vector3((x0 - 2.0 - fw * 0.5) * PX, y_alero_m, 0.25)
		var fr := Vector3((x1 + 2.0 - fw * 0.5) * PX, y_alero_m, 0.25)
		var bl := Vector3((x0 - 2.0 - fw * 0.5) * PX, y_pico_m, -fondo)
		var br := Vector3((x1 + 2.0 - fw * 0.5) * PX, y_pico_m, -fondo)
		if _quad_opaco(img, xoff, yoff, fw, fh,
				_uv(x0, y_alero, fw, fh), _uv(x1, y_alero, fw, fh), _uv(x1, y_pico, fw, fh), _uv(x0, y_pico, fw, fh)):
			_quad(st, fl, fr, br, bl,
				_uv(x0, y_alero, fw, fh), _uv(x1, y_alero, fw, fh), _uv(x1, y_pico, fw, fh), _uv(x0, y_pico, fw, fh), Color.WHITE)
		else:
			_quad_tiling(st, fl, fr, br, bl, m_toldo, fw, fh, Color(0.95, 0.95, 0.95))
		var bl_bot := Vector3(bl.x, y_alero_m, bl.z)
		var br_bot := Vector3(br.x, y_alero_m, br.z)
		_tri_tiling(st, bl_bot, fl, bl, m_toldo, fw, fh, Color(0.88, 0.88, 0.90))
		_tri_tiling(st, fr, br_bot, br, m_toldo, fw, fh, Color(0.78, 0.80, 0.84))
		_quad_tiling(st, br_bot, bl_bot, bl, br, m_toldo, fw, fh, Color(0.78, 0.80, 0.84))
	else:
		# Estructura 3D abierta tipo pérgola cuando los banderines están rasgados: postes traseros completos y vigas laterales
		for px in [x0 + 1.0, x1 - 1.0 - pw]:
			_caja_texturada(st, px, px + pw, y_pico + 2.0, y_mos, -fondo * 0.65, -fondo * 0.88, fw, fh, m_madera, Rect2(), false)
			_caja_texturada(st, px, px + pw, y_pico, y_pico + 2.2, 0.0, -fondo * 0.88, fw, fh, m_madera, m_madera, false)
		_caja_texturada(st, x0 + 1.0, x1 - 1.0, y_pico, y_pico + 2.2, -fondo * 0.65, -fondo * 0.88, fw, fh, m_madera, m_madera, false)


static func _construir_arbol(st: SurfaceTool, img: Image, cfg: Dictionary, xoff: int, yoff: int, fw: int, fh: int) -> void:
	var x0 := float(cfg["x0"])
	var x1 := float(cfg["x1"])
	var y_copa := float(cfg["y_copa"])
	var fondo := float(cfg.get("fondo", 4.8))
	var m_corteza := _muestra(img, xoff, yoff / fh, fw, fh, int(x0) + 4, int(x0) + 20, int(y_copa) + 10, fh - 16)
	var m_hojas := _muestra(img, xoff, yoff / fh, fw, fh, 40, 130, 18, 70)

	var rx := (x1 - x0) * 0.45 * PX
	var rz := fondo * 0.45
	var zc := -rz
	var y_copa_m := (float(fh) - y_copa) * PX
	var segs := 10
	for i in segs:
		var a0 := -PI + TAU * float(i) / float(segs)
		var a1 := -PI + TAU * float(i + 1) / float(segs)
		var p_x0 := sin(a0) * rx
		var p_z0 := zc + cos(a0) * rz
		var p_x1 := sin(a1) * rx
		var p_z1 := zc + cos(a1) * rz
		var b0 := Vector3(p_x0, 0.0, p_z0)
		var b1 := Vector3(p_x1, 0.0, p_z1)
		var t1 := Vector3(p_x1 * 0.85, y_copa_m, p_z1 * 0.85)
		var t0 := Vector3(p_x0 * 0.85, y_copa_m, p_z0 * 0.85)
		if cos((a0 + a1) * 0.5) >= 0.0:
			_quad(st, b0, b1, t1, t0,
				_uv(lerpf(x0, x1, (sin(a0) + 1.0) * 0.5), fh, fw, fh),
				_uv(lerpf(x0, x1, (sin(a1) + 1.0) * 0.5), fh, fw, fh),
				_uv(lerpf(x0, x1, (sin(a1) + 1.0) * 0.5), y_copa, fw, fh),
				_uv(lerpf(x0, x1, (sin(a0) + 1.0) * 0.5), y_copa, fw, fh), Color.WHITE)
		else:
			_quad_tiling(st, b0, b1, t1, t0, m_corteza, fw, fh, Color(0.88, 0.87, 0.89))

	for z_off: float in [0.05, -fondo * 0.48, -fondo * 0.92]:
		var s := 1.0 if z_off > -1.0 else (0.94 if z_off > -3.0 else 0.86)
		var y_base := float(fh) if z_off > 0.0 else y_copa + 18.0
		var shade := Color(1.0, 1.0, 1.0) if z_off > -1.0 else Color(0.90, 0.93, 0.90)
		_quad(st,
			_p(0, y_base, z_off, fw, fh) * s + Vector3(0, (1.0 - s) * y_copa_m, 0),
			_p(fw, y_base, z_off, fw, fh) * s + Vector3(0, (1.0 - s) * y_copa_m, 0),
			_p(fw, 0, z_off, fw, fh) * s + Vector3(0, (1.0 - s) * y_copa_m, 0),
			_p(0, 0, z_off, fw, fh) * s + Vector3(0, (1.0 - s) * y_copa_m, 0),
			_uv(0, y_base, fw, fh), _uv(fw, y_base, fw, fh), _uv(fw, 0, fw, fh), _uv(0, 0, fw, fh), shade)

	var w_h := float(fw) * 0.42 * PX
	var h_c := y_copa_m + 3.8
	_quad_tiling(st, Vector3(-w_h, h_c, 0.1), Vector3(w_h, h_c, 0.1), Vector3(w_h, h_c, -fondo * 0.9), Vector3(-w_h, h_c, -fondo * 0.9),
		m_hojas, fw, fh, Color(0.96, 1.0, 0.92))


static func _aplicar_extras(st: SurfaceTool, img: Image, cfg: Dictionary, xoff: int, yoff: int, fw: int, fh: int, m_techo: Rect2) -> void:
	for e in cfg.get("extras", []):
		var kind := String(e[0])
		if kind == "caja":
			var cx0 := float(e[1]); var cx1 := float(e[2]); var cy0 := float(e[3]); var cy1 := float(e[4])
			var cz0 := float(e[5]); var cz1 := float(e[6])
			var mc := _muestra(img, xoff, yoff / fh, fw, fh, int(cx0) + 1, int(cx1) - 1, int(cy0) + 2, int(cy1) - 2)
			_caja_texturada(st, cx0, cx1, cy0, cy1, cz1, cz0, fw, fh, mc, mc, true)
		elif kind == "frente_z":
			var fx0 := float(e[1]); var fx1 := float(e[2]); var fy0 := float(e[3]); var fy1 := float(e[4]); var fz := float(e[5])
			_quad(st,
				_p(fx0, fy1, fz, fw, fh), _p(fx1, fy1, fz, fw, fh), _p(fx1, fy0, fz, fw, fh), _p(fx0, fy0, fz, fw, fh),
				_uv(fx0, fy1, fw, fh), _uv(fx1, fy1, fw, fh), _uv(fx1, fy0, fw, fh), _uv(fx0, fy0, fw, fh), Color.WHITE)
		elif kind in ["domo_extra", "cono_extra"]:
			var cx_m := ((float(e[1]) + float(e[2])) * 0.5 - fw * 0.5) * PX
			var rx := maxf((float(e[2]) - float(e[1])) * 0.5 * PX, 0.3)
			var zc := float(e[5])
			var rz := minf(rx, absf(zc) * 0.85)
			var y_alero := float(e[3])
			var y_pico := float(e[4])
			var y_alero_m := (float(fh) - y_alero) * PX
			var cap_h := maxf((y_alero - y_pico) * PX * 0.85, 0.4)
			var mc := _muestra(img, xoff, yoff / fh, fw, fh, int(e[1]) + 3, int(e[2]) - 3, int(y_pico) + 3, int(y_alero) - 1)
			var cono := kind == "cono_extra"
			var segs := 10
			var anillos := 3
			for r in anillos:
				var t0 := float(r) / float(anillos)
				var t1 := float(r + 1) / float(anillos)
				var rad0 := (1.0 - t0) if cono else cos(t0 * PI * 0.5)
				var rad1 := (1.0 - t1) if cono else cos(t1 * PI * 0.5)
				var h0 := y_alero_m + cap_h * (t0 if cono else sin(t0 * PI * 0.5))
				var h1 := y_alero_m + cap_h * (t1 if cono else sin(t1 * PI * 0.5))
				var py0 := lerpf(y_alero, y_pico, t0)
				var py1 := lerpf(y_alero, y_pico, t1)
				for i in segs:
					var a0 := -PI + TAU * float(i) / float(segs)
					var a1 := -PI + TAU * float(i + 1) / float(segs)
					var p00 := Vector3(cx_m + sin(a0) * rx * rad0, h0, zc + cos(a0) * rz * rad0)
					var p10 := Vector3(cx_m + sin(a1) * rx * rad0, h0, zc + cos(a1) * rz * rad0)
					var p11 := Vector3(cx_m + sin(a1) * rx * rad1, h1, zc + cos(a1) * rz * rad1)
					var p01 := Vector3(cx_m + sin(a0) * rx * rad1, h1, zc + cos(a0) * rz * rad1)
					if cos((a0 + a1) * 0.5) >= 0.0:
						_quad(st, p00, p10, p11, p01,
							_uv(lerpf(float(e[1]), float(e[2]), (sin(a0) * rad0 + 1.0) * 0.5), py0, fw, fh),
							_uv(lerpf(float(e[1]), float(e[2]), (sin(a1) * rad0 + 1.0) * 0.5), py0, fw, fh),
							_uv(lerpf(float(e[1]), float(e[2]), (sin(a1) * rad1 + 1.0) * 0.5), py1, fw, fh),
							_uv(lerpf(float(e[1]), float(e[2]), (sin(a0) * rad1 + 1.0) * 0.5), py1, fw, fh), Color.WHITE)
					else:
						_quad_tiling(st, p00, p10, p11, p01, mc if mc.size.x > 0.0 else m_techo, fw, fh, Color(0.76, 0.78, 0.82))
