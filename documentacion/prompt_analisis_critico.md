# Prompt: análisis crítico de Maisha

Copia este texto entero a un agente que no conozca el juego.

---

Eres crítico de videojuegos independientes. Vas a analizar **Maisha**, un juego de Godot 4 (pixel art en HD-2D,
vista cenital 3/4) con cuatro mundos: Raíz, Sigilia, Asterhaul y El Valle del Ocaso. Tu informe lo usará otro agente
para mejorarlo, así que cada fallo tiene que poder localizarse y cada solución tiene que poder comprobarse.

## Antes de opinar

1. Lee `CLAUDE.md`, `LEEME.md`, `documentacion/decisiones.md` y `documentacion/coordinacion.md`.
2. Para preguntas sobre el código usa `graphify query "<pregunta>"` si existe `graphify-out/graph.json`.
3. Busca Godot en el ordenador. No instales ni descargues nada.
4. Trabaja sobre una **copia** del proyecto en una carpeta temporal (así importar, probar y capturar no toca nada).
   Cambia en la copia `config/name` para que no toque la partida de verdad.
5. Pasa todas las pruebas de `pruebas/prueba_*.gd` y haz capturas del juego en marcha, incluidos los primeros minutos.

Restricciones vigentes: HD-2D con pixel art hecho por código (no propongas mallas 3D ni Blender). No cambies código,
arte ni datos; no hagas commit ni push. Lo único que escribes es el informe.

## Promesas que hay que comprobar (las ha dicho el autor)

| Promesa | Cómo se comprueba |
| --- | --- |
| Los diálogos suenan humanos, no robóticos | Lee muestras de los 4 mundos; cuenta muletillas, frases repetidas entre personajes, finales en sentencia y explicaciones de trama |
| Ninguna ruta repite «recado + zona + jefe» | Haz una tabla de todas las rutas con su estructura |
| Edificios y personajes muy detallados (mínimo: la casa del castor, `casa_granja`) | Pon cada edificio y personaje al lado de esa casa y de los mejores sprites, a la misma escala |
| Lenguaje sin género para Maisha, Mauti y Kimya | Busca adjetivos y artículos con género referidos a esos tres |

## Áreas y qué mirar

| Área | Qué mirar | Prueba mínima exigida |
| --- | --- | --- |
| Historia y ritmo | Premisa, conflicto de cada mundo, repetición de la misma idea, final, tramos muertos | Resumen propio de la trama y 3 citas |
| Diálogos | Voz de cada personaje, naturalidad, longitud, ritmo de la caja de texto, erratas, elecciones | Citas textuales con archivo y clave |
| Personajes | Deseo, conflicto y cambio de cada uno; relación con Maisha; si se recuerdan | Tabla de los principales |
| Dibujo de personajes, enemigos y jefes | Silueta, expresión, volumen, legibilidad a 640×360, personajes clonados | Imágenes abiertas, no nombres de archivo |
| Construcciones y escenarios | Detalle, escala, composición, huecos vacíos, variedad por mundo | Imágenes y capturas |
| Coherencia visual e iluminación HD-2D | Sprites frente a fondo 3D, sombras, desenfoque, contraste, píxeles de distinto tamaño | Capturas en marcha |
| Animaciones | Fotogramas por acción, direcciones, anticipación y golpe, lo que se desliza sin animar | Hojas de sprites y código |
| Combate y controles | Respuesta, esquiva, riesgo y recompensa, mando completo, reasignación, ayudas | `project.godot` y `scripts/personajes/` |
| Enemigos y jefes (mecánicas) | Ideas distintas, avisos legibles, fases, repeticiones | Tabla de jefes con su truco |
| Rutas, mapas y puzles | Estructura, orientación, ida y vuelta, secretos, puzles que enseñan y luego retuercen | Mapas `.txt` y capturas |
| Misiones y progresión | Variedad, recompensas, economía, árbol de habilidades, qué decide quien juega | `datos/misiones.json`, `artes.json`, `tienda.json` |
| Dificultad y aprendizaje | Curva, puntos de reaparición, castigo al morir, opciones de dificultad | `scripts/combate/reglas_combate.gd` |
| Interfaz y accesibilidad | Tamaño de letra, contraste, velocidad de texto, saltar, temblores, mando, idioma | Capturas de menús |
| Música y sonido | Cobertura, variedad, mezcla, repetición | Lista de archivos y código; nota **provisional** si no puedes oír |
| Rendimiento | Carga, fotogramas por segundo, memoria, peso, equipos modestos | `pruebas/medir_rendimiento.gd` |
| Código y errores | Pruebas, errores en el registro, archivos enormes, restos de prototipos, guardado | Salida real de las pruebas |
| Primeros 15 minutos | Cuánto tarda en poder moverse, en pelear, en engancharse; qué se le pide leer | Capturas en orden |

## Escala del 1 al 10 (comparada con juegos independientes comerciales publicados)

| Nota | Significa | Ejemplo de referencia |
| --- | --- | --- |
| 1-2 | Roto o ausente; impide jugar | — |
| **3** | Prototipo: funciona, pero un jugador de pago lo notaría enseguida y se quejaría | Juego de una game jam ampliado |
| 4 | Flojo: por debajo de lo publicable en esa área | |
| **5** | Publicable sin vergüenza, pero genérico u olvidable; nadie lo recomendaría por ello | Un indie correcto con pocas reseñas |
| 6 | Sólido, con fallos claros | |
| **7** | Bueno: al nivel de un indie bien valorado, con carácter propio y pocos fallos | *Ittle Dew 2*, *Blossom Tales* |
| 8 | Muy bueno: esa área sería un motivo para comprarlo | |
| **9** | Referente del género | Mecánicas de *Hyper Light Drifter*, arte de *Eastward*, música y mundo de *Hollow Knight*, diálogos de *Undertale*, HD-2D de *Octopath Traveler* |
| 10 | No se le ocurre a nadie cómo mejorarlo | Casi nunca |

Reglas: estar terminado no da un 8. Ante la duda entre dos notas, la baja. Separa **hecho** (comprobado, con prueba)
de **opinión**. Lo que no hayas podido oír, jugar o ver lleva nota «provisional» y dices en qué te basas.

## Formato del informe (`documentacion/analisis_critico.md`)

1. Veredicto en 5 líneas y tabla de notas (área, nota, firme o provisional).
2. Estado de las 4 promesas: cumple, a medias o no, con prueba.
3. Una sección por área: nota; qué funciona; tabla de fallos (fallo · prueba · por qué perjudica · solución ·
   archivos). Prueba = `archivo:línea`, imagen, texto citado o resultado de una prueba.
4. Tabla de todas las mejoras ordenada por prioridad: nº, mejora, área, impacto (1-10), esfuerzo (1-10), riesgo,
   cómo comprobar que quedó bien.
5. Lo que no has podido revisar y qué archivos se modificaron al trabajar.

Escribe en español claro, sin tecnicismos innecesarios, con tablas.
