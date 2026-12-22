extends RefCounted
## COLOSOS 3D HD-2D: convierte los sprites de todos los jefes (y sus partes/tentáculos/armas)
## en mallas 3D multicapa con grosor físico real (5 láminas extruidas con bisel), iluminación
## por mapa de normales (*_n.png), luz de contorno (rim light), destello de impacto y emisión
## selectiva en ojos, runas, núcleos de Giza, magma, cristal astral y arena solar.

const PX := 1.0 / 16.0
const CAPAS_Z := [0.0, -0.045, -0.095, -0.145, -0.195]

const SOMBREADOR_COLOSO := """
shader_type spatial;
render_mode diffuse_lambert, cull_disabled;

uniform sampler2D textura : filter_nearest, source_color;
uniform sampler2D textura_normal : filter_nearest;
uniform float usar_normal = 0.0;
uniform vec4 tinte : source_color = vec4(1.0);
uniform vec4 mod_propio : source_color = vec4(1.0);
uniform vec4 uv_marco = vec4(0.0, 0.0, 1.0, 1.0);
uniform vec2 tam_px = vec2(64.0, 64.0);
uniform vec2 offset_px = vec2(0.0, 0.0);
uniform float centrado = 1.0;
uniform float invertir_x = 1.0;
uniform float usar_billboard = 1.0;
uniform float destello_golpe = 0.0;

varying vec3 v_tan_vista;
varying vec3 v_bitan_vista;
varying float v_capa;
varying float v_uv_y;

void vertex() {
	vec2 uv_g = mix(UV, vec2(0.5), COLOR.g);
	vec2 pos_local_px = vec2(
		(offset_px.x + (uv_g.x - 0.5 * centrado) * tam_px.x) * invertir_x,
		-offset_px.y + (0.5 * centrado - uv_g.y) * tam_px.y
	);
	vec3 v_local = vec3(pos_local_px.x * 0.0625, pos_local_px.y * 0.0625, VERTEX.z);
	v_capa = COLOR.r;
	v_uv_y = UV.y;
	if (usar_billboard > 0.5) {
		vec3 cam_z = normalize(vec3(INV_VIEW_MATRIX[2].x, 0.0, INV_VIEW_MATRIX[2].z));
		vec3 cam_x = normalize(cross(vec3(0.0, 1.0, 0.0), cam_z));
		vec3 escala = vec3(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[1].xyz), length(MODEL_MATRIX[2].xyz));
		vec3 mundo_pos = MODEL_MATRIX[3].xyz
			+ cam_x * (v_local.x * escala.x)
			+ vec3(0.0, v_local.y * escala.y, 0.0)
			+ cam_z * (v_local.z * escala.z);
		POSITION = PROJECTION_MATRIX * (VIEW_MATRIX * vec4(mundo_pos, 1.0));
		NORMAL = normalize((VIEW_MATRIX * vec4(mix(cam_z, vec3(0.0, 1.0, 0.0), 0.18), 0.0)).xyz);
		v_tan_vista = normalize((VIEW_MATRIX * vec4(cam_x, 0.0)).xyz);
		v_bitan_vista = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
	} else {
		VERTEX = v_local;
		v_tan_vista = normalize((MODELVIEW_MATRIX * vec4(1.0, 0.0, 0.0, 0.0)).xyz);
		v_bitan_vista = normalize((MODELVIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
	}
}

void fragment() {
	vec2 uv = uv_marco.xy + UV * uv_marco.zw;
	vec4 c = texture(textura, uv);
	if (c.a < 0.48) { discard; }
	// Descarta óvalos negros de sombra 2D pegados a la base del sprite (en HD-2D ya proyecta sombra 3D real)
	if (v_uv_y > 0.90 && c.r < 0.025 && c.g < 0.025 && c.b < 0.035) { discard; }
	float alfa_total = tinte.a * mod_propio.a * c.a;
	if (alfa_total < 0.99) {
		ivec2 p = ivec2(FRAGCOORD.xy) & ivec2(3);
		int idx = p.x + p.y * 4;
		float bayer = float(
			(idx == 0) ? 0 : (idx == 1) ? 8 : (idx == 2) ? 2 : (idx == 3) ? 10 :
			(idx == 4) ? 12 : (idx == 5) ? 4 : (idx == 6) ? 14 : (idx == 7) ? 6 :
			(idx == 8) ? 3 : (idx == 9) ? 11 : (idx == 10) ? 1 : (idx == 11) ? 9 :
			(idx == 12) ? 15 : (idx == 13) ? 7 : (idx == 14) ? 13 : 5
		) / 16.0;
		if (alfa_total <= bayer) { discard; }
	}
	float relieve = 1.0;
	float rim = 0.0;
	if (usar_normal > 0.5) {
		vec3 n_tex = texture(textura_normal, uv).rgb * 2.0 - 1.0;
		float sx = ((uv_marco.z < 0.0) ? -1.0 : 1.0) * invertir_x;
		float sy = (uv_marco.w < 0.0) ? -1.0 : 1.0;
		NORMAL = normalize(NORMAL + (v_tan_vista * (n_tex.x * sx) - v_bitan_vista * (n_tex.y * sy)) * 0.58);
		relieve = clamp(1.0 + (-n_tex.x * sx * 0.12 - n_tex.y * sy * 0.18), 0.82, 1.20);
		rim = smoothstep(0.38, 0.88, length(n_tex.xy)) * 0.12 * v_capa;
	}
	// Láminas traseras forman el canto tallado 3D del coloso
	float canto = mix(0.54, 1.0, v_capa);
	vec3 col_base = c.rgb * mod_propio.rgb * tinte.rgb * relieve * canto + vec3(rim * 0.95, rim * 0.88, rim * 1.05);
	// Emisión selectiva en núcleos de Giza, ojos ígneos/solares, cristal cian y destello de golpe recibido
	float e_calido = smoothstep(0.84, 0.97, c.r) * smoothstep(0.52, 0.84, c.g) * smoothstep(0.38, 0.68, c.r - c.b);
	float e_giza = smoothstep(0.68, 0.94, c.b) * smoothstep(0.44, 0.80, c.r) * smoothstep(0.20, 0.45, min(c.r, c.b) - c.g);
	float e_cian = smoothstep(0.72, 0.95, c.b) * smoothstep(0.64, 0.92, c.g) * smoothstep(0.28, 0.54, min(c.g, c.b) - c.r);
	float pulso = 0.88 + 0.12 * sin(TIME * 3.4);
	float em_natural = max(e_calido * 0.46, max(e_giza * 0.48, e_cian * 0.44)) * pulso * v_capa;
	ALBEDO = mix(col_base, vec3(1.0, 0.97, 0.88), destello_golpe * 0.55);
	// (la misma luz propia que las fachadas de edificios_hd2d.gd: el sol viene de detrás)
	EMISSION = col_base * 0.86 + c.rgb * em_natural + vec3(1.0, 0.92, 0.72) * (destello_golpe * 0.65);
	ROUGHNESS = 0.56;
	SPECULAR = 0.36;
	METALLIC = 0.14;
}
"""

const GRUPOS_COLOSO := [
	"jefes", "primer_arbol", "tentaculos", "libros_escudo",
	"reflejos_mondo", "nungu",
]
const SCRIPTS_COLOSO := [
	"mzizi.gd", "pembe.gd", "konokono.gd", "cosechadora.gd", "kambare.gd", "mamba.gd",
	"kuvu.gd", "nungu_jefe.gd", "guardian.gd", "miedo.gd", "bibliotecario.gd", "libro_escudo.gd",
	"pweza.gd", "tentaculo_pweza.gd", "kengele.gd", "grimorio_tinta.gd", "kifaru.gd",
	"nyundo.gd", "kipanga.gd", "corazon_meteorito.gd", "kivuli_jefe.gd", "mondo.gd",
	"saa_mchanga.gd", "jua_giza.gd",
]

var _shader: Shader
var _malla_base: ArrayMesh
var _normales := {}


func limpiar() -> void:
	_normales.clear()
	_malla_base = null
	_shader = null


static func es_coloso(n: Node) -> bool:
	if not (n is Sprite2D or n is AnimatedSprite2D):
		return false
	var cur: Node = n
	for _paso in 4:
		if cur == null:
			break
		for g in GRUPOS_COLOSO:
			if cur.is_in_group(g):
				return true
		if cur.get_script() != null:
			var ruta := String(cur.get_script().resource_path)
			for sc in SCRIPTS_COLOSO:
				if ruta.ends_with("/" + sc):
					return true
		cur = cur.get_parent()
	return false


func crear_gemelo() -> MeshInstance3D:
	if _shader == null:
		_shader = Shader.new()
		_shader.code = SOMBREADOR_COLOSO
	if _malla_base == null:
		_malla_base = _construir_malla_unitaria()
	var mi := MeshInstance3D.new()
	mi.layers = 3
	mi.mesh = _malla_base
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	mi.extra_cull_margin = 18.0
	var mat := ShaderMaterial.new()
	mat.shader = _shader
	mi.material_override = mat
	return mi


static func _construir_malla_unitaria() -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var total := CAPAS_Z.size()
	for i in range(total - 1, -1, -1):
		var z := float(CAPAS_Z[i])
		var peso := 1.0 - float(i) / float(maxi(1, total - 1))
		var encoge := float(i) * 0.004
		var p0 := Vector3(0.0, 0.0, z)
		var p1 := Vector3(1.0, 0.0, z)
		var p2 := Vector3(1.0, 1.0, z)
		var p3 := Vector3(0.0, 1.0, z)
		var u0 := Vector2(0.0, 1.0)
		var u1 := Vector2(1.0, 1.0)
		var u2 := Vector2(1.0, 0.0)
		var u3 := Vector2(0.0, 0.0)
		st.set_color(Color(peso, encoge, peso, 1.0))
		st.set_normal(Vector3(0.0, 0.0, 1.0))
		for par in [[p0, u0], [p1, u1], [p2, u2], [p0, u0], [p2, u2], [p3, u3]]:
			st.set_uv(par[1])
			st.add_vertex(par[0])
	return st.commit()


func copiar(n: Node2D, mi: MeshInstance3D, ancla: Node2D, z: int, visible: bool,
		pos_suelo: Vector3, tinte: Color, alfa: float) -> void:
	mi.visible = visible
	if not visible:
		return
	var raw_tex: Texture2D = null
	var hf := 1
	var vf := 1
	var marco := 0
	var usar_reg := false
	var reg := Rect2()
	var flip_h := false
	var flip_v := false
	var centrado := true
	var off := Vector2.ZERO
	if n is AnimatedSprite2D:
		var a := n as AnimatedSprite2D
		if a.sprite_frames:
			raw_tex = a.sprite_frames.get_frame_texture(a.animation, a.frame)
		flip_h = a.flip_h
		flip_v = a.flip_v
		centrado = a.centered
		off = a.offset
	else:
		var s := n as Sprite2D
		raw_tex = s.texture
		hf = maxi(s.hframes, 1)
		vf = maxi(s.vframes, 1)
		marco = clampi(s.frame, 0, hf * vf - 1)
		usar_reg = s.region_enabled
		reg = s.region_rect
		flip_h = s.flip_h
		flip_v = s.flip_v
		centrado = s.centered
		off = s.offset
	var tex := (raw_tex as CanvasTexture).diffuse_texture if raw_tex is CanvasTexture else raw_tex
	if tex == null:
		mi.visible = false
		return
	var tw := float(tex.get_width())
	var th := float(tex.get_height())
	var fw := reg.size.x if usar_reg else tw / float(hf)
	var fh := reg.size.y if usar_reg else th / float(vf)
	var u0 := 0.0
	var v0 := 0.0
	var uw := 1.0
	var vh := 1.0
	if usar_reg:
		u0 = reg.position.x / tw
		v0 = reg.position.y / th
		uw = reg.size.x / tw
		vh = reg.size.y / th
	else:
		var col := marco % hf
		var fila := marco / hf
		u0 = float(col) / float(hf)
		v0 = float(fila) / float(vf)
		uw = 1.0 / float(hf)
		vh = 1.0 / float(vf)
	if flip_h:
		u0 += uw
		uw = -uw
	if flip_v:
		v0 += vh
		vh = -vh

	var mat := mi.material_override as ShaderMaterial
	mat.set_shader_parameter("textura", tex)
	var tex_n := _textura_normal(raw_tex, tex)
	mat.set_shader_parameter("usar_normal", 1.0 if tex_n != null else 0.0)
	if tex_n != null:
		mat.set_shader_parameter("textura_normal", tex_n)
	var mod_nodo := n.modulate * n.self_modulate
	var pico := maxf(mod_nodo.r, maxf(mod_nodo.g, mod_nodo.b))
	var destello := clampf((pico - 1.08) * 1.4, 0.0, 1.0)
	mat.set_shader_parameter("destello_golpe", destello)
	mat.set_shader_parameter("mod_propio", Color(minf(mod_nodo.r, 1.35), minf(mod_nodo.g, 1.35), minf(mod_nodo.b, 1.35), alfa))
	mat.set_shader_parameter("tinte", Color(tinte.r, tinte.g, tinte.b, 1.0))
	mat.set_shader_parameter("uv_marco", Vector4(u0, v0, uw, vh))
	mat.set_shader_parameter("tam_px", Vector2(fw, fh))
	mat.set_shader_parameter("offset_px", off)
	mat.set_shader_parameter("centrado", 1.0 if centrado else 0.0)

	var xf := n.global_transform
	var sx_xf := xf.x.length()
	var sy_xf := xf.y.length()
	var espejo_h := xf.determinant() < 0.0
	var dir_y := xf.y / maxf(sy_xf, 0.0001)
	var rot := atan2(-dir_y.x, dir_y.y)
	var con_rot := absf(rot) > 0.001
	mat.set_shader_parameter("invertir_x", -1.0 if espejo_h else 1.0)
	mat.set_shader_parameter("usar_billboard", 0.0 if con_rot else 1.0)
	mi.scale = Vector3(sx_xf, sy_xf, 1.0)
	mi.rotation = Vector3(0.0, 0.0, -rot) if con_rot else Vector3.ZERO
	var sube: Vector2 = n.global_position - ancla.global_position
	var alza := (1.0 - cos(rot)) * maxf(0.0, -(off.y + (fh * 0.5 if not centrado else 0.0)))
	var orden := z * 0.008 + _orden_en_ancla(n, ancla)
	mi.position = pos_suelo + Vector3(sube.x * PX, (-sube.y + alza) * PX, orden)


func _textura_normal(raw_tex: Texture2D, base_tex: Texture2D) -> Texture2D:
	if raw_tex is CanvasTexture and (raw_tex as CanvasTexture).normal_texture != null:
		return (raw_tex as CanvasTexture).normal_texture
	if base_tex == null or base_tex.resource_path.is_empty():
		return null
	var ruta := base_tex.resource_path
	if _normales.has(ruta):
		return _normales[ruta] as Texture2D
	var ruta_n := ruta.trim_suffix(".png") + "_n.png"
	var tn: Texture2D = load(ruta_n) as Texture2D if ResourceLoader.exists(ruta_n) else null
	_normales[ruta] = tn
	return tn


static func _orden_en_ancla(n: Node, ancla: Node) -> float:
	if n == ancla:
		return 0.0
	var pasos: Array[int] = []
	var cur: Node = n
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
