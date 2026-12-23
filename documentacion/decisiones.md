# Registro de decisiones

Las decisiones van al GDD (sección «Registro de decisiones»). Cuando no hay acceso al GDD, se apuntan aquí y luego
se pasan.

| Fecha | Decisión | Motivo |
| --- | --- | --- |
| 2026-10-23 | **Las hojas canónicas de Gemini mandan sobre las fichas de texto**: Maisha descalza con capa doble y melena; Shamba pardo con sombrero cónico y la azada arriba del bastón; carretilla de morros sobre la rueda; pozo de sillares; espantapájaros de saco; árbol de tronco trenzado; portal en ojiva con el nudo atado a sus patas. | Lo dice el contrato del Kitovu: la imagen canónica es la referencia; las fichas de texto eran anteriores. |
| 2026-10-23 | **El Petrino es un jabalí de placas** (hoja canónica de Gemini): las grietas violetas son un núcleo que brilla bajo placas de basalto separadas, así brillan justo por las juntas y se mueven con el cuerpo. | Lo pide la hoja canónica; el modelo anterior (bloques negros, cabeza de oso) salía de la ficha de texto. |
| 2026-10-23 | **La casa granja en ruina sale del mismo programa que la viva** (`--ruina`), con las mismas medidas y nodos, y materiales con nombre propio. Se cambia un modelo por otro al purificar el nudo. | Así no se mueve nada al cambiar de estado y cada arreglo de la casa vale para las dos versiones. |
| 2026-10-23 | **El nudo de corrupción lleva esqueleto** (bulbo, cristales, zarcillos) con animaciones `latido` y `purificar` (las agujas se quiebran, los zarcillos se hunden y el bulbo se deshace); el suelo de ceniza va en un nodo aparte (`SueloMarchito`) para poder cambiarlo por césped al purificar. Los glifos del cráter son de material emisivo propio (`glifos_ambar_crater`) para que el juego los haga latir con los tatuajes. | La ficha pide que se purifique con una onda y que los glifos se enciendan a la vez que Maisha despierta. |
| 2026-10-23 | **El espantapájaros del tutorial lleva esqueleto** y animaciones `reposo` (el viento lo mece) y `golpeado` (rebote amortiguado); el resto del atrezo del huerto es estático. | Es el maniquí con el que se aprende a golpear: tiene que reaccionar. |
| 2026-10-23 | **Petrino de Giza en 3D** como criatura de roca: bloques de basalto esculpidos por código (relieve de ruido y caras partidas con planos, sin cilindros), cada uno rígido a su hueso, para que al morir se rompa en pedazos (`muerte_fractura`). Coraza de 5 lajas de pizarra, cabeza en cuña con cuencas violetas y colmillos de sílex. | El paquete de mallas base de Blender Studio solo tiene humanos; una bestia de piedra se anima mejor con bloques rígidos que con piel que se dobla. |
| 2026-10-23 | **Maisha 3D rehecha sobre la malla base** `GEO-body_male_stylized` de Blender Studio, suavizada hacia lo andrógino (hombros algo más estrechos, cintura, cuello y mandíbula más finos) y con el pelo oscuro que pide el contrato. Los Tatuajes de la Memoria se dibujan en 3D (brazo desenrollado, pecho, espalda, cuello) y se pasan a la textura usando la UV profesional de la malla, cuyas 5 baldosas UDIM se juntan en una sola textura de 5120×1024. Conserva los 27 huesos y las 6 animaciones que usa el juego. | El contrato del Kitovu prohíbe cuerpos hechos con cilindros; la reconstrucción anterior sobre malla base había perdido el esqueleto y las animaciones. |
| 2026-10-23 | **Mzee Shamba en 3D** (`modelos/personajes/mzee_shamba.glb`): castor bípedo de 1,45 m construido sobre la malla base `GEO-body_male_stylized` de Blender Studio (piernas cortas, barriga en pera, cabeza grande con hocico). Del concept art: pelaje plateado, ojos dorados, cola de pizarra que apoya en el suelo, herramienta con azadilla. Por petición de Iam, en vez de las hombreras de musgo: gafas redondas de latón sobre el hocico, chaleco de pana ocre, camisa crema arremangada y sombrero de paja. Las prendas copian la forma y los pesos del cuerpo; las manos se colocan con cinemática inversa al crear las animaciones. | Prioridad 1 del contrato del Kitovu. |
| 2026-10-23 | **Maisha en 3D** (`modelos/personajes/maisha.glb`, por código en `herramientas/blender/modelar_maisha.py`): 1,70 m, humanizada y sin género marcado, sin astas, pelo ceniza recogido en la nuca, túnica asimétrica que deja al aire el hombro derecho y el Corazón de Asili, capa corta sobre el hombro izquierdo (pieza aparte), cinturón con bolsas y botas altas. **Tatuajes de la Memoria** en brazos, hombros, cuello y espalda (constelación, espiral, círculo de agua, bandas) en una textura de emisión: dormidos al empezar y encendidos por el juego con cada Eco. Esqueleto de 27 huesos con los nombres de la ficha; cetro anclado a `hand_R` y que se mantiene derecho al estar quieta, caminar y correr. 6 animaciones (`reposo`, `caminar_atento`, `correr`, `golpe_cetro`, `idle_mirar_tatuajes`, `eco_despertar`). ≈ 33 000 triángulos. | Ficha `ref_maisha_mistico.md` con el feedback de Iam (sin cuernos, tatuajes mnemotécnicos). Aún no hay concept art de esta versión: cara, pelo y ropa se ajustarán cuando llegue. |
| 2026-10-11 | Bug: Maisha se quedaba celebrando si una zona se purgaba a mitad de un golpe. Arreglado: al empezar una expresión, el golpe a medias se da por acabado. | Lo encontró Iam en el Kitovu. |
| 2026-10-11 | El proyecto tiene su propio git (dentro de `maisha`). | Antes no había ninguno propio. |
| 2026-10-11 | Primero se hace la **Cañada del Eco** (el camino del Bosque Cobrizo al Lago Espejo, con el 5.º eco) y después el Lago Espejo. | Una cosa cada vez, como los otros caminos. |
| 2026-10-11 | Lo especial del **Lago Espejo**: el reflejo. Algunas cosas solo existen en el reflejo del agua (un puente, un camino escondido, un eco). Encaja con Kimya, la Quietud. | Elegido por Iam. |
| 2026-10-11 | El viajero de la Cañada es **Mbuzi**, una cabra montés pastora. Encargo: tres cencerros que el eco esparció por la cañada. Al devolvérselos descuelga una **escala de cuerda** hasta la cornisa del 5.º eco. | Elegido por Iam. |
| 2026-10-11 | Trazado de la Cañada del Eco aprobado tal cual. Enemigo nuevo: **murciélago de eco** (cuelga de las paredes; su grito en onda rebota en la peña y vuelve). | Elegido por Iam. |
| 2026-10-11 | La cara del acantilado de la Cañada, el doble de alta. Mbuzi: cabra mayor y tranquila, blanca y gris, cuernos curvos, pañuelo rojo y cayado. | Elegido por Iam. |
| 2026-10-11 | Mientras no haya música propia, la Cañada usa «La loma de cobre». El paso al Lago Espejo queda cerrado (marca `camino_lago`) hasta que el lago exista. | Falta ffmpeg en el Mac para guardar música nueva; el lago aún no está hecho. |
| 2026-10-11 | Siguiente: el **murciélago de eco**. El recuerdo del 5.º eco será Maisha, Mauti y Kimya en la cañada gritando sus nombres; el de Kimya no vuelve («la Quietud no tiene eco»). Puente hacia el Lago Espejo. | Elegido por Iam. |
| 2026-10-11 | ffmpeg se instala con pip (`imageio-ffmpeg`, en `requirements.txt`), sin Homebrew ni contraseña. `sintetizador.py` lo encuentra solo. | Iam pidió instalar ffmpeg primero; Homebrew necesitaba la contraseña del Mac. |
| 2026-10-11 | Ilustración del 5.º eco: atardecer en la garganta, los tres en la cornisa gritando hacia la peña; vuelven las ondas de Maisha y Mauti, ninguna de Kimya, que mira el agua quieta del arroyo. | Elegido por Iam. |
| 2026-10-11 | Música de la Cañada: «Lo que la peña devuelve» (flauta y su eco; frase de Kimya sin eco). Sonidos propios del murciélago, la onda, los cencerros y la escala. | Pedido por Iam tras instalar ffmpeg. |
| 2026-10-11 | Lago Espejo: el reflejo se hace real con **quietud** (Maisha quieta ~3 s junto al agua: el lago se vuelve espejo; moverse mucho, golpear o luchar lo rompe). Primero un **minijefe de Giza** enturbia el agua; al vencerlo el lago se aquieta y en la isla aparece **Kimya** (historia, sin pelea). El paso desde la Cañada se abre al escuchar el **5.º eco**. | Elegido por Iam. |
| 2026-10-11 | Trazado del Lago Espejo aprobado. Minijefe: **Kambare, el siluro de cieno** (pez gato de barro y óxido, bigotes como cadenas; nada bajo el agua turbia, salta a la orilla con olas de barro, varado se le puede pegar; en la 2.ª fase escupe chorros de cieno). | Elegido por Iam. |
| 2026-10-12 | Kambare hecho: charca de cieno en medio de la arena, salto con sombra de aviso y ola de barro, varado (cetro 1, semilla 2), fase 2 con chorros de cieno. Al vencerlo, marca `kambare_vencido` y el lago se aclara. Música y sonidos propios. | Diseño aprobado por Iam. |
| 2026-10-12 | Kimya en la isla: solo aparece con el lago en espejo (existe en el reflejo). Conversación con ilustración: en el reflejo de Maisha aparece Mauti. Kimya cuenta que Mauti fue a buscar a quien quería que nada se segara y no volvió, y cómo nació Giza (el miedo a que las cosas acaben las vuelve de piedra). Texto en borrador, pendiente de que Iam lo revise. | Propuesta de Claude. |
| 2026-10-12 | Kimya deja de llamarse «la Quietud»: ahora es **Kimya, el Silencio** (lo que significa *kimya* en suajili). «El Silencio no tiene eco.» La mecánica de quedarse quieta junto al agua sigue llamándose quietud. | A Iam no le gustaba «la Quietud». |
| 2026-10-12 | Música del Lago Espejo: «El agua que recuerda» (una frase del tema de Maisha y su reflejo al revés; al final, la frase de Kimya sin eco). Con ella el lago queda terminado. | Siguiente paso acordado con Iam. |
| 2026-10-12 | Orilla de Juncos (camino de la Ciénaga Quieta al Embarcadero Junco, 64×100, sur → norte): trazado aprobado. Viajera: **Kasia**, la nutria barquera («kasia» = remo en suajili), con gorro de paja y un remo al hombro; encargo: tres remos. Se cruza al banco de arena del 6.º eco **montando en su balsa** (con animación). Enemigo nuevo: **cangrejo de herrumbre** (anda de lado, el cetro rebota en sus pinzas de frente; se le pega por detrás o se le da la vuelta con una semilla). | Elegido por Iam (el nombre Kasia, propuesta de Claude). |
| 2026-10-12 | Revisión de diálogos: Mbuzi y Kimya reescritos con voz propia y detalles concretos (sin frases de sentencia). Corregido el lenguaje con género para Maisha («quieta» → «sin moverse»), también en una línea antigua de Korongo. | Iam pidió diálogos que no parezcan de IA y revisar todo antes de seguir. |
| 2026-10-12 | Revisión del Lago Espejo: orilla con juncos, nenúfares, embarcadero viejo, barca varada y altar de Kimya; isla con piedras talladas y un sauce. Vecino rescatable: **Mdiria**, martín pescador viejo, de piedra junto a la arena; al vencer a Kambare despierta y se queda en el embarcadero. | Iam aceptó las propuestas recomendadas. |
| 2026-10-12 | Orilla de Juncos jugable: Kasia y sus remos, la balsa que cruza sola al banco de arena, el cangrejo de herrumbre. La Ciénaga tiene salida al este. Falta el recuerdo del 6.º eco (pendiente de decidir con Iam) y su música. | Siguiente paso acordado. |
| 2026-10-12 | Arreglado: la flecha de la misión no seguía a lo que se mueve (la chispa, el castor…). Solo se recalculaba cada 0,2 s y guardaba una posición fija; ahora guarda la cosa y lee su posición en cada fotograma, y la flechita de encima se pone según la altura de cada uno. | Lo encontró Iam jugando. |
| 2026-10-12 | Tutorial: lecciones que paran el mundo hasta pulsar la tecla (cetro J junto al espantapájaros; semillas K en la primera mancha, con cámara lenta «¡Sal de la cruz!»; Latido L en la segunda). | Pedido por Iam. |
| 2026-10-12 | Diario nuevo y árbol de habilidades: estilo **noche mágica** (libro de cuero con filigrana dorada, cielo nocturno dentro). Árbol con tronco de raíz dorada y ramas **Raíz**, **Cetro** (nueva) y **Aliento**, y Runa y Tierra dormidas. Nodos normales con **Esencia**; nodos grandes también con **Cristales del Nexo**. Se mejora **desde el diario** en cualquier momento (meditar sigue curando y guardando). | Iam aceptó las propuestas. |

## 2026-10-12 · Diario «noche mágica» y árbol de habilidades
| Decisión | Elegido |
| --- | --- |
| Estilo del diario | Noche mágica: cuero azul, páginas de cielo con estrellas y filigrana dorada |
| Coste de los nodos | Normales con Esencia; los grandes (3 y 6) también con Cristales del Nexo (2 y 4) |
| Dónde se mejora | Desde el diario, en cualquier momento (meditar sigue curando y guardando) |
| Ramas | Raíz, Cetro (nueva), Aliento; Runa y Tierra dormidas |

## 2026-10-12 · El sexto eco y la música de la Orilla
| Decisión | Elegido |
| --- | --- |
| Recuerdo del 6.º eco | «La despedida»: Mauti se va en barca río arriba (a buscar a quien no quería que nada se segara); Maisha se queda con la linterna encendida en la orilla para que sepa volver. Ilustración `18_eco_orilla` |
| Música de la Orilla de Juncos | «La linterna en la orilla», una barcarola en seis (sol mayor) |
| `.agents/` y `skills-lock.json` | Ignorados en git (son las skills de Iam, no parte del juego) |
| Embarcadero Junco (trazado) | Propuesta de Claude: 96×72 (`crear_embarcadero`, boceto `documentacion/boceto_embarcadero_junco.png`), pueblo de barqueros, transbordador varado, la dársena con el jefe, 3 zonas, 3 secretos. Pendiente de Iam: jefe, vecino y cómo se abre |

## 2026-10-12 · Embarcadero Junco
| Decisión | Elegido |
| --- | --- |
| Cómo se abre | Al escuchar el 6.º eco (el barrizal de la orilla se seca) |
| Jefe de la dársena | **Mamba, el cocodrilo de herrumbre**: flota como un tronco y salta a morder la plataforma; si se le esquiva, se le clavan los dientes en un poste y el cetro le hace daño |
| Vecino | **Bata, el pato barquero**: de piedra junto a la dársena; arregla el transbordador y abre La Travesía |
| Hecho en este paso | Mapa, suelo, pueblo de barqueros (casas, grúa, almacén), transbordador, Bata, textos y prueba. Mamba y el arreglo del transbordador, en el paso siguiente |
| Mamba hecho | Pelea con 4 postes de amarre en la plataforma, raya de aviso, coletazo en la fase 2; música y sonidos propios. Pendiente: patas más gruesas y raya del aviso más visible |

## 2026-10-13 · Análisis de Iam y fallos
| Decisión | Elegido |
| --- | --- |
| Normas nuevas | Edificios al nivel de la casa del castor; cada ruta con historia y mecánica propias (no recado + zona + jefe); diálogos más humanos; más enemigos con rango |
| Fallo «no puede correr» / «se queda bugueado» | Causa encontrada: la cámara lenta y el parón de impacto se pisaban y el juego quedaba lento. Ahora solo `Impacto` cambia la velocidad |

## 2026-10-13 · Embarcadero con historia propia
| Decisión | Elegido |
| --- | --- |
| Construcciones | Casas, almacén, grúa y transbordador rehechos al nivel de la casa del castor |
| Rescate de Bata | Ya no es estatua: está encerrado vivo en su casa sellada por raíces. Se siguen las venas violetas hasta un nudo de Giza tapado por sacos; Latido para apartarlos, semilla para reventarlo |
| Pelea contra Mamba | 2 contra 1: Bata en su barca sujeta a Mamba con la pértiga contra el borde |
| Arreglar el transbordador | Con los poderes: semilla junto al boquete → juncos tejidos; Latido pegado al casco → la endereza. Sin recados |
| La Travesía | Viaje en el transbordador: la barca sube sola, Maisha en la cubierta, Bata con la pértiga; atraca en el muelle de piedra de la Gruta. Faltan oleadas y el 7.º eco en la isla |
| La Travesía, oleadas | Cangrejos que trepan por la borda; anguilas de óxido (nuevas) que saltan por encima de la cubierta (golpe en el aire las tumba) |
| 7.º eco | En la isla: Mauti llega a la Gruta y deja su hoja de cobre bajo una piedra para Maisha (objeto clave «hoja_mauti») |

## 2026-10-13 · Gruta de las Raíces (propuesta)
| Decisión | Elegido |
| --- | --- |
| Tipo de lugar | Cueva por dentro (64×84, `crear_gruta`, boceto `documentacion/boceto_gruta_raices.png`) |
| Mecánicas nuevas propuestas | Oscuridad (solo el brillo de Maisha, las semillas dormidas y las huellas lilas de Mauti); pasillo de raíces dormidas (sigilo: andar sí, correr o pelear las despierta); escudo del cetro en el santuario; galería de espinas que necesita el escudo |
| Entrada | Las raíces de la boca se apartan con la hoja de Mauti |
| Elegido por Iam | Escudo con J mantenida; en el fondo, el Guardián de la Gruta con una pesadilla de Giza (se pelea contra la pesadilla); bastante oscuridad |
| El Guardián | Ciervo de raíz con máscara de Giza (marioneta): embestida contra la pared, ola de raíces que para el escudo, 3 fases. Al despertar cuenta que Mauti siguió por el Sendero Olvidado (9 ecos) |


### Diario a pantalla completa (13-10)
| Qué | Decisión |
| --- | --- |
| Petición de Iam | Rehacer el diario a pantalla completa, al estilo de la bolsa de Pokémon Platino |
| Bocetos | A «la bolsa» (mochila + lista + descripción), B libro de borde a borde, C casillas |
| Elegido | ⭐ A: mochila grande con 5 bolsillos a la izquierda, lista grande a la derecha, descripción abajo; Mapa y Habilidades a pantalla entera |
| Orden siguiente | Rangos y enemigos nuevos (mago, bruja) → Paso de Piedra (casa abandonada) → construcciones antiguas → diálogos antiguos |

### Enemigos nuevos y rangos (13-10)
| Qué | Decisión |
| --- | --- |
| Mago | **Bundi, el búho-mago**: se esfuma si te acercas, lanza bolas que persiguen; el escudo se las devuelve |
| Bruja | **Buibui, la araña-bruja**: invoca bichos de óxido (mende) desde su nido; una semilla se lo sella |
| Dónde | Bundi en el Bosque Cobrizo y la Cañada; Buibui en el Camino Cobrizo y el Campo Segado (la Gruta no tiene zonas normales) |
| Rango | Bronce/plata/oro por cuántos vences (10/30/60); jefes por golpes encajados (cualquiera/≤3/0). Plata da 2 cristales y el secreto; oro, 4 |
| Bestiario | 6.º bolsillo del diario, con medallas, fichas y «???» para los que no has vencido |
| Oro de los jefes | Se puede repetir la pelea: en cada arena de jefe vencido queda un **rescoldo de Giza** que revive su eco (sin consecuencias para la historia) hasta tener el oro |

### Paso de Piedra (14-10)
| Qué | Decisión |
| --- | --- |
| Dónde | Del Campo Segado (oeste) a la Gruta (este); el paso a la Gruta se abre al despertar al Guardián (atajo) |
| Historia | Casa abandonada de **Nungu**, un erizo científico que estudiaba la piedra de Giza → armario cerrado con cerradura de Corteza → la llave la tiene **Corteza** en Cuna de Musgo → pasadizo a una cueva de setas |
| Jefe | **Kuvu, la seta que manda** (controla mentes con hilos de esporas) tiene a Nungu controlado; con el escudo se corta su hilo y Nungu pasa a ayudar (2 contra 1) |
| Partes | 1 el paso y la casa (hecha) · 2 la llave de Corteza · 3 el pasadizo, la cueva y el 8.º eco · 4 Kuvu y Nungu |
| Parte 4 hecha | La cortina se corta con el cetro; Kuvu (3 fases) con Nungu controlado → libre; el hilo lento de la fase 3; Nungu regala su investigación y vuelve a casa |

### Construcciones al nivel de la casa del castor (14-10)
| Qué | Decisión |
| --- | --- |
| Petición de Iam | Que las construcciones y los personajes sean muy detallados: «quiero que sea muy bonito visualmente» |
| Hecho | Las 4 de Cuna de Musgo (con ruina y reconstruida) y las 8 casas de los caminos, repintadas casi al doble de tamaño con objetos de su dueño |
| Pendiente | Interiores antiguos (casa de Pino, taller), el Gran Árbol y los personajes (aldeanos) |
| Personajes | Pixel art mejorado (no pintados: a 24×32 salían borrosos) y animados: respiran, parpadean y tienen un gesto propio |

### Diálogos antiguos más naturales (14-10)
| Qué | Decisión |
| --- | --- |
| Lo robótico | Explicaciones de manual (Esencia, zonas corruptas), recuentos de recado («Tienes X de Y») e indicaciones de mapa |
| Hecho | 28 frases reescritas con la voz de cada personaje (Bibi, Pino, Corteza, Tawi, Shamba, Msafiri, Korongo, Fuko, Sungura); las teclas solo se nombran en el tutorial de Shamba |
| Sin género | Fuera los «pequeño brote» de Bibi (ahora «brotecito») y el «pequeña» del segundo eco (ahora «lucecita») |

### Artes visuales y Maisha en grande (14-10)
| Qué | Decisión |
| --- | --- |
| Petición de Iam | Que las habilidades mejoren a Maisha por fuera (ropa, cetro, magia) y verlo antes de comprarlo, con el personaje entero |
| Cada nivel | Un cambio visible por nivel en las 3 ramas (brazaletes → flores; cinta → Cetro del Primer Árbol; bufanda → cuerpo de brisa) |
| El cetro | 6 versiones nuevas, algo más grandes (12×20) y con más detalle; también en el golpe |
| La tienda | La ropa elegida en la mochila manda en su zona; las Artes rellenan las zonas libres |
| Pantalla | Maisha ×4 sobre un tocón a la izquierda, árbol algo más pequeño a la derecha; vista previa sobre los nodos sin despertar y F para ver antes/después |
| 2.5D (idea) | Más adelante, probar luces 2D con mapas de normales en una zona (sin tocar colisiones ni movimiento) |

### Artes visuales grandes y precios (14-10)
| Qué | Decisión |
| --- | --- |
| Opinión de Iam | Los primeros cambios eran muy simples: ahora cada rama cambia la silueta en los niveles 3 y 6 (boceto `boceto_artes_grandes.png`) |
| Capa | Más pequeña que en el boceto (no más ancha que los brazos) y se mece |
| Efectos | Muy sutiles: fuera las estrellitas grandes; anillos, alas, aura y luciérnagas casi transparentes |
| Cetro por mundo | El Cetro-rama vale para los mundos 1 y 2; al acabar el 2, un cetro nuevo más poderoso que se sube desde 0 (se diseña más adelante; el boceto de piedra y runas gusta) |
| Precios | 2, 3, 5, 7, 10 y 14 de Esencia por nivel (`COSTES`): llenar las tres ramas solo completando y explorando los mundos 1 y 2 al 100 %. Se ajustarán al acabar el juego, según la Esencia total |
| Retoque (Iam) | Se veía cargado: cetro fino en todas las fases, fuera chispas del cetro, luciérnagas, el anillo de la cabeza y las motitas del aura y del remolino |

### La luz: relieve, día y noche (14-10)
| Qué | Decisión |
| --- | --- |
| Enfoque | El A: luces 2D con mapas de normales, sin tocar colisiones ni movimiento (el 3D se descartó por coste) |
| Prueba | De día casi no se nota (el arte ya lleva su luz pintada); al atardecer y de noche sí: por eso se usa con un ciclo de día y noche |
| Día y noche | 16 minutos por día, en todos los exteriores, guardado con la partida; empieza al llegar a Cuna de Musgo |
| Noche | Oscura y azulada, con ventanas, faroles y hogueras encendidas y una luz suave alrededor de Maisha para poder jugar |
| Cuevas | Mantienen su penumbra; el ciclo se aparta |
| Magia | Fogonazos de luz al estallar semillas, con el Latido y al golpear |
| Suelos | Sin relieve (40 MB de ruido y apenas se notaba) |

### El noveno eco (14-10)
| Qué | Decisión |
| --- | --- |
| Dónde | Lago Espejo, como estaba previsto («algunas cosas solo existen en el reflejo… un eco»): en la isla de Kimya, solo con el lago quieto |
| Idea | Es la voz del Silencio: no suena, se ve. Al escucharla se calla todo el sonido |
| Recuerdo | Kimya cuenta por qué existen los ecos y avisa de quien vive en las Ruinas sin desvelar quién es («quien no soporta que algo se acabe es porque lo quiso muchísimo») |
| Ilustración | `21_eco_lago`: el cielo vacío; en el reflejo, el Primer Árbol, Kimya y nueve espirales |
| Abrir el sendero | Con las nueve voces, el Guardián aparta las raíces (`sendero_abierto`). Hasta que se haga el Sendero Olvidado, la niebla no deja pasar |

### El final de Raíz y el Sendero Olvidado (15-10)
| Qué | Decisión |
| --- | --- |
| Cómo se decidió | Iam respondió «vale sigue»: se toman las opciones recomendadas; se pueden cambiar |
| Quien vive en las Ruinas | El propio Primer Árbol, enfermo de miedo a morir: Giza es su miedo (deja todo gris y quieto para que nada se acabe). Mauti fue a hablar con él y quedó atrapado en piedra |
| El final de Raíz | Maisha libera a Mauti; el Primer Árbol acepta morir y deja una semilla. De esa semilla saldrá el cetro nuevo al acabar el mundo 2 |
| El Sendero | Montaña con nieve, niebla y estatuas de quienes se quedaron quietos. Sin viajero ni encargo (rutas únicas) |
| Mecánica | La escarcha de la quietud (quedarse quieta congela; lo contrario del Lago) y braseros que se encienden con semillas |
| Partes | 1 la subida (hecha) · 2 los Quietos (estatuas que solo se mueven cuando Maisha no las mira) · 3 las Ruinas y el Primer Árbol |
| Los Quietos (hecho) | Se tapan los ojos con las manos cuando Maisha los mira; de espaldas, se acercan muy deprisa. Encaja con la escarcha: vigilarlos parada congela |
| Las Ruinas (hecho) | Se gana recordando: nueve piedras que se despiertan manteniendo Acción (eso es estar quieta, y hiela); el miedo ataca con raíces, anillos de escarcha y Quietos; al final, el corazón de Giza. El final de verdad pasa a las Ruinas; la Cosechadora enseña un final a medias («algo sigue enfermo en el norte») |

### El fallo de K + L (15-10)
| Qué | Decisión |
| --- | --- |
| El fallo | Iam: «cuando presionabas K y L, el personaje se quedaba bugueado, no podía correr, iba muy despacio y hasta que no morías no volvía a su velocidad» |
| Qué se hizo | No se pudo reproducir con certeza, así que se blindaron las dos causas posibles que encajan: (1) el entumecimiento del despertar (andar al 40 % y sin correr) lo recupera ahora Maisha sola, no una animación de la escena que podía cortarse, y a los 20 s sin recuperación se recupera igual; (2) la cámara lenta de la lección «¡Sal de la cruz!» se quita si la lección desaparece y, como seguridad, sola a los 8 s. Además, al revivir se quita todo lo que frena |


### Ilustraciones más realistas (2.ª tanda)
| Qué | Decisión |
| --- | --- |
| Árboles | Las copas eran ruido de puntitos. Ahora `copa_racimos` (en `cinematicas.py`) pinta racimos de hojas con luz, sombra y borde de hojitas; lo usan `arbol` y `arbol_grande`, así que mejoran todas las ilustraciones con árboles (Kitovu de antes, Pembe, la fiesta…) |
| La fiesta (recuerdo 1) | Los castores eran siluetas negras: ahora la hoguera les ilumina la cara y el pecho, y hay un charco de luz en el suelo |
| Pembe (9) | Rehecho con anatomía de ciervo: pecho hondo, anca, patas con rodilla, corvejón y pezuña, cuello largo que baja en reverencia, cabeza con hocico y oreja; musgo en manchitas en vez de rectángulos |
| Manchas en los ecos | Los ecos (noche, agua, niebla) se veían sucios: la paleta no tenía esos tonos y los degradados saltaban a gris en manchas. Se añadieron 5 rampas a la paleta de cinemáticas (agua honda, verde agua, bruma, malva y nieve: 210 colores) y el marco de niebla de los recuerdos pasa a ser un velo suave hecho con la propia escena desenfocada |
| El Primer Árbol en los ecos 15 y 23 | Era una nube amarilla con un palo; ahora usa el mismo árbol de racimos dorados, tronco y raíces que el primer eco (`_primer_arbol` llama a `_arbol_dorado`) |
| La pared de la Cañada en el 17 | Era un polígono negro plano; ahora es roca con escalones, estratos, grietas, un canto iluminado por el horizonte y hierbas arriba |
| Las paredes de la Cañada (16) | Eran una masa oscura borrosa; ahora son capas de roca apiladas con juntas onduladas, el canto de cada capa con luz y hierba, sombra debajo, algunas grietas y la cara del hueco encendida por el sol |
| La cueva de las setas (20) | Era un fondo negro con setas; ahora tiene una bóveda de rocas que iluminan las setas desde abajo, estalactitas con gotas que brillan, suelo con piedras y charcos de luz, setas con láminas, motitas y racimos, y dos setas enormes delante |
| El eco del lago (21) | El árbol del reflejo usa el árbol nuevo, más grande y con más brillo; las nueve espirales forman un arco alrededor de la copa que cabe en el reflejo; más hierba en la isla |

### Sigilia (mundo 2) — decidido con Iam el 2026-10-15 («vale sigue me gusta»)
| Qué | Decisión |
| --- | --- |
| Escribas | Armiños (blancos en invierno, con lentes y plumas) |
| Giza en Sigilia | El miedo a olvidar: lo escribieron todo, la tinta se heló (Tinta Quieta) y quien la toca pierde su nombre («en blanco») |
| Llegada | Por el Paso de la Escarcha, que sale de las Ruinas del Primer Árbol |
| Ficha (propuesta) | Ciudad Maandiko; caminos: Paso de la Escarcha, Estanterías Colgantes, Canal de Tinta, Observatorio de la Aurora y Sección Prohibida. Sigilos Fuego, Hielo y Rayo (arte Runa). Jefes: Bibliotecario Hueco, Pweza, Kengele y el Grimorio de Tinta. Misterio: 12 fichas del Índice que devuelven nombres. Detalle en el GDD, sección «Sigilia: ficha del mundo 2» |
| Bocetos | Ambiente: `documentacion/boceto_sigilia.png` (`herramientas/boceto_sigilia.py`). Mapa de regiones: `documentacion/boceto_mapa_sigilia.png` (`herramientas/boceto_mapa_sigilia.py`) |
| Mauti en Sigilia | Va con Maisha pero se queda en la ciudad ayudando a los escribas en blanco; aparece en momentos clave (Iam: «vale sigue») |
| Paso de la Escarcha, parte 2 | Taa (armiño farolero) está en blanco a media subida; su ficha del Índice se la llevó el viento al este. Al devolvérsela recupera el color y enseña el SIGILO DE FUEGO: tecla nueva U (RB en el mando; RB deja de ser «cambiar de semilla», que no se usaba), 20 de Aliento. Los faroles rúnicos solo los enciende el sigilo y, encendidos, abrigan del viento y ablandan la nieve |
| Paso de la Escarcha, parte 3 | Páginas sueltas (enemigo: 2 golpes, el fuego las quema de un trazo). La Puerta Sellada se derrite con 3 sigilos; arriba la peña se cierra para que no se rodee. Misión «El Paso de la Escarcha». Música «La nieve que escribe» con el tema de Sigilia (vals de caja de música en si menor) |

### Revisión de textos y género gramatical neutro (`revision/textos`)
| Qué | Decisión |
| --- | --- |
| Neutro para Maisha | En `datos/dialogos/raiz.json` (`embarcadero_darsena_sola`), `"No. Sola no."` pasa a `"No. Sin ayuda no."` para respetar estrictamente que Maisha no tiene género gramatical asignado |
| Claridad y tono | En `datos/dialogos/raiz.json` (`primer_arbol_final`), `"una luz lila, cansada pero entera"` se ajusta a `"una luz lila, tenue pero entera"` para evitar ambigüedad léxica; en `scripts/mundo/interiores/casa_shamba.gd`, Shamba susurra `"(Duerme, brotecito...)"` en vez de `"(Duerme, pequeño brote...)"` |

### Revisión de estabilidad (16-10)
| Qué | Decisión |
| --- | --- |
| Acceso nulo en `aldeano.gd` | Al activarse `requiere` o `esconder_si`, `queue_free()` en `_ready()` no evita que `_process()` corra en ese fotograma antes de instanciarse el sprite. Se añade `set_process(false)` antes de `queue_free()` y guarda de seguridad en `_process()`. |
| Captura de lambda liberada en `kitovu.gd` | La lección de la semilla («¡Sal de la cruz!») pasaba una lambda capturando directamente el nodo `semilla`. Al estallar la semilla y liberarse, Godot lanzaba error por captura liberada. Se captura el identificador numérico `id_semilla` (`get_instance_id()`) y se valida con `is_instance_id_valid()`. |
| Blindaje en objetos recogibles | En `recogible.gd`, se añade `set_process(false)` antes de `queue_free()` y guarda de `_sprite` en `_process()`. |
### Limpieza y deduplicación de código (`revision/codigo`)
| Qué | Decisión |
| --- | --- |
| Textura radial de luz (`relieve.gd`) | `Relieve.textura_luz(tam)` pasa a ser estática y con caché por tamaño (`_cache_luz`), eliminando la construcción repetida de `GradientTexture2D` en `Relieve.destello()`, `scripts/mundo/olvidado/brasero.gd` y `scripts/mundo/gruta/oscuridad.gd` |
| Deduplicación en interfaz y combate | En `scripts/interfaz/objetivo.gd`, `_oculto()` reutiliza `oculto_por_menu()`; en `scripts/combate/zona_corrupta.gd`, `_al_caer_maisha()` unifica la llamada a `hud.fundido()`; en `herramientas/componer_musica.py` se elimina la importación duplicada de `paso_bajo` |
### Optimización y rendimiento (`revision/rendimiento`)
| Qué | Decisión |
| --- | --- |
| Aldeanos (`aldeano.gd`) | Se cachea `_tiene_novedad` (revisada solo cada 0.5 s o al cambiar marcas) y la referencia a Maisha, evitando llamar a `CHARLA.tiene_novedad()` y `queue_redraw()` en cada fotograma cuando el aldeano no tiene novedad |
| Ambiente (`ambiente.gd`) | Se sustituyen 5 llamadas a `.filter()` por fotograma con eliminación in-place inversa para no reservar nuevos arrays ni closures cada fotograma; se descarta el dibujo de nubes fuera de la vista y se dibujan con `draw_set_transform()` sin reservar `PackedVector2Array` |
| Luz del sol (`luz_sol.gd`) | Se cachean los nodos de grupo `maisha` y `corrupcion` en lugar de buscarlos en cada fotograma |
| Medición | `cuna_de_musgo` mejora de 7.81 ms/frame (128 FPS) a 7.08 ms/frame (141 FPS); `prados_del_eco` de 9.20 ms/frame (108 FPS) a 8.49 ms/frame (118 FPS) |

### Revisión de interfaz (`revision/interfaz`)
| Qué | Decisión |
| --- | --- |
| Menú de pausa (`menu_pausa.gd`) | Los objetos que lleva Maisha dibujan todos su icono de `objetos.png` (antes solo `seta_luminosa` y `mineral`) y se disponen en 2 columnas a partir de 4 objetos para que no desborden `CAJA_INFO` |
| Nitidez de fuente y mapa | Desactivado el posicionamiento subpíxel en `objetivo.gd`, `menu_pausa.gd` y `mochila.gd`; añadido `"cueva_eco"` a `PUNTO_RAIZ` en `mochila.gd` y soporte de `keycode` además de `physical_keycode` en los atajos `1-6` y `M` |
### Revisión de efectos de sonido (`revision/sonidos`)
| Qué | Decisión |
| --- | --- |
| Efectos orgánicos | En `herramientas/crear_sonidos.py`, `cetro_golpe` reemplaza los 16 tramos escalonados de ruido blanco por un barrido continuo de ruido rosa con cuerpo grave de madera y reverberación corta; `golpe_acierto` incorpora chasquido de piedra/corteza (`_crujido_piedra`); `semilla_plantar` añade textura de hojarasca y reverberación corta |
| Equilibrio de `VOLUMEN` | En `scripts/globales/sonido.gd`, se moderan a `-2,0 dB` los rugidos y victorias de jefes que estaban en `0,0` / `-1,0 dB` (para que no tapen la música ni las fanfarrias) y se suben `cetro_golpe` (`-8,0` → `-6,5 dB`), `semilla_mecha` (`-12,0` → `-9,5 dB`) y `mende_corre` (`-12,0` → `-10,0 dB`) |
### Revisión de música y sintetizador (`revision/musica`)
| Qué | Decisión |
| --- | --- |
| Timbre orgánico | En `herramientas/sintetizador.py`, `kalimba` añade resonancia de caja de madera (`180-900 Hz`) y leve caída inicial de afinación al pulsar la lámina; `balafon` suma el 2.º armónico del resonador de calabaza y el golpe cálido de maza; `flauta` añade soplo de embocadura en los primeros 35 ms |
| Costura de bucle | `Pista.bucle()` y `final()` en `componer_musica.py` funden los últimos 6-8 ms hacia la primera muestra tras plegar la cola de reverberación, eliminando cualquier chasquido al repetir |
| Equilibrio de volumen | `normalizar()` aplica saturación suave (`tanh`) cuando picos aislados de percusión superan `4,4 × RMS` (regeneradas `kitovu`, `jefe_pembe`, `jefe_konokono` y `jefe_kambare`, que estaban entre `-18,5` y `-19,8 dBFS`), y `scripts/globales/sonido.gd` incorpora `VOLUMEN_MUSICA` y `_db_musica()` para alinear todas las piezas en torno a `-15,5 dBFS` |
### Revisión de luz y relieve 2.5D (16-10)
| Qué | Decisión |
| --- | --- |
| Mapas de normales de aldeanos y criaturas (`relieve.py`) | `relieve.py --todo` solo procesaba `arte/mundos`, dejando planos a los aldeanos (`arte/personajes/aldeanos/`) y a las criaturas y jefes de `arte/zonas/raiz/`. Se amplió `relieve.py` y se generaron sus `_n.png` para que la luz del sol, faroles y fogonazos resbale también sobre ellos. |
| Luces nocturnas del Kitovu y biomas (`relieve.gd`) | Añadidas a `LUCES` las ventanas y faroles de `casa_shamba.png`, `almacen.png` y `cubierta.png`. Añadida tabla `BIOMAS` para modular suavemente el tinte ambiental según la región (otoño cálido en el Bosque Cobrizo, bruma verdosa en la Ciénaga Quieta, aire frío en las cumbres) y giro progresivo del ángulo solar a lo largo del día. Reutilizada `_textura_luz()` en `Relieve.destello()`. |
| Sombras y rayos de sol (`sombra.gd`, `luz_sol.gd`) | La sombra elíptica bajo los personajes se inclina y estira suavemente al atardecer según `Reloj.calidez()` y `Reloj.luz_dia()`. En `luz_sol.gd` se añadieron motas de polvo luminoso flotando dentro de los haces de sol. |
### Revisión de sprites · Personajes, aldeanos, enemigos y jefes (16-10)
| Qué | Decisión |
| --- | --- |
| Bastones de aldeanos | En el 4.º fotograma de la animación de Shamba, Bibi, Bata, Mbuzi y Msafiri, el bastón, pértiga o cayado se cortaba con un hueco vacío antes del suelo. Se ampliaron `alza_derecha` (`dibujar_aldeanos.py`) y `shamba_anim` (`dibujar_kitovu.py`) para desplazar todo el tramo vertical hasta el suelo (`ALTO` y `h`). |
| Konokono (`dibujar_konokono.py`) | `HojaE.grieta()` aplicaba el factor de escala `E` dos veces (`E * E = 1,69x`), desplazando las grietas de Giza fuera del caparazón hacia el cuello y dejando un píxel violeta flotando en el aire en el fotograma 5. Corregido eliminando el escalado duplicado en `HojaE.grieta()`. |
| Pembe (`dibujar_pembe.py`) | En el galope (fotograma 3) las pezuñas quedaban separadas del resto de la pata por un hueco transparente, y al escarbar (fotograma 2) los granos de polvo eran píxeles aislados con contorno negro. Unido el trazo de la pata hasta la pezuña y agrupado el terrón de tierra. |
| Petrino (`dibujar_criaturas.py`) | La grieta violeta del corazón colgaba por debajo de la entrepierna al vacío y el cuerpo era un óvalo liso. Subido el corazón a `arriba + 10`, blindado `Hoja.grieta()` para no pintar puntos de luz sobre fondo transparente y añadido relieve de piedra (`corteza()`). |
| Jabalí de Hierro (`dibujar_jabali.py`) | Añadidos remaches oscuros, brillos y filo de óxido a las placas dorsales, textura de cerdas en el lomo, estela violeta en el ojo al embestir y terrones compactos al escarbar. |
| Pino (`dibujar_aldeanos.py`) | Añadidas láminas bajo el sombrero de seta, pañuelo verde de explorador al cuello, bandolera cruzada con hebilla de latón, bolsito de semillas y sonrisilla. |
| Maisha (`dibujar_maisha.py`) | Añadido `CUERPO_PERFIL_LATE` en `reposo_lado` (el corazón brilla en el 3.er fotograma como de frente) y `PIERNAS_PERFIL_AIRE_*` en `correr_lado` para que ambos pies despeguen del suelo en los fotogramas de vuelo (2 y 4), manteniendo intacto el anclaje de la mano. |

### Revisión de sprites · Bastones y gestos de los aldeanos (16-10)
| Qué | Decisión |
| --- | --- |
| El fallo | En el 4.º fotograma de la animación de los aldeanos (Shamba, Bibi, Bata, Mbuzi y Msafiri), el bastón, pértiga o cayado se cortaba con un hueco vacío de varios píxeles antes del suelo y dejaba la base flotando desconectada. |
| Causa | En `herramientas/dibujar_aldeanos.py`, `alza_derecha` detenía el desplazamiento en la fila 28 con la intención de excluir los pies, dejando las filas 28..31 intactas y borrando las filas anteriores. En `herramientas/dibujar_kitovu.py`, `shamba_anim` recortaba `h - 4` pero no limpiaba la base. |
| Solución | Se ampliaron ambos recortes para desplazar verticalmente todo el tramo hasta el suelo (`ALTO` y `h`), levantando los bastones enteros en el aire sin truncar la base. Se regeneraron todos los sprites de aldeanos y Kitovu. |
### Revisión de ilustraciones · Cinemáticas y ecos (16-10)
| Qué | Decisión |
| --- | --- |
| Horizontes periódicos (`linea_horizonte`) | `linea_horizonte()` en `herramientas/cinematicas.py` usaba frecuencias armónicas exactas (`(2 ** o) / escala`), lo que en escalas cortas como `17_kimya_lago` producía una repetición exacta de dientes de sierra cada 34 px. Reemplazado por frecuencias incommensurables (`2.17 ** o` con variación aleatoria y onda base de baja frecuencia). |
| Reflejo de `17_kimya_lago` (`cinematicas_sendero.py`) | Por debajo de `y = 2 * HZ` (`196 px`), el espejo del agua saturaba `origen = 0` y repetía verticalmente la fila 0 del cielo, estirando dos estrellas del borde superior como dos rayas verticales en el agua. Ahora el tramo inferior del reflejo se funde suavemente hacia azul noche profundo (`#0b1122`), como en `21_eco_lago`. |
| El Primer Árbol en las Ruinas (`22_ruinas_mauti`) | `_arbol_gris()` tenía un tronco trapezoidal recto sin raíces ni corteza, en contraste con `_arbol_dorado()` en `23_arbol_libre`. Se igualó su anatomía con raíces extendidas en la nieve, corteza estriada con relieve, ramas nudosas y tres grandes vetas violetas de Giza. |
| La granja y la leyenda (`2_familia_shamba`, `3_leyenda`) | En `casa_troncos()` se pintó la acequia de piedra con agua y espuma al pie de la rueda del molino; en `leyenda()` se sombreó el brazo de la mecedora (`brazo_m`, que se calculaba pero no se pintaba) y se reemplazó el árbol de 3 trazos rectos dentro de la visión del cetro por un árbol viejo con raíces y primeros brotes verdes. |


### Revisión de la IA revisora (unida el 2026-10-16 por la constructora)
| Rama | Qué aporta | Valoración |
| --- | --- | --- |
| textos | Corrige tres frases con género para Maisha («Sola no», «cansada pero entera», «pequeño brote») | Buena y necesaria |
| estabilidad | Aldeanos y recogibles que se borran al nacer ya no siguen procesando; la lección de la semilla del Kitovu no guarda un nodo ya borrado | Buena |
| codigo | Una sola textura de luz compartida (`Relieve.textura_luz`), menos código repetido | Buena (las luces cambian muy poco de forma) |
| rendimiento | Aldeanos, ambiente y rayos de sol hacen menos trabajo por fotograma (+9-10 % medido en Cuna de Musgo y Prados) | Buena |
| interfaz | Pausa con iconos y dos columnas; letras más nítidas; atajos con teclados no españoles | Buena |
| sonidos | Nuevos `cetro_golpe`, `golpe_acierto` y `semilla_plantar`; volúmenes de jefes | Correcta, pendiente de oír |
| musica | Instrumentos del sintetizador más ricos, costuras de bucle sin clic, `VOLUMEN_MUSICA` para igualar pistas | A medias: solo se regeneraron 4 pistas; no hay música nueva |
| luz-2.5d | Mapas de normales para aldeanos y enemigos, sombras que se estiran con el sol, motas de polvo en los rayos, luces en casa de Shamba, tinte por bioma | Buena; se quitó un nombre de escena equivocado (de Sigilia) |
| sprites / bastones | Bastones que no se cortan, Pino con bufanda y correa, corazón de Petrino más visible, retoques de 1-2 px en Pembe, Konokono, Jabalí y Maisha de perfil | Pequeña |
| ilustraciones | Tronco de la 22 con corteza y raíces; charco junto al molino en la 2 | Pequeña; en la 3 y la 17 apenas cambia nada |

### El aspecto del juego: HD-2D (2026-10-16, Iam: «vale sigue»)
| Qué | Decisión |
| --- | --- |
| Camino | **HD-2D**: los sprites de pixel art de siempre en un mundo 3D (sombras reales, desniveles, luces, niebla), como el prototipo de `experimento/prototipo-visual`. No 3D completo con modelos (sería rehacer todo el juego y, generando el arte con código, quedaría peor que el 2D) |
| Sigilia | Se sigue construyendo en 2D; se pasará a HD-2D con el mismo conversor que el resto |
| Quién | La constructora hace el conversor de mapas (`Region3D`) y la parte visual; la revisora vuelve a revisar y pulir lo hecho |
| Modelos 3D de la rama experimental | Se quedan en esa rama como referencia; no se usan |

### Maandiko, parte 1 (2026-10-17, con las ⭐ de Iam: «vale sigue»)
| Qué | Decisión |
| --- | --- |
| Tienda | Un comerciante nuevo, **Wino**, armiño, en el Mercado de Tinta (tinta, plumas y papel). Abrirá cuando la ciudad se deshiele |
| Tamaño | Mediana (72×56 casillas, como Cuna de Musgo y algo más) |
| Taa | Vuelve a su taller; más adelante dará algo por cada calle con los faroles encendidos |
| Kalamu | No está en blanco: repite su nombre en voz alta. Da el trozo del norte del mapa (`mapa_norte`) |
| Salidas | Tapadas por charcos de Tinta Quieta (3 sigilos de fuego cada uno) |
| Maandiko, parte 2 | La tienda de Wino (misma tienda que la de Tawi, con otro tendero) abre al deshelar una calle y vende mejoras de Sigilia: pluma (sigilo más barato), tinta viva (sigilo más grande) y raquetas (menos hundimiento). Los faroles de las calles son rúnicos: encenderlos todos da 3 Cristales a través de Taa |

### Las Estanterías Colgantes, parte 1 (2026-10-17)
| Qué | Decisión |
| --- | --- |
| La mecánica | Escaleras rodantes sobre los huecos entre pisos: se cruzan solo tendidas y, si se van con Maisha encima, cae un piso y pierde una hoja |
| Enemigo nuevo | El Tintero rabioso, el «cazador» de Sigilia (embiste en línea recta y deja manchas que frenan) |
| Las fichas | Cada ficha cura a un escriba con nombre propio de Maandiko (`sigilia/escriba.gd`). La segunda es la de Daftari, encuadernador |

### Acabado HD-2D de alta calidad (2026-10-17)
| Qué | Decisión |
| --- | --- |
| Postprocesado (`hd2d/postproceso`) | Sombreador propio en GL Compatibility con *tilt-shift* dinámico centrado en Maisha, *bloom* cálido que descarta blancos de baja saturación para no quemar la nieve, etalonaje por hora/bioma y selector `Calidad HD-2D: alta / media / baja` en el menú de pausa |
| Iluminación 3D y relieve (`hd2d/luces`) | Luces `OmniLight3D` nocturnas reutilizando `Relieve.LUCES` + edificios de Maandiko + espejo automático de `PointLight2D`. Sombreador de gemelos con mapas de normales (`*_n.png`), sombras suaves y oclusión ambiental de contacto horneada en el suelo (`_mascara_ao`) |
| Terreno y agua (`hd2d/terreno`) | Ondulaciones suaves en `vertex()`, peñas con bisel superior y oclusión en la base, espuma animada en orillas y desvanecimiento perimetral en los bordes del mapa |
| Perspectiva (`hd2d/sprites`) | Teleobjetivo de maqueta (`CAMARA_FOV = 18.0`, `CAMARA_DISTANCIA = 50.6`) para eliminar la inclinación trapezoidal de las casas en los bordes de la pantalla manteniendo el mismo encuadre; optimización de gemelos estáticos (×3 más rápido en mapas grandes) |
| Cámara, vida y remates (`hd2d/camara`, `hd2d/vida`, `hd2d/remates`) | Activación síncrona de HD-2D al entrar en escena, anticipación al correr, encuadre cercano en diálogos, mecido de flora con el viento y al paso de Maisha, partículas 3D (`MultiMeshInstance3D`) por bioma y ventanitas `CANAL_PIE` para enemigos y jefes |
| Prueba piloto de Blender (`hd2d/blender-piloto`) | Se modeló `casa_seta_piloto.glb` en Blender 4.5 con textura pixel art de la paleta de Raíz (`NEAREST`) y se comparó dentro de `cuna_de_musgo` de día y de noche (`06_blender_piloto_antes_despues.png`). Se descarta sustituir los edificios pintados por mallas 3D porque el sprite 2D con mapa de normales conserva mucha más riqueza artesanal (lunares, vigía, farol, musgo) |

### Arquitectura 3D sólida de Blender 4.5 en HD-2D (2026-10-18, petición explícita de Iam)
| Qué | Decisión |
| --- | --- |
| Escenario y Edificios | A petición de Iam para eliminar el efecto plano de lámina 2D vista desde atrás o arriba, se adopta el modelo exacto de *Octopath Traveler*: los personajes y enemigos son sprites 2D con mapas de normales y relieve, y la arquitectura (edificios, farolas, puentes, gran árbol y archivos) se levanta como **mallas 3D reales (`.glb`)** modeladas proceduralmente en Blender 4.5 (`herramientas/blender/generador_3d_maisha.py`). |
| Catálogo de Modelos | 11 modelos de arquitectura integrados en `MODELOS_BLENDER` dentro de `espejo_hd2d.gd` (Casa Pino, Forja Corteza, Gran Árbol, Molino Shamba, Farol Madera, Cocina Juncia, Puesto Tawi, Gran Archivo, Taller Taa, Casas de Escribas). Las ruinas conservan su extrusión dilapidada y, al reconstruirse en la historia, se sustituyen por la malla 3D sólida. Documentado en `documentacion/modelos_3d.md` para la bóveda de Obsidian. |
| Coordinación con Claude | Establecido canal continuo en `documentacion/COORDINACION.md` donde Claude construye mapas y misiones 2D en `/Users/iinfafer/Proyectos/maisha` y Gemini modela e integra el soporte 3D en `/Users/iinfafer/Proyectos/maisha-revision` sin pisarse ramas ni archivos. |

### Arquitectura 3D sólida de 360° en El Kitovu, ruinas y erradicación de artefactos de agua (2026-10-18, objetivo nocturno)
| Qué | Decisión |
| --- | --- |
| Casas 3D sin fondo plano | Resuelto el problema de ver casas sin fondo al caminar por detrás: `casa_granja.glb` (casona de Mzee Shamba completa en 360°, zócalo perimetral, troncos macizos, tejado a dos aguas con aleros, porche frontal, buhardilla encendida, chimenea y rueda hidráulica con canaleta; pared trasera sólida con ventana). Mapeados también `pozo_antiguo.glb`, `espantapajaros.glb`, `carro_madera.glb` y `valla_madera.glb` para El Kitovu. |
| Ruinas 3D tridimensionales | `casa_pino_ruina.glb` y `forja_ruina.glb` sustituyen a los edificios destruidos en Cuna de Musgo antes de ser reconstruidos (`frame == 0`), de modo que caminar entre ruinas muestra escombros tridimensionales, vigas astilladas y muros caídos reales por los cuatro costados. Al reconstruirse, se sustituyen dinámicamente por la versión intacta. |
| Erradicación de bugs de agua y temblores de movimiento | Erradicado el vacío negro, temblores al caminar y artefactos oscuros: planos geométricamente estables sin deformación dinámica de vértices (`VERTEX.y += h` eliminado en planos móviles para erradicar el z-fighting y la ondulación). Sistema de 3 capas físicas: suelo en $y=0.0\text{ m}$, agua en $y=-0.22\text{ m}$ y lecho continuo en $y=-0.28\text{ m}$. |
| Erradicación del monolito negro en edificios 3D | Los modelos importados de Blender en sombra quedaban negros por el sombreado PBR directo contra luz cenital. Se implementó `_preparar_materiales_modelo` en `espejo_hd2d.gd`: activa `DIFFUSE_LAMBERT_WRAP`, filtrado `NEAREST` y emisión ambiental cálida de base ($44\,\%$ de su color de albedo), preservando los colores vivos de la paleta oficial en todas las caras del edificio tanto al sol como en sombra. |
| Catálogo completo de ruinas 3D (Kitovu, Cuna) | Modeladas en Blender 4.5 e integradas en `MODELOS_BLENDER`: `kitovu_ruina.glb` (para `ruina_casa.png`), `cocina_ruina.glb` (caldero volcado, chimenea rota, escombros) y `puesto_ruina.glb` (mostrador partido, toldo caído y cajas rotas). Tanto antes como después de reconstruirse cada aldea, la escena muestra volumen 3D real desde cualquier ángulo de cámara. |
| Arquitectura sólida de 360° en Cuna y Sigilia | Modelado exhaustivo en Blender 4.5 con geometría cerrada en las 4 caras: `casa_pino.glb` (sombrero con motas, chimenea curva, porche con farol, zócalo de piedra y ventanas traseras redondas), `forja_corteza.glb` (horno con boca arqueada, yunque de doble cuerno sobre tocón, cubeta con agua, leñera trasera), `cocina_juncia.glb`, `puesto_tawi.glb`, `gran_archivo.glb` (podio escalonado, 4 columnas con capiteles, frontón, cúpula y hornacinas traseras), `taller_taa.glb` (entramado en voladizo, gran frasco de tinta, chimenea trasera), `casa_escriba.glb` (muros blancos, sillares de esquina de granito, balcón y chimenea trasera) y `fuente_plaza.glb` (pila octogonal moldurada, fuste de acantos y surtidor de loto). |
| Humo y brasas volumétricas 3D (`_malla_humo`) | Sistema de partículas 3D basado en `MultiMeshInstance3D` que genera bocanadas de humo ascendente suave y chispas/brasas ardientes en chimeneas, calderos y fogatas (reutilizando las posiciones de luz de tipo `fuego`). Totalmente desacoplado de la lógica 2D, con cero coste de rendimiento. |

### Transición hacia un Juego Completamente en 3D (2026-10-22, Decisión Estratégica de Iam)
| Qué | Decisión |
| --- | --- |
| Visión general y Tono | **Aventura 3D de alta gama y prestigio (estilo God of War / Zelda / Shadow of the Colossus)**: Un mundo siniestro, enigmático y lleno de dudas y melancolía, pero donde cada rincón muestra con majestuosidad que estuvo repleto de vida en el pasado. Se descarta cualquier estética infantil o casual de móvil. |
| Fidelidad de la Historia | **La historia se mantiene 100% idéntica**: Mismas misiones, mismos personajes, mismos 9 ecos y misma narrativa emocional de Raíz y Sigilia. No se cambia el guion, sino que se eleva su puesta en escena visual. |
| Diseño de Criaturas y NPCs | **Fantasía Mitológica Orgánica**: Con el aumento de realismo y seriedad, los personajes animales (el castor Bata, Nungu, Tawi, Mamba) **dejan de ser animales comunes de zoológico** y se transforman en **criaturas místicas y seres de alta fantasía** (anatomías fusionadas con corteza, líquenes, astas minerales, cola de piedra rúnica y pelajes bioluminiscentes, al estilo *Princesa Mononoke*, *El viaje de Chihiro* o *El cristal oscuro*). |
| Dirección de Gameplay | Combate físico con peso real, inercia, esquiva y parada táctica (*parry*), impacto con micro-pausa (*hit-stop*), y purificación telúrica en tiempo real donde la vida despierta barriendo la ceniza. |
| Dirección de UI / HUD | **Minimalismo extremo y diegético**: HUD casi invisible fuera de combate. Barra de vitalidad ultra-fina en bronce mate desgastado y pizarra rúnica, glifos geométricos sobrios y subtítulos cinematográficos editoriales. Cero elementos flotantes de cómic o dopamínicos. |
| Reparto de roles entre agentes | **Gemini (Supervisión, Mapeado, Música y Concept Art)**: Genera las fotos y fichas de referencia visual de todos los modelos (personajes, construcciones, enemigos, props y mapeado entero en sí), diseña y ensambla los mapas/entornos 3D en Godot, compone la música y el sonido, y supervisa que todo fluya con armonía y sin errores en el proyecto.<br/>**Claude (Constructora y Modelado 3D en Blender)**: Modela en Blender (`herramientas/blender/`) a partir de las imágenes de referencia generadas por Gemini, exportando los modelos `.glb` a `modelos/`, y programa la lógica de juego, misiones, diálogos y eventos. |
| Carpeta de intercambio de referencias | `documentacion/referencias_visuales_3d/`: Gemini deposita aquí las imágenes conceptuales, vistas (frente, perfil, perspectiva) y fichas de especificación técnica de cada elemento para que Claude modele con fidelidad absoluta. |
| Rediseño de Maisha (Humanización y Tatuajes Mnemotécnicos) | **Sin cuernos ni astas**: Se humaniza la silueta con rostro expresivo y cabello orgánico suave para conectar emocionalmente con el público. **Evolución por Tatuajes del Olvido**: Maisha se grabó en la piel una cartografía rúnica antes de la amnesia para recordar quién era; los tatuajes despiertan e irradian oro líquido progresivamente al recuperar los 9 Ecos, revelando la memoria de su pasado. |
| Rediseño de Mzee Shamba (Castor Culto con Gafas) | **Bípedo y de estatura media (1.45 m)**: Ni cuadrúpedo ni bestia gigante. Es un anciano sabio, culto y venerable, con gafas redondas de montura fina de botánico, chaleco rústico de pana con bolsillos y cuaderno botánico. |

### El Kitovu: Diseño de Nivel Tutorial y Narrativa Ambiental (2026-10-23, Decisión de Iam)
| Qué | Decisión |
| --- | --- |
| Enfoque paso a paso | Foco total en **El Kitovu** (mapa tutorial inicial) antes de avanzar a otras zonas, elevándolo al estándar AAA (*God of War* / *Shadow of the Colossus*). |
| Atmósfera y Fauna | Claro sombrío encajonado entre riscos de pizarra y pinos ciclópeos con niebla baja a ras de suelo. **Luciérnagas muy esporádicas** (de 1 a 3 motas doradas aisladas, sin saturar) para recordar que la vida aún late en secreto. |
| Narrativa Ambiental del Abandono | Evidencias del avance progresivo de la Purga de Giza en la granja: el huerto tiene la mayoría de surcos secos y agrietados (solo 2 o 3 brotes vivos), una **carretilla de madera volcada** con abono seco y una **pala oxidada clavada y olvidada** a medio surco. Espantapájaros rústico como maniquí de entrenamiento táctico. |
| Cráter del Despertar y Tatuajes Mnemotécnicos | El cráter de impacto tiene **glifos ancestrales en espiral grabados en la roca madre**. Al despertar Maisha, **la simbología del cráter y los tatuajes de sus brazos se iluminan en sincronía**: es la tierra misma hablándole a Maisha (*Vida*). Este recurso diegético de comunicación telúrica se repite en cada altar sagrado. |

### Retorno al modelo HD-2D original de pixel art artesanal (2026-11-04, Decisión de Iam)
| Qué | Decisión |
| --- | --- |
| Retorno al HD-2D original sin mallas 3D procedurales | A petición explícita de Iam para recuperar la estética visual del principio («hacerlo como el modelo ese hd-2d del principio que era muy bonito»), se descartan definitivamente los modelos 3D procedurales (.glb de Blender) para casas, edificios y props del mundo. Se consolida el modelo HD-2D original: sprites 2D artesanales de pixel art colocados de pie en el espacio 3D con iluminación en tiempo real, sombras arrojadas, peñas elevadas con textura de roca y agua cristalina hundida con orillas suaves (`scripts/mundo/hd2d/espejo_hd2d.gd`), eliminando por completo cualquier artefacto visual, Z-fighting o problemas de ordenación de caras. El juego recupera la riqueza artística, calidez y belleza del pixel art artesanal sin ningún tipo de glitch. |
| Confirmación | Iam lo confirma a Claude el 2026-11-06: «sí, volvemos al HD-2D». Claude deja Blender y sigue con la lógica de juego. |

### 2026-11-06 · El Bibliotecario Hueco (Jefe de Las Estanterías Colgantes)
| Qué | Decisión |
| --- | --- |
| Diseño del jefe | **Opción A: El abrigo vacío** (elegido por Iam entre las opciones de `documentacion/boceto_bibliotecario.png`): la toga púrpura con cuello de armiño del bibliotecario original flota vacía sin cuerpo dentro, con cuencas brillantes de tinta mágica violeta. |
| Mecánicas de combate | 12 de vida. Empieza dormido sobre el atril; al cruzar Maisha, despierta y levita protegido por un **escudo de 3 libros voladores** que orbitan a su alrededor. El escudo bloquea y absorbe los golpes frontales del Cetro. Destruir los 3 libros (2 impactos de Cetro o 1 explosión de semilla/fuego cada uno) lo **aturde y hace caer durante 3,6 s**, ventana en la que es vulnerable a daño directo. Fase 2 (< 8 de vida): ráfagas triples de tinta y libros más rápidos. Fase 3 (< 4 de vida): embestidas espectrales y proyectiles explosivos. Al vencerlo, la toga cae desinflada al suelo y libera la **Ficha de Mwalimu, Guardián de la Memoria**. |
| Música y ambientación | «El vals de las páginas perdidas» (`audio/musica/jefe_bibliotecario.ogg`, 51,4 s): vals rápido en Si menor a 156 BPM con coro espectral, cajita de música mágica, chelos en staccato y aleteos rítmicos de páginas de pergamino. |
| Sprites y relieve | Creados spritesheets de 80×80 (7 fotogramas: levitación, conjuro con puntero, ráfaga de tinta, aturdido, dolor, desinflado) y libros voladores de 24×24 en `arte/mundos/sigilia/estanterias/` con sus mapas de normales generados con `relieve.py`. |

### 2026-11-06 · El Canal de Tinta y su jefe Pweza (Decidido con Iam)
| Qué | Decisión |
| --- | --- |
| Trazado y mecánica (`documentacion/boceto_canal_tinta.png`) | **Navegación en placas de hielo + esclusas**: el **Sigilo de Hielo** congela un círculo de tinta líquida creando una placa de tinta helada flotante a la que Maisha se sube mientras la corriente la lleva hacia el este, combinada con ruedas doradas que abren las compuertas de las esclusas. |
| Viajero y enemigo nuevo | **Mfereji, el armiño esclusista** (en blanco junto a la primera compuerta; su ficha del Índice está en el Remanso Norte tras un tapón de Tinta Quieta, y al recuperarla enseña el Sigilo de Hielo). Enemigo nuevo: **Ruba, la Sanguijuela de Tinta** (nada oculta bajo la tinta y queda atrapada en un témpano con media cabeza fuera si congelas la tinta sobre ella). |
| Jefe: **Pweza** (`documentacion/boceto_pweza.png`) | **Opción A · El Calamar del Tintero Real** (elegido por Iam): metido dentro de un gran tintero de latón y cristal agrietado que flota en la Gran Dársena; saca tentáculos con plumillas de oro para azotar el muelle. Si congelas un tentáculo con el Sigilo de Hielo y lo golpeas con el cetro, el tintero vuelca al muelle y Pweza queda expuesto. Al vencerlo entrega la 3.ª ficha del canal. |
| Música (compuesta por Gemini) | `audio/musica/canal_tinta.ogg` («Lo que lleva la corriente», barcarola invernal en Mi menor) y `audio/musica/jefe_pweza.ogg` («El tintero del abismo»). Construcción de escena, arte 2D y lógica asignadas a Claude en `documentacion/coordinacion.md`. |

### 2026-11-07 · El Observatorio de la Aurora y su jefe Kengele (Decidido con Iam: «sigue»)
| Qué | Decisión |
| --- | --- |
| Trazado y mecánica (`documentacion/boceto_observatorio_aurora.png`) | **Bobinas astrales + Puentes de Constelación**: el **Sigilo de Rayo** activa las bobinas y diapasones astrales de cobre para encender puentes de luz estelar entre las tres terrazas escalonadas (algunos piden encender dos bobinas antes de que se apaguen). En las galerías laterales se combinan Fuego, Hielo y Rayo. |
| Viajera y enemigo nuevo | **Nyota, la astrónoma armiño** (en blanco junto a la primera cúpula; su ficha está al este de la terraza sur y al recuperarla enseña el Sigilo de Rayo). Enemigo nuevo: **Saa, el Autómata de Relojería** (centinela de cuerda que patrulla las terrazas y solo se detiene sobrecargándolo con el Sigilo de Rayo). |
| Jefe: **Kengele** (`documentacion/boceto_kengele.png`) | **Opción A · La Gran Campana Muda** (elegida por Iam): campana colosal de bronce grabada con constelaciones y badajo de tinta helada; sus tañidos mudos lanzan ondas de silencio, y hay que cargar con el Sigilo de Rayo los diapasones de la Gran Cúpula cuando embiste para que resuene de verdad y caiga aturdida. Al vencerla entrega la 3.ª ficha del observatorio. |
| Música (compuesta por Gemini) | `audio/musica/observatorio_aurora.ogg` («Donde miran las estrellas», 73,8 s) y `audio/musica/jefe_kengele.ogg` («La campana que no suena», 47,2 s). Construcción asignada a Claude en `documentacion/coordinacion.md`. |

### 2026-11-07 · Cómo se elige el sigilo (Decidido con Iam)
| Qué | Decisión |
| --- | --- |
| Cambiar de sigilo | **R** pasa al siguiente sigilo aprendido (Fuego → Hielo → … el Rayo, cuando llegue) y **U** traza el elegido. Una runa pequeña en la pantalla dice cuál está puesto |

### 2026-11-07 · La Sección Prohibida y su jefe final El Grimorio de Tinta (Decidido con Iam: «vale sigue»)
| Qué | Decisión |
| --- | --- |
| Acceso y trazado (`documentacion/boceto_seccion_prohibida.png`) | **Las 12 Fichas del Índice + Claustro de los Tres Sigilos**: al devolver los 12 nombres de Maandiko (3 en la ciudad, 3 en las Estanterías, 3 en el Canal y 3 en el Observatorio), los 12 atriles del Gran Archivo se encienden y abren la escalera subterránea bajo el atril central. **Kalamu y Mauti** bajan con Maisha por la **Escalera de los 12 Nombres**; para abrir el Triple Sello de la Rotonda hay que superar dos cámaras laterales que combinan **Fuego + Hielo** (Oeste) y **Hielo + Rayo** (Este). Enemigo nuevo: **Sombra de Renglón** (tira de tinta viva que sale de los libros encadenados y solo es vulnerable tras iluminarla/congelarla con un Sigilo). |
| Jefe final: **El Grimorio de Tinta** (`documentacion/boceto_grimorio.png`) | **Opción A · El Códice Abierto con Manos de Tinta** (elegida por Iam): tomo colosal de cuero púrpura y oro abierto de par en par, con dos grandes manos de tinta terminadas en garras de plumilla dorada y la **Pluma del Primer Nombre** clavada en el lomo; pasa las hojas invocando **capítulos de Hielo, Fuego y Rayo**, y Maisha debe activar el **pedestal del Sigilo opuesto** para rasgar el capítulo y aturdirlo. |
| Cierre del Reino de Sigilia (`arte/historia/24_sigilia_libre.png`) | **Mauti y Kalamu entran en la Rotonda, el Grimorio vuelve a ser el Índice Vivo y entrega la Pluma del Primer Nombre**: al vencer la tinta nacida del miedo a olvidar, el Grimorio deja de esconder los nombres, la tinta helada de todo Maandiko vuelve a correr líquida y dorada por los canales, y se muestra la ilustración de historia `24_sigilia_libre.png`. |
| Música y sonido (compuestos por Gemini) | `audio/musica/seccion_prohibida.ogg` («Lo que se guardó bajo llave») y `audio/musica/jefe_grimorio.ogg` («El último capítulo»), además de los sonidos del hielo (`hielo_runa`, `hielo_pisar`, `hielo_romper`) en `audio/sonidos/`. Construcción asignada a Claude en `documentacion/coordinacion.md`. |

### 2026-11-07 · El Arte de la Runa y el Cetro del Nexo (Decidido con Iam)
| Qué | Decisión |
| --- | --- |
| Quién despierta la rama Runa | **Kalamu despierta el Arte de la Runa** en el diario al llegar al Gran Archivo de Maandiko. |
| Los 6 niveles del Arte de la Runa (`documentacion/boceto_arte_runa.png`) | **Nivel 1 · Muñequeras rúnicas** (el Sigilo cuesta 16 de Aliento en vez de 20) · **Nivel 2 · Pluma de escriba** (el trazo dura más en el suelo) · **Nivel 3 ✦ Estola del Índice** (cambio grande, 2 Cristales: +1 hoja de Vida y +25 % de radio en los Sigilos) · **Nivel 4 · Sello de lacre** (activar un Sigilo devuelve 6 de Aliento) · **Nivel 5 · Manto escrito** (los Sigilos se trazan y recargan más rápido) · **Nivel 6 ✦ Halo de los 3 Sigilos** (cambio grande, 4 Cristales: +1 hoja de Vida y al trazar un Sigilo deja una chispa elemental que daña a enemigos cercanos). |
| El Cetro Nuevo al acabar Sigilia | **Opción A · El Cetro del Nexo** (elegida por Iam): vara esbelta de piedra rúnica y cristal flotante que nace al vencer al Grimorio de Tinta cuando la **Semilla del Primer Árbol** brota junto a la **Pluma del Primer Nombre**. Se sube de 0 a 6 en el Mundo 3 (Asterhaul), evolucionando desde piedra rúnica azul dormida (`0`) hasta horquilla astral (`3*`) y cristal solar con el brote y la pluma dorada (`6*`). |

### 2026-11-07 · Asterhaul (Mundo 3) — ficha general y mapa (Decidido con Iam)
| Qué | Decisión |
| --- | --- |
| Habitantes y miedo de Giza | **Los Canteros de Ámbar y el Miedo al Derrumbe**: **Mji-Jiwe** es una ciudad-anfiteatro de canteros, herreros y afinadores de diapasón tallada en un antiguo cráter al este de Kitovu que vivía del calor de la estrella caída. Giza les hizo temer que el pulso de la estrella resquebrajara la tierra y sellaron el Núcleo con tres grandes cadenas, dejando las forjas frías y a sus artesanos mudos de polvo gris. Su guía es **Mhunzi**, una vieja maestra fundidora con gafas de soldar de ámbar. |
| Los 3 poderes del Arte de la Tierra y sus rutas | **1. Carga Sísmica** (embestida pesada que rompe muros agrietados, mueve vagonetas sobre raíles y abre los secretos de Carga en Raíz) en el **Desfiladero del Meteorito** y **Las Galerías de Ámbar** (jefe: **Kifaru de Basalto**) · **2. Pulso Magnético** (atrae o repele bloques de hierro meteórico y grúas sobre la escoria fundida) en **La Fundición de Escoria** (jefe: **Nyundo, el Gran Martillo**) · **3. Resonancia de Ámbar** (hace vibrar monolitos-diapasón para encender puentes de cristal y peñascos flotantes) en **La Aguja Caída** (jefe: **Kipanga Astral**). |
| Misterio y coleccionables | **12 Esquirlas de Estrella** repartidas por Asterhaul que devuelven el pulso y el calor a los 12 artesanos en gris de Mji-Jiwe y encienden los 12 Yunques de Memoria alrededor del Gran Diapasón. |
| Mauti y el Núcleo de la Estrella | En el Desfiladero del Meteorito, **Mauti** intenta apartar un derrumbe sin ayuda y queda bajo las rocas hasta que Maisha abre paso con la Carga Sísmica; ambas figuras descubren que la estrella caída hace siglos en **El Núcleo de la Estrella** (jefe final: **El Corazón del Meteorito**) guardaba a la semilla mayor cuyo corazón aún late esperando el Cetro del Nexo. |
| Bocetos | Ambiente: `documentacion/boceto_asterhaul.png` (`herramientas/boceto_asterhaul.py`). Mapa de regiones (8×6 pantallas): `documentacion/boceto_mapa_asterhaul.png` (`herramientas/boceto_mapa_asterhaul.py`). |

### 2026-11-07 · El Desfiladero del Meteorito y Mji-Jiwe, la Ciudad del Cráter (Decidido con Iam)
| Qué | Decisión |
| --- | --- |
| El Desfiladero del Meteorito (`documentacion/boceto_desfiladero_meteorito.png`) | **Embestida con el Cetro + Vagonetas de Ámbar**: al recuperar la Esquirla de **Mwamba** en la Cantera Hundida del este, el viejo cantero enseña la **Carga Sísmica** (embestida hacia delante con onda de choque de ámbar, 20 de Aliento). Rompe muros agrietados, voltea la coraza de los **Cangrejos de Geoda (`Kaa-Jiwe`)**, impulsa vagonetas sobre raíles para derribar el derrumbe donde está atrapada **Mauti** y abre la **Puerta del Cráter** golpeando sus 3 pilares-diapasón. |
| Mji-Jiwe, la Ciudad del Cráter (`documentacion/boceto_mji_jiwe.png`) | **Anfiteatro de 3 terrazas (76×58 casillas) con el Gran Diapasón en el centro**: **Mhunzi** despierta el **Arte de la Tierra** en su Gran Forja y da el mapa de Asterhaul; el mercader herrero **Chuma** abre el Mercado de la Escoria al encender los hornos-diapasón de una terraza con Carga Sísmica; y **Mwamba** entrega 3 Cristales al encender todos los hornos de la ciudad. Las 12 Esquirlas devuelven el pulso a los 12 artesanos en gris y encienden los 12 Yunques de Memoria alrededor del Núcleo sellado por las 3 grandes cadenas. |
| Música y sonido (compuestos por Gemini) | Identidad musical en Re dórico con kalimba de láminas de hierro, marimba de piedra y percusión de yunque: `audio/musica/desfiladero_meteorito.ogg` («El eco de la piedra», 60,0 s) y `audio/musica/mji_jiwe.ogg` («La ciudad dentro del cráter», 55,4 s). Sonidos nuevos en `audio/sonidos/`: `carga_sismica.ogg`, `roca_romper.ogg`, `diapason_ambar.ogg` y `vagoneta_rodar.ogg`. |

### 2026-11-07 · Las Galerías de Ámbar y su jefe Kifaru de Basalto (Decidido con Iam)
| Qué | Decisión |
| --- | --- |
| Trazado y mecánica (`documentacion/boceto_galerias_ambar.png`) | **Cambios de agujas + Vagonetas de Ámbar + Geodas de luz**: girar las palancas de aguja cambia el desvío de los raíles para que las vagonetas impulsadas con **Carga Sísmica** derriben barricadas lejanas; en la Bóveda de las Geodas (al sur, a oscuras), golpear las geodas resonantes enciende un halo cálido que ilumina el camino. |
| Viajera y enemigo nuevo | **Kito, la talladora de ámbar** (en gris junto al primer cambio de agujas; su Esquirla está en la Veta Norte tras un muro que se rompe desviando una vagoneta, y al recuperarla abre el paso al Cruce Mayor). Enemigo nuevo: **Mchimbaji, el Escarabajo Barrenador de Ámbar** (rueda hecho una bola por las vías hasta que lo desvías con un cambio de agujas o lo chocas con una vagoneta). |
| Jefe: **Kifaru de Basalto** (`documentacion/boceto_kifaru.png`) | **Opción A · El Kifaru de Basalto y Geoda** (elegido por Iam): rinoceronte colosal acorazado con placas de basalto negro y un gran cuerno-taladro de ámbar; embiste de lado a lado en la Cámara del Ancla Oeste y, si le lanzas una vagoneta con Carga Sísmica o lo haces chocar contra un pilar, su coraza dorsal se abre dejando expuesta la geoda de ámbar de su lomo. Al vencerlo suelta la primera Cadena del Cráter y la 3.ª Esquirla de la mina. |
| Música y sonido (compuestos por Gemini) | `audio/musica/galerias_ambar.ogg` («Las vetas que cantan», 62,6 s) y `audio/musica/jefe_kifaru.ogg` («El cuerno de basalto», 41,7 s). Sonidos nuevos en `audio/sonidos/`: `aguja_cambiar.ogg`, `geoda_encender.ogg` y `kifaru_embiste.ogg`. Construcción asignada a Claude en `documentacion/coordinacion.md`. |

### 2026-11-07 · La Fundición de Escoria y su jefe Nyundo (Decidido con Iam)
| Qué | Decisión |
| --- | --- |
| Trazado y mecánica (`documentacion/boceto_fundicion_escoria.png`) | **Pulso Magnético + Puentes-grúa y Bloques-imán sobre la escoria fundida**: un pulso con el Cetro del Nexo atrae o repele bloques de hierro meteórico, puentes-grúa colgados de cadenas y compuertas de crisol para cruzar los ríos de escoria incandescente. |
| Viajero y enemigo nuevo | **Moto, el maestro gruista** (espera en gris junto a la primera grúa; su Esquirla está en el Crisol Norte y al recuperarla enseña el **Pulso Magnético**). Enemigo nuevo: **Kovu de Escoria (Salamandra de Hierro Fundido)** (nada por la escoria con cresta de hierro meteórico y, si lo atraes a piedra fría con el Pulso Magnético, su coraza se enfría y se agrieta). |
| Jefe: **Nyundo, el Gran Martillo** (`documentacion/boceto_nyundo.png`) | **Opción B · El Herrero de 4 Tenazas** (elegido por Iam): autómata de forja colosal con cuatro brazos articulados en forma de tenaza al rojo vivo que agarra bloques de hierro del río de escoria en la Cámara del Ancla Este; hay que repeler sus propias tenazas con el **Pulso Magnético** cuando ataca para abrir su peto de bronce y golpear su núcleo. Al vencerlo suelta la segunda Cadena del Cráter y la 3.ª Esquirla de la fundición. |
| Música y sonido (compuestos por Gemini) | `audio/musica/fundicion_escoria.ogg` («El hierro que no duerme», 61,3 s) y `audio/musica/jefe_nyundo.ogg` («Las cuatro tenazas del crisol», 40,6 s). Sonidos nuevos en `audio/sonidos/`: `pulso_magnetico.ogg`, `bloque_atraer.ogg`, `kovu_sumerge.ogg`, `kovu_enfria.ogg` y `nyundo_tenaza.ogg`. Construcción asignada a Claude en `documentacion/coordinacion.md`. |

### 2026-11-12 · La Aguja Caída y su jefe Kipanga Astral (Decidido con Iam)
| Qué | Decisión |
| --- | --- |
| Trazado y mecánica (`documentacion/boceto_aguja_caida.png`) | **Resonancia de Ámbar + Monolitos-diapasón y Puentes de Cristal**: hacer vibrar los monolitos con el Cetro del Nexo emite ondas sónicas continuas que activan puentes de cristal flotante y alinean peñascos en el abismo de viento astral hacia la cumbre. |
| Viajera y enemigo nuevo | **Pigo, la afinadora de campanas** (espera en gris en la base de la aguja; su Esquirla está en la Cresta de los Diapasones y al recuperarla enseña la **Resonancia de Ámbar**). Enemigo nuevo: **Popo de Obsidiana (Murciélago Resonante)** (aturde con chillidos ultrasónicos si no desvías su eco haciendo resonar el diapasón cercano). |
| Jefe: **Kipanga Astral** (`documentacion/boceto_kipanga.png`) | **Opción A · El Halcón de Obsidiana y Cristal** (elegido por Iam): rapaz titánica con armadura de lajas de obsidiana, corazón de cristal resonante y garras de hierro meteórico en el Nido de la Cima; planea lanzando plumas-cuchilla que emiten zumbidos y, al hacer vibrar los monolitos con la Resonancia de Ámbar, la onda de choque rompe su vuelo y cae aturdido. Al vencerlo suelta la tercera y última Cadena del Cráter y la 3.ª Esquirla de la cumbre, desbloqueando el Núcleo de la Estrella. |

### 2026-11-12 · El Observatorio de la Aurora, construido (Iam: «hazlo todo de una»)
Lo que se decidió con Iam el 2026-11-07 (bobinas y puentes, Nyota, Saa, Kengele opción A) está hecho. Estos detalles los ha puesto Claude al construirlo; si alguno no gusta, se cambia:

| Qué | Cómo ha quedado |
| --- | --- |
| Las otras dos fichas | **Darubini**, tallista de lentes (en la Galería del Solsticio), y **Mlinzi**, el campanero (la suelta Kengele: la llevaba colgada del badajo). En Maandiko ocupan dos sitios de escribas en blanco |
| La ficha de Nyota | En un rincón al sur de su terraza, tras un tapón de Tinta Quieta y con un Saa de ronda que todavía no se puede parar (hay que esquivarlo) |
| Los puentes | El primero pide una bobina; los dos del Claustro, dos bobinas en 7 s; el de la Gran Cúpula, las dos **bobinas mayores**: la del oeste en la isleta de un estanque (Hielo + Rayo) y la del este tras Tinta Quieta (Fuego + Rayo) |
| Las ondas de silencio de Kengele | Además de quitar 1 hoja, dejan a Maisha **3 s sin poder trazar sigilos** |
| R | Ahora pasa por los tres sigilos aprendidos: Fuego → Hielo → Rayo |
| Arreglo | El Sigilo de Fuego quemaba a Maisha al trazarlo; ya no |

### 2026-11-13 · La Sección Prohibida y el final de Sigilia, construidos (Iam: «sí, sigue»)
Lo decidido con Iam el 2026-11-07 (los 12 nombres, el Claustro de los Tres Sigilos, la Sombra de Renglón, el Grimorio opción A, el cierre con Mauti y Kalamu) está hecho. Estos detalles los ha puesto Claude al construirlo; si alguno no gusta, se cambia:

| Qué | Cómo ha quedado |
| --- | --- |
| Los tres nombres que faltaban | Solo había 9 fichas. Las otras tres están en rincones de Maandiko: **Kurasa** (pasadora de páginas, lee en la plaza), **Muhuri** (selladora: fue quien cerró la Sección) y **Wimbo** (cantor del Archivo) |
| Qué pedestal rasga cada capítulo | El fuego se borra con **hielo**, el hielo se parte con **rayo**, el rayo se pierde en el **fuego**. El pedestal que toca late, y Kalamu lo cuenta antes |
| La Sombra de Renglón | La fija **cualquier** sigilo, no solo el fuego o el hielo |
| El Triple Sello | Primero los dos sellos de las cámaras (despiertan los pedestales del Claustro), luego los tres pedestales, cada uno con su sigilo |
| El título del final | «Sigilia recuerda · Fin del segundo mundo · Continuará en Asterhaul...» |
| Arreglo | En Sigilia, si Maisha caía se quedaba caída para siempre. Ahora se levanta donde entró en la escena (o a la entrada de la Rotonda, contra el Grimorio) |

### 2026-11-13 · El Núcleo de la Estrella y El Corazón del Meteorito (Decidido con Iam: «vale»)
| Qué | Decisión |
| :--- | :--- |
| Acceso y estructura (`documentacion/boceto_nucleo_estrella.png`) | **Descenso en espiral por las 3 Cámaras de Prueba + Santuario**: al romper las 3 Cadenas del Cráter (**Kifaru**, **Nyundo** y **Kipanga Astral**) y despertar los **12 Yunques de Memoria** en Mji-Jiwe, se abre el pozo central. Tres salas consecutivas obligan a combinar **Carga Sísmica**, **Pulso Magnético** y **Resonancia de Ámbar** antes de cruzar la Puerta Triple hacia la arena final. |
| Jefe final: **El Corazón del Meteorito** (`documentacion/boceto_corazon_meteorito.png`) | **Opción A · La Semilla Estelar Encadenada**: núcleo poliédrico de ámbar vivo flotando dentro de tres aros giratorios de hierro meteórico encadenados al altar estelar. |
| Mecánica de combate y clímax con **Mauti** | **3 Fases por poder + Mauti sostiene la luz estelar**: cada aro exterior cede ante un poder de la Tierra (*Sísmica -> Magnético -> Ámbar*) antes de golpear el núcleo con el Cetro. Al caer herido el corazón, **Mauti** acompaña a Maisha al descubrir que la estrella caída siglos atrás guardaba a la semilla mayor caída antes que Maisha; juntas energías calman el núcleo y completan el **Cetro del Nexo**, abriendo el último mundo. |
| Modo HD-2D por defecto (`H`) | Iam confirma su prioridad: que todo funcione limpio al pulsar `H` sin fallos visuales en ninguna escena y que el juego pueda lanzarse directamente con el modo **HD-2D** activo. |

### 2026-11-14 · El Arte de la Runa y el Cetro del Nexo, construidos (Claude)
| Tema | Cómo ha quedado |
| :--- | :--- |
| Nivel II «el trazo dura más» | La runa prende una segunda vez 0,45 s después (cuenta dos veces en charcos y enemigos). El hielo no hace una segunda placa. |
| Nivel IV «devuelve 6» | Devuelve 6 de Aliento siempre que se traza (más simple que mirar si tocó algo). |
| Nivel VI «chispa elemental» | 1 de daño a los enemigos que quedan hasta 26 px fuera del círculo del Sigilo. |
| Prendas de la Runa | En zonas propias: no quitan las de la Raíz ni las del Aliento. |
| El Cetro del Nexo | Es el mismo cetro, transformado: la Semilla brota y lo abraza con la Pluma (así el Arte del Cetro sigue valiendo). Nace dormido (`nexo_0`) y subirá con el Arte de la Tierra. |

### 2026-11-14 · El Desfiladero del Meteorito, construido (Claude)
| Tema | Cómo ha quedado |
| :--- | :--- |
| Entrada a Asterhaul | Por el este del Kitovu: un desprendimiento tapa el sendero hasta que nace el Cetro del Nexo. |
| Tecla de la Carga Sísmica | **I** (junto a J, K, L y U). Falta darle botón en el mando. |
| La cantera antes de la Carga | La Esquirla de Mwamba está en la Cantera Hundida y se llega andando: hay que esquivar a los Kaa-Jiwe (aún no se les puede hacer nada) cubriéndose tras las peñas. El muro agrietado que el boceto ponía en su entrada está dentro, guardando la inscripción de los primeros canteros. |
| La vagoneta del oeste | Aparta un montón de rocas al final de su vía (un secreto). |
| La especie de los canteros de Asterhaul | **Damanes de roca** (aprobado por Iam el 2026-11-15): rechonchos, sin cola, de roquedal. Base en `_daman_base()` de `dibujar_aldeanos.py`; Mwamba es el primero. |
| Mji-Jiwe | Aún no existe: la Puerta del Cráter se abre y deja ver la escalera, pero no se cruza. |

### 2026-11-15 · Mji-Jiwe, parte 1, construida (Claude)
| Tema | Cómo ha quedado |
| :--- | :--- |
| Los 12 artesanos | Mwamba (Desfiladero), 8 en la ciudad (Jabali, Kokoto, Tofali, Cheche, Makaa, Bati, Mlio, Sauti) y Kito, Moto y Pigo (los de las Galerías, la Fundición y la Aguja). |
| Las Esquirlas | Son intercambiables: cualquiera despierta a cualquier artesano de la ciudad (quien juega elige a quién). La de Mwamba es solo suya. |
| Los hornos | 6: los 4 de la terraza media abren el mercado; los 6, el regalo de Mwamba (3 Cristales). |
| La Losa del Núcleo | Se pisa (es una tapa): el pozo se abrirá con los 12 yunques y las 3 cadenas rotas. |
| Mhunzi | No está en gris: mantiene vivo un rescoldo. Despierta el Arte de la Tierra (solo la marca: los 6 niveles de la rama están por decidir con Iam). |
| Pendiente para la parte 2 | La tienda de Chuma por dentro y la rama del Arte de la Tierra en el diario. |

### 2026-11-16 · Las Galerías de Ámbar y el Kifaru, construidos (Claude)
| Tema | Cómo ha quedado |
| :--- | :--- |
| Entrada | La verja del oeste de Mji-Jiwe la abre Mhunzi al despertar el Arte de la Tierra. |
| Las vías | Continuas por toda la mina. Lo que rueda obedece a la aguja de cada desvío; las barricadas, la reja y las vagonetas paradas cortan la vía. |
| Cómo se vence al Mchimbaji | Desviándolo al ramal muerto del Cruce (se estampa y queda panza arriba) o con una vagoneta lanzada. Una Carga de frente solo lo manda por donde venía. |
| La Bóveda | A oscuras solo ella; las geodas encendidas se quedan encendidas. Las cinco dan un secreto. |
| El Kifaru | Dos maneras de abrirle la coraza: que se estampe contra un pilar (hay 4) o una vagoneta lanzada (la de la cámara, o la del Cruce si se mete dentro). |
| Las Esquirlas de la mina | La de Kito (solo suya), la de la Bóveda y la del Kifaru (estas dos valen para cualquier artesano de la ciudad). |

### 2026-11-16 · La Fundición de Escoria y Nyundo, construidos (Claude)
| Tema | Cómo ha quedado |
| :--- | :--- |
| Entrada | La verja del este de Mji-Jiwe se abre sola al romperse la Cadena del Oeste. |
| Tecla del Pulso Magnético | **O** (junto a la I de la Carga). Falta darle botón en el mando. |
| «Atrae o repele» con una sola tecla | La regla es: **lo quieto viene; lo que viene, se va**. Barcazas, bloques y Kovu vienen; subida al hierro, el hierro se va y la lleva; las tenazas y los bloques que Nyundo le lanza se dan la vuelta. |
| Cómo se llega a la Esquirla de Moto sin el Pulso | La primera barcaza tiene cabrestante (un golpe y sale): el boceto la ponía tras una barcaza de Pulso, y el Pulso lo enseña Moto al recibirla. |
| La escoria | No hace daño: no se pisa (como el agua). |
| Nyundo | No se mueve del sitio. Las dos maneras de abollarle el peto son devolverle la tenaza o el bloque. |

### 2026-11-17 · La Aguja Caída y Kipanga Astral, construidos (Claude)
| Tema | Cómo ha quedado |
| :--- | :--- |
| Entrada | La verja del norte de Mji-Jiwe (el ascensor) se abre al tener rotas las dos primeras cadenas. |
| Tecla de la Resonancia de Ámbar | **P** (junto a la O del Pulso). Falta darle botón en el mando. |
| Para que no fuera «otro Observatorio» | En planta se parecen (terrazas sobre el vacío y puentes que se encienden), así que aquí la regla es otra: **el sonido se contagia**. Maisha solo hace cantar monolitos; su onda despierta al siguiente (3 → 2 → 1), el cristal solo aguanta donde llega una onda, y los peñascos acuden al que canta. |
| Cómo se llega a la Esquirla de Pigo sin la Resonancia | Con un golpe de Carga a un monolito de la Base: un campanazo corto que tiende el primer puente lo justo para cruzarlo corriendo. El boceto la ponía en la Cresta, y la Resonancia la enseña Pigo al recibirla. |
| El vacío | Aquí sí se cae: 1 hoja y de vuelta al último suelo firme. |
| «Aturde» del Popo | Los controles van al revés 1,6 s (lo mismo que las esporas de Kuvu). Bajo la onda de un monolito, a Maisha no le afecta. |
| Kipanga | Solo se le tira con la onda de un monolito del Nido. Su respuesta es enmudecer ese monolito con dos plumas-cuchilla: hay que romperlas o cambiar de monolito. |
| Las tres cadenas | Rotas las tres (`cadena_oeste_rota`, `cadena_este_rota`, `cadena_norte_rota`). El Núcleo de la Estrella aún no está construido. |

### 2026-11-17 · El Núcleo de la Estrella y el Corazón del Meteorito, construidos (Claude)
| Tema | Cómo ha quedado |
| :--- | :--- |
| Cuándo se abre | La Losa de Mji-Jiwe, con las tres cadenas rotas **y** los doce yunques. Con las Esquirlas que hay se pueden despertar los doce (sobra una). |
| Las tres Cámaras | En orden (cada sello abre la siguiente): Sísmica → Magnética → Resonancia. Reutilizan las piezas de los tres caminos para que el final sea un repaso de lo aprendido. |
| El tercer sello | Un monolito que solo cuenta la Resonancia de Maisha (ni el eco de otro monolito ni un campanazo de la Carga): hay que cruzar el puente. |
| El Corazón | No se le «mata»: los aros se rompen por fases (Carga, Pulso, monolito) y el núcleo se golpea con el cetro hasta que se calma. |
| La semilla mayor y Mauti | Siempre en neutro. Mauti es quien entiende que la semilla tenía miedo; las dos manos la calman. |
| El Cetro del Nexo | Despierta del todo al final (`nexo_6`), aunque la rama del Arte de la Tierra aún no esté hecha. Cuando se haga, el cetro despierto se mantiene. |
| El cuarto mundo | Sin nombre todavía: la pantalla de fin dice «Continuará...». (Ya decidido: el Valle del Ocaso, ver 2026-11-18.) |

### 2026-11-17 · El Arte de la Tierra y el Mercado de la Escoria (Decidido con Iam, sobre `documentacion/boceto_arte_tierra.png`)
| Qué | Decisión |
| :--- | :--- |
| Los 6 niveles del Arte de la Tierra | **Opción A · Oficio del Cráter**: 1 Grebas de basalto (la Carga cuesta 16 de Aliento) · 2 Cinto de ámbar (+20 % de alcance de la Carga y la Resonancia) · 3 ✦ Hombrera de geoda (2 Cristales: +1 hoja de Vida y la Carga quita 2) · 4 Guantes de imán (+6 de Aliento cada vez que la Carga rompe o enciende algo) · 5 Faldón de forja (una Carga cada 0,55 s) · 6 ✦ Aura de la Semilla (4 Cristales: +1 hoja de Vida y la Carga suelta una onda de ámbar que daña alrededor). |
| El Cetro del Nexo | Sube con la rama (`nexo_0` … `nexo_6`); al calmar el Corazón despierta del todo (`nexo_6`) aunque la rama no esté llena. |
| El Mercado de la Escoria (Chuma, con `mercado_escoria`) | Los cuatro artículos del boceto: **Piedra de amolar** (4 Cristales: la Carga empuja más), **Fuelle de rescoldo** (5: +15 % de recarga de Aliento), **Farol de geoda** (6: más luz en las minas y las Esquirlas brillan desde lejos) y **Delantal de forja** (8: prenda). |

### 2026-11-18 · El cuarto mundo: el Valle del Ocaso (Decidido con Iam, sobre el pergamino del diario `documentacion/cuarto_mundo_mapa.png`)
| Qué | Decisión |
| :--- | :--- |
| Nombre y lugar | **El Valle del Ocaso**, al sur del Kitovu (la mancha morada del pergamino). Es el último mundo: lo abre el Cetro del Nexo despierto. |
| El miedo de Giza | **A · Miedo a que llegue la noche**: el valle está detenido en un atardecer eterno; sus habitantes pararon el sol para que el día no se acabara nunca. Es donde nace Giza («el miedo a que las cosas acaben»). |
| Mecánica propia | Luz y sombra: mover el sol (o su luz) y usar las sombras largas del atardecer como caminos y puentes. Los detalles, con el boceto. |
| Quién vive allí | **A · Zorros fénec farolilleros** (*mbweha*), que cuidan los faroles del atardecer. |
| Boceto | **A · Lo hace Gemini** (pedido en `coordinacion.md`); Claude construye cuando Iam lo apruebe. |

### 2026-11-20 · El Valle del Ocaso: guía, jefe final y mapa (Decidido con Iam, sobre los bocetos de Gemini)
| Qué | Decisión |
| :--- | :--- |
| Guía mbweha | **A · Mwanga, el Viejo Farolillero** (`boceto_personajes_ocaso.png`): encendió el último farol antes de que pararan el sol; gafas de latón y vara con farol de ámbar. |
| Jefe final | **A · Jua-Giza, el Sol Encadenado**: disco solar agrietado entre aros de reloj; pelea de luz y sombra; Maisha y Mauti no lo destruyen: sueltan los pesos del reloj y llega la primera noche. |
| Mapa y primera zona | **Tal cual**: Mirador del Ocaso → Jioni (Ciudad de los Faroles) → Dunas de Penumbra (Kivuli) / Jardín de los Faroles (Mondo) / Calzada de los Obeliscos (Saa-Mchanga) → El Horizonte Inmóvil. 12 Faroles de la Hora y 3 secretos. Se empieza por **El Mirador del Ocaso** (`boceto_mirador_ocaso.png`). |

### 2026-11-21 · Jioni, la Ciudad de los Faroles (Decidido con Iam, sobre `documentacion/boceto_jioni.png`, pintado por Claude porque el de Gemini no estaba)
| Qué | Decisión |
| :--- | :--- |
| Qué le pasa a la ciudad | **A · Los Desvelados**: sin noche nadie duerme; los fénec están agotados, con ojeras, repitiendo su faena. Cada **Farol de la Hora** colgado en la Plaza de los Doce Faroles devuelve una hora de la tarde: alguien por fin descansa y ayuda. |
| Guía | **A · Kibatari**, el joven aprendiz de Mwanga, que nunca ha visto la noche. |
| Trazado | **Tal cual**: la Escalera del Arco (desde el Mirador), la Plaza de los Doce Faroles, la Torre del Reloj de Arena (ata el sol con tres cadenas), el Barrio de las Cortinas (oeste), el Mercado del Crepúsculo (este) y cuatro salidas: Dunas de Penumbra (oeste), Jardín de los Faroles (este), Calzada de los Obeliscos (sureste) y la Puerta del Horizonte (sur, sellada). |

### 2026-11-21 · Los tres caminos del Valle del Ocaso (Decidido con Iam, sobre los bocetos de Gemini)
| Qué | Decisión |
| :--- | :--- |
| Orden | Primero **Las Dunas de Penumbra** (oeste, `boceto_dunas_penumbra.png`); después el Jardín de los Faroles y la Calzada de los Obeliscos. |
| Jefes | Las tres **opciones A**: **Kivuli, el Alacrán de Reloj de Arena** (se hunde en su sombra; girando el sol para que le dé de lleno se vuelca y deja el reloj expuesto) · **Mondo, el Serval de Mil Reflejos** · **Saa-Mchanga, el Autómata Reloj de Arena**. |

### 2026-11-21 · El Jardín de los Faroles (Construido sobre `documentacion/boceto_jardin_faroles.png`, de Gemini, con el jefe que eligió Iam)
| Qué | Decisión |
| :--- | :--- |
| Trazado | **Tal cual el boceto**: Pérgola de entrada (Prisma Solar), Claustro de los Prismas, Pabellón del Té (secreto, tras una celosía ilusoria), Estanque de los Reflejos (dos pasarelas gemelas) e Invernadero (Mondo y cuatro espejos). |
| Cómo va la luz | El rayo va casilla a casilla: los **espejos de ángulo** («/» o «\», un golpe) lo doblan; el **prisma** deja seguir el dorado y saca un haz **violeta** por la cara que se le gire. El dorado abre la verja; el violeta deshace la celosía y delata la pasarela falsa. |
| Polillas de papel | No pican: se posan en los espejos encendidos y tapan la luz. Un golpe o la Resonancia de Ámbar las rompen. |
| Mondo (opción A) | Se parte en él y dos reflejos delante de los espejos altos; un golpe a un espejo suelta un rayo en diagonal: los reflejos que toca se esfuman y el de verdad cae aturdido. 9 de vida, 3 golpes por aturdimiento. Suelta la **Pesa del Este**. |

### 2026-11-21 · La Calzada de los Obeliscos (Construida sobre `documentacion/boceto_calzada_obeliscos.png`, de Gemini, con el jefe que eligió Iam)
| Qué | Decisión |
| :--- | :--- |
| Trazado | **Tal cual el boceto**: Desde Jioni, el Pilar I, el Balcón del Mediodía (secreto), el Viaducto de los Centinelas y la Rotonda de Saa-Mchanga, islas sobre el abismo. |
| Sombras encadenadas | Cada tramo pide una hora: oeste (Jioni–Pilar), este (Pilar–Balcón), sur (Pilar–Viaducto y Viaducto–Rotonda). Al girar el sol se abre uno y se cierra otro. |
| Centinelas de Reloj | En penumbra andan y pegan, y nada les hace daño; al sol se quedan de piedra y la Carga Sísmica los rompe. |
| Saa-Mchanga (opción A) | Se carga, barre la Rotonda con un rayo de sol (a salvo en la sombra de un obelisco) y se inclina: una Carga o girar el Reloj lo vuelca. 9 de vida, 3 golpes por vuelco. Suelta la **Pesa del Sur**. |
| La Puerta del Horizonte | Se abre en Jioni con las tres pesas (`tres_pesos`). |

### 2026-11-21 · Jioni parte 2 y el final (Decidido con Iam, sobre `boceto_mercado_crepusculo.png` y `boceto_horizonte_inmovil.png`, de Gemini)
| Qué | Decisión |
| :--- | :--- |
| Orden | Primero el **Mercado del Crepúsculo**; el Horizonte Inmóvil, como cierre. |
| Mercado | **Opción A**: la tienda de Kikombe (reloj, lente, botas y Capa del Farolillero) y, con los doce Faroles, la **Bendición del Crepúsculo** (+1 hoja). Sin rama nueva en el diario. |
| El duodécimo Farol | Kikombe regala el farol de su puesto al abrir la tienda (con los tres caminos salían once). |
| El Horizonte Inmóvil | **Tal cual el boceto**: la pasarela de las tres pesas, Jua-Giza en tres fases (sombra, luz, calma), Mauti al final y el epílogo de la Primera Noche, sin matar al sol. |

### 2026-11-21 · El Horizonte Inmóvil, construido (sobre el boceto de Gemini, tal cual)
| Qué | Decisión |
| :--- | :--- |
| Jua-Giza | 12 de vida, cuatro por cadena: Oeste (llamaradas y contrapeso con la Carga), Este (velo; los dos espejos altos a la vez dejan el broche al aire), Sur (olas con hueco, rayos cruzados y el candado que brilla). No se le mata: se le suelta. |
| El final | Mauti llega, calman al sol con el Cetro del Nexo, y llega la Primera Noche: pantalla del final «La Primera Noche · Fin de Maisha». |

### 2026-12-22 · Los fallos del análisis crítico (Iam elige empezar por ellos)
| Qué | Decisión |
| :--- | :--- |
| Motor | **Compatibility** (OpenGL) en vez de Forward+ (Vulkan). En los Mac con Intel, Vulkan no puede preparar los cálculos de Forward+ (19 errores en cada arranque). Se puso el 2026-10-22 para una niebla volumétrica que ya no se usa. Se pierde un velo claro y parte de los rayos de sol; los colores quedan como están pintados. |
| Color del suelo | La capa del suelo no decía que era un color (`source_color`), y con Vulkan salía lavada. Ahora se ve igual en los dos motores. |
| Objetos casi negros | El sol viene de detrás y a las fachadas solo les llegaba un 39 % de luz. Edificios y jefes llevan luz propia (0,86) en su sombreador. El puesto en ruinas, además, está pintado en gris oscuro. |
| Cambiar de sigilo con mando | **Stick derecho hacia la derecha**: era lo único libre (todos los botones tienen ya una acción). Umbral alto (0,6) para que no salte al pulsar R3. |
| Ayudas en pantalla | Tecla o botón según lo último usado (`scripts/globales/mando.gd`), con los nombres del mando de Xbox. En los textos, la tecla va entre llaves: `{J}`. |
| `cambiar_explosivo` (Q) | Borrada: no la usaba nada. |
| Versión de la portada | Sale de `application/config/version`. |

### 2026-12-22 · Las ciudades, una a una: Jioni (Iam: «Sí, las ciudades»)
| Qué | Decisión |
| :--- | :--- |
| Orden | Primero Jioni (la que peor estaba). Si a Iam le gusta, el mismo nivel en Maandiko y en Mji-Jiwe. |
| Suelo | Losas de piedra, montones de arena y calles de adoquín. Parecía lava porque la paleta no tenía beis y todo saltaba a naranja: Jioni usa ahora su propia paleta. |
| Casas | Una distinta por vecino, y cuentan quién vive dentro. El horno de Kesho está **frío** mientras no descansa (no se atreve a acabar la hogaza) y se enciende cuando descansa. Cuatro casas más, sin dueño, para que sea una ciudad. |
| Calles | Fuente, palmeras, ropa tendida, bancos, tinajas, macetas, cajas y diez farolas que se encienden en la Primera Noche. |
| Vecinos | Cada fénec, con su cuerpo, su ropa y su oficio, despierto y desvelado. |
| Partidas guardadas | Si alguien guardó donde ahora hay una casa, aparece en la plaza. |
| Prueba del Kitovu | Fallaba de vez en cuando, también antes de esto: si el sorteo ponía dos manchas pegadas, la prueba dejaba a Maisha dentro de la vecina. Ahora entra por un lado libre (42 de 42). El juego no cambia. |

### 2026-12-23 · Las ciudades, una a una: Maandiko (Iam: «Sí, Maandiko»)
| Qué | Decisión |
| :--- | :--- |
| Suelo | Nieve en montones suaves (antes, un ruido blanco a rayas), calles de adoquín morado con la nieve apartada a los lados y una senda pisada de cada puerta a la calle. |
| Plaza del Índice | Un disco de losas con aros de latón y **doce placas, una runa por cada nombre** del Índice. |
| Casas | Una por oficio, y todas a oscuras: **cada casa se enciende cuando su escriba recupera el nombre**, y el vecindario, una ventana más con cada nombre. Así se ve despertar la ciudad. La canción de la pared de Wimbo se corta a la mitad hasta entonces. |
| Escribas | Los ocho, con cuerpo, ropa y oficio propios, en color y en blanco (antes eran el mismo dibujo). En blanco, la ropa es un poco más oscura para que se vean en la nieve. |
| Calles | Tendederos de páginas, carros de libros, leña, barriles de tinta, bancos, braseros, tablones y un muñeco de nieve con orejas de armiño. |
| Mapa | Las casas ya no son letras del mapa: las coloca la escena. Fuera dos pinos y dos rocas que quedaban dentro. |
| HD-2D | Un edificio puesto del revés salía roto (la torre a un lado y su dibujo al otro). Arreglado para todos los mundos. |

## 2026-12-23 · Mji-Jiwe repintada

| Qué | Decisión |
| --- | --- |
| Casas | Una por oficio, con lo que cuenta cada artesano: a la estrella de Bati le faltan dos puntas hasta que despierta; Tofali le pone un lazo al bloque; Makaa abre el saco. |
| Despertar | Al llegar, Maisha dice que ninguna chimenea echa humo. Ahora **cada artesano que despierta enciende su casa y su chimenea**, y cada yunque, una farola. |
| Gran Forja | Nueva y mucho más grande: dos torres-horno, portal de ámbar y la estrella de doce puntas. |
| Artesanos | Los ocho, con cuerpo, ropa y oficio propios, en color y en gris (antes eran tres dibujos repetidos). |
| Suelo | Terraza alta de roca malva con una ronda de adoquín que llega a cada puerta. Menos naranja, para que resalten las casas. |
| Sitios | Las casas se han movido un poco hacia la pared del cráter, para dejar libre la ronda. Los hornos, los yunques y las Esquirlas siguen donde estaban. |
| Otros mapas | El taller de Kito (Galerías) y la caseta de Moto (Fundición) usan la casa nueva. |

## 2026-12-23 · Los diálogos, reescritos

| Qué | Decisión |
| --- | --- |
| Por qué | A Iam le sonaban robóticos: todos con el mismo molde, explicando la historia en orden y cerrando con una frase bonita. La historia no cambia. |
| **Maisha habla** | Contesta en voz alta, con frases cortas. Antes solo pensaba. **Confirmado por Iam (2026-12-23).** |
| Manías | Cada personaje tiene la suya: Mauti lo cuenta todo y dice que ha llegado antes; Korongo susurra; Sungura no para; Corteza da las gracias una sola vez. |
| Se conocen | Kasia y Bata se pican, Nungu le debe tres semanas a Corteza, Shamba y Kalamu se escribían cartas, Pino presume del ciervo. Seis charlas nuevas. |
| «Mi abuela decía» | Solo Shamba, Mdiria y Ndoto (y el abuelo de Bata, por la trama). |
| Sin tocar | Los pensamientos de Maisha al llegar a los sitios, los ecos y las ilustraciones, salvo retoques. |
| Fallos arreglados | La charla de Mauti en Maandiko y la del abuelo de Bata no salían nunca; la caja enseñaba el nombre de los escribas que lo habían perdido. |

## 2026-12-23 · El arranque: el asalto de noche

| Qué | Decisión |
| --- | --- |
| Por qué | El cetro llegaba a los ocho minutos, después de cuatro recados, y la primera noche pasaba sin que ocurriera nada. |
| **Opción elegida por Iam** | «El asalto de noche»: el cetro se enciende solo, los Petrinos rompen la cerca y Maisha pelea por primera vez en el huerto. |
| El cetro | No se lo da Shamba: lo coge Maisha de la pared, y sin él no sale de la casa. |
| La pelea | Un Petrino solo para aprender el golpe y luego tres. Caer no castiga: se sigue por donde iba. Shamba aparta con el rastrillo, sin hacer daño. |
| La leyenda | Se cuenta a la mañana siguiente, cuando ya hay algo que explicar. Con ella, el mapa partido. |
| Zanahorias y pesca | Favores, sin prisa. Dan sopa (una y dos). La sopa pasa a llamarse «Sopa caliente», porque ya no es solo de Juncia. |
| Partidas a medias | Las que estaban en los recados vuelven a esa noche. Lo cosechado y lo pescado no se pierde. |

## 2026-12-23 · Las rutas repetidas: cada camino de Raíz, otra cosa que hacer

| Qué | Decisión |
| --- | --- |
| Por qué | Seis caminos de Raíz eran la misma misión con otro objeto: busca tres, llévalos, se abre un paso, oyes el eco. Propuesta con imagen: `boceto_rutas_raiz.png`. |
| Propuesta | Cañada: pastorear. Orilla: carrera con Kasia. Cobrizo: guiar a Fuko por el sonido. Pasarelas: pescar en silencio. Surcos: repetir de memoria el camino de Sungura. Msafiri se queda igual. Se hacen de una en una. |
| **Elegido por Iam** | Empezar por las cabras de Mbuzi. Las otras cuatro, pendientes de su visto bueno. |
| Las cabras | Huyen de Maisha y hay que llevarlas al corral andando por detrás. Correr o golpear las espanta. |
| Tumbo | Se planta si la miras y te sigue si le das la espalda. La misión y Mbuzi dan la pista, no la solución. |
| El corral | Ya no va pintado en la casa: es de verdad, con muro, portillo, pesebre y abrevadero. En 3D el pintado tapaba a las cabras. |
| Las cabras, repintadas | Más grandes, en tres pelajes, y andan con cuatro fotogramas. No se vuelven grises con la cañada, para que se vean. |
| Partidas a medias | Quien ya tenía el encargo hecho lo conserva. Quien lo tenía a medias pierde los cencerros recogidos y pasa a las cabras. |

## 2026-12-23 · La carrera de Kasia (Orilla de Juncos)

| Qué | Decisión |
| --- | --- |
| **Elegido por Iam** | «Sí, la carrera»: el segundo de los cinco caminos. Fuera los tres remos. |
| El recorrido | Poste del norte, poste del sur y vuelta a la raya. Así Kasia te adelanta bajando y la puedes cazar subiendo, al final. |
| Los cangrejos | Son de arena, no de herrumbre: se saltan con Acción. Un tropezón frena, pero no quita vida. |
| Perder | No castiga: se repite hablando con Kasia, y cada vez rema un poco más cansada. |
| La balsa | Ya no está rota: es suya y no se la presta a quien corra menos que ella. |
| Partidas a medias | Quien ya tenía la balsa la conserva. Quien buscaba los remos pasa a la carrera. |

## 2026-12-23 · Fuko, perdido (Camino Cobrizo)

| Qué | Decisión |
| --- | --- |
| **Elegido por Iam** | «Sí, Fuko»: el tercero de los cinco caminos. Fuera las tres campanillas. |
| Dónde está | Justo enfrente de su casa, con el arroyo en medio. Lleva tres noches oliendo su cama. |
| Cómo se le guía | Va recto al último ruido: golpe (cerca), Latido o semilla (lejos). No rodea nada, así que hay que llevarlo al puente. |
| Los topos | También oyen. Si uno sale al lado de Fuko, le asusta y le hace correr, pero no se le puede hacer daño ni fallar el encargo. |
| Las campanillas | Se las comieron los topos: por eso se perdió. Los ganchos vacíos de su puerta se quedan. |
| La mancha | Ya no guarda nada del encargo: es opcional. |
| Partidas a medias | Quien ya tenía la galería abierta la conserva. Quien buscaba campanillas las pierde y habla con Fuko de nuevo. |
| Fallo antiguo arreglado | Si Maisha golpeaba justo después de recibir daño o tomar sopa, podía quedarse sin poder golpear más. Era de todo el juego. |
| Y otro más | Si el Petrino se deshacía mientras se enseñaba el golpe, las lecciones siguientes ya no salían. |

## 2026-12-23 · El pez gordo (Las Pasarelas)

| Qué | Decisión |
| --- | --- |
| **Elegido por Iam** | «Sí, Korongo»: el cuarto de los cinco caminos. Fuera las tres nasas repartidas. |
| El pez | Se ha tragado las nasas y las lleva detrás, flotando de su cuerda. Es lo que se ve de lejos. |
| El silencio | No se corre, no se pisan las tablas claras y, cuando el pez escucha, ni un paso. Arriba se ve cuánto ruido llevas. |
| Korongo | Va delante de puntillas y avisa poniéndose a la pata coja, un momento antes de que el pez escuche. |
| Si se asusta | Vuelve al principio del tramo y despiertan dos ranas de piedra. Las nasas ya sacadas no se pierden. |
| El final | Con la última sale el pez entero. Korongo no lo quiere pescar: «¿Y mañana qué hago?». |
| Partidas a medias | Las nasas ya recogidas valen: el pez solo lleva las que falten. |

## 2026-12-23 · Por donde pisa Sungura (Senda de los Surcos)

| Qué | Decisión |
| --- | --- |
| **Elegido por Iam** | «Sí, Sungura»: el quinto y último de los cinco caminos. Fuera las tres mazorcas repartidas. |
| El bancal | Está sembrado y no se ve dónde. En la otra punta hay tres matas de maíz antiguo. |
| La memoria | Sungura lo cruza y los montones se encienden y suenan. Luego se repite igual, del palo de la cinta al maíz. |
| Si se olvida | Se tira de la cinta y Sungura corre otra vez, sin castigo y las veces que haga falta. |
| Si se pisa una semilla | Bajan dos cuervos de óxido. Con cada fallo Sungura va más despacio y la huella dura más. |
| Tres caminos | Cada vez más largos. El tercero lo enseña empezando por el final, que es su manía al contar las cosas. |
| El final | Brota el bancal entero y se queda así para siempre. |
| **Las rutas repetidas** | Terminadas: Cañada, Orilla, Cobrizo, Pasarelas y Surcos piden cada una algo distinto. |
