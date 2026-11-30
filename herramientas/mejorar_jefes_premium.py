"""MASTERIZACIÓN PREMIUM DE JEFES (Fase 2 HD-2D).

Re-pinta con alto supermuestreo (s=4..6), filigranas metálicas, facetas cristalinas,
runas iluminadas y texturas físicas los spritesheets de los jefes de Sigilia, Asterhaul
y El Valle del Ocaso (respetando al píxel sus dimensiones, número de fotogramas, poses,
puntos débiles y fotogramas de destello blanco), aplica un realce sutil de bisel de luz
y oclusión a los jefes artesanales de Raíz (sin tocar siluetas ni fotogramas de impacto)
y regenera todos sus mapas de normales (*_n.png) mediante herramientas/relieve.py.

Uso:
    python3 herramientas/mejorar_jefes_premium.py
"""
import os
import sys
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from pintor import Lienzo, RAIZ  # noqa: E402
import relieve  # noqa: E402

import pintar_mirador as pm  # noqa: E402
import pintar_desfiladero as pd  # noqa: E402
import pintar_canal as pc  # noqa: E402
import pintar_observatorio as po  # noqa: E402
import pintar_seccion_prohibida as psp  # noqa: E402
import pintar_aguja as pa  # noqa: E402
import pintar_fundicion as pf  # noqa: E402

LUZ = (-0.6, -0.6, 0.55)


def guardar_tira(ruta_rel, fn, n):
    ruta = os.path.join(RAIZ, ruta_rel)
    viejo = Image.open(ruta)
    w_esp, h_esp = viejo.size
    viejo.close()
    tira = np.concatenate([fn(f) for f in range(n)], axis=1)
    im = Image.fromarray(tira, "RGBA")
    assert im.size == (w_esp, h_esp), f"Tamaño inesperado en {ruta_rel}: {im.size} != {(w_esp, h_esp)}"
    im.save(ruta)
    relieve.normales(ruta)
    print(f"  [jefe premium] {ruta_rel} ({w_esp}x{h_esp}, {n} marcos) + _n.png")


# ==============================================================================
# MUNDO 4 · EL VALLE DEL OCASO
# ==============================================================================

def mondo_premium(f):
    W, H = 56, 48
    lz = Lienzo(W, H, s=5, semilla=15060 + f)
    vencido = f == 5
    blanco = f == 4
    BRONCE = pm.BRONCE
    AMBAR = pm.AMBAR
    BLANCO = pm.BLANCO
    GRIS = ["#2c2834", "#4a4654", "#6e6a78", "#9692a0", "#bebac6", "#e4e0ea"]
    VIOLETA = ["#2a0e4a", "#4a1c78", "#7a3cb0", "#a86ce0", "#d4b0f8", "#f4e8ff"]
    CRISTAL = ["#3a2a5a", "#5a4a8a", "#8a7ab8", "#c0b4e0", "#ece6fa"]
    pelo = GRIS if vencido else (BLANCO if blanco else BRONCE)
    cx, base = 28, 44

    if f in (3, 4, 5):
        cuerpo = lz.elipse(cx, base - 8.5, 16.5, 7.5)
        rosetas = ((lz.ruido(1.3, 2, semilla=15061) > 0.56) * 1.0)
        lz.sombrear(cuerpo, pelo, 6.0, LUZ, textura=rosetas, fuerza_tex=-0.38)
        vientre = lz.elipse(cx + 1, base - 5.5, 11, 3.2) * cuerpo
        lz.pintar(vientre, pelo[-1], 0.35)
        for (px, py) in ((cx - 9, base - 3), (cx + 7, base - 3)):
            lz.sombrear(lz.elipse(px, py, 3.6, 2.0), pelo[1:], 1.5, LUZ)
        cabeza = lz.elipse(cx + 15, base - 12.5, 7.4, 6.2)
        lz.sombrear(cabeza, pelo, 4.0, LUZ)
        for dx in (11.5, 19.0):
            oreja = lz.poligono([(cx + dx - 3.4, base - 16), (cx + dx + 3.4, base - 16), (cx + dx + 0.8, base - 28)])
            lz.sombrear(oreja, GRIS if vencido else AMBAR, 3.0, LUZ)
            if not vencido and not blanco:
                lz.pintar(lz.poligono([(cx + dx - 1.4, base - 17), (cx + dx + 1.4, base - 17), (cx + dx + 0.5, base - 25)]), VIOLETA[4], 0.55)
                lz.pintar(lz.trazo([(cx + dx, base - 16.5), (cx + dx + 0.7, base - 27)], 0.35), "#ffffff", 0.7)
        cola = lz.curva((cx - 15, base - 8), (cx - 22, base - 4), (cx - 26, base - 12), (cx - 24, base - 19))
        t_cola = lz.trazo(cola, 2.5, 1.5)
        lz.sombrear(t_cola, pelo[1:], 1.6, LUZ)
        lz.pintar(t_cola * (((lz.x + lz.y) % 5) < 1.2), pelo[0], 0.65)
        for dx in (16.5, 20.8):
            lz.pintar(lz.trazo([(cx + dx - 1.2, base - 13.5), (cx + dx + 1.2, base - 11.2)], 0.55), "#2a160c")
            lz.pintar(lz.trazo([(cx + dx + 1.2, base - 13.5), (cx + dx - 1.2, base - 11.2)], 0.55), "#2a160c")
        if f == 3:
            lz.sumar_luz(lz.desenfocar(cuerpo, 7), AMBAR[3], 0.85)
            for (x, y) in ((cx + 8, base - 30), (cx + 18, base - 35), (cx + 26, base - 29)):
                lz.pintar(lz.trazo([(x - 2.2, y), (x + 2.2, y)], 0.45) + lz.trazo([(x, y - 2.2), (x, y + 2.2)], 0.45), "#fff8d8")
                lz.pintar(lz.circulo(x, y, 1.1), VIOLETA[4])
        return lz.sprite(contorno=0.45)

    salta = f == 1
    zarpa = f == 2
    dy = -6 if salta else 0
    # Patas traseras y delanteras articuladas con garras de marfil
    for (x, largo, fondo) in ((cx - 10.5, 10.5, True), (cx + 5.5, 11.0, True), (cx - 5.0, 10.5, False), (cx + 11.0, 11.2, False)):
        if zarpa and x > cx + 9:
            continue
        r_pata = pelo[:5] if fondo else pelo[1:]
        if salta:
            pts_p = [(x, base - 15 + dy), (x + (3 if x > cx else -4), base - 10 + dy), (x + (7 if x > cx else -8), base - 5.5 + dy)]
        else:
            pts_p = [(x, base - 15), (x + (-1.2 if x < cx else 0.8), base - 9.5), (x, base - 14 + largo)]
        lz.sombrear(lz.trazo(pts_p, 2.4, 1.5), r_pata, 1.5, LUZ)
        px_fin, py_fin = pts_p[-1]
        lz.sombrear(lz.elipse(px_fin + 0.8, py_fin, 2.1, 1.2), r_pata, 1.0, LUZ)
        lz.pintar(lz.circulo(px_fin + 2.2, py_fin + 0.2, 0.55), "#fff6e4")

    # Torso esbelto de serval con placas de bronce en la grupa y rosetas
    cuerpo = lz.elipse(cx, base - 18 + dy, 15.5, 7.2, -8 if salta else 0)
    manchas = (lz.ruido(1.45, 2, semilla=15062) > 0.60) * 1.0
    anillos_mancha = ((lz.ruido(1.45, 2, semilla=15062) > 0.54) & (lz.ruido(1.45, 2, semilla=15062) < 0.66)) * 1.0
    lz.sombrear(cuerpo, pelo, 6.0, LUZ, textura=manchas, fuerza_tex=-0.28)
    lz.pintar(cuerpo * anillos_mancha, pelo[0], 0.45)
    lz.pintar(lz.elipse(cx + 1, base - 14.5 + dy, 11, 2.8) * cuerpo, pelo[-1], 0.35)
    # Arnés dorsal prismático
    silla = lz.poligono([(cx - 5, base - 24 + dy), (cx + 6, base - 24 + dy), (cx + 4, base - 18 + dy), (cx - 3, base - 18 + dy)]) * cuerpo
    lz.sombrear(silla, CRISTAL, 2.0, LUZ)
    lz.pintar(lz.circulo(cx + 0.5, base - 21.5 + dy, 1.4), VIOLETA[4])

    # Cola anillada con punta de cristal
    cola = lz.curva((cx - 14, base - 20 + dy), (cx - 22, base - 26 + dy), (cx - 24.5, base - 34 + dy), (cx - 20, base - 39 + dy))
    tr_cola = lz.trazo(cola, 2.5, 1.6)
    lz.sombrear(tr_cola, pelo[1:], 1.8, LUZ)
    lz.pintar(tr_cola * (((lz.y + lz.x * 0.5) % 4.5) < 1.3), pelo[0], 0.75)
    lz.sombrear(lz.elipse(cx - 20, base - 39 + dy, 2.0, 2.6, 20), VIOLETA[2:], 1.2, LUZ)

    # Cabeza, collar real y orejas prismáticas talladas
    hx, hy = cx + 14, base - 26 + dy
    cuello = lz.trazo([(cx + 9, base - 20 + dy), (hx - 1, hy + 2)], 4.2, 3.4)
    lz.sombrear(cuello, pelo[1:], 2.5, LUZ)
    collar = lz.trazo([(cx + 9.5, base - 19 + dy), (hx + 1.5, hy + 4.5)], 1.6)
    lz.sombrear(collar, AMBAR[1:], 1.2, LUZ)
    gema = lz.poligono([(hx - 3.5, hy + 5), (hx - 1, hy + 2.5), (hx + 1.5, hy + 5), (hx - 1, hy + 8.5)])
    lz.sombrear(gema, VIOLETA[2:], 1.6, LUZ)
    lz.pintar(lz.circulo(hx - 1.3, hy + 4.8, 0.7), "#ffffff")

    cabeza = lz.elipse(hx, hy, 7.2, 6.0)
    lz.sombrear(cabeza, pelo, 3.8, LUZ, textura=manchas, fuerza_tex=-0.18)
    lz.sombrear(lz.elipse(hx + 4.4, hy + 2.6, 3.4, 2.4), pelo[2:], 1.4, LUZ)
    lz.pintar(lz.circulo(hx + 7.0, hy + 1.8, 0.7), "#2a1218")

    for dx in (-3.2, 3.8):
        oreja = lz.poligono([(hx + dx - 3.6, hy - 4), (hx + dx + 3.6, hy - 4), (hx + dx + 0.6, hy - 17.5)])
        lz.sombrear(oreja, AMBAR, 3.0, LUZ)
        faceta_v = lz.poligono([(hx + dx, hy - 4.5), (hx + dx + 2.4, hy - 4.5), (hx + dx + 0.6, hy - 15.5)])
        lz.pintar(faceta_v * oreja, VIOLETA[3], 0.45)
        lz.pintar(lz.trazo([(hx + dx + 0.2, hy - 4.5), (hx + dx + 0.6, hy - 16.5)], 0.4) * oreja, "#fff8e0", 0.85)

    for dx in (0.8, 5.6):
        lz.pintar(lz.elipse(hx + dx, hy - 1.0, 1.4, 1.3), "#1a0c1e")
        lz.pintar(lz.elipse(hx + dx, hy - 1.0, 1.05, 1.0), "#ffe888")
        lz.pintar(lz.trazo([(hx + dx, hy - 1.8), (hx + dx, hy - 0.2)], 0.35), "#2a0e38")
        lz.pintar(lz.circulo(hx + dx - 0.35, hy - 1.35, 0.35), "#ffffff")

    if zarpa:
        brazo = lz.trazo([(cx + 10, base - 16), (cx + 21, base - 22.5), (cx + 25.5, base - 18)], 2.6, 1.8)
        lz.sombrear(brazo, pelo[1:], 1.6, LUZ)
        for k in range(3):
            y_g = base - 19.5 + k * 1.8
            lz.pintar(lz.trazo([(cx + 25.5, y_g), (cx + 29.5, y_g - 1.5 + k * 0.8)], 0.55), "#fff8ea")
            lz.pintar(lz.trazo([(cx + 27.0, y_g - 0.5), (cx + 30.8, y_g - 1.2 + k * 0.9)], 0.35), VIOLETA[4], 0.75)

    return lz.sprite(contorno=0.45)


def kivuli_premium(f):
    W, H = 84, 64
    lz = Lienzo(W, H, s=5, semilla=14040 + f)
    cx, cy = 42, 40
    ARENA = ["#42263a", "#683c52", "#945a6c", "#be8088", "#e2ac9e", "#fae0cc"]
    OBSIDIANA = ["#080510", "#140c24", "#261840", "#3e2864", "#5c3e8e", "#8868be"]
    GRIS = ["#26222e", "#3e3a4a", "#5c566a", "#807a8e", "#a8a2b6", "#d2cce0"]
    BRONCE = pm.BRONCE
    AMBAR = pm.AMBAR
    BLANCO = pm.BLANCO

    if f == 0:
        monton = lz.elipse(cx, cy + 12, 27, 9.5)
        lz.sombrear(monton, ARENA, 6.5, LUZ, textura=lz.ruido(1.4, 3, semilla=14041), fuerza_tex=0.28)
        cresta = lz.elipse(cx + 2, cy + 9, 13, 4.2)
        lz.sombrear(cresta, OBSIDIANA[:5], 3.0, LUZ)
        for k in range(6):
            lz.pintar(lz.trazo([(cx - 24 + k * 10, cy + 7), (cx - 26 + k * 10, cy + 2)], 0.65), ARENA[4], 0.75)
        for dx in (5.5, 11.0):
            lz.pintar(lz.circulo(cx + dx, cy + 8, 1.9), "#1a0828")
            lz.pintar(lz.circulo(cx + dx, cy + 8, 1.25), "#f0b8ff")
            lz.pintar(lz.circulo(cx + dx - 0.3, cy + 7.6, 0.45), "#ffffff")
        lz.sumar_luz(lz.desenfocar(lz.circulo(cx + 8, cy + 8, 5), 3), "#b868f0", 0.55)
        return lz.sprite(contorno=0.45)

    vencido = f == 5
    blanco = f == 4
    rampa = GRIS if vencido else (BLANCO if blanco else OBSIDIANA)

    if f in (3, 4, 5):
        cuerpo = lz.elipse(cx, cy, 24.5, 14.2)
        lz.sombrear(cuerpo, rampa, 9.0, LUZ, textura=((lz.x % 7) < 0.8) * 1.0, fuerza_tex=-0.22)
        for lado in (-1, 1):
            for k in range(4):
                x0 = cx + lado * (9 + k * 4.2)
                pts_p = [(x0, cy - 8), (x0 + lado * 6.5, cy - 18.5 - (k % 2) * 3), (x0 + lado * 10.5, cy - 13.5)]
                lz.sombrear(lz.trazo(pts_p, 1.6, 0.9), rampa[1:], 1.2, LUZ)
                lz.pintar(lz.circulo(pts_p[1][0], pts_p[1][1], 1.1), rampa[4])
            pinza = lz.elipse(cx + lado * 30.5, cy + 6, 8.5, 5.2, 28 * lado)
            lz.sombrear(pinza, rampa[1:], 3.5, LUZ)
            lz.pintar(lz.trazo([(cx + lado * 26, cy + 5), (cx + lado * 35, cy + 8)], 0.5) * pinza, rampa[0], 0.8)
        # Reloj de arena engastado en bronce en el vientre
        aro_ext = lz.elipse(cx, cy, 11.5, 10.5)
        lz.sombrear(aro_ext, BRONCE if not vencido and not blanco else rampa, 2.5, LUZ)
        vidrio = np.clip(
            lz.poligono([(cx - 7.5, cy - 7.5), (cx + 7.5, cy - 7.5), (cx + 1.4, cy), (cx - 1.4, cy)])
            + lz.poligono([(cx - 1.4, cy), (cx + 1.4, cy), (cx + 7.5, cy + 7.5), (cx - 7.5, cy + 7.5)]),
            0, 1,
        )
        lz.pintar(vidrio, "#1c0e28" if not blanco else "#ffffff")
        arena = vidrio * ((lz.y < cy - 0.8) if not vencido else (lz.y > cy + 2.8))
        lz.sombrear(arena, AMBAR[1:] if not blanco else BLANCO, 2.4, LUZ)
        lz.pintar(lz.trazo([(cx - 5.5, cy - 6.5), (cx - 1.5, cy - 1.2)], 0.45), "#ffffff", 0.65)
        marco = np.clip(
            lz.poligono([(cx - 9.5, cy - 9.2), (cx + 9.5, cy - 9.2), (cx + 9.5, cy - 7.0), (cx - 9.5, cy - 7.0)])
            + lz.poligono([(cx - 9.5, cy + 7.0), (cx + 9.5, cy + 7.0), (cx + 9.5, cy + 9.2), (cx - 9.5, cy + 9.2)]),
            0, 1,
        )
        lz.sombrear(marco, BRONCE if not vencido and not blanco else rampa, 1.8, LUZ)
        if f == 3:
            lz.sumar_luz(lz.desenfocar(vidrio, 5), AMBAR[3], 0.85)
        cola = lz.curva((cx, cy + 12), (cx + 6, cy + 22), (cx + 20, cy + 22), (cx + 29, cy + 15.5))
        lz.sombrear(lz.trazo(cola, 3.4, 1.6), rampa[1:], 1.8, LUZ)
        return lz.sprite(contorno=0.45)

    # DE PIE (1 acecha · 2 telegrafía aguijón)
    for lado in (-1, 1):
        for k in range(4):
            x0 = cx + lado * (7.5 + k * 4.2)
            rod = (x0 + lado * 8.5, cy + 7.5 + (k % 2) * 2.2)
            pie_p = (x0 + lado * 12.0, cy + 16.5 + (k % 2) * 1.2)
            lz.sombrear(lz.trazo([(x0, cy + 2), rod], 2.0, 1.5), rampa[1:], 1.2, LUZ)
            lz.sombrear(lz.trazo([rod, pie_p], 1.5, 0.8), rampa[2:], 1.0, LUZ)
            lz.pintar(lz.circulo(rod[0], rod[1], 1.15), BRONCE[3])
        brazo_pts = [(cx + lado * 12, cy - 4), (cx + lado * 22, cy - 10.5), (cx + lado * 28.5, cy - 16.5)]
        lz.sombrear(lz.trazo(brazo_pts, 3.0, 2.2), rampa[1:], 1.8, LUZ)
        lz.sombrear(lz.circulo(cx + lado * 22, cy - 10.5, 2.2), BRONCE[1:], 1.2, LUZ)
        abre = 0.36 if f == 1 else 0.16
        for s in (-1, 1):
            dedo = lz.elipse(cx + lado * 31.5 + s * 3.0, cy - 20.2 + s * 2.0, 7.6, 3.4, (-40 + s * 42 * abre * 2) * lado)
            lz.sombrear(dedo, rampa[1:], 2.8, LUZ)
            lz.pintar(dedo * (lz.distancia(1 - dedo) < 0.9) * (s < 0), BRONCE[4], 0.55)

    # Carapacho segmentado con suturas rúnicas de Giza
    cuerpo = lz.elipse(cx, cy, 16.8, 11.5)
    seg = (np.abs(((lz.y - cy) % 4.5) - 2.2) < 0.55) * 1.0
    lz.sombrear(cuerpo, rampa, 7.5, LUZ, textura=seg, fuerza_tex=-0.32)
    lz.pintar(cuerpo * seg * (np.abs(lz.x - cx) < 11), "#b878f8", 0.42)
    reborde = cuerpo * (1 - lz.elipse(cx, cy, 14.5, 9.5)) * (lz.y < cy + 2)
    lz.pintar(reborde, BRONCE[3], 0.45)

    cabeza = lz.elipse(cx, cy - 9.2, 9.5, 6.2)
    lz.sombrear(cabeza, rampa[1:], 4.2, LUZ)
    lz.sombrear(lz.poligono([(cx - 4, cy - 15), (cx, cy - 12), (cx + 4, cy - 15), (cx, cy - 17)]), BRONCE[2:], 1.4, LUZ)
    for lado in (-1, 1):
        for (ox, oy, rr) in ((cx + lado * 3.6, cy - 11.0, 1.7), (cx + lado * 6.4, cy - 9.6, 1.0)):
            lz.pintar(lz.circulo(ox, oy, rr + 0.5), "#12061e")
            lz.pintar(lz.circulo(ox, oy, rr), "#f4c8ff")
            lz.pintar(lz.circulo(ox - 0.3, oy - 0.3, rr * 0.35), "#ffffff")
    lz.sumar_luz(lz.desenfocar(lz.circulo(cx, cy - 10.5, 4.5), 3), "#b868f0", 0.55)

    # Cola segmentada arqueada y aguijón solar/sombra
    alto = 26.0 if f == 2 else 18.5
    pts = [(cx, cy + 9), (cx + 8.5, cy + 14), (cx + 16.5, cy + 4), (cx + 14.5, cy - alto + 4), (cx + 4.5, cy - alto - 5.5)]
    for i in range(len(pts) - 1):
        g = 3.8 - i * 0.45
        seg_c = lz.trazo([pts[i], pts[i + 1]], g, g * 0.85)
        lz.sombrear(seg_c, rampa[1:], 2.4, LUZ)
        lz.pintar(lz.circulo(pts[i + 1][0], pts[i + 1][1], g * 0.65), BRONCE[2], 0.6)
    agu = lz.poligono([(cx + 4.2, cy - alto - 10.5), (cx + 8.6, cy - alto - 4.0), (cx - 0.2, cy - alto - 4.0)])
    lz.sombrear(agu, AMBAR if f == 2 else BRONCE[1:], 2.0, LUZ)
    if f == 2:
        lz.pintar(lz.trazo([(cx + 4.2, cy - alto - 9.8), (cx + 4.2, cy - alto - 4.5)], 0.5), "#ffffff")
        lz.sumar_luz(lz.desenfocar(agu, 4.5), AMBAR[3], 1.0)
    return lz.sprite(contorno=0.45)


def saa_premium(f):
    W, H = 96, 96
    lz = Lienzo(W, H, s=5, semilla=16020 + f)
    vencido = f == 5
    blanco = f == 4
    BRONCE = pm.BRONCE
    AMBAR = pm.AMBAR
    SOMBRA = pm.SOMBRA
    BLANCO = pm.BLANCO
    GRIS = ["#282430", "#443e50", "#645e72", "#8a8298", "#b2aac0", "#dcd6e8"]
    rampa = GRIS if vencido else (BLANCO if blanco else BRONCE)
    cx = 48

    if f in (3, 4, 5):
        base = lz.poligono([(10, 90), (86, 90), (80, 77), (16, 77)])
        lz.sombrear(base, rampa, 5.0, LUZ, textura=((lz.x % 7) < 0.8) * 1.0, fuerza_tex=-0.25)
        aro = np.clip(lz.elipse(cx, 66, 29, 14.5) - lz.elipse(cx, 66, 22, 10), 0, 1)
        lz.sombrear(aro, rampa, 3.5, LUZ)
        for k in range(12):
            a = k * np.pi / 6
            lz.pintar(lz.circulo(cx + np.cos(a) * 25.5, 66 + np.sin(a) * 12.2, 1.4), rampa[-1])
        for (x, y, r) in ((cx - 9, 66, 7.5), (cx + 7.5, 64, 5.5), (cx + 1, 72.5, 4.2)):
            rueda = np.clip(lz.circulo(x, y, r) - lz.circulo(x, y, r * 0.34), 0, 1)
            dientes = (np.abs(np.sin(np.arctan2(lz.y - y, lz.x - x) * 9)) > 0.58) * lz.circulo(x, y, r + 1.4) * (1 - lz.circulo(x, y, r))
            radios = ((np.abs(lz.x - x) < 0.55) | (np.abs(lz.y - y) < 0.55)) * lz.circulo(x, y, r)
            engranaje = np.clip(rueda + dientes + radios, 0, 1)
            lz.sombrear(engranaje, AMBAR if f == 3 else rampa[1:], 1.8, LUZ)
        ampolla_v = lz.poligono([(cx + 18, 56), (cx + 41, 49), (cx + 41, 63)])
        lz.sombrear(ampolla_v, ["#1a0e28", "#34204c", "#5c3c82"] if not blanco else BLANCO, 2.5, LUZ)
        lz.pintar(lz.trazo([(cx + 21, 55), (cx + 38, 51)], 0.5), "#ffffff", 0.55)
        if f == 3:
            lz.sumar_luz(lz.desenfocar(aro, 5.5), AMBAR[3], 0.9)
        if vencido:
            lz.sombrear(lz.circulo(cx - 20, 84, 3.2) + lz.circulo(cx + 26, 86, 2.2), GRIS[1:], 1.2, LUZ)
        return lz.sprite(contorno=0.45)

    inclina = f == 2
    dx = 6 if inclina else 0
    # Pedestal escalonado con remaches y patas de bronce forjado
    pie = lz.poligono([(17, 95), (79, 95), (73, 84), (23, 84)])
    lz.sombrear(pie, rampa, 4.5, LUZ, textura=((lz.x % 7.5) < 0.8) * 1.0, fuerza_tex=-0.25)
    lz.pintar(lz.trazo([(24, 85.2), (72, 85.2)], 0.55), rampa[-1], 0.65)
    for x in (29, 67):
        lz.sombrear(lz.trazo([(x, 84), (x + dx * 0.5, 70)], 4.4, 3.4), rampa[1:], 2.4, LUZ)
        lz.pintar(lz.circulo(x, 88, 1.2), rampa[-1])

    # Engranajes astrales traseros asomando detrás de las ampollas
    for (gx, gy, gr) in ((cx + dx - 17, 46, 11), (cx + dx + 17, 46, 11)):
        eng = np.clip(lz.circulo(gx, gy, gr) - lz.circulo(gx, gy, gr * 0.55), 0, 1)
        dnt = (np.abs(np.sin(np.arctan2(lz.y - gy, lz.x - gx) * 10)) > 0.6) * lz.circulo(gx, gy, gr + 1.5) * (1 - lz.circulo(gx, gy, gr))
        lz.sombrear(np.clip(eng + dnt, 0, 1), rampa[:5], 1.5, LUZ)

    # Gran aro de astrolabio con muescas horarias y gemas cardinales
    aro = np.clip(lz.elipse(cx + dx, 46, 36.5, 38.5) - lz.elipse(cx + dx, 46, 30.8, 32.8), 0, 1)
    lz.sombrear(aro, rampa, 3.6, LUZ)
    aro_fino = np.clip(lz.elipse(cx + dx, 46, 34.0, 36.0) - lz.elipse(cx + dx, 46, 33.1, 35.1), 0, 1)
    lz.pintar(aro_fino, rampa[0], 0.65)
    for k in range(12):
        a = k * np.pi / 6
        p_in = (cx + dx + np.cos(a) * 33.5, 46 + np.sin(a) * 35.5)
        p_out = (cx + dx + np.cos(a) * 39.5, 46 + np.sin(a) * 41.5)
        lz.sombrear(lz.trazo([p_in, p_out], 1.5 if k % 3 == 0 else 1.0), AMBAR[2:] if k % 3 == 0 else rampa[2:], 1.0, LUZ)
        if k % 3 == 0:
            lz.pintar(lz.circulo(cx + dx + np.cos(a) * 33.6, 46 + np.sin(a) * 35.6, 1.5), AMBAR[4])

    # Ampollas curvas de cristal soplado (en vez de triángulos rectos planos)
    lleno = {0: 1.0, 1: 0.48, 2: 0.0}[f]
    luzc = ["#8a5414", "#c88824", "#f4c24c", "#fff4b8"]
    ancho_b = np.clip(1.0 - np.abs(lz.y - 30.0) / 16.5, 0, 1) ** 0.58 * 17.5 + 1.8
    arriba = (lz.y >= 16) * (lz.y <= 46) * (np.abs(lz.x - (cx + dx)) <= ancho_b) * 1.0
    ancho_i = np.clip(1.0 - np.abs(lz.y - 62.0) / 16.5, 0, 1) ** 0.58 * 17.5 + 1.8
    abajo = (lz.y >= 46) * (lz.y <= 76) * (np.abs(lz.x - (cx + dx)) <= ancho_i) * 1.0
    vidrio_tot = np.clip(arriba + abajo, 0, 1)
    lz.sombrear(vidrio_tot, ["#12091e", "#221238", "#3a225c", "#583884"], 5.0, LUZ)

    if lleno > 0:
        nivel_sup = 17.0 + 28.0 * (1.0 - lleno) + np.sin((lz.x - cx) * 0.25) * 1.0
        arena_sup = arriba * (lz.y > nivel_sup)
        lz.sombrear(arena_sup, luzc, 4.5, LUZ, textura=lz.ruido(1.2, 2, semilla=16025), fuerza_tex=0.18)
        lz.sumar_luz(lz.desenfocar(arena_sup, 5.5), AMBAR[3], 0.9)

    nivel_inf = 75.5 - 27.0 * (1.0 - lleno) - 2.5 + ((lz.x - (cx + dx)) ** 2) * 0.018
    arena_inf = abajo * (lz.y > nivel_inf)
    lz.sombrear(arena_inf, SOMBRA[1:] if f != 0 else ["#2a143c", "#4c2668", "#78429e", "#a86ed0"], 3.8, LUZ)
    if f == 1:
        chorro = lz.trazo([(cx + dx, 46), (cx + dx, 74)], 0.9, 0.5)
        lz.pintar(chorro, "#fff6c8")
        lz.sumar_luz(lz.desenfocar(chorro, 2.5), AMBAR[3], 0.85)

    # Brillos especulares curvos en ambas ampollas de cristal
    lz.pintar(lz.trazo(lz.curva((cx + dx - 13, 21), (cx + dx - 14, 30), (cx + dx - 9, 39), (cx + dx - 4, 43)), 0.85) * arriba, "#ffffff", 0.55)
    lz.pintar(lz.trazo(lz.curva((cx + dx - 4, 49), (cx + dx - 10, 55), (cx + dx - 13, 64), (cx + dx - 11, 72)), 0.75) * abajo, "#e8d8ff", 0.42)

    # Columnas estriadas y tapas de bronce con remaches y gema central en el cuello
    for x in (-21, 21):
        col = lz.poligono([(cx + dx + x - 2.8, 76), (cx + dx + x + 2.8, 76), (cx + dx + x + 2.8, 16), (cx + dx + x - 2.8, 16)])
        lz.sombrear(col, rampa[1:], 2.0, LUZ, textura=(np.abs(lz.x - (cx + dx + x)) < 0.7) * 1.0, fuerza_tex=-0.25)
    for y in (11.5, 76.0):
        tapa = lz.poligono([(cx + dx - 25.5, y), (cx + dx + 25.5, y), (cx + dx + 23.5, y + 5.2), (cx + dx - 23.5, y + 5.2)])
        lz.sombrear(tapa, rampa, 2.5, LUZ)
        for rx in (-18, -6, 6, 18):
            lz.pintar(lz.circulo(cx + dx + rx, y + 2.6, 0.75), rampa[-1])

    collar = lz.elipse(cx + dx, 46, 5.2, 3.4)
    lz.sombrear(collar, rampa[1:], 1.8, LUZ)
    lz.pintar(lz.circulo(cx + dx, 46, 2.3), "#fff4c0" if f != 2 else "#8a5ab8")
    if f != 2:
        lz.sumar_luz(lz.desenfocar(lz.circulo(cx + dx, 46, 3.0), 2.5), AMBAR[3], 0.8)
    return lz.sprite(contorno=0.45)


def jua_giza_premium(f):
    W, H = 128, 128
    lz = Lienzo(W, H, s=4, semilla=17000 + f)
    cx, cy, r = 64, 60, 34
    calma = f == 5
    blanco = f in (1, 4)
    SOL = ["#8e2c08", "#c85214", "#ec8226", "#f8b242", "#ffd874", "#fff4bc"]
    VIOLETA = ["#160826", "#321450", "#582684", "#8646b8", "#ba7ae6", "#e8c8ff"]
    HIERRO = ["#12141c", "#262a38", "#42485a", "#687084", "#969eb2", "#ccd4e4"]
    BRONCE = pm.BRONCE
    AMBAR = pm.AMBAR
    BLANCO = pm.BLANCO
    rampa = BLANCO if blanco else (["#9a481e", "#cc6e34", "#ec9852", "#f8c07c", "#ffe0aa", "#fff6dc"] if calma else SOL)

    def _cadena_forjada(a, b, grosor=2.2):
        lz.pintar(lz.trazo([a, b], grosor * 0.9), HIERRO[0])
        d = np.hypot(b[0] - a[0], b[1] - a[1])
        n = max(3, int(d / 4.6))
        for k in range(n):
            t = (k + 0.5) / n
            x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            ang = np.degrees(np.arctan2(b[1] - a[1], b[0] - a[0])) + (25 if k % 2 else -25)
            esl = np.clip(lz.elipse(x, y, grosor * 1.45, grosor * 0.95, ang) - lz.elipse(x, y, grosor * 0.62, grosor * 0.35, ang), 0, 1)
            lz.sombrear(esl, HIERRO, 1.3, LUZ)

    # Halo solar multicapa y corona de 24 llamaradas alternas (flamígeras + agujas solares)
    halo = lz.circulo(cx, cy, r + (17 if f == 1 else 10))
    lz.sumar_luz(lz.desenfocar(halo, 9), "#ffe2a0" if not calma else "#ffd4a8", 0.95 if f == 1 else 0.62)
    for k in range(24):
        a = k * np.pi / 12 + (0.08 if f % 2 else 0.0)
        es_mayor = (k % 2 == 0)
        largo = r + (22 if f == 1 else 14) + (6 if es_mayor else -1)
        curv = 0.055 * (1 if (k // 2) % 2 == 0 else -1)
        ancho_ang = 0.085 if es_mayor else 0.052
        p1 = (cx + np.cos(a - ancho_ang) * (r - 2), cy + np.sin(a - ancho_ang) * (r - 2))
        pm_pt = (cx + np.cos(a + curv) * ((r + largo) * 0.52), cy + np.sin(a + curv) * ((r + largo) * 0.52))
        p2 = (cx + np.cos(a) * largo, cy + np.sin(a) * largo)
        p3 = (cx + np.cos(a + ancho_ang) * (r - 2), cy + np.sin(a + ancho_ang) * (r - 2))
        rayo = lz.poligono([p1, pm_pt, p2, p3])
        lz.sombrear(rayo, rampa[1:] if es_mayor else rampa[:5], 2.5, LUZ)

    # Disco solar esculpido con granulación fotosférica y diadema grabada
    disco = lz.circulo(cx, cy, r)
    granulacion = lz.ruido(2.8, 3, semilla=17001)
    lz.sombrear(disco, rampa, 15, LUZ, textura=granulacion, fuerza_tex=0.22)
    anillo_int = np.clip(lz.circulo(cx, cy, r - 3.2) - lz.circulo(cx, cy, r - 5.0), 0, 1)
    lz.pintar(anillo_int, rampa[1], 0.48)
    lz.pintar(np.clip(disco - lz.circulo(cx, cy, r - 2.2), 0, 1), rampa[0], 0.65)
    # Diadema solar en la frente
    diadema = lz.poligono([(cx - 16, cy - 22), (cx, cy - 29), (cx + 16, cy - 22), (cx, cy - 17)]) * disco
    lz.sombrear(diadema, rampa[2:], 2.5, LUZ)
    lz.pintar(lz.circulo(cx, cy - 23, 2.2), "#ffffff" if not calma else "#fff4d0", 0.85)

    # Rostro expresivo del Sol Encadenado
    for lado in (-1, 1):
        ox, oy = cx + lado * 12.2, cy - 3.5
        if calma:
            lz.pintar(lz.trazo([(ox - 5.5, oy - 0.5), (ox, oy + 3.2), (ox + 5.5, oy - 0.5)], 1.3), "#7a320c")
            lz.pintar(lz.elipse(ox + lado * 2, oy + 5.5, 3.2, 1.6), "#ff9c68", 0.45)
        elif f == 1:
            lz.pintar(lz.trazo([(ox - 5.5, oy), (ox + 5.5, oy)], 1.5), "#c86020")
        else:
            cuenca = lz.elipse(ox, oy, 5.2, 6.2)
            lz.pintar(cuenca, "#421206" if not blanco else "#d8c8b8")
            iris = lz.elipse(ox, oy + 0.4, 3.6, 4.4)
            lz.sombrear(iris, ["#b84810", "#f09828", "#ffe888", "#ffffff"] if not blanco else BLANCO, 1.8, LUZ)
            lz.pintar(lz.elipse(ox, oy + 0.5, 1.7, 2.4), "#2a0804")
            lz.pintar(lz.circulo(ox - 1.5, oy - 1.8, 1.35), "#fffdf0")
            lz.pintar(lz.trazo([(ox - lado * 5.5, oy - 11.5), (ox + lado * 5.5, oy - 8.2)], 1.15), "#6e2608")
    if calma:
        lz.pintar(lz.trazo([(cx - 6.5, cy + 12), (cx, cy + 15.2), (cx + 6.5, cy + 12)], 1.15), "#7a320c")
    else:
        boca = lz.elipse(cx, cy + 14, 4.4, 2.8 if f != 1 else 4.5)
        lz.pintar(boca, "#421206")
        lz.pintar(lz.elipse(cx, cy + 14.5, 2.6, 1.4), "#d85820", 0.65)

    # Tres grilletes forjados, cadenas tensadas y el Broche de Giza en el pecho
    if not calma:
        aro_hierro = np.clip(lz.elipse(cx, cy + 4, r - 5, r - 6) - lz.elipse(cx, cy + 4, r - 8, r - 9), 0, 1) * (lz.y > cy - 2)
        lz.sombrear(aro_hierro, HIERRO, 1.6, LUZ)
        _cadena_forjada((cx - r + 4, cy + 6), (4, cy + 22))
        _cadena_forjada((cx + r - 4, cy + 6), (W - 4, cy + 22))
        _cadena_forjada((cx, cy + r - 2), (cx, H - 4))
        for (ax, ay) in ((cx - r + 5, cy + 6), (cx + r - 5, cy + 6)):
            lz.sombrear(lz.circulo(ax, ay, 3.6), HIERRO[1:], 1.8, LUZ)
            lz.pintar(lz.circulo(ax, ay, 1.3), HIERRO[0])

        broche = lz.poligono([(cx, cy + 20), (cx + 8.5, cy + 29), (cx, cy + 38), (cx - 8.5, cy + 29)])
        lz.sombrear(broche, BRONCE if f != 3 else AMBAR, 3.0, LUZ)
        bisel_b = lz.poligono([(cx, cy + 22.5), (cx + 5.8, cy + 29), (cx, cy + 35.5), (cx - 5.8, cy + 29)])
        lz.sombrear(bisel_b, VIOLETA[1:5] if f != 3 else ["#e89828", "#ffd868", "#ffffff"], 2.0, LUZ)
        lz.pintar(lz.circulo(cx - 1.0, cy + 27.8, 1.4), VIOLETA[5] if f != 3 else "#ffffff")
        if f == 3:
            lz.sumar_luz(lz.desenfocar(broche, 6.5), AMBAR[3], 1.1)

    # Velo astral de Giza con filamentos rúnicos
    if f == 2:
        campo = lz.desenfocar(lz.ruido(8, 3, semilla=17002), 1.8)
        velo = lz.circulo(cx, cy + 5, r + 15) * (campo > 0.39)
        lz.sombrear(velo * 1.0, VIOLETA, 7.0, LUZ)
        runas_v = velo * (np.abs(np.hypot(lz.x - cx, lz.y - (cy + 5)) - (r + 3)) < 1.2)
        lz.pintar(runas_v, VIOLETA[5], 0.7)
        lz.pintar(velo * (lz.ruido(1.2, 2, semilla=17003) > 0.72), VIOLETA[5], 0.55)
    elif f == 3:
        jirones = np.clip(lz.circulo(cx, cy + 6, r + 15) - lz.circulo(cx, cy + 6, r + 4), 0, 1) * (
            lz.desenfocar(lz.ruido(8, 3, semilla=17002), 1.8) > 0.44
        )
        lz.sombrear(jirones * 1.0, VIOLETA[:5], 4.5, LUZ)

    return lz.sprite(contorno=0.45)


# ==============================================================================
# MUNDO 3 · ASTERHAUL
# ==============================================================================

def corazon_premium(f):
    W, H = 72, 72
    lz = Lienzo(W, H, s=6, semilla=11200 + f)
    cx, cy = 36, 36
    blanco = f == 3
    calmado = f == 4
    AMBAR = pd.AMBAR
    BASALTO = pd.BASALTO
    BLANCO = pd.BLANCO
    BROTE = ["#1c3a14", "#2e6a20", "#4e9a32", "#7fd04a", "#c0f08a"]
    r = 17.2 if f == 1 else 20.4

    pts_ext, pts_int = [], []
    for k in range(10):
        a = k * np.pi / 5 + 0.15
        rr = r * (1.0 if k % 2 == 0 else 0.87)
        pts_ext.append((cx + np.cos(a) * rr, cy + np.sin(a) * rr * 1.07))
        ri = rr * 0.52
        pts_int.append((cx + np.cos(a + 0.14) * ri, cy + np.sin(a + 0.14) * ri * 1.05))

    cuerpo = lz.poligono(pts_ext)
    amb = (BLANCO + BLANCO[-2:]) if blanco else (["#4a1e06", "#8a3e0c", "#c46c18", "#ec9a3a", "#fad070", "#fff6cc"] if calmado else AMBAR)
    lz.sombrear(cuerpo, amb, r * 0.85, LUZ, textura=lz.ruido(2.2, 3, semilla=11201), fuerza_tex=0.14)

    if not blanco:
        # Facetas cristalinas individuales con iluminación planar
        for k in range(10):
            k2 = (k + 1) % 10
            tri = lz.poligono([pts_ext[k], pts_ext[k2], pts_int[k]])
            ang_m = (k + 0.5) * np.pi / 5 + 0.15
            luz_f = -np.cos(ang_m) * 0.6 - np.sin(ang_m) * 0.6
            if luz_f > 0.25:
                lz.pintar(tri * cuerpo, amb[-1], 0.36)
            elif luz_f < -0.25:
                lz.pintar(tri * cuerpo, amb[0], 0.32)
            lz.pintar(lz.trazo([pts_ext[k], pts_int[k]], 0.48) * cuerpo, amb[0], 0.65)
            lz.pintar(lz.trazo([pts_int[k], pts_int[k2]], 0.42) * cuerpo, amb[-1], 0.45)

        mesa = lz.poligono(pts_int)
        lz.sombrear(mesa, amb[2:], 6.0, LUZ)
        lz.pintar(lz.poligono([pts_ext[6], pts_ext[7], pts_int[6]]), "#ffffff", 0.5)

        # Incrustaciones de costra meteórica de basalto en los vértices exteriores (cuando aún tiene coraza)
        if f in (0, 1):
            for k in (0, 3, 5, 8):
                px, py = pts_ext[k]
                costra = lz.circulo(px * 0.86 + cx * 0.14, py * 0.86 + cy * 0.14, 3.2) * cuerpo
                lz.sombrear(costra, BASALTO[1:], 1.5, LUZ)

    if f in (0, 1):
        lz.sumar_luz(lz.desenfocar(cuerpo, 5.5), AMBAR[3], 0.95 if f == 1 else 0.65)
    if f == 2:
        grieta = cuerpo * (np.abs(lz.ruido(4.8, 3, semilla=11210) - 0.5) < 0.038)
        lz.pintar(grieta, "#ffffff")
        lz.sumar_luz(lz.desenfocar(grieta, 2.5), "#fff4c8", 1.0)
    if f in (2, 4):
        semilla = lz.elipse(cx, cy + 3, 6.4, 8.0)
        lz.sombrear(semilla, ["#5a380e", "#9e6c1e", "#deb03e", "#fae07c", "#fffbe0"], 4.5, LUZ)
        lz.pintar(lz.trazo([(cx, cy - 4.2), (cx, cy + 9.2)], 0.45) * semilla, "#5a380e", 0.65)
        lz.pintar(lz.circulo(cx - 1.8, cy + 0.5, 1.3), "#ffffff", 0.8)
        if f == 4:
            for lado in (-1, 1):
                hoja = lz.elipse(cx + lado * 6.2, cy - 10.2, 5.8, 2.8, -30 * lado)
                lz.sombrear(hoja, BROTE, 2.2, LUZ)
                lz.pintar(lz.trazo([(cx + lado * 1.5, cy - 8.5), (cx + lado * 9.5, cy - 11.5)], 0.35) * hoja, BROTE[-1], 0.75)
            lz.sombrear(lz.trazo([(cx, cy - 3), (cx, cy - 9.5)], 1.3), BROTE[1:], 0.8, LUZ)
            lz.sumar_luz(lz.desenfocar(semilla, 6.5), "#fff2a8", 0.7)
    return lz.sprite(contorno=0.45)


def nyundo_premium(f):
    W, H = 112, 116
    lz = Lienzo(W, H, s=5, semilla=10780 + min(f, 2))
    cx = 56
    blanco = f == 3
    apagado = f == 4
    BRONCE = pf.BRONCE
    HIERRO = pd.HIERRO
    AMBAR = pd.AMBAR
    BLANCO = pd.BLANCO
    ROJO = pf.ROJO
    IMAN = pf.IMAN
    bronce = (BLANCO + BLANCO[-2:]) if blanco else (["#16120e", "#2a221a", "#40342a", "#5a4a3a", "#74624c", "#8e7a60"] if apagado else BRONCE)
    hierro = (BLANCO + BLANCO[-2:]) if blanco else HIERRO

    # Zócalo de hierro anclado y falda de respiraderos incandescentes
    zoc = lz.poligono([(cx - 31, 115), (cx + 31, 115), (cx + 27, 103), (cx - 27, 103)])
    lz.sombrear(zoc, hierro[:5], 3.5, LUZ)
    for x in range(cx - 24, cx + 25, 8):
        lz.sombrear(lz.circulo(x, 109.5, 1.4), hierro[2:], 0.8, LUZ)
    falda = lz.poligono([(cx - 23, 104), (cx + 23, 104), (cx + 19, 91), (cx - 19, 91)])
    ranuras = ((np.abs((lz.x - cx) % 6.0 - 3.0) < 1.1) * (lz.y > 93) * (lz.y < 102)) * 1.0
    lz.sombrear(falda, hierro[1:], 4.5, LUZ, textura=ranuras, fuerza_tex=-0.45)
    if not apagado and not blanco:
        lz.pintar(falda * ranuras, ROJO[3], 0.75)

    # Caldera ovoidal de bronce martillado con bandas roblonadas
    cuerpo = lz.elipse(cx, 66, 30.5, 34.5)
    lz.sombrear(cuerpo, bronce, 19.0, LUZ, textura=lz.ruido(2.2, 3, semilla=10781), fuerza_tex=0.22)
    for y in (45.5, 86.5):
        curva_y = y + ((lz.x - cx) / 30.0) ** 2 * 4.0
        aro = cuerpo * (np.abs(lz.y - curva_y) < 2.0)
        lz.sombrear(aro, hierro[1:], 1.5, LUZ)
        for rx in range(cx - 24, cx + 25, 8):
            ry = y + ((rx - cx) / 30.0) ** 2 * 4.0
            lz.pintar(lz.circulo(rx, ry, 0.85) * cuerpo, hierro[-1])

    # Cuatro hombros articulados con engaste de presión
    for (dx, dy) in ((-30.5, 48), (30.5, 48), (-33.5, 74), (33.5, 74)):
        hombro = lz.circulo(cx + dx, dy, 8.0)
        lz.sombrear(hombro, hierro[1:], 5.0, LUZ)
        lz.sombrear(lz.circulo(cx + dx, dy, 4.8), bronce[1:], 2.0, LUZ)
        lz.pintar(lz.circulo(cx + dx, dy, 2.4), hierro[0])
        if not apagado and not blanco:
            lz.pintar(lz.circulo(cx + dx, dy, 1.0), ROJO[3], 0.7)

    # Peto blindado o cámara abierta con el diamante estelar
    peto = lz.elipse(cx, 68, 15.5, 17.5)
    if f in (2, 3):
        lz.pintar(peto, "#160602" if not blanco else "#ffffff")
        if not blanco:
            parrilla = peto * (((lz.y % 5) < 0.7) * 1.0)
            lz.pintar(parrilla, ROJO[2], 0.5)
            nucleo = lz.poligono([(cx, 54), (cx + 9.5, 68), (cx, 82.5), (cx - 9.5, 68)])
            lz.sombrear(nucleo, AMBAR[1:], 5.5, LUZ)
            lz.pintar(lz.poligono([(cx, 56), (cx - 7.5, 68), (cx, 68)]), "#fff8d8", 0.55)
            lz.pintar(lz.circulo(cx - 2.2, 63, 1.8), "#ffffff", 0.95)
            lz.sumar_luz(lz.desenfocar(nucleo, 5.5), AMBAR[3], 1.1)
        for lado in (-1, 1):
            hoja = lz.poligono([(cx + lado * 15, 51), (cx + lado * 26, 47), (cx + lado * 28, 86), (cx + lado * 15, 84)])
            lz.sombrear(hoja, bronce[2:], 3.5, LUZ)
            lz.pintar(lz.trazo([(cx + lado * 16, 52), (cx + lado * 16, 83)], 0.7), ROJO[4] if not blanco else "#ffffff", 0.75)
    else:
        lz.sombrear(peto, bronce[2:], 9.5, LUZ)
        reborde_p = (np.abs(np.hypot((lz.x - cx) / 15.5, (lz.y - 68) / 17.5) - 1.0) < 0.08) * 1.0
        lz.pintar(reborde_p, bronce[0], 0.85)
        if not apagado:
            lz.pintar(reborde_p * (lz.y > 68), ROJO[3], 0.45)
        lz.pintar(lz.trazo([(cx, 51), (cx, 85)], 0.55), bronce[0], 0.85)
        martillo = lz.poligono([
            (cx - 5.5, 61.5), (cx + 5.5, 61.5), (cx + 5.5, 67),
            (cx + 1.4, 67), (cx + 1.4, 78.5), (cx - 1.4, 78.5), (cx - 1.4, 67), (cx - 5.5, 67),
        ])
        lz.sombrear(martillo, hierro[2:], 1.5, LUZ)
        if f == 1:
            abolla = lz.elipse(cx + 5, 72, 8.2, 7.2)
            lz.sombrear(abolla, bronce[:4], 5.0, (0.6, 0.7, 0.5))
            grieta_p = lz.trazo([(cx - 2, 64), (cx + 8, 70), (cx + 4, 80)], 0.65) + lz.trazo([(cx + 8, 70), (cx + 13.5, 68)], 0.5)
            lz.pintar(grieta_p, AMBAR[4])
            lz.sumar_luz(lz.desenfocar(grieta_p, 2.0), AMBAR[3], 0.85)

    # Yelmo de forja con cresta remachada, mirilla al rojo y doble chimenea
    caida = 6 if apagado else 0
    yelmo = lz.poligono([(cx - 13.5, 36 + caida), (cx + 13.5, 36 + caida), (cx + 11.5, 17 + caida), (cx, 10.5 + caida), (cx - 11.5, 17 + caida)])
    lz.sombrear(yelmo, hierro[1:], 8.5, LUZ, textura=lz.ruido(1.8, 2, semilla=10782), fuerza_tex=0.22)
    cresta_y = lz.poligono([(cx - 2.2, 22 + caida), (cx + 2.2, 22 + caida), (cx + 1.8, 9.5 + caida), (cx - 1.8, 9.5 + caida)])
    lz.sombrear(cresta_y, bronce[2:], 1.5, LUZ)
    mirilla = lz.poligono([(cx - 9.5, 27 + caida), (cx + 9.5, 27 + caida), (cx + 8.5, 22.2 + caida), (cx - 8.5, 22.2 + caida)])
    lz.pintar(mirilla, "#0c0604")
    if not apagado and not blanco:
        ojos = lz.elipse(cx - 4.2, 24.7, 2.8, 1.6) + lz.elipse(cx + 4.2, 24.7, 2.8, 1.6)
        lz.pintar(ojos, ROJO[5] if f != 2 else IMAN[4])
        lz.sumar_luz(lz.desenfocar(mirilla, 2.4), ROJO[3] if f != 2 else IMAN[3], 0.9)
    gorjal = lz.poligono([(cx - 15.5, 38.2 + caida), (cx + 15.5, 38.2 + caida), (cx + 14.5, 34 + caida), (cx - 14.5, 34 + caida)])
    lz.sombrear(gorjal, bronce[2:], 1.8, LUZ)
    for lado_c, alt_c in ((1, 3.0), (-1, 6.5)):
        chim = lz.poligono([
            (cx + lado_c * 5.5, 15 + caida), (cx + lado_c * 11.2, 16.5 + caida),
            (cx + lado_c * 12.0, alt_c + caida), (cx + lado_c * 6.2, alt_c - 0.5 + caida),
        ])
        lz.sombrear(chim, hierro[:5], 2.2, LUZ)
        if not apagado and not blanco:
            lz.pintar(lz.elipse(cx + lado_c * 9.0, alt_c + caida, 2.8, 1.1), ROJO[4])
    return lz.sprite(contorno=0.45)


def tenaza_premium(_f=0):
    W, H = 28, 20
    lz = Lienzo(W, H, s=6, semilla=10760)
    BRONCE = pf.BRONCE
    ROJO = pf.ROJO
    muneca = lz.circulo(5.2, 10, 4.3)
    lz.sombrear(muneca, BRONCE[1:], 3.0, LUZ)
    for lado in (-1, 1):
        pts = [(6, 10 + lado * 2.0), (14, 10 + lado * 7.2), (22, 10 + lado * 6.5), (26.4, 10 + lado * 2.2)]
        garra = lz.trazo(pts, 3.6, 1.6)
        lz.sombrear(garra, ROJO, 2.0, LUZ)
        filo_int = lz.trazo([(11, 10 + lado * 5.0), (24.5, 10 + lado * 3.5)], 0.65) * garra
        lz.pintar(filo_int, "#fff6c8", 0.85)
    lz.sumar_luz(lz.desenfocar(lz.elipse(18, 10, 9, 8), 3), ROJO[3], 0.55)
    lz.pintar(lz.circulo(5.2, 10, 1.4), BRONCE[0])
    lz.pintar(lz.circulo(4.8, 9.5, 0.55), BRONCE[-1])
    return lz.sprite(contorno=0.5)


def kipanga_premium(f):
    W, H = 144, 100
    lz = Lienzo(W, H, s=5, semilla=11000 + min(f, 4))
    cx = 72
    blanco = f == 5
    aturdido = f >= 4
    OBSIDIANA = pa.OBSIDIANA
    CRISTAL = pa.CRISTAL
    HIERRO = pd.HIERRO
    BLANCO = pd.BLANCO
    BRONCE = pf.BRONCE
    piel = (BLANCO + BLANCO[-2:]) if blanco else OBSIDIANA
    filo = "#ffffff" if blanco else CRISTAL[4]
    hierro = (BLANCO + BLANCO[-2:]) if blanco else HIERRO
    cy = {0: 48, 1: 46, 2: 48, 3: 44}.get(f, 62)
    hombro = cy - 12

    # Abanico caudal con nervaduras de cristal cian
    for k in range(5):
        a = np.radians(90 + (k - 2) * (13 if f != 3 else 6))
        lc = 25 if f != 3 else 31
        tx, ty = cx + np.cos(a) * lc, cy + 14 + np.sin(a) * lc
        pl = lz.poligono([(cx - 3.2 + (k - 2) * 2.4, cy + 12), (cx + 3.2 + (k - 2) * 2.4, cy + 12), (tx, ty)])
        lz.sombrear(pl, piel[:5] if k % 2 else piel[1:], 2.6, LUZ)
        lz.pintar(lz.trazo([(cx + (k - 2) * 2.4, cy + 13), (tx, ty)], 0.5) * pl, filo, 0.8)

    # Alas de plumas-cuchilla con cobertoras biseladas y charreteras de bronce
    punta = {0: (62, 2), 1: (58, -20), 2: (46, 16), 3: (30, -30), 4: (56, 26), 5: (56, 26)}[f]
    for lado in (-1, 1):
        pa._ala(lz, cx, hombro, lado, punta, piel, filo, f == 2, plumas=9 if f != 3 else 6)
        hombrera = lz.elipse(cx + lado * 14, hombro, 5.2, 3.8, -18 * lado)
        lz.sombrear(hombrera, hierro[1:] if blanco else BRONCE[1:], 2.0, LUZ)

    # Garras de hierro meteórico
    for lado in (-1, 1):
        gx, gy = cx + lado * 8, cy + (24 if f != 3 else 30)
        lz.sombrear(lz.trazo([(cx + lado * 6, cy + 14), (gx, gy)], 3.2, 2.2), piel[1:], 1.6, LUZ)
        for k in (-1, 0, 1):
            lz.sombrear(lz.trazo([(gx, gy), (gx + k * 3.3 + lado, gy + (6.5 if f != 3 else 9.5))], 1.6, 0.6), hierro[1:], 1.0, LUZ)

    # Torso acorazado de lajas de obsidiana
    cuerpo = lz.elipse(cx, cy, 15.5, 21.5)
    lz.sombrear(cuerpo, piel, 11.0, LUZ, textura=lz.ruido(2.0, 3, semilla=11001), fuerza_tex=0.24)
    for y in (cy - 9, cy + 2, cy + 12):
        lz.pintar(lz.trazo([(cx - 13.5, y), (cx, y + 4.2), (cx + 13.5, y)], 0.65) * cuerpo, piel[0], 0.78)
        lz.pintar(lz.trazo([(cx - 12.5, y - 0.8), (cx, y + 3.2), (cx + 12.5, y - 0.8)], 0.35) * cuerpo, piel[-1], 0.4)

    # Corazón resonante tallado en rombo poliédrico
    engaste = lz.poligono([(cx, cy - 11), (cx + 9.5, cy + 1), (cx, cy + 13), (cx - 9.5, cy + 1)])
    lz.sombrear(engaste, hierro[1:] if blanco else BRONCE[1:], 2.0, LUZ)
    corazon = lz.elipse(cx, cy + 1, 7.2, 10.2)
    if blanco:
        lz.pintar(corazon, "#ffffff")
    else:
        lz.sombrear(corazon, CRISTAL[1:] if not aturdido else CRISTAL[2:], 5.5, LUZ)
        lz.pintar(lz.poligono([(cx, cy - 8.5), (cx - 5.5, cy + 1), (cx, cy + 1)]), "#ffffff", 0.55)
        lz.pintar(lz.elipse(cx - 2.2, cy - 3.4, 1.8, 2.8), "#ffffff", 0.85)
        lz.sumar_luz(lz.desenfocar(corazon, 3.5 if not aturdido else 6.5), CRISTAL[3], 0.7 if not aturdido else 1.25)
        if aturdido:
            lz.pintar(corazon * (np.abs(lz.ruido(4, 3, semilla=11002) - 0.5) < 0.035), "#ffffff", 0.95)

    # Cabeza rapaz con cresta triple, pico ganchudo y ojos llameantes
    hy = cy - (24 if not aturdido else 16)
    hx = cx + (0 if not aturdido else 5)
    cabeza = lz.elipse(hx, hy, 11.4, 10.2)
    lz.sombrear(cabeza, piel[1:], 6.5, LUZ, textura=lz.ruido(1.8, 2, semilla=11003), fuerza_tex=0.22)
    for (dx_c, alt_c) in ((-6, 9), (0, 13.5), (6, 9)):
        pua_c = lz.poligono([(hx + dx_c - 3.5, hy - 4), (hx + dx_c + 3.5, hy - 4), (hx + dx_c * 1.15, hy - alt_c)])
        lz.sombrear(pua_c, piel[2:], 2.0, LUZ)
        lz.pintar(lz.trazo([(hx + dx_c, hy - 5), (hx + dx_c * 1.15, hy - alt_c)], 0.4), filo, 0.7)
    pico = lz.poligono([(hx - 4.4, hy + 1.5), (hx + 4.4, hy + 1.5), (hx + 2.5, hy + 7.2), (hx - 0.5, hy + (12.5 if f != 3 else 14.5)), (hx - 2.7, hy + 7.2)])
    lz.sombrear(pico, hierro[1:], 2.4, LUZ)
    lz.pintar(lz.trazo([(hx - 0.5, hy + 2), (hx - 0.5, hy + 11.5)], 0.45) * pico, hierro[-1], 0.7)
    for lado in (-1, 1):
        ox, oy = hx + lado * 4.8, hy - 0.6
        if aturdido:
            lz.pintar(lz.circulo(ox, oy, 2.3), "#ffffff")
            lz.pintar(lz.trazo([(ox - 1.3, oy - 1.1), (ox + 1.3, oy + 1.1)], 0.45) + lz.trazo([(ox + 1.3, oy - 1.1), (ox - 1.3, oy + 1.1)], 0.45), "#140e18")
        else:
            lz.pintar(lz.circulo(ox, oy, 2.4), "#05050c")
            col_ojo = CRISTAL[4] if f != 3 else "#ff5a20"
            lz.pintar(lz.circulo(ox, oy, 1.55), col_ojo)
            lz.pintar(lz.circulo(ox - 0.4, oy - 0.4, 0.5), "#ffffff")
            lz.pintar(lz.trazo([(ox - lado * 3.4, oy - 3.6), (ox + lado * 2.6, oy - 1.6)], 0.85), piel[0])
    return lz.sprite(contorno=0.45)


def kifaru_premium(f):
    W, H = 112, 76
    lz = Lienzo(W, H, s=5, semilla=10560 + min(f, 4))
    blanco = f == 5
    abierto = f >= 4
    BASALTO = pd.BASALTO
    AMBAR = pd.AMBAR
    BLANCO = pd.BLANCO
    HIERRO = pd.HIERRO
    piel = BLANCO + BLANCO[-2:] if blanco else BASALTO
    ambar = BLANCO if blanco else AMBAR[1:]
    paso = {0: 1.0, 1: -1.0}.get(f, 0.0)
    baja = 6.0 if f == 2 else (3.0 if f == 3 else (5.0 if abierto else 0.0))
    estira = 5.0 if f == 3 else 0.0
    base = 72

    for (x, fase, lejos) in ((24, 1, True), (58, -1, True), (32, -1, False), (66, 1, False)):
        dx = paso * fase * 2.5 + (estira * (1 if x > 45 else -1))
        if f == 2 and x == 66:
            dx -= 5
        pata = lz.poligono([(x - 6.2 + dx * 0.3, 46), (x + 6.2 + dx * 0.3, 46), (x + 5.6 + dx, base), (x - 5.6 + dx, base)])
        lz.sombrear(pata, piel[:5] if lejos else piel[1:], 4.5, LUZ)
        for u in (-3.2, 0.0, 3.2):
            lz.sombrear(lz.elipse(x + dx + u, base - 1.2, 1.5, 1.3), HIERRO[2:] if not blanco else BLANCO, 0.8, LUZ)
        if not lejos:
            rod = lz.elipse(x + dx * 0.4, 49, 6.8, 4.2)
            lz.sombrear(rod, piel[2:], 2.6, LUZ)
            lz.pintar(lz.circulo(x + dx * 0.4, 49, 1.1), ambar[-2], 0.7)

    # Tonel blindado de placas de basalto con vetas incandescentes de ámbar en las juntas
    cuerpo = lz.elipse(44 - estira * 0.3, 40, 30.5 + estira, 19.5)
    lz.sombrear(cuerpo, piel, 14.0, LUZ, textura=lz.ruido(2.0, 3, semilla=10561), fuerza_tex=0.25)
    for x in (29, 43, 57):
        junta = lz.trazo([(x - 2, 22), (x + 0.5, 40), (x - 3, 58)], 0.85) * cuerpo
        lz.pintar(junta, piel[0], 0.85)
        if not blanco:
            lz.pintar(lz.trazo([(x - 2, 28), (x + 0.2, 42)], 0.4) * cuerpo, AMBAR[3], 0.65)
        lz.pintar(lz.trazo([(x - 0.6, 23), (x + 1.6, 40), (x - 1.6, 57)], 0.45) * cuerpo, piel[-1], 0.42)
    lz.sombrear(lz.trazo([(14, 34), (8.5, 40), (9.5, 47.5)], 2.2, 1.2), piel[1:], 1.2, LUZ)

    if abierto:
        geoda_ = lz.elipse(42, 25, 16.5, 7.5)
        lz.pintar(geoda_, "#421804" if not blanco else "#ffffff")
        if not blanco:
            for (gx, gy, ga) in ((33, 25, 8), (38, 24, 11), (43, 24, 12), (48, 25, 10), (52, 26, 7)):
                crist = lz.poligono([(gx - 2.6, gy + 3), (gx + 2.6, gy + 3), (gx + 0.5, gy - ga * 0.65)])
                lz.sombrear(crist * geoda_, AMBAR[1:], 2.0, LUZ)
            lz.pintar(geoda_ * (lz.ruido(1.0, 1, semilla=10563) > 0.78), "#ffffff", 0.92)
            lz.sumar_luz(lz.desenfocar(geoda_, 4.5), AMBAR[3], 0.95)
        for lado in (-1, 1):
            placa = lz.poligono([(42 + lado * 15, 27), (42 + lado * 26.5, 5.5), (42 + lado * 30.5, 12), (42 + lado * 21, 31)])
            lz.sombrear(placa, piel[1:], 3.4, LUZ)
    else:
        for (x, alto, ancho) in ((27.5, 13.5, 4.8), (38, 19.0, 5.8), (48.5, 15.5, 5.2), (57.5, 10.5, 4.2)):
            pico = lz.poligono([(x - ancho, 26), (x + ancho, 26), (x + 1.5, 26 - alto)])
            lz.sombrear(pico, ambar, 2.8, LUZ)
            lz.pintar(lz.trazo([(x - 0.5, 25), (x + 1.4, 26 - alto + 1)], 0.45) * pico, "#fff8dc", 0.75)
            if f == 2 and not blanco:
                lz.sumar_luz(lz.desenfocar(pico, 2.4), AMBAR[3], 0.65)

    # Cabeza acorazada y cuerno-taladro helicoidal
    hx, hy = 74 + estira, 40 + baja
    cabeza = lz.poligono([(hx - 12.5, hy - 10.5), (hx + 4.5, hy - 9.5), (hx + 14.5, hy - 2), (hx + 15.5, hy + 6.5), (hx + 4.5, hy + 11.5), (hx - 10.5, hy + 9.5)])
    lz.sombrear(cabeza, piel[1:], 7.5, LUZ, textura=lz.ruido(1.8, 2, semilla=10564), fuerza_tex=0.22)
    lz.sombrear(lz.poligono([(hx - 12, hy - 10), (hx - 16.5, hy - 17.5), (hx - 7, hy - 12)]), piel[1:], 1.8, LUZ)
    lz.sombrear(lz.poligono([(hx - 4.5, hy - 10.5), (hx + 6.5, hy - 8.2), (hx + 3.5, hy - 2.8), (hx - 6.5, hy - 5)]), piel[2:], 2.4, LUZ)

    ang = -0.5 if f != 3 else -0.15
    cx0, cy0 = hx + 12, hy - 1
    largo = 31.5
    punta = (cx0 + np.cos(ang) * largo, cy0 + np.sin(ang) * largo)
    pn = (-np.sin(ang), np.cos(ang))
    cuerno = lz.poligono([(cx0 + pn[0] * 6.8, cy0 + pn[1] * 6.8), punta, (cx0 - pn[0] * 6.8, cy0 - pn[1] * 6.8)])
    lz.sombrear(cuerno, ambar, 3.4, LUZ)
    for t in (0.14, 0.30, 0.46, 0.62, 0.78, 0.90):
        mx, my = cx0 + np.cos(ang) * largo * t, cy0 + np.sin(ang) * largo * t
        surco = lz.trazo([
            (mx + pn[0] * 6.8 * (1 - t), my + pn[1] * 6.8 * (1 - t)),
            (mx - pn[0] * 6.8 * (1 - t) + np.cos(ang) * 3.2, my - pn[1] * 6.8 * (1 - t) + np.sin(ang) * 3.2),
        ], 0.55) * cuerno
        lz.pintar(surco, "#521e04" if not blanco else "#c8c8d0", 0.85)
    lz.pintar(lz.trazo([(cx0 + pn[0] * 2.2, cy0 + pn[1] * 2.2), punta], 0.5) * cuerno, "#fff8e0", 0.7)
    if f in (2, 3) and not blanco:
        lz.sumar_luz(lz.desenfocar(cuerno, 3.2), AMBAR[3], 1.0)
    lz.sombrear(lz.poligono([(hx + 9, hy - 5), (hx + 12.2, hy - 11.5), (hx + 14.2, hy - 4)]), ambar, 1.4, LUZ)

    ox, oy = hx + 3, hy + 1
    if abierto:
        lz.pintar(lz.circulo(ox, oy, 2.7), "#ffffff")
        lz.pintar(lz.trazo([(ox - 1.5, oy - 1.2), (ox + 1.5, oy + 1.2)], 0.48) + lz.trazo([(ox + 1.5, oy - 1.2), (ox - 1.5, oy + 1.2)], 0.48), "#140e18")
    else:
        lz.pintar(lz.circulo(ox, oy, 2.4), "#120c18")
        lz.pintar(lz.circulo(ox, oy, 1.55), AMBAR[4] if f < 2 else "#ff5a20")
        lz.pintar(lz.circulo(ox - 0.4, oy - 0.4, 0.45), "#ffffff")
        lz.pintar(lz.trazo([(ox - 3.5, oy - 3.7), (ox + 2.7, oy - 1.8)], 0.85), piel[0])
    lz.pintar(lz.circulo(hx + 12.5, hy + 4.5, 1.0), piel[0])
    if f == 2 and not blanco:
        lz.pintar(lz.elipse(hx + 19, hy + 6, 3.6, 2.0) + lz.elipse(hx + 23.5, hy + 9, 2.6, 1.4), "#ffe4b8", 0.72)
    return lz.sprite(contorno=0.45)


# ==============================================================================
# MUNDO 2 · SIGILIA
# ==============================================================================

def grimorio_premium(f):
    W, H = 128, 104
    lz = Lienzo(W, H, s=5, semilla=9900 + f)
    cx = 64
    CUERO = psp.CUERO
    ORO = psp.ORO
    PAPEL = psp.PAPEL
    TINTA = psp.TINTA

    if f in (3, 4):
        lz.pintar(lz.desenfocar(lz.elipse(cx, 92, 51, 8.5), 2.0), TINTA[2], 0.88)
        tapa = lz.poligono([(11, 65.5), (117, 65.5), (123, 96.5), (5, 96.5)])
        lz.sombrear(tapa, CUERO, 7.0, LUZ)
        for (x, y) in ((14, 68), (114, 68), (9, 94), (119, 94)):
            lz.sombrear(lz.circulo(x, y, 3.8), ORO, 2.2, LUZ)
        izq = lz.poligono([(18, 62), (cx - 1, 66), (cx - 1, 92), (12, 90)])
        der = lz.poligono([(cx + 1, 66), (110, 62), (116, 90), (cx + 1, 92)])
        lz.sombrear(izq, PAPEL, 11, LUZ)
        lz.sombrear(der, PAPEL[:5], 11, LUZ)
        for k in range(6):
            y = 69 + k * 3.6
            lz.pintar(lz.trazo([(22 - k * 0.8, y), (cx - 6, y + 1.0)], 0.4) * izq, TINTA[2], 0.82)
            lz.pintar(lz.trazo([(cx + 6, y + 1.0), (106 + k * 0.8, y)], 0.4) * der, TINTA[2], 0.82)
        lz.pintar(lz.trazo([(84, 63), (88, 70), (83, 76), (90, 83), (86, 90)], 0.75), TINTA[0])
        trozo = lz.poligono([(88, 62), (104, 53.5), (108.5, 62), (92, 70)])
        lz.sombrear(trozo, PAPEL[2:], 3.2, LUZ)
        psp._ojo(lz, 40, 78, 4.5, f, espiral=True)
        psp._ojo(lz, 100, 78, 4.5, f, espiral=True)
        lomo = lz.poligono([(cx - 2.8, 64), (cx + 2.8, 64), (cx + 2.8, 94), (cx - 2.8, 94)])
        lz.sombrear(lomo, CUERO[1:], 2.2, LUZ)
        pluma = lz.trazo([(cx, 70), (cx + 10, 44), (cx + 13.5, 29.5)], 1.3, 4.5)
        lz.sombrear(pluma, ORO[2:], 2.4, LUZ)
        lz.pintar(lz.trazo([(cx, 70), (cx + 12.5, 31.5)], 0.35), ORO[1])
        lz.sumar_luz(lz.desenfocar(pluma, 2.8), "#ffe890", 0.65)
        if f == 4:
            lz.pintar((lz.alfa > 0.5) * 1.0, "#ffffff", 0.82)
        return lz.sprite(contorno=0.5)

    sube = 1.5 if f == 1 else 0.0
    abre = 6 if f == 2 else 0
    # Tapas de cuero real púrpura con fileteado de oro, cantoneras repujadas y cierres
    for lado in (-1, 1):
        p_tapa = [
            (cx + lado * 2, 34 - sube),
            (cx + lado * (54 + abre), 20 - sube - abre * 0.6),
            (cx + lado * (58 + abre), 78 - sube),
            (cx + lado * 2, 92 - sube),
        ]
        tapa = lz.poligono(p_tapa)
        lz.sombrear(tapa, CUERO if lado < 0 else CUERO[:5], 13, LUZ, rebote=("#8844bc", 0.34))
        filete = np.clip(
            lz.trazo([p_tapa[0], p_tapa[1]], 0.7) + lz.trazo([p_tapa[1], p_tapa[2]], 0.7) + lz.trazo([p_tapa[2], p_tapa[3]], 0.7),
            0, 1,
        ) * tapa
        lz.pintar(filete, ORO[3], 0.75)
        for (x, y) in ((cx + lado * (53 + abre), 22 - sube - abre * 0.6), (cx + lado * (57 + abre), 76 - sube)):
            lz.sombrear(lz.circulo(x, y, 4.6), ORO, 2.6, LUZ)
            lz.pintar(lz.circulo(x, y, 1.5), "#a855f7")
        broche = lz.poligono([
            (cx + lado * (55 + abre), 44 - sube), (cx + lado * (62.5 + abre), 46 - sube),
            (cx + lado * (62.5 + abre), 54 - sube), (cx + lado * (56 + abre), 56 - sube),
        ])
        lz.sombrear(broche, ORO, 2.2, LUZ)

    # Bloques de hojas de pergamino escalonadas
    paginas = np.zeros((lz.H, lz.W))
    for lado in (-1, 1):
        for k in range(4):
            d = k * 1.3
            hoja = lz.poligono([
                (cx + lado * 1.5, 31 - sube + d),
                (cx + lado * (50.5 + abre - d), 19 - sube - abre * 0.6 + d),
                (cx + lado * (53.5 + abre - d), 73 - sube + d * 0.4),
                (cx + lado * 1.5, 87 - sube + d * 0.4),
            ])
            lz.sombrear(hoja, PAPEL[min(k, 2):min(k, 2) + 4] if k else PAPEL, 15, LUZ)
            if k == 0:
                paginas = np.clip(paginas + hoja, 0, 1)
        lz.pintar(lz.trazo([(cx + lado * 4, 34 - sube), (cx + lado * 5, 84 - sube)], 2.8) * paginas, PAPEL[1], 0.6)

    # Círculos rúnicos iluminados en torno a los ojos, capitulares de pan de oro y caligrafía
    for lado in (-1, 1):
        ox, oy = cx + lado * 24, 53 - sube
        sello_r = (np.abs(np.hypot(lz.x - ox, lz.y - oy) - 9.2) < 0.55) * paginas
        lz.pintar(sello_r, ORO[2] if f != 2 else "#e86828", 0.72)
        for k in range(8):
            y = 29.5 - sube + k * 6.2
            if 43.5 < y + sube < 62.5:
                continue
            largo = 38 - (k % 3) * 6
            lz.pintar(lz.trazo([(cx + lado * 9, y + 0.6), (cx + lado * (9 + largo), y - 2.2 - abre * 0.2)], 0.48) * paginas, TINTA[2], 0.88)
        for x in (cx + lado * 20, cx + lado * 34):
            lz.pintar(lz.trazo([(x, 79 - sube), (x + 0.3, 86 - sube + (4.5 if f == 2 else 0))], 1.0, 0.3), TINTA[1])

    cap = lz.poligono([(cx - 46.5, 25.5 - sube), (cx - 37.5, 23.5 - sube), (cx - 37.5, 33.5 - sube), (cx - 46.5, 35.5 - sube)])
    lz.sombrear(cap * paginas, ORO[1:], 2.4, LUZ)
    lz.pintar(lz.trazo([(cx - 44, 33 - sube), (cx - 42, 26 - sube), (cx - 40, 32 - sube)], 0.5) * paginas, "#98243a")

    psp._ojo(lz, cx - 24, 53 - sube, 5.4, f)
    psp._ojo(lz, cx + 24, 53 - sube, 5.4, f)
    if f == 2:
        lz.pintar(lz.trazo([(cx, 40), (cx - 1, 60), (cx + 1, 88)], 3.2, 1.7), TINTA[1])
        for lado in (-1, 1):
            vuela = lz.poligono([(cx + lado * 8, 26), (cx + lado * 40.5, 5.5), (cx + lado * 46.5, 16), (cx + lado * 12, 34)])
            lz.sombrear(vuela, PAPEL[1:], 4.5, LUZ)
            lz.pintar(lz.trazo([(cx + lado * 14, 27), (cx + lado * 40, 12)], 0.45) * vuela, "#d85020", 0.8)

    # Lomo repujado y marcapáginas de seda carmesí/oro
    cinta = lz.trazo([(cx - 1, 91 - sube), (cx - 4, 98 - sube), (cx - 2, 102 - sube)], 1.5, 0.8)
    lz.sombrear(cinta, ["#4a1024", "#881e42", "#c83864", ORO[3]], 1.0, LUZ)
    lomo = lz.poligono([(cx - 3.8, 28 - sube), (cx + 3.8, 28 - sube), (cx + 3.8, 94 - sube), (cx - 3.8, 94 - sube)])
    lz.sombrear(lomo, CUERO[1:], 2.8, LUZ)
    for y in (38, 56, 74):
        nervio = lz.poligono([(cx - 4.3, y - sube), (cx + 4.3, y - sube), (cx + 4.3, y + 2.6 - sube), (cx - 4.3, y + 2.6 - sube)])
        lz.sombrear(nervio, ORO, 1.2, LUZ)

    # La Pluma del Primer Nombre
    canon = lz.trazo([(cx, 32 - sube), (cx + 1.6, 5.5 - sube)], 1.2, 0.65)
    barbas = lz.poligono([
        (cx + 0.5, 24.5 - sube), (cx - 6.0, 16 - sube), (cx - 4.8, 5.5 - sube),
        (cx + 2.0, 1.0 - sube), (cx + 8.0, 7 - sube), (cx + 6.8, 17.5 - sube),
    ])
    lz.sombrear(barbas, ORO[2:], 3.5, LUZ)
    for k in range(6):
        y = 20.5 - sube - k * 3.2
        lz.pintar(lz.trazo([(cx + 1, y), (cx - 4.6, y - 2.8)], 0.28) * barbas, ORO[1], 0.82)
        lz.pintar(lz.trazo([(cx + 1, y), (cx + 6.2, y - 2.8)], 0.28) * barbas, ORO[1], 0.82)
    lz.pintar(canon, ORO[5])
    lz.sumar_luz(lz.desenfocar(barbas, 3.2), "#ffe890", 0.65)
    return lz.sprite(contorno=0.5)


def mano_grimorio_premium(f):
    W, H = 48, 56
    lz = Lienzo(W, H, s=6, semilla=9940 + f)
    TINTA = psp.TINTA
    ORO = psp.ORO
    if f == 1:
        lz.pintar(lz.desenfocar(lz.elipse(24, 46, 22, 7.2), 1.2), TINTA[2], 0.92)
        palma = lz.elipse(24, 42, 12.5, 7.2)
        lz.sombrear(palma, TINTA[1:], 4.5, LUZ)
        lz.pintar(lz.circulo(24, 41, 2.4), "#b888f8", 0.45)
        for (x, y) in ((8, 36), (15, 30), (24, 28), (33, 30), (40, 36)):
            dedo = lz.trazo([(24 + (x - 24) * 0.45, 40), (x, y)], 4.2, 2.5)
            lz.sombrear(dedo, TINTA[1:], 2.0, LUZ)
            dx, dy = x - 24, y - 40
            n = (dx * dx + dy * dy) ** 0.5
            garra = lz.poligono([(x - dy / n * 2.0, y + dx / n * 2.0), (x + dy / n * 2.0, y - dx / n * 2.0), (x + dx / n * 7.4, y + dy / n * 7.4)])
            lz.sombrear(garra, ORO[1:], 1.2, LUZ)
            lz.pintar(lz.trazo([(x, y), (x + dx / n * 5.2, y + dy / n * 5.2)], 0.3), ORO[0])
        return lz.sprite(contorno=0.5)

    lz.pintar(lz.elipse(24, 53, 13.5, 3.2), TINTA[2], 0.92)
    brazo = lz.trazo([(24, 54), (22, 40), (24, 28)], 9.4, 7.2)
    lz.sombrear(brazo, TINTA[1:], 4.5, LUZ)
    lz.pintar(lz.trazo([(20.8, 50), (19.8, 38), (21.4, 30)], 0.7) * brazo, TINTA[5], 0.68)
    palma = lz.elipse(24, 23, 9.8, 8.2)
    lz.sombrear(palma, TINTA[1:], 5.5, LUZ)
    sello_p = (np.abs(np.hypot(lz.x - 24, lz.y - 23) - 4.2) < 0.55) * palma
    lz.pintar(sello_p, ORO[3], 0.65)
    for (x, y) in ((9, 22), (13, 10), (23, 5), (33, 9), (39, 20)):
        dedo = lz.trazo([(24 + (x - 24) * 0.5, 22 + (y - 22) * 0.35), (x, y)], 4.4, 2.5)
        lz.sombrear(dedo, TINTA[1:], 2.0, LUZ)
        dx, dy = x - 24, y - 24
        n = (dx * dx + dy * dy) ** 0.5
        garra = lz.poligono([(x - dy / n * 2.0, y + dx / n * 2.0), (x + dy / n * 2.0, y - dx / n * 2.0), (x + dx / n * 7.8, y + dy / n * 7.8)])
        lz.sombrear(garra, ORO[1:], 1.2, LUZ)
        lz.pintar(lz.trazo([(x, y), (x + dx / n * 5.2, y + dy / n * 5.2)], 0.28), ORO[0])
        lz.pintar(lz.circulo(x + dx / n * 1.8, y + dy / n * 1.8, 0.55), ORO[0])
    for (x, y) in ((18, 44), (28, 48)):
        lz.pintar(lz.trazo([(x, y), (x, y + 3.8)], 0.95, 0.3), TINTA[1])
    return lz.sprite(contorno=0.5)


def pweza_premium(f):
    W, H = 80, 80
    lz = Lienzo(W, H, s=5, semilla=9400 + f)
    CRISTAL = pc.CRISTAL
    CALAMAR = pc.CALAMAR
    LATON = pc.LATON

    if f in (3, 4):
        lz.pintar(lz.desenfocar(lz.elipse(36, 70, 34.5, 7.2), 1.5), CRISTAL[1], 0.92)
        globo = lz.elipse(50, 54, 20.5, 16.5)
        lz.sombrear(globo, CRISTAL, 8.0, LUZ)
        lz.pintar(lz.elipse(50, 58, 17.5, 11.2) * globo, CRISTAL[2], 0.72)
        lz.pintar(lz.trazo([(39, 44), (55, 40.5), (63, 46)], 0.9) * globo, CRISTAL[5], 0.8)
        for g in ([(46, 40), (50, 48), (47, 56)], [(60, 45), (56, 52)]):
            lz.pintar(lz.trazo(g, 0.4), "#e8e0ff", 0.8)
        base = lz.poligono([(68, 41.5), (74.5, 43.5), (74.5, 66.5), (68, 68.5)])
        lz.sombrear(base, LATON, 2.0, LUZ)
        cuello = lz.poligono([(22, 46.5), (31, 44.5), (31, 63.5), (22, 61.5)])
        lz.sombrear(cuello, CRISTAL[1:], 2.5, LUZ)
        aro = lz.elipse(22, 54, 3.2, 9.8)
        lz.sombrear(aro, LATON, 1.8, LUZ)
        for (pts, g) in (([(18, 58), (10, 64), (4, 62)], 2.6), ([(18, 61), (14, 69), (7, 72)], 2.4), ([(19, 56), (12, 52), (6, 54)], 2.2)):
            lz.sombrear(lz.trazo(pts, g, 0.85), CALAMAR, 1.5, LUZ)
        cab = lz.elipse(16, 52, 9.4, 8.2)
        lz.sombrear(cab, CALAMAR, 4.5, LUZ)
        pc._ojo(lz, 12, 50, 2.7, f, mareado=True)
        pc._ojo(lz, 19, 49, 2.7, f, mareado=True)
        forma = np.clip(globo + base + cuello + aro + cab, 0, 1)
        if f == 4:
            lz.pintar(forma, "#ffffff", 0.82)
        return lz.sprite(contorno=0.5)

    sube = 1.2 if f == 1 else 0.0
    # Peana real de latón repujado con garras de león/pulpo y filigrana
    base = lz.poligono([(21, 69.5 - sube), (59, 69.5 - sube), (63, 77.2 - sube), (17, 77.2 - sube)])
    lz.sombrear(base, LATON, 2.8, LUZ, textura=((lz.x % 5.5) < 0.8) * 1.0, fuerza_tex=-0.28)
    for gx in (19, 40, 61):
        garra_b = lz.elipse(gx, 76.5 - sube, 3.2, 1.8)
        lz.sombrear(garra_b, LATON[2:], 1.2, LUZ)

    # Globo de cristal facetado con costillas verticales sutiles
    globo = lz.elipse(40, 50 - sube, 22.5, 21.2)
    costillas = (np.abs(np.sin((lz.x - 40) * 0.26)) > 0.92) * 1.0
    lz.sombrear(globo, CRISTAL, 9.0, LUZ, textura=costillas, fuerza_tex=0.14)
    tinta = lz.elipse(40, 54 - sube, 19.5, 16.2) * globo
    lz.pintar(tinta, CRISTAL[2], 0.65)
    if f == 2:
        burbujas = (lz.ruido(1.6, 2, semilla=9450) > 0.70) * tinta
        lz.pintar(burbujas, "#d8a8ff", 0.85)

    # Calamar real dentro del tintero con manchas bioluminiscentes
    cab = lz.elipse(40, 45.5 - sube, 11.5, 13.5) * globo
    lz.sombrear(cab, CALAMAR[:5], 4.8, LUZ)
    lz.pintar(cab * (lz.ruido(1.8, 2, semilla=9452) > 0.68), "#f0c8ff", 0.45)
    lz.pintar(cab, CRISTAL[3], 0.30)
    for k in range(4):
        x0 = 29.5 + k * 6.8
        lz.sombrear(
            lz.trazo([(x0, 56 - sube), (x0 + (2.2 if k % 2 else -2.2), 63.5 - sube), (x0 + (4.2 if k % 2 else -4.2), 61 - sube)], 1.8, 0.7) * globo,
            CALAMAR[1:], 1.0, LUZ,
        )
    pc._ojo(lz, 33.8, 46 - sube, 3.8, f)
    pc._ojo(lz, 46.2, 46 - sube, 3.8, f)

    # Doble reflejo especular de cristal soplado y montura lateral de latón
    lz.pintar(lz.trazo([(25.5, 39 - sube), (29.5, 33 - sube), (37, 30.8 - sube)], 1.15) * globo, "#ffffff", 0.75)
    lz.pintar(lz.circulo(26.5, 44.5 - sube, 1.15) * globo, "#ffffff", 0.85)
    lz.pintar(lz.trazo([(55, 58 - sube), (58.5, 50 - sube)], 0.7) * globo, CRISTAL[5], 0.48)
    for g in ([(50, 33 - sube), (54, 40 - sube), (52, 47 - sube)], [(54, 40 - sube), (59, 43 - sube)], [(24, 55 - sube), (28, 60 - sube)]):
        lz.pintar(lz.trazo(g, 0.38), "#e0d8f8", 0.78)

    # Cuello de cristal y corona real de latón con remaches
    cuello = lz.poligono([(30.5, 30 - sube), (49.5, 30 - sube), (47.5, 21.8 - sube), (32.5, 21.8 - sube)])
    lz.sombrear(cuello, CRISTAL[1:], 2.5, LUZ)
    collar_laton = lz.poligono([(30, 31 - sube), (50, 31 - sube), (49.5, 28.5 - sube), (30.5, 28.5 - sube)])
    lz.sombrear(collar_laton, LATON, 1.4, LUZ)
    aro = lz.elipse(40, 21 - sube, 10.5, 3.4)
    lz.sombrear(aro, LATON, 1.8, LUZ)
    lz.pintar(lz.elipse(40, 21 - sube, 7.2, 1.9), CRISTAL[0])
    if f == 2:
        for x in (34.5, 40.0, 45.5):
            lz.pintar(lz.trazo([(x, 21 - sube), (x + 0.5, 28.5 - sube)], 1.1, 0.6), "#6a3aa8")
    for x in range(29, 52, 3):
        lz.pintar(lz.circulo(x, 70.2 - sube, 0.8), LATON[5])
    return lz.sprite(contorno=0.5)


def tentaculo_premium(f):
    W, H = 24, 64
    lz = Lienzo(W, H, s=6, semilla=9500 + f)
    CALAMAR = pc.CALAMAR
    LATON = pc.LATON
    ESCARCHA = pc.ESCARCHA
    if f == 0:
        puntos = [(12, 64), (12, 54), (13, 47)]
    elif f == 2:
        puntos = [(12, 64), (10, 48), (12, 30), (17, 16), (19, 8)]
    else:
        puntos = [(12, 64), (12.5, 46), (11.5, 28), (12, 12)]
    cuerpo = lz.trazo(puntos, 8.8, 3.3)
    lz.sombrear(cuerpo, CALAMAR, 3.6, LUZ, textura=((lz.y % 4.8) < 0.8) * 1.0, fuerza_tex=-0.22)
    for i in range(1, len(puntos)):
        ax, ay = puntos[i - 1]
        bx, by = puntos[i]
        for t in (0.28, 0.72):
            vx, vy = ax + (bx - ax) * t + 2.3, ay + (by - ay) * t
            lz.sombrear(lz.circulo(vx, vy, 1.45 - i * 0.12) * cuerpo, CALAMAR[3:], 0.8, LUZ)
            lz.pintar(lz.circulo(vx, vy, 0.55) * cuerpo, CALAMAR[0])
    px, py = puntos[-1]
    dx, dy = px - puntos[-2][0], py - puntos[-2][1]
    n = (dx * dx + dy * dy) ** 0.5
    ux, uy = dx / n, dy / n
    virola = lz.trazo([(px - ux * 1.2, py - uy * 1.2), (px + ux * 1.2, py + uy * 1.2)], 3.5)
    lz.sombrear(virola, LATON[1:], 1.2, LUZ)
    punta = (px + ux * 9.4, py + uy * 9.4)
    pluma = lz.poligono([(px - uy * 3.4, py + ux * 3.4), (px + uy * 3.4, py - ux * 3.4), punta])
    lz.sombrear(pluma, LATON, 1.5, LUZ)
    lz.pintar(lz.trazo([(px + ux * 2, py + uy * 2), (punta[0] - ux * 1.4, punta[1] - uy * 1.4)], 0.32), LATON[0])
    lz.pintar(lz.circulo(px + ux * 2.4, py + uy * 2.4, 0.85), LATON[0])
    forma = np.clip(cuerpo + pluma + virola, 0, 1)
    if f == 3:
        lz.pintar(forma * (lz.ruido(1.0, 2, semilla=9599) > 0.38), ESCARCHA[2], 0.78)
        lz.pintar(forma, ESCARCHA[1], 0.28)
        for (x, y) in ((8, 40), (8, 24), (9, 50)):
            lz.pintar(lz.trazo([(x, y), (x - 0.4, y + 4.4)], 0.75, 0.08), ESCARCHA[3])
    return lz.sprite(contorno=0.5)


def kengele_premium(f):
    W, H = 96, 96
    lz = Lienzo(W, H, s=5, semilla=9700 + f)
    BRONCE = po.BRONCE
    MADERA = po.MADERA
    LATON = po.LATON
    TINTA = po.TINTA
    HIELO = po.HIELO
    VERDIN = po.VERDIN
    NIEVE = po.NIEVE

    if f in (3, 4):
        cuerpo = lz.poligono([(22, 52), (30, 44), (60, 50), (76, 56), (80, 66), (76, 76), (60, 82), (30, 90), (22, 82)])
        lz.sombrear(cuerpo, BRONCE, 13, LUZ, rebote=("#6844a0", 0.35))
        po._constelaciones(lz, cuerpo, 52, 66, 9731)
        for x in (36, 44, 66):
            lz.pintar(lz.trazo([(x, 45 + (x - 30) * 0.2), (x, 89 - (x - 30) * 0.27)], 0.65) * cuerpo, BRONCE[1], 0.75)
            lz.pintar(lz.trazo([(x + 0.9, 45 + (x - 30) * 0.2), (x + 0.9, 89 - (x - 30) * 0.27)], 0.35) * cuerpo, BRONCE[5], 0.55)
        boca = lz.elipse(24, 67, 6.8, 16.8)
        lz.pintar(boca, TINTA[0])
        lz.pintar(boca * (1 - lz.elipse(25.6, 67, 5.9, 15.3)), BRONCE[4])
        po._ojo_k(lz, 24, 60, f, espiral=True)
        po._ojo_k(lz, 25, 73, f, espiral=True)
        yugo = lz.poligono([(78, 52), (86.5, 50), (88.5, 82), (80, 80)])
        lz.sombrear(yugo, MADERA, 3.0, LUZ, textura=((lz.y % 3) < 0.6) * 1.0, fuerza_tex=-0.28)
        for y in (56, 76):
            lz.sombrear(lz.poligono([(77, y - 2), (89, y - 2.5), (89, y + 1.5), (77, y + 2)]), LATON, 1.0, LUZ)
        lz.pintar(lz.elipse(12, 90, 11.5, 3.4), TINTA[2], 0.9)
        bad = lz.trazo([(21, 78), (13, 84), (8, 86)], 2.4, 3.8)
        lz.sombrear(bad, TINTA[1:], 2.2, LUZ)
        lz.pintar(bad * (lz.ruido(1.2, 2, semilla=9733) > 0.52), HIELO[1], 0.75)
        lz.pintar(lz.trazo([(10, 83), (8, 86), (10, 89)], 0.4), HIELO[3])
        for (x, y) in ((5, 80), (16, 91), (3, 88)):
            lz.pintar(lz.poligono([(x, y), (x + 2.4, y + 0.8), (x + 0.6, y + 2.6)]), HIELO[2])
        if f == 4:
            lz.pintar((lz.alfa > 0.5) * 1.0, "#ffffff", 0.82)
        return lz.sprite(contorno=0.5)

    cx = 48
    yugo = lz.poligono([(cx - 20.5, 6), (cx + 20.5, 6), (cx + 22.5, 16), (cx - 22.5, 16)])
    lz.sombrear(yugo, MADERA, 3.4, LUZ, textura=((lz.x % 3) < 0.6) * 1.0, fuerza_tex=-0.28)
    for x in (cx - 15, cx, cx + 15):
        ancho_h = 2.6 if x != cx else 2.0
        lz.sombrear(lz.poligono([(x - ancho_h, 5), (x + ancho_h, 5), (x + ancho_h, 17), (x - ancho_h, 17)]), LATON, 1.1, LUZ)
        if x != cx:
            arg = lz.circulo(x, 3.5, 3.3) * (1 - lz.circulo(x, 3.5, 1.7))
            lz.sombrear(arg, LATON, 1.0, LUZ)
    for x in (cx - 6.5, cx, cx + 6.5):
        asa = lz.elipse(x, 17.5, 3.2, 4.2) * (1 - lz.elipse(x, 18, 1.4, 2.2))
        lz.sombrear(asa, BRONCE, 1.2, LUZ)

    cuerpo = lz.poligono([
        (cx - 13.5, 22), (cx + 13.5, 22), (cx + 18.5, 30), (cx + 21.5, 52),
        (cx + 27.5, 70), (cx + 34.5, 80), (cx - 34.5, 80), (cx - 27.5, 70),
        (cx - 21.5, 52), (cx - 18.5, 30),
    ])
    cuerpo = np.clip(cuerpo + lz.elipse(cx, 26, 16.5, 7.2), 0, 1)
    lz.sombrear(cuerpo, BRONCE, 17, LUZ, rebote=("#6844a8", 0.38))

    # Frisos astrales repujados en bronce y latón
    for y in (32.5, 36.0, 68.0, 72.0):
        lz.pintar(lz.trazo([(cx - 40, y), (cx + 40, y)], 0.7) * cuerpo, BRONCE[0], 0.78)
        lz.pintar(lz.trazo([(cx - 40, y + 0.95), (cx + 40, y + 0.95)], 0.4) * cuerpo, LATON[-1], 0.62)
    friso_runas = cuerpo * (lz.y > 68.6) * (lz.y < 71.4) * (((lz.x + 2) % 6) < 2.2)
    lz.pintar(friso_runas, LATON[4], 0.55)

    po._constelaciones(lz, cuerpo, cx, 50, 9730)
    lz.pintar(lz.trazo([(cx - 13.5, 26.5), (cx - 18, 42), (cx - 22.5, 62)], 1.6, 0.7) * cuerpo, "#fff4d0", 0.58)
    lz.pintar(cuerpo * (lz.y > 73) * (lz.ruido(2.2, 2, semilla=9734) > 0.48), VERDIN[3], 0.65)
    lz.pintar(lz.elipse(cx - 3, 22.5, 11.5, 2.6) * (lz.ruido(1.5, 2, semilla=9735) > 0.34), NIEVE[2], 0.92)

    labio = lz.elipse(cx, 80, 34.5, 7.2)
    lz.sombrear(labio, BRONCE[1:], 3.4, LUZ)
    lz.pintar(lz.elipse(cx, 80.5, 30.2, 5.3), TINTA[0])

    # Visera abovedada con engaste de latón y ojos rúnicos
    franja = lz.elipse(cx, 50, 15.5, 6.8) * cuerpo
    lz.pintar(franja, TINTA[0], 0.94)
    reb_visera = (lz.elipse(cx, 50, 16.4, 7.6) - franja) * cuerpo
    lz.sombrear(np.clip(reb_visera, 0, 1), LATON[1:], 1.2, LUZ)
    po._ojo_k(lz, cx - 6.5, 50, f)
    po._ojo_k(lz, cx + 6.5, 50, f)

    baja = 8 if f == 2 else 4
    bad = lz.trazo([(cx, 78), (cx, 82 + baja)], 3.2, 5.2)
    bola = lz.circulo(cx, 84 + baja, 5.8)
    badajo = np.clip(bad + bola, 0, 1)
    lz.sombrear(badajo, TINTA[1:], 3.4, LUZ)
    lz.pintar(badajo * (lz.ruido(1.3, 2, semilla=9736) > 0.50), HIELO[1], 0.75)
    lz.pintar(lz.circulo(cx - 1.8, 82.5 + baja, 1.25), HIELO[3])
    if f == 2:
        for x in (cx - 3.5, cx + 2.5):
            lz.pintar(lz.trazo([(x, 88 + baja), (x - 0.3, 92 + baja * 0.4)], 0.95, 0.1), HIELO[2])
    return lz.sprite(contorno=0.5)


def bibliotecario_premium(f):
    W, H = 80, 80
    lz = Lienzo(W, H, s=5, semilla=9500 + f)
    cx = 40
    TELA = ["#100a1c", "#201436", "#362256", "#52347c", "#744ea6", "#9c74d8"]
    ORO = ["#3a2408", "#6a4614", "#a07020", "#d4a034", "#f0cc60", "#fff4bc"]
    TINTA = ["#040208", "#0a0614", "#140e24", "#24183e", "#3a2660"]
    GOLPEADO = ["#584870", "#8872a8", "#bc9ef0", "#eadcff", "#ffffff"]

    baja = {0: 0, 1: -3, 2: -1, 3: -2, 4: 10, 5: 2, 6: 18}[f]
    alzar_puntero = (f == 2)
    dispara = (f == 3)
    aturdido = (f == 4)
    golpeado = (f == 5)
    derrotado = (f == 6)
    paleta_tela = GOLPEADO if golpeado else TELA
    y_centro = 40 + baja

    if derrotado:
        suelo = lz.elipse(cx, 68, 26.5, 8.2)
        lz.sombrear(suelo, paleta_tela, 4.5, LUZ)
        lz.pintar(suelo * (lz.distancia(1 - suelo) < 1.8), ORO[3], 0.7)
        capucha_caida = lz.elipse(cx - 6, 64, 12.2, 7.2)
        lz.sombrear(capucha_caida, paleta_tela, 3.5, LUZ)
        lz.sombrear(lz.poligono([(cx + 8, 66), (cx + 26, 68), (cx + 24, 72), (cx + 6, 70)]), paleta_tela, 2.2, LUZ)
        puntero = lz.trazo([(cx + 18, 70), (cx + 34.5, 69)], 1.3, 0.45)
        lz.sombrear(puntero, ORO, 1.2, LUZ)
        lz.sumar_luz(lz.desenfocar(lz.circulo(cx - 4, 64, 5), 3), "#f0cc60", 0.45)
        return lz.sprite(contorno=0.5)

    # Halo arcano tenue bajo el ruedo (sin óvalo negro opaco)
    lz.sumar_luz(lz.desenfocar(lz.elipse(cx, 72, 16, 3.2), 2.5), "#7a44c8", 0.28)

    y_hombros = y_centro - 14
    y_borde = y_centro + 25
    if aturdido:
        pts_toga = [
            (cx - 14, y_hombros + 4), (cx + 14, y_hombros + 4),
            (cx + 24.5, y_borde), (cx + 12, y_borde - 2), (cx, y_borde + 2),
            (cx - 12, y_borde - 2), (cx - 24.5, y_borde),
        ]
    else:
        ond = 2.2 if f == 1 else -2.0
        pts_toga = [
            (cx - 15.5, y_hombros), (cx + 15.5, y_hombros),
            (cx + 26.5 + (3 if dispara else 0), y_borde - 3),
            (cx + 14, y_borde + ond), (cx + 2, y_borde - 2),
            (cx - 12, y_borde + ond), (cx - 26.5, y_borde - 2),
        ]

    toga = lz.poligono(pts_toga)
    pliegues = (np.sin((lz.x - cx) * 0.48 + lz.y * 0.08) > 0.35) * 1.0
    lz.sombrear(toga, paleta_tela, 9.5, LUZ, textura=pliegues, fuerza_tex=0.24)

    # Estola archivística bordada en oro con glifos rúnicos y cenefa inferior
    if not golpeado:
        for lado in (-1, 1):
            estola = lz.trazo([(cx + lado * 5.5, y_hombros + 2), (cx + lado * 8.5, y_borde - 2)], 2.1, 2.8) * toga
            lz.sombrear(estola, ORO[1:], 1.2, LUZ)
            runas_e = estola * (((lz.y + lado * 2) % 5.5) < 1.3)
            lz.pintar(runas_e, TELA[1], 0.72)
        broche_pecho = lz.poligono([(cx, y_hombros + 5), (cx + 4.2, y_hombros + 9), (cx, y_hombros + 13), (cx - 4.2, y_hombros + 9)])
        lz.sombrear(broche_pecho, ORO[1:], 1.6, LUZ)
        lz.pintar(lz.circulo(cx, y_hombros + 9, 1.3), "#d8b4fe")

    borde_dorado = toga * (lz.distancia(1 - toga) < 2.2) * (lz.y > y_borde - 6.5)
    lz.pintar(borde_dorado, ORO[3] if not golpeado else "#ffffff", 0.92)

    # Manga izquierda con bocamanga bordada
    manga_izq = lz.poligono([
        (cx - 13, y_hombros + 4), (cx - 28.5, y_centro + 4),
        (cx - 32.5, y_centro + 14), (cx - 22, y_centro + 13.5), (cx - 11, y_hombros + 16),
    ])
    lz.sombrear(manga_izq, paleta_tela, 5.5, LUZ)
    lz.pintar(lz.trazo([(cx - 31.5, y_centro + 12), (cx - 23, y_centro + 12)], 0.7) * manga_izq, ORO[3], 0.8)
    lz.pintar(lz.elipse(cx - 27, y_centro + 14, 4.2, 2.1), TINTA[0])

    # Manga derecha + Puntero Astral de Oro con astrolabio en la punta
    if alzar_puntero:
        manga_der = lz.poligono([
            (cx + 12, y_hombros + 2), (cx + 28.5, y_centro - 10),
            (cx + 34.5, y_centro - 2), (cx + 24, y_centro + 2), (cx + 10, y_hombros + 16),
        ])
        lz.sombrear(manga_der, paleta_tela, 5.5, LUZ)
        lz.pintar(lz.elipse(cx + 30, y_centro - 4, 4.2, 2.1), TINTA[0])
        puntero = lz.trazo([(cx + 29, y_centro - 4), (cx + 46, y_centro - 24)], 1.9, 0.5)
        lz.sombrear(puntero, ORO, 1.4, LUZ)
        aro_p = np.clip(lz.circulo(cx + 45.5, y_centro - 23.5, 3.0) - lz.circulo(cx + 45.5, y_centro - 23.5, 1.6), 0, 1)
        lz.sombrear(aro_p, ORO[2:], 0.8, LUZ)
        lz.sumar_luz(lz.desenfocar(lz.circulo(cx + 46, y_centro - 24, 4.2), 2.2), "#fff0b0", 0.9)
    elif dispara:
        manga_der = lz.poligono([
            (cx + 12, y_hombros + 4), (cx + 32.5, y_centro),
            (cx + 36.5, y_centro + 8), (cx + 24, y_centro + 10), (cx + 10, y_hombros + 16),
        ])
        lz.sombrear(manga_der, paleta_tela, 5.5, LUZ)
        lz.pintar(lz.elipse(cx + 31, y_centro + 8, 4.2, 2.1), TINTA[0])
        puntero = lz.trazo([(cx + 30, y_centro + 8), (cx + 52, y_centro + 6)], 1.9, 0.5)
        lz.sombrear(puntero, ORO, 1.4, LUZ)
        destello = lz.circulo(cx + 52, y_centro + 6, 3.8)
        lz.pintar(destello, "#e9d5ff")
        lz.sumar_luz(lz.desenfocar(destello, 3.2), "#a855f7", 1.0)
    else:
        manga_der = lz.poligono([
            (cx + 13, y_hombros + 4), (cx + 28.5, y_centro + 4),
            (cx + 32.5, y_centro + 14), (cx + 22, y_centro + 13.5), (cx + 11, y_hombros + 16),
        ])
        lz.sombrear(manga_der, paleta_tela, 5.5, LUZ)
        lz.pintar(lz.elipse(cx + 27, y_centro + 14, 4.2, 2.1), TINTA[0])
        if not aturdido:
            puntero = lz.trazo([(cx + 28, y_centro + 14), (cx + 38.5, y_centro - 4.5)], 1.8, 0.5)
            lz.sombrear(puntero, ORO, 1.4, LUZ)
            lz.pintar(lz.circulo(cx + 38.5, y_centro - 4.5, 1.3), ORO[-1])

    # Capucha de armiño con ribete de oro y vacío interior profundo
    y_capucha = y_hombros - 5
    for dx in (-10.2, 10.2):
        oreja = lz.elipse(cx + dx, y_capucha - 14, 4.2, 5.8)
        lz.sombrear(oreja, paleta_tela, 3.2, LUZ)
        lz.pintar(lz.circulo(cx + dx, y_capucha - 17.5, 1.5), "#f6f0ff" if not golpeado else "#ffffff", 0.75)

    capucha = lz.elipse(cx, y_capucha, 15.5, 16.5)
    lz.sombrear(capucha, paleta_tela, 8.5, LUZ)
    hueco = lz.elipse(cx, y_capucha + 1.2, 9.4, 10.4)
    ribete_c = np.clip(lz.elipse(cx, y_capucha + 1.2, 10.8, 11.8) - hueco, 0, 1) * capucha
    lz.pintar(ribete_c, ORO[3] if not golpeado else "#ffffff", 0.72)
    lz.pintar(hueco, TINTA[0])

    if not aturdido:
        for dx in (-4.2, 4.2):
            ojo = lz.elipse(cx + dx, y_capucha + (0 if not alzar_puntero else -1), 1.6, 2.4)
            lz.sumar_luz(lz.desenfocar(ojo, 2.8), "#c084fc", 0.85)
            lz.pintar(ojo, "#ffffff")
    else:
        ojo1 = lz.elipse(cx - 3.2, y_capucha + 2, 1.2, 1.2)
        ojo2 = lz.elipse(cx + 4.2, y_capucha + 3, 1.2, 1.2)
        lz.pintar(ojo1 + ojo2, "#a78bfa", 0.65)

    return lz.sprite(contorno=0.5)


def libro_escudo_premium(f):
    W, H = 24, 24
    lz = Lienzo(W, H, s=6, semilla=9600 + f)
    cx, cy = 12, 12
    ORO = psp.ORO
    PAPEL = psp.PAPEL
    TINTA = psp.TINTA
    angulo_ala = [0, 2, 4, 2][f]
    colores_tomo = [["#360c18", "#68182e", "#9c2c48"], ["#160e30", "#2c1c5c", "#4c3490"], ["#0e2418", "#1c4830", "#32744e"], ["#2e1808", "#5c3214", "#8e5224"]][f % 4]

    cubierta = lz.poligono([
        (cx - 8.5, cy + 2 + angulo_ala), (cx, cy - 2.4 - angulo_ala * 0.5),
        (cx + 8.5, cy + 2 + angulo_ala), (cx, cy + 6.4 + angulo_ala * 0.5),
    ])
    lz.sombrear(cubierta, colores_tomo + [ORO[3]], 2.5, LUZ)
    hojas = lz.poligono([
        (cx - 7.2, cy + 0.8 + angulo_ala), (cx, cy - 3.2 - angulo_ala * 0.5),
        (cx + 7.2, cy + 0.8 + angulo_ala), (cx, cy + 4.2 + angulo_ala * 0.5),
    ])
    lz.sombrear(hojas, PAPEL, 2.0, LUZ)
    for lado in (-1, 1):
        lz.pintar(lz.circulo(cx + lado * 3.6, cy + 0.5 + angulo_ala * 0.5, 0.9) * hojas, TINTA[2], 0.75)
    lomo = lz.trazo([(cx, cy - 3.2 - angulo_ala * 0.5), (cx, cy + 5.4 + angulo_ala * 0.5)], 1.0)
    lz.sombrear(lomo, ORO[2:], 0.8, LUZ)
    lz.sumar_luz(lz.desenfocar(hojas, 3.0), "#d8b4fe", 0.38)
    return lz.sprite(contorno=0.5)


# ==============================================================================
# MUNDO 1 · RAÍZ (Realce artesanal de micro-bisel y relieve sin tocar siluetas)
# ==============================================================================

RUTAS_RAIZ = [
    "arte/zonas/raiz/cosechadora.png",
    "arte/zonas/raiz/cosechadora/caldera.png",
    "arte/zonas/raiz/cosechadora/chasis.png",
    "arte/zonas/raiz/cosechadora/corazon.png",
    "arte/zonas/raiz/cosechadora/dep_frontal.png",
    "arte/zonas/raiz/cosechadora/dep_techo.png",
    "arte/zonas/raiz/cosechadora/enredaderas.png",
    "arte/zonas/raiz/cosechadora/molinete.png",
    "arte/zonas/raiz/cosechadora/piston.png",
    "arte/zonas/raiz/cosechadora/rueda_g.png",
    "arte/zonas/raiz/cosechadora/rueda_p.png",
    "arte/zonas/raiz/pembe.png",
    "arte/zonas/raiz/konokono.png",
    "arte/zonas/raiz/mzizi_cabeza.png",
    "arte/zonas/raiz/mzizi_cuerpo.png",
    "arte/zonas/raiz/kambare.png",
    "arte/zonas/raiz/mamba.png",
    "arte/zonas/raiz/kuvu.png",
    "arte/zonas/raiz/nungu.png",
    "arte/zonas/raiz/guardian.png",
    "arte/mundos/raiz/ruinas/primer_arbol.png",
]


def realzar_sprite_raiz(ruta_rel):
    """Aplica micro-bisel direccional de luz superior-izquierda y riqueza cromática
    a los sprites artesanales de Raíz, preservando al 100 % el canal alfa, los bordes
    oscuros y los fotogramas blancos de impacto, y regenera su mapa de normales *_n.png."""
    ruta = os.path.join(RAIZ, ruta_rel)
    im = Image.open(ruta).convert("RGBA")
    arr = np.asarray(im, dtype=np.float32) / 255.0
    rgb = arr[..., :3].copy()
    alfa = arr[..., 3]

    lum = rgb[..., 0] * 0.30 + rgb[..., 1] * 0.55 + rgb[..., 2] * 0.15
    # No tocar píxeles transparentes, contornos negros ni destellos blancos de golpe
    masc = (alfa > 0.5) & (lum > 0.09) & (lum < 0.93)

    # Pendiente local de alfa + luminancia para dar bisel 1px nítido arriba-izquierda
    a_pad = np.pad(alfa, 1, mode="edge")
    borde_luz = (a_pad[:-2, :-2] < 0.3) & (alfa > 0.7)
    borde_sombra = (a_pad[2:, 2:] < 0.3) & (alfa > 0.7)

    l_pad = np.pad(lum, 1, mode="edge")
    grad_luz = ((lum - l_pad[:-2, :-2]) * 0.5 + (lum - l_pad[1:-1, :-2]) * 0.25 + (lum - l_pad[:-2, 1:-1]) * 0.25)

    factor = np.ones_like(lum)
    factor += np.clip(grad_luz * 0.18, -0.05, 0.07) * masc
    factor += 0.055 * (borde_luz & masc)
    factor -= 0.045 * (borde_sombra & masc)

    # Ligero realce de saturación en zonas medias para que madera, musgo, bronce y esporas vibren en HD-2D
    gris = lum[..., None]
    sat_boost = 1.0 + 0.08 * masc[..., None]
    nuevo_rgb = np.clip(( gris + (rgb - gris) * sat_boost ) * factor[..., None], 0.0, 1.0)
    salida = np.dstack([nuevo_rgb, alfa])
    Image.fromarray(np.round(salida * 255.0).astype(np.uint8), "RGBA").save(ruta)
    relieve.normales(ruta)
    print(f"  [raíz realzado] {ruta_rel} ({im.size[0]}x{im.size[1]}) + _n.png")


def main():
    solo_raiz = "--solo-raiz" in sys.argv
    print("=== Masterizando spritesheets de jefes HD-2D (Fase 2) ===")
    if not solo_raiz:
        # Mundo 4 · El Valle del Ocaso
        guardar_tira("arte/mundos/ocaso/jardin/mondo.png", mondo_premium, 6)
        guardar_tira("arte/mundos/ocaso/dunas/kivuli.png", kivuli_premium, 6)
        guardar_tira("arte/mundos/ocaso/calzada/saa.png", saa_premium, 6)
        guardar_tira("arte/mundos/ocaso/horizonte/jua_giza.png", jua_giza_premium, 6)

        # Mundo 3 · Asterhaul
        guardar_tira("arte/mundos/asterhaul/nucleo/corazon.png", corazon_premium, 5)
        guardar_tira("arte/mundos/asterhaul/fundicion/nyundo.png", nyundo_premium, 5)
        guardar_tira("arte/mundos/asterhaul/fundicion/tenaza.png", tenaza_premium, 1)
        guardar_tira("arte/mundos/asterhaul/aguja/kipanga.png", kipanga_premium, 6)
        guardar_tira("arte/mundos/asterhaul/galerias/kifaru.png", kifaru_premium, 6)

        # Mundo 2 · Sigilia
        guardar_tira("arte/mundos/sigilia/seccion/grimorio.png", grimorio_premium, 5)
        guardar_tira("arte/mundos/sigilia/seccion/mano.png", mano_grimorio_premium, 2)
        guardar_tira("arte/mundos/sigilia/canal/pweza.png", pweza_premium, 5)
        guardar_tira("arte/mundos/sigilia/canal/tentaculo.png", tentaculo_premium, 4)
        guardar_tira("arte/mundos/sigilia/observatorio/kengele.png", kengele_premium, 5)
        guardar_tira("arte/mundos/sigilia/estanterias/bibliotecario.png", bibliotecario_premium, 7)
        guardar_tira("arte/mundos/sigilia/estanterias/libro_escudo.png", libro_escudo_premium, 4)

    # Mundo 1 · Raíz
    for r in RUTAS_RAIZ:
        realzar_sprite_raiz(r)

    print("=== Todos los jefes y sus mapas de normales *_n.png actualizados ===")


if __name__ == "__main__":
    main()
