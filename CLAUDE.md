# Maisha — instrucciones para Claude

Juego en **Godot 4** (pixel art, vista cenital 3/4) de Iam. Todo el arte, la música, los sonidos, los mapas y las
ilustraciones **se generan con código**: los programas de `herramientas/` (Python). Así que aquí se puede seguir
creando jefes, enemigos, animaciones, mapas, música e ilustraciones igual que hasta ahora.

## ⚠️ Actualización oficial de Iam (2026-11-04): Retorno al HD-2D original y Reparto de Funciones
Iam ha decidido cambiar de opinión y regresar al **modelo HD-2D original del principio** (sprites de pixel art en 3D con sombras reales, iluminación dinámica, peñas elevadas y agua cristalina con `scripts/mundo/hd2d/espejo_hd2d.gd`). Se descartan las mallas 3D procedurales (.glb) para casas y elementos del mundo, recuperando la riqueza artesanal y calidez visual del pixel art dibujado a mano. Consulta los detalles en `documentacion/coordinacion.md` y `documentacion/decisiones.md`.

### Reparto de funciones vigente en HD-2D:
1. **Gemini (Supervisora, Trazado/Mapeado, Concept Artist, Motor HD-2D y Música)**:
   - **Trazado de mapas y bocetos de diseño**: Crea los bocetos visuales de regiones, personajes, construcciones, enemigos y jefes (`herramientas/boceto_*.py`, `documentacion/boceto_*.png`) y las fichas de diseño para decidir con Iam antes de que Claude construya.
   - **Motor visual HD-2D, Iluminación y Shaders**: Mantiene y pule `scripts/mundo/hd2d/espejo_hd2d.gd`, shaders, relieve (`relieve.py`), agua, niebla, luces 3D y cámara.
   - **Música y Sonido**: Compone las melodías de cada bioma y jefe (`herramientas/componer_musica.py`, `audio/musica/`) y los efectos de sonido.
   - **Supervisión de calidad**: Verifica que todo compile y pase las pruebas sin errores ni glitches visuales.
2. **Claude (Constructora — tú)**:
   - **Construcción del mundo y arte 2D**: Construyes los mapas definitivos (`construir_mapa.py`, `datos/mapas/`) y pintas los sprites definitivos en código (`herramientas/pintar_*.py`, `arte/`) a partir de los trazados y bocetos aprobados por Iam.
   - **Lógica de juego, Combate, Misiones y Diálogos**: Programas las escenas (`escenas/`), las mecánicas de cada ruta (`scripts/mundo/sigilia/`), la IA de enemigos y jefes (`scripts/enemigos/`), los diálogos naturales (`datos/dialogos/`), las misiones (`datos/misiones.json`) y las pruebas automáticas (`pruebas/`).

## Gran Cambio de Rumbo Anterior: Maisha en 3D (Antecedente archivado en rama `hd2d/calidad-blender`)
Iam ha tomado la decisión firme y con todo el cariño al proyecto de que **Maisha será un juego completamente en 3D**, con una estética diorama estilizada, cálida y táctil (sombras suaves, materiales físicos, iluminación mágica y mundo vivo).

### Nuevo reparto de roles entre los dos agentes (orden directa de Iam):
1. **Gemini (Supervisora, Mapeado, Música y Concept Artist)**:
   - **Arte conceptual y fotos de referencia**: Crea las imágenes, turnarounds y especificaciones visuales de **todos los modelos** (personajes, construcciones, enemigos y el mapeado entero) y los deposita en `documentacion/referencias_visuales_3d/`.
   - **Mapeado y ensamblaje 3D en Godot**: Construcción de los escenarios tridimensionales, terreno, shaders (agua viva, hierba que se mece, cel-shading), cámaras e iluminación ambiental.
   - **Música y sonido**: Ambientación sonora, melodías de biomas y efectos acústicos.
   - **Supervisión de calidad y flujo global**: Revisa que todo avance al compás, sin errores de compilación ni fallos en Godot 4.7.
2. **Claude (Constructora y Modeladora 3D en Blender - tú)**:
   - **Modelado 3D en Blender**: Tomas las fotos, bocetos y especificaciones que Gemini te deja en `documentacion/referencias_visuales_3d/` y programas/modelas en Blender (`herramientas/blender/`) las mallas 3D completas, exportando los modelos `.glb` a `modelos/` (personajes con rig/animación, construcciones sólidas, enemigos y props).
   - **Lógica de juego**: Misiones, diálogos naturales, combate, IA y eventos interactivos en Godot.

### Canal de coordinación y referencias:
- **Tablón de avisos**: Consulta siempre `documentacion/coordinacion.md` para ver los modelos listos para modelar y el estado de las escenas.
- **Trabajo en pareja (versión ligera)**: cada uno manda en sus carpetas sin pedir permiso; callar es estar de acuerdo. Al empezar, `python herramientas/novedades.py claude` (a Claude se le lanza solo al abrir sesión). Cada cambio que le importe a Gemini, en una línea del **Diario** del tablón; lo que necesites de Gemini, en **Pedidos**. Commits con prefijo `[claude]`.
- **Referencias visuales**: Consulta las imágenes y fichas en `documentacion/referencias_visuales_3d/` antes de modelar cada elemento en Blender.
- **Entorno en Windows**:
  - **Godot 4.7.2**: `C:\Users\iamin\Godot\extraido\Godot_v4.7.2-stable_win64_console.exe` (en Descargas, `Godot_v4.7.2-stable_win64.exe` es una carpeta, no el programa)
  - **Blender 5.2.3 LTS**: `C:\Program Files\Blender Foundation\Blender 5.2\blender.exe`
  - **Python 3.14**: `python` con soporte bpy y libreta de herramientas en `herramientas/`.

## Cómo trabajar con Iam (reglas del prompt maestro)
- Escribe siempre en **español**, claro y sin tecnicismos innecesarios. Las fichas y especificaciones, en **tablas**.
- **Paso a paso**: una cosa cada vez. La calidad es lo primero. Sé honesto con lo que queda mal o falta.
- Como mucho **3 preguntas** por mensaje, cada una con opciones y una recomendada con ⭐.
- **Enseña imágenes antes de decidir** (capturas o bocetos).
- Lenguaje **sin género** para Maisha, Mauti y Kimya.
- Le gustan las animaciones detalladas; se puede crear música nueva.
- Termina cada mensaje con «📍 **Fase X, paso Y** (…). **Siguiente:** …».
- Apunta las decisiones en el GDD (sección «Registro de decisiones»). El GDD vive en claude.ai; si no hay acceso,
  apúntalas en `documentacion/decisiones.md`.
- Al acabar un cambio: actualiza `LEEME.md`, pasa las pruebas y haz **commit** (y push si Iam lo pide).

## Herramientas (en `herramientas/`)
| Qué | Programa |
| --- | --- |
| El pintor (lienzo con luz, volumen, ruido, sprites) | `pintor.py` |
| Suelo pintado de un mapa | `pintar_suelo.py` (lo llama `construir_mapa.py`) |
| Mapas (texto → JSON + suelo + zonas) | `construir_mapa.py <mapa> [--crear]` (con `--crear` se rehace el mapa y **se sobrescribe**) |
| Aldeanos (24×32, frente) | `dibujar_aldeanos.py` |
| Enemigos hechiceros (búho-mago, araña-bruja) | `pintar_hechiceros.py` |
| Objetos y enemigos de cada camino | `pintar_olvidado.py`, `pintar_sendero.py`, `pintar_pasarelas.py`, `pintar_camino.py`, `pintar_senda.py`, `pintar_canada.py`, `pintar_orilla.py`, `pintar_lago.py`, `pintar_embarcadero.py`, `pintar_travesia.py`, `pintar_gruta.py`, `pintar_paso.py` |
| Ilustraciones de la historia (600×256) | `cinematicas.py <nombre>` (y `cinematicas_*.py`) |
| El Primer Árbol y Mauti | `pintar_primer_arbol.py` |
| Sigilia: Paso de la Escarcha (estelas) | `pintar_escarcha.py` |
| Sigilia: Maandiko (Archivo, puestos, fuente, charcos, la casa de Mfereji) | `pintar_maandiko.py` |
| Maandiko: la casa de cada escriba, la de Kalamu, el taller de Taa y las cosas de la calle | `pintar_casas_maandiko.py` |
| Sigilia: tienda de Wino · Asterhaul: tienda de Chuma | `pintar_tienda_wino.py`, `pintar_tienda_chuma.py` |
| Sigilia: Las Estanterías (escalera, tintero, atril) | `pintar_estanterias.py` |
| Sigilia: El Canal de Tinta (Ruba, Pweza) y El Observatorio (bobinas, Saa, Kengele, cúpula) | `pintar_canal.py`, `pintar_observatorio.py` |
| Sigilia: La Sección Prohibida (Grimorio, manos, Sombra de Renglón, pedestales, atriles, Triple Sello) | `pintar_seccion_prohibida.py` |
| Asterhaul: El Desfiladero del Meteorito (Kaa-Jiwe, muros, vagoneta, pilares, taller, puerta) | `pintar_desfiladero.py` |
| Asterhaul: Mji-Jiwe (mercado, hornos, yunques, Gran Diapasón, verja) | `pintar_mji_jiwe.py` |
| Mji-Jiwe: la casa de cada artesano, la Gran Forja, el taller de Mwamba y las cosas de la calle | `pintar_casas_mji_jiwe.py` |
| Asterhaul: Las Galerías de Ámbar (agujas, Mchimbaji, geodas, barricada, reja, pilares, Kifaru) | `pintar_galerias.py` |
| Asterhaul: La Fundición de Escoria (barcaza, cabrestante, bloque-imán, placa, compuerta, Kovu, Nyundo) | `pintar_fundicion.py` |
| Asterhaul: La Aguja Caída (monolito, peñasco, Popo, pluma-cuchilla, estela, Kipanga) | `pintar_aguja.py` |
| El Valle del Ocaso: El Mirador del Ocaso (obelisco, reloj de sol, espejo, Farol de la Hora, arcos, Kivuli) | `pintar_mirador.py` |
| El Valle del Ocaso: Jioni (puesto, Torre del Reloj de Arena, poste, Puerta del Horizonte) | `pintar_jioni.py` |
| Jioni: las casas de cada vecino y las cosas de la calle (fuente, palmera, farolas…) | `pintar_casas_jioni.py` |
| El Valle del Ocaso: Las Dunas de Penumbra (vela, espejo enterrado, Pesa del Oeste, Kivuli) | `pintar_dunas.py` |
| El Valle del Ocaso: El Jardín de los Faroles (Prisma Solar, espejos, prisma, verja, celosía, polilla, Mondo, Pesa del Este, pabellón) | `pintar_jardin.py` |
| El Valle del Ocaso: La Calzada de los Obeliscos (Centinela de Reloj, Saa-Mchanga, Pesa del Sur, pilar) | `pintar_calzada.py` |
| Jioni: la tienda de Kikombe (puesto, Kikombe, iconos del Mercado del Crepúsculo) | `pintar_tienda_kikombe.py` |
| El Valle del Ocaso: El Horizonte Inmóvil (Jua-Giza, contrapeso, candado, pilar, pedestal) y la ilustración del final | `pintar_horizonte.py`, `cinematicas_ocaso.py` |
| Asterhaul: El Núcleo de la Estrella (Corazón, Puerta Triple, pozo) | `pintar_nucleo.py` (y la ilustración del final en `cinematicas_asterhaul.py`) |
| Efectos y ambientes | `crear_sonidos.py [nombres]` |
| Música | `componer_musica.py [nombres]` |
| Interfaz de diario | `pintar_interfaz.py`, `pintar_inicio_mesa.py` |
| Ropa de las Artes y cetros (incl. Runa y Cetro del Nexo) | `dibujar_prendas.py` |
| Relieve de los dibujos (luz 2.5D) | `relieve.py --todo` (relanzar al repintar un dibujo del mundo) |
| Modelos 3D por código (Blender 5.2, `-b --factory-startup -P <programa> [-- --vistas <carpeta>]`) | `blender/modelar_casa_granja.py`, `blender/modelar_maisha.py`, `blender/modelar_mzee_shamba.py`; lo común (malla base de Blender Studio, ropa, esqueleto, pesos, animación con IK, exportación) en `blender/aparejo.py`. Personajes y criaturas orgánicas **siempre sobre malla base** (contrato del Kitovu) |

Para comprobar el arte, mira los PNG que salen (abrirlos con la herramienta de leer imágenes).

## Diálogos
Personas, no guías: que interrumpan, duden, bromeen, malinterpreten y hablen de lo suyo; cada cual con su manía y sin acabar en
sentencia. Maisha contesta en voz alta con frases cortas: la línea empieza por `@Maisha: `. Nadie habla más de seis líneas seguidas.
La clave de cada personaje es única entre los cinco archivos de `datos/dialogos/` (lo vigila `prueba_dialogos`).

## Mapas
Cada mapa es `datos/mapas/<mapa>.txt` (una letra por casilla de 16 px) + `.puertas` + `.zonas`.
Letras nuevas de los caminos: `0` peña, `"` obstáculo que se abre (pasarela rota / derrumbe / foso / escala de cuerda, según el
`viajero` del nodo Region), `\` puente del reflejo (Lago Espejo), `@` eco perdido, `` ` `` objeto del encargo, `{` casa del viajero, `}` viajero,
`-` `|` `'` puente de piedra, pretil y vado. Puertas: `letra = id, destino, puerta_llegada, salida[, cerrada:marca]`.
El grafo de caminos para la flecha de misiones está en `datos/misiones.json` → `caminos`.

## Pruebas
```
& "C:\Users\iamin\Godot\extraido\Godot_v4.7.2-stable_win64_console.exe" --headless --import --path .
& "C:\Users\iamin\Godot\extraido\Godot_v4.7.2-stable_win64_console.exe" --headless --path . res://pruebas/ejecutar.tscn -- prueba_senda_surcos
```
Hay 54 pruebas (`pruebas/prueba_*.gd`; las del 3D, archivadas en `pruebas/archivo_3d/`); todas deben acabar en «RESULTADO: todo correcto».

## Dónde estamos
Fase 6. Raíz es un mundo libre con caminos con nombre (Sendero del Puente, Las Pasarelas, Camino Cobrizo,
Senda de los Surcos, Cañada del Eco, Orilla de Juncos, Paso de Piedra y La Travesía hechos; el Sendero Olvidado) y el misterio de los 9 ecos perdidos (los 9 hechos).
El Embarcadero Junco está hecho (casa sellada de Bata, Mamba 2 contra 1, transbordador arreglado con poderes) y La Travesía es un viaje en barca con oleadas (cangrejos y anguilas) y la isla del 7.º eco. La Gruta de las Raíces está hecha (oscuridad, sigilo, escudo con J mantenida, espinos y el Guardián). El Paso de Piedra está hecho (el paso, la casa de Nungu, la llave de Corteza, la cueva de las setas con el 8.º eco y Kuvu, la seta que manda, con Nungu). El 9.º eco está en el reflejo del Lago Espejo y el Guardián abre el sendero con las nueve voces. El Sendero Olvidado tiene hecha la subida (nieve, escarcha de la quietud, braseros, estatuas); y los Quietos (estatuas que solo se mueven cuando no las miras); Las Ruinas del Primer Árbol están hechas: la pelea contra el miedo del árbol (despertar las nueve piedras del recuerdo y romper el corazón de Giza), Mauti libre, la Semilla del Primer Árbol y el final de Raíz. Raíz está completo. Fase 7: Sigilia (mundo 2, armiños escribas y el miedo a olvidar; arte en `arte/mundos/sigilia/`); hecho el Paso de la Escarcha entero (nieve honda, ventisca de páginas, Taa el farolero en blanco, la primera ficha del Índice, el sigilo de fuego con U, los faroles rúnicos, las páginas sueltas, la Puerta Sellada, su misión y su música «La nieve que escribe»). Maandiko hecho (partes 1 y 2: con la tienda de Wino y los faroles de Taa); Las Estanterías Colgantes, parte 1 (escaleras rodantes, tinteros, la ficha de Daftari). Maandiko, la ciudad, parte 1 (la ciudad, Kalamu con el trozo del mapa, Mauti, Wino, Taa, los escribas en blanco, los charcos de Tinta Quieta y su música). El Canal de Tinta está entero (Mfereji, Sigilo de Hielo con R para cambiar, compuertas, Ruba y Pweza) y El Observatorio de la Aurora también (terrazas en el cielo, Nyota, Sigilo de Rayo, bobinas y Puentes de Constelación, Saa y Kengele). La Sección Prohibida está hecha (los 12 nombres abren el Gran Archivo, el Triple Sello, la Sombra de Renglón, el Grimorio de Tinta y el final de Sigilia con la Pluma del Primer Nombre): **Sigilia está completo**. El Arte de la Runa (4.ª rama del diario, la despierta Kalamu) y el Cetro del Nexo (nace al final de Sigilia) están hechos. Asterhaul (mundo 3; arte en `arte/mundos/asterhaul/`, diálogos en `datos/dialogos/asterhaul.json`): hecho El Desfiladero del Meteorito (se entra por el este del Kitovu; Mwamba, la Carga Sísmica con I, vagonetas, muros agrietados, Kaa-Jiwe, Mauti tras el derrumbe y la Puerta del Cráter). Mji-Jiwe, la Ciudad del Cráter, parte 1 (tres terrazas, Mhunzi despierta el Arte de la Tierra y da el mapa, 8 artesanos en gris que despiertan con Esquirlas, los 12 Yunques de Memoria, 6 hornos-diapasón, Chuma y Mwamba). Las Galerías de Ámbar están hechas (vías con cambios de agujas, Kito, los Mchimbaji, la Bóveda a oscuras con geodas y el jefe Kifaru de Basalto: la Cadena del Oeste). La Fundición de Escoria está hecha (islas en un lago de escoria, Moto y el Pulso Magnético con O, barcazas, bloques-imán y compuertas, el Kovu y el jefe Nyundo: la Cadena del Este). La Aguja Caída está hecha (terrazas sobre el vacío, Pigo y la Resonancia de Ámbar con P, monolitos cuya nota se contagia, puentes de cristal, peñascos flotantes, los Popo y el jefe Kipanga Astral: la Cadena del Norte): **los tres caminos de Asterhaul y sus tres cadenas están hechos**. El Núcleo de la Estrella está hecho (la Losa se abre con las tres cadenas y los doce yunques; tres Cámaras en orden, la Puerta Triple y el Corazón del Meteorito; Mauti, la semilla mayor y el Cetro del Nexo despierto): **Asterhaul está completo**. Mji-Jiwe, parte 2, también: el Arte de la Tierra (5.ª rama del diario, Opción A) y el Mercado de la Escoria de Chuma. El cuarto mundo (el último) es **El Valle del Ocaso** (`arte/mundos/ocaso/`, diálogos en `datos/dialogos/ocaso.json`): un atardecer parado, zorros fénec (*mbweha*), Luz y Sombra. Hecho El Mirador del Ocaso (se entra por el arco del sur del Kitovu con `nexo_despierto`; el sol se gira con los Relojes de Sol, las sombras de los obeliscos son puentes sobre el vacío, Mwanga el farolillero, los Kivuli que solo se vencen al sol, dos Faroles de la Hora y los espejos del Arco del Atardecer). Jioni, la Ciudad de los Faroles, parte 1 (los Desvelados: con cada Farol de la Hora colgado en la Plaza de los Doce Faroles descansa un vecino; Kibatari, la Torre del Reloj de Arena, las salidas y la Puerta del Horizonte sellada). Las Dunas de Penumbra están hechas (arenas movedizas, Velas de Sombra de cara o de canto, espejos semienterrados que saca la Carga, el puente de cristal y el jefe Kivuli, el Alacrán de Reloj de Arena: la Pesa del Oeste). El Jardín de los Faroles está hecho (la luz del Prisma Solar, espejos de ángulo y un prisma que saca luz violeta, polillas de papel, la verja, la celosía ilusoria del Pabellón del Té, las pasarelas gemelas del Estanque y el jefe Mondo, el Serval de Mil Reflejos: la Pesa del Este). La Calzada de los Obeliscos está hecha (islas sobre el abismo unidas por sombras encadenadas, los Centinelas de Reloj que se quedan de piedra al sol y el jefe Saa-Mchanga, el Autómata Reloj de Arena: la Pesa del Sur); con las tres pesas se abre la Puerta del Horizonte de Jioni. Jioni, parte 2, también: el Mercado del Crepúsculo (la tienda de Kikombe y, con los doce Faroles, la Bendición del Crepúsculo: +1 hoja). El Horizonte Inmóvil también está hecho (el pedestal de las tres pesas, la Pasarela de los Tres Pesos y Jua-Giza, el Sol Encadenado, que no se vence: se suelta; llega Mauti y la Primera Noche): **el Valle del Ocaso y el juego están completos**. Hay luz 2.5D (relieve, día y noche). **HD-2D en marcha**: el espejo `scripts/mundo/hd2d/espejo_hd2d.gd` dibuja cualquier escena en 3D sin cambiar el juego (tecla H). Hay Bestiario con rangos (bronce/plata/oro) y enemigos hechiceros (Bundi, Buibui). El Lago Espejo está hecho (agua turbia, Kambare, quietud, puentes del reflejo, Kimya en la isla y su música). Detalles en `LEEME.md` y `documentacion/decisiones.md`.

## graphify
This project has a knowledge graph at graphify-out/ with god nodes, community structure, and cross-file relationships.

Rules:
- For codebase questions, first run `graphify query "<question>"` when graphify-out/graph.json exists. Use `graphify path "<A>" "<B>"` for relationships and `graphify explain "<concept>"` for focused concepts. These return a scoped subgraph, usually much smaller than GRAPH_REPORT.md or raw grep output.
- If graphify-out/wiki/index.md exists, use it for broad navigation instead of raw source browsing.
- Read graphify-out/GRAPH_REPORT.md only for broad architecture review or when query/path/explain do not surface enough context.
- After modifying code, run `graphify update .` to keep the graph current (AST-only, no API cost).
