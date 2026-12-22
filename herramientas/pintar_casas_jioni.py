"""LAS CASAS DE JIONI, una por vecino, y LAS COSAS DE SUS CALLES (el Valle del Ocaso).

    python3 herramientas/pintar_casas_jioni.py

Genera en arte/mundos/ocaso/jioni/ (cada casa, 2 × 112×104: 0 con las cortinas echadas, su dueño no duerme · 1 con las
cortinas abiertas y luz: ya descansa):
  casa_kesho.png   la panadería: horno de barro (frío, y encendido y con panes cuando Kesho descansa), sacos de harina y el cartel del pan
  casa_mto.png     la casa de los cojines: cojines al sol en la barandilla y apilados junto a la puerta
  casa_ndoto.png   la casa del pequeño: estrellas pintadas con tiza, una cometa enganchada en el tejado y su pelota
  casa_pazia.png   el taller de cortinas: telas colgadas de una vara y rollos de tela
  casa_norte.png   la casa alta de un farolillero (vecindario): dos pisos, balcón y faroles colgados
  casa_sur.png     la casa del alfarero (vecindario): cúpula de barro y tinajas
Y las cosas de la calle (sueltas, de pie): fuente, palmera, tendedero, banco, tinajas, macetas, alfombra, cajas y farol.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pintor import Lienzo, rampa  # noqa: E402
from pintar_mirador import LUZ, BRONCE, AMBAR  # noqa: E402
from pintar_jioni import SALIDA, TEJA, MADERA, CORTINA  # noqa: E402

MURO = ["#6e4636", "#9a6a50", "#c08e6c", "#dab08c", "#eccaa4", "#f8e0c0"]
ADOBE = ["#5e3428", "#8a5240", "#b0705a", "#cc9074"]
BARRO = ["#4a2418", "#7a4028", "#a85e3a", "#cc8252", "#e8a878"]
AZUL = ["#16283e", "#24466a", "#38709a", "#5c9cc0", "#94c8dc"]
ROSA = ["#4e1a34", "#84304e", "#b85070", "#dc8098", "#f4b4bc"]
OCRE = ["#5a3410", "#90581a", "#c08428", "#e4b04a", "#f8d888"]
VERDE = ["#16281e", "#264a30", "#3e7040", "#689a50", "#9cc470"]
LINO = ["#8a7464", "#b8a48c", "#dccab0", "#f0e4cc", "#fffaea"]
NEGRO = "#1c0e16"
AN, AL = 112, 104                      # la casa
MX0, MX1, ALERO, PICO = 16, 96, 54, 13  # el muro, el alero y la cumbre (los mismos números que en edificios_hd2d.gd)


def rect(lz, x0, y0, x1, y1):
    return ((lz.x >= x0) & (lz.x <= x1) & (lz.y >= y0) & (lz.y <= y1)) * 1.0


def raya(lz, puntos, g, color, mascara=1.0, a=1.0):
    lz.pintar(lz.trazo(puntos, g) * mascara, color, a)


def arco(lz, cx, base, ancho, alto):
    """Un hueco con la parte de arriba en medio punto"""
    r = ancho / 2
    return np.clip(rect(lz, cx - r, base - alto + r, cx + r, base) + lz.elipse(cx, base - alto + r, r, r) * (lz.y <= base - alto + r), 0, 1)


def muro(lz, x0, x1, y0, y1, zocalo, semilla):
    """Encalado cálido, con desconchones que dejan ver el adobe, y abajo un zócalo de azulejo del color de la casa"""
    m = rect(lz, x0, y0, x1, y1)
    mancha = lz.ruido(9, 3, semilla=semilla)
    v = 0.62 + (mancha - 0.5) * 0.3 + (lz.ruido(1.2, 2, semilla=semilla + 1) - 0.5) * 0.12 - np.clip((lz.x - x1 + 14) / 14, 0, 1) * 0.2
    v = v - np.clip(1 - (lz.y - y0) / 7, 0, 1) * 0.32                              # la sombra del alero
    lz.pintar(m, rampa(MURO, np.clip(v, 0, 1)))
    roto = m * (lz.ruido(13, 3, semilla=semilla + 2) > 0.73) * (lz.y > y0 + 8)
    fila = np.floor(lz.y / 4)
    lad = ((lz.y % 4) < 0.7) | (((lz.x + (fila % 2) * 4) % 8) < 0.7)
    lz.pintar(roto, rampa(ADOBE, np.clip(0.6 + (mancha - 0.5) * 0.4, 0, 1)))
    lz.pintar(roto * lad, ADOBE[0], 0.8)
    for x in (x0, x1 - 5):                                                          # las esquinas, de sillares
        for k, y in enumerate(range(int(y0) + 1, int(y1) - 8, 6)):
            w = 7 if k % 2 else 5
            xa = x if x == x0 else x1 - w
            lz.sombrear(rect(lz, xa, y, xa + w, y + 5.2), MURO[:5], 1.6, LUZ)
    z0 = y1 - 11
    z = rect(lz, x0, z0, x1, y1 - 2)
    rombo = (np.abs(((lz.x - x0) % 8) - 4) + np.abs(((lz.y - z0) % 9) - 4.5)) < 3.4
    lz.pintar(z, zocalo[2])
    lz.pintar(z * rombo, LINO[2])
    lz.pintar(z * (np.abs(((lz.x - x0) % 8) - 4) + np.abs(((lz.y - z0) % 9) - 4.5) < 1.5), zocalo[1])
    lz.pintar(z * (((lz.x - x0) % 8) < 0.5), zocalo[0], 0.6)
    lz.sombrear(rect(lz, x0 - 1, z0 - 1.6, x1 + 1, z0 + 0.4), MURO[2:], 1.0, LUZ)
    lz.sombrear(rect(lz, x0 - 2, y1 - 2.4, x1 + 2, y1 + 1), ADOBE, 1.2, LUZ)        # el escalón de piedra


def remiendo(lz, x0, y0, x1, y1):
    """Un trozo de encalado liso: de aquí saca el HD-2D la azotea y los costados (edificios_hd2d.gd, «pared_rect»)"""
    lz.pintar(rect(lz, x0, y0, x1, y1), rampa(MURO, np.clip(0.58 + (lz.ruido(1.2, 2, semilla=9) - 0.5) * 0.14, 0, 1)))


def vigas(lz, y, x0=MX0, x1=MX1):
    """Las cabezas de las vigas, que asoman bajo el alero"""
    for x in range(int(x0) + 4, int(x1) - 2, 9):
        lz.pintar(rect(lz, x - 0.5, y + 3, x + 4, y + 6), MURO[0], 0.6)
        lz.sombrear(rect(lz, x, y, x + 3.4, y + 4), MADERA[1:], 1.4, LUZ)


def tejado(lz, semilla):
    """Dos aguas de teja árabe: cada teja con su lomo, su sombra y su tono; hiladas que se solapan y cumbrera"""
    t = lz.poligono([(6, ALERO + 1), (106, ALERO + 1), (84, PICO), (28, PICO)])
    alto_f = 5.0
    f = np.floor((lz.y - PICO) / alto_f)
    fy = ((lz.y - PICO) % alto_f) / alto_f
    # las hiladas se estrechan hacia la cumbre: la columna se cuenta desde el centro
    ancho = 5.0
    u = lz.x - 56 + (f % 2) * ancho / 2
    col = np.floor(u / ancho)
    fx = (u % ancho) / ancho
    tono = (np.sin(f * 12.9898 + col * 78.233 + semilla) * 43758.5453) % 1
    lomo = np.sin(fx * np.pi)
    v = 0.2 + lomo * 0.42 + (tono - 0.5) * 0.3 + (0.5 - fy) * 0.22 + (0.5 - np.abs(fx - 0.35)) * 0.12
    v = v - np.clip((lz.x - 78) / 30, 0, 1) * 0.12
    lz.pintar(t, rampa(TEJA, np.clip(v, 0, 1)))
    curva = fy > 0.72 + lomo * 0.16                                                # el borde redondo de cada teja
    lz.pintar(t * curva, TEJA[0], 0.6)
    lz.pintar(t * (tono > 0.93) * ~curva, "#d8b08a", 0.45)                          # alguna repuesta, más clara
    musgo = t * (lz.ruido(8, 3, semilla=semilla + 5) > 0.83)
    lz.pintar(musgo, "#c8a070", 0.35)                                               # arena posada
    for x in range(26, 86, 6):                                                      # la cumbrera
        lz.sombrear(lz.elipse(x + 3, PICO, 4, 2.8), TEJA[1:], 2.0, LUZ)
    # el alero: una tabla y las bocas de las tejas
    lz.sombrear(rect(lz, 6, ALERO - 0.5, 106, ALERO + 2.5), MADERA[1:], 1.4, LUZ)
    for x in range(7, 105, 5):
        lz.sombrear(lz.elipse(x + 2.5, ALERO - 0.6, 2.4, 2.2), TEJA[2:], 1.4, LUZ)
        lz.pintar(lz.elipse(x + 2.5, ALERO + 0.3, 1.2, 1.0), TEJA[0], 0.8)


def chimenea(lz, x):
    lz.sombrear(rect(lz, x, 3, x + 9, 24), MURO[:5], 3.0, LUZ)
    for y in range(7, 24, 4):
        raya(lz, [(x, y), (x + 9, y)], 0.4, ADOBE[0], 1.0, 0.5)
    lz.sombrear(rect(lz, x - 1, 2, x + 10, 5), ADOBE, 1.2, LUZ)
    lz.pintar(rect(lz, x + 2, 1.2, x + 7, 2.4), NEGRO)


def buhardilla(lz, cx, f, color):
    """La ventanita del tejado, con su propio tejadillo"""
    lz.sombrear(rect(lz, cx - 8, 30, cx + 8, 45), MURO[1:], 2.0, LUZ)
    raya(lz, [(cx - 8, 45), (cx + 8, 45)], 0.8, MADERA[1])
    v = lz.circulo(cx, 37.5, 4.6)
    lz.sombrear(np.clip(lz.circulo(cx, 37.5, 6) - v, 0, 1), MADERA[1:], 1.4, LUZ)
    vidrio(lz, v, f, color)
    raya(lz, [(cx, 33), (cx, 42)], 0.5, MADERA[1], v)
    raya(lz, [(cx - 5, 37.5), (cx + 5, 37.5)], 0.5, MADERA[1], v)
    lz.sombrear(lz.poligono([(cx - 12, 32), (cx, 23), (cx + 12, 32), (cx + 10, 33.5), (cx, 26.5), (cx - 10, 33.5)]), TEJA[1:], 1.6, LUZ)


def vidrio(lz, hueco, f, color):
    """El hueco de una ventana: con la cortina echada (0) o con luz dentro (1)"""
    if f == 0:
        pliegue = np.sin(lz.x * 2.1) * 0.5 + 0.5
        lz.pintar(hueco, rampa(color[:4], np.clip(0.3 + pliegue * 0.45, 0, 1)))
    else:
        lz.pintar(hueco, rampa(AMBAR[1:], np.clip(0.85 - (lz.y % 13) / 26, 0, 1)))
        lz.sumar_luz(lz.desenfocar(hueco, 2.4), AMBAR[2], 0.4)


def ventana(lz, cx, base, f, cortina, post, ancho=13, alto=17, flores=True):
    """Ventana de medio punto con marco, celosía, contraventanas de color y una jardinera"""
    h = arco(lz, cx, base, ancho, alto)
    marco = arco(lz, cx, base + 1.4, ancho + 3.4, alto + 3)
    lz.sombrear(marco, MURO[2:], 1.6, LUZ)
    vidrio(lz, h, f, cortina)
    if f == 1:                                                                      # las cortinas, recogidas a los lados
        for lado in (-1, 1):
            lz.pintar(h * (((lz.x - cx) * lado) > ancho * 0.27 + (lz.y - base + alto) * 0.05), cortina[2])
    raya(lz, [(cx, base - alto), (cx, base)], 0.7, MADERA[1], h)
    raya(lz, [(cx - ancho, base - alto * 0.55), (cx + ancho, base - alto * 0.55)], 0.7, MADERA[1], h)
    for lado in (-1, 1):                                                            # las contraventanas, abiertas
        x = cx + lado * (ancho / 2 + 4.4)
        p = rect(lz, x - 2.6, base - alto + 4, x + 2.6, base)
        lz.sombrear(p, post, 1.6, LUZ)
        for y in np.arange(base - alto + 6, base, 2.4):
            raya(lz, [(x - 2, y), (x + 2, y)], 0.4, post[0], p, 0.8)
    if flores:
        lz.sombrear(rect(lz, cx - ancho / 2 - 1.5, base + 1, cx + ancho / 2 + 1.5, base + 5), BARRO, 1.4, LUZ)
        for k in range(7):
            x = cx - ancho / 2 + k * ancho / 6
            lz.pintar(lz.circulo(x, base + 0.4, 1.7), VERDE[2 + k % 2])
        for k in range(5):
            lz.pintar(lz.circulo(cx - ancho / 2 + 1 + k * ancho / 4.4, base - 0.6 - (k % 2), 1.1), [ROSA[3], OCRE[3], LINO[3]][k % 3])


def puerta(lz, cx, color, ancho=17, alto=28, suelo=AL):
    """Puerta de medio punto con dovelas, tablones, herrajes y clavos"""
    base = suelo - 3
    d = arco(lz, cx, base, ancho + 7, alto + 4)
    h = arco(lz, cx, base, ancho, alto)
    lz.sombrear(d, MURO[1:], 2.2, LUZ)
    for k in range(9):                                                              # las dovelas del arco
        a = np.pi + k * np.pi / 8
        cy = base - alto + ancho / 2
        r0, r1 = ancho / 2, ancho / 2 + 4
        raya(lz, [(cx + np.cos(a) * r0, cy + np.sin(a) * r0), (cx + np.cos(a) * r1, cy + np.sin(a) * r1)], 0.45, MURO[0], d)
    lz.sombrear(h, color, 3.2, LUZ)
    for k in range(1, 5):
        x = cx - ancho / 2 + k * ancho / 5
        raya(lz, [(x, base - alto), (x, base)], 0.4, color[0], h, 0.85)
    for y in (base - alto * 0.62, base - alto * 0.2):
        raya(lz, [(cx - ancho / 2, y), (cx + ancho / 2 - 4, y)], 1.0, BRONCE[1], h)
        for x in np.arange(cx - ancho / 2 + 2, cx + ancho / 2 - 4, 3):
            lz.pintar(lz.circulo(x, y, 0.6), BRONCE[4])
    lz.sombrear(lz.circulo(cx + ancho / 2 - 3, base - alto * 0.4, 1.5), BRONCE[2:], 0.9, LUZ)
    lz.sombrear(rect(lz, cx - ancho / 2 - 5, suelo - 3.4, cx + ancho / 2 + 5, suelo), MURO[1:], 1.4, LUZ)


def farolillo(lz, x, y, f):
    raya(lz, [(x, y - 5), (x, y)], 0.5, BRONCE[1])
    lz.sombrear(lz.poligono([(x - 2.6, y + 1.5), (x, y - 1.6), (x + 2.6, y + 1.5)]), BRONCE[1:], 1.0, LUZ)
    c = lz.poligono([(x - 2.2, y + 1.5), (x + 2.2, y + 1.5), (x + 1.7, y + 7), (x - 1.7, y + 7)])
    lz.sombrear(c, AMBAR if f else ["#3a2a30", "#5a4448", "#7a6464"], 1.2, LUZ)
    raya(lz, [(x, y + 1.5), (x, y + 7)], 0.4, BRONCE[0])
    lz.pintar(rect(lz, x - 2.2, y + 6.6, x + 2.2, y + 7.8), BRONCE[2])
    if f:
        lz.sumar_luz(lz.desenfocar(c, 2.5), AMBAR[3], 0.6)


def toldo(lz, x0, x1, y, col, sale=9):
    """Un toldo de tela a rayas sobre la puerta, con flecos y su sombra en el muro"""
    lz.pintar(rect(lz, x0 + 1, y + sale, x1 - 1, y + sale + 5), MURO[0], 0.45)
    t = lz.poligono([(x0 + 3, y), (x1 - 3, y), (x1, y + sale), (x0, y + sale)])
    lz.sombrear(t, col[1:], 3.0, LUZ)
    lz.pintar(t * (((lz.x - x0) // 4) % 2 == 1), LINO[3], 0.9)
    for x in np.arange(x0 + 2, x1, 4):
        k = int((x - x0) // 4) % 2
        lz.sombrear(lz.elipse(x, y + sale, 2.0, 2.4) * (lz.y > y + sale - 0.5), LINO[1:] if k else col[1:], 1.2, LUZ)


def tinaja(lz, cx, base, r, col=BARRO, banda=None):
    h = r * 2.3
    c = np.clip(lz.elipse(cx, base - h * 0.52, r, h * 0.42) + rect(lz, cx - r * 0.55, base - 2, cx + r * 0.55, base), 0, 1)
    lz.sombrear(c, col, r * 0.9, LUZ)
    lz.sombrear(rect(lz, cx - r * 0.6, base - h, cx + r * 0.6, base - h + 1.8), col[1:], 0.9, LUZ)
    lz.pintar(rect(lz, cx - r * 0.45, base - h - 0.2, cx + r * 0.45, base - h + 0.6), NEGRO, 0.8)
    if banda:
        for y in (0.45, 0.62):
            raya(lz, [(cx - r, base - h * y), (cx + r, base - h * y)], 0.7, banda, c)


def planta(lz, cx, base, r, semilla, flor=None):
    rng = np.random.default_rng(semilla)
    for k in range(16):
        a = np.pi + rng.random() * np.pi
        l = r * (0.6 + rng.random() * 0.7)
        p = lz.curva((cx, base), (cx + np.cos(a) * l * 0.5, base - l * 0.9), (cx + np.cos(a) * l, base + np.sin(a) * l * 0.8))
        raya(lz, p, 1.0, VERDE[1 + k % 4])
        if flor and k % 3 == 0:
            lz.pintar(lz.circulo(*p[-1], 1.2), flor[3])


def maceta(lz, cx, base, r, semilla, flor=None, col=BARRO):
    planta(lz, cx, base - r * 1.6, r * 2.1, semilla, flor)
    lz.sombrear(lz.poligono([(cx - r, base - r * 1.7), (cx + r, base - r * 1.7), (cx + r * 0.7, base), (cx - r * 0.7, base)]), col, r * 0.8, LUZ)
    lz.sombrear(rect(lz, cx - r - 0.6, base - r * 1.9, cx + r + 0.6, base - r * 1.4), col[1:], 0.8, LUZ)


def pan(lz, x, y, rx=2.8, ry=1.9):
    lz.sombrear(lz.elipse(x, y, rx, ry), ["#7a4418", "#b8742c", "#e0a850", "#f4d08c"], 1.6, LUZ)
    for k in (-1, 1):
        raya(lz, [(x + k - 0.5, y - 1), (x + k + 0.3, y + 0.6)], 0.4, "#7a4418", 1.0, 0.7)


def saco(lz, cx, base, w, h):
    s = np.clip(lz.elipse(cx, base - h * 0.42, w, h * 0.44) + rect(lz, cx - w * 0.9, base - h * 0.4, cx + w * 0.9, base), 0, 1)
    lz.sombrear(s, LINO[:4], w * 0.8, LUZ)
    lz.sombrear(lz.poligono([(cx - w * 0.5, base - h), (cx + w * 0.5, base - h), (cx + w * 0.25, base - h * 0.8), (cx - w * 0.25, base - h * 0.8)]), LINO[1:], 1.0, LUZ)
    raya(lz, [(cx - w * 0.3, base - h * 0.8), (cx + w * 0.3, base - h * 0.8)], 0.7, MADERA[2])


def cojin(lz, cx, cy, col, w=5.2, h=3.4):
    c = np.clip(lz.elipse(cx, cy, w, h) + rect(lz, cx - w * 0.8, cy - h * 0.75, cx + w * 0.8, cy + h * 0.75), 0, 1)
    lz.sombrear(c, col, 2.4, LUZ)
    lz.pintar(lz.circulo(cx, cy, 0.8), col[0])
    for sx in (-1, 1):
        for sy in (-1, 1):
            lz.pintar(lz.circulo(cx + sx * w, cy + sy * h * 0.75, 0.9), OCRE[3])


def base_casa(semilla, zocalo, chim):
    lz = Lienzo(AN, AL, s=4, semilla=semilla)
    chimenea(lz, chim)
    muro(lz, MX0, MX1, ALERO, AL - 1, zocalo, semilla)
    vigas(lz, ALERO + 2)
    return lz


def casa_kesho(f):
    """La panadería. Mientras no duerme, el horno está frío y la repisa vacía (no se atreve a acabar la hogaza); cuando
    descansa, el horno arde y hay pan"""
    lz = base_casa(13110, OCRE, chim=74)
    tejado(lz, 13110)
    buhardilla(lz, 44, f, OCRE)
    puerta(lz, 56, ["#2a1a10", "#5a3418", "#8a5626", "#b47c3c"])
    toldo(lz, 41, 71, 62, OCRE)
    ventana(lz, 29, 81, f, OCRE, ["#3a2410", "#6a4a1e", "#a07830", "#d0a850"], ancho=11, flores=False)
    lz.sombrear(rect(lz, 19, 83, 40, 85.5), MADERA[1:], 1.0, LUZ)                    # la repisa de los panes
    for k in range(4 if f else 0):
        pan(lz, 22 + k * 5, 81.6)
    # el horno de barro, contra la pared
    h = np.clip(lz.elipse(86, 88, 15, 15) * (lz.y <= 90) + rect(lz, 71, 89, 101, AL), 0, 1)
    lz.sombrear(h, BARRO, 8.0, LUZ, textura=lz.ruido(2, 3, semilla=5), fuerza_tex=0.2)
    lz.sombrear(np.clip(arco(lz, 86, 96, 16, 13) - arco(lz, 86, 96, 12, 10), 0, 1), ADOBE, 1.2, LUZ)
    boca = arco(lz, 86, 96, 12, 10)
    lz.pintar(boca, NEGRO)
    if f == 1:
        fuego = boca * (lz.y > 89 + np.sin(lz.x * 1.7) * 1.6)
        lz.pintar(fuego, rampa(["#fff0b0", "#fcc860", "#f08a26", "#b8401a"], np.clip((96 - lz.y) / 8, 0, 1)))
        pan(lz, 86, 94, 3.4, 2)
        lz.sumar_luz(lz.desenfocar(boca, 4), "#f08a26", 0.7)
    lz.sombrear(rect(lz, 76, 96, 96, 98), MURO[1:], 1.0, LUZ)
    raya(lz, [(103, 103), (106, 74)], 1.1, MADERA[3])                                # la pala
    lz.sombrear(lz.elipse(106.4, 70, 3, 4.6), MADERA[1:], 1.4, LUZ)
    saco(lz, 9, AL - 1, 6, 15)
    saco(lz, 20, AL - 1, 5, 12)
    # el cartel: un pan de madera colgado del alero
    raya(lz, [(75, 58), (75, 62)], 0.5, BRONCE[1]); raya(lz, [(85, 58), (85, 62)], 0.5, BRONCE[1])
    lz.sombrear(rect(lz, 72, 62, 88, 71), MADERA[1:], 1.6, LUZ)
    pan(lz, 80, 66.6, 5, 2.8)
    farolillo(lz, 44, 76, f)
    return lz.sprite(contorno=0.4)


def casa_mto(f):
    lz = base_casa(13120, ROSA, chim=30)
    tejado(lz, 13123)
    buhardilla(lz, 68, f, ROSA)
    puerta(lz, 38, ["#3a1626", "#6e2a42", "#a04a60", "#cc7a86"])
    toldo(lz, 23, 53, 62, ROSA)
    ventana(lz, 73, 80, f, ROSA, ["#3a1626", "#7a3450", "#b05a74", "#d88c9c"], ancho=15, flores=False)
    # la barandilla con los cojines al sol
    lz.sombrear(rect(lz, 56, 82, 93, 84), MADERA[1:], 1.0, LUZ)
    for x in range(58, 93, 5):
        lz.sombrear(rect(lz, x, 84, x + 1.6, 91), MADERA[1:], 0.7, LUZ)
    for k, col in enumerate((AZUL, OCRE, ROSA)):
        cojin(lz, 62 + k * 12, 84, col, 5.0, 4.0)
    # el banco con la pila
    lz.sombrear(rect(lz, 60, 97, 92, 99), MADERA[1:], 1.0, LUZ)
    for x in (62, 88):
        lz.sombrear(rect(lz, x, 99, x + 2, AL), MADERA, 0.7, LUZ)
    for k, col in enumerate((CORTINA, ROSA, VERDE, OCRE)):
        cojin(lz, 101 + (k % 2), 100 - k * 6, col, 7.0 - k * 0.6, 3.6)
    cojin(lz, 68, 94, LINO, 5.6, 3.2)
    cojin(lz, 83, 94, AZUL, 5.6, 3.2)
    farolillo(lz, 58, 66, f)
    maceta(lz, 9, AL - 1, 4.6, 7, ROSA)
    return lz.sprite(contorno=0.4)


def estrella(lz, cx, cy, r, color, a=0.9):
    p = [(cx + np.cos(-np.pi / 2 + k * np.pi / 5) * (r if k % 2 == 0 else r * 0.42), cy + np.sin(-np.pi / 2 + k * np.pi / 5) * (r if k % 2 == 0 else r * 0.42)) for k in range(10)]
    lz.pintar(lz.poligono(p), color, a)


def casa_ndoto(f):
    lz = base_casa(13130, AZUL, chim=72)
    tejado(lz, 13131)
    buhardilla(lz, 50, f, AZUL)
    # la cometa, enganchada
    raya(lz, lz.curva((80, 40), (92, 46), (88, 58), (98, 66)), 0.5, LINO[2])
    for k, (x, y) in enumerate(((89, 47), (91, 54), (95, 62))):
        lz.pintar(lz.poligono([(x - 2.4, y - 1.4), (x + 2.4, y + 1.4), (x + 2.4, y - 1.4), (x - 2.4, y + 1.4)]), [ROSA, OCRE, AZUL][k][3])
    cometa = lz.poligono([(80, 22), (88, 31), (80, 43), (72, 31)])
    lz.sombrear(cometa, ROSA[1:], 2.5, LUZ)
    lz.pintar(cometa * (lz.x > 80) * (lz.y < 31), OCRE[3]); lz.pintar(cometa * (lz.x < 80) * (lz.y > 31), AZUL[3])
    raya(lz, [(80, 22), (80, 43)], 0.5, MADERA[1]); raya(lz, [(72, 31), (88, 31)], 0.5, MADERA[1])
    puerta(lz, 74, AZUL[:4], ancho=15, alto=24)
    ventana(lz, 34, 81, f, AZUL, AZUL[:4], ancho=14)
    # lo que ha pintado con tiza en la pared: la noche que nunca ha visto
    lz.pintar(np.clip(lz.circulo(56, 70, 5) - lz.circulo(58.2, 68.6, 4.4), 0, 1), LINO[4])
    for x, y, r in ((51, 80, 2.4), (59, 82, 1.8), (62, 75, 1.5), (89, 70, 2.4), (90, 80, 1.7), (54, 62.5, 1.4)):
        estrella(lz, x, y, r, LINO[4])
    # los banderines del alero
    cuerda = lz.curva((16, 60), (56, 68), (96, 60), n=30)
    raya(lz, cuerda, 0.45, MADERA[1])
    for k in range(1, 29, 3):
        x, y = cuerda[k]
        lz.sombrear(lz.poligono([(x - 2.3, y), (x + 2.3, y), (x, y + 4.6)]), [ROSA, OCRE, AZUL, VERDE][(k // 3) % 4][1:], 1.2, LUZ)
    # la pelota, el caballito de palo y un cubo
    b = lz.circulo(98, 98, 5)
    lz.sombrear(b, ROSA, 4.0, LUZ); lz.pintar(b * (np.abs(lz.x - 98 + (lz.y - 98) * 0.4) < 1.6), LINO[3])
    raya(lz, [(8, 102), (14, 82)], 1.2, MADERA[3])
    lz.sombrear(np.clip(lz.elipse(15, 79, 3.4, 4.4) + lz.elipse(11.6, 81, 3.4, 2), 0, 1), OCRE, 2.0, LUZ)
    raya(lz, [(17.5, 75), (18.5, 83)], 1.4, ROSA[2]); lz.pintar(lz.circulo(14, 78, 0.7), NEGRO)
    lz.sombrear(lz.poligono([(22, 95), (31, 95), (29.6, AL - 1), (23.4, AL - 1)]), AZUL, 2.0, LUZ)
    raya(lz, lz.curva((22, 95), (26.5, 87), (31, 95)), 0.5, BRONCE[3])
    farolillo(lz, 62, 64, f)
    return lz.sprite(contorno=0.4)


def casa_pazia(f):
    lz = base_casa(13140, CORTINA, chim=28)
    tejado(lz, 13142)
    buhardilla(lz, 62, f, CORTINA)
    puerta(lz, 32, CORTINA[:4])
    ventana(lz, 86, 80, f, CORTINA, CORTINA[:4], ancho=9, flores=False)
    # la vara con las telas, que casi tapan la pared
    raya(lz, [(47, 64), (76, 64)], 1.4, MADERA[2])
    for x in (47, 76):
        lz.sombrear(lz.circulo(x, 64, 1.8), BRONCE[1:], 1.0, LUZ)
    for k, (col, baja) in enumerate(((ROSA, 96), (AZUL, 92), (CORTINA, 99))):
        x0 = 48 + k * 9.2
        onda = np.sin(lz.x * 1.9 + k) * 1.0
        t = ((lz.x >= x0) & (lz.x <= x0 + 9.6) & (lz.y >= 64.5) & (lz.y <= baja + onda)) * 1.0
        pl = np.sin((lz.x - x0) * 1.9 + np.sin(lz.y * 0.12) * 0.8) * 0.5 + 0.5
        lz.pintar(t, rampa(col, np.clip(0.28 + pl * 0.55, 0, 1)))
        lz.pintar(t * (lz.y > baja - 3 + onda), OCRE[3])
        lz.pintar(t * (np.abs(lz.y - baja + 6) < 0.6), LINO[3])
        for x in (x0 + 1.5, x0 + 5, x0 + 8):
            lz.pintar(np.clip(lz.circulo(x, 64, 1.5) - lz.circulo(x, 64, 0.8), 0, 1), BRONCE[4])
    # los rollos de tela en su cesto
    for k, (x, col) in enumerate(((94, VERDE), (98.5, ROSA), (103, OCRE), (99, CORTINA))):
        y = 78 + (k % 2) * 4
        lz.sombrear(rect(lz, x - 2, y, x + 2, 98), col[1:], 1.8, LUZ)
        lz.sombrear(lz.elipse(x, y, 2.1, 1.3), col[2:], 0.8, LUZ); lz.pintar(lz.circulo(x, y, 0.5), col[0])
    ces = lz.poligono([(89, 91), (108, 91), (106, AL - 1), (91, AL - 1)])
    lz.sombrear(ces, OCRE[:4], 4.0, LUZ)
    lz.pintar(ces * ((((lz.x // 2) + (lz.y // 2)) % 2) < 1), OCRE[0], 0.35)
    maceta(lz, 9, AL - 1, 4.8, 21, CORTINA)
    maceta(lz, 18, AL - 1, 3.6, 22, LINO)
    farolillo(lz, 44, 70, f)
    return lz.sprite(contorno=0.4)


def casa_norte(f):
    """La casa alta: dos pisos con balcón, azotea con pretil y faroles de todos los colores (la de un farolillero)"""
    W, H = 88, 128
    lz = Lienzo(W, H, s=4, semilla=13150)
    muro(lz, 10, 78, 14, H - 1, VERDE, 13150)
    remiendo(lz, 13, 76, 41, 91)
    lz.sombrear(rect(lz, 7, 14, 81, 20), MURO[2:], 2.0, LUZ)                         # la cornisa
    for x in range(8, 80, 9):                                                       # las almenas redondas
        lz.sombrear(np.clip(rect(lz, x, 9, x + 6, 15) + lz.elipse(x + 3, 9, 3, 3), 0, 1), MURO[2:], 1.8, LUZ)
    vigas(lz, 23, 10, 78)
    for cx in (28, 60):
        ventana(lz, cx, 56, f, VERDE, VERDE[:4], ancho=12, alto=19, flores=False)
    # el balcón corrido
    lz.pintar(rect(lz, 12, 69, 76, 75), MURO[0], 0.5)
    lz.sombrear(rect(lz, 9, 66, 79, 70), MADERA[1:], 1.6, LUZ)
    for x in range(10, 79, 4):
        lz.sombrear(rect(lz, x, 58, x + 1.6, 66), MADERA[1:], 0.8, LUZ)
    lz.sombrear(rect(lz, 9, 56.5, 79, 58.5), MADERA[2:], 1.0, LUZ)
    for x, col in ((22, ROSA), (44, OCRE), (66, AZUL)):                             # una alfombra y macetas en la barandilla
        if x == 44:
            t = rect(lz, 38, 57, 51, 71)
            lz.sombrear(t, ROSA[1:], 3.0, LUZ); lz.pintar(t * (np.abs(lz.y - 64) + np.abs(lz.x - 44.5) < 4.5), OCRE[3])
            lz.pintar(t * ((np.abs(lz.y - 58.6) < 0.7) | (np.abs(lz.y - 69) < 0.7)), LINO[3])
        else:
            planta(lz, x, 57, 6, x, col)
    puerta(lz, 30, VERDE[:4], ancho=18, alto=31, suelo=H)
    ventana(lz, 61, 106, f, OCRE, VERDE[:4], ancho=12, alto=16)
    for k, x in enumerate((46, 53, 72)):
        farolillo(lz, x, 80 + (k % 2) * 4, f)
    tinaja(lz, 80, H - 1, 6, BARRO, LINO[3])
    maceta(lz, 9, H - 1, 4.6, 40, ROSA, AZUL)
    return lz.sprite(contorno=0.4)


def casa_sur(f):
    """La casa del alfarero: baja, con una cúpula de barro encalada y tinajas por todas partes"""
    W, H = 104, 92
    lz = Lienzo(W, H, s=4, semilla=13160)
    cup = lz.elipse(52, 40, 26, 30) * (lz.y <= 41)
    lz.sombrear(cup, AZUL, 16.0, LUZ, textura=lz.ruido(2, 2, semilla=61), fuerza_tex=0.1)
    fila = np.floor((lz.y - 10) / 4)
    lz.pintar(cup * ((((lz.y - 10) % 4) < 0.5) | (((lz.x + (fila % 2) * 2.5) % 5) < 0.45)), AZUL[0], 0.45)
    lz.pintar(cup * (np.abs(lz.y - 36) < 2.4) * ((lz.x % 5) < 2.5), LINO[3], 0.85)
    lz.sombrear(lz.elipse(52, 9, 2, 3), BRONCE[1:], 1.4, LUZ); raya(lz, [(52, 2), (52, 9)], 0.8, BRONCE[3])
    muro(lz, 12, 92, 40, H - 1, AZUL, 13160)
    remiendo(lz, 42, 50, 62, 61)
    lz.sombrear(rect(lz, 9, 38, 95, 43), MURO[2:], 1.8, LUZ)
    vigas(lz, 45, 12, 92)
    puerta(lz, 52, AZUL[:4], ancho=16, alto=26, suelo=H)
    ventana(lz, 27, 71, f, AZUL, AZUL[:4], ancho=10, alto=14, flores=False)
    ventana(lz, 78, 71, f, AZUL, AZUL[:4], ancho=10, alto=14, flores=False)
    lz.sombrear(rect(lz, 67, 73, 90, 75), MADERA[1:], 1.0, LUZ)
    for k, col in enumerate((BARRO, AZUL, OCRE, ROSA)):                              # la repisa de los cuencos
        lz.sombrear(lz.elipse(70 + k * 5.6, 71.4, 2.4, 2) * (lz.y > 70.6), col[1:], 1.4, LUZ)
    for x, r, col, b in ((8, 6.4, BARRO, LINO[3]), (19, 4.6, AZUL, LINO[3]), (28, 3.4, BARRO, None), (95, 7, BARRO, AZUL[3]), (84, 4.4, OCRE, ROSA[2])):
        tinaja(lz, x, H - 1, r, col, b)
    farolillo(lz, 65, 58, f); farolillo(lz, 39, 58, f)
    return lz.sprite(contorno=0.4)


# ---------------------------------------------------------------- las cosas de la calle (de pie, sueltas)
def fuente(f=0):
    """La fuente del Barrio de las Cortinas: pilón de azulejo, taza de latón y el agua, quieta como la tarde"""
    W, H = 60, 50
    lz = Lienzo(W, H, s=4, semilla=13200)
    lz.sombrear(np.clip(lz.elipse(30, 40, 28, 9) + rect(lz, 2, 32, 58, 40), 0, 1), MURO[:5], 5.0, LUZ)
    fr = np.clip(lz.elipse(30, 38.6, 27, 8.4) + rect(lz, 3, 33, 57, 38.6), 0, 1) * (lz.y > 34)
    rombo = (np.abs((lz.x % 7) - 3.5) + np.abs(((lz.y - np.sqrt(np.clip(1 - ((lz.x - 30) / 28) ** 2, 0, 1)) * 8) % 8) - 4)) < 2.8
    lz.pintar(fr, AZUL[2]); lz.pintar(fr * rombo, LINO[3])
    lz.sombrear(lz.elipse(30, 31.5, 28.5, 8.6), MURO[2:], 1.6, LUZ)
    agua = lz.elipse(30, 31, 25, 6.6)
    lz.pintar(agua, rampa(AZUL, np.clip(0.35 + (lz.y - 25) / 22 + (lz.ruido(5, 2, semilla=3) - 0.5) * 0.3, 0, 1)))
    lz.pintar(agua * (np.abs(np.sin(lz.y * 1.3 + lz.x * 0.12)) > 0.95), LINO[4], 0.7)
    lz.pintar(lz.elipse(44, 32, 6, 1.6), "#f8b48a", 0.7)
    lz.sombrear(lz.poligono([(27, 31), (33, 31), (32, 16), (28, 16)]), MURO[1:], 2.0, LUZ)
    lz.sombrear(lz.elipse(30, 16, 12, 4.4), BRONCE[1:], 2.4, LUZ)
    lz.pintar(lz.elipse(30, 14.8, 10, 2.6), AZUL[3]); lz.pintar(lz.elipse(27, 14.4, 4, 0.9), LINO[4], 0.8)
    lz.sombrear(lz.poligono([(28.4, 14), (31.6, 14), (31, 5), (29, 5)]), BRONCE[1:], 1.4, LUZ)
    lz.sombrear(lz.circulo(30, 4.6, 3), BRONCE[2:], 1.8, LUZ)
    for lado in (-1, 1):
        for q in lz.curva((30 + lado * 10, 16), (30 + lado * 15, 18), (30 + lado * 15.5, 30), n=12)[::2]:
            lz.pintar(lz.elipse(q[0], q[1], 0.7, 1.3), AZUL[4])
    return lz.sprite(contorno=0.4)


def palmera(f=0):
    W, H = 64, 84
    lz = Lienzo(W, H, s=4, semilla=13210)
    eje = lz.curva((30, 78), (27, 50), (34, 24), n=16)
    for k in range(15):
        (x0, y0), (x1, y1) = eje[k], eje[k + 1]
        g = 4.4 - k * 0.12
        lz.sombrear(lz.poligono([(x0 - g + 0.8, y0), (x0 + g - 0.8, y0), (x1 + g, y1), (x1 - g, y1)]), ["#4a2a1c", "#7a4c30", "#a87650", "#cca078"], 2.4, LUZ)
        raya(lz, [(x1 - g, y1), (x1 + g, y1)], 0.5, "#4a2a1c")
    lz.sombrear(lz.poligono([(17, 71), (43, 71), (40, 83), (20, 83)]), AZUL, 5.0, LUZ)
    lz.pintar(rect(lz, 17, 75, 43, 78) * ((lz.x % 6) < 3), LINO[3])
    lz.sombrear(rect(lz, 15.5, 69.5, 44.5, 72.5), AZUL[1:], 1.2, LUZ)
    cx, cy = eje[-1]
    for k, a in enumerate((200, 340, 225, 318, 180, 0, 250, 292, 160, 22)):         # las hojas, de atrás adelante
        a = np.radians(a)
        l = 27
        fin = (cx + np.cos(a) * l, cy + np.sin(a) * l * 0.62 + 11)
        medio = (cx + np.cos(a) * l * 0.55, cy + np.sin(a) * l * 0.85 - 6)
        c = lz.curva((cx, cy), medio, fin, n=22)
        col = VERDE[1 + (k > 3) + (k > 7)]
        for i in range(2, 21, 2):                                                   # (los foliolos, sueltos)
            t = i / 21
            d = c[i] - c[i - 1]
            n = np.array([-d[1], d[0]]) / (np.hypot(*d) + 1e-6)
            for lado in (-1, 1):
                q = c[i] + n * lado * 5.0 * np.sin(np.pi * (0.2 + t * 0.7)) + d * 2.6 + (0, 2.4)
                raya(lz, [c[i], q], 1.1, col if lado < 0 else VERDE[max(0, 1 + (k > 3) + (k > 7) - 1)])
        raya(lz, c, 0.8, VERDE[4 if k > 3 else 3])
    for x, y in ((-3, 3), (3, 3.4), (0, 5.6), (-5, 6), (4.6, 6.6)):
        lz.sombrear(lz.circulo(cx + x, cy + y, 2.1), OCRE, 1.4, LUZ)
    return lz.sprite(contorno=0.4)


def tendedero(f=0):
    W, H = 72, 44
    lz = Lienzo(W, H, s=4, semilla=13220)
    for x in (4, 68):
        lz.sombrear(rect(lz, x - 1.4, 5, x + 1.4, 43), MADERA[1:], 1.0, LUZ)
        lz.sombrear(rect(lz, x - 4, 7, x + 4, 9), MADERA[1:], 0.9, LUZ)
    c = lz.curva((4, 8), (36, 14), (68, 8), n=64)
    raya(lz, c, 0.5, LINO[1])
    for x0, w, h, col, raya_ in ((9, 15, 23, LINO, ROSA[2]), (26, 11, 15, OCRE, None), (39, 14, 25, AZUL, LINO[3]), (55, 9, 13, ROSA, None)):
        y0 = 8 + 6 * (1 - ((x0 + w / 2 - 36) / 32) ** 2) * 0.5
        onda = np.sin(lz.x * 0.9) * 0.9
        t = ((lz.x >= x0) & (lz.x <= x0 + w) & (lz.y >= y0) & (lz.y <= y0 + h + onda)) * 1.0
        v = 0.6 + np.sin(lz.x * 0.9 + lz.y * 0.06) * 0.22 - (lz.y - y0) / h * 0.12
        lz.pintar(t, rampa(col[1:], np.clip(v, 0, 1)))
        if raya_:
            for y in (y0 + h * 0.72, y0 + h * 0.82):
                lz.pintar(t * (np.abs(lz.y - y) < 0.7), raya_)
        for x in (x0 + 1.5, x0 + w - 1.5):
            lz.pintar(rect(lz, x - 0.7, y0 - 1.6, x + 0.7, y0 + 1.6), MADERA[4])
    return lz.sprite(contorno=0.4)


def banco(f=0):
    W, H = 38, 24
    lz = Lienzo(W, H, s=4, semilla=13230)
    lz.sombrear(rect(lz, 2, 2, 36, 12), MURO[1:], 2.0, LUZ)
    for x in range(4, 33, 6):
        lz.pintar(rect(lz, x, 4, x + 5, 10), AZUL[2]); lz.pintar((np.abs(lz.x - x - 2.5) + np.abs(lz.y - 7) < 2.4) * 1.0, OCRE[3])
    lz.sombrear(rect(lz, 0.5, 11.5, 37.5, 16), MURO[2:], 1.6, LUZ)
    lz.sombrear(rect(lz, 3, 16, 35, 23.5), MURO[:5], 2.0, LUZ)
    cojin(lz, 9, 11.5, ROSA, 5, 3)
    return lz.sprite(contorno=0.4)


def tinajas(f=0):
    lz = Lienzo(44, 32, s=4, semilla=13240)
    tinaja(lz, 14, 28, 9.4, BARRO, LINO[3]); tinaja(lz, 33, 29, 7.4, AZUL, LINO[3]); tinaja(lz, 23, 31, 5, OCRE, ROSA[2])
    return lz.sprite(contorno=0.4)


def macetas(f=0):
    lz = Lienzo(44, 38, s=4, semilla=13250)
    maceta(lz, 13, 33, 6.4, 3, ROSA); maceta(lz, 32, 34, 5.6, 4, OCRE, AZUL); maceta(lz, 22, 37, 4.2, 5, CORTINA, OCRE)
    return lz.sprite(contorno=0.4)


def cajas(f=0):
    """Cajas del mercado: dátiles, granadas y limones"""
    lz = Lienzo(46, 34, s=4, semilla=13260)
    rng = np.random.default_rng(4)
    for x0, y0, w, h, col in ((13, 8, 21, 14, OCRE), (1, 17, 21, 16, ROSA), (23, 17, 21, 16, VERDE)):
        for _ in range(16):
            lz.sombrear(lz.circulo(x0 + 3 + rng.random() * (w - 6), y0 + 2.6 + rng.random() * 2.6, 2.3), col[1:], 1.6, LUZ)
        c = rect(lz, x0, y0 + 5, x0 + w, y0 + h)
        lz.sombrear(c, MADERA[1:], 2.0, LUZ)
        for y in np.arange(y0 + 5, y0 + h, 3.7):
            raya(lz, [(x0, y), (x0 + w, y)], 0.6, MADERA[0], c)
        for x in (x0 + 1.4, x0 + w - 1.4):
            lz.sombrear(rect(lz, x - 1.4, y0 + 4.4, x + 1.4, y0 + h), MADERA[2:], 0.9, LUZ)
    return lz.sprite(contorno=0.4)


def farol(f):
    """Un farol de calle: apagado mientras no llega la noche · encendido en la Primera Noche"""
    W, H = 24, 60
    lz = Lienzo(W, H, s=4, semilla=13270)
    lz.sombrear(rect(lz, 6, 54, 18, 60), MURO[1:], 1.8, LUZ)
    lz.sombrear(rect(lz, 10.6, 18, 13.4, 55), BRONCE[:4], 1.2, LUZ)
    for y in (24, 48):
        lz.sombrear(lz.elipse(12, y, 2.8, 1.5), BRONCE[1:], 1.0, LUZ)
    for lado in (-1, 1):
        raya(lz, lz.curva((12, 27), (12 + lado * 7, 27), (12 + lado * 6, 21)), 0.8, BRONCE[2])
    c = lz.poligono([(6, 8), (18, 8), (16, 20), (8, 20)])
    lz.sombrear(c, AMBAR[1:] if f else ["#4a3440", "#6e5460", "#9a7c84", "#c4a4a4"], 3.0, LUZ)
    for x in (6.4, 12, 17.6):
        raya(lz, [(x, 8), (12 + (x - 12) * 0.68, 20)], 0.7, BRONCE[0])
    lz.sombrear(lz.poligono([(4, 9), (20, 9), (12, 1)]), BRONCE[1:], 2.0, LUZ)
    lz.sombrear(rect(lz, 7, 19.4, 17, 21.4), BRONCE[1:], 1.0, LUZ)
    if f:
        lz.sumar_luz(lz.desenfocar(c, 3), AMBAR[3], 0.8)
    return lz.sprite(contorno=0.4)


COSAS = {"fuente": (fuente, 1), "palmera": (palmera, 1), "tendedero": (tendedero, 1), "banco": (banco, 1), "tinajas": (tinajas, 1),
         "macetas": (macetas, 1), "cajas": (cajas, 1), "farol": (farol, 2)}
CASAS = {"casa_kesho": casa_kesho, "casa_mto": casa_mto, "casa_ndoto": casa_ndoto, "casa_pazia": casa_pazia,
         "casa_norte": casa_norte, "casa_sur": casa_sur}

if __name__ == "__main__":
    from PIL import Image
    os.makedirs(SALIDA, exist_ok=True)
    todo = {**{n: (fn, 2) for n, fn in CASAS.items()}, **COSAS}
    for n in sys.argv[1:] or todo:
        fn, cuantos = todo[n]
        Image.fromarray(np.concatenate([fn(f) for f in range(cuantos)], axis=1), "RGBA").save(os.path.join(SALIDA, n + ".png"))
    print("Las casas y las calles de Jioni, pintadas en", SALIDA)
