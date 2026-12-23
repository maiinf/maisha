"""LOS OBJETOS DE LA CAÑADA DEL ECO, pintados con detalle (con el pintor de las cinemáticas).

    python3 herramientas/pintar_canada.py

Genera:
  arte/mundos/raiz/canada/bloque.png     3 × 32×30   una roca caída de la peña (gris, con estratos, musgo y piedras al pie)
  arte/mundos/raiz/canada/tronco.png     2 × 40×18   un tronco seco caído, gris y pardo, con ramas rotas
  arte/mundos/raiz/canada/pedregal.png   8 × 16×16   el decorado del fondo de la garganta: grava, piedrecitas, una
                                                     losa, matojo seco, tomillo en flor, flor de roca, ramitas y una
                                                     mata de hierba verde
  arte/mundos/raiz/canada/cabras.png     6×4 × 30×26 las cabras de Mbuzi: tres pelajes y Tumbo, la negra, por filas
                                         (pastando, andando ×4, mirando)
  arte/mundos/raiz/canada/muro_corral.png 4 × 16×20  el muro de piedra seca del corral; portillo, pesebre, abrevadero y
                                         suelo_corral van cada uno en su archivo
  arte/mundos/raiz/canada/aprisco.png    96×130      la casa de Mbuzi, la cabra montés pastora: una cabaña de piedra
                                                     seca con tejado de lajas, puerta de tablas y un cayado colgado
  arte/mundos/raiz/canada/escala.png     3 × 16×16   la ESCALA DE CUERDA de la cornisa: 0 enrollada arriba (cerrada),
                                                     1 un tramo colgando, 2 el último tramo (con las puntas de cuerda)
  arte/mundos/raiz/canada/murcielago.png 6 × 24×20   el MURCIÉLAGO DE ECO (enemigo): colgado, alas arriba, alas abajo,
                                                     gritando, aturdido en el suelo y golpeado (blanco en el juego)
  y su icono (16×16) en arte/interfaz/objetos.png (el 23.º)
"""
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pintor import Lienzo, RAIZ, rampa  # noqa: E402
from pintar_casa_shamba import vetas, rect  # noqa: E402
from cinematicas import flores  # noqa: E402
from pintar_pasarelas import tira, pixeles, MADERA, CONTORNO, GIZA  # noqa: E402

SALIDA = os.path.join(RAIZ, "arte", "mundos", "raiz", "canada")
LUZ = (-0.6, -0.7, 0.5)
# piedra gris de la cañada (la misma que la peña del suelo)
GRIS = ["#1a1c20", "#292c32", "#3a3e45", "#4d5259", "#62686e", "#7a8086", "#949a9e", "#b1b5b6", "#cfd2cf"]
LAJA = ["#16181c", "#23262c", "#32363d", "#454a52", "#5a6068", "#70767e"]
HENO = ["#3d3214", "#5c4a22", "#7a6431", "#958043", "#b09c5c", "#c9b77d"]
CUERDA = ["#3a2a18", "#5c4428", "#80643c", "#a48656", "#c4a874"]


def aprisco():
    """El aprisco de Mbuzi (96×130, la base en el centro de abajo): una cabaña de piedra seca con tejado de lajas, la
    chimenea con humo, una ventana con un candil, el cayado y los cencerros junto a la puerta y un queso curándose en un
    estante. El corral va aparte, pieza a pieza (muro, portillo, pesebre...), para que las cabras quepan dentro."""
    import pintar_aldea as pa
    W, H = 144, 112
    lz = pa._lienzo(W, H, 18, 161)
    suelo = 108
    LUZ_ = (-0.6, -0.7, 0.5)
    PIEDRA_S = ["#2a2c30", "#3f434a", "#565b63", "#70767e", "#8b9198", "#a8adb2", "#c4c8cb"]
    lz.pintar(lz.desenfocar(lz.elipse(47, suelo, 44, 5), 2), "#0e0c0a", 0.45)
    # la cabaña de piedra seca (a la izquierda)
    frente = pa.rect(lz, 16, 56, 70, suelo)
    pa.piedras(lz, frente, tam=4.4, semilla=165, luz=LUZ_, mortero="#22201c", rampa_p=PIEDRA_S)
    lado = lz.poligono([(70, 56), (80, 50), (80, suelo - 6), (70, suelo)])
    pa.piedras(lz, lado, tam=4.0, semilla=166, luz=LUZ_, mortero="#22201c", rampa_p=PIEDRA_S)
    lz.pintar(lado, "#0e0c0a", 0.35)
    liquen = (lz.ruido(2.0, 3, semilla=167) > 0.7) * np.maximum(frente, lado)
    lz.pintar(lz.desenfocar(liquen, 0.4), rampa(["#5e5a3a", "#7a7648", "#9a9658"], lz.ruido(0.7, 2)), 0.5)
    # la chimenea con humo
    chim = pa.rect(lz, 22, 14, 32, 46)
    ladrillo = ((lz.y % 3.2) < 0.5) * 1.0 + ((lz.x + np.floor(lz.y / 3.2) * 2.5) % 5 < 0.5) * 1.0
    lz.sombrear(chim, PIEDRA_S, 3, LUZ_, textura=1 - np.clip(ladrillo, 0, 1) * 0.6 + lz.ruido(0.6, 2, semilla=168) * 0.3, fuerza_tex=0.5)
    lz.sombrear(pa.rect(lz, 20.5, 12, 33.5, 15), PIEDRA_S[3:], 0.6, LUZ_)
    humo = np.zeros((lz.H, lz.W))
    for k in range(6):
        humo = np.maximum(humo, lz.circulo(27 + k * 2.6 + np.sin(k) * 2, 10 - k * 4, 3 + k * 0.8))
    lz.pintar(np.clip(lz.desenfocar(humo, 1.0) * 1.4, 0, 1), "#d8d4d0", 0.7)
    # el tejado de lajas (pizarra a capas, con musgo)
    tej = lz.poligono([(8, 60), (40, 26), (54, 26), (86, 54), (80, 58), (46, 32), (16, 62)])
    tej = np.maximum(tej, lz.poligono([(8, 60), (40, 26), (54, 26), (82, 56), (74, 60), (14, 62)]))
    lajas = ((lz.y - 26) % 4.5 < 0.7) * 1.0 + (np.abs(np.sin((lz.x + np.floor((lz.y - 26) / 4.5) * 2.7) * 0.7)) < 0.08) * 1.0
    lz.sombrear(tej, LAJA + ["#8a929a"], 5, LUZ_, textura=1 - np.clip(lajas, 0, 1) * 0.7 + lz.ruido(0.8, 2, semilla=169) * 0.3, fuerza_tex=0.5)
    musgo = (lz.ruido(1.8, 3, semilla=170) > 0.64) * tej
    lz.pintar(lz.desenfocar(musgo, 0.5), rampa(["#2a3a1e", "#3e5228", "#566c34", "#748a44"], lz.ruido(0.6, 2)), 0.7)
    lz.sombrear(pa.rect(lz, 38, 25, 56, 28), PIEDRA_S[2:], 0.8, LUZ_)
    # la ventana con el candil
    pa.ventana(lz, 26, 70, 36, 80, encendida=0.7, contras=True, semilla=171, luz=LUZ_)
    # la puerta de tablas, el cayado apoyado y los cencerros colgados
    pu = pa.rect(lz, 46, 76, 60, suelo)
    tablas = (np.abs(np.sin((lz.x - 46) / 3.5 * np.pi)) < 0.1).astype(float)
    lz.sombrear(pu, ["#251812", "#3d2418", "#5a3826", "#7a4e35", "#9a6847"], 3, LUZ_, textura=pa.vetas(lz, 0.5, 13, False) * (1 - tablas * 0.8), fuerza_tex=0.45)
    lz.sombrear(pa.rect(lz, 44, 74, 62, 76.5), MADERA[2:], 0.6, LUZ_)
    lz.sombrear(lz.circulo(57.5, 92, 0.8), ["#3a2a10", "#c89a44", "#fbe6a2"], 0.4, LUZ_)
    cay = lz.trazo([(64, suelo), (66, 76)], 0.9) + lz.trazo(lz.curva((66, 76), (66.5, 71), (63, 72)), 0.9)
    lz.sombrear(np.clip(cay, 0, 1), MADERA[2:], 0.4, LUZ_)
    for (x, y) in ((40, 66), (43, 68)):
        lz.pintar(lz.trazo([(x, 62), (x, y - 2)], 0.3), "#3a2a18")
        cen = lz.poligono([(x - 1.4, y - 2), (x + 1.4, y - 2), (x + 2, y + 1.6), (x - 2, y + 1.6)])
        lz.sombrear(cen, ["#3a2a10", "#9a7430", "#e8c46a", "#fbe6a2"], 0.6, LUZ_)
    # un estante con un queso curándose, bajo el alero de la derecha
    lz.sombrear(pa.rect(lz, 72, 70, 80, 71.5), MADERA[2:], 0.4, LUZ_)
    lz.sombrear(lz.elipse(76, 68.5, 3, 1.8), ["#8a6a2a", "#d8b058", "#f8e090"], 0.6, LUZ_)
    # leña apilada y unas matas de tomillo
    for k in range(5):
        lz.sombrear(lz.elipse(9 + (k % 3) * 3.4, suelo - 2 - (k // 3) * 3, 2, 1.6), CUERDA[1:], 0.5, LUZ_)
    flores(lz, 10, (2, suelo - 4, 30, suelo), [["#5a3a6a", "#9a6aa8", "#d0b0e0"]], semilla=172, tam=0.6)
    pa._hierba_pie(lz, 4, 92, suelo - 2, 173)
    return lz.sprite(contorno=0.4)[:, :96]


PIEDRA_SECA = ["#2a2c30", "#3f434a", "#565b63", "#70767e", "#8b9198", "#a8adb2", "#c4c8cb"]
LUZ_CASA = (-0.6, -0.7, 0.5)


def muro(k):
    """Un trozo de muro de piedra seca del corral (16×20, se ponen seguidos): piedras encajadas sin mortero, las losas de
    canto de arriba, líquen y hierba al pie."""
    import pintar_aldea as pa
    lz = Lienzo(16, 20, s=6, semilla=231 + k)
    cara = pa.rect(lz, 0, 6, 16, 19)
    pa.piedras(lz, cara, tam=3.6, semilla=232 + k, luz=LUZ_CASA, mortero="#1c1b18", rampa_p=PIEDRA_SECA)
    for j in range(5):                                         # las losas de canto que rematan el muro
        x = j * 3.4 - 0.4 + (k % 2) * 0.8
        losa = lz.poligono([(x, 7.5), (x + 0.6, 3.4 + (j * 7 + k * 3) % 3 * 0.7), (x + 3.0, 3.0 + (j * 5 + k) % 3 * 0.8), (x + 3.4, 7.5)])
        lz.sombrear(losa, PIEDRA_SECA[2:], 1.2, LUZ_CASA, textura=lz.ruido(0.6, 2, semilla=236 + j + k), fuerza_tex=0.4)
        lz.pintar(lz.trazo([(x + 3.3, 7.4), (x + 3.2, 4.2)], 0.25), "#1c1b18", 0.8)
    musgo = np.clip((lz.ruido(1.5, 2, semilla=234 + k) - 0.60) * 4, 0, 1) * (lz.y > 3.5) * (lz.y < 12)
    lz.pintar(musgo * np.clip(cara + (lz.y > 4.5) * (lz.y < 8), 0, 1), "#6d7a42", 0.6)
    for j in range(5):
        x = 1 + j * 3.3 + (k * 1.3) % 2
        lz.pintar(lz.trazo([(x, 19.6), (x + 0.5 - j % 2, 17.2 - (j + k) % 2)], 0.45), "#5d793e")
    return lz.sprite(contorno=0.0)


def portillo():
    """El portillo del corral, abierto de par en par contra el muro (22×22): dos postes y la hoja de palos."""
    lz = Lienzo(22, 22, s=8, semilla=241)
    lz.pintar(lz.desenfocar(lz.elipse(11, 20.6, 10, 1.4), 0.6), "#0e0c0a", 0.5)
    for y in (8, 12.5, 17):
        lz.sombrear(lz.trazo([(3, y + 1.4), (19, y)], 1.5), MADERA[1:], 0.8, LUZ, textura=vetas(lz, 0.4, 9, True, 242), fuerza_tex=0.4)
    lz.sombrear(lz.trazo([(4, 18), (18, 8.5)], 1.2), MADERA[1:], 0.7, LUZ)
    for (x, y0) in ((3, 3.5), (18.5, 5.5)):
        lz.sombrear(lz.trazo([(x, 20.4), (x, y0)], 2.4), MADERA[1:], 1.2, LUZ, textura=vetas(lz, 0.4, 9, False, 243), fuerza_tex=0.5)
        lz.pintar(lz.elipse(x, y0, 1.1, 0.6), MADERA[-1])
    for y in (8.6, 17.4):
        lz.pintar(lz.trazo([(2.2, y), (4.4, y)], 0.8), CUERDA[3])                    # las bisagras, de cuerda
    return lz.sprite(contorno=CONTORNO)


def pesebre():
    """El pesebre lleno de heno (34×22): patas en aspa, tablas y briznas que se salen."""
    lz = Lienzo(34, 22, s=8, semilla=244)
    lz.pintar(lz.desenfocar(lz.elipse(17, 20.4, 15, 1.6), 0.6), "#0e0c0a", 0.55)
    for x in (6, 28):
        lz.sombrear(lz.trazo([(x - 3, 20.4), (x + 2.6, 9)], 1.5) + lz.trazo([(x + 3, 20.4), (x - 2.6, 9)], 1.5), MADERA[1:], 0.8, LUZ)
    heno = np.clip(lz.elipse(17, 8.6, 14, 5) + lz.elipse(12, 6.4, 7, 3.6), 0, 1)
    lz.sombrear(heno, HENO, 3, LUZ, textura=vetas(lz, 0.35, 7, True, 245), fuerza_tex=0.6)
    for j in range(16):
        x = 4 + j * 1.75
        lz.pintar(lz.trazo([(x, 8), (x + (j * 5 % 7 - 3) * 0.7, 2.6 + j * 3 % 4)], 0.35), HENO[3 + j % 3])
    caja = lz.poligono([(2, 9), (32, 9), (28.5, 16), (5.5, 16)])
    lz.sombrear(caja, MADERA[1:], 2, LUZ, textura=vetas(lz, 0.45, 11, True, 246), fuerza_tex=0.5)
    lz.pintar(lz.trazo([(3.4, 12.4), (30.6, 12.4)], 0.35) * caja, MADERA[0], 0.8)
    for j in range(7):
        lz.pintar(lz.trazo([(5 + j * 4, 9), (4.4 + j * 4.1, 11.6 + j % 2)], 0.35), HENO[4])
    return lz.sprite(contorno=CONTORNO)


def abrevadero():
    """El abrevadero (26×14): un pilón de una sola piedra, con agua que refleja el cielo."""
    lz = Lienzo(26, 14, s=8, semilla=247)
    lz.pintar(lz.desenfocar(lz.elipse(13, 12.4, 12, 1.4), 0.6), "#0e0c0a", 0.55)
    pilon = lz.poligono([(1, 4), (25, 4), (23.4, 12.6), (2.6, 12.6)])
    lz.sombrear(pilon, PIEDRA_SECA[1:], 2, LUZ, textura=lz.ruido(0.7, 2, semilla=248), fuerza_tex=0.4)
    lz.sombrear(lz.elipse(13, 4.2, 12.2, 2.8), PIEDRA_SECA[3:], 1, LUZ)
    lz.pintar(lz.elipse(13, 4.4, 10.4, 1.9), rampa(["#2c6474", "#4a8a9a", "#7ab4bc"], lz.ruido(1.6, 2, semilla=249)))
    lz.pintar(lz.elipse(9.5, 4.0, 3.4, 0.5), "#d8f4f0")
    return lz.sprite(contorno=CONTORNO)


def suelo_corral():
    """La tierra pisada del corral (96×64), que se deshace en la hierba por los bordes y sale por el portillo."""
    lz = Lienzo(96, 72, s=4, semilla=251)
    borde = lz.ruido(3.0, 3, semilla=252)
    zona = np.clip(pa_rect(lz, 3, 4, 93, 58) + lz.elipse(52, 62, 17, 9), 0, 1)
    zona = np.clip((lz.desenfocar(zona, 2.0) + (borde - 0.5) * 0.8 - 0.42) * 9, 0, 1)
    lz.pintar(zona, rampa(["#54432c", "#6e593a", "#87704a", "#9c855a"], lz.ruido(2.4, 3, semilla=253)))
    lz.pintar(zona * (lz.ruido(0.8, 2, semilla=254) > 0.72), "#4a3a26", 0.6)
    rng = np.random.default_rng(255)
    for _ in range(46):                                        # briznas de heno y huellas de pezuña
        x, y, a = 8 + rng.random() * 80, 8 + rng.random() * 48, rng.random() * 3.1
        lz.pintar(lz.trazo([(x, y), (x + np.cos(a) * 2.6, y + np.sin(a) * 1.4)], 0.5) * zona, HENO[3 + rng.integers(3)], 0.9)
    for _ in range(26):
        x, y = 8 + rng.random() * 80, 8 + rng.random() * 56
        lz.pintar((lz.elipse(x, y, 0.7, 0.9) + lz.elipse(x + 1.5, y, 0.7, 0.9)) * zona, "#3e3020", 0.7)
    return lz.sprite(contorno=0.0)


def pa_rect(lz, x0, y0, x1, y1):
    return lz.poligono([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])


def bloque(k):
    """Una roca caída de la peña: gris como las paredes, con estratos inclinados, una grieta, musgo encima y
    piedrecitas desprendidas al pie."""
    W, H = 32, 30
    lz = Lienzo(W, H, s=6, semilla=191 + k)
    rng = np.random.default_rng(192 + k)
    lz.pintar(lz.desenfocar(lz.elipse(16, 27, 15, 2.6), 0.8), "#0e0c0a", 0.6)
    formas = [
        [(3, 27), (2, 16), (6, 6), (11, 2), (17, 3), (22, 9), (24, 18), (26, 27)],          # una losa alta e inclinada
        [(1, 27), (2, 19), (8, 13), (18, 11), (27, 13), (31, 20), (30, 27)],                 # ancha y aplastada
        [(3, 27), (3, 15), (9, 7), (15, 7), (15, 27)],                                       # partida en dos: la mitad izq.
    ]
    roca = lz.poligono(formas[k])
    if k == 2:
        roca = np.maximum(roca, lz.poligono([(17, 27), (17, 10), (22, 6), (28, 11), (30, 20), (29, 27)]))
    estratos = np.sin((lz.y * 0.9 + lz.x * (0.25 + k * 0.1)) * 1.1) * 0.5 + 0.5
    lz.sombrear(roca, GRIS[1:8], 7, LUZ, textura=estratos * 0.5 + lz.ruido(1.2, 2, semilla=193 + k) * 0.5, fuerza_tex=0.45)
    # la cara de arriba, más clara (le da el sol), y el canto
    arriba = roca * (lz.y < (8, 16, 11)[k] + (lz.x - 16) * 0.08)
    lz.pintar(arriba, GRIS[6], 0.35)
    lz.pintar(roca * (np.abs(estratos - 0.5) < 0.05), GRIS[1], 0.6)
    grieta = lz.trazo([(8 + k * 5, 8 + k * 3), (11 + k * 4, 15 + k), (10 + k * 5, 23)], 0.6)
    lz.pintar(grieta * roca, "#0c0d10", 0.85)
    musgo = np.clip((lz.ruido(1.5, 2, semilla=194 + k) - 0.55) * 4, 0, 1) * arriba
    lz.pintar(musgo, "#4d6436", 0.85)
    for _ in range(4):
        x, y = 4 + rng.random() * 24, 26 + rng.random() * 2
        p = lz.elipse(x, y, 1.4 + rng.random(), 1.0)
        lz.sombrear(p, GRIS[2:8], 1, LUZ)
    return lz.sprite(contorno=CONTORNO)


def tronco(k):
    """Un tronco seco caído: corteza gris y parda agrietada, el corte del tronco con sus anillos y ramas rotas."""
    W, H = 40, 18
    lz = Lienzo(W, H, s=6, semilla=201 + k)
    lz.pintar(lz.desenfocar(lz.elipse(20, 15.5, 18, 2), 0.8), "#0e0c0a", 0.55)
    cuerpo = lz.trazo([(4, 11), (36, 9 + k)], 7.0, 5.5)
    corteza = vetas(lz, 0.4, 11, True, 202 + k)
    lz.sombrear(cuerpo, ["#2a2420", "#433a32", "#5e534a", "#7a6e62", "#968a7c"], 3.5, LUZ, textura=corteza, fuerza_tex=0.55)
    lz.pintar(cuerpo * (corteza > 0.78), "#1e1a16", 0.7)
    # el corte, con los anillos
    corte = lz.elipse(36, 9 + k, 2.4, 3.4)
    lz.sombrear(corte, ["#7a5a3a", "#a07a50", "#c49a6a"], 2, LUZ)
    for r in (1.0, 2.0):
        lz.pintar(np.clip(lz.elipse(36, 9 + k, r * 0.7, r) - lz.elipse(36, 9 + k, r * 0.7 - 0.3, r - 0.4), 0, 1), "#6a4a2a", 0.7)
    # ramas rotas
    for (x, y, dx, dy) in ((12, 8, -3, -6), (24, 7.5, 2, -5), (18, 13, 3, 3)):
        lz.sombrear(lz.trazo([(x, y), (x + dx, y + dy)], 1.6, 0.8), ["#433a32", "#5e534a", "#7a6e62"], 0.8, LUZ)
    return lz.sprite(contorno=CONTORNO)


def pedregal(k):
    """Las piezas del fondo de la garganta (16×16, no estorban): 0 grava, 1 piedrecitas, 2 una losa plana,
    3 matojo seco, 4 tomillo en flor, 5 flor de roca amarilla, 6 ramitas secas, 7 una mata de hierba verde."""
    lz = Lienzo(16, 16, s=8, semilla=211 + k)
    rng = np.random.default_rng(212 + k)
    if k == 0:
        for _ in range(14):
            x, y = 2 + rng.random() * 12, 6 + rng.random() * 8
            lz.sombrear(lz.elipse(x, y, 0.8 + rng.random() * 0.5, 0.6), GRIS[3:8], 0.6, LUZ)
    elif k == 1:
        for (x, y, r) in ((5, 11, 2.0), (9, 12, 1.5), (11, 9.5, 1.2)):
            lz.pintar(lz.desenfocar(lz.elipse(x + 0.6, y + 1.2, r, r * 0.4), 0.4), "#0e0c0a", 0.5)
            lz.sombrear(lz.elipse(x, y, r, r * 0.75), GRIS[2:8], r, LUZ)
    elif k == 2:
        lz.pintar(lz.desenfocar(lz.elipse(8.6, 12, 6, 2), 0.5), "#0e0c0a", 0.5)
        losa = lz.poligono([(2, 11), (5, 8.5), (12, 8), (14, 10.5), (11, 12.5), (4, 12.8)])
        lz.sombrear(losa, GRIS[2:8], 2, LUZ, textura=lz.ruido(0.6, 1, semilla=213), fuerza_tex=0.3)
        lz.pintar(lz.trazo([(6, 9.5), (9, 11.5)], 0.35), GRIS[1], 0.8)
    elif k in (3, 4):
        tallos = np.zeros((lz.H, lz.W))
        for j in range(9):
            a = -0.9 + j * 0.22
            tallos = np.maximum(tallos, lz.trazo([(8, 14), (8 + np.sin(a) * 6, 14 - np.cos(a) * (5 + rng.random() * 3))], 0.45))
        lz.pintar(tallos, "#8a7a4a" if k == 3 else "#5a6a3a")
        if k == 4:
            for j in range(7):
                lz.pintar(lz.circulo(4 + rng.random() * 8, 6 + rng.random() * 4, 0.7), "#b58ad6")
    elif k == 5:
        lz.pintar(lz.trazo([(8, 14), (8, 9)], 0.5), "#4d6436")
        for j in range(5):
            a = j * 2 * np.pi / 5
            lz.pintar(lz.elipse(8 + np.cos(a) * 1.6, 8 + np.sin(a) * 1.6, 1.1, 1.1), "#f1c27a")
        lz.pintar(lz.circulo(8, 8, 0.9), "#b2721a")
    elif k == 6:
        for (x0, y0, x1, y1) in ((3, 12, 12, 10), (6, 13, 9, 9), (9, 11, 13, 13)):
            lz.pintar(lz.trazo([(x0, y0), (x1, y1)], 0.5), "#5e4a36")
    else:
        mata = np.zeros((lz.H, lz.W))
        for j in range(12):
            a = -1.0 + j * 0.18
            mata = np.maximum(mata, lz.trazo([(8, 14), (8 + np.sin(a) * 6.5, 14 - np.cos(a) * (4 + rng.random() * 5))], 0.5, 0.25))
        lz.pintar(mata, "#5d793e")
        lz.pintar(mata * (lz.y < 10), "#90a153", 0.8)
    return lz.sprite(contorno=CONTORNO * 0.7)


PELAJES = [        # [de la sombra a la luz], manchas, cuernos
    (["#8a7a68", "#c4b49c", "#e8dcc6", "#fbf5e6"], None),                  # crema
    (["#8a7a68", "#c4b49c", "#ece2d0", "#fdf8ec"], "#9a5a34"),             # blanca con manchas pardas
    (["#6e3e22", "#a4643a", "#c98a56", "#e6b480"], "#f0dcc0"),             # canela, con la tripa clara
    (["#15151b", "#26262f", "#3a3a46", "#565666"], None),                  # Tumbo, negra con una estrella en la frente
]


def cabra(pose, pelaje):
    """Las cabras de Mbuzi (30×26, mirando a la derecha; una fila por pelaje, la 4.ª es Tumbo).
    0 pastando (cabeza abajo) · 1-4 andando · 5 mirando (cabeza alta)."""
    piel, mancha = PELAJES[pelaje]
    tumbo = pelaje == 3
    lz = Lienzo(30, 26, s=8, semilla=221 + pelaje)
    lz.pintar(lz.desenfocar(lz.elipse(14, 24.4, 10, 1.5), 0.6), "#0e0c0a", 0.5)
    fase = {1: 0.0, 2: 0.25, 3: 0.5, 4: 0.75}.get(pose)
    bote = 0.0 if fase is None else -abs(np.sin(fase * 2 * np.pi)) * 0.8

    def pata(x, desfase, lejos):
        a = 0.0 if fase is None else np.sin((fase + desfase) * 2 * np.pi)
        alza = 0.0 if fase is None else max(0.0, np.cos((fase + desfase) * 2 * np.pi)) * 1.6
        pie = (x + a * 2.6, 24.2 - alza)
        rod = (x + a * 0.9 + 0.5, 19.8 - alza * 0.5)
        tono = piel[0] if lejos else piel[1]
        lz.sombrear(lz.trazo([(x, 15.5 + bote), rod], 2.3, 1.7) + lz.trazo([rod, pie], 1.6, 1.3), [piel[0], tono, piel[2 if not lejos else 1]], 0.8, LUZ)
        lz.pintar(lz.trazo([(pie[0] - 0.1, pie[1] - 0.6), (pie[0] + 0.4, pie[1] + 0.1)], 1.5), "#2a2019")

    pata(9.4, 0.5, True); pata(17.6, 0.0, True)
    # el rabito, tieso
    lz.sombrear(lz.trazo([(6.6, 11.6 + bote), (4.4, 8.6 + bote)], 2.0, 1.0), piel[1:], 0.8, LUZ)
    # el cuerpo: panza redonda, lomo recto y pecho
    b = bote
    cuerpo = np.clip(lz.elipse(12.6, 14 + b, 7.4, 4.7) + lz.elipse(17, 13.4 + b, 4.4, 4.4), 0, 1)
    pelo = vetas(lz, 0.35, 5, True, 222 + pelaje)
    lz.sombrear(cuerpo, piel, 4.2, LUZ, textura=pelo, fuerza_tex=0.28)
    if mancha and pelaje == 1:
        m = np.clip((lz.elipse(10, 12 + b, 3.6, 2.8) + lz.elipse(16.4, 15.4 + b, 2.2, 1.8)) * 1.0, 0, 1) * cuerpo
        lz.pintar(np.clip(m * 1.4 - lz.ruido(0.8, 2, semilla=223) * 0.35, 0, 1), rampa(["#6e3c20", mancha, "#b87448"], pelo), 0.95)
    if pelaje == 2:
        lz.pintar(lz.desenfocar(lz.elipse(13, 18 + b, 6, 1.6), 0.4) * cuerpo, mancha, 0.75)
    for k in range(9):                                         # el pelo largo de la panza
        x = 7 + k * 1.35
        lz.pintar(lz.trazo([(x, 17.6 + b), (x - 0.4, 19.4 + b + k % 2 * 0.5)], 0.6), piel[1 + k % 2])
    pata(8.0, 0.0, False); pata(18.8, 0.5, False)
    # el cuello y la cabeza: abajo pastando, al frente andando, alta mirando
    hx, hy = {0: (24.0, 20.0), 5: (22.2, 5.6)}.get(pose, (24.0, 8.4 + b * 0.5))
    lz.sombrear(lz.trazo([(18.4, 12.6 + b), (hx - 1.4, hy + 0.6)], 5.2, 3.2), piel, 2.4, LUZ, textura=pelo, fuerza_tex=0.25)
    if tumbo:                                                  # un collar rojo con su cencerro (los demás los guarda Mbuzi)
        cx, cy = 18.4 + (hx - 19.8) * 0.55, 12.6 + b + (hy + 0.6 - 12.6 - b) * 0.55
        lz.pintar(lz.trazo([(cx - 1.6, cy - 1.8), (cx + 1.2, cy + 2.0)], 1.1), "#b03a34")
        lz.sombrear(lz.poligono([(cx + 0.4, cy + 1.6), (cx + 2.2, cy + 1.6), (cx + 2.8, cy + 4.0), (cx - 0.2, cy + 4.0)]), ["#7a5420", "#d8a848", "#fbe6a2"], 0.8, LUZ)
    baja = 1.5 if pose == 0 else 0.0
    for lado, tono in ((0.9, "#7a6a50"), (0.0, "#b8a680")):    # los cuernos, curvados hacia atrás
        c = lz.curva((hx - 0.6 + lado, hy - 1.6), (hx - 1.6 + lado, hy - 5.6 + baja), (hx - 5.4 + lado, hy - 5.4 + baja))
        lz.sombrear(lz.trazo(c, 1.4, 0.6), ["#4a3c28", tono, "#dccba4"], 0.6, LUZ)
    cabeza = np.clip(lz.elipse(hx, hy, 2.7, 2.3) + lz.trazo([(hx + 0.6, hy + 0.4), (hx + 3.0, hy + 1.6)], 3.0, 2.2), 0, 1)
    lz.sombrear(cabeza, piel, 2.0, LUZ)
    if mancha and pelaje == 1:
        lz.pintar(lz.elipse(hx - 0.6, hy - 0.4, 1.8, 1.8) * cabeza, mancha, 0.9)
    if tumbo:
        lz.pintar(lz.elipse(hx + 0.9, hy - 1.0, 0.7, 0.9) * cabeza, "#e8e4da")
    lz.sombrear(lz.trazo([(hx - 1.6, hy - 0.4), (hx - 4.2, hy + 1.0)], 1.7, 0.8), [piel[0], piel[1], piel[2]], 0.6, LUZ)      # la oreja caída
    lz.pintar(lz.trazo([(hx + 3.0, hy + 2.2), (hx + 3.8, hy + 1.6)], 0.8), "#c08a7a" if not tumbo else "#4a4650")              # el morro
    lz.pintar(lz.elipse(hx + 0.8, hy - 0.1, 0.85, 0.75), "#f1c84a" if tumbo else "#e0b860")
    lz.pintar(lz.elipse(hx + 0.95, hy - 0.05, 0.6, 0.35), "#0e0c0a")
    lz.pintar(lz.trazo([(hx + 1.6, hy + 2.6), (hx + 1.0, hy + 5.2 - baja)], 1.2, 0.4), piel[2])                                # la barba
    if pose == 0:
        lz.pintar(lz.trazo([(26.6, 23.0), (28.2, 24.2)], 0.5) + lz.trazo([(26.8, 23.2), (28.6, 22.6)], 0.4), "#7a9a48")
    return lz.sprite(contorno=CONTORNO)


def escala(k):
    """La escala de cuerda. 0: enrollada en lo alto de la cornisa, atada a una estaca (cerrada) ·
    1: un tramo colgando (dos cuerdas y un peldaño de madera) · 2: el último tramo, con las puntas sueltas."""
    W, H = 16, 16
    lz = Lienzo(W, H, s=8, semilla=171 + k)
    if k == 0:
        lz.pintar(lz.desenfocar(lz.elipse(8, 14, 7, 1.6), 0.6), "#0e0c0a", 0.6)
        for xx in (2.5, 13.5):                                    # las estacas
            estaca = lz.trazo([(xx, 14), (xx, 5)], 1.4)
            lz.sombrear(estaca, MADERA[1:7], 1, LUZ, textura=vetas(lz, 0.4, 7, False, 172), fuerza_tex=0.4)
        rollo = lz.elipse(8, 10, 6.2, 3.6)
        vueltas = (np.sin((lz.x - 8) * 2.2) * 0.5 + 0.5)
        lz.sombrear(rollo, CUERDA, 3, LUZ, textura=vetas(lz, 0.3, 5, False, 173) * 0.5 + vueltas * 0.5, fuerza_tex=0.5)
        for xx in (4.5, 7, 9.5, 12):                              # los peldaños asomando
            lz.sombrear(lz.trazo([(xx, 7.4), (xx + 0.6, 12.6)], 1.1), MADERA[2:7], 0.6, LUZ)
        lz.pintar(lz.trazo([(2.5, 8), (5, 9)], 0.6), CUERDA[3])     # los nudos a las estacas
        lz.pintar(lz.trazo([(13.5, 8), (11, 9)], 0.6), CUERDA[3])
        return lz.sprite(contorno=CONTORNO * 0.8)
    # la sombra de la escala sobre la peña
    for xx in (3.5, 12.5):
        lz.pintar(lz.trazo([(xx + 1.2, 0), (xx + 1.2, 16)], 1.0), "#0b0c0e", 0.45)
    largo = 16 if k == 1 else 11
    for xx in (3.5, 12.5):                                        # las dos cuerdas, trenzadas
        cuerda = lz.trazo([(xx, 0), (xx + (0.3 if k == 2 else 0), largo)], 1.2)
        trenza = ((lz.y + (lz.x - xx) * 1.3) % 1.8) / 1.8
        lz.sombrear(cuerda, CUERDA, 0.8, LUZ, textura=trenza, fuerza_tex=0.55)
    peldanos = (3.5, 11.5) if k == 1 else (3.5,)
    for yy in peldanos:                                           # los peldaños de madera, atados
        lz.pintar(lz.trazo([(3.8, yy + 1.1), (12.8, yy + 1.1)], 1.0), "#0b0c0e", 0.5)
        p = lz.trazo([(3, yy), (13, yy)], 1.5)
        lz.sombrear(p, MADERA[2:8], 0.8, LUZ, textura=vetas(lz, 0.4, 9, True, 174 + int(yy)), fuerza_tex=0.4)
        for xx in (3.5, 12.5):
            lz.pintar(lz.circulo(xx, yy, 0.9), CUERDA[1], 0.9)
    if k == 2:
        for xx in (3.5, 12.8):                                    # las puntas deshilachadas
            for d in (-0.6, 0, 0.6):
                lz.pintar(lz.trazo([(xx, 10.5), (xx + d * 1.6, 13.5)], 0.35), CUERDA[3])
    return lz.sprite(contorno=CONTORNO * 0.8)


# el murciélago: cuerpo de piedra gris con grietas de Giza, alas de piel oscura violácea
PIEL_ALA = ["#120e16", "#1e1824", "#2c2434", "#3c3246", "#4e4258", "#62566c"]


def murcielago(estado):
    """El MURCIÉLAGO DE ECO, de frente. 0 colgado boca abajo, envuelto en las alas · 1 alas arriba · 2 alas abajo ·
    3 gritando (alas abiertas del todo, boca abierta con luz violeta) · 4 aturdido en el suelo (alas caídas, ojos
    en espiral) · 5 golpeado (igual que 4; se dibuja blanco en el juego)."""
    W, H = 24, 20
    lz = Lienzo(W, H, s=8, semilla=181 + estado)
    suelo = estado in (4, 5)
    cx = 12
    if estado == 0:
        # colgado de un saliente de roca, cabeza abajo, envuelto en las alas como un capullo
        roca = lz.elipse(cx, 1.5, 6, 2.2)
        lz.sombrear(roca, GRIS[1:7], 1.5, LUZ)
        for xx in (cx - 1.2, cx + 1.2):
            lz.pintar(lz.trazo([(xx, 3), (xx, 5)], 0.6), GRIS[2])
        capullo = lz.elipse(cx, 10, 4.2, 6)
        lz.sombrear(capullo, PIEL_ALA, 3, LUZ, textura=((lz.x - cx) % 2.2 < 0.6) * 1.0, fuerza_tex=0.4)
        cabeza = lz.circulo(cx, 15.5, 2.6)
        lz.sombrear(cabeza, GRIS[2:8], 1.5, LUZ, textura=lz.ruido(0.6, 1, semilla=182), fuerza_tex=0.3)
        for xx in (cx - 2, cx + 2):                                 # orejas, hacia abajo
            lz.pintar(lz.poligono([(xx - 1, 16.5), (xx + 1, 16.5), (xx + (0.6 if xx > cx else -0.6), 19)]), GRIS[3])
        for xx in (cx - 1, cx + 1):                                 # ojos cerrados
            lz.pintar(lz.trazo([(xx - 0.5, 14.8), (xx + 0.5, 14.8)], 0.3), GIZA[2])
        return lz.sprite(contorno=CONTORNO)
    cy = 15 if suelo else 11
    if suelo:
        lz.pintar(lz.desenfocar(lz.elipse(cx, 18.5, 9, 1.4), 0.6), "#0e0c0a", 0.6)
    # las alas: dedos largos y la membrana entre ellos (arriba, abajo, abiertas del todo o caídas)
    if estado == 1:
        puntas = [(-11, -7), (-9, -2), (-6, 1)]
    elif estado == 2:
        puntas = [(-10, 6), (-7, 8), (-4, 7)]
    elif estado == 3:
        puntas = [(-12, -7), (-12, -1), (-10, 4)]
    else:
        puntas = [(-10, 3), (-8, 4), (-5, 4)]
    for lado in (-1, 1):
        hombro = (cx + lado * 2.5, cy - 1.5)
        dedos = [(cx + lado * -dx, cy + dy) for (dx, dy) in puntas]
        codo = (cx + lado * (7.5 if estado == 3 else 6.5), cy - (4 if estado in (1, 3) else (-1 if estado == 2 else -2)))
        membrana = lz.poligono([hombro, codo] + dedos + [(cx + lado * 2.5, cy + 2.5)])
        lz.sombrear(membrana, PIEL_ALA, 3, LUZ, textura=lz.ruido(0.7, 2, semilla=183), fuerza_tex=0.3)
        # los dedos (huesos) y el borde ondulado
        for d in dedos:
            lz.pintar(lz.trazo([codo, d], 0.55), PIEL_ALA[5])
        lz.pintar(lz.trazo([hombro, codo], 0.8), GRIS[4])
        lz.pintar(lz.circulo(codo[0], codo[1], 0.8), GRIS[5])
        # rasgones de Giza en la membrana
        lz.pintar(lz.trazo([((codo[0] + dedos[0][0]) / 2, (codo[1] + dedos[0][1]) / 2), dedos[1]], 0.35), GIZA[3], 0.8)
    # el cuerpo de piedra y la cabeza con orejas grandes
    cuerpo = lz.elipse(cx, cy + 1, 3, 4)
    lz.sombrear(cuerpo, GRIS[2:8], 2, LUZ, textura=lz.ruido(0.6, 2, semilla=184), fuerza_tex=0.35)
    grieta = lz.trazo([(cx - 0.5, cy - 1.5), (cx + 0.6, cy + 0.5), (cx - 0.3, cy + 3)], 0.45)
    lz.pintar(grieta, GIZA[3], 0.9)
    lz.brillo(grieta, GIZA[3], 1.2, 0.5)
    hy = cy - 4.5
    for lado in (-1, 1):
        oreja = lz.poligono([(cx + lado * 0.4, hy - 1.5), (cx + lado * 3.2, hy - 7), (cx + lado * 4.6, hy - 0.2), (cx + lado * 2.5, hy + 0.8)])
        lz.sombrear(oreja, GRIS[2:7], 1.5, LUZ)
        lz.pintar(lz.poligono([(cx + lado * 1.6, hy - 1.6), (cx + lado * 3.1, hy - 5.2), (cx + lado * 3.7, hy - 0.8)]), "#6e4258", 0.9)
    cabeza = lz.circulo(cx, hy, 2.9)
    lz.sombrear(cabeza, GRIS[2:8], 1.6, LUZ, textura=lz.ruido(0.6, 1, semilla=185), fuerza_tex=0.3)
    # los ojos violetas (en espiral si está aturdido) y la boca
    for lado in (-1, 1):
        ox, oy = cx + lado * 1.2, hy - 0.3
        if suelo:
            t = np.linspace(0, 3 * np.pi, 16)
            lz.pintar(lz.trazo([(ox + np.cos(a) * a * 0.1, oy + np.sin(a) * a * 0.1) for a in t], 0.3), GIZA[3])
        else:
            lz.pintar(lz.circulo(ox, oy, 0.75), GIZA[3])
            lz.brillo(lz.circulo(ox, oy, 0.5), GIZA[3], 1.0, 0.8)
            lz.pintar(lz.circulo(ox - 0.2, oy - 0.25, 0.25), "#f4e8ff")
    if estado == 3:
        boca = lz.elipse(cx, hy + 1.9, 1.7, 1.5)
        lz.pintar(boca, "#1a0a20")
        lz.brillo(boca, GIZA[3], 2.5, 0.9)
        for lado in (-1, 1):
            lz.pintar(lz.trazo([(cx + lado * 0.7, hy + 1.0), (cx + lado * 0.6, hy + 1.8)], 0.3), "#e8e4dc")
    else:
        for lado in (-1, 1):                                     # colmillitos
            lz.pintar(lz.trazo([(cx + lado * 0.7, hy + 1.6), (cx + lado * 0.6, hy + 2.3)], 0.3), "#e8e4dc")
    # las patitas
    for lado in (-1, 1):
        lz.pintar(lz.trazo([(cx + lado * 1.2, cy + 4.5), (cx + lado * 1.6, cy + 6)], 0.45), GRIS[3])
    return lz.sprite(contorno=CONTORNO)


# el icono del cencerro (ya no se recogen, pero los iconos de objetos.png van por número)
CENCERRO_COL = {"o": "3a1a0c", "c": "9a4e24", "C": "c06a32", "L": "f4b470", "B": "ffe0b0", "h": "5c3e26",
                "H": "a37036", "n": "1e1915"}
ICONO = [
    "................",
    "....hHHHHHh.....",
    "...h......H.....",
    "...H......h.....",
    "....oooooo......",
    "...ocCCLLLo.....",
    "...ocCCLLBo.....",
    "...ocCCLLBo.....",
    "..occCCLLLLo....",
    "..occCCCLLLo....",
    "..occcCCCLLLo...",
    ".occcCCCCLLLo...",
    ".oooooonnooooo..",
    ".......nn.......",
    "................",
    "................",
]


def main():
    os.makedirs(SALIDA, exist_ok=True)
    Image.fromarray(aprisco(), "RGBA").save(os.path.join(SALIDA, "aprisco.png"))
    tira([escala(k) for k in range(3)]).save(os.path.join(SALIDA, "escala.png"))
    tira([bloque(k) for k in range(3)]).save(os.path.join(SALIDA, "bloque.png"))
    tira([tronco(k) for k in range(2)]).save(os.path.join(SALIDA, "tronco.png"))
    tira([pedregal(k) for k in range(8)]).save(os.path.join(SALIDA, "pedregal.png"))
    filas = [tira([cabra(k, p) for k in range(6)]) for p in range(4)]
    hoja = Image.new("RGBA", (filas[0].width, filas[0].height * 4), (0, 0, 0, 0))
    for p, fila in enumerate(filas):
        hoja.alpha_composite(fila, (0, fila.height * p))
    hoja.save(os.path.join(SALIDA, "cabras.png"))
    tira([muro(k) for k in range(4)]).save(os.path.join(SALIDA, "muro_corral.png"))
    for nombre, dibujo in (("portillo", portillo), ("pesebre", pesebre), ("abrevadero", abrevadero), ("suelo_corral", suelo_corral)):
        Image.fromarray(dibujo(), "RGBA").save(os.path.join(SALIDA, nombre + ".png"))
    tira([murcielago(k) for k in range(6)]).save(os.path.join(SALIDA, "murcielago.png"))
    # el icono de la mochila: el 23.º de objetos.png (índice 22)
    ruta = os.path.join(RAIZ, "arte", "interfaz", "objetos.png")
    viejos = Image.open(ruta).convert("RGBA")
    n = max(23, viejos.width // 16)
    iconos = Image.new("RGBA", (16 * n, 16), (0, 0, 0, 0))
    iconos.alpha_composite(viejos.crop((0, 0, min(viejos.width, 16 * 22), 16)), (0, 0))
    if viejos.width > 16 * 23:
        iconos.alpha_composite(viejos.crop((16 * 23, 0, viejos.width, 16)), (16 * 23, 0))
    iconos.alpha_composite(pixeles(ICONO, CENCERRO_COL), (16 * 22, 0))
    iconos.save(ruta)
    print("Objetos de la Cañada del Eco en", SALIDA)


if __name__ == "__main__":
    main()
