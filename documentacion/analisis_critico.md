# Maisha: análisis crítico (22-12-2026)

Hecho con el prompt de `documentacion/prompt_analisis_critico.md`, por Claude (Sonnet 5.6).

**Cómo se ha mirado.** Sobre una copia del proyecto: 52 pruebas automáticas, unas 50 capturas en HD-2D en un Mac con
gráfica Intel Iris Plus 655, medición de rendimiento, hojas de sprites y lectura de diálogos, datos y código. **No se
ha jugado a mano, ni con mando, ni se ha oído el audio.** Las notas sobre sensaciones son provisionales.

## Veredicto

Es un juego muy grande y muy trabajado para quien lo ha hecho, con ilustraciones bonitas, jefes con ideas propias y
una batería de pruebas poco común. Comparado con indies publicados, hoy está en **5 sobre 10**: lo frenan un fallo de
mando que corta Sigilia, un arranque lento, rutas con la misma plantilla, escenarios en HD-2D vacíos o con dibujos
negros, personajes clonados y diálogos que suenan a la misma voz.

| Área | Nota | Firmeza |
| --- | --- | --- |
| Historia y ritmo | 5 | Firme |
| Diálogos | 5 | Firme (muestra) |
| Personajes | 5 | Firme (muestra) |
| Dibujo de personajes, enemigos y jefes | 5 | Firme |
| Construcciones y escenarios | 4 | Firme (muestra) |
| Coherencia visual e iluminación HD-2D | 4 | Firme en este equipo |
| Animaciones | 4 | Provisional (no vistas en movimiento) |
| Combate y controles | 4 | Firme el mando; sensación provisional |
| Enemigos y jefes (mecánicas) | 6 | Provisional (leído, no jugado) |
| Rutas, mapas y puzles | 5 | Provisional |
| Misiones y progresión | 5 | Firme |
| Dificultad y aprendizaje | 5 | Provisional |
| Interfaz y accesibilidad | 4 | Firme |
| Música y sonido | 5 | **Muy provisional (no oído)** |
| Rendimiento | 4 | Firme en este equipo |
| Código y errores | 6 | Firme |
| Primeros 15 minutos | 4 | Provisional (no cronometrado) |

## Lo que Iam pidió

| Promesa | ¿Se cumple? | Prueba |
| --- | --- | --- |
| Diálogos humanos, no robóticos | **A medias** | Hay voces vivas (Tawi, Mbuzi, Mhunzi, Kibatari). Pero 7 escribas dicen «Toma. Te llamas X.» (`sigilia.json:531` a `:1155`), «Ya está. Ya está, ya está. Shhh.» sale igual en `asterhaul.json:1431` y `ocaso.json:879`, y 299 de 1420 líneas llevan puntos suspensivos |
| Ninguna ruta «recado + zona + jefe» | **No** | Ver «Rutas» |
| Edificios y personajes como la casa del castor | **No en todos** | Ver «Construcciones» y «Dibujo» |
| Sin género para Maisha, Mauti y Kimya | **Sí en lo revisado** | Búsqueda automática de adjetivos con género cerca de sus nombres y en frases dirigidas a ellos: sin casos claros. No se han leído las 1420 líneas una a una |

---

## 1. Historia y ritmo — 5

**Funciona:** premisa clara (un espíritu cae, el mundo está gris); cada mundo tiene un miedo propio (olvidar, que el
corazón lata demasiado fuerte, que algo bonito se acabe); el final del sol que «se suelta» en vez de vencerse es la
mejor idea del juego.

| Fallo | Prueba | Por qué perjudica | Solución | Archivos |
| --- | --- | --- | --- | --- |
| Los cuatro finales tienen la misma forma: miedo que encadena, se suelta, Mauti calma | `nucleo_final_mauti` y `horizonte_mauti` empiezan con la misma frase | El cuarto final se ve venir | Que en un mundo Mauti no llegue o se equivoque, y que Maisha tenga que decidir | `datos/dialogos/ocaso.json`, `asterhaul.json` |
| Giza apenas tiene voz propia: se la explica | «Giza era eso. El miedo a que algo bonito se acabe» (`ocaso.json`, `horizonte_mauti`) | Sin antagonista no hay tensión, y la moraleja se dicta | 3 o 4 apariciones de Giza (una por mundo) que actúen; quitar la frase que lo resume | diálogos, `cinematicas.py` |
| El arranque son tareas de granja | Misiones 1 y 2: gallina, noche, zanahorias, pez, tablas, cerca, antes de tener el cetro | Ver área 17 | Ver área 17 | `scripts/mundo/kitovu/kitovu.gd` |

## 2. Diálogos — 5

**Funciona:** frases cortas (media 90 caracteres, máximo 217); hay humor («me has des-piedrado»); los carteles y
objetos cuentan cosas sin discurso (la campana de `aguja_islote_este` es excelente).

| Fallo | Prueba | Por qué perjudica | Solución | Archivos |
| --- | --- | --- | --- | --- |
| Plantillas repetidas | «Toma. Te llamas X.» ×7; «No tengo ninguna Esquirla de Estrella» + «Habrá que buscar» ×8 (`asterhaul.json:498` y siguientes) | Es justo lo que suena a máquina | Una reacción distinta por escriba y artesano | `sigilia.json`, `asterhaul.json` |
| Los maestros explican el mundo en bloque | `mhunzi` (10 líneas seguidas), `kalamu` (12) | Se pulsa sin leer | Máximo 5 líneas seguidas; el resto, preguntando otra vez o mientras se camina | diálogos |
| Varios cuentan igual: miedo, metáfora y cierre redondo | Kalamu, Mhunzi y Mauti cierran en sentencia («lo que queda cuando alguien deja de dar golpes por si acaso») | Todos parecen la misma persona | Dar a cada uno una manía de habla y prohibirle la sentencia a dos de cada tres | diálogos |
| Maisha no responde ni elige nada | `scripts/interfaz/dialogo.gd` no tiene opciones | Las charlas son monólogos | Respuestas de 2 opciones sin consecuencias graves en 10-15 momentos | `dialogo.gd`, diálogos |
| Maisha narra lo que ya se ve | Capturas de llegada: «Maandiko… Hay casas por todas partes, con los tejados dorados llenos de nieve» | Frena y sobra | Recortar a una reacción («Qué silencio») | diálogos |

## 3. Personajes — 5

**Funciona:** oficios y manías reconocibles (Kalamu repite su nombre para no perderlo; Kibatari nunca ha visto la
noche).

| Fallo | Prueba | Por qué perjudica | Solución | Archivos |
| --- | --- | --- | --- | --- |
| Mauti, la relación central, aparece sobre todo al final de cada mundo | `mauti_maandiko`, `mauti_mji_jiwe`, finales | Cuesta quererle | 2 escenas pequeñas por mundo sin relación con la trama | diálogos |
| Muchos vecinos existen para dar un encargo o recibir una esquirla | `misiones.json`: 11 encargos «Busca N cosas» | No se recuerdan | Un cambio visible y una segunda conversación ligada a otro vecino | diálogos, escenas |
| Solo Mzee Shamba tiene retrato con caras | `arte/retratos/` solo tiene `shamba*.png` | El resto habla sin cara | Retratos de 8-10 personajes principales, 3 caras cada uno | `herramientas/`, `dialogo.gd` |

## 4. Dibujo de personajes, enemigos y jefes — 5

**Funciona:** Maisha se lee muy bien; varios jefes tienen silueta propia (Kengele, Saa, Grimorio, la Cosechadora,
Jua-Giza, Nyundo); las ilustraciones de la historia son de lo mejor del juego.

| Fallo | Prueba | Por qué perjudica | Solución | Archivos |
| --- | --- | --- | --- | --- |
| Personajes clonados | `arte/personajes/aldeanos/`: castores (`artesano_a/b/c`, `mwamba`, `mhunzi`, `chuma`, `kito`, `moto`, `pigo`) con el mismo cuerpo; los 7 vecinos fénec, igual con otro color; armiños casi iguales | No se distingue quién es quién | Cuerpo, postura y un objeto grande propios por personaje | `dibujar_aldeanos.py` |
| Fénecs y escribas en blanco muy planos | Fénec: un triángulo de ropa y una bola. «Blancos»: silueta lila sin rasgos | Por debajo de Maisha y de Shamba | Brazos, pies, pliegues y cara | `dibujar_aldeanos.py` |
| Enemigos diminutos | `arte/zonas/*/mende.png`, `bundi.png`; `ruba`, `popo`, `sombra_renglon` | A 640×360 son manchas | Subir tamaño o contorno claro | `pintar_hechiceros.py`, `pintar_canal.py`, `pintar_aguja.py` |
| En las ilustraciones el cetro parece un pico de pato | `arte/historia/9_pembe_libre.png` y `11_cosecha_libre.png`: la punta naranja tapa la cara | Maisha no parece Maisha | Separar el cetro de la cara | `cinematicas*.py` |
| Polilla muy pixelada comparada con el resto | `arte/mundos/ocaso/jardin/polilla.png` | Se ve de otro juego | Redibujar a la misma densidad | `pintar_jardin.py` |

## 5. Construcciones y escenarios — 4

**Funciona:** la casa de Shamba por dentro (captura), casa de Bata, almacén, taller, casa-seta y casa de Kalamu están
a buen nivel.

| Fallo | Prueba | Por qué perjudica | Solución | Archivos |
| --- | --- | --- | --- | --- |
| Edificios muy por debajo del listón | `ocaso/jioni/casa.png` (cubo, tejado, puerta), `sigilia/maandiko/casa_escriba.png`, `asterhaul/mji_jiwe/casa.png`, frente a la casa del castor (`documentacion/almacen_vs_castor.png`) | Las ciudades son lo que más se recuerda | 2-3 variantes por ciudad con porche, objetos, desgaste y luz | `pintar_jioni.py`, `pintar_maandiko.py`, `pintar_mji_jiwe.py` |
| Ciudades casi vacías | Captura de Jioni: dos casas iguales y suelo liso | No parece habitada | Calles, puestos, tiestos, farolas, ropa tendida | `datos/mapas/jioni.txt`, `maandiko.txt` |
| El suelo del Ocaso parece lava | Capturas de Jioni y El Mirador: manchas naranjas y moradas sin textura de piedra ni de arena | No se sabe qué se pisa ni qué es vacío | Losas y arena con junta y grano; vacío con profundidad | `pintar_suelo.py` |
| Árboles en escalera y setos como manchas | Prados (borde oeste en diagonal) y Jardín de los Faroles (media pantalla de bolas oscuras iguales) | Se nota la cuadrícula | 3 variantes, desplazamiento al azar, claros | `espejo_hd2d.gd`, mapas |

## 6. Coherencia visual e iluminación HD-2D — 4

**Funciona:** interior de la granja cálido y coherente; las sombras dan volumen; la lava de la Fundición impresiona.

| Fallo | Prueba | Por qué perjudica | Solución | Archivos |
| --- | --- | --- | --- | --- |
| Objetos que salen casi negros | Capturas: el puesto en ruinas de Cuna de Musgo es una silueta negra; en los Prados, troncos y piedras parecen cajas negras | Parece un error | Luz mínima ambiente; comprobar normales y sombreado de esos objetos | `espejo_hd2d.gd`, `edificios_hd2d.gd` |
| El juego se ve distinto según el motor gráfico | Misma escena: con Vulkan (el de `project.godot:174`) sale lavada y con neblina; con OpenGL, saturada | El color que pintó el artista no llega a todos | Elegir un motor, probarlo en equipo modesto, ajustar niebla | `project.godot`, `espejo_hd2d.gd` |
| Errores gráficos en este Mac | 19 «Couldn't create Vulkan compute pipelines»; en 1 de 2 sesiones largas el juego se cerró (`VkResult error -4`) | Cierres a quien tenga un Mac Intel | Usar el motor «Compatibility» (al menos en Mac Intel) | `project.godot`, `export_presets.cfg` |
| Zonas oscuras ilegibles | Gruta: pantalla casi negra (es a propósito, pero no se ve el camino) | Frustra | Halo mínimo alrededor de Maisha y opción de brillo | `scripts/mundo/gruta_raices.gd` |
| Maisha ocupa muy poco | Unos 20-25 px de 360 de alto | Expresiones y ropa no se ven | Acercar algo la cámara en aldeas e interiores | `espejo_hd2d.gd` |

## 7. Animaciones — 4 (provisional)

**Funciona:** Maisha tiene andar y correr (6 fotogramas, 3 direcciones), reposo, despertar, celebrar, sorpresa.

| Fallo | Prueba | Por qué perjudica | Solución | Archivos |
| --- | --- | --- | --- | --- |
| Golpe sin fuerza: el cuerpo casi no cambia | `maisha_golpe_abajo/arriba/lado.png`: 3 fotogramas casi idénticos | El golpe es lo que más se repite | 5 fotogramas: anticipar, golpear estirando, recuperar | `dibujar` de Maisha, `maisha.gd` |
| Daño de 2 fotogramas, sin animación de caída | `recibir_danio` pone `reposo_` al caer (`maisha.gd`) | Morir no se entiende | Animación de caer | ídem |
| Vecinos solo de frente | `*_frente.png` y `*_anim.png` | Se quedan como muñecos | Girarse hacia Maisha en los principales | `dibujar_aldeanos.py` |

## 8. Combate y controles — 4

**Funciona:** golpe que recarga Aliento, semilla que también hace daño a Maisha, escudo manteniendo J, números en un
solo archivo (`reglas_combate.gd`), golpes con parón y temblor.

| Fallo | Prueba | Por qué perjudica | Solución | Archivos |
| --- | --- | --- | --- | --- |
| **Con mando no se puede cambiar de Sigilo** | `project.godot:140`: `cambiar_sigilo` solo tiene la tecla R; `maisha.gd:170` es el único sitio que la usa | Sigilia exige fuego, hielo y rayo: **con mando no se puede terminar** | Añadir botón (por ejemplo cruceta o RB mantenido) y una prueba que exija mando en cada acción | `project.godot`, `pruebas/` |
| Las ayudas solo enseñan teclas | Capturas: «WASD, C, J, K, L»; lecciones «Pulsa J»; `misiones.json` «(U)», «(O)» | Con mando no se sabe qué pulsar | Detectar el último aparato usado y cambiar los rótulos | `hud_combate.gd`, `leccion.gd`, `mochila.gd`, datos |
| Reparto incómodo | Sopa en pulsar el stick derecho, Resonancia en el izquierdo, correr manteniendo LB | Sopas tiradas sin querer | Reorganizar y permitir reasignar | `project.godot`, `menu_pausa.gd` |
| No hay esquiva y el golpe no tiene variación | Solo golpe de daño 1; la única defensa rápida es el Latido (35 de Aliento) o el escudo | Combate plano en un juego de 4 mundos | Paso esquivando corto y un tercer golpe fuerte | `maisha.gd`, `reglas_combate.gd` |
| Acción sin uso | `cambiar_explosivo` en `project.godot`, ningún script la lee | Resto de prototipo | Borrarla | `project.godot` |

## 9. Enemigos y jefes (mecánicas) — 6 (provisional)

**Funciona:** cada jefe tiene un truco: Pembe se clava en árboles, Konokono se traga semillas, la Cosechadora se rompe
por partes, Mondo se esconde entre reflejos, Jua-Giza se suelta. Avisos en el suelo y Bestiario con rangos.

| Fallo | Prueba | Por qué perjudica | Solución | Archivos |
| --- | --- | --- | --- | --- |
| Patrón común «esperar aviso → queda abierto → pegar» | `reglas_combate.gd`: `*_AVISO`, `*_ATURDIDO`, `*_ATASCADO` en casi todos | A partir del sexto jefe se reconoce | 3 o 4 jefes con otra regla (perseguir, proteger, huir, pelear con ayuda) | `scripts/enemigos/` |
| Enemigo común de piedra muy simple | `petrino.gd`: vagar, perseguir, dañar al tocar | Las purgas aburren | Ataque con aviso propio y oleadas mezcladas | `petrino.gd`, `zona_corrupta.gd` |
| Daño por contacto | `petrino.gd` | Se siente injusto | Daño solo durante la embestida | ídem |

## 10. Rutas, mapas y puzles — 5 (provisional)

**Funciona:** muchas mecánicas nuevas de verdad (espejos, sombras como puentes, lago que refleja si te quedas quieto,
Quietos, imanes, resonancia). Raíz tiene rutas con forma propia (La Travesía, la casa del armario).

| Fallo | Prueba | Por qué perjudica | Solución | Archivos |
| --- | --- | --- | --- | --- |
| **Asterhaul repite la misma plantilla 3 veces** | `misiones.json`: Galerías, Fundición y Aguja = «Mira qué le pasa a…» → recuperar su esquirla → devolverla → aprender poder → jefe → cadena | Es lo que Iam pidió evitar | Cambiar el orden y el final de dos: una sin jefe (huida o puzle final), otra empezando por el jefe | `datos/misiones.json`, mapas, escenas |
| Ocaso repite otra 3 veces | Dunas, Jardín y Calzada: llegar → puzle de luz → jefe → pesa | Igual | Una de las tres entrega la pesa por una historia, no por pelea | ídem |
| Raíz temprana repite «purga las zonas {n}/{total} → jefe» | Bosque, Ciénaga y Campo en `misiones.json`; `.zonas` = 2-3 arenas + jefe | Cansa justo al principio | Convertir una arena de cada uno en otra cosa | `*.zonas`, escenas |

## 11. Misiones y progresión — 5

**Funciona:** diario claro, flecha de objetivo, 5 ramas de 6 niveles con efecto visible, tienda.

| Fallo | Prueba | Por qué perjudica | Solución | Archivos |
| --- | --- | --- | --- | --- |
| 11 de 41 misiones son encargos y casi todos «busca N y llévalo» | `misiones.json` | Recado | Dejar 4 y convertir el resto en escoltar, decidir o resolver | `misiones.json` |
| Muchas mejoras son décimas invisibles y nombres repetidos | `artes.json:87` «Semilla ligera II»; «Mano firme»/«Mano ligera» | Subir de nivel no emociona | Menos niveles, cada uno cambia cómo se juega | `datos/artes.json`, `artes.gd` |
| Precios pensados «para más adelante» | `artes.gd`: «Se ajustará al final» junto a `COSTES` | Equilibrio sin cerrar | Contar la Esencia total y ajustar | `artes.gd`, `artes.json` |

## 12. Dificultad y aprendizaje — 5 (provisional)

**Funciona:** lecciones que paran el juego al estrenar cada golpe; al caer en una zona se reinicia al momento desde el
borde (`zona_corrupta.gd`, `_reiniciar_tras_caida`); escudo y sopa.

| Fallo | Prueba | Por qué perjudica | Solución | Archivos |
| --- | --- | --- | --- | --- |
| Sin modos de dificultad ni ayudas | Menú de pausa (captura): solo volumen, temblores, objetivo | Quien no puede con un jefe, abandona | Opciones: daño reducido, más Aliento, saltar pelea tras 3 caídas | `menu_pausa.gd`, `estado.gd` |
| Controles que se acumulan (U, I, O, P, R) sin repaso | `HABILIDADES` en `mochila.gd` | Al volver tras unos días no se recuerdan | Repetir la lección desde el diario | `leccion.gd`, `mochila.gd` |

## 13. Interfaz y accesibilidad — 4

**Funciona:** diario y menús bonitos y con estilo; texto de diálogo grande y con buen contraste; se pueden quitar
temblores.

| Fallo | Prueba | Por qué perjudica | Solución | Archivos |
| --- | --- | --- | --- | --- |
| La portada dice «v0.6 · prototipo» | `scripts/interfaz/inicio.gd:18`; captura | El juego se declara sin terminar (`project.godot` dice 1.0.0) | Poner la versión real | `inicio.gd` |
| Sin velocidad de texto ni texto instantáneo | `dialogo.gd:27` fija 45 letras/s | Lectores lentos o rápidos sufren | Opción en pausa | `dialogo.gd`, `menu_pausa.gd` |
| Sin reasignar controles | `menu_pausa.gd` | Accesibilidad básica en PC | Pantalla de controles | ídem |
| Letra pequeña en el diario y pie de teclas | Capturas de la mochila a 640×360 | Ilegible en portátil o televisión | Letra mayor y opción de interfaz grande | `mochila.gd`, `piel.gd` |
| Solo en español | No hay traducciones en `scripts/` | Cierra casi todo el mercado | Más adelante: pasar textos a claves | todo el texto |

## 14. Música y sonido — 5 (muy provisional: no se ha oído)

Basado solo en archivos: música distinta por sitio y por jefe (más de 60 pistas), ambientes y volumen separado.

| Posible fallo | Prueba | Por qué perjudicaría | Solución | Archivos |
| --- | --- | --- | --- | --- |
| Bucles cortos | `combate.ogg` 33 s, `jefe.ogg` 39 s, `jefe_pembe.ogg` 36 s, `prados.ogg` 40 s | Cansan en peleas largas | Duplicar duración con una segunda parte | `componer_musica.py` |
| Todo sintetizado por código | `herramientas/sintetizador.py` | Riesgo de timbre plano | Que Iam lo escuche y marque las 10 peores | `audio/` |

## 15. Rendimiento — 4

Medido con `pruebas/medir_rendimiento.gd` en HD-2D, OpenGL, Intel Iris Plus 655, a 640×360:

| Escena | Carga (s) | FPS | ms de scripts | Nodos |
| --- | --- | --- | --- | --- |
| prados_del_eco | 6,8 | 41 | 10,0 | 2813 |
| cuna_de_musgo | 3,3 | 48 | 7,1 | 983 |
| bosque_cobrizo | 2,7 | **26** | 16,2 | 4023 |
| la_travesia | 3,4 | **26** | 16,6 | 4389 |
| cienaga_quieta | 2,9 | 37 | 10,3 | 2479 |
| maandiko | 4,2 | 100 | 2,6 | 629 |
| sendero_olvidado | 3,8 | 82 | 3,5 | 1061 |
| lago_espejo | 3,5 | 40 | 9,0 | 2056 |

Con Vulkan: bosque_cobrizo 37 FPS y cuna_de_musgo 30 (con picos de 74 ms). Las capturas y medidas se hicieron con
las pruebas corriendo de fondo, así que pueden salir algo bajas.

| Fallo | Prueba | Por qué perjudica | Solución | Archivos |
| --- | --- | --- | --- | --- |
| Menos de 60 FPS en la mayoría de escenas medidas | Tabla | Un juego de píxeles a tirones | Actualizar en el espejo solo lo que se mueve o se ve | `espejo_hd2d.gd` |
| Cargas de 3-7 s entre zonas | Tabla | Ir y volver pesa | Construir el espejo por partes y reutilizar | `espejo_hd2d.gd` |

## 16. Código y errores — 6

**Funciona:** 52 pruebas, **51 pasan a la primera**; comentarios claros; números del combate centralizados.

| Fallo | Prueba | Por qué perjudica | Solución | Archivos |
| --- | --- | --- | --- | --- |
| Una prueba falla a veces | `prueba_seccion_prohibida`: «repta hacia Maisha y se le lanza». Repetida sola 2 veces, pasa | Un fallo real podría ignorarse | Esperar al estado y no al tiempo | `pruebas/prueba_seccion_prohibida.gd` |
| Archivos enormes | `espejo_hd2d.gd` 2362 líneas, `mochila.gd` 2023, `edificios_hd2d.gd` 1747 | Cada cambio es arriesgado | Partir por tema cuando se toquen | esos |
| Restos del experimento 3D | `scripts/mundo/*_3d.gd`, `escenas/mundo_3d/`, `modelos/` (23 MB) | Confunden y van en la exportación los guiones | Ya está en la rama archivada: borrar de `main` si Iam quiere | esos |
| Las pruebas no cubren mando ni gráficos | El fallo de `cambiar_sigilo` pasa las 52 | Falsa seguridad | Prueba de mapa de entrada | `pruebas/` |
| «Recursos en uso al salir» | 15 registros de prueba terminan con ese aviso | Menor | Revisar con `--verbose` | — |

## 17. Primeros 15 minutos — 4 (provisional, sin cronometrar)

Orden visto: portada → 3 frases de introducción → Maisha piensa 6 líneas → sigue una chispa → llama a la puerta →
atrapa una gallina → pasa la noche → zanahorias → pez → tablas → cerca → **entonces** el cetro y el primer combate.

| Fallo | Prueba | Por qué perjudica | Solución | Archivos |
| --- | --- | --- | --- | --- |
| Demasiado tarde para pelear | `misiones.json`, misiones 1 y 2: 14 pasos antes de las manchas | En una demo, se cierra antes de ver lo bueno | Un susto con combate a los 3 minutos; dejar 1 tarea de granja | `kitovu.gd`, `kitovu.json`, `misiones.json` |
| Primera imagen apagada | Capturas `kitovu`: gris, sin nada que hacer salvo leer | La primera impresión es la peor zona del juego | Enseñar antes color: el Arco a lo lejos o una ilustración en movimiento | `kitovu.gd` |

---

## Todas las mejoras, por prioridad

Impacto y esfuerzo de 1 a 10.

| Nº | Mejora | Área | Impacto | Esfuerzo | Riesgo | Cómo comprobarlo |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Botón de mando para cambiar Sigilo y prueba que lo exija a toda acción | Controles | 10 | 1 | Bajo | La prueba falla si una acción no tiene botón; terminar la Sección Prohibida con mando |
| 2 | Ayudas según teclado o mando | Controles | 8 | 4 | Bajo | Capturas con mando sin ninguna letra de teclado |
| 3 | Motor gráfico estable en Mac Intel y mismo color en todos | HD-2D | 9 | 2 | Medio: cambia el aspecto | 30 min sin cierres ni errores; capturas antes/después |
| 4 | Arreglar objetos negros (puesto en ruinas, troncos) | HD-2D | 7 | 3 | Bajo | Captura de Cuna de Musgo y Prados |
| 5 | Primer combate en los 3 primeros minutos | Arranque | 9 | 4 | Medio: rompe marcas y pruebas | Cronómetro con alguien nuevo; `prueba_kitovu` pasa |
| 6 | 60 FPS en bosque y travesía; cargas < 2 s | Rendimiento | 8 | 6 | Medio | `medir_rendimiento hd2d` |
| 7 | Versión real en la portada | Interfaz | 4 | 1 | Ninguno | Captura |
| 8 | Quitar frases repetidas y monólogos largos | Diálogos | 8 | 4 | Bajo (pruebas que miren textos) | `grep` sin repeticiones; Iam lee una muestra |
| 9 | Romper la plantilla en una ruta de Asterhaul y una del Ocaso | Rutas | 8 | 8 | Alto: toca misiones, marcas y pruebas | Tabla de estructuras sin dos iguales |
| 10 | Suelo del Ocaso con material reconocible | Escenarios | 7 | 4 | Bajo | Captura de Jioni y Mirador |
| 11 | Poblar Jioni, Maandiko y Mji-Jiwe; casas al nivel del castor | Escenarios | 7 | 7 | Bajo | Capturas lado a lado |
| 12 | Cuerpos propios para vecinos clonados | Dibujo | 7 | 6 | Bajo | Hoja de siluetas en negro: se distinguen |
| 13 | Velocidad de texto y reasignar controles | Accesibilidad | 6 | 4 | Bajo | Prueba de ajustes guardados |
| 14 | Opciones de ayuda de dificultad | Dificultad | 6 | 4 | Bajo | Prueba con la opción activa |
| 15 | Golpe y caída mejor animados | Animación | 7 | 4 | Bajo | `prueba_maisha_animaciones` y vídeo |
| 16 | Esquiva y golpe final | Combate | 7 | 5 | Alto: cambia el equilibrio | Jugarlo; todas las pruebas de jefes |
| 17 | Enemigo común con ataque avisado, sin daño por contacto | Enemigos | 6 | 4 | Medio | `prueba_combate` |
| 18 | Retratos para 8-10 personajes | Personajes | 6 | 6 | Bajo | Capturas de diálogo |
| 19 | Escenas pequeñas con Mauti y presencia de Giza | Historia | 7 | 5 | Bajo | Lectura de Iam |
| 20 | Respuestas elegibles | Diálogos | 5 | 5 | Medio | Prueba de diálogo |
| 21 | Árboles y setos sin patrón | Escenarios | 5 | 3 | Bajo | Captura |
| 22 | Menos encargos de «busca N» | Misiones | 6 | 7 | Medio | `prueba_misiones`, `prueba_encargos` |
| 23 | Separar el cetro de la cara en ilustraciones | Dibujo | 4 | 2 | Ninguno | Mirar los PNG |
| 24 | Alargar bucles de combate y jefes (tras escucharlos) | Música | 4 | 4 | Bajo | Duración y oído de Iam |
| 25 | Arreglar la prueba inestable; quitar restos 3D y la acción sin uso | Código | 3 | 2 | Bajo | 52/52 tres veces seguidas |

## Lo que no se ha revisado

- Audio: no se ha escuchado nada.
- Sensación al jugar y con mando: no se ha jugado a mano ni terminado ninguna ruta a mano. El tiempo de los primeros
  15 minutos no está cronometrado.
- Animaciones en movimiento: solo hojas de fotogramas.
- Diálogos: muestra y búsquedas, no las 1420 líneas. Mapas: no se han recorrido las 43 escenas, solo unas 15.
- Windows, exportación final y otros equipos.
- La escena `casa_shamba` y las aldeas se vieron con marcas puestas a la fuerza, no llegando jugando.

**Archivos:** solo se han creado este informe y `documentacion/prompt_analisis_critico.md`. Las pruebas y capturas se
hicieron en una copia temporal; el proyecto no ha cambiado por ellas.
