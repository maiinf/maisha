"""LOS OBJETOS DE LAS PASARELAS, pintados con detalle (con el pintor de las cinemáticas).

    python3 herramientas/pintar_pasarelas.py

Genera:
  arte/mundos/raiz/pasarelas/palafito.png    64×60       la cabaña de Korongo sobre pilotes: tejado de juncos, paredes de
                                                         tablas, una red colgada, un farolillo y la escalerilla al agua
  arte/mundos/raiz/pasarelas/rana.png        6 × 22×20   la RANA DE PIEDRA (enemigo): sentada, agazapada, saltando,
                                                         aterrizando, atontada y golpeada (blanca)
  arte/mundos/raiz/objetos/nasa.png          2 × 12×12   una nasa de Korongo (cesta de mimbre para pescar)
  y su icono (16×16) en arte/interfaz/objetos.png (el 20.º)
  arte/mundos/raiz/pasarelas/pez_sombra.png  4 × 72×30  el pez gordo visto desde arriba, bajo el agua (nada)
  arte/mundos/raiz/pasarelas/pez_salta.png   64×46      el pez gordo de lado, en el aire y con la boca abierta
  arte/mundos/raiz/pasarelas/tabla_suelta.png 2 × 16×16  las tablas que crujen (de pie y tumbada)
"""
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pintor import Lienzo, RAIZ  # noqa: E402
from pintar_casa_shamba import vetas, rect  # noqa: E402

SALIDA = os.path.join(RAIZ, "arte", "mundos", "raiz", "pasarelas")
LUZ = (-0.6, -0.7, 0.5)
MADERA = ["#251812", "#3a261d", "#492e23", "#5b392b", "#6d4534", "#7f513d", "#905c45", "#a8735a"]
JUNCO = ["#3d3214", "#5c4a22", "#7a6431", "#958043", "#b09c5c", "#c9b77d", "#e2cea0"]
PIEDRA = ["#1f211c", "#2e302a", "#41443a", "#525649", "#666b5b", "#7a806d", "#8d9381", "#a0a596"]
GIZA = ["#2a0d3a", "#3a1650", "#6b2a8f", "#a855d6", "#d6a8f0"]
MUSGO = ["#1d2e18", "#2b4220", "#3f582f", "#526d38", "#6a8246"]
# la rana: piedra verdosa con musgo (que se distinga del suelo gris de las zonas de Giza)
RANA_P = ["#141c12", "#223020", "#34462c", "#4a5e3a", "#62784a", "#7e925c", "#9cac74", "#bcc896"]
CONTORNO = 0.42


def tira(imgs):
    w = sum(i.shape[1] for i in imgs)
    h = max(i.shape[0] for i in imgs)
    out = np.zeros((h, w, 4), np.uint8)
    x = 0
    for i in imgs:
        out[h - i.shape[0]:, x:x + i.shape[1]] = i
        x += i.shape[1]
    return Image.fromarray(out, "RGBA")


def palafito():
    """La cabaña de Korongo, la garza pescadora (120×108, la base en el centro de abajo): sobre pilotes que se meten en
    el agua, con plataforma de tablas y barandilla; paredes de tablas verticales con una ventana encendida; tejado de
    juncos a dos aguas, con el borde deshilachado y un nido en la cumbrera; la red de pesca y dos nasas secándose;
    peces colgados ahumándose; una caña apoyada; un farolillo; y una escalerilla que baja al agua."""
    import pintar_aldea as pa
    W, H = 120, 100
    lz = pa._lienzo(W, H, 8, 21)
    suelo = 96
    cx = 58
    LUZ_ = (-0.6, -0.7, 0.5)
    AGUA = ["#1c3a3a", "#285050", "#346161", "#4c8d8d", "#6db0b0"]
    # el agua al pie (un charco que se funde con el suelo) y los reflejos
    agua = lz.elipse(cx, suelo - 2, 50, 7)
    lz.pintar(agua, pa.rampa(AGUA, np.clip(0.5 + (lz.ruido(1.2, 2, semilla=22) - 0.5), 0, 1)), 0.85)
    for k in range(6):
        lz.pintar(lz.trazo([(cx - 40 + k * 15, suelo - 3 + k % 2), (cx - 34 + k * 15, suelo - 3 + k % 2)], 0.4), "#c8f0f0", 0.6)
    # los pilotes
    for x in (cx - 30, cx - 10, cx + 10, cx + 30):
        lz.sombrear(pa.rect(lz, x - 2, 66, x + 2, suelo - 1), MADERA, 1.2, LUZ_, textura=pa.vetas(lz, 0.5, 9, False, semilla=x), fuerza_tex=0.4)
        lz.pintar(pa.rect(lz, x - 2.2, suelo - 6, x + 2.2, suelo - 1), MUSGO[2], 0.7)
    for (a, b) in (((cx - 30, 70), (cx - 10, 86)), ((cx + 10, 86), (cx + 30, 70))):
        lz.sombrear(lz.trazo([a, b], 1.0), MADERA[1:], 0.4, LUZ_)
    # la plataforma y la barandilla
    plat = pa.rect(lz, cx - 40, 64, cx + 40, 68)
    tab = (np.abs(np.sin((lz.x - cx) / 4 * np.pi)) < 0.1).astype(float)
    lz.sombrear(plat, MADERA, 1.5, LUZ_, textura=pa.vetas(lz, 0.5, 13) * (1 - tab * 0.6), fuerza_tex=0.4)
    for x in range(int(cx - 39), int(cx + 40), 6):
        if abs(x - cx - 30) > 4:
            lz.sombrear(lz.trazo([(x, 64), (x, 57)], 0.7), MADERA[2:], 0.3, LUZ_)
    lz.sombrear(lz.trazo([(cx - 40, 57), (cx + 26, 57)], 0.8), MADERA[2:], 0.4, LUZ_)
    # la cabaña: tablas verticales, ventana encendida y puerta
    pared = pa.rect(lz, cx - 26, 34, cx + 26, 64)
    tabv = (np.abs(np.sin((lz.x - cx) / 3.2 * np.pi)) < 0.1).astype(float)
    lz.sombrear(pared, MADERA, 5, LUZ_, textura=pa.vetas(lz, 0.5, 15, False, semilla=23) * (1 - tabv * 0.7), fuerza_tex=0.45)
    pa.ventana(lz, cx - 18, 42, cx - 6, 52, encendida=0.65, contras=False, semilla=24, luz=LUZ_)
    pu = pa.rect(lz, cx + 4, 44, cx + 16, 64)
    lz.sombrear(pu, ["#251812", "#3d2418", "#5a3826", "#7a4e35"], 2, LUZ_, textura=pa.vetas(lz, 0.5, 11, False), fuerza_tex=0.4)
    lz.pintar(lz.circulo(cx + 14, 55, 0.7), "#c89a44")
    # el tejado de juncos, con el borde deshilachado y un nido de garza arriba
    tej = lz.poligono([(cx - 34, 38), (cx, 12), (cx + 34, 38), (cx + 30, 40), (cx, 18), (cx - 30, 40)])
    tej = np.maximum(tej, lz.poligono([(cx - 34, 38), (cx, 12), (cx + 34, 38)]))
    pa.paja(lz, tej, semilla=25, capas=4.5, y0=12)
    lz.pintar(tej, "#4a6a3a", 0.18)
    pa.flecos(lz, cx - 34, cx + 34, 38.5, 3.0, semilla=26)
    nido = lz.elipse(cx, 12, 8, 3.4)
    lz.sombrear(nido, JUNCO[1:], 1.2, LUZ_, textura=pa.vetas(lz, 0.4, 7), fuerza_tex=0.6)
    for k in range(6):
        lz.pintar(lz.trazo([(cx - 8 + k * 3, 11), (cx - 9 + k * 3.4, 8)], 0.4), JUNCO[5])
    # la red de pesca colgada de la barandilla, y dos nasas
    red = pa.rect(lz, cx - 40, 57, cx - 28, 72)
    malla = ((np.abs(np.sin((lz.x + lz.y) * 1.6)) < 0.2) | (np.abs(np.sin((lz.x - lz.y) * 1.6)) < 0.2)).astype(float)
    lz.pintar(red * malla * np.clip(1 - np.abs(lz.x - (cx - 34)) / 8 + (lz.y - 57) / 30, 0, 1), "#c8b48a", 0.9)
    for (x, y) in ((cx + 34, 60), (cx - 22, 60)):
        nasa = lz.elipse(x, y, 3.6, 5)
        lz.sombrear(nasa, JUNCO, 1, LUZ_, textura=((lz.y % 1.6) < 0.5) * 1.0, fuerza_tex=0.5)
        lz.pintar(lz.circulo(x, y - 4, 1.2), "#2a1a12")
    # peces colgados ahumándose bajo el alero
    for x in (cx + 20, cx + 23, cx + 26):
        lz.pintar(lz.trazo([(x, 40), (x, 43)], 0.4), "#3a2a18")
        pez = lz.elipse(x, 46, 1.2, 3)
        lz.sombrear(pez, ["#3a4a5a", "#6a8aa0", "#a8c8d8", "#e0f0f8"], 0.5, LUZ_)
    # la caña de pescar y el farolillo
    lz.sombrear(lz.trazo([(cx + 36, 64), (cx + 52, 26)], 0.7, 0.4), MADERA[3:], 0.3, LUZ_)
    lz.pintar(lz.trazo(lz.curva((cx + 52, 26), (cx + 56, 50), (cx + 54, suelo - 4)), 0.35), "#e0e0d8", 0.9)
    lz.pintar(lz.trazo([(cx - 26, 36), (cx - 30, 36), (cx - 30, 41)], 0.5), "#2a1a12")
    far = pa.rect(lz, cx - 32, 41, cx - 28, 46)
    lz.pintar(far, pa.rampa(["#ef8a26", "#f9b947", "#fde27e"], np.clip(1 - np.hypot(lz.x - cx + 30, lz.y - 43.5) / 3, 0, 1)))
    lz.sumar_luz(lz.desenfocar(far, 4), "#ef8a26", 0.4)
    # la escalerilla que baja al agua
    for x in (cx + 28, cx + 33):
        lz.sombrear(lz.trazo([(x, 66), (x + 2, suelo - 2)], 0.8), MADERA[2:], 0.3, LUZ_)
    for k in range(5):
        y = 70 + k * 5
        lz.sombrear(lz.trazo([(cx + 28 + k * 0.4, y), (cx + 33 + k * 0.4, y)], 0.7), MADERA[2:], 0.3, LUZ_)
    # juncos en el agua
    for k in range(14):
        x = cx - 50 + k * 7.6 + (k % 3)
        if abs(x - cx) < 34:
            continue
        lz.sombrear(lz.trazo([(x, suelo), (x + (k % 2) * 2 - 1, suelo - 10 - k % 4 * 3)], 0.7, 0.3), JUNCO[1:], 0.3, LUZ_)
    return lz.sprite(contorno=0.4)


def rana(estado):
    """La RANA DE PIEDRA: una rana de roca gris con grietas por las que corre la luz violeta de Giza, ojos saltones
    y musgo en el lomo. 0 sentada · 1 agazapada (va a saltar) · 2 saltando (estirada) · 3 aterrizando (aplastada)
    · 4 atontada (ojos en espiral, panza arriba a medias) · 5 golpeada (se dibuja blanca en el juego, aquí igual que 4)."""
    W, H = 22, 20
    lz = Lienzo(W, H, s=8, semilla=81 + estado)
    suelo = 19
    alto = {0: 1.0, 1: 0.75, 2: 1.35, 3: 0.6, 4: 0.8, 5: 0.8}[estado]
    ancho = {0: 1.0, 1: 1.12, 2: 0.82, 3: 1.25, 4: 1.05, 5: 1.05}[estado]
    sube = 3.0 if estado == 2 else 0.0
    cy = suelo - 6 * alto - sube
    if estado != 2:
        lz.pintar(lz.desenfocar(lz.elipse(11, suelo, 8 * ancho, 1.6), 0.6), "#0e140c", 0.5)
    # patas traseras (dobladas a los lados; estiradas al saltar)
    if estado == 2:
        patas = lz.trazo([(7, cy + 4), (4, cy + 8), (3, cy + 11)], 2.2, 1.2) + lz.trazo([(15, cy + 4), (18, cy + 8), (19, cy + 11)], 2.2, 1.2)
    else:
        patas = lz.elipse(11 - 6.5 * ancho, suelo - 2.4, 3.2, 2.2) + lz.elipse(11 + 6.5 * ancho, suelo - 2.4, 3.2, 2.2)
    lz.sombrear(np.clip(patas, 0, 1), RANA_P[1:6], 1.4, LUZ)
    cuerpo = lz.elipse(11, cy, 7.5 * ancho, 6.2 * alto)
    lz.sombrear(cuerpo, RANA_P[1:], 4, LUZ, textura=lz.ruido(1.0, 3, semilla=82), fuerza_tex=0.35, recorte=("#d8e0b0", 0.35), recorte_dir=(-1, -0.5))
    panza = lz.elipse(11, cy + 3 * alto, 4.5 * ancho, 2.5 * alto) * cuerpo
    lz.pintar(panza, "#c9b07e", 0.85)
    # patas delanteras
    if estado != 2:
        for x in (11 - 3.2 * ancho, 11 + 3.2 * ancho):
            lz.sombrear(lz.elipse(x, suelo - 1.4, 1.5, 1.3), RANA_P[2:6], 1.0, LUZ)
    # grietas de Giza en el lomo
    for (pts, g) in (([(7, cy - 3), (9, cy - 1), (8, cy + 1)], 0.6), ([(14, cy - 4), (13, cy - 1), (15, cy + 1)], 0.5)):
        gr = lz.trazo(pts, g) * cuerpo
        lz.pintar(gr, GIZA[1])
        lz.pintar(lz.trazo(pts, g * 0.5) * cuerpo, GIZA[3])
        lz.brillo(gr, GIZA[3], 1.2, 0.8)
    # musgo en el lomo
    musgo = np.clip((lz.ruido(1.2, 2, semilla=83) - 0.6) * 5, 0, 1) * cuerpo * (lz.y < cy - 2 * alto)
    lz.pintar(musgo, MUSGO[3], 0.9)
    # ojos saltones (en espiral si está atontada)
    for x in (11 - 3.8 * ancho, 11 + 3.8 * ancho):
        ojo = lz.circulo(x, cy - 5.8 * alto, 2.7)
        lz.sombrear(ojo, RANA_P[3:], 1.2, LUZ)
        if estado in (4, 5):
            t = np.linspace(0, 3 * np.pi, 30)
            esp = lz.trazo([(x + np.cos(a) * a * 0.15, cy - 5.8 * alto + np.sin(a) * a * 0.15) for a in t], 0.4)
            lz.pintar(esp, GIZA[3])
        else:
            pupila = lz.elipse(x, cy - 5.6 * alto, 1.2, 1.7 if estado != 1 else 0.7)
            lz.pintar(pupila, "#140e18")
            lz.pintar(lz.elipse(x, cy - 5.6 * alto, 0.6, 1.0 if estado != 1 else 0.4), GIZA[3])
            lz.pintar(lz.circulo(x - 0.7, cy - 6.6 * alto, 0.45), "#fff8e8")
    # boca (ancha)
    lz.pintar(lz.trazo([(11 - 3.5 * ancho, cy - 1.6 * alto), (11, cy - 0.8 * alto), (11 + 3.5 * ancho, cy - 1.6 * alto)], 0.45) * cuerpo, "#1f211c", 0.9)
    return lz.sprite(contorno=CONTORNO)


NASA_COL = {"b": "3d3214", "m": "7a6431", "M": "b09c5c", "L": "e2cea0", "a": "346161", "A": "6db0b0"}
NASA_1 = [
    "............",
    "....bbbb....",
    "...bMLMLb...",
    "..bmMmMmMb..",
    "..bMmMmMmb..",
    ".bmMmMmMmMb.",
    ".bMmMmMmMmb.",
    ".bmMmMmMmMb.",
    "..bMmMmMmb..",
    "..bbmMmMbb..",
    "...aAaAa....",
    "............",
]
NASA_2 = [
    "............",
    "....bbbb....",
    "...bLMLMb...",
    "..bMmMmMmb..",
    "..bmMmMmMb..",
    ".bMmMmMmMmb.",
    ".bmMmMmMmMb.",
    ".bMmMmMmMmb.",
    "..bmMmMmMb..",
    "..bbMmMmbb..",
    "....aAaAa...",
    "............",
]
ICONO = [
    "................",
    "......bbbb......",
    ".....bMLMLb.....",
    "....bmMmMmMb....",
    "...bMmMmMmMmb...",
    "...bmMmMmMmMb...",
    "..bMmMmMmMmMmb..",
    "..bmMmMmMmMmMb..",
    "..bMmMmMmMmMmb..",
    "..bmMmMmMmMmMb..",
    "...bMmMmMmMmb...",
    "...bmMmMmMmMb...",
    "....bbmMmMbb....",
    ".....bbbbbb.....",
    "....aAaAaAa.....",
    "................",
]


def pixeles(filas, col):
    w, h = len(filas[0]), len(filas)
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for y, f in enumerate(filas):
        for x, ch in enumerate(f):
            if ch != ".":
                c = col[ch]
                img.putpixel((x, y), tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) + (255,))
    return img


PEZ = ["#0c2226", "#16353a", "#214a4c", "#316260", "#4a7f74", "#6f9f88", "#a5c4a0"]
PANZA = ["#6a5a34", "#94804a", "#bda766", "#dfcf94", "#f4ebc4"]


def pez_sombra(k):
    """El pez gordo desde arriba, nadando hacia la derecha: cabezota ancha con bigotes, aletas y la cola que ondula."""
    W, H = 72, 30
    lz = Lienzo(W, H, s=8, semilla=191)
    onda = np.sin(k * np.pi / 2)
    eje = lambda x: 15 + onda * max(0.0, (44 - x) / 44.0) ** 1.6 * 6.0          # la columna: quieta la cabeza, se mueve la cola
    # la cola: dos lóbulos en abanico
    fx, fy = 9, eje(9)
    for lado in (-1, 1):
        lz.sombrear(lz.poligono([(fx + 4, fy), (fx - 8, fy + lado * (9 - onda * lado * 2) - onda * 2), (fx - 5, fy + lado * 1.5)]), PEZ[1:5], 1.5, LUZ)
    # las aletas de los lados, que reman
    for lado in (-1, 1):
        ay = eje(44) + lado * 8
        lz.sombrear(lz.poligono([(49, ay - lado * 2), (35 - onda * lado * 3, ay + lado * 6), (38, ay - lado)]), PEZ[1:5], 1.5, LUZ)
    # el cuerpo, de la cola a la cabeza
    cuerpo = lz._vacia()
    for x in np.linspace(9, 62, 60):
        g = np.interp(x, (9, 18, 30, 42, 52, 58, 62), (1.6, 2.6, 5.4, 8.4, 9.4, 8.6, 6.4))
        cuerpo = np.maximum(cuerpo, lz.circulo(x, eje(x), g))
    lz.sombrear(cuerpo, PEZ, 6, LUZ, textura=lz.ruido(1.6, 3, semilla=192), fuerza_tex=0.3)
    # el lomo: una raya oscura con su aleta y manchas a los lados
    lz.pintar(lz.trazo([(x, eje(x)) for x in np.linspace(12, 50, 16)], 1.6, 0.6) * cuerpo, PEZ[0], 0.8)
    for i, x in enumerate((18, 25, 32, 39)):
        for lado in (-1, 1):
            lz.pintar(lz.elipse(x, eje(x) + lado * 4.4, 1.9, 1.2) * cuerpo, PEZ[1], 0.55)
    # la boca, los bigotes y los ojos (saltones: es lo que se le ve moverse)
    lz.pintar(lz.trazo([(65, 11), (67, 15), (65, 19)], 0.9) * cuerpo, PEZ[0])
    for lado in (-1, 1):
        lz.pintar(lz.trazo([(62, 15 + lado * 4), (69, 15 + lado * 8), (66 + onda, 15 + lado * 13)], 1.3, 0.8), PEZ[5])
        ojo = lz.circulo(58, 15 + lado * 6, 1.7)
        lz.pintar(ojo, "#d8c870"); lz.pintar(lz.circulo(58.5, 15 + lado * 6, 0.9), "#0a1416")
    return lz.sprite(contorno=0.5)


def pez_salta():
    """El pez gordo de lado, en el aire: arqueado, la panza clara, la bocaza abierta y los bigotes al viento."""
    W, H = 64, 46
    lz = Lienzo(W, H, s=8, semilla=195)
    eje = lambda x: 21 + ((x - 34) / 30.0) ** 2 * 11.0                          # arqueado como un puente
    for lado in (-1, 1):                                                       # la cola
        lz.sombrear(lz.poligono([(12, 27), (1 if lado < 0 else 6, 29 if lado < 0 else 42), (8, 32)]), PEZ[1:6], 1.5, LUZ)
    lz.sombrear(lz.poligono([(24, 14), (30, 2), (40, 5), (44, 12)]), PEZ[1:6], 2, LUZ,
                textura=np.sin(lz.x * 2.4) * 0.5 + 0.5, fuerza_tex=0.4)          # la aleta del lomo
    cuerpo = lz._vacia()
    for x in np.linspace(9, 52, 60):
        g = 11.5 * np.sin(np.clip((x - 4) / 58.0, 0, 1) ** 0.9 * np.pi * 0.84 + 0.1)
        cuerpo = np.maximum(cuerpo, lz.circulo(x, eje(x), max(2.0, g)))
    lz.sombrear(cuerpo, PEZ[1:], 7, LUZ, textura=lz.ruido(1.5, 3, semilla=196), fuerza_tex=0.3)
    panza = lz._vacia()
    for x in np.linspace(14, 54, 40):
        panza = np.maximum(panza, lz.circulo(x, eje(x) + 7.5, 6.0 * np.sin(np.clip((x - 8) / 52, 0, 1) * np.pi)))
    lz.sombrear(panza * cuerpo, PANZA, 5, LUZ)
    for x in range(16, 46, 5):                                                 # escamas
        for dy in (-4, 0):
            lz.pintar(lz.trazo([(x, eje(x) + dy - 1.5), (x + 1.6, eje(x) + dy), (x, eje(x) + dy + 1.5)], 0.5) * cuerpo * (1 - panza), PEZ[2], 0.8)
    boca = lz.elipse(55.5, 31, 6.2, 5.4, 35)
    lz.sombrear(lz.elipse(55, 30.5, 7.6, 6.8, 35), PANZA[1:], 2, LUZ)            # los labios, gordos
    lz.pintar(boca, "#3a1420"); lz.pintar(lz.elipse(54, 33, 3.2, 2.2, 35), "#a84a58")
    for (p, q) in (((52, 36), (45, 44)), ((59, 25), (63, 16)), ((56, 37), (53, 45))):     # los bigotes
        lz.pintar(lz.trazo([p, ((p[0] + q[0]) / 2 + 1.5, (p[1] + q[1]) / 2), q], 0.9, 0.35), PEZ[3])
    lz.sombrear(lz.poligono([(36, 30), (27, 42), (42, 37)]), PEZ[1:6], 1.5, LUZ)   # la aleta
    lz.pintar(lz.circulo(46.5, 18.5, 3.2), "#f0e4a0"); lz.pintar(lz.circulo(47.4, 18.8, 1.8), "#0a1416")
    lz.pintar(lz.circulo(46.6, 17.8, 0.7), "#ffffff")
    return lz.sprite(contorno=CONTORNO)


def tabla_suelta(tumbada):
    """Una tabla que cruje: más clara que las demás, combada, con la punta rota y un clavo salido."""
    lz = Lienzo(16, 16, s=8, semilla=198)
    lz.pintar(rect(lz, 0, 0, 16, 16), "#1d130c")                                  # el hueco oscuro que se ve alrededor
    for (a, b, tono) in ((1.0, 7.2, 0), (8.4, 15.0, 1)):
        m = lz.poligono([(a, 0.6), (b, 1.4 - tono), (b - 0.6, 14.6 + tono), ((a + b) / 2, 13.4), (a + 0.5, 15.2)])
        lz.sombrear(m, ["#4a3626", "#6a4f38", "#86684a", "#9c7e5a", "#b0926c"], 1.4, LUZ, textura=vetas(lz, 0.4, 9, False, 199 + tono), fuerza_tex=0.45)
    lz.pintar(lz.trazo([(3, 4), (5, 8), (3.6, 12)], 0.5), "#4a3524")
    for (x, y) in ((4, 2.6), (11.6, 12.4)):
        lz.pintar(lz.circulo(x, y, 0.9), "#2a2a2e"); lz.pintar(lz.circulo(x - 0.3, y - 0.3, 0.4), "#c8c8c0")
    img = lz.sprite()
    return np.rot90(img).copy() if tumbada else img


def main():
    os.makedirs(SALIDA, exist_ok=True)
    tira([pez_sombra(k) for k in range(4)]).save(os.path.join(SALIDA, "pez_sombra.png"))
    Image.fromarray(pez_salta(), "RGBA").save(os.path.join(SALIDA, "pez_salta.png"))
    tira([tabla_suelta(k) for k in (False, True)]).save(os.path.join(SALIDA, "tabla_suelta.png"))
    Image.fromarray(palafito(), "RGBA").save(os.path.join(SALIDA, "palafito.png"))
    tira([rana(k) for k in range(6)]).save(os.path.join(SALIDA, "rana.png"))
    hoja = Image.new("RGBA", (24, 12), (0, 0, 0, 0))
    hoja.alpha_composite(pixeles(NASA_1, NASA_COL), (0, 0))
    hoja.alpha_composite(pixeles(NASA_2, NASA_COL), (12, 0))
    hoja.save(os.path.join(RAIZ, "arte", "mundos", "raiz", "objetos", "nasa.png"))
    # el icono de la mochila: el 20.º de objetos.png (índice 19)
    ruta = os.path.join(RAIZ, "arte", "interfaz", "objetos.png")
    viejos = Image.open(ruta).convert("RGBA")
    n = max(20, viejos.width // 16)
    iconos = Image.new("RGBA", (16 * n, 16), (0, 0, 0, 0))
    iconos.alpha_composite(viejos.crop((0, 0, min(viejos.width, 16 * 19), 16)), (0, 0))
    if viejos.width > 16 * 20:
        iconos.alpha_composite(viejos.crop((16 * 20, 0, viejos.width, 16)), (16 * 20, 0))
    iconos.alpha_composite(pixeles(ICONO, NASA_COL), (16 * 19, 0))
    iconos.save(ruta)
    print("Objetos de Las Pasarelas en", SALIDA)


if __name__ == "__main__":
    main()
