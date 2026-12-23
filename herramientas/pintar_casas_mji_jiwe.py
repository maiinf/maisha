"""LAS CASAS DE MJI-JIWE, una por oficio, y LAS COSAS DE SUS CALLES (Asterhaul).

    python3 herramientas/pintar_casas_mji_jiwe.py [nombres]

Genera en arte/mundos/asterhaul/mji_jiwe/ (cada casa, 2 fotogramas: 0 fría, su artesano está en gris · 1 encendida: ya
tiene pulso):
  casa_jabali.png    el cantero de bloque grande: la cabria con un bloque colgado, cuñas y otro bloque a medio partir
  casa_kokoto.png    el de la grava: montones ordenados por tamaño, la criba y la cuenta apuntada a rayas en la pared
  casa_tofali.png    los sillares: la fachada mejor encajada de la ciudad, el bloque perfecto en su pedestal y la plomada
  casa_cheche.png    la herrería de lo pequeño: la fragua a la vista, herraduras en el dintel, clavos y su yunque
  casa_makaa.png     la carbonera: la carbonera de cúpula, el montón de carbón, los sacos con tres nudos y todo tiznado
  casa_bati.png      el hojalatero: veletas, faroles de hojalata y la estrella (diez puntas; encendida, las doce)
  casa_mlio.png      el afinador: un diapasón enorme en el tejado, otros de todos los tamaños y la trompetilla
  casa_sauti.png     la que canta la hora: su balcón, seis tubos de órgano (uno por horno) y las notas en la pared
  casa.png           (vecindario) casita de tejado bajo con su huerto de cristales
  casa_doble.png     (vecindario) dos pisos y escalera de piedra por fuera
  taller_mwamba.png  el taller de Mwamba en la ciudad: portalón, mazas, la vagoneta de bloques (1 fotograma)
  gran_forja.png     LA GRAN FORJA DE MHUNZI: el portal de ámbar, la boca del fuego, dos torres-horno y el fuelle (1 fot.)
Y lo de las calles: farola, carretilla, lingotes, banco, cristales, pila (de templar), mandiles, barriles y carbon.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pintor import Lienzo, rampa  # noqa: E402
from pintar_desfiladero import LUZ, BASALTO, AMBAR, HIERRO, MADERA  # noqa: E402
from pintar_mji_jiwe import SALIDA, COBRE, CUERO, LONA, _yunque  # noqa: E402
from pintar_casas_jioni import rect, raya, arco  # noqa: E402

AN, AL = 116, 108                                   # la casa
MX0, MX1, ALERO, PICO = 16, 100, 58, 20             # muro, alero y cumbre (los mismos números que en edificios_hd2d.gd)
# la piedra de cada casa (junta, sombra … luz)
PIEDRA = {"arena": ["#2c1c18", "#5a4032", "#80604a", "#a48264", "#c4a482", "#e0c6a2"],
          "gris": ["#201c26", "#423e4a", "#605c68", "#827e88", "#a4a0a8", "#c8c4c8"],
          "rosa": ["#2c181a", "#5c3836", "#825450", "#a6746a", "#c69888", "#e2bca8"],
          "ocre": ["#2c1c10", "#60421e", "#88642e", "#ae8844", "#ccaa66", "#e8cc90"],
          "tizne": ["#121016", "#26222a", "#3a343c", "#524a50", "#6e6466", "#8e8280"],
          "clara": ["#32242a", "#74585a", "#a07e78", "#c6a294", "#e2c4ac", "#f6e2c6"]}
TECHO = {"cobre": ["#2a1208", "#54280f", "#80431c", "#a8622e", "#ca8648", "#ecb478"],
         "patina": ["#0c2424", "#1a3e3c", "#2c5c56", "#487e74", "#6ca296", "#9cc8b8"],
         "pizarra": ["#14161f", "#252a38", "#3a4154", "#545d74", "#747e96", "#9aa4b8"],
         "teja": ["#30100c", "#5c2216", "#863824", "#aa5636", "#ca7c52", "#e8a87a"],
         "carbon": ["#0e0c12", "#1c1a22", "#2e2a34", "#444048", "#5e5a60", "#7e787c"],
         "ciruela": ["#1e101e", "#382036", "#54324e", "#724a68", "#926a84", "#b48ea4"]}
FRIO = ["#121018", "#1e1c28", "#2e2c3a", "#454354"]
CARBON = ["#08070a", "#141218", "#24222a", "#3a3842", "#5c5a68"]
ROJO = ["#3e0e10", "#741c1a", "#a83426", "#d45c3c"]
HOJALATA = ["#2c3038", "#5a626e", "#8a94a0", "#b8c2ca", "#e4ecf0"]
SACO = ["#4a3822", "#7a6038", "#a88a58", "#d0b480"]
NEGRO = "#0e0a0e"


def poli(lz, *p):
    return lz.poligono(list(p))


def fuego(lz, m, x, y, r=8):
    """Lo de dentro de una forja encendida, con su resplandor"""
    lz.pintar(m, rampa(AMBAR, np.clip(1.05 - np.hypot(lz.x - x, (lz.y - y) * 1.2) / r * 0.7 + (lz.ruido(2.4, 2, semilla=31) - 0.5) * 0.6, 0, 1)))
    lz.sumar_luz(lz.desenfocar(m, 3), AMBAR[2], 0.6)


def vidrio(lz, h, f):
    if f:
        lz.pintar(h, rampa(AMBAR[2:], np.clip(0.55 + (lz.ruido(4, 2, semilla=3) - 0.5) * 0.7, 0, 1)))
        lz.sumar_luz(lz.desenfocar(h, 2.6), AMBAR[2], 0.42)
    else:
        lz.pintar(h, rampa(FRIO, np.clip(0.35 + (lz.ruido(5, 2, semilla=4) - 0.5) * 0.8, 0, 1)))
        lz.pintar(h * (((lz.x + lz.y * 0.8) % 9) < 1.4), "#66647a", 0.6)


def bloques(lz, m, semilla, tono, alto=9.0, largo=15.0, torcido=1.6):
    """Mampostería: hiladas de bloques desiguales, redondeados, cada uno con su luz arriba y su sombra abajo"""
    p = PIEDRA[tono]
    x = lz.x + (lz.ruido(9, 2, semilla=semilla) - 0.5) * torcido * 2
    y = lz.y + (lz.ruido(12, 2, semilla=semilla + 1) - 0.5) * torcido * 2
    fila = np.floor(y / alto)
    ancho = largo * (0.8 + 0.4 * ((np.sin(fila * 7.3 + semilla) * 91.7) % 1))
    u = x + ((np.sin(fila * 12.9 + semilla) * 43758.5) % 1) * ancho
    col = np.floor(u / ancho)
    fx, fy = u % ancho, y % alto
    tono_b = (np.sin(fila * 12.9 + col * 78.2 + semilla) * 43758.5) % 1
    v = 0.56 + (tono_b - 0.5) * 0.3 + (0.5 - fy / alto) * 0.26 + (0.5 - fx / ancho) * 0.1 + (lz.ruido(1.6, 2, semilla=semilla + 2) - 0.5) * 0.2
    lz.pintar(m, rampa(p, np.clip(v, 0, 1)))
    d = np.minimum(np.minimum(fx, ancho - fx), np.minimum(fy, alto - fy))
    esquina = np.hypot(np.minimum(fx, ancho - fx) - 2.2, np.minimum(fy, alto - fy) - 2.2)
    junta = (d < 0.6) | ((np.minimum(fx, ancho - fx) < 2.2) & (np.minimum(fy, alto - fy) < 2.2) & (esquina > 1.9))
    lz.pintar(m * junta, p[0], 0.85)
    lz.pintar(m * (fy > 0.6) * (fy < 1.5) * (1 - junta), p[5], 0.45)


def banda(lz, x0, x1, y, g=3.0, metal=COBRE):
    """Un zuncho de metal con remaches que ciñe el muro"""
    lz.sombrear(rect(lz, x0 - 1, y, x1 + 1, y + g), metal, 1.4, LUZ)
    for x in np.arange(x0 + 3, x1, 7.0):
        lz.pintar(lz.circulo(x, y + g / 2, 0.8), metal[5]); lz.pintar(lz.circulo(x + 0.4, y + g / 2 + 0.4, 0.5), metal[1])


def tejado(lz, semilla, color, x0=6, x1=110, r0=36, r1=80, alero=ALERO, pico=PICO, metal=COBRE):
    """De lajas gruesas de piedra, con el caballete de metal y un canalón remachado"""
    p = TECHO[color]
    t = poli(lz, (x0, alero + 1), (x1, alero + 1), (r1, pico), (r0, pico))
    h, w = 6.4, 9.0
    f = np.floor((lz.y - pico) / h); fy = ((lz.y - pico) % h) / h
    u = lz.x + ((np.sin(f * 5.7 + semilla) * 91.3) % 1) * w
    fx = (u % w) / w
    tono = (np.sin(f * 12.9898 + np.floor(u / w) * 78.233 + semilla) * 43758.5453) % 1
    v = 0.5 + (tono - 0.5) * 0.34 + (fy - 0.5) * 0.2 - np.clip((lz.x - x1 + 34) / 34, 0, 1) * 0.14 + (lz.ruido(2, 2, semilla=semilla) - 0.5) * 0.12
    lz.pintar(t, rampa(p, np.clip(v, 0, 1)))
    lz.pintar(t * (fy < 0.17), p[0], 0.85)                                                     # la sombra de la laja de encima
    lz.pintar(t * (fx < 0.09), p[0], 0.7)
    lz.pintar(t * (fy > 0.8) * (fx > 0.12), p[5], 0.4)
    for (a, b) in (((r0, pico), (x0, alero)), ((r1, pico), (x1, alero))):                      # las limas
        lz.sombrear(lz.trazo([a, b], 2.4), metal[1:], 1.0, LUZ)
    lz.sombrear(rect(lz, r0 - 2, pico - 2, r1 + 2, pico + 1.8), metal, 1.4, LUZ)
    for x in np.arange(r0 + 2, r1, 8.0):
        lz.pintar(lz.circulo(x, pico - 0.2, 0.7), metal[5])
    lz.sombrear(rect(lz, x0 - 1, alero - 0.4, x1 + 1, alero + 3), metal, 1.4, LUZ)
    for x in np.arange(x0 + 5, x1, 12.0):
        lz.pintar(rect(lz, x, alero - 0.4, x + 1, alero + 3), metal[0], 0.7)


def chimenea(lz, x, f, y0=8, y1=36, w=13, tono="gris"):
    bloques(lz, rect(lz, x, y0, x + w, y1), 77 + x, tono, 5.0, 7.0, 0.6)
    lz.pintar(rect(lz, x + w * 0.65, y0, x + w, y1), NEGRO, 0.28)
    lz.sombrear(poli(lz, (x - 2, y0 + 1), (x + w + 2, y0 + 1), (x + w + 0.6, y0 - 4), (x - 0.6, y0 - 4)), COBRE, 1.6, LUZ)
    b = lz.elipse(x + w / 2, y0 - 4, w / 2 - 0.4, 1.5)
    lz.pintar(b, NEGRO)
    if f:
        lz.pintar(lz.elipse(x + w / 2, y0 - 3.7, w / 2 - 2, 0.9), AMBAR[3]); lz.sumar_luz(lz.desenfocar(b, 2.4), AMBAR[2], 0.8)


def tragaluz(lz, cx, cy, f, r=6.4):
    """El ojo de buey de cobre que asoma en el tejado"""
    lz.sombrear(poli(lz, (cx - r - 4, cy + r + 1), (cx - r - 3, cy - 2), (cx, cy - r - 6), (cx + r + 3, cy - 2), (cx + r + 4, cy + r + 1)), COBRE, 3.0, LUZ)
    lz.sombrear(lz.circulo(cx, cy, r), COBRE[:4], 1.0, LUZ)
    v = lz.circulo(cx, cy, r - 1.6); vidrio(lz, v, f)
    raya(lz, [(cx, cy - r), (cx, cy + r)], 0.8, COBRE[0], v); raya(lz, [(cx - r, cy), (cx + r, cy)], 0.8, COBRE[0], v)
    for k in range(8):
        a = k * np.pi / 4 + 0.4
        lz.pintar(lz.circulo(cx + np.cos(a) * (r - 0.7), cy + np.sin(a) * (r - 0.7), 0.55), COBRE[5])


def ventana(lz, cx, base, f, tono, ancho=14, alto=16):
    """Ventana de arco rebajado con marco de bloques, reja de hierro y alféizar"""
    lz.sombrear(arco(lz, cx, base + 1, ancho + 7, alto + 4), PIEDRA[tono][1:], 1.8, LUZ)
    for k in range(7):
        a = np.pi + k * np.pi / 6; cy = base - alto + ancho / 2
        raya(lz, [(cx + np.cos(a) * ancho / 2, cy + np.sin(a) * ancho / 2), (cx + np.cos(a) * (ancho / 2 + 4), cy + np.sin(a) * (ancho / 2 + 4))], 0.5, PIEDRA[tono][0])
    h = arco(lz, cx, base, ancho, alto)
    vidrio(lz, h, f)
    for k in range(1, 3):
        raya(lz, [(cx - ancho / 2 + k * ancho / 3, base - alto), (cx - ancho / 2 + k * ancho / 3, base)], 0.9, HIERRO[0], h)
    raya(lz, [(cx - ancho / 2, base - alto * 0.45), (cx + ancho / 2, base - alto * 0.45)], 0.9, HIERRO[0], h)
    lz.sombrear(rect(lz, cx - ancho / 2 - 4.5, base + 0.4, cx + ancho / 2 + 4.5, base + 3.4), PIEDRA[tono][2:], 1.2, LUZ)


def puerta(lz, cx, base, f, tono, color=MADERA, ancho=20, alto=28):
    """Puerta redonda de madriguera: tablones, dos flejes de hierro, aldaba de ámbar, arco de dovelas y su escalón"""
    base = base - 3
    lz.sombrear(arco(lz, cx, base, ancho + 9, alto + 5), PIEDRA[tono][1:], 2.4, LUZ)
    cy = base - alto + ancho / 2
    for k in range(10):
        a = np.pi + k * np.pi / 9
        raya(lz, [(cx + np.cos(a) * ancho / 2, cy + np.sin(a) * ancho / 2), (cx + np.cos(a) * (ancho / 2 + 5), cy + np.sin(a) * (ancho / 2 + 5))], 0.6, PIEDRA[tono][0])
    for y in (cy + 7, cy + 14):
        for lado in (-1, 1):
            raya(lz, [(cx + lado * ancho / 2, y), (cx + lado * (ancho / 2 + 4.5), y)], 0.6, PIEDRA[tono][0])
    lz.sombrear(poli(lz, (cx - 2, base - alto + 0.5), (cx + 2, base - alto + 0.5), (cx + 2.8, base - alto - 3.6), (cx - 2.8, base - alto - 3.6)), AMBAR[1:4] if f else PIEDRA[tono][2:], 1.6, LUZ)
    h = arco(lz, cx, base, ancho, alto)
    lz.sombrear(h, color, 4.0, LUZ)
    for k in range(1, 5):
        raya(lz, [(cx - ancho / 2 + k * ancho / 5, base - alto), (cx - ancho / 2 + k * ancho / 5, base)], 0.55, color[0], h, 0.9)
    for y in (base - alto * 0.62, base - alto * 0.2):
        lz.sombrear(rect(lz, cx - ancho / 2, y - 1.1, cx + ancho / 2, y + 1.1) * h, HIERRO, 0.9, LUZ)
        for k in range(4):
            lz.pintar(lz.circulo(cx - ancho / 2 + 2.6 + k * ancho / 4, y, 0.6), HIERRO[5])
    lz.sombrear(lz.circulo(cx + ancho / 2 - 4, base - alto * 0.4, 1.7), AMBAR[1:5], 0.9, LUZ)
    if f:
        v = lz.circulo(cx, base - alto * 0.8, 2.4); lz.pintar(v, AMBAR[4]); lz.sumar_luz(lz.desenfocar(v, 1.6), AMBAR[2], 0.6)
    lz.sombrear(rect(lz, cx - ancho / 2 - 7, base - 0.4, cx + ancho / 2 + 7, base + 3), PIEDRA[tono][2:], 1.4, LUZ)


def farol(lz, x, y, f, metal=COBRE):
    """Un farol colgado: una esquirla de ámbar en su jaula"""
    raya(lz, [(x - 4, y - 3), (x, y - 3), (x, y)], 0.8, HIERRO[0])
    lz.sombrear(poli(lz, (x - 3, y + 2), (x, y - 1.2), (x + 3, y + 2)), metal, 1.0, LUZ)
    c = poli(lz, (x, y + 2), (x + 2.4, y + 5), (x, y + 9), (x - 2.4, y + 5))
    lz.sombrear(c, AMBAR[2:] if f else FRIO[1:], 1.2, LUZ)
    raya(lz, [(x - 2.4, y + 2), (x - 2.4, y + 9)], 0.5, metal[1]); raya(lz, [(x + 2.4, y + 2), (x + 2.4, y + 9)], 0.5, metal[1])
    lz.pintar(rect(lz, x - 2.8, y + 8.6, x + 2.8, y + 10), metal[2])
    if f:
        lz.sumar_luz(lz.desenfocar(c, 2.8), AMBAR[3], 0.7)


def bloque(lz, x0, y0, x1, y1, tono="clara", canto=3.0):
    """Un bloque de piedra tallado: la cara de arriba clara, la del frente y el canto"""
    p = PIEDRA[tono]
    lz.sombrear(rect(lz, x0, y0 + canto, x1, y1), p[1:5], 2.4, LUZ, textura=lz.ruido(1.6, 2, semilla=int(x0 * 7 + y0)), fuerza_tex=0.2)
    lz.sombrear(poli(lz, (x0, y0 + canto), (x1, y0 + canto), (x1 - 1.6, y0), (x0 + 1.6, y0)), p[3:], 1.0, LUZ)
    raya(lz, [(x0, y0 + canto), (x1, y0 + canto)], 0.6, p[5]); raya(lz, [(x1 - 0.4, y0 + canto), (x1 - 0.4, y1)], 0.8, p[1])


def maza(lz, x, base, alto, e=1.0, cabeza=HIERRO):
    raya(lz, [(x, base), (x, base - alto)], 1.5 * e, MADERA[3]); raya(lz, [(x - 0.4, base), (x - 0.4, base - alto)], 0.5, MADERA[5])
    lz.sombrear(rect(lz, x - 4 * e, base - alto - 2.6 * e, x + 4 * e, base - alto + 2.6 * e), cabeza, 1.4, LUZ)


def saco(lz, cx, base, w=6.0, h=13.0, nudos=1):
    s = np.clip(lz.elipse(cx, base - h * 0.4, w, h * 0.42) + rect(lz, cx - w * 0.86, base - h * 0.36, cx + w * 0.86, base), 0, 1)
    lz.sombrear(s, SACO, 3.6, LUZ, textura=lz.ruido(1.2, 1, semilla=int(cx)), fuerza_tex=0.25)
    lz.sombrear(poli(lz, (cx - 2.6, base - h - 1.6), (cx + 2.6, base - h - 1.6), (cx + 1.6, base - h * 0.76), (cx - 1.6, base - h * 0.76)), SACO, 1.0, LUZ)
    for k in range(nudos):
        raya(lz, [(cx - 2.2, base - h * 0.8 - k * 1.7), (cx + 2.2, base - h * 0.8 - k * 1.7)], 0.8, ROJO[2])


def monton(lz, cx, base, w, h, colores, grano, semilla):
    """Un montón de algo suelto (grava, carbón), con sus granos"""
    r = lz.ruido(4, 2, semilla=semilla)
    m = (((lz.x - cx) / w) ** 2 + ((lz.y - base) / h) ** 2 < 0.86 + r * 0.3) * (lz.y <= base) * 1.0
    lz.sombrear(m, colores[:-1], min(w, h) * 0.6, LUZ)
    rng = np.random.default_rng(semilla)
    for _ in range(int(w * h * 1.6 / grano ** 2)):
        a, q = rng.uniform(0, np.pi), rng.uniform(0, 1) ** 0.5
        x, y = cx + np.cos(a) * w * q * 0.95, base - np.sin(a) * h * q * 0.95
        g = grano * rng.uniform(0.7, 1.2)
        lz.pintar(lz.circulo(x + 0.4, y + 0.5, g) * m, colores[0], 0.8)
        lz.sombrear(lz.circulo(x, y, g * 0.86) * m, colores[1 + int(rng.integers(2)):], g * 0.6, LUZ)


def barril(lz, cx, base, r=6.5, h=16, dentro="#243c58"):
    b = poli(lz, (cx - r * 0.84, base - h), (cx + r * 0.84, base - h), (cx + r, base - h / 2), (cx + r * 0.84, base), (cx - r * 0.84, base), (cx - r, base - h / 2))
    lz.sombrear(b, MADERA[1:], r * 0.8, LUZ, textura=((lz.x % 2.6) < 0.5) * 1.0, fuerza_tex=-0.3)
    for y in (base - h * 0.82, base - h * 0.2):
        lz.sombrear(rect(lz, cx - r, y - 1, cx + r, y + 1) * b, HIERRO, 1.0, LUZ)
    lz.sombrear(lz.elipse(cx, base - h, r * 0.84, 2), MADERA[3:], 0.8, LUZ)
    lz.pintar(lz.elipse(cx, base - h, r * 0.64, 1.3), dentro)


def diapason(lz, cx, base, alto, ab=3.0, g=1.3, metal=HIERRO):
    """Una horquilla: el mango abajo"""
    y = base - alto * 0.34
    m = np.clip(lz.trazo([(cx, base), (cx, y)], g * 1.1) + lz.trazo([(cx - ab, base - alto), (cx - ab, y - ab * 0.7), (cx - ab * 0.5, y), (cx + ab * 0.5, y), (cx + ab, y - ab * 0.7), (cx + ab, base - alto)], g), 0, 1)
    lz.sombrear(m, metal, g * 0.8, LUZ)


def herradura(lz, x, y, r=2.6, metal=HIERRO):
    d = np.hypot(lz.x - x, lz.y - y)
    m = ((np.abs(d - r) < 0.9) & ~((lz.y > y + r * 0.4) & (np.abs(lz.x - x) < r * 0.6))) * 1.0
    lz.sombrear(m, metal[1:], 0.7, LUZ)


def al_pie(lz, semilla, W=AN, H=AL):
    """La sombra del pie del muro y cuatro piedras sueltas"""
    rng = np.random.default_rng(semilla)
    for _ in range(9):
        x = rng.uniform(5, W - 5); r = rng.uniform(1.0, 2.2)
        lz.sombrear(lz.elipse(x, H - 1.2, r * 1.3, r), PIEDRA["gris"][1:5], 0.9, LUZ)


def base(semilla, tono, techo, chim, f, bajo=None, metal=COBRE):
    lz = Lienzo(AN, AL, s=4, semilla=semilla)
    chimenea(lz, chim, f)
    m = rect(lz, MX0, ALERO, MX1, AL - 1)
    bloques(lz, m * (lz.y < 80), semilla, tono, 7.0, 13.0)
    bloques(lz, m * (lz.y >= 80), semilla + 5, bajo or tono, 9.4, 17.0)
    lz.pintar(rect(lz, MX0, ALERO, MX1, ALERO + 7), NEGRO, 0.35)                                 # la sombra del alero
    for x in (MX0, MX1 - 7):                                                                   # las esquinas, de bloque entero
        for k in range(5):
            w = 9 if k % 2 else 6
            bloque(lz, x if x == MX0 else MX1 - w, ALERO + 1 + k * 10, x + w if x == MX0 else MX1, ALERO + 11 + k * 10, tono, 1.4)
    banda(lz, MX0, MX1, 79, 3.0, metal)
    lz.pintar(rect(lz, MX0, AL - 5, MX1, AL - 1), NEGRO, 0.28)
    tejado(lz, semilla, techo, metal=metal)
    return lz


def casa_jabali(f):
    lz = base(15110, "ocre", "teja", 28, f)
    tragaluz(lz, 62, 41, f)
    puerta(lz, 38, AL, f, "ocre")
    ventana(lz, 70, 98, f, "ocre", 14, 15)
    for k, x in enumerate((60, 68, 76)):                                                       # cuñas y maceta colgadas
        lz.sombrear(poli(lz, (x, 65), (x + 4, 65), (x + 2, 75)), HIERRO[1:], 1.0, LUZ)
    raya(lz, [(56, 64), (84, 64)], 1.2, MADERA[3])
    # la cabria: dos palos en punta, la polea y el bloque colgado de su cadena
    for x in (84, 113):
        raya(lz, [(99, 52), (x, AL - 1)], 2.6, MADERA[1]); raya(lz, [(98.6, 52), (x - 0.4, AL - 1)], 1.6, MADERA[4])
    raya(lz, [(90, 82), (107.4, 82)], 1.6, MADERA[2])
    lz.sombrear(lz.circulo(99, 55, 3.8), HIERRO, 1.2, LUZ); lz.pintar(lz.circulo(99, 55, 1.2), COBRE[4])
    for y in range(59, 76, 3):
        lz.pintar(lz.elipse(99, y, 0.8, 1.5), HIERRO[4 if y % 2 else 2])
    bloque(lz, 91, 76, 107, 90, "clara"); raya(lz, [(94, 76), (94, 90)], 0.9, HIERRO[1]); raya(lz, [(104, 76), (104, 90)], 0.9, HIERRO[1])
    # el bloque a medio partir, con las cuñas puestas
    bloque(lz, 1, 91, 24, AL - 1, "rosa", 4)
    raya(lz, [(13, 94), (11.6, 99), (13.6, 103), (12.4, AL - 1)], 1.0, NEGRO)
    for x in (9, 13, 17):
        lz.sombrear(poli(lz, (x - 1.4, 87), (x + 1.4, 87), (x, 94)), HIERRO[2:], 0.8, LUZ)
    maza(lz, 88, AL - 1, 15, 0.9)
    farol(lz, 54, 84, f); al_pie(lz, 1)
    return lz.sprite(contorno=0.45)


def casa_kokoto(f):
    lz = base(15120, "gris", "cobre", 76, f)
    tragaluz(lz, 48, 41, f)
    puerta(lz, 74, AL, f, "gris", ["#1c1a14", "#3c3620", "#5e5630", "#847a48", "#aaa068", "#ccc490"], 18, 25)
    ventana(lz, 36, 98, f, "gris", 15, 13)
    # la cuenta, a rayas de tiza, de cinco en cinco
    for k in range(13):
        x, y = 24 + (k % 7) * 10, 63.6 + (k // 7) * 7.4
        for j in range(4):
            raya(lz, [(x + j * 1.7, y), (x + j * 1.7 - 0.3, y + 5)], 0.6, "#f0e8dc", 1.0, 0.95)
        if k < 12 or f:
            raya(lz, [(x - 1.2, y + 4.2), (x + 6.4, y + 0.8)], 0.6, "#f0e8dc", 1.0, 0.95)
    # la criba, apoyada
    lz.sombrear(poli(lz, (92, AL - 1), (95, AL - 1), (104, 78), (101, 78)), MADERA[1:], 1.0, LUZ)
    c = poli(lz, (96, 105), (110, 107), (115, 82), (103, 80)); lz.sombrear(c, MADERA[1:], 1.6, LUZ)
    r = poli(lz, (98.4, 103), (108.6, 104.6), (112.6, 84.4), (104.6, 82.8)); lz.pintar(r, "#3a3632"); lz.pintar(r * (((lz.x + lz.y * 0.2) % 2.4 < 0.7) | (lz.y % 2.4 < 0.7)), HIERRO[4])
    # los montones, por tamaño (y las piedrecitas en fila en el escalón)
    monton(lz, 7, AL - 1, 8, 15, PIEDRA["gris"][:5], 2.6, 3)
    monton(lz, 20, AL - 1, 7, 10, PIEDRA["arena"][:5], 1.7, 4)
    monton(lz, 53, AL - 1, 8, 8, PIEDRA["rosa"][:5], 1.1, 5)
    for k in range(6 if f else 4):
        lz.sombrear(lz.circulo(65 + k * 3.4, AL - 5.4 - k * 0.1, 1.5 - k * 0.12), PIEDRA["clara"][1:], 0.8, LUZ)
    farol(lz, 92, 86, f); al_pie(lz, 2)
    return lz.sprite(contorno=0.45)


def casa_tofali(f):
    lz = base(15130, "clara", "pizarra", 28, f)
    # la fachada de sillares sin argamasa, perfectos
    m = rect(lz, MX0, ALERO + 3, MX1, AL - 1)
    fila = np.floor((lz.y - 61) / 9.2); u = lz.x + (fila % 2) * 7; q = PIEDRA["clara"]
    tono = (np.sin(fila * 12.9 + np.floor(u / 14) * 78.2) * 43758.5) % 1
    lz.pintar(m, rampa(q[2:], np.clip(0.55 + (tono - 0.5) * 0.22 - np.clip(1 - (lz.y - 61) / 7, 0, 1) * 0.4, 0, 1)))
    lz.pintar(m * (((u % 14) < 0.6) | (((lz.y - 61) % 9.2) < 0.6)), q[1], 0.8)
    lz.pintar(m * (((lz.y - 61) % 9.2 > 0.6) & ((lz.y - 61) % 9.2 < 1.4)), "#fffaf0", 0.6)
    tragaluz(lz, 62, 41, f)
    puerta(lz, 74, AL, f, "clara", ["#101c2c", "#20344c", "#345474", "#54789a", "#80a2be", "#b0cadc"])
    ventana(lz, 34, 98, f, "clara", 16, 16)
    # la escuadra, la plomada y el cartabón, colgados en orden
    lz.sombrear(np.clip(rect(lz, 46, 64, 60, 66.6) + rect(lz, 46, 64, 48.6, 76), 0, 1), COBRE[1:], 1.0, LUZ)
    raya(lz, [(94, 61), (94, 84)], 0.6, "#fffaf0"); lz.sombrear(poli(lz, (91.4, 84), (96.6, 84), (94, 91)), COBRE, 1.2, LUZ)
    lz.sombrear(np.clip(lz.trazo([(24, 76), (36, 76), (24, 64), (24, 76)], 1.6), 0, 1), MADERA[2:], 0.8, LUZ)
    # el bloque perfecto, en su pedestal
    lz.sombrear(rect(lz, 98, 99, 115, AL - 1), BASALTO[1:], 2.0, LUZ); lz.sombrear(rect(lz, 96.6, 97, 115.6, 100), BASALTO[2:], 1.2, LUZ)
    bloque(lz, 99, 83, 114, 97, "clara", 4)
    if f:                                                                                      # entregado: con su lazo
        raya(lz, [(106.5, 83), (106.5, 97)], 1.8, ROJO[3]); raya(lz, [(99, 91), (114, 91)], 1.8, ROJO[2]); lz.sombrear(lz.elipse(103.4, 82.4, 3, 1.7), ROJO[1:], 0.9, LUZ); lz.sombrear(lz.elipse(109.6, 82.4, 3, 1.7), ROJO[1:], 0.9, LUZ)
    else:
        lz.sumar_luz(lz.desenfocar(rect(lz, 100, 84, 104, 88), 1.6), "#ffffff", 0.3)
    for (x, y) in ((0.6, 96), (12.4, 96), (6.4, 84)):                                                 # la pila, cuadrada con regla
        bloque(lz, x, y, x + 11.4, y + 11.4, "arena", 2.4)
    farol(lz, 54, 82, f); al_pie(lz, 3)
    return lz.sprite(contorno=0.45)


def casa_cheche(f):
    lz = base(15140, "rosa", "carbon", 32, f, "tizne", HIERRO)
    tragaluz(lz, 64, 41, f)
    # la fragua, a la vista bajo un arco ancho
    lz.sombrear(arco(lz, 42, AL - 3, 45, 42), PIEDRA["tizne"][1:], 2.6, LUZ)
    for k in range(13):
        a = np.pi + k * np.pi / 12
        raya(lz, [(42 + np.cos(a) * 18, 86 + np.sin(a) * 18), (42 + np.cos(a) * 23, 86 + np.sin(a) * 23)], 0.6, NEGRO)
    h = arco(lz, 42, AL - 3, 36, 37)
    lz.pintar(h, rampa([NEGRO, "#1c1416", "#34221e"] if not f else ["#1e0e0a", "#5a2410", "#a04a14"], np.clip((lz.y - 68) / 40, 0, 1)))
    lz.sombrear(rect(lz, 26, 90, 43, AL - 3) * h, PIEDRA["tizne"][1:], 2.0, LUZ)
    brasa = lz.elipse(34.5, 89, 7, 5 if f else 2.6) * (lz.y > 83 + np.sin(lz.x * 1.7) * 2.2) * (lz.y < 91.4)
    if f:
        fuego(lz, brasa, 34.5, 90, 8); lz.sumar_luz(lz.desenfocar(brasa, 7) * h, AMBAR[2], 0.9)
    else:
        lz.sombrear(brasa, CARBON[1:], 1.4, LUZ)
    _yunque(lz, 52, AL - 3, 0.95)
    if f:
        herradura(lz, 52, AL - 18, 2.6, AMBAR)
    for x in (30, 36, 42, 48):                                                                  # tenazas y martillos del fondo
        raya(lz, [(x, 69), (x, 77 + x % 4)], 0.9, HIERRO[3], h)
    puerta(lz, 82, AL, f, "rosa", ROJO[:3] + ["#e08060", "#f0a080", "#f8c0a0"], 16, 24)
    # las herraduras del dintel, de mayor a menor
    for k in range(8):
        herradura(lz, 22 + k * 10, 66 + (0.8 if k % 2 else 0), 3.2 - k * 0.13, HIERRO if k % 3 else COBRE)
    # el barril de clavos y la tina
    barril(lz, 107, AL - 1, 7, 15, HIERRO[1])
    for k in range(9):
        x = 102.6 + k * 1.1; raya(lz, [(x, AL - 16), (x + (k % 3 - 1), AL - 21 - (k * 5) % 4)], 0.7, HIERRO[4 + k % 2])
    barril(lz, 7, AL - 1, 6.4, 12, "#2c5a78")
    farol(lz, 98, 70, f, HIERRO); al_pie(lz, 4)
    return lz.sprite(contorno=0.45)


def casa_makaa(f):
    lz = base(15150, "tizne", "carbon", 78, f)
    lz.sombrear(rect(lz, 58, 12, 68, 40), PIEDRA["tizne"][1:], 2.0, LUZ); lz.sombrear(rect(lz, 56.4, 9, 69.6, 13), COBRE, 1.2, LUZ)
    tejado(lz, 15150, "carbon")
    puerta(lz, 50, AL, f, "tizne", ["#1c0e08", "#40200f", "#683818", "#905426", "#b87a40", "#d8a468"])
    ventana(lz, 86, 98, f, "tizne", 11, 14)
    # la carbonera: una cúpula de barro con su boca y sus respiraderos
    d = np.clip(lz.elipse(17, 94, 18, 26) * (lz.y < 95) + rect(lz, -1, 94, 35, AL - 1), 0, 1)
    lz.sombrear(d, ["#2a1612", "#542e22", "#7c4a34", "#a26a4a", "#c49068"], 11.0, LUZ, textura=lz.ruido(3, 3, semilla=7), fuerza_tex=0.3)
    for y in (78, 88, 98):
        lz.pintar(d * (np.abs(lz.y - y - np.sin(lz.x * 0.09 + 1.2) * 1.4) < 0.5), "#2a1612", 0.75)
    for (x, y) in ((8, 82), (17, 76), (26, 82)):
        o = lz.circulo(x, y, 1.6); lz.pintar(o, NEGRO)
        if f:
            lz.pintar(lz.circulo(x, y, 1.0), AMBAR[3]); lz.sumar_luz(lz.desenfocar(o, 1.4), AMBAR[2], 0.7)
    lz.sombrear(arco(lz, 17, AL - 1, 17, 18), PIEDRA["tizne"][1:], 1.6, LUZ)
    b = arco(lz, 17, AL - 1, 12, 14); lz.pintar(b, NEGRO)
    if f:
        fuego(lz, b * (lz.y > 97 + np.sin(lz.x * 1.5) * 2), 17, AL - 2, 9)
    else:
        monton(lz, 17, AL - 1, 5, 5, CARBON, 1.4, 5)
    # el montón de carbón y los sacos, con sus tres nudos
    monton(lz, 101, AL - 1, 15, 17, CARBON, 2.3, 9)
    saco(lz, 72, AL - 1, 6.4, 16, 0 if f else 3); saco(lz, 82, AL - 1, 5.4, 12, 1)
    if f:                                                                                      # el saco abierto, por fin
        lz.pintar(lz.elipse(72, AL - 17, 3.6, 1.6), CARBON[1]); lz.sombrear(lz.circulo(71, AL - 17.6, 1.4), CARBON[1:], 0.8, LUZ); lz.sombrear(lz.circulo(73.4, AL - 17.4, 1.2), CARBON[1:], 0.8, LUZ)
    raya(lz, [(103, 92), (112, 66)], 1.6, MADERA[4]); lz.sombrear(poli(lz, (97, 90), (106, 93), (103, 101), (95, 98)), HIERRO, 1.4, LUZ)     # la pala
    raya(lz, [(109.4, 65), (114.4, 67)], 1.6, MADERA[3])
    farol(lz, 68, 84, f); al_pie(lz, 5)
    return lz.sprite(contorno=0.45)


def casa_bati(f):
    lz = base(15160, "arena", "patina", 76, f, "rosa", HIERRO)
    tragaluz(lz, 46, 42, f)
    # las veletas del caballete: un gallo, una flecha y una luna
    for x, y in ((42, 6), (58, 0)):
        raya(lz, [(x, 19), (x, y + 2)], 1.0, HIERRO[2])
    lz.sombrear(poli(lz, (35, 7), (43, 4), (49, 7), (43, 10)), HOJALATA, 1.0, LUZ); raya(lz, [(33, 4.6), (35, 7), (33, 9.4)], 1.0, HOJALATA[3])
    g = np.clip(lz.elipse(58, 5, 4, 2.6) + lz.circulo(62, 2.4, 1.8) + poli(lz, (55, 5), (50, -1), (51.6, 6.6)) + poli(lz, (63.4, 1.8), (66, 2.8), (63.4, 3.6)), 0, 1)
    lz.sombrear(g, HOJALATA[1:], 1.4, LUZ); lz.pintar(lz.circulo(62, 0.4, 0.9), ROJO[3])
    puerta(lz, 78, AL, f, "arena", ["#0e2622", "#1c4840", "#326c60", "#549484", "#80b8a6", "#b0d8c8"], 18, 25)
    ventana(lz, 32, 98, f, "arena", 13, 14)
    # la estrella: diez puntas, y las dos que faltan dibujadas con tiza (encendida, las doce)
    cx, cy = 55, 82
    lz.sombrear(lz.circulo(cx, cy, 13.6), MADERA[1:5], 2.0, LUZ, textura=((lz.x % 4.5) < 0.6) * 1.0, fuerza_tex=-0.35)
    for k in range(12):
        a = k * np.pi / 6 - np.pi / 2 + 0.0001
        punta = (cx + np.cos(a) * 12, cy + np.sin(a) * 12)
        l1, l2 = [(cx + np.cos(a + s) * 6, cy + np.sin(a + s) * 6) for s in (-0.26, 0.26)]
        if f or k not in (1, 2):
            lz.sombrear(poli(lz, (cx, cy), l1, punta, l2), HOJALATA[1:] if not f else ["#a87a30", "#d8a848", "#f4d078", "#fff2c0"], 1.0, LUZ)
        else:
            raya(lz, [l1, punta, l2], 0.7, "#fffaf0")
    lz.sombrear(lz.circulo(cx, cy, 3), AMBAR[1:] if f else HOJALATA[1:4], 1.2, LUZ)
    if f:
        lz.sumar_luz(lz.desenfocar(lz.circulo(cx, cy, 9), 4), AMBAR[3], 0.4)
    # los faroles de hojalata, de muestra
    raya(lz, [(20, 65), (42, 65)], 1.0, HIERRO[1])
    for k, x in enumerate((26, 36)):
        farol(lz, x, 68, f, HOJALATA + ["#ffffff"])
    farol(lz, 95, 66, f, HOJALATA + ["#ffffff"])
    # la mesa de cortar, con la chapa y las tijeras; planchas y embudos
    for x in (91, 111):
        lz.sombrear(rect(lz, x, 95, x + 2.6, AL - 1), MADERA[1:], 0.9, LUZ)
    lz.sombrear(rect(lz, 88.6, 92, 115.4, 95.6), MADERA[2:], 1.2, LUZ)
    lz.sombrear(poli(lz, (91, 92), (108, 92), (110, 88), (94, 87)), HOJALATA[1:], 1.6, LUZ); raya(lz, [(98, 90.8), (103, 87.8)], 0.7, "#fffaf0")
    raya(lz, [(105, 90), (113, 85)], 1.2, HIERRO[4]); raya(lz, [(106, 86.6), (113, 90)], 1.2, HIERRO[3])
    for k in range(3):
        lz.sombrear(poli(lz, (1 + k * 4, AL - 1), (9 + k * 4, AL - 1), (12 + k * 3, 82 + k * 5), (5 + k * 3, 81 + k * 5)), HOJALATA[k % 2:], 3.0, LUZ)
    lz.sombrear(poli(lz, (96, AL - 9), (108, AL - 9), (103.6, AL - 4), (103.2, AL - 1), (100.8, AL - 1), (100.4, AL - 4)), HOJALATA, 1.8, LUZ)
    al_pie(lz, 6)
    return lz.sprite(contorno=0.45)


def onda(lz, cx, cy, r, color):
    for k in (1.0, 1.7):
        d = np.hypot(lz.x - cx, lz.y - cy)
        lz.pintar((np.abs(d - r * k) < 0.55) * (np.abs(lz.y - cy) < r * k * 0.6) * 1.0, color, 0.9)


def casa_mlio(f):
    lz = base(15170, "ocre", "ciruela", 26, f, "gris")
    # el diapasón del caballete
    diapason(lz, 60, 22, 24, 5.5, 2.6, AMBAR if f else HIERRO); lz.sombrear(rect(lz, 54, 18, 66, 22.6), COBRE, 1.2, LUZ)
    if f:
        lz.sumar_luz(lz.desenfocar(rect(lz, 53, 0, 67, 14), 3), AMBAR[2], 0.35)
    tragaluz(lz, 58, 42, f)
    puerta(lz, 40, AL, f, "ocre", ["#22121e", "#46263c", "#6c405c", "#92607e", "#b888a2", "#d8b0c4"])
    ventana(lz, 80, 98, f, "ocre", 15, 15)
    # los diapasones, colgados por tamaños, y el rótulo de la oreja
    raya(lz, [(56, 64), (96, 64)], 1.4, MADERA[3])
    for k, h in enumerate((9, 10.5, 12, 13.5, 15)):
        x = 60 + k * 8
        raya(lz, [(x, 64), (x, 66)], 0.5, HIERRO[1])
        y = 65.6
        m = np.clip(lz.trazo([(x, y), (x, y + h * 0.34)], 1.4) + lz.trazo([(x - 1.9, y + h), (x - 1.9, y + h * 0.42), (x + 1.9, y + h * 0.42), (x + 1.9, y + h)], 1.1), 0, 1)
        lz.sombrear(m, HIERRO[1:] if k % 2 else COBRE[1:], 0.8, LUZ)
    # la trompetilla, enorme, sobre su trípode
    for x in (97, 104, 111):
        raya(lz, [(104, 90), (x, AL - 1)], 1.3, MADERA[3])
    lz.sombrear(poli(lz, (97, 88), (99, 91), (113, 84), (115, 70), (105, 74)), COBRE, 3.0, LUZ); lz.sombrear(lz.elipse(110.6, 77, 3.6, 8), COBRE[2:], 1.4, LUZ); lz.pintar(lz.elipse(111, 77, 2.2, 6), COBRE[0])
    lz.sombrear(lz.circulo(96.6, 90.4, 2.2), COBRE[1:], 1.0, LUZ)
    # el yunque de probar y su martillito
    _yunque(lz, 9, AL - 1, 0.95); raya(lz, [(12, 90), (19, 84)], 1.1, MADERA[4]); lz.sombrear(rect(lz, 17, 81.6, 21, 85.4), HIERRO[1:], 0.9, LUZ)
    if f:
        onda(lz, 9.5, 91, 3.4, AMBAR[4])
    farol(lz, 60, 84, f); al_pie(lz, 7)
    return lz.sprite(contorno=0.45)


def casa_sauti(f):
    lz = base(15180, "rosa", "teja", 78, f)
    puerta(lz, 34, AL, f, "rosa", ["#2e1408", "#5e2c10", "#8c4a1c", "#b8702e", "#dc9c54", "#f4c88c"], 18, 25)
    ventana(lz, 84, 100, f, "rosa", 12, 13)
    # el balcón de cantar la hora: sale del tejado, con su arco, su baranda y su tornavoz de concha
    lz.sombrear(arco(lz, 56, 66, 34, 40), PIEDRA["rosa"][1:], 3.0, LUZ)
    c = arco(lz, 56, 65, 27, 36)
    for k in range(9):
        a = np.pi + (k + 0.5) * np.pi / 9
        lz.pintar(c * (np.abs(((np.arctan2(lz.y - 65, lz.x - 56) + np.pi) / (np.pi / 9)) - k - 0.5) < 0.5), rampa(AMBAR[1:5] if f else PIEDRA["arena"][1:5], np.clip(0.5 + (k % 2) * 0.22 + (lz.ruido(3, 2, semilla=2) - 0.5) * 0.2, 0, 1)))
        raya(lz, [(56, 65), (56 + np.cos(a - np.pi / 18) * 36, 65 + np.sin(a - np.pi / 18) * 36)], 0.6, COBRE[0], c, 0.7)
    if f:
        lz.sumar_luz(lz.desenfocar(c, 3), AMBAR[2], 0.35)
    for x in range(41, 74, 5):
        lz.sombrear(rect(lz, x, 58, x + 1.8, 68), COBRE[1:], 0.8, LUZ)
    lz.sombrear(rect(lz, 37, 55.6, 75, 58.6), COBRE[1:], 1.2, LUZ)
    lz.sombrear(poli(lz, (35, 67), (77, 67), (72, 73), (40, 73)), PIEDRA["rosa"][1:], 1.8, LUZ)
    # los seis tubos, uno por horno
    for k in range(6):
        x, h = 91 + k * 4.1, 22 + k * 6
        lz.sombrear(rect(lz, x, AL - 5 - h, x + 3.4, AL - 5), COBRE[1:], 1.4, LUZ)
        lz.pintar(rect(lz, x + 0.8, AL - 15, x + 2.6, AL - 12.6), NEGRO); lz.sombrear(lz.elipse(x + 1.7, AL - 5 - h, 1.7, 0.9), COBRE[3:], 0.6, LUZ)
        if f:
            lz.pintar(rect(lz, x + 1, AL - 14.6, x + 2.4, AL - 13), AMBAR[4])
    lz.sombrear(rect(lz, 89.6, AL - 6, 115.8, AL - 1), MADERA[1:], 1.4, LUZ)
    # las notas, pintadas: se callan cuando no hay pulso
    for k, (x, y) in enumerate(((50, 90), (58, 86), (66, 91), (56, 99), (65, 101))[:5 if f else 1]):
        col = [AMBAR[4], "#ffffff", "#f0a080"][k % 3]
        lz.pintar(lz.elipse(x, y, 2.4, 1.8), col); raya(lz, [(x + 2, y), (x + 2, y - 7.6)], 1.0, col); raya(lz, lz.curva((x + 2, y - 7.6), (x + 5, y - 6), (x + 4.4, y - 3.4)), 1.0, col)
    # la campana de mano y su banqueta
    lz.sombrear(rect(lz, 3, 97, 17, 100), MADERA[2:], 1.0, LUZ)
    for x in (4, 13.4):
        lz.sombrear(rect(lz, x, 100, x + 2.4, AL - 1), MADERA[1:], 0.8, LUZ)
    lz.sombrear(np.clip(lz.elipse(10, 91, 4, 5) * (lz.y < 93) + poli(lz, (6, 92), (14, 92), (15.6, 97), (4.4, 97)), 0, 1), COBRE[1:], 2.4, LUZ); raya(lz, [(10, 86), (10, 82)], 1.6, MADERA[3])
    farol(lz, 22, 68, f); al_pie(lz, 8)
    return lz.sprite(contorno=0.45)


def cristal(lz, x, base, h, w, f=1, giro=0.0):
    """Una aguja de ámbar"""
    p = poli(lz, (x - w, base), (x + w, base), (x + w * 0.8 + giro, base - h * 0.7), (x + giro * 1.3, base - h), (x - w * 0.8 + giro, base - h * 0.72))
    lz.sombrear(p, AMBAR[1:5] if f else ["#3a2418", "#5c3c26", "#7e5a3c", "#a48060"], w, LUZ)
    raya(lz, [(x - w * 0.2, base), (x - w * 0.1 + giro, base - h * 0.72), (x + giro * 1.3, base - h)], 0.6, AMBAR[5] if f else "#c4a484", p)
    if f:
        lz.sumar_luz(lz.desenfocar(p, 2.4), AMBAR[2], 0.4)


def casa(f):
    """(vecindario) casita baja: puerta, ventana, su leñera de piedra y un huerto de cristales"""
    W, H = 96, 92
    lz = Lienzo(W, H, s=4, semilla=15190)
    chimenea(lz, 60, f, 8, 32, 11, "arena")
    m = rect(lz, 12, 50, 82, H - 1); bloques(lz, m, 15190, "arena", 8.4, 15.0)
    lz.pintar(rect(lz, 12, 50, 82, 56), NEGRO, 0.35); banda(lz, 12, 82, 68, 2.6)
    tejado(lz, 15190, "cobre", 4, 90, 28, 66, 50, 19)
    puerta(lz, 32, H, f, "arena", MADERA, 17, 23)
    ventana(lz, 62, 84, f, "arena", 12, 13)
    lz.sombrear(rect(lz, 74, H - 7, 95, H - 1), PIEDRA["gris"][1:], 2.0, LUZ)
    for x, h, g in ((78, 11, -1.6), (84, 17, 0.4), (90, 12, 1.8)):
        cristal(lz, x, H - 6, h, 2.6, f, g)
    barril(lz, 6.6, H - 1, 5.6, 12)
    farol(lz, 49, 72, f); al_pie(lz, 9, W, H)
    return lz.sprite(contorno=0.45)


def casa_doble(f):
    """(vecindario) dos pisos, con la escalera de piedra por fuera y ropa de faena a secar"""
    W, H = 108, 132
    lz = Lienzo(W, H, s=4, semilla=15200)
    chimenea(lz, 28, f, 8, 36, 12)
    m = rect(lz, 14, 54, 82, H - 1); bloques(lz, m * (lz.y < 92), 15200, "clara", 7.0, 13.0); bloques(lz, m * (lz.y >= 92), 15205, "gris", 9.0, 17.0)
    lz.pintar(rect(lz, 14, 54, 82, 61), NEGRO, 0.35); banda(lz, 14, 82, 91, 3.0, HIERRO)
    tejado(lz, 15200, "pizarra", 5, 91, 30, 66, 54, 18, HIERRO)
    tragaluz(lz, 56, 39, f, 5.6)
    ventana(lz, 34, 84, f, "clara", 12, 15)
    puerta(lz, 32, H, f, "gris", MADERA, 18, 25)
    ventana(lz, 60, 122, f, "gris", 12, 14)
    lz.sombrear(arco(lz, 69, 91, 18, 26), PIEDRA["clara"][1:], 1.8, LUZ)                              # la puerta de arriba
    p = arco(lz, 69, 91, 12, 21); lz.sombrear(p, ["#101c2c", "#20344c", "#345474", "#54789a"], 3.0, LUZ); raya(lz, [(69, 70), (69, 91)], 0.6, NEGRO, p)
    for k in range(6):                                                                          # los peldaños
        x = 78 + k * 5
        bloques(lz, rect(lz, x, 94 + k * 6, x + 5.4, H - 1), 40 + k, "gris", 6.0, 9.0, 0.5)
        lz.sombrear(rect(lz, x - 1, 92 + k * 6, x + 6, 95 + k * 6), PIEDRA["arena"][2:], 1.0, LUZ)
    lz.sombrear(rect(lz, 60, 91, 84, 94.6), PIEDRA["clara"][2:], 1.2, LUZ)
    raya(lz, [(79, 78), (106, 109)], 1.4, HIERRO[2])
    for k in range(5):
        raya(lz, [(81 + k * 6, 80.4 + k * 6.9), (81 + k * 6, 96 + k * 7)], 0.9, HIERRO[2])
    farol(lz, 49, 98, f); saco(lz, 7, H - 1, 5.4, 13); al_pie(lz, 10, W, H)
    return lz.sprite(contorno=0.45)


def taller_mwamba(f=1):
    lz = base(15210, "arena", "teja", 78, 1, "ocre")
    tragaluz(lz, 46, 41, 1)
    # el portalón, con el taller dentro
    lz.sombrear(arco(lz, 44, AL - 3, 47, 44), PIEDRA["arena"][1:], 2.6, LUZ)
    h = arco(lz, 44, AL - 3, 38, 39)
    lz.pintar(h, rampa(["#1c100e", "#3a2016", "#6c3c1e", "#a4642c"], np.clip((lz.y - 68) / 40 + (lz.ruido(5, 2, semilla=2) - 0.5) * 0.3, 0, 1)))
    lz.sumar_luz(lz.desenfocar(lz.elipse(50, 88, 9, 9), 6) * h, AMBAR[2], 0.5)
    for k, x in enumerate((31, 37, 43)):                                                        # las mazas, en su estante
        raya(lz, [(x, 72), (x, 83)], 1.0, MADERA[4], h); lz.sombrear(rect(lz, x - 2, 80, x + 2, 84) * h, HIERRO, 1.0, LUZ)
    bloque(lz, 44, 88, 60, AL - 3, "clara", 4)                                                    # lo que está tallando: un damán
    lz.sombrear(np.clip(lz.elipse(52, 84, 4.6, 5.4) + lz.circulo(52, 77, 3.4) + lz.circulo(49.4, 74.4, 1.2) + lz.circulo(54.6, 74.4, 1.2), 0, 1), PIEDRA["clara"][1:], 2.4, LUZ)
    maza(lz, 30, AL - 3, 15, 0.9)
    ventana(lz, 82, 98, 1, "arena", 13, 15)
    # el letrero: una maza y un cincel cruzados
    lz.sombrear(rect(lz, 72, 62.6, 92, 77), MADERA[1:], 1.6, LUZ); raya(lz, [(76, 75), (88, 65)], 1.4, HIERRO[4]); raya(lz, [(88, 75), (77, 66)], 1.4, MADERA[5]); lz.sombrear(poli(lz, (74, 67), (78, 63.6), (80.6, 66.6), (76.6, 70)), HIERRO[1:], 1.0, LUZ)
    # la vagoneta de bloques, jubilada
    bloque(lz, 98, 82, 108, 92, "rosa", 2.6); bloque(lz, 105, 86, 114, 94, "clara", 2.4)
    lz.sombrear(poli(lz, (94, 90), (115.6, 90), (113, 101), (97, 101)), HIERRO, 2.0, LUZ)
    for x in (100, 110):
        lz.sombrear(lz.circulo(x, 103.4, 3.4), HIERRO[1:], 1.2, LUZ); lz.pintar(lz.circulo(x, 103.4, 1), COBRE[4])
    for (x, y) in ((1, 95), (10, 84)):
        bloque(lz, x, y, x + 13, AL - 1 if x == 1 else y + 11, "ocre", 3)
    farol(lz, 72, 84, 1); al_pie(lz, 11)
    return lz.sprite(contorno=0.45)


def gran_forja(f=1):
    """LA GRAN FORJA DE MHUNZI: nave de basalto y piedra clara, dos torres-horno con corona de cobre y, en medio, el
    portal de ámbar con el rescoldo que Mhunzi no deja morir"""
    W, H = 176, 152
    lz = Lienzo(W, H, s=4, semilla=15300)
    m = rect(lz, 30, 74, 146, H - 1)
    bloques(lz, m * (lz.y < 104), 15300, "clara", 8.0, 15.0); bloques(lz, m * (lz.y >= 104), 15305, "gris", 11.0, 19.0)
    lz.pintar(rect(lz, 30, 74, 146, 83), NEGRO, 0.35)
    tejado(lz, 15300, "cobre", 24, 152, 54, 122, 74, 28)
    banda(lz, 30, 146, 103, 3.6)
    # el lucernario por donde sale el humo
    lz.sombrear(rect(lz, 66, 17, 110, 32), COBRE, 2.0, LUZ)
    for k in range(6):
        h = rect(lz, 69 + k * 6.8, 20, 73.6 + k * 6.8, 30); lz.pintar(h, rampa(AMBAR[:4], np.clip((lz.y - 18) / 14, 0, 1))); lz.sumar_luz(lz.desenfocar(h, 1.6), AMBAR[2], 0.3)
    lz.sombrear(poli(lz, (61, 18), (115, 18), (102, 8), (74, 8)), TECHO["cobre"][1:], 2.4, LUZ); lz.sombrear(rect(lz, 72, 6, 104, 9), COBRE[1:], 1.0, LUZ)
    # las dos torres-horno
    for x0, x1 in ((6, 36), (140, 170)):
        c = (x0 + x1) / 2
        t = rect(lz, x0, 34, x1, H - 1); bloques(lz, t, 15310 + x0, "gris", 9.0, 13.0, 1.0)
        lz.pintar(t * np.clip((lz.x - c) / (x1 - c), 0, 1), PIEDRA["gris"][0], 0.55); lz.pintar(t * np.clip((x0 + 5 - lz.x) / 5, 0, 1), PIEDRA["gris"][5], 0.25)
        for y in (52, 84, 116):
            banda(lz, x0, x1, y, 3.4)
        lz.sombrear(poli(lz, (x0 - 4, 36), (x1 + 4, 36), (x1 + 1, 28), (x0 - 1, 28)), COBRE, 2.4, LUZ)      # la corona
        for k in range(5):
            x = x0 - 1 + k * 7
            lz.sombrear(poli(lz, (x, 29), (x + 5, 29), (x + 4, 21), (x + 1, 21)), COBRE[1:], 1.4, LUZ)
        for y in (72, 104):
            v = arco(lz, c, y + 6, 9, 14); lz.sombrear(arco(lz, c, y + 7.4, 13, 18), PIEDRA["gris"][1:], 1.2, LUZ); vidrio(lz, v, 1); raya(lz, [(c, y - 8), (c, y + 6)], 0.9, HIERRO[0], v)
        b = arco(lz, c, H - 2, 15, 17); lz.sombrear(arco(lz, c, H - 2, 20, 21), PIEDRA["tizne"][1:], 1.6, LUZ); lz.pintar(b, NEGRO)
        lz.pintar(b * ((lz.x % 3.6) < 1.2), HIERRO[2]); lz.sumar_luz(b * (lz.y > H - 9), AMBAR[1], 0.6)
    # el portal: tres arcos, uno dentro de otro, el de en medio de ámbar tallado
    lz.sombrear(arco(lz, 88, H - 3, 70, 68), PIEDRA["gris"][1:], 3.0, LUZ)
    cy = H - 3 - 68 + 35
    for k in range(17):
        a = np.pi + k * np.pi / 16
        raya(lz, [(88 + np.cos(a) * 29, cy + np.sin(a) * 29), (88 + np.cos(a) * 35, cy + np.sin(a) * 35)], 0.7, NEGRO)
    lz.sombrear(arco(lz, 88, H - 3, 59, 62), AMBAR[:5], 2.2, LUZ, textura=lz.ruido(2, 2, semilla=6), fuerza_tex=0.3)
    lz.sombrear(arco(lz, 88, H - 3, 52, 58), PIEDRA["tizne"][1:], 1.6, LUZ)
    h = arco(lz, 88, H - 3, 47, 55)
    lz.pintar(h, rampa([NEGRO, "#241210", "#4a2414", "#8a4418"], np.clip((lz.y - 96) / 56 + (lz.ruido(7, 2, semilla=5) - 0.5) * 0.3, 0, 1)))
    # dentro: la solera, el rescoldo y las herramientas a contraluz
    lz.sombrear(poli(lz, (72, H - 3), (104, H - 3), (101, 130), (75, 130)) * h, PIEDRA["tizne"][1:], 3.0, LUZ)
    fu = np.clip(lz.elipse(88, 129, 13, 9), 0, 1) * (lz.y > 122 + np.sin(lz.x * 1.1) * 3) * (lz.y < 132)
    fuego(lz, fu, 88, 130, 13); lz.sumar_luz(lz.desenfocar(fu, 10) * h, AMBAR[2], 0.9)
    lz.sombrear(poli(lz, (74, 112), (102, 112), (95, 98), (81, 98)) * h, COBRE[:4], 2.0, LUZ)                 # la campana
    for x in (68, 72, 104, 108):
        raya(lz, [(x, 104 + (x % 3)), (x, 120)], 1.1, NEGRO, h)
    # la clave: la estrella de doce puntas
    for k in range(12):
        a = k * np.pi / 6
        lz.sombrear(poli(lz, (88 + np.cos(a - 0.3) * 3.4, 86 + np.sin(a - 0.3) * 3.4), (88 + np.cos(a) * 9, 86 + np.sin(a) * 9), (88 + np.cos(a + 0.3) * 3.4, 86 + np.sin(a + 0.3) * 3.4)), AMBAR[2:], 1.0, LUZ)
    lz.sombrear(lz.circulo(88, 86, 4), AMBAR[1:], 1.6, LUZ)
    # ventanas, el yunque de Mhunzi, el fuelle, la pila y las barras
    for x in (45, 131):
        ventana(lz, x, 126, 1, "gris", 9, 15)
    lz.sombrear(rect(lz, 56, H - 4, 120, H - 1), PIEDRA["clara"][2:], 1.2, LUZ)
    _yunque(lz, 48, H - 1, 1.3)
    fl = poli(lz, (118, 139), (134, 131), (134, H - 3), (118, 145)); lz.sombrear(fl, CUERO, 4.0, LUZ, textura=((lz.x % 3.4) < 0.8) * 1.0, fuerza_tex=-0.5)
    raya(lz, [(134, 129), (134, H - 1)], 2.2, MADERA[4]); raya(lz, [(110, 142), (119, 142)], 1.8, HIERRO[3]); raya(lz, [(134, 131), (139, 126)], 1.4, MADERA[5])
    al_pie(lz, 12, W, H)
    return lz.sprite(contorno=0.45)


# ---- LAS COSAS DE LA CALLE ----
def farola(f):
    """Una farola de hierro con una esquirla de ámbar. 0 apagada · 1 encendida"""
    lz = Lienzo(24, 56, s=5, semilla=15401)
    lz.sombrear(rect(lz, 6, 50, 18, 55), BASALTO[1:], 1.6, LUZ); lz.sombrear(rect(lz, 8, 46, 16, 50.6), BASALTO[2:], 1.4, LUZ)
    lz.sombrear(rect(lz, 10.6, 18, 13.4, 47), HIERRO, 1.2, LUZ)
    for y in (24, 38):
        lz.sombrear(rect(lz, 9.4, y, 14.6, y + 2), COBRE[1:], 0.9, LUZ)
    lz.sombrear(poli(lz, (4.6, 6), (12, 0), (19.4, 6)), COBRE[1:], 1.4, LUZ); lz.sombrear(rect(lz, 6, 16.6, 18, 19), COBRE[1:], 1.0, LUZ)
    c = poli(lz, (12, 5.6), (16, 10), (14.6, 16.6), (9.4, 16.6), (8, 10)); lz.sombrear(c, AMBAR[2:] if f else FRIO[1:] + ["#6a687c"], 2.0, LUZ)
    for x in (6.4, 17.6):
        raya(lz, [(x, 6), (x, 17)], 0.9, HIERRO[1])
    if f:
        lz.sumar_luz(lz.desenfocar(c, 3), AMBAR[3], 0.7)
    return lz.sprite(contorno=0.4)


def carretilla(f):
    """Una carretilla con piedra y carbón"""
    lz = Lienzo(52, 34, s=4, semilla=15402)
    bloque(lz, 14, 7, 26, 17, "clara", 3); bloque(lz, 23, 10, 34, 18, "rosa", 2.6); monton(lz, 33, 18, 7, 6, CARBON, 1.6, 3)
    raya(lz, [(34, 20), (51, 13)], 2.0, MADERA[4])
    lz.sombrear(poli(lz, (8, 16), (42, 16), (37, 26), (14, 26)), MADERA[1:], 2.0, LUZ, textura=((lz.y % 4) < 0.6) * 1.0, fuerza_tex=-0.4)
    raya(lz, [(8, 16), (42, 16)], 1.6, HIERRO[2]); raya(lz, [(34, 25), (38, 33)], 1.8, MADERA[3])
    lz.sombrear(lz.circulo(12, 27, 6), HIERRO, 1.8, LUZ); lz.sombrear(lz.circulo(12, 27, 4), MADERA[2:], 1.4, LUZ); lz.pintar(lz.circulo(12, 27, 1.2), HIERRO[4])
    return lz.sprite(contorno=0.45)


def lingotes(f):
    """Una pila de lingotes: cobre, hierro y uno de ámbar fundido"""
    lz = Lienzo(48, 30, s=4, semilla=15403)
    lz.sombrear(rect(lz, 2, 25, 46, 29), MADERA[1:], 1.2, LUZ)
    k = 0
    for fila, n in enumerate((4, 3, 2)):
        for i in range(n):
            x, y = 4 + i * 10.4 + fila * 5.2, 25 - fila * 6.4
            lz.sombrear(poli(lz, (x, y), (x + 9.6, y), (x + 8, y - 6), (x + 1.6, y - 6)), [COBRE[1:], HIERRO[1:], COBRE[1:], AMBAR[1:]][k % 4], 1.8, LUZ)
            raya(lz, [(x + 2.4, y - 5), (x + 7.4, y - 5)], 0.7, "#ffe9c0", 1.0, 0.7); k += 1
    return lz.sprite(contorno=0.45)


def banco(f):
    """Un banco de piedra con un mandil y una taza olvidados"""
    lz = Lienzo(46, 24, s=4, semilla=15404)
    for x in (5, 33):
        bloque(lz, x, 12, x + 8, 23, "gris", 1)
    lz.sombrear(rect(lz, 1, 8, 45, 14), PIEDRA["clara"][1:], 1.8, LUZ, textura=lz.ruido(2, 2, semilla=4), fuerza_tex=0.2)
    lz.sombrear(poli(lz, (8, 7.4), (20, 7.4), (21, 18), (9, 17)), CUERO[1:], 1.6, LUZ); raya(lz, [(9, 10), (20, 10)], 0.6, CUERO[0])
    lz.sombrear(rect(lz, 33, 3, 38, 8.4), COBRE[1:], 1.2, LUZ); raya(lz, [(38, 4.6), (40, 5), (39.6, 7), (38, 7)], 0.8, COBRE[3])
    return lz.sprite(contorno=0.45)


def cristales(f):
    """Un brote de ámbar que rompe la losa"""
    lz = Lienzo(38, 36, s=4, semilla=15405)
    for x, h, w, g in ((9, 15, 3, -3.4), (29, 17, 3.2, 3.6), (14, 25, 3.8, -1.6), (24, 22, 3.4, 1.8), (19, 32, 4.4, 0.4)):
        cristal(lz, x, 32, h, w, 1, g)
    for x, r in ((6, 3.4), (13, 4), (22, 4.4), (31, 3.6)):
        lz.sombrear(lz.elipse(x, 33, r, 2.6), PIEDRA["gris"][1:5], 1.4, LUZ)
    return lz.sprite(contorno=0.4)


def pila(f):
    """La pila de templar: agua, unas tenazas y vapor"""
    lz = Lienzo(50, 32, s=4, semilla=15406)
    raya(lz, [(38, 20), (46, 3)], 1.4, HIERRO[3]); raya(lz, [(36, 20), (42, 3)], 1.4, HIERRO[4])
    lz.sombrear(poli(lz, (4, 16), (46, 16), (43, 30), (7, 30)), PIEDRA["gris"][1:], 3.0, LUZ, textura=lz.ruido(1.8, 2, semilla=3), fuerza_tex=0.25)
    lz.sombrear(lz.elipse(25, 16, 21.4, 5), PIEDRA["clara"][1:], 1.4, LUZ)
    a = lz.elipse(25, 16.2, 18.6, 3.6); lz.pintar(a, rampa(["#12283a", "#1e4660", "#3a7490", "#8cc4d4"], np.clip(0.35 + (lz.ruido(4, 2, semilla=6) - 0.5) * 1.1, 0, 1)))
    lz.pintar(lz.elipse(33, 16, 4, 1.4), AMBAR[3], 0.7)
    banda(lz, 7, 43, 23, 2.2)
    return lz.sprite(contorno=0.45)


def mandiles(f):
    """Los mandiles de cuero, tendidos después del turno"""
    lz = Lienzo(66, 40, s=4, semilla=15407)
    for x in (4, 62):
        lz.sombrear(rect(lz, x - 1.5, 5, x + 1.5, 39), MADERA[1:], 1.2, LUZ); lz.sombrear(rect(lz, x - 3, 3, x + 3, 6), HIERRO[1:], 1.0, LUZ)
    raya(lz, lz.curva((4, 8), (33, 13), (62, 8), n=20), 0.8, SACO[3])
    for k, (x, col) in enumerate(((9, CUERO[1:]), (22, ROJO), (35, CUERO), (48, ["#1c2c40", "#30486a", "#4c6c92", "#7c9cbc"]))):
        y = 9.4 + np.sin((x + 5 - 4) / 58 * np.pi) * 2
        m = poli(lz, (x + 1, y), (x + 9, y), (x + 9.4, y + 6), (x + 12, y + 8), (x + 12, y + 23 - k % 2 * 2), (x - 2, y + 23 - k % 2 * 2), (x - 2, y + 8), (x + 0.6, y + 6))
        lz.sombrear(m, col, 2.4, LUZ, textura=lz.ruido(3, 2, semilla=k), fuerza_tex=0.25)
        lz.sombrear(rect(lz, x + 2.4, y + 11, x + 7.6, y + 16), col[1:], 0.8, LUZ); raya(lz, [(x + 2.4, y + 11), (x + 7.6, y + 11)], 0.6, col[0])
    return lz.sprite(contorno=0.45)


def barriles(f):
    """Barriles de agua y un saco de clavos"""
    lz = Lienzo(44, 32, s=4, semilla=15408)
    barril(lz, 11, 30, 7, 18); barril(lz, 26, 31, 7, 17, "#2c5a78"); saco(lz, 38, 31, 5, 11)
    raya(lz, [(25, 14), (31, 5)], 1.2, MADERA[4])
    return lz.sprite(contorno=0.45)


def carbon(f):
    """Un montón de carbón con la pala clavada"""
    lz = Lienzo(48, 34, s=4, semilla=15409)
    raya(lz, [(30, 20), (38, 3)], 1.8, MADERA[4]); raya(lz, [(35, 2), (41, 4.6)], 1.8, MADERA[3])
    monton(lz, 21, 32, 20, 18, CARBON, 2.4, 6); monton(lz, 40, 32, 7, 6, CARBON, 1.6, 8)
    return lz.sprite(contorno=0.35)


CASAS = {n: (globals()[n], 2) for n in ("casa_jabali", "casa_kokoto", "casa_tofali", "casa_cheche", "casa_makaa", "casa_bati",
                                        "casa_mlio", "casa_sauti", "casa", "casa_doble")}
CASAS.update({"taller_mwamba": (taller_mwamba, 1), "gran_forja": (gran_forja, 1)})
COSAS = {n: (globals()[n], 1) for n in ("carretilla", "lingotes", "banco", "cristales", "pila", "mandiles", "barriles", "carbon")}
COSAS["farola"] = (farola, 2)

if __name__ == "__main__":
    from PIL import Image
    todo = {**CASAS, **COSAS}
    for n in sys.argv[1:] or todo:
        fn, cuantos = todo[n]
        Image.fromarray(np.concatenate([fn(f) for f in range(cuantos)], axis=1), "RGBA").save(os.path.join(SALIDA, n + ".png"))
    print("Pintado en", SALIDA)
