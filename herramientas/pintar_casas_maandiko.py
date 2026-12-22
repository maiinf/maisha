"""LAS CASAS DE MAANDIKO, una por oficio, y LAS COSAS DE SUS CALLES (Sigilia).

    python3 herramientas/pintar_casas_maandiko.py [nombres]

Genera en arte/mundos/sigilia/maandiko/ (cada casa, 2 fotogramas: 0 a oscuras, su escriba está en blanco · 1 con luz: ya
tiene su nombre):
  casa_chapa.png     la imprenta: la prensa a la puerta, pliegos tendidos y barriles de tinta
  casa_daftari.png   el encuadernador: un libro enorme de cartel, pilas de libros, carretes y pieles
  casa_karatasi.png  los planos: el plano del Canal en la pared, rollos en un cesto y la escuadra de latón
  casa_darubini.png  las lentes: la ventana es una lente enorme, y hay un telescopio en la nieve
  casa_mlinzi.png    el campanero: su espadaña con campana en el tejado, y la cuerda que baja hasta la puerta
  casa_kurasa.png    la lectora: un mirador con cojines, un banco con libros y un cartel de libro abierto
  casa_muhuri.png    el lacre: puerta roja con un sello, velas que gotean y el buzón lleno de cartas
  casa_wimbo.png     el cantor: notas pintadas en la pared, un laúd, un tambor y campanillas de viento
  casa_alta.png      (vecindario) tres pisos estrechos de entramado, con su leñera y un trineo
  casa_torreta.png   (vecindario) con un torreón redondo lleno de libros
  casa_kalamu.png    la archivera mayor: torreón, balcón con rollos y su ventana alta, siempre encendida (1 fotograma)
  taller_taa.png     el taller de Taa: la fragua abierta y faroles por todas partes (1 fotograma)
Y lo de las calles: hojas (tendedero de páginas), carro (de libros), lena, barriles (de tinta), muneco (de nieve), banco,
tablon (el Índice), brasero y monton (de nieve).
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pintor import Lienzo, rampa  # noqa: E402
from pintar_maandiko import SALIDA, LUZ, PIEDRA, COBRE, MADERA, NIEVE, TINTA, VENTANA, LIBROS, _muro, _carambanos  # noqa: E402
from pintar_casas_jioni import rect, raya, arco  # noqa: E402

AN, AL = 112, 112                                   # la casa
MX0, MX1, ALERO, PICO = 16, 96, 60, 11              # muro, alero y cumbre (los mismos números que en edificios_hd2d.gd)
PAPEL = ["#8a7a64", "#c4b498", "#e4d8be", "#f8f0dc"]
LACRE = ["#3e0c14", "#741824", "#a82c34", "#d05450", "#ee9080"]
ENTRAMADO = ["#1c1210", "#332019", "#4c3226", "#6a4836"]
# el color del encalado de cada casa y el de su tejado
CAL = {"lila": ["#5a5070", "#7a7092", "#9c92b2", "#bcb4cc"], "crema": ["#6e5c58", "#94807a", "#b8a498", "#d8c8b6"],
       "rosa": ["#6a4658", "#946678", "#b88a96", "#d8b2b4"], "azul": ["#3e4e6c", "#5a708e", "#7e96b0", "#a8bccc"],
       "verde": ["#3e5650", "#5c7a6e", "#80a08e", "#acc4ac"], "ocre": ["#6c4e30", "#987448", "#c09c66", "#dec290"]}
TEJA = {"pizarra": ["#141a30", "#222c4a", "#344468", "#4c6088", "#6c84a8", "#94aac4"],
        "cobre": ["#3a2010", "#643a16", "#945c20", "#be8432", "#dcae54", "#f2d488"],
        "ciruela": ["#260e2a", "#401c44", "#5e3060", "#80487e", "#a4689c", "#c894bc"],
        "patina": ["#0e2a2a", "#1a4442", "#2c625c", "#46847a", "#6aa898", "#9accb8"],
        "granate": ["#2c0c14", "#4c1820", "#722a2e", "#984440", "#bc685a", "#da9680"]}
OSCURA = ["#141626", "#1e2338", "#2c334e", "#444e6c"]
NEGRO = "#120c14"


def vidrio(lz, h, f, vela=False):
    """Una ventana a oscuras (con escarcha en las esquinas y, si hay suerte, una vela) o encendida"""
    if f:
        lz.pintar(h, rampa(VENTANA[1:], np.clip(0.75 - (lz.y % 15) / 40 + (lz.ruido(4, 2, semilla=3) - 0.5) * 0.4, 0, 1)))
        lz.sumar_luz(lz.desenfocar(h, 2.6), VENTANA[1], 0.42)
    else:
        lz.pintar(h, rampa(OSCURA, np.clip(0.35 + (lz.ruido(5, 2, semilla=4) - 0.5) * 0.8, 0, 1)))
        lz.pintar(h * (((lz.x + lz.y * 0.8) % 11) < 1.6), OSCURA[3], 0.6)
        lz.pintar(np.clip(h - lz.desenfocar(h, 0.9) * 0.95, 0, 1) * 2 * h, NIEVE[4], 0.55)
        if vela:
            lz.sumar_luz(lz.desenfocar(h, 1.6) * h, VENTANA[1], 0.55)


def nieve_en(lz, x0, x1, y, alto=2.0, semilla=1):
    """Un cojín de nieve sobre una repisa"""
    m = ((lz.x >= x0) & (lz.x <= x1) & (lz.y <= y) & (lz.y >= y - alto * (0.55 + 0.45 * np.sin((lz.x - x0) / max(x1 - x0, 1) * np.pi)) - (lz.ruido(3, 2, semilla=semilla) - 0.5) * 1.4)) * 1.0
    lz.sombrear(m, NIEVE[2:], 1.3, LUZ)


def muro(lz, x0, x1, y0, y1, cal, semilla, medio=None):
    """Abajo, sillares morados; arriba, encalado de color con entramado de madera"""
    medio = medio or y0 + (y1 - y0) * 0.5
    bajo = rect(lz, x0, medio, x1, y1)
    _muro(lz, bajo, semilla, 5.0, 9.0)
    alto = rect(lz, x0, y0, x1, medio)
    v = 0.62 + (lz.ruido(8, 3, semilla=semilla) - 0.5) * 0.4 - np.clip(1 - (lz.y - y0) / 8, 0, 1) * 0.4
    lz.pintar(alto, rampa(CAL[cal], np.clip(v, 0, 1)))
    vigas(lz, x0, x1, y0, medio)
    lz.pintar(rect(lz, x0, y1 - 5, x1, y1), PIEDRA[0], 0.35)


def viga(lz, a, b, g=2.6):
    m = lz.trazo([a, b], g)
    lz.sombrear(m, ENTRAMADO, 1.3, LUZ)


def vigas(lz, x0, x1, y0, y1):
    viga(lz, (x0 + 1, y0), (x0 + 1, y1)); viga(lz, (x1 - 1, y0), (x1 - 1, y1))
    lz.sombrear(rect(lz, x0 - 1.5, y1 - 1.5, x1 + 1.5, y1 + 2), ENTRAMADO, 1.5, LUZ)
    for x in np.arange(x0 + 3, x1 - 2, 8.0):                                       # las cabezas de las vigas del piso
        lz.sombrear(rect(lz, x, y1 + 1.5, x + 3, y1 + 4.2), ENTRAMADO[1:], 1.0, LUZ)


def tejado(lz, semilla, color, x0=6, x1=106, r0=34, r1=78, alero=ALERO, pico=PICO, sin_nieve=None):
    """Muy empinado, de pizarras en escama, con la nieve en la cumbre y a manchones, el alero blanco y carámbanos.
    «sin_nieve»: el trozo del que el HD-2D copia los otros faldones («techo_rect»)."""
    teja = TEJA[color]
    t = lz.poligono([(x0, alero + 1), (x1, alero + 1), (r1, pico), (r0, pico)])
    h, w = 5.0, 6.0
    f = np.floor((lz.y - pico) / h)
    fy = ((lz.y - pico) % h) / h
    u = lz.x + (f % 2) * w / 2
    fx = (u % w) / w
    tono = (np.sin(f * 12.9898 + np.floor(u / w) * 78.233 + semilla) * 43758.5453) % 1
    lz.pintar(t, rampa(teja, np.clip(0.5 + (tono - 0.5) * 0.34 + (0.5 - fy) * 0.3 + (0.5 - np.abs(fx - 0.4)) * 0.14 - np.clip((lz.x - x1 + 30) / 30, 0, 1) * 0.12, 0, 1)))
    borde = fy > 0.45 + 0.5 * np.sqrt(np.clip(1 - (2 * fx - 1) ** 2, 0, 1))
    lz.pintar(t * borde, teja[0], 0.75)
    ruido = lz.ruido(9, 3, semilla=semilla + 3)
    n = t * ((lz.y < pico + 6 + ruido * 20) | (ruido + (lz.y - pico) / (alero - pico) * 0.06 > 0.74) | (lz.y > alero - 3 - ruido * 6))
    if sin_nieve:
        a, b, c, d = sin_nieve
        n = n * (1 - rect(lz, a - 1, c - 1, b + 1, d + 1))
    n = (lz.desenfocar(n, 0.8) > 0.5) * t
    lz.pintar(np.clip(np.roll(n, int(1.6 * lz.s), axis=0) - n, 0, 1) * t, teja[0], 0.65)
    lz.sombrear(n, NIEVE[1:], 3.0, LUZ, textura=lz.ruido(3, 2, semilla=semilla + 4), fuerza_tex=0.12)
    lz.sombrear(rect(lz, x0, alero, x1, alero + 2.6), ENTRAMADO, 1.4, LUZ)
    nieve_en(lz, x0 - 1, x1 + 1, alero + 1, 3.0, semilla + 5)
    _carambanos(lz, alero + 2.6, x0 + 3, x1 - 3, semilla + 6, largo=5.0)


def chimenea(lz, x, y1=30):
    _muro(lz, rect(lz, x, 6, x + 10, y1), 77 + x, 4.0, 5.0)
    lz.sombrear(rect(lz, x - 1.2, 4.5, x + 11.2, 7.5), PIEDRA[2:], 1.2, LUZ)
    nieve_en(lz, x - 1, x + 4, 4.8, 2.4, x); nieve_en(lz, x + 6, x + 11, 4.8, 2.0, x + 1)


def buhardilla(lz, cx, f, color, vela=False):
    lz.sombrear(rect(lz, cx - 8, 34, cx + 8, 50), ["#6e6684", "#8e86a4", "#aea6c2", "#cac4d8"], 2.0, LUZ)
    viga(lz, (cx - 8, 34), (cx - 8, 50), 1.8); viga(lz, (cx + 8, 34), (cx + 8, 50), 1.8)
    h = arco(lz, cx, 48, 9, 12)
    lz.sombrear(arco(lz, cx, 49.4, 12, 15), COBRE[:5], 1.2, LUZ)
    vidrio(lz, h, f, vela)
    raya(lz, [(cx, 35), (cx, 48)], 0.6, COBRE[1], h); raya(lz, [(cx - 5, 42.5), (cx + 5, 42.5)], 0.6, COBRE[1], h)
    lz.sombrear(rect(lz, cx - 9.5, 48.6, cx + 9.5, 50.6), ENTRAMADO, 1.0, LUZ)
    p = lz.poligono([(cx - 13, 36), (cx, 20), (cx + 13, 36), (cx + 10, 37.5), (cx, 25.5), (cx - 10, 37.5)])
    lz.sombrear(p, TEJA[color], 1.6, LUZ)
    lz.sombrear(lz.poligono([(cx - 11.5, 34), (cx, 19), (cx + 11.5, 34), (cx + 8, 32), (cx, 22.6), (cx - 7, 31)]), NIEVE[2:], 1.2, LUZ)


def ventana(lz, cx, base, f, post, ancho=14, alto=16, vela=False):
    """Ventana de cuarterones con contraventanas de madera de color, alféizar de piedra y nieve"""
    h = rect(lz, cx - ancho / 2, base - alto, cx + ancho / 2, base)
    lz.sombrear(rect(lz, cx - ancho / 2 - 2, base - alto - 2, cx + ancho / 2 + 2, base + 1), ENTRAMADO[1:], 1.2, LUZ)
    vidrio(lz, h, f, vela)
    for k in range(1, 3):
        raya(lz, [(cx - ancho / 2 + k * ancho / 3, base - alto), (cx - ancho / 2 + k * ancho / 3, base)], 0.6, ENTRAMADO[1], h)
        raya(lz, [(cx - ancho / 2, base - alto + k * alto / 3), (cx + ancho / 2, base - alto + k * alto / 3)], 0.6, ENTRAMADO[1], h)
    for lado in (-1, 1):
        x = cx + lado * (ancho / 2 + 5)
        p = rect(lz, x - 2.8, base - alto - 1, x + 2.8, base)
        lz.sombrear(p, TEJA[post][1:5], 1.4, LUZ)
        raya(lz, [(x - 2.4, base - 3), (x + 2.4, base - alto + 2)], 0.7, TEJA[post][0], p)
        for y in (base - 2.6, base - alto + 1.6):
            raya(lz, [(x - 2.6, y), (x + 2.6, y)], 0.7, TEJA[post][0], p)
    lz.sombrear(rect(lz, cx - ancho / 2 - 3, base + 0.6, cx + ancho / 2 + 3, base + 3), PIEDRA[3:], 1.0, LUZ)
    nieve_en(lz, cx - ancho / 2 - 2.6, cx + ancho / 2 + 2.6, base + 1.2, 1.8, int(cx))


def farolillo(lz, x, y, f):
    raya(lz, [(x - 4, y - 3), (x, y - 3), (x, y)], 0.7, "#1c1a22")
    lz.sombrear(lz.poligono([(x - 2.8, y + 1.6), (x, y - 1.4), (x + 2.8, y + 1.6)]), COBRE[:5], 1.0, LUZ)
    c = lz.poligono([(x - 2.2, y + 1.6), (x + 2.2, y + 1.6), (x + 1.7, y + 7), (x - 1.7, y + 7)])
    lz.sombrear(c, VENTANA[2:] if f else OSCURA[1:], 1.2, LUZ)
    lz.pintar(rect(lz, x - 2.4, y + 6.6, x + 2.4, y + 7.8), COBRE[2])
    if f:
        lz.sumar_luz(lz.desenfocar(c, 2.6), VENTANA[2], 0.6)


def puerta(lz, cx, base, f, color, ancho=17, alto=29):
    """Puerta de medio punto entre sillares, con tablones, bisagras de forja y su escalón nevado"""
    base = base - 3
    d, h = arco(lz, cx, base, ancho + 7, alto + 4), arco(lz, cx, base, ancho, alto)
    lz.sombrear(d, PIEDRA[2:], 2.2, LUZ)
    cy = base - alto + ancho / 2
    for k in range(9):
        a = np.pi + k * np.pi / 8
        raya(lz, [(cx + np.cos(a) * ancho / 2, cy + np.sin(a) * ancho / 2), (cx + np.cos(a) * (ancho / 2 + 4), cy + np.sin(a) * (ancho / 2 + 4))], 0.5, PIEDRA[0], d)
    lz.sombrear(h, color, 3.0, LUZ)
    for k in range(1, 5):
        raya(lz, [(cx - ancho / 2 + k * ancho / 5, base - alto), (cx - ancho / 2 + k * ancho / 5, base)], 0.45, color[0], h, 0.9)
    for y in (base - alto * 0.6, base - alto * 0.18):
        raya(lz, [(cx - ancho / 2, y), (cx + ancho / 2 - 5, y)], 1.1, "#1c1a22", h)
        lz.pintar(lz.circulo(cx + ancho / 2 - 5, y, 1.1), "#1c1a22")
    lz.sombrear(lz.circulo(cx + ancho / 2 - 3, base - alto * 0.4, 1.5), COBRE[2:], 0.9, LUZ)
    if f:
        v = lz.circulo(cx, base - alto * 0.76, 2.6)
        lz.pintar(v, VENTANA[3]); lz.sumar_luz(lz.desenfocar(v, 1.6), VENTANA[1], 0.5)
    lz.sombrear(rect(lz, cx - ancho / 2 - 6, base - 0.6, cx + ancho / 2 + 6, base + 3), PIEDRA[2:], 1.4, LUZ)
    for lado in (-1, 1):
        nieve_en(lz, cx + lado * 11 - 4, cx + lado * 11 + 4, base + 1, 2.4, int(cx) + lado)


def al_pie(lz, semilla, W=AN, H=AL, hueco=None):
    """La nieve amontonada contra la pared (menos en la puerta)"""
    r = lz.ruido(7, 3, semilla=semilla)
    m = (lz.y > H - 2.6 - r * 5.0) * (lz.x > 4) * (lz.x < W - 4) * 1.0
    if hueco:
        m = m * (1 - rect(lz, hueco - 14, 0, hueco + 14, H))
    lz.sombrear(m, NIEVE[1:], 2.0, LUZ)


def libro(lz, x, y, w, h, col, tumbado=True):
    b = rect(lz, x, y - h, x + w, y)
    lz.sombrear(b, [NEGRO, col, PAPEL[1]], 1.2, LUZ)
    if tumbado:
        lz.pintar(rect(lz, x + w - 2, y - h + 0.7, x + w, y - 0.7), PAPEL[2])
        raya(lz, [(x + 2, y - h), (x + 2, y)], 0.6, COBRE[3], b)
    else:
        raya(lz, [(x, y - h + 1.6), (x + w, y - h + 1.6)], 0.6, COBRE[3], b)


def pila(lz, cx, base, n, semilla, w=13):
    rng = np.random.default_rng(semilla)
    y = base
    for k in range(n):
        h = rng.uniform(2.4, 3.8)
        ww = w - k * 0.5 + rng.uniform(-1.5, 1.5)
        libro(lz, cx - ww / 2 + rng.uniform(-1.3, 1.3), y, ww, h, LIBROS[int(rng.integers(5))])
        y -= h
    nieve_en(lz, cx - w * 0.4, cx + w * 0.4, y + 0.6, 1.6, semilla)


def hoja(lz, x, y, w=8, h=10, escrita=True, semilla=0):
    onda = np.sin((lz.y - y) * 0.5 + semilla) * 0.8
    m = ((lz.x >= x + onda) & (lz.x <= x + w + onda) & (lz.y >= y) & (lz.y <= y + h)) * 1.0
    lz.sombrear(m, PAPEL, 1.6, LUZ)
    if escrita:
        for k in range(int((h - 3) / 2)):
            raya(lz, [(x + 1.6, y + 2.6 + k * 2), (x + w - 1.6 - (k % 2) * 1.6, y + 2.6 + k * 2)], 0.6, TINTA[3], m)
    lz.pintar(rect(lz, x + w / 2 - 0.7, y - 1.4, x + w / 2 + 0.7, y + 1.4), MADERA[4])


def barril(lz, cx, base, r=6, h=15, tinta=TINTA):
    b = lz.poligono([(cx - r * 0.82, base - h), (cx + r * 0.82, base - h), (cx + r, base - h / 2), (cx + r * 0.82, base), (cx - r * 0.82, base), (cx - r, base - h / 2)])
    lz.sombrear(b, MADERA[1:], r * 0.8, LUZ, textura=((lz.x % 2.6) < 0.5) * 1.0, fuerza_tex=-0.3)
    for y in (base - h * 0.82, base - h * 0.2):
        lz.sombrear(rect(lz, cx - r, y - 0.9, cx + r, y + 0.9) * b, COBRE[:4], 1.0, LUZ)
    lz.sombrear(lz.elipse(cx, base - h, r * 0.82, 1.9), MADERA[3:], 0.8, LUZ)
    lz.pintar(lz.elipse(cx, base - h, r * 0.62, 1.2), tinta[2]); lz.pintar(lz.elipse(cx - r * 0.2, base - h - 0.2, r * 0.25, 0.5), tinta[5])


def cartel(lz, cx, y, w=16, h=12, brazo=True):
    """Un letrero de madera colgado de su brazo de forja (lo de dentro lo pinta cada casa)"""
    if brazo:
        raya(lz, [(cx - w / 2 - 1, y - 3), (cx + w / 2 + 1, y - 3)], 1.0, "#1c1a22")
        for x in (cx - w / 2 + 2, cx + w / 2 - 2):
            raya(lz, [(x, y - 3), (x, y)], 0.6, "#1c1a22")
    t = rect(lz, cx - w / 2, y, cx + w / 2, y + h)
    lz.sombrear(t, MADERA[1:], 1.6, LUZ)
    nieve_en(lz, cx - w / 2, cx + w / 2, y + 0.6, 1.6, int(cx))
    return t


def base(semilla, cal, teja, chim, techo):
    lz = Lienzo(AN, AL, s=4, semilla=semilla)
    chimenea(lz, chim)
    muro(lz, MX0, MX1, ALERO, AL - 1, cal, semilla, 84)
    tejado(lz, semilla, teja, sin_nieve=techo)
    return lz


# el trozo de tejado sin nieve de cada casa («techo_rect» en edificios_hd2d.gd)
TI, TD = (22, 46, 41, 56), (66, 90, 41, 56)


def casa_chapa(f):
    lz = base(14110, "lila", "pizarra", 30, TD)
    buhardilla(lz, 50, f, "pizarra")
    puerta(lz, 34, AL, f, ["#14141c", "#262834", "#3c4050", "#5c6072"])
    ventana(lz, 73, 98, f, "pizarra", 22, 17)
    # los pliegos recién impresos, tendidos bajo el alero
    raya(lz, lz.curva((18, 65), (56, 71), (95, 65), n=24), 0.5, PAPEL[1])
    for k in range(7):
        x = 20 + k * 10.6
        hoja(lz, x, 66.5 + np.sin((x - 18) / 77 * np.pi) * 2.4, 7.6, 10, True, k)
    barril(lz, 9, AL - 1, 6.4, 16)
    # la prensa: dos pies, el husillo, la barra y el pliego a medio salir
    for x in (88, 104):
        lz.sombrear(rect(lz, x, 82, x + 3.6, AL - 1), MADERA[1:], 1.2, LUZ)
    lz.sombrear(rect(lz, 86, 80, 109.5, 84), MADERA[1:], 1.4, LUZ)
    lz.sombrear(rect(lz, 96, 84, 99.6, 94), ["#3a3a44", "#6a6a78", "#a0a0b0", "#d0d0dc"], 1.0, LUZ)
    raya(lz, [(97.8, 89), (109, 86.5)], 1.2, "#1c1a22"); lz.pintar(lz.circulo(109, 86.4, 1.5), COBRE[3])
    lz.sombrear(rect(lz, 91.5, 94, 104, 97), "#2a2a34 #4a4a58 #7a7a8a".split(), 1.0, LUZ)
    lz.sombrear(rect(lz, 86, 100, 109, 103), MADERA[2:], 1.2, LUZ)
    lz.sombrear(rect(lz, 90, 98, 107, 100), PAPEL, 1.0, LUZ); raya(lz, [(92, 99), (104, 99)], 0.6, TINTA[2])
    nieve_en(lz, 86, 109.5, 80.6, 2.2, 5)
    farolillo(lz, 50, 90, f)
    al_pie(lz, 1, hueco=34)
    return lz.sprite(contorno=0.45)


def casa_daftari(f):
    lz = base(14120, "ocre", "ciruela", 72, TI)
    buhardilla(lz, 58, f, "ciruela")
    puerta(lz, 72, AL, f, ["#26102a", "#44204a", "#66386a", "#8c5a8c"])
    ventana(lz, 34, 98, f, "ciruela", 16, 17)
    # el libro enorme, abierto, que hace de cartel
    for lado in (-1, 1):
        p = lz.poligono([(72, 66), (72 + lado * 13, 63.5), (72 + lado * 13, 75.5), (72, 78.5)])
        lz.sombrear(p, PAPEL, 3.0, LUZ)
        for k in range(4):
            raya(lz, [(72 + lado * 2.4, 68.6 + k * 2.2), (72 + lado * 11, 66.8 + k * 2.2)], 0.6, TINTA[3], p)
    raya(lz, [(58, 64), (58, 77), (72, 80), (86, 77), (86, 64)], 1.4, LIBROS[0]); raya(lz, [(72, 66), (72, 79)], 0.9, "#5a1a20")
    # la repisa con los carretes de hilo
    lz.sombrear(rect(lz, 22, 77, 52, 79), ENTRAMADO[1:], 0.9, LUZ)
    for k, col in enumerate(("#b83a40", "#d8a040", "#4a86b0", "#5e9a5a", "#9a5ab0")):
        x = 24 + k * 5.6
        lz.sombrear(rect(lz, x, 72.4, x + 4, 76.6), [NEGRO, col, "#f0e0d0"], 1.0, LUZ)
        for y in (71.6, 76.4):
            lz.sombrear(rect(lz, x - 0.6, y, x + 4.6, y + 1), MADERA[3:], 0.5, LUZ)
    pila(lz, 9, AL - 1, 7, 3, 14); pila(lz, 52, AL - 1, 4, 5, 12); pila(lz, 100, AL - 1, 5, 9, 15)
    for k, col in enumerate((["#4a2414", "#7a4222", "#a86a3a"], ["#3a1418", "#6a2a2e", "#9a4a48"])):   # las pieles para las tapas
        x = 88 + k * 9
        lz.sombrear(lz.poligono([(x, 72), (x + 8, 72), (x + 9, 80), (x + 6.6, 90 - k * 4), (x + 1.4, 90 - k * 4), (x - 1, 80)]), col, 2.0, LUZ)
    raya(lz, [(86, 72), (108, 72)], 1.2, MADERA[3])
    farolillo(lz, 90, 94, f)
    al_pie(lz, 2, hueco=72)
    return lz.sprite(contorno=0.45)


def casa_karatasi(f):
    lz = base(14130, "azul", "cobre", 74, TI)
    buhardilla(lz, 58, f, "cobre")
    puerta(lz, 34, AL, f, ["#142032", "#22405e", "#3a668a", "#6494b4"])
    ventana(lz, 82, 98, f, "cobre", 14, 17)
    # el plano del Canal, en azul, clavado entre las vigas
    p = rect(lz, 48, 65, 90, 80)
    lz.sombrear(rect(lz, 46.6, 63.8, 91.4, 81.4), MADERA[2:], 1.0, LUZ); lz.pintar(p, "#27507e")
    lz.pintar(p * (((lz.x % 4) < 0.5) | ((lz.y % 4) < 0.5)), "#3e6a98", 0.8)
    for q in ([(50, 74), (60, 74), (64, 70), (76, 70), (80, 75), (88, 75)], [(50, 77.5), (62, 77.5), (66, 73.4), (74, 73.4), (78, 78), (88, 78)]):
        raya(lz, q, 0.8, "#e4f0fa", p)
    for x in (62, 78):
        raya(lz, [(x, 67.4), (x, 79)], 0.8, "#f4c860", p)
    # la escuadra y el compás de latón sobre la puerta
    raya(lz, [(26, 76), (40, 76), (26, 65), (26, 76)], 1.4, COBRE[3]); raya(lz, [(34, 65), (30, 75)], 0.9, COBRE[4]); raya(lz, [(34, 65), (39, 75)], 0.9, COBRE[4])
    # el cesto de rollos
    for k, (x, y) in enumerate(((95, 82), (99, 78), (103, 81), (107, 85), (97, 86))):
        lz.sombrear(rect(lz, x - 1.9, y, x + 1.9, 104), PAPEL, 1.4, LUZ)
        lz.sombrear(lz.elipse(x, y, 1.9, 1.1), PAPEL[1:], 0.7, LUZ); lz.pintar(lz.circulo(x, y, 0.6), TINTA[2])
        raya(lz, [(x - 1.9, y + 6), (x + 1.9, y + 6)], 0.9, [LACRE[2], "#3a668a"][k % 2])
    ces = lz.poligono([(91.5, 95), (110.5, 95), (108.5, AL - 1), (93.5, AL - 1)])
    lz.sombrear(ces, ["#4a3018", "#7a5228", "#a87a40", "#cca468"], 4.0, LUZ); lz.pintar(ces * (((lz.x // 2 + lz.y // 2) % 2) < 1), "#4a3018", 0.4)
    # el trípode de medir
    for x in (4, 9, 15):
        raya(lz, [(9.5, 84), (x, AL - 1)], 1.1, MADERA[3])
    lz.sombrear(rect(lz, 5.5, 79, 13.5, 84), COBRE[1:], 1.4, LUZ); lz.pintar(lz.circulo(12.6, 81.4, 1.2), "#9ad0e4")
    farolillo(lz, 53, 86, f)
    al_pie(lz, 3, hueco=34)
    return lz.sprite(contorno=0.45)


def casa_darubini(f):
    lz = base(14140, "verde", "patina", 30, TD)
    buhardilla(lz, 50, f, "patina")
    puerta(lz, 76, AL, f, ["#10282a", "#1e4a4a", "#34706c", "#5c9a90"])
    # la lente: una ventana redonda con su aro de latón y otra lente más pequeña delante
    lz.sombrear(lz.circulo(38, 86, 17), COBRE, 2.2, LUZ)
    h = lz.circulo(38, 86, 14.4)
    vidrio(lz, h, f)
    for r in (10.4, 5.6):
        lz.pintar(h * (np.abs(np.hypot(lz.x - 38, lz.y - 86) - r) < 0.45), "#ffffff" if f else "#8ab0c8", 0.55)
    lz.pintar(lz.elipse(33, 80, 4.2, 2.4), "#ffffff", 0.6)
    for k in range(12):
        a = k * np.pi / 6
        lz.pintar(lz.circulo(38 + np.cos(a) * 15.7, 86 + np.sin(a) * 15.7, 0.7), COBRE[0])
    # discos de cristal colgados del alero, de colores
    for x, l, col in ((58, 6, "#8ad0e8"), (64, 11, "#f0b0c8"), (92, 8, "#f4d878")):
        raya(lz, [(x, 63), (x, 63 + l)], 0.5, "#1c1a22")
        lz.sombrear(lz.circulo(x, 66 + l, 3.4), COBRE[1:5], 0.8, LUZ); lz.pintar(lz.circulo(x, 66 + l, 2.5), col); lz.pintar(lz.circulo(x - 0.8, 65.2 + l, 0.8), "#ffffff")
    # el telescopio, en la nieve
    for x in (95, 101, 108):
        raya(lz, [(101, 92), (x, AL - 1)], 1.2, MADERA[3])
    lz.sombrear(lz.poligono([(92, 92), (108, 78), (111, 82), (95, 96)]), COBRE, 2.0, LUZ)
    lz.sombrear(lz.poligono([(89.6, 94), (92.4, 91.6), (95.4, 95.6), (92.6, 98)]), "#1c1a22 #3a3844 #6a6878".split(), 1.0, LUZ)
    raya(lz, [(97, 87.4), (100.4, 91.6)], 1.2, COBRE[0]); raya(lz, [(104, 81.4), (107.4, 85.4)], 1.2, COBRE[0])
    # la muela de pulir
    lz.sombrear(lz.circulo(9, 100, 7), PIEDRA[2:], 2.6, LUZ); lz.pintar(lz.circulo(9, 100, 1.5), COBRE[3])
    raya(lz, [(9, 100), (3, 111)], 1.4, MADERA[3]); raya(lz, [(9, 100), (15, 111)], 1.4, MADERA[3])
    farolillo(lz, 60, 88, f)
    al_pie(lz, 4, hueco=76)
    return lz.sprite(contorno=0.45)


def casa_mlinzi(f):
    lz = base(14150, "lila", "cobre", 78, TI)
    # la espadaña, en la cumbre: dos pilares, un arco y la campana
    _muro(lz, np.clip(rect(lz, 44, 4, 68, 40) - arco(lz, 56, 33, 13, 23), 0, 1), 14151, 4.0, 6.0)
    lz.sombrear(lz.poligono([(41, 5), (56, -3), (71, 5), (71, 7.5), (41, 7.5)]), PIEDRA[2:], 1.6, LUZ)
    nieve_en(lz, 43, 69, 4.2, 4.0, 8)
    lz.pintar(arco(lz, 56, 33, 13, 23), "#1a1c34")
    raya(lz, [(49, 13.5), (63, 13.5)], 1.6, MADERA[3])
    c = np.clip(lz.elipse(56, 20, 4.4, 6) * (lz.y < 22) + lz.poligono([(51.6, 21), (60.4, 21), (62, 27), (50, 27)]), 0, 1)
    lz.sombrear(c, COBRE, 3.0, LUZ); raya(lz, [(50, 26.4), (62, 26.4)], 1.0, COBRE[1]); lz.pintar(lz.circulo(56, 28.6, 1.5), COBRE[1])
    # la cuerda, que baja por la fachada hasta una argolla
    raya(lz, lz.curva((56, 28), (58, 60), (55, 100), n=20), 0.9, "#c8a878"); lz.sombrear(lz.elipse(55, 101, 1.6, 3), LACRE[1:], 1.0, LUZ)
    puerta(lz, 36, AL, f, ["#2a1a0e", "#54351a", "#80562c", "#ac8048"])
    ventana(lz, 78, 98, f, "cobre", 15, 17)
    # el reloj pintado, con sus horas
    lz.sombrear(lz.circulo(77, 71.5, 8), COBRE[:5], 1.4, LUZ); lz.pintar(lz.circulo(77, 71.5, 6.4), PAPEL[3])
    for k in range(12):
        a = k * np.pi / 6
        lz.pintar(lz.circulo(77 + np.cos(a) * 5.2, 71.5 + np.sin(a) * 5.2, 0.6), TINTA[2])
    raya(lz, [(77, 71.5), (77, 67.4)], 0.8, TINTA[1]); raya(lz, [(77, 71.5), (80 if f else 74.4, 73)], 0.8, TINTA[1])
    # campanas de distintos tamaños, para afinar
    lz.sombrear(rect(lz, 96, 90, 98, AL - 1), MADERA[1:], 0.9, LUZ); lz.sombrear(rect(lz, 108.5, 90, 110.5, AL - 1), MADERA[1:], 0.9, LUZ)
    lz.sombrear(rect(lz, 95, 88, 111, 90.4), MADERA[1:], 0.9, LUZ); nieve_en(lz, 95, 111, 88.6, 1.8, 4)
    for x, r in ((100.6, 2.6), (106, 2.0)):
        lz.sombrear(lz.poligono([(x - r * 0.6, 92), (x + r * 0.6, 92), (x + r, 92 + r * 2.4), (x - r, 92 + r * 2.4)]), COBRE[1:], 1.2, LUZ)
    lz.sombrear(np.clip(lz.elipse(8, 100, 5.4, 7) * (lz.y < 103) + lz.poligono([(2.6, 102), (13.4, 102), (15.4, 110), (0.8, 110)]), 0, 1), COBRE[:5], 4.0, LUZ)
    raya(lz, [(1, 108.6), (15, 108.6)], 1.2, COBRE[0]); nieve_en(lz, 4, 12, 94, 2, 6)
    farolillo(lz, 52, 78, f)
    al_pie(lz, 5, hueco=36)
    return lz.sprite(contorno=0.45)


def casa_kurasa(f):
    lz = base(14160, "rosa", "ciruela", 28, TD)
    buhardilla(lz, 50, f, "ciruela")
    puerta(lz, 80, AL, f, ["#3a1430", "#66284e", "#944470", "#c0709a"])
    # el mirador: tres paños, cojines y una pila de libros a medio leer
    lz.sombrear(rect(lz, 21, 73, 61, 105), ENTRAMADO[1:], 2.0, LUZ)
    for k in range(3):
        h = rect(lz, 23.4 + k * 12.4, 76, 34 + k * 12.4, 95)
        vidrio(lz, h, f)
        raya(lz, [(23 + k * 12.4, 82), (35 + k * 12.4, 82)], 0.7, ENTRAMADO[1], h)
    for x, col in ((29, LACRE), (53, TEJA["patina"])):
        lz.sombrear(lz.elipse(x, 93.4, 4.6, 2.6), col[1:], 1.6, LUZ)
    for k in range(3):
        libro(lz, 37.6, 95 - k * 2.4, 8, 2.4, LIBROS[(k * 2 + 1) % 5])
    lz.sombrear(rect(lz, 19, 95, 63, 98), ENTRAMADO[1:], 1.2, LUZ)
    lz.sombrear(lz.poligono([(17, 74), (23, 66), (59, 66), (65, 74)]), TEJA["ciruela"][1:], 2.0, LUZ); nieve_en(lz, 19, 63, 71, 5.0, 12)
    # el cartel, un libro abierto
    cartel(lz, 80, 67, 18, 11)
    for lado in (-1, 1):
        lz.sombrear(lz.poligono([(80, 70.6), (80 + lado * 6.4, 69.4), (80 + lado * 6.4, 75), (80, 76.4)]), PAPEL, 1.4, LUZ)
    # el banco de escuchar, con una manta
    lz.sombrear(rect(lz, 1, 99, 20, 102), MADERA[1:], 1.2, LUZ)
    for x in (3, 16):
        lz.sombrear(rect(lz, x, 102, x + 2.4, AL - 1), MADERA[1:], 0.8, LUZ)
    m = rect(lz, 6, 98, 15, 107); lz.sombrear(m, LACRE[1:], 2.0, LUZ); lz.pintar(m * ((lz.y % 3) < 1), PAPEL[2], 0.7)
    pila(lz, 103, AL - 1, 6, 21, 12)
    farolillo(lz, 97, 74, f)
    al_pie(lz, 6, hueco=80)
    return lz.sprite(contorno=0.45)


def casa_muhuri(f):
    lz = base(14170, "crema", "granate", 74, TI)
    buhardilla(lz, 58, f, "granate")
    puerta(lz, 56, AL, f, LACRE[:4], 20, 31)
    # el sello de lacre de la puerta, enorme, con su cinta
    raya(lz, [(56, 88), (52, 103)], 2.6, COBRE[3]); raya(lz, [(56, 88), (60, 103)], 2.6, COBRE[2])
    a = np.arctan2(lz.y - 90, lz.x - 56)
    s = (np.hypot(lz.x - 56, lz.y - 90) < 6.4 + np.sin(a * 7) * 0.7) * 1.0
    lz.sombrear(s, LACRE[1:], 2.4, LUZ); lz.pintar(s * (np.abs(np.hypot(lz.x - 56, lz.y - 90) - 4.2) < 0.5), LACRE[0])
    raya(lz, [(56, 87), (56, 93)], 0.9, LACRE[0]); raya(lz, [(53.6, 90.4), (56, 88), (58.4, 90.4)], 0.9, LACRE[0])
    for x in (28, 84):
        ventana(lz, x, 98, f, "granate", 11, 16)
    # la repisa de las velas, chorreando cera
    for x0 in (22, 74):
        lz.sombrear(rect(lz, x0, 77, x0 + 17, 79), ENTRAMADO[1:], 0.9, LUZ)
        for k, h in enumerate((8, 5, 10, 6)):
            x = x0 + 1.4 + k * 4.2
            lz.sombrear(rect(lz, x, 77 - h, x + 2.6, 79 + (k % 2) * 2.4), LACRE[1:] if k % 2 else PAPEL, 1.0, LUZ)
            ll = lz.elipse(x + 1.3, 75.2 - h, 0.9, 1.8)
            if f:
                lz.pintar(ll, VENTANA[4]); lz.sumar_luz(lz.desenfocar(ll, 2.0), VENTANA[2], 0.8)
    # el buzón, a rebosar
    lz.sombrear(rect(lz, 101, 98, 104, AL - 1), MADERA[1:], 0.9, LUZ)
    for k, d in enumerate((-4, 0, 3.4)):
        lz.sombrear(lz.poligono([(100 + d, 83 + k), (107 + d * 0.8, 82 + k), (107 + d * 0.8, 90), (100 + d, 90)]), PAPEL, 1.0, LUZ); lz.pintar(lz.circulo(103.6 + d, 86, 1.1), LACRE[2])
    lz.sombrear(np.clip(rect(lz, 95, 89, 110, 99), 0, 1), LACRE[:4], 2.0, LUZ); lz.pintar(rect(lz, 97, 91.4, 108, 92.6), NEGRO)
    # las sacas del correo
    for x, w, h in ((9, 7, 17), (18, 5, 12)):
        lz.sombrear(np.clip(lz.elipse(x, AL - 1 - h * 0.42, w, h * 0.44) + rect(lz, x - w * 0.9, AL - 1 - h * 0.4, x + w * 0.9, AL - 1), 0, 1), ["#5a4a34", "#8a7450", "#b49c70", "#d8c498"], 4.0, LUZ)
        raya(lz, [(x - w * 0.5, AL - 1 - h * 0.8), (x + w * 0.5, AL - 1 - h * 0.8)], 1.0, LACRE[2]); lz.pintar(lz.circulo(x, AL - 1 - h * 0.42, 1.8), LACRE[2])
    al_pie(lz, 7, hueco=56)
    return lz.sprite(contorno=0.45)


def nota(lz, x, y, color, doble=False):
    lz.pintar(lz.elipse(x, y, 1.9, 1.4), color); raya(lz, [(x + 1.6, y), (x + 1.6, y - 6.4)], 0.8, color)
    if doble:
        lz.pintar(lz.elipse(x + 5, y - 0.8, 1.9, 1.4), color); raya(lz, [(x + 6.6, y - 0.8), (x + 6.6, y - 7.2)], 0.8, color); raya(lz, [(x + 1.6, y - 6), (x + 6.6, y - 6.9)], 1.5, color)
    else:
        raya(lz, lz.curva((x + 1.6, y - 6.4), (x + 4, y - 5), (x + 3.4, y - 3)), 0.8, color)


def casa_wimbo(f):
    lz = base(14180, "crema", "patina", 30, TD)
    buhardilla(lz, 50, f, "patina")
    puerta(lz, 56, AL, f, ["#122c22", "#24523c", "#407a58", "#70a47c"])
    ventana(lz, 28, 98, f, "patina", 11, 16)
    ventana(lz, 84, 98, f, "patina", 11, 16)
    # el pentagrama, pintado de lado a lado del entramado: la canción se corta mientras no se acuerda
    for k in range(5):
        raya(lz, lz.curva((19, 67 + k * 2.6), (56, 64 + k * 2.6), (93, 67 + k * 2.6), n=20), 0.5, TINTA[3], 1.0, 0.8)
    for k, (x, y) in enumerate(((23, 76), (31, 72), (40, 75), (49, 69), (62, 73), (70, 69), (79, 74), (87, 71))[:8 if f else 4]):
        nota(lz, x, y, [TINTA[2], LACRE[2]][k % 3 == 2], k % 3 == 1)
    # el laúd
    lz.sombrear(lz.elipse(103, 101, 7, 9), ["#4a2410", "#80451c", "#b8742e", "#e0a858"], 4.0, LUZ); lz.pintar(lz.circulo(103, 98.6, 2.2), NEGRO)
    lz.sombrear(rect(lz, 101.8, 74, 104.2, 93), MADERA[1:], 0.9, LUZ); lz.sombrear(rect(lz, 100.4, 70, 105.6, 75), MADERA[1:], 0.9, LUZ)
    for x in (102.4, 103, 103.6):
        raya(lz, [(x, 75), (x, 107)], 0.25, PAPEL[3])
    # el tambor y sus baquetas
    t = rect(lz, 2, 98, 17, AL - 1); lz.sombrear(t, LACRE[1:], 5.0, LUZ)
    for k in range(4):
        raya(lz, [(2 + k * 5, 98), (4.5 + k * 5, 110), (7 + k * 5, 98)], 0.6, PAPEL[2], t)
    lz.sombrear(lz.elipse(9.5, 98, 7.6, 2.4), PAPEL, 1.0, LUZ); raya(lz, [(5, 96), (15, 99)], 1.0, MADERA[4]); raya(lz, [(14, 95.4), (5, 99)], 1.0, MADERA[4])
    # las campanillas de viento
    raya(lz, [(93, 64), (101, 64)], 1.0, MADERA[3])
    for k in range(4):
        x = 93.6 + k * 2.2
        lz.sombrear(rect(lz, x, 65, x + 1.2, 70 + (k * 3) % 5), COBRE[2:], 0.6, LUZ)
    al_pie(lz, 8, hueco=56)
    return lz.sprite(contorno=0.45)


def casa_alta(f):
    W, H = 92, 136
    lz = Lienzo(W, H, s=4, semilla=14190)
    chimenea(lz, 52, 32)
    muro(lz, 14, 74, 52, H - 1, "azul", 14190, 104)
    vigas(lz, 14, 74, 52, 78)
    for a, b in (((16, 76), (28, 54)), ((72, 76), (60, 54)), ((16, 102), (26, 82)), ((72, 102), (62, 82))):
        viga(lz, a, b, 2.0)
    tejado(lz, 14190, "pizarra", 5, 83, 30, 58, 52, 11, sin_nieve=(26, 48, 34, 48))
    for x, y, v in ((32, 73, False), (56, 73, True), (32, 99, True), (56, 99, False)):
        ventana(lz, x, y, f, "granate", 11, 14, vela=v)
    puerta(lz, 34, H, f, LACRE[:4], 16, 25)
    lz.sombrear(rect(lz, 53, 114, 72, H - 1), ENTRAMADO[:3], 1.0, LUZ)                 # la leñera
    for j in range(4):
        for i in range(4):
            x, y = 56 + i * 4.6 + (j % 2) * 1.2, H - 4 - j * 4.4
            lz.sombrear(lz.circulo(x, y, 2.2), ["#5a3a20", "#96683c", "#c89a62", "#e8c898"], 1.2, LUZ); lz.pintar(lz.circulo(x, y, 0.7), "#7a5028")
    nieve_en(lz, 51, 74, 114.6, 3.0, 3)
    raya(lz, [(77, H - 1), (82, 108)], 1.3, LACRE[2]); raya(lz, [(86, H - 1), (89, 108)], 1.3, LACRE[2])   # el trineo, apoyado
    for k in range(5):
        raya(lz, [(77.6 + k * 1.1, H - 5 - k * 5.4), (86.6 + k * 0.7, H - 5 - k * 5.4)], 1.6, MADERA[4])
    farolillo(lz, 49, 112, f)
    al_pie(lz, 9, W, H, 34)
    return lz.sprite(contorno=0.45)


def torreon(lz, x0, x1, y0, y1, pico, teja, semilla):
    """Un torreón redondo de sillares, con su tejado de cucurucho"""
    m = rect(lz, x0, y0, x1, y1)
    _muro(lz, m, semilla, 5.0, 7.0)
    c = (x0 + x1) / 2
    lz.pintar(m * np.clip((lz.x - c) / (x1 - c), 0, 1), PIEDRA[0], 0.5); lz.pintar(m * np.clip((x0 + 5 - lz.x) / 5, 0, 1), PIEDRA[6], 0.2)
    t = lz.poligono([(x0 - 4, y0 + 2), (c, pico), (x1 + 4, y0 + 2)])
    f = np.floor((lz.y - pico) / 4.5); fy = ((lz.y - pico) % 4.5) / 4.5; u = lz.x + (f % 2) * 2.5; fx = (u % 5) / 5
    tono = (np.sin(f * 12.9 + np.floor(u / 5) * 78.2) * 43758.5) % 1
    lz.pintar(t, rampa(TEJA[teja], np.clip(0.62 + (tono - 0.5) * 0.3 - (lz.x - c) / (x1 - x0) * 0.6 + (0.5 - fy) * 0.25, 0, 1)))
    lz.pintar(t * (fy > 0.45 + 0.5 * np.sqrt(np.clip(1 - (2 * fx - 1) ** 2, 0, 1))), TEJA[teja][0], 0.7)
    n = t * ((lz.y < pico + 13 + lz.ruido(5, 2, semilla=semilla) * 12) | (lz.y > y0 - 1 - lz.ruido(5, 2, semilla=semilla) * 4))
    lz.sombrear(n, NIEVE[1:], 2.0, LUZ)
    _carambanos(lz, y0 + 2, x0 - 2, x1 + 2, semilla, 4.5)
    raya(lz, [(c, pico + 1), (c, pico - 5)], 0.9, COBRE[3]); lz.sombrear(lz.circulo(c, pico - 5, 1.5), COBRE[2:], 1.0, LUZ)


def alta_en_arco(lz, cx, base_, w, h, f):
    lz.sombrear(arco(lz, cx, base_ + 1.6, w + 4, h + 4), COBRE[:5], 1.2, LUZ)
    v = arco(lz, cx, base_, w, h)
    vidrio(lz, v, f)
    raya(lz, [(cx, base_ - h), (cx, base_)], 0.7, COBRE[1], v)
    for y in np.arange(base_ - h + 6, base_, 6):
        raya(lz, [(cx - w, y), (cx + w, y)], 0.7, COBRE[1], v)
    nieve_en(lz, cx - w / 2 - 2, cx + w / 2 + 2, base_ + 1.4, 1.8, int(cx))


def casa_torreta(f):
    W, H = 116, 120
    lz = Lienzo(W, H, s=4, semilla=14200)
    chimenea(lz, 84, 34)
    muro(lz, 28, 104, 66, H - 1, "crema", 14200, 91)
    tejado(lz, 14200, "granate", 20, 112, 46, 86, 66, 18, sin_nieve=(70, 94, 48, 62))
    puerta(lz, 58, H, f, ["#2a1a0e", "#54351a", "#80562c", "#ac8048"])
    ventana(lz, 86, 106, f, "granate", 14, 16, vela=True)
    torreon(lz, 6, 34, 42, H - 1, 6, "granate", 14201)
    alta_en_arco(lz, 20, 66, 9, 17, f)
    v = rect(lz, 13, 80, 27, 100)                                                     # la estantería, tras el cristal
    lz.sombrear(rect(lz, 11, 78, 29, 102), COBRE[:5], 1.2, LUZ); vidrio(lz, v, f)
    for y in (89.4, 99.6):
        for k in range(6):
            libro(lz, 13.6 + k * 2.2, y, 1.9, 5.4 + (k * 5) % 3, LIBROS[(k + int(y)) % 5], False)
        lz.pintar(rect(lz, 13, y, 27, y + 0.9), ENTRAMADO[1])
    barril(lz, 108, H - 1, 6, 14)
    farolillo(lz, 74, 92, f)
    al_pie(lz, 10, W, H, 58)
    return lz.sprite(contorno=0.45)


def casa_kalamu(f=1):
    W, H = 128, 136
    lz = Lienzo(W, H, s=4, semilla=14210)
    chimenea(lz, 24, 50)
    muro(lz, 12, 96, 76, H - 1, "lila", 14210, 105)
    tejado(lz, 14210, "cobre", 3, 100, 28, 74, 76, 24, sin_nieve=(22, 48, 55, 71))
    # la ventana del desván
    lz.sombrear(lz.circulo(60, 58, 8), COBRE, 1.6, LUZ)
    v = lz.circulo(60, 58, 6); vidrio(lz, v, f); raya(lz, [(60, 52), (60, 64)], 0.7, COBRE[1], v); raya(lz, [(54, 58), (66, 58)], 0.7, COBRE[1], v)
    puerta(lz, 36, H, f, ["#26102a", "#44204a", "#66386a", "#8c5a8c"], 19, 26)
    ventana(lz, 72, 124, f, "ciruela", 18, 15)
    # el balcón: la barandilla, y los rollos que cuelgan
    lz.pintar(rect(lz, 18, 97, 92, 102), PIEDRA[0], 0.5)
    alta_en_arco(lz, 38, 95, 9, 15, f); alta_en_arco(lz, 72, 95, 9, 15, f)
    for x in range(16, 94, 5):
        lz.sombrear(rect(lz, x, 88, x + 1.6, 97), ENTRAMADO[1:], 0.8, LUZ)
    lz.sombrear(rect(lz, 14, 86, 94, 88.4), ENTRAMADO[1:], 1.0, LUZ); lz.sombrear(rect(lz, 13, 96, 95, 100), ENTRAMADO[1:], 1.4, LUZ); nieve_en(lz, 14, 94, 86.6, 2.0, 7)
    for k, x in enumerate((50, 57.6, 82)):
        b = 113 + (k * 5) % 7
        m = rect(lz, x, 88, x + 6.6, b); lz.sombrear(m, PAPEL, 1.8, LUZ)
        for y in np.arange(91, b - 3, 2.2):
            raya(lz, [(x + 1.2, y), (x + 5.4 - (y % 3) * 0.6, y)], 0.6, TINTA[3], m)
        lz.sombrear(lz.elipse(x + 3.3, b, 4.2, 1.5), PAPEL[1:], 0.9, LUZ); lz.pintar(lz.circulo(x + 3.3, b - 4, 1.2), LACRE[2])
    # el torreón y su ventana alta, que no se apaga nunca
    torreon(lz, 92, 124, 44, H - 1, 6, "cobre", 14211)
    alta_en_arco(lz, 108, 76, 13, 24, f)
    lz.sombrear(rect(lz, 98, 96, 118, 118), COBRE[:5], 1.2, LUZ); lz.sombrear(rect(lz, 100, 98, 116, 116), ["#2a1a44", "#46306a", "#6a4c94"], 3.0, LUZ)   # su emblema: la pluma
    q = lz.curva((103, 114), (107, 106), (113, 100), n=12)
    raya(lz, q, 0.8, PAPEL[3])
    for k in range(3, 12):
        raya(lz, [q[k], q[k] + (-2.4, 0.6)], 0.8, PAPEL[2]); raya(lz, [q[k], q[k] + (0.6, 2.4)], 0.8, PAPEL[3])
    farolillo(lz, 54, 108, f)
    pila(lz, 7, H - 1, 6, 31, 12)
    al_pie(lz, 11, W, H, 36)
    return lz.sprite(contorno=0.45)


def taller_taa(f=1):
    lz = base(14220, "ocre", "pizarra", 74, TI)
    lz.sumar_luz(lz.desenfocar(lz.elipse(79, 6, 3, 2), 2), VENTANA[1], 0.8)
    buhardilla(lz, 58, 1, "pizarra")
    # el portalón, con la fragua dentro
    lz.sombrear(arco(lz, 42, 109, 40, 41), PIEDRA[2:], 2.4, LUZ)
    h = arco(lz, 42, 109, 33, 37)
    lz.pintar(h, rampa(["#1c0e10", "#3c1a14", "#7a3418", "#c0601e"], np.clip((lz.y - 74) / 38 + (lz.ruido(5, 2, semilla=2) - 0.5) * 0.3, 0, 1)))
    lz.sombrear(rect(lz, 28, 96, 44, 109) * h, PIEDRA[1:], 2.0, LUZ); fu = lz.elipse(36, 96, 6, 5) * (lz.y > 88 + np.sin(lz.x * 1.6) * 2)
    lz.pintar(fu, "#fff0b0"); lz.sumar_luz(lz.desenfocar(fu, 5) * h, "#f08a26", 1.0)
    lz.sombrear(np.clip(rect(lz, 47, 97, 57, 100) + rect(lz, 50, 100, 54, 109), 0, 1) * h, "#24222c #4a4856 #7a788a".split(), 1.0, LUZ)      # el yunque
    for x in (32, 38, 44, 50):
        raya(lz, [(x, 74), (x, 80 + x % 3)], 0.9, "#0c080a", h)
    lz.sombrear(rect(lz, 20, 108.6, 64, AL), PIEDRA[2:], 1.2, LUZ)
    ventana(lz, 80, 94, 1, "pizarra", 14, 14)
    # faroles: colgados del alero, en el suelo y uno enorme de cartel
    raya(lz, [(64, 66), (94, 66)], 1.0, "#1c1a22")
    for k, x in enumerate((68, 76, 84, 92)):
        farolillo(lz, x, 69, 1 if k % 2 == 0 else 0)
    g = lz.poligono([(95, 88), (110, 88), (108, 106), (97, 106)])
    lz.sombrear(g, VENTANA[1:], 4.0, LUZ); lz.sumar_luz(lz.desenfocar(g, 4), VENTANA[1], 0.6)
    for x in (95.4, 102.5, 109.6):
        raya(lz, [(x, 88), (102.5 + (x - 102.5) * 0.78, 106)], 1.0, COBRE[1])
    lz.sombrear(lz.poligono([(92.5, 89), (112, 89), (102.5, 79)]), COBRE, 2.0, LUZ); lz.sombrear(rect(lz, 95, 105.4, 110, 109), COBRE, 1.4, LUZ); nieve_en(lz, 97, 108, 84.6, 2.4, 4)
    farolillo(lz, 8, 101, 1); farolillo(lz, 15, 103, 0)
    raya(lz, [(4, 111), (12, 66)], 1.4, COBRE[2]); raya(lz, [(12, 66), (16, 68), (15, 71)], 1.0, COBRE[3])          # la pértiga
    al_pie(lz, 12, hueco=42)
    return lz.sprite(contorno=0.45)


# ---- LAS COSAS DE LA CALLE ----
def pie_nieve(lz, cx, base_, r):
    lz.sombrear(np.clip(lz.elipse(cx, base_ - 1, r, 2.4), 0, 1), NIEVE[1:], 1.4, LUZ)


def hojas(f):
    """El tendedero de páginas: la ciudad seca al aire lo que escribe"""
    lz = Lienzo(72, 44, s=4, semilla=14301)
    for x in (5, 67):
        lz.sombrear(rect(lz, x - 1.4, 6, x + 1.4, 42), MADERA[1:], 1.2, LUZ); lz.sombrear(lz.circulo(x, 5.4, 2.2), COBRE[2:], 1.0, LUZ)
        pie_nieve(lz, x, 43, 6)
    for y, k0 in ((9, 0), (24, 3)):
        c = lz.curva((5, y), (36, y + 6), (67, y), n=24)
        raya(lz, c, 0.6, PAPEL[1])
        for k in range(6):
            x = 9 + k * 9.6 + k0
            if (k * 5 + k0) % 7 == 3:
                continue
            hoja(lz, x, y + 1 + np.sin((x - 5) / 62 * np.pi) * 3, 7.4, 10, (k + k0) % 4 != 1, k)
    return lz.sprite(contorno=0.45)


def carro(f):
    """El carro del Archivo, cargado de libros hasta arriba"""
    lz = Lienzo(64, 46, s=4, semilla=14302)
    raya(lz, [(48, 28), (62, 35)], 1.8, MADERA[3])
    rng = np.random.default_rng(5)
    y = 25
    for fila, (x0, x1) in enumerate(((9, 47), (12, 44), (17, 39))):
        x = x0
        while x < x1 - 7:
            w = rng.uniform(8, 13); h = rng.uniform(4, 5.4)
            libro(lz, x, y, min(w, x1 - x), h, LIBROS[int(rng.integers(5))]); x += w + 0.4
        y -= 5
    nieve_en(lz, 17, 36, y + 1.4, 2.4, 3)
    caja = lz.poligono([(5, 24), (51, 24), (48, 34), (8, 34)])
    lz.sombrear(caja, MADERA[1:], 2.0, LUZ); lz.pintar(caja * (np.abs(lz.y - 29) < 0.5), MADERA[0])
    raya(lz, [(5, 24), (51, 24)], 1.2, COBRE[2])
    for x in (17, 40):
        r = np.hypot(lz.x - x, lz.y - 36)
        lz.sombrear((r < 8) * (r > 5.4) * 1.0, MADERA[1:], 1.4, LUZ)
        for a in np.arange(0, np.pi, np.pi / 4):
            raya(lz, [(x - np.cos(a) * 6, 36 - np.sin(a) * 6), (x + np.cos(a) * 6, 36 + np.sin(a) * 6)], 1.0, MADERA[3])
        lz.sombrear(lz.circulo(x, 36, 2), COBRE[1:], 1.0, LUZ)
    pie_nieve(lz, 28, 45, 24)
    return lz.sprite(contorno=0.45)


def lena(f):
    """Leña apilada, con el hacha en el tajo"""
    lz = Lienzo(48, 34, s=4, semilla=14303)
    for j in range(3):
        for i in range(4 - j):
            x, y = 7 + i * 8 + j * 4, 28 - j * 7
            lz.pintar(lz.circulo(x, y, 4.2), "#2a1a10")
            lz.sombrear(lz.circulo(x, y, 3.6), ["#5a3a20", "#96683c", "#c89a62", "#e8c898"], 1.4, LUZ)
            for r in (2.5, 1.1):
                lz.pintar(lz.circulo(x, y, r) - lz.circulo(x, y, r - 0.6), "#7a5028")
    nieve_en(lz, 10, 20, 11.4, 3.0, 2); nieve_en(lz, 20, 28, 11.6, 2.4, 3)
    lz.sombrear(rect(lz, 36, 23, 46, 32), ["#3a2616", "#6a4628", "#96683c"], 2.4, LUZ); lz.sombrear(lz.elipse(41, 23, 5, 1.8), ["#96683c", "#c89a62", "#e8c898"], 0.8, LUZ)
    raya(lz, [(40, 21), (46, 8)], 1.4, MADERA[4]); lz.sombrear(lz.poligono([(37, 17), (43, 19.4), (41.6, 23), (36, 22)]), "#4a4858 #8a889a #c8c8d8".split(), 1.0, LUZ)
    pie_nieve(lz, 22, 33, 20)
    return lz.sprite(contorno=0.45)


def barriles(f):
    """Barriles de tinta, uno abierto, y tinteros"""
    lz = Lienzo(46, 34, s=4, semilla=14304)
    barril(lz, 12, 32, 7, 18); barril(lz, 27, 33, 7, 17, ["#1a1020", "#3e0c14", "#741824", "#a82c34", "#d05450", "#ee9080"])
    nieve_en(lz, 6, 18, 14.4, 2.6, 4)
    for x, col in ((38, "#4a82b8"), (43, "#a07ac4")):
        lz.sombrear(lz.poligono([(x - 2.8, 32), (x + 2.8, 32), (x + 1.4, 26), (x - 1.4, 26)]), [NEGRO, col, "#e8f0fa"], 1.4, LUZ); lz.pintar(rect(lz, x - 1.2, 24, x + 1.2, 26), MADERA[4])
    pie_nieve(lz, 23, 33.4, 18)
    return lz.sprite(contorno=0.45)


def muneco(f):
    """Un muñeco de nieve escriba: bufanda morada, pluma en la oreja y un libro bajo el brazo"""
    lz = Lienzo(36, 46, s=4, semilla=14305)
    lz.sombrear(lz.elipse(18, 35, 12, 9.4), NIEVE[1:], 5.0, LUZ)
    raya(lz, [(8, 25), (1.6, 18)], 1.0, MADERA[2]); raya(lz, [(3.4, 20), (1, 21.4)], 0.8, MADERA[2])
    lz.sombrear(lz.elipse(18, 23, 9, 7.4), NIEVE[1:], 4.0, LUZ)
    for x in (13, 23):                                                               # las orejas de armiño
        lz.sombrear(lz.circulo(x, 6.6, 2.6), NIEVE[2:], 1.2, LUZ)
    lz.sombrear(lz.circulo(18, 12, 7.2), NIEVE[1:], 3.6, LUZ)
    for x in (15, 21):
        lz.pintar(lz.circulo(x, 11, 1.1), NEGRO)
    lz.sombrear(lz.poligono([(18, 12.6), (18, 15), (25, 14.6)]), ["#8a4418", "#d87a2a", "#f4b060"], 0.8, LUZ)
    lz.sombrear(lz.elipse(18, 18.4, 7.4, 2.2), ["#2e1a44", "#5a3480", "#7a52a6", "#a07ac4"], 1.2, LUZ); lz.sombrear(rect(lz, 11, 18, 14.4, 28), ["#2e1a44", "#5a3480", "#7a52a6", "#a07ac4"], 1.0, LUZ)
    for y in (25, 32, 37):
        lz.pintar(lz.circulo(19, y, 1.0), NEGRO)
    libro(lz, 24, 31, 8, 10, LIBROS[1], False); raya(lz, [(22, 8), (27, 1)], 1.4, PAPEL[3])
    pie_nieve(lz, 18, 44.6, 15)
    return lz.sprite(contorno=0.45)


def banco(f):
    """Un banco nevado con un libro olvidado"""
    lz = Lienzo(46, 28, s=4, semilla=14306)
    for x in (6, 37):
        lz.sombrear(rect(lz, x, 6, x + 3, 26), "#14121c #2c2a38 #4c4a5c".split(), 1.0, LUZ)
    for y in (6, 11):
        lz.sombrear(rect(lz, 3, y, 43, y + 3.4), MADERA[1:], 1.2, LUZ)
    lz.sombrear(rect(lz, 2, 17, 44, 20.6), MADERA[1:], 1.2, LUZ)
    nieve_en(lz, 3, 43, 7, 2.6, 5); nieve_en(lz, 2, 24, 18, 2.6, 6)
    libro(lz, 29, 17.4, 9, 2.8, LIBROS[0])
    pie_nieve(lz, 8, 27, 6); pie_nieve(lz, 38, 27, 6)
    return lz.sprite(contorno=0.45)


def tablon(f):
    """El tablón del Índice: doce casillas; lo clavado, medio borrado"""
    lz = Lienzo(52, 46, s=4, semilla=14307)
    for x in (7, 45):
        lz.sombrear(rect(lz, x - 1.6, 8, x + 1.6, 44), MADERA[1:], 1.2, LUZ)
    lz.sombrear(rect(lz, 3, 11, 49, 35), MADERA[1:], 1.6, LUZ); lz.pintar(rect(lz, 5, 13, 47, 33), "#3a2a4c")
    for k in range(12):
        x, y = 6.4 + (k % 6) * 6.8, 14.4 + (k // 6) * 9.4
        lz.sombrear(rect(lz, x, y, x + 5.4, y + 7.6), PAPEL, 1.0, LUZ)
        if k % 3 != 1:
            raya(lz, [(x + 1, y + 3), (x + 4.4, y + 3)], 0.6, TINTA[3]); raya(lz, [(x + 1, y + 5), (x + 3.4, y + 5)], 0.6, TINTA[3])
        lz.pintar(lz.circulo(x + 2.7, y + 0.8, 0.7), LACRE[3])
    lz.sombrear(lz.poligono([(0, 11), (26, 1), (52, 11), (52, 13), (0, 13)]), TEJA["ciruela"][1:], 1.6, LUZ)
    lz.sombrear(lz.poligono([(1, 9.6), (26, -1), (51, 9.6), (40, 8), (26, 4), (14, 7.6)]), NIEVE[2:], 1.6, LUZ)
    pie_nieve(lz, 7, 45, 6); pie_nieve(lz, 45, 45, 6)
    return lz.sprite(contorno=0.45)


def brasero(f):
    """Un brasero de cobre para calentarse las patas (y descongelar la tinta)"""
    lz = Lienzo(30, 36, s=4, semilla=14308)
    for a, b in (((8, 24), (4, 34)), ((22, 24), (26, 34)), ((15, 24), (15, 34))):
        raya(lz, [a, b], 1.8, "#2a2632")
    lz.sombrear(np.clip(lz.elipse(15, 19, 11, 8.4) * (lz.y > 18), 0, 1), COBRE[:5], 3.0, LUZ); lz.sombrear(lz.elipse(15, 18.4, 11.4, 2.6), COBRE[1:], 1.0, LUZ)
    lz.pintar(lz.elipse(15, 18.2, 9.4, 1.8), "#7a2c10")
    r = lz.ruido(3, 2, semilla=2)
    fu = lz.poligono([(6.4, 18.6), (9, 10), (11, 14), (15, 2), (18.4, 12), (21, 8), (23.6, 18.6)]) * (r > 0.2)
    lz.pintar(fu, rampa(["#ffe9a0", "#fbc04c", "#ee7a26", "#b8401c"], np.clip((18 - lz.y) / 15 + (r - 0.5) * 0.3, 0, 1)))
    lz.sumar_luz(lz.desenfocar(fu, 2.4), "#f08a26", 0.6)
    pie_nieve(lz, 15, 35, 9)
    return lz.sprite(contorno=0.35)


def monton(f):
    """Un montón de nieve con la pala clavada"""
    lz = Lienzo(48, 32, s=4, semilla=14309)
    raya(lz, [(33, 18), (39, 2)], 1.6, MADERA[4]); raya(lz, [(36, 2), (42, 3.4)], 1.8, MADERA[3])
    r = lz.ruido(6, 3, semilla=7)
    for cx, cy, rx, ry in ((15, 26, 13, 13), (31, 27, 13, 10), (23, 24, 11, 16)):
        lz.sombrear(((lz.x - cx) ** 2 / rx ** 2 + (lz.y - cy) ** 2 / ry ** 2 + (r - 0.5) * 0.3 < 1) * (lz.y < 30.6) * 1.0, NIEVE[1:], 5.0, LUZ)
    return lz.sprite(contorno=0.4)


CASAS = {n: (globals()[n], 2) for n in ("casa_chapa", "casa_daftari", "casa_karatasi", "casa_darubini", "casa_mlinzi", "casa_kurasa",
                                        "casa_muhuri", "casa_wimbo", "casa_alta", "casa_torreta")}
CASAS.update({"casa_kalamu": (lambda f: casa_kalamu(), 1), "taller_taa": (lambda f: taller_taa(), 1)})
COSAS = {n: (globals()[n], 1) for n in ("hojas", "carro", "lena", "barriles", "muneco", "banco", "tablon", "brasero", "monton")}

if __name__ == "__main__":
    from PIL import Image
    todo = {**CASAS, **COSAS}
    for n in sys.argv[1:] or todo:
        fn, cuantos = todo[n]
        Image.fromarray(np.concatenate([fn(f) for f in range(cuantos)], axis=1), "RGBA").save(os.path.join(SALIDA, n + ".png"))
    print("Pintado en", SALIDA)
