"""
EFECTOS DE SONIDO Y AMBIENTES de Maisha, hechos con el sintetizador (sin muestras de nadie).

Uso:  python3 herramientas/crear_sonidos.py
Genera:
  audio/sonidos/<nombre>.ogg     cada efecto (la lista está en EFECTOS, abajo)
  audio/ambiente/<nombre>.ogg    ambientes en bucle: brisa, viento, fuego, agua
                                 (y pájaros, que no se usan ahora: se guardan para un bioma de selva)
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sintetizador import (SR, Pista, adsr, balafon, caida, campanita, guardar, kalimba, paso_alto, paso_bajo,
                          paso_banda, reverb, ruido, ruido_rosa, semilla, seno, sierra, subida, suavizar_bordes,
                          t, tambor, taiko, triangulo, barrido_bajo, coro, estereo)

DESTINO = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "audio")


def _n(dur):
    return int(dur * SR)


def _desliz(f0, f1, dur, curva=1.0):
    """Frecuencia que va de f0 a f1 (exponencial)."""
    u = np.linspace(0, 1, _n(dur)) ** curva
    return f0 * (f1 / f0) ** u


# =============================================================================
# DIÁLOGOS Y MENÚS
# =============================================================================

def dialogo_pasar():
    """El «bip» al pulsar Acción para seguir leyendo (como en los Pokémon de antes): dos notas cortas."""
    x = np.zeros(_n(0.09))
    for i, (f, en) in enumerate(((1318.5, 0.0), (1975.5, 0.035))):
        d = 0.05
        tono = triangulo(f, d, armonicos=3) * adsr(_n(d), 0.002, 0.01, 0.6, 0.02)
        a = _n(en)
        x[a:a + len(tono)] += tono[:len(x) - a] * (0.8 if i == 0 else 0.6)
    return reverb(x, 0.5, 0.12)


def dialogo_cerrar():
    x = np.zeros(_n(0.1))
    for i, (f, en) in enumerate(((1567.98, 0.0), (1046.5, 0.04))):
        d = 0.055
        tono = triangulo(f, d, armonicos=3) * adsr(_n(d), 0.002, 0.01, 0.6, 0.025)
        a = _n(en)
        x[a:a + len(tono)] += tono[:len(x) - a] * 0.6
    return reverb(x, 0.5, 0.12)


def menu_mover():
    d = 0.035
    return triangulo(1760, d, 3) * adsr(_n(d), 0.001, 0.01, 0.5, 0.015) * 0.6


def menu_aceptar():
    p = Pista(0.3)
    p.poner(kalimba("E6", 0.4), 0.0, 0.7)
    p.poner(kalimba("B6", 0.4), 0.05, 0.6)
    return reverb(p.entera(), 0.8, 0.15)


def menu_atras():
    p = Pista(0.3)
    p.poner(kalimba("B5", 0.3), 0.0, 0.6)
    p.poner(kalimba("E5", 0.35), 0.05, 0.6)
    return reverb(p.entera(), 0.8, 0.15)


def paso_surco():
    """Un pasito de Sungura en la tierra, con su nota (el juego la sube o la baja según la fila del bancal)."""
    tierra = paso_bajo(ruido(0.07), 900) * adsr(_n(0.07), 0.002, 0.03, 0.2, 0.03) * 0.5
    p = Pista(0.6)
    p.poner(tierra, 0.0)
    p.poner(kalimba("D5", 0.6), 0.0, 0.8)
    p.poner(balafon("D5", 0.4), 0.0, 0.3)
    return reverb(p.entera(), 0.7, 0.14)


def mochila_abrir():
    """Una bolsa de tela que se abre y una notita."""
    roce = paso_banda(ruido(0.18), 1500, 6000) * adsr(_n(0.18), 0.03, 0.05, 0.4, 0.08) * 0.35
    p = Pista(0.4)
    p.poner(roce, 0)
    p.poner(kalimba("A5", 0.5), 0.07, 0.5)
    p.poner(kalimba("E6", 0.5), 0.12, 0.4)
    return reverb(p.entera(), 0.7, 0.12)


def mochila_cerrar():
    roce = paso_banda(ruido(0.15), 1200, 5000) * adsr(_n(0.15), 0.01, 0.05, 0.4, 0.07) * 0.35
    p = Pista(0.3)
    p.poner(roce, 0)
    p.poner(kalimba("E6", 0.4), 0.03, 0.4)
    p.poner(kalimba("A5", 0.4), 0.08, 0.4)
    return reverb(p.entera(), 0.7, 0.12)


def pausa():
    p = Pista(0.6)
    for i, nota in enumerate(("D6", "A5", "D5")):
        p.poner(kalimba(nota, 0.6), i * 0.05, 0.5)
    return reverb(p.entera(), 1.2, 0.25)


# =============================================================================
# MAISHA Y EL COMBATE
# =============================================================================

def cetro_golpe():
    """El cetro corta el aire: silbido continuo de madera con cuerpo grave y sin escalones de filtro."""
    d = 0.17
    n = _n(d)
    aire = paso_alto(barrido_bajo(ruido_rosa(d), 700, 3600, 32), 450)
    palo = seno(_desliz(280, 135, d, 0.7), d) * caida(n, 0.045) * 0.32
    roce = paso_banda(ruido(d), 1400, 4800) * np.sin(np.linspace(0, np.pi, n)) ** 2 * 0.28
    x = (aire * 0.55 + palo + roce) * adsr(n, 0.015, 0.04, 0.65, 0.07)
    return reverb(x, 0.45, 0.10)


def golpe_acierto():
    """El cetro le da a un Petrino: golpe con cuerpo de madera, chasquido de corteza y piedra."""
    d = 0.22
    n = _n(d)
    x = seno(_desliz(260, 105, d), d) * caida(n, 0.055) * 0.85
    x += paso_banda(ruido(d), 800, 4200) * caida(n, 0.018) * 0.55
    x += _crujido_piedra(d, 140, grave=False) * caida(n, 0.035) * 0.42
    x += balafon("D4", d, 0.34)
    return reverb(x, 0.6, 0.12)


def clinc():
    """El cetro rebota en la piedra de un Corazón o de Mzizi: un «clinc» metálico y corto."""
    d = 0.5
    x = sum(seno(f, d) * caida(_n(d), dd) * a for f, dd, a in ((2350, 0.12, 0.5), (3870, 0.07, 0.35), (5600, 0.04, 0.2)))
    x += paso_alto(ruido(d), 4000) * caida(_n(d), 0.004) * 0.4
    return reverb(x, 0.9, 0.18)


def semilla_plantar():
    """La semilla cae al suelo: un «pop» húmedo de tierra blanda y hojarasca."""
    d = 0.19
    n = _n(d)
    x = seno(_desliz(420, 165, d, 0.5), d) * caida(n, 0.045) * 0.78
    x += paso_bajo(ruido_rosa(d), 1200) * caida(n, 0.028) * 0.45
    x += paso_banda(ruido(d), 1800, 5200) * caida(n, 0.022) * 0.18
    return reverb(x, 0.45, 0.12)


def semilla_mecha():
    """La semilla está a punto de estallar: un tic-tic brillante."""
    d = 0.06
    return campanita(2637, d, 0.6) * adsr(_n(d), 0.001, 0.01, 0.6, 0.03)


def explosion():
    """La semilla estalla: un golpe hondo de tierra y hojas que salen volando (no un petardo)."""
    d = 1.4
    n = _n(d)
    golpe = seno(_desliz(120, 38, d, 0.4), d) * caida(n, 0.22)
    tierra = paso_bajo(ruido_rosa(d), 900) * caida(n, 0.3) * 1.6
    hojas = paso_banda(ruido(d), 2500, 9000) * caida(n, 0.12) * subida(n, 0.01) * 0.35
    brote = sum(kalimba(nota, 0.9, 0.18) for nota in ("D5", "A5"))
    x = golpe + tierra + hojas
    x[_n(0.05):_n(0.05) + len(brote)] += brote[:n - _n(0.05)]
    return reverb(paso_bajo(x, 7000) * adsr(n, 0.003, 0.05, 1, 0.3), 1.6, 0.25)


def brotes():
    """Los brotes que deja la explosión: un brillito verde."""
    p = Pista(0.6)
    for i, nota in enumerate(("A5", "E6", "A6")):
        p.poner(campanita(nota, 0.5, 0.3), i * 0.04)
    return reverb(p.entera(), 1.0, 0.3)


def latido():
    """El Latido de Maisha: un «pum-pum» de corazón y un soplo que empuja."""
    p = Pista(0.9)
    for en, f in ((0.0, 1.0), (0.17, 0.7)):
        p.poner(seno(_desliz(95, 45, 0.25), 0.25) * caida(_n(0.25), 0.07) * f, en)
    soplo = paso_banda(ruido(0.6), 300, 2500) * adsr(_n(0.6), 0.02, 0.1, 0.5, 0.4) * 0.4
    p.poner(soplo, 0.12)
    p.poner(kalimba("D5", 0.8, 0.25), 0.15)
    return reverb(p.entera(), 1.2, 0.2)


def halo_chispa():
    """Chispa elemental del Halo (Runa VI): destello rúnico ascendente con chasquido eléctrico breve."""
    d = 0.42
    p = Pista(d)
    for i, f in enumerate((1174.7, 1760.0, 2637.0)):
        p.poner(campanita(f, 0.28, 0.42 - i * 0.08), i * 0.025)
    aro = seno(_desliz(740, 1480, 0.18, 0.55), 0.18) * caida(_n(0.18), 0.06) * 0.35
    chispa = paso_banda(ruido(0.14), 2600, 8200) * caida(_n(0.14), 0.026) * 0.58
    p.poner(aro, 0.0)
    p.poner(chispa, 0.0)
    return reverb(p.entera(), 0.75, 0.20)


def maisha_herida():
    """A Maisha le hacen daño: un golpecito y una nota que baja."""
    d = 0.3
    x = seno(_desliz(880, 520, d), d) * adsr(_n(d), 0.003, 0.05, 0.5, 0.15) * 0.5
    x += paso_bajo(ruido(d), 2000) * caida(_n(d), 0.02) * 0.5
    return reverb(x, 0.6, 0.12)


def maisha_cae():
    p = Pista(1.8)
    for i, nota in enumerate(("A5", "F5", "D5", "A4")):
        p.poner(kalimba(nota, 1.2, 0.6), i * 0.18)
    return reverb(p.entera(), 1.8, 0.3)


def recoger():
    """Coger algo (setas, mineral, zanahorias...): dos notas que suben."""
    p = Pista(0.6)
    p.poner(kalimba("A5", 0.6), 0.0, 0.7)
    p.poner(kalimba("E6", 0.7), 0.07, 0.6)
    return reverb(p.entera(), 1.0, 0.2)


def esencia():
    p = Pista(1.2)
    for i, nota in enumerate(("E6", "G#6", "B6", "E7")):
        p.poner(campanita(nota, 0.9, 0.5), i * 0.06)
    return reverb(p.entera(), 1.8, 0.35)


def puerta():
    """Una puerta de madera que se abre."""
    d = 0.5
    chirrido = paso_banda(sierra(_desliz(180, 240, d), d, 10), 400, 2500) * adsr(_n(d), 0.05, 0.1, 0.5, 0.2) * 0.25
    golpe = seno(110, 0.15) * caida(_n(0.15), 0.04) * 0.5
    p = Pista(0.6)
    p.poner(chirrido, 0)
    p.poner(golpe, 0.38)
    return p.entera()


# =============================================================================
# GIZA: ZONAS, PETRINOS Y CORAZONES
# =============================================================================

def _crujido_piedra(dur, densidad=180, grave=True):
    """Muchos chasquidos de piedra seguidos (raíces que se rompen o se mueven)."""
    n = _n(dur)
    x = np.zeros(n)
    rng = np.random.default_rng(int(dur * 1000) + densidad)
    for _ in range(int(densidad * dur)):
        i = rng.integers(0, max(1, n - 800))
        largo = rng.integers(200, 700)
        golpe = rng.normal(0, 1, largo) * np.exp(-np.arange(largo) / rng.uniform(60, 200))
        x[i:i + largo] += golpe * rng.uniform(0.3, 1.0)
    x = paso_banda(x, 300 if grave else 900, 4000 if grave else 7000)
    return x


def petrino_aparece():
    """Un Petrino brota del suelo: crujido de piedra que sube y un soplo violeta."""
    d = 0.9
    n = _n(d)
    crujido = _crujido_piedra(d, 120) * subida(n, 0.5) * adsr(n, 0.01, 0.1, 1, 0.25) * 0.8
    sube = seno(_desliz(70, 160, d), d) * adsr(n, 0.2, 0.2, 0.6, 0.3) * 0.5
    giza = paso_banda(ruido(d), 500, 1800) * adsr(n, 0.3, 0.2, 0.4, 0.3) * 0.25
    return reverb(crujido + sube + giza, 1.2, 0.2)


def petrino_golpeado():
    d = 0.25
    x = seno(_desliz(320, 150, d), d) * caida(_n(d), 0.05) * 0.6 + _crujido_piedra(d, 200) * caida(_n(d), 0.06) * 0.6
    return reverb(x, 0.5, 0.1)


def petrino_muere():
    """Se desmorona: piedras que caen y rebotan."""
    d = 1.0
    n = _n(d)
    x = _crujido_piedra(d, 90) * caida(n, 0.35) * 1.0
    x += seno(_desliz(180, 60, d), d) * caida(n, 0.1) * 0.5
    return reverb(x, 0.9, 0.15)


def petrino_embiste():
    """Gruñido corto de piedra al lanzarse."""
    d = 0.35
    n = _n(d)
    base = sierra(_desliz(95, 70, d), d, 14) * (0.7 + 0.3 * np.sign(np.sin(2 * np.pi * 28 * t(d))))
    return paso_bajo(base, 900) * adsr(n, 0.02, 0.1, 0.6, 0.15) * 0.5


def zona_aviso():
    """Al pisar el borde de una mancha: un «uuu» hondo y frío que crece."""
    d = 2.6
    n = _n(d)
    x = coro(["D2", "G#2"], d, "u", 1.0) * 1.5
    x += paso_bajo(ruido_rosa(d), 300) * adsr(n, 1.0, 0.2, 0.6, 1.0) * 0.6
    return reverb(x, 3.0, 0.4, 3000)


def espinas_suben():
    """Las raíces-espina de piedra se levantan alrededor: rasgado de piedra y un golpe."""
    d = 1.1
    n = _n(d)
    rasgo = _crujido_piedra(d, 260) * subida(n, 0.4) * adsr(n, 0.01, 0.1, 1.0, 0.4)
    golpe = taiko(0.9, 0.9)
    x = rasgo * 0.8
    x[_n(0.35):_n(0.35) + len(golpe)] += golpe[:n - _n(0.35)]
    return reverb(x, 1.5, 0.25, 4000)


def corazon_golpeado():
    """Una semilla le da al Corazón de Giza: crujido y un quejido violeta."""
    d = 0.9
    n = _n(d)
    x = _crujido_piedra(d, 220) * caida(n, 0.15)
    x += coro(["C#4"], d, "a", 0.5) * caida(n, 0.4) * 1.5
    return reverb(x, 1.4, 0.25)


def corazon_roto():
    """El Corazón se rompe: estallido de piedra, y la vida que vuelve (campanitas que suben)."""
    p = Pista(3.2)
    d = 1.2
    p.poner(_crujido_piedra(d, 300) * caida(_n(d), 0.35) * 1.1, 0)
    p.poner(seno(_desliz(150, 40, 0.6), 0.6) * caida(_n(0.6), 0.15), 0)
    for i, nota in enumerate(("D5", "F#5", "A5", "D6", "F#6", "A6")):
        p.poner(campanita(nota, 1.4, 0.5), 0.35 + i * 0.09)
    return reverb(p.entera(), 2.2, 0.3)


def ola_purga():
    """La ola de color que se extiende al purgar: un «shhh» brillante que se abre."""
    d = 2.4
    n = _n(d)
    x = barrido_bajo(ruido_rosa(d), 300, 9000) * adsr(n, 0.4, 0.3, 0.7, 1.2) * 0.5
    x += paso_alto(ruido(d), 7000) * adsr(n, 0.8, 0.2, 0.5, 1.0) * 0.12
    return reverb(x, 2.0, 0.35)


# =============================================================================
# MZIZI, LA RAÍZ DEL ARCO
# =============================================================================

def _rugido(dur, f0, f1, aspereza=0.6):
    """Rugido de raíz: sierras graves desafinadas con un temblor áspero, por formantes de garganta."""
    n = _n(dur)
    f = _desliz(f0, f1, dur, 0.7)
    temblor = 1 + aspereza * 0.5 * np.sign(np.sin(2 * np.pi * 31 * t(dur))) * (0.5 + 0.5 * np.sin(2 * np.pi * 3 * t(dur)))
    x = sum(sierra(f * r, dur, 18) for r in (1.0, 1.007, 0.993, 2.01)) * temblor
    x = sum(paso_banda(x, a, b) * g for a, b, g in ((90, 300, 1.0), (450, 800, 0.8), (1100, 1600, 0.4)))
    grava = _crujido_piedra(dur, 150) * 0.5
    return (x * 0.5 + grava) * adsr(n, 0.12, 0.3, 0.8, dur * 0.35)


def mzizi_rugido():
    """El rugido de su presentación: largo, hondo, con el suelo crujiendo."""
    d = 2.6
    x = _rugido(d, 62, 48, 0.8)
    golpe = np.zeros(_n(d))
    tk = taiko(1.5, 1.2)
    golpe[:len(tk)] += tk
    return reverb(x + golpe, 3.0, 0.35, 3500)


def mzizi_dolor():
    """Le estalla una semilla: un chillido de madera y piedra que se raja."""
    d = 1.2
    x = _rugido(d, 140, 75, 1.0) * 0.9
    raja = _crujido_piedra(0.5, 350, grave=False) * caida(_n(0.5), 0.15)
    x[:len(raja)] += raja
    return reverb(x, 1.8, 0.3)


def mzizi_aviso():
    """Antes de salir: el suelo retumba bajo el agujero."""
    d = 1.3
    n = _n(d)
    x = paso_bajo(ruido_rosa(d), 160) * 2.5 * subida(n, 0.9)
    x += seno(38 + 4 * np.sin(2 * np.pi * 7 * t(d)), d) * subida(n, 0.8) * 0.6
    x += _crujido_piedra(d, 60) * subida(n, 1.0) * 0.4
    return x * adsr(n, 0.05, 0.1, 1.0, 0.15)


def mzizi_sale():
    """Revienta la tierra y sale."""
    d = 1.0
    n = _n(d)
    x = taiko(1.0, 1.0) + _crujido_piedra(d, 260) * caida(n, 0.3) * 0.9
    x += paso_bajo(ruido_rosa(d), 600) * caida(n, 0.25) * 1.2
    return reverb(x, 1.6, 0.25)


def mzizi_escupe():
    """Escupe una piedra: carraspeo y un «puh»."""
    d = 0.45
    n = _n(d)
    carraspeo = _rugido(0.25, 110, 160, 1.0) * 0.5
    puh = paso_bajo(ruido(0.2), 1200) * caida(_n(0.2), 0.05) * 0.9
    x = np.zeros(n)
    x[:len(carraspeo)] += carraspeo
    x[_n(0.2):_n(0.2) + len(puh)] += puh
    return reverb(x, 0.8, 0.15)


def piedra_rompe():
    d = 0.4
    return reverb(_crujido_piedra(d, 400, grave=False) * caida(_n(d), 0.08), 0.6, 0.12)


def mzizi_vencido():
    """Su último quejido se convierte en un crujido de madera viva, y la vida vuelve a la raíz."""
    p = Pista(6.0)
    p.poner(_rugido(2.2, 90, 40, 0.9), 0.0, 1.0)
    p.poner(_crujido_piedra(2.0, 120) * caida(_n(2.0), 0.8), 1.2, 0.9)
    # madera que cruje (más cálida)
    cruje = paso_banda(sierra(_desliz(70, 55, 1.5), 1.5, 20) * (1 + np.sign(np.sin(2 * np.pi * 12 * t(1.5)))), 200, 1200)
    p.poner(cruje * adsr(_n(1.5), 0.2, 0.3, 0.5, 0.6) * 0.35, 2.2)
    for i, nota in enumerate(("D5", "F#5", "A5", "D6", "E6", "F#6", "A6", "D7")):
        p.poner(campanita(nota, 1.8, 0.45), 3.0 + i * 0.12)
    return reverb(p.entera(), 3.0, 0.35)


def temblor():
    """El suelo tiembla (cuando despierta Mzizi o se limpia la última mancha)."""
    d = 2.2
    n = _n(d)
    x = paso_bajo(ruido_rosa(d), 120) * 3.0 + seno(34 + 3 * np.sin(2 * np.pi * 5 * t(d)), d) * 0.7
    x += _crujido_piedra(d, 50) * 0.3
    return x * adsr(n, 0.3, 0.2, 0.8, 0.9)


def portal_abre():
    """El Arco de Raíz despierta: un acorde que se abre, con brillos."""
    p = Pista(4.0)
    p.poner(estereo(coro(["D4", "A4", "D5", "F#5"], 3.6, "o", 1.0)) * 0.9, 0)
    for i, nota in enumerate(("A5", "D6", "F#6", "A6", "D7", "F#7")):
        p.poner(campanita(nota, 1.6, 0.35), 0.4 + i * 0.15, pan=(i % 3 - 1) * 0.5)
    return reverb(p.entera(), 3.0, 0.4)


# =============================================================================
# PESCA Y TAREAS (cada tarea suena a lo que es)
# =============================================================================

def _chapoteo(dur=0.5, fuerza=1.0, grave=1.0):
    """Algo que cae al agua: un «plop» (una burbuja grande) y gotas que salpican."""
    n = _n(dur)
    rng = np.random.default_rng(int(dur * 100 + fuerza * 10))
    plop = seno(_desliz(260 * grave, 900 * grave, 0.06), 0.06) * caida(_n(0.06), 0.025)
    x = np.zeros(n)
    x[:len(plop)] += plop * 0.9
    x += paso_banda(ruido(dur), 600, 5000) * caida(n, 0.08) * 0.5 * fuerza
    for _ in range(int(12 * fuerza)):
        f = rng.uniform(900, 3200)
        d = rng.uniform(0.01, 0.03)
        m = _n(d)
        u = np.arange(m) / SR
        gota = np.sin(2 * np.pi * np.cumsum(f * (1 + 1.5 * u / d)) / SR) * np.exp(-u / (d * 0.4))
        i = rng.integers(_n(0.03), max(_n(0.04), n - m))
        x[i:i + m] += gota * rng.uniform(0.1, 0.35)
    return x * fuerza


def pesca_lanzar():
    """Lanzar la caña: el sedal silba en el aire y el carrete suelta hilo; el corcho cae al agua."""
    p = Pista(1.4)
    silbido = paso_banda(ruido(0.45), 1500, 6000) * adsr(_n(0.45), 0.05, 0.1, 0.5, 0.25) * 0.4
    p.poner(silbido, 0.0)
    for i in range(10):
        p.poner(paso_alto(ruido(0.008), 3000) * caida(_n(0.008), 0.002) * 0.35, 0.05 + i * 0.03)   # tic-tic-tic del carrete
    p.poner(_chapoteo(0.6, 0.6, 1.3), 0.55)
    return reverb(p.entera(), 0.8, 0.12)


def pesca_espera():
    """Mientras se espera: el corcho se mece y hace ondas (muy flojito)."""
    x = seno(_desliz(500, 700, 0.05), 0.05) * caida(_n(0.05), 0.02) * 0.4
    x = np.concatenate([x, np.zeros(_n(0.2))])
    x += paso_banda(ruido(len(x) / SR), 400, 2000) * caida(len(x), 0.05) * 0.15
    return x


def pesca_pica():
    """¡Pica! Un tirón: el corcho se hunde de golpe y el sedal se tensa («tin»)."""
    p = Pista(0.9)
    p.poner(_chapoteo(0.5, 0.9, 0.8), 0.0)
    p.poner(seno(_desliz(1400, 1800, 0.12), 0.12) * caida(_n(0.12), 0.05) * 0.3, 0.05)
    return reverb(p.entera(), 0.6, 0.12)


def pesca_saca():
    """¡Pescado! El pez sale del agua salpicando y cae a tierra; una notita alegre."""
    p = Pista(1.6)
    p.poner(_chapoteo(0.8, 1.4, 0.7), 0.0)
    for i in range(6):
        p.poner(paso_alto(ruido(0.008), 2500) * caida(_n(0.008), 0.002) * 0.3, 0.05 + i * 0.025)
    p.poner(seno(_desliz(180, 120, 0.12), 0.12) * caida(_n(0.12), 0.04) * 0.5, 0.55)        # cae en la hierba
    p.poner(kalimba("A5", 0.6, 0.5), 0.6)
    p.poner(kalimba("E6", 0.7, 0.45), 0.68)
    return reverb(p.entera(), 1.0, 0.18)


def pesca_escapa():
    """Se escapa: un coletazo en el agua y una nota que baja."""
    p = Pista(1.2)
    p.poner(_chapoteo(0.6, 1.0, 0.9), 0.0)
    p.poner(kalimba("E5", 0.8, 0.4), 0.25)
    p.poner(kalimba("B4", 0.9, 0.35), 0.4)
    return reverb(p.entera(), 1.0, 0.18)


def zanahoria_arrancar():
    """Arrancar una zanahoria: la tierra cruje, se rompen las raicillas y sale con un «plop»."""
    d = 0.55
    n = _n(d)
    tierra = paso_banda(ruido(d), 250, 2500) * subida(n, 0.25) * adsr(n, 0.02, 0.1, 0.8, 0.12) * 0.6
    rng = np.random.default_rng(4)
    for _ in range(18):                               # raicillas que se rompen
        i = rng.integers(_n(0.05), _n(0.35))
        m = rng.integers(60, 240)
        tierra[i:i + m] += rng.normal(0, 1, m) * np.exp(-np.arange(m) / 40) * 0.35
    plop = seno(_desliz(180, 520, 0.07), 0.07) * caida(_n(0.07), 0.03)
    x = paso_bajo(tierra, 3500)
    x[_n(0.36):_n(0.36) + len(plop)] += plop * 0.8
    hojas = paso_banda(ruido(0.15), 2500, 7000) * caida(_n(0.15), 0.05) * 0.15
    x[_n(0.4):_n(0.4) + len(hojas)] += hojas[:len(x) - _n(0.4)]
    return reverb(x, 0.5, 0.1)


def _madera(f=420.0, dur=0.25, fuerza=1.0):
    """Un golpe en una tabla: varios modos de vibración de la madera, secos."""
    x = sum(seno(f * r, dur) * caida(_n(dur), dd) * a for r, dd, a in ((1.0, 0.06, 1.0), (2.31, 0.035, 0.5), (3.9, 0.02, 0.3), (5.6, 0.012, 0.2)))
    x += paso_banda(ruido(dur), 800, 4000) * caida(_n(dur), 0.006) * 0.4
    return x * fuerza


def tablas_coger():
    """Coger las tablas del tronco: madera hueca que choca."""
    p = Pista(0.8)
    for i, (f, en) in enumerate(((380, 0.0), (460, 0.09), (330, 0.2), (520, 0.26))):
        p.poner(_madera(f, 0.3, 0.8 - i * 0.12), en)
    return reverb(p.entera(), 0.6, 0.12)


def cerca_martillo():
    """Arreglar la cerca: tres martillazos (el clavo suena un poco a metal) y la madera que asienta."""
    p = Pista(1.6)
    for i, en in enumerate((0.0, 0.38, 0.74)):
        p.poner(_madera(300, 0.3, 0.9), en)
        clavo = seno(2600 - i * 180, 0.25) * caida(_n(0.25), 0.05) * 0.25 + seno(4100, 0.25) * caida(_n(0.25), 0.02) * 0.1
        p.poner(clavo, en)
    return reverb(p.entera(), 0.7, 0.14)


def cerca_arreglada():
    p = Pista(1.0)
    for i, nota in enumerate(("D5", "F#5", "A5")):
        p.poner(kalimba(nota, 0.8, 0.5), i * 0.08)
    return reverb(p.entera(), 1.0, 0.2)


def espantapajaros_golpe():
    """El cetro le da al espantapájaros: paja y un trapo viejo."""
    d = 0.3
    x = paso_banda(ruido(d), 400, 3000) * caida(_n(d), 0.05) * 0.7
    x += seno(_desliz(160, 90, d), d) * caida(_n(d), 0.04) * 0.4
    x += paso_banda(ruido(d), 3000, 8000) * caida(_n(d), 0.09) * 0.12      # pajitas
    return x


def seta_recoger():
    """Coger una seta luminosa: se suelta del suelo con un «pop» blandito y brilla."""
    p = Pista(1.0)
    p.poner(seno(_desliz(300, 650, 0.05), 0.05) * caida(_n(0.05), 0.02) * 0.6, 0.0)
    p.poner(paso_banda(ruido(0.06), 1000, 4000) * caida(_n(0.06), 0.015) * 0.2, 0.0)
    for i, nota in enumerate(("B6", "E7", "G#7")):
        p.poner(campanita(nota, 0.7, 0.25), 0.06 + i * 0.05)
    return reverb(p.entera(), 1.2, 0.3)


def mineral_romper():
    """Romper una roca con mineral: la piedra se raja y suena el cristal."""
    p = Pista(1.4)
    p.poner(_crujido_piedra(0.5, 380, grave=False) * caida(_n(0.5), 0.12), 0.0)
    for i, nota in enumerate(("E6", "B6", "E7")):
        p.poner(campanita(nota, 1.0, 0.35), 0.12 + i * 0.04)
    return reverb(p.entera(), 1.2, 0.25)


def entregar():
    """Dar algo a alguien: la bolsa y dos notas amables."""
    p = Pista(0.8)
    p.poner(paso_banda(ruido(0.15), 1500, 6000) * adsr(_n(0.15), 0.02, 0.05, 0.4, 0.06) * 0.3, 0.0)
    p.poner(kalimba("D5", 0.6, 0.5), 0.1)
    p.poner(kalimba("A5", 0.7, 0.45), 0.2)
    return reverb(p.entera(), 0.9, 0.18)


def construir():
    """Reconstruir una casa: martillos, una sierra y la madera que cruje al asentarse."""
    p = Pista(3.2)
    rng = np.random.default_rng(12)
    for i in range(9):
        p.poner(_madera(rng.uniform(260, 420), 0.3, rng.uniform(0.6, 1.0)), 0.1 + i * rng.uniform(0.18, 0.3), pan=rng.uniform(-0.5, 0.5))
    sierra_ = paso_banda(ruido(1.0), 1500, 5000) * (0.5 + 0.5 * np.sin(2 * np.pi * 5 * t(1.0)) ** 2) * 0.25
    p.poner(sierra_, 1.2, pan=0.3)
    p.poner(seno(_desliz(80, 60, 0.8), 0.8) * caida(_n(0.8), 0.3) * 0.6, 2.4)
    return reverb(p.entera(), 1.2, 0.2)


def estatua_despierta():
    """Un aldeano de piedra despierta: la piedra se agrieta y cae, y vuelve la vida."""
    p = Pista(3.0)
    p.poner(_crujido_piedra(1.4, 160) * subida(_n(1.4), 1.0), 0.0)
    p.poner(_crujido_piedra(0.6, 300) * caida(_n(0.6), 0.2), 1.4)
    for i, nota in enumerate(("D5", "A5", "D6", "F#6")):
        p.poner(campanita(nota, 1.4, 0.4), 1.5 + i * 0.1)
    return reverb(p.entera(), 2.0, 0.3)


# =============================================================================
# EL COMIENZO: la chispa de vida, la gallina perdida y la puerta
# =============================================================================

def chispa():
    """La chispa de vida: un destello de cristal, suave y cálido."""
    p = Pista(1.4)
    for i, nota in enumerate(("A6", "E7", "C#7")):
        p.poner(campanita(nota, 1.0, 0.35 - i * 0.07), i * 0.07, pan=(i - 1) * 0.4)
    return reverb(p.entera(), 1.6, 0.4)


def chispa_entra():
    """La chispa entra en el brote de Maisha: un acorde de luz que sube."""
    p = Pista(2.2)
    for i, nota in enumerate(("D6", "F#6", "A6", "D7", "E7")):
        p.poner(campanita(nota, 1.5, 0.35), i * 0.06)
    p.poner(barrido_bajo(ruido_rosa(1.2), 400, 8000) * adsr(_n(1.2), 0.4, 0.2, 0.5, 0.5) * 0.25, 0.0)
    return reverb(p.entera(), 2.0, 0.35)


def _cloqueo(f0, dur, rng, abierto=1.0):
    """Un «co» de gallina: tono que sube un poco y se apaga, con la aspereza de la garganta."""
    n = _n(dur)
    u = np.linspace(0, 1, n)
    f = f0 * (1 + 0.35 * np.sin(np.pi * u) * abierto)
    fase = 2 * np.pi * np.cumsum(f) / SR
    pulsos = np.sign(np.sin(fase)) * 0.4 + np.sin(fase)               # áspero, como de pecho
    x = sum(paso_banda(pulsos, a, b) * g for a, b, g in ((600, 1100, 1.0), (1500, 2400, 0.6 * abierto), (2800, 3600, 0.25)))
    env = np.sin(np.pi * u) ** 0.6
    return x * env * rng.uniform(0.8, 1.0)


def gallina_cacareo():
    """Una gallina que cloquea: «co, co, co... coooc» (la que se ha escapado de la granja)."""
    rng = np.random.default_rng(3)
    p = Pista(1.8)
    en = 0.0
    for i in range(rng.integers(3, 5)):
        p.poner(_cloqueo(rng.uniform(420, 520), rng.uniform(0.07, 0.1), rng, 0.6), en)
        en += rng.uniform(0.12, 0.22)
    p.poner(_cloqueo(560, 0.42, rng, 1.0), en + 0.05)
    return reverb(p.entera(), 0.7, 0.12)


def gallina_asustada():
    """La gallina se asusta: un «¡coc!» agudo y un aleteo."""
    rng = np.random.default_rng(8)
    p = Pista(0.9)
    p.poner(_cloqueo(700, 0.18, rng, 1.2), 0.0)
    for i in range(7):
        p.poner(paso_banda(ruido(0.04), 400, 3000) * caida(_n(0.04), 0.012) * 0.5, 0.12 + i * 0.065)
    return reverb(p.entera(), 0.5, 0.1)


def llamar_puerta():
    """«Toc, toc» en la puerta de madera de la granja."""
    p = Pista(0.9)
    for en in (0.0, 0.22):
        p.poner(_madera(190, 0.3, 1.0), en)
    return reverb(p.entera(), 0.6, 0.15)


def sopa():
    """La cuchara en el cuenco de sopa (en la cena)."""
    p = Pista(1.2)
    for i, en in enumerate((0.0, 0.35, 0.7)):
        p.poner(seno(2100 + i * 40, 0.3) * caida(_n(0.3), 0.05) * 0.25 + seno(3300, 0.3) * caida(_n(0.3), 0.03) * 0.1, en)
    return reverb(p.entera(), 0.8, 0.15)


# =============================================================================
# AMBIENTES (en bucle)
# =============================================================================

def _silaba(contorno, dur, rng, trino=0.0, brillo=0.12):
    """Una sílaba de canto: un silbido cuya altura sigue «contorno» (función de 0..1 → Hz),
    con un temblor natural, un poco de armónicos y una envolvente suave."""
    n = _n(dur)
    u = np.linspace(0, 1, n)
    f = contorno(u)
    # temblor natural: pequeñas variaciones lentas de altura
    temblor = np.interp(np.arange(n), np.linspace(0, n, 6), rng.normal(0, 0.012, 6))
    f = f * (1 + temblor)
    if trino:
        f = f * (1 + 0.06 * np.sin(2 * np.pi * trino * u * dur))
    fase = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(fase) + brillo * np.sin(2 * fase + 0.3) + 0.03 * np.sin(3 * fase)
    env = np.sin(np.pi * np.clip(u * 1.0, 0, 1)) ** 0.7
    ataque = max(1, _n(0.006))
    env[:ataque] *= np.linspace(0, 1, ataque)
    if trino:
        env *= 0.65 + 0.35 * np.abs(np.sin(np.pi * trino * u * dur))
    return x * env


def _contorno(rng, f_bajo, f_alto):
    """Una forma de silbido al azar: sube, baja, sube y baja, o casi plano."""
    a, b = rng.uniform(f_bajo, f_alto), rng.uniform(f_bajo, f_alto)
    forma = rng.integers(0, 4)
    if forma == 0:
        return lambda u: a + (b - a) * u ** 0.7
    if forma == 1:
        pico = max(a, b) * rng.uniform(1.1, 1.35)
        return lambda u: a + (pico - a) * np.sin(np.pi * u) + (b - a) * u * 0.3
    if forma == 2:
        return lambda u: a * (b / a) ** (u ** 1.6)
    return lambda u: a * (1 + 0.04 * np.sin(2 * np.pi * u * 2))


def _canto(especie, rng):
    """Una frase de canto según la especie (inspiradas en pájaros de verdad, pero inventadas)."""
    partes = []

    def pausa(seg):
        partes.append(np.zeros(_n(seg)))

    if especie == "zorzal":                         # repite cada motivo 2 o 3 veces y cambia
        for _ in range(rng.integers(2, 4)):
            silabas = [(_contorno(rng, 1900, 4600), rng.uniform(0.06, 0.16), rng.choice([0, 0, 45]))
                       for _ in range(rng.integers(1, 4))]
            for _ in range(rng.integers(2, 4)):
                for (c, d, tr) in silabas:
                    partes.append(_silaba(c, d, rng, trino=tr))
                    pausa(rng.uniform(0.03, 0.06))
                pausa(rng.uniform(0.08, 0.16))
            pausa(rng.uniform(0.15, 0.35))
    elif especie == "mirlo":                        # silbidos graves y redondos, lentos, con un remate agudo
        for _ in range(rng.integers(3, 6)):
            f0 = rng.uniform(1300, 2500)
            f1 = f0 * rng.uniform(0.8, 1.35)
            d = rng.uniform(0.18, 0.38)
            vib = rng.uniform(6, 9)
            partes.append(_silaba(lambda u, f0=f0, f1=f1, vib=vib, d=d: (f0 + (f1 - f0) * u) * (1 + 0.012 * np.sin(2 * np.pi * vib * u * d)), d, rng, brillo=0.06))
            pausa(rng.uniform(0.04, 0.12))
        for _ in range(rng.integers(2, 5)):
            partes.append(_silaba(_contorno(rng, 4500, 7000), 0.035, rng))
            pausa(0.025)
    elif especie == "carbonero":                    # «ti-tu, ti-tu, ti-tu»
        alto, bajo_ = rng.uniform(5200, 6200), rng.uniform(3900, 4500)
        for _ in range(rng.integers(3, 6)):
            partes.append(_silaba(lambda u, a=alto: a * (1 - 0.05 * u), 0.07, rng, brillo=0.05))
            pausa(0.035)
            partes.append(_silaba(lambda u, b=bajo_: b * (1 - 0.03 * u), 0.09, rng, brillo=0.05))
            pausa(0.08)
    elif especie == "chochin":                      # un trino rápido y muy vivo
        base = rng.uniform(4500, 6500)
        for k in range(rng.integers(14, 28)):
            f = base * (1 + 0.15 * np.sin(k * 0.7))
            partes.append(_silaba(lambda u, f=f: f * (1.15 - 0.3 * u), 0.028, rng, brillo=0.04))
            pausa(0.012)
    elif especie == "tortola":                      # un arrullo grave y lejano: «uu-UUU-uu»
        for i, (d, f) in enumerate(((0.25, 520), (0.55, 560), (0.3, 500))):
            x = _silaba(lambda u, f=f: f * (1 + 0.03 * np.sin(np.pi * u)), d, rng, brillo=0.25)
            x += paso_bajo(rng.normal(0, 0.08, len(x)), 900) * np.sin(np.pi * np.linspace(0, 1, len(x)))
            partes.append(x * (0.8 if i != 1 else 1.0))
            pausa(0.12)
    else:                                           # «pit» sueltos y agudos
        for _ in range(rng.integers(1, 4)):
            partes.append(_silaba(_contorno(rng, 6000, 8200), rng.uniform(0.015, 0.03), rng, brillo=0.03))
            pausa(rng.uniform(0.15, 0.5))
    return np.concatenate(partes)


def pajaros(dur=36.0, densidad=1.0, semilla_p=21):
    """Pájaros en un bosque: varios de cada especie, cada uno en su sitio (cerca, lejos, a un lado),
    cantando a su ritmo. Los lejanos suenan más apagados y con más eco."""
    rng = np.random.default_rng(semilla_p)
    especies = [("zorzal", 2), ("mirlo", 2), ("carbonero", 1), ("chochin", 1), ("tortola", 1), ("pit", 2)]
    seco = Pista(dur)
    eco = Pista(dur)
    for especie, cuantos in especies:
        for _ in range(max(1, int(round(cuantos * densidad)))):
            pan = rng.uniform(-0.85, 0.85)
            lejos = rng.uniform(0.15, 1.0) if especie != "tortola" else rng.uniform(0.7, 1.0)
            volumen = 0.75 / (1 + 2.5 * lejos) * (0.55 if especie in ("tortola", "pit") else 1.0)
            corte = 11000 - 7500 * lejos
            descanso = {"zorzal": (3, 8), "mirlo": (4, 10), "carbonero": (6, 14), "chochin": (8, 18), "tortola": (9, 16), "pit": (2, 6)}[especie]
            en = rng.uniform(0, descanso[1])
            while en < dur:
                canto = paso_bajo(_canto(especie, rng), corte)
                seco.poner(canto * volumen * (1 - 0.5 * lejos), en, pan=pan)
                eco.poner(canto * volumen * (0.2 + 0.8 * lejos), en, pan=pan * 0.6)
                en += len(canto) / SR + rng.uniform(*descanso) / densidad
    # hojas que se mueven con la brisa, muy flojito
    hojas = paso_banda(ruido_rosa(dur + 8), 1800, 7000) * 0.03
    hojas *= 0.5 + 0.5 * np.clip(np.sin(2 * np.pi * np.arange(len(hojas)) / SR / 11.0), 0, 1) ** 2
    seco.poner(hojas, 0)
    x = seco.bucle() + reverb(eco.bucle(), 1.1, 0.6, 5000)[:len(seco.bucle())] * 0.35
    return _cerrar_bucle(x, dur)


def brisa(dur=30.0):
    """Brisa suave entre hierba y hojas (sin pájaros): un rumor que va y viene."""
    rng = np.random.default_rng(15)
    n = _n(dur + 2)
    lento = np.interp(np.arange(n), np.linspace(0, n, 16), rng.uniform(0.25, 1.0, 16))
    hojas = paso_banda(ruido_rosa(dur + 2), 1200, 6000) * 0.5 * lento ** 2
    aire = paso_bajo(ruido_rosa(dur + 2), 400) * 0.9 * (0.5 + 0.5 * lento)
    rozar = paso_banda(ruido(dur + 2), 3000, 9000) * 0.03 * lento ** 3
    izq = hojas + aire + rozar
    der = np.roll(hojas, 1200) + aire + np.roll(rozar, 700)
    return _cerrar_bucle(np.stack([izq, der], axis=1), dur)


def agua(dur=24.0):
    """Agua que corre (el arroyo del estanque, el río): un rumor de fondo y burbujitas que suben."""
    rng = np.random.default_rng(9)
    n = _n(dur + 2)
    rumor = paso_banda(ruido_rosa(dur + 2), 180, 1600) * 1.6
    rumor *= 0.75 + 0.25 * np.interp(np.arange(n), np.linspace(0, n, 30), rng.uniform(0.3, 1.0, 30))
    brillo = paso_banda(ruido(dur + 2), 2500, 7000) * 0.06
    x = rumor + brillo
    # burbujas: un tono que sube muy rápido y se apaga (así suena una burbuja al reventar en el agua)
    for _ in range(int(dur * 38)):
        f = rng.uniform(380, 2400)
        d = rng.uniform(0.012, 0.045)
        m = _n(d)
        u = np.arange(m) / SR
        burbuja = np.sin(2 * np.pi * np.cumsum(f * (1 + 2.2 * u / d)) / SR) * np.exp(-u / (d * 0.35))
        i = rng.integers(0, n - m)
        x[i:i + m] += burbuja * rng.uniform(0.05, 0.25)
    y = np.stack([x, np.roll(x, 400) * 0.9 + paso_banda(ruido_rosa(dur + 2), 200, 1500) * 0.3], axis=1)
    return _cerrar_bucle(reverb(y, 1.2, 0.2, 7000), dur)


def viento(dur=30.0):
    """Viento suave entre árboles secos, con ráfagas."""
    n = _n(dur + 4)
    x = ruido_rosa(dur + 4)
    lento = np.interp(np.arange(n), np.linspace(0, n, 12), np.random.default_rng(3).uniform(0.3, 1.0, 12))
    out = barrido_bajo(x, 300, 300) * lento * 1.2
    silbido = paso_banda(x, 600, 1400) * (lento ** 3) * 0.4
    y = np.stack([out + silbido * 0.6, np.roll(out, 900) + silbido], axis=1)
    return _cerrar_bucle(y, dur)


def fuego(dur=20.0):
    """El fuego de la chimenea de Mzee Shamba: rumor y chasquidos."""
    n = _n(dur + 2)
    x = paso_bajo(ruido_rosa(dur + 2), 500) * 0.8
    rng = np.random.default_rng(5)
    for _ in range(int(dur * 7)):
        i = rng.integers(0, n - 600)
        largo = rng.integers(80, 500)
        x[i:i + largo] += paso_bajo(rng.normal(0, 1, largo), 3500) * np.exp(-np.arange(largo) / rng.uniform(20, 90)) * rng.uniform(0.08, 0.3)
    x += paso_bajo(ruido_rosa(dur + 2), 900) * 0.6 * (0.8 + 0.2 * np.sin(2 * np.pi * 0.3 * np.arange(n) / SR))
    return _cerrar_bucle(estereo(paso_bajo(x, 5000)), dur)


def _cerrar_bucle(x, dur):
    """Funde el final con el principio para que el bucle no tenga costura."""
    n = _n(dur)
    x = x[:n + _n(2)] if len(x) >= n + _n(2) else np.pad(x, ((0, n + _n(2) - len(x)), (0, 0)))
    cruce = _n(2)
    out = x[:n].copy()
    rampa = np.linspace(0, 1, cruce)[:, None]
    out[:cruce] = out[:cruce] * rampa + x[n:n + cruce] * (1 - rampa)
    return out


# =============================================================================
# MISIONES, RUEDA RÁPIDA Y ÁRBOL DE LA VIDA
# =============================================================================

def mision_nueva():
    """Sale una misión nueva en el diario: tres notas de kalimba que suben, como abrir una página."""
    p = Pista(1.0)
    roce = paso_banda(ruido(0.2), 2000, 7000) * adsr(_n(0.2), 0.04, 0.05, 0.3, 0.1) * 0.18
    p.poner(estereo(roce), 0.0, 1.0)
    for i, nota in enumerate(("D5", "A5", "D6")):
        p.poner(kalimba(nota, 0.6), 0.04 + i * 0.09, 0.65 - i * 0.08)
    return reverb(p.entera(), 1.2, 0.22)


def mision_cumplida():
    """Misión cumplida: un arpegio brillante de campanitas que se abre (más corto que la fanfarria)."""
    p = Pista(1.6)
    for i, nota in enumerate(("G5", "B5", "D6", "G6")):
        p.poner(kalimba(nota, 0.8), i * 0.07, 0.6)
        p.poner(campanita(nota, 0.9), i * 0.07 + 0.01, 0.25)
    p.poner(campanita("D7", 1.2), 0.32, 0.3)
    return reverb(p.entera(), 1.5, 0.28)


def mision_paso():
    """Un paso del objetivo cumplido: un «tic» suave de dos notas."""
    p = Pista(0.5)
    p.poner(kalimba("A5", 0.35), 0.0, 0.55)
    p.poner(kalimba("E6", 0.4), 0.06, 0.5)
    return reverb(p.entera(), 0.9, 0.18)


def rueda_abrir():
    """La rueda rápida se abre: un soplo corto que gira."""
    d = 0.22
    x = paso_banda(ruido(d), 900, 5000) * adsr(_n(d), 0.05, 0.05, 0.4, 0.12) * 0.4
    return reverb(x + triangulo(1318.5, d, 2) * adsr(_n(d), 0.01, 0.05, 0.3, 0.1) * 0.15, 0.6, 0.15)


def meditar():
    """Maisha medita junto al brote: un acorde suave que crece y respira."""
    dur = 3.0
    p = Pista(dur + 1.0)
    for nota, vol in (("D3", 0.35), ("A3", 0.3), ("F#4", 0.22), ("A4", 0.2)):
        p.poner(coro([nota], dur, "o"), 0.0, vol)
    for i, nota in enumerate(("A5", "D6", "F#6")):
        p.poner(campanita(nota, 1.4), 0.6 + i * 0.35, 0.18)
    return reverb(p.entera(), 2.2, 0.35)


def arte_sube():
    """Un Arte sube de nivel: brota una hoja de luz (acorde que sube y destellos)."""
    p = Pista(1.8)
    for i, nota in enumerate(("D5", "F#5", "A5", "D6", "F#6")):
        p.poner(kalimba(nota, 0.7), i * 0.05, 0.55)
    p.poner(campanita("A6", 1.0), 0.28, 0.3)
    p.poner(campanita("D7", 1.0), 0.36, 0.25)
    brillo = paso_alto(ruido(0.6), 6000) * adsr(_n(0.6), 0.2, 0.1, 0.3, 0.3) * 0.08
    p.poner(estereo(brillo), 0.2, 1.0)
    return reverb(p.entera(), 1.6, 0.3)


# =============================================================================
# EL BOSQUE COBRIZO: el jabalí de hierro y Pembe, el ciervo de hierro
# =============================================================================

def _bramido(dur, f0, f1, ronco=0.5):
    """Bramido de ciervo: una voz que sube y baja por formantes de garganta, con un temblor ronco."""
    n = _n(dur)
    u = np.linspace(0, 1, n)
    f = f0 + (f1 - f0) * np.sin(np.pi * np.clip(u * 1.15, 0, 1)) ** 0.8
    fase = np.cumsum(f) / SR
    voz = np.sign(np.sin(2 * np.pi * fase)) * 0.4 + np.sin(2 * np.pi * fase) * 0.6
    voz = voz * (1 + ronco * 0.4 * np.sin(2 * np.pi * 27 * t(dur)))
    x = sum(paso_banda(voz, a, b) * g for a, b, g in ((180, 420, 1.0), (600, 1000, 0.7), (1500, 2300, 0.25)))
    aire = paso_banda(ruido(dur), 800, 3000) * 0.08
    return (x + aire) * adsr(n, 0.15, 0.2, 0.85, dur * 0.4)


def pembe_bramido():
    """Pembe brama: largo, metálico (el hierro de sus astas vibra) y con el bosque contestando."""
    d = 2.4
    p = Pista(d + 1)
    p.poner(_bramido(d, 150, 330, 0.7), 0.0, 1.0)
    # el hierro de las astas zumba
    zumbido = sum(seno(f, d) * g for f, g in ((523, 0.08), (787, 0.05), (1180, 0.03))) * adsr(_n(d), 0.4, 0.3, 0.6, 0.8)
    p.poner(zumbido, 0.1, 1.0)
    return reverb(p.entera(), 3.2, 0.42, 4000)


def pembe_escarba():
    """Escarba la tierra antes de embestir: tres arañazos y un resoplido."""
    p = Pista(1.0)
    for i in range(3):
        rasgu = paso_banda(ruido(0.12), 300, 2500) * caida(_n(0.12), 0.04) * 0.7
        p.poner(rasgu, i * 0.22, 1.0)
    resopla = paso_banda(ruido(0.35), 400, 1800) * adsr(_n(0.35), 0.02, 0.1, 0.5, 0.2) * 0.6
    p.poner(resopla, 0.62, 1.0)
    return reverb(p.entera(), 0.8, 0.15)


def pembe_galope():
    """Galope: cascos pesados que se alejan."""
    p = Pista(1.4)
    for i in range(6):
        en = i * 0.2 + (0.07 if i % 2 else 0)
        p.poner(tambor("D2", 0.25, 0.9 - i * 0.08, 0.6), en)
        p.poner(paso_bajo(ruido(0.08), 900) * caida(_n(0.08), 0.03) * 0.5, en)
    return reverb(p.entera(), 1.0, 0.18)


def pembe_choque():
    """Las astas se clavan en un árbol: crujido de madera y un «clang» de hierro que vibra."""
    d = 1.6
    p = Pista(d)
    golpe = taiko(1.0, 1.0)
    p.poner(golpe, 0.0, 0.9)
    madera = paso_banda(ruido(0.6), 150, 1500) * caida(_n(0.6), 0.12)
    p.poner(madera, 0.0, 0.9)
    clang = sum(seno(f, 1.4) * caida(_n(1.4), 0.5) * g for f, g in ((311, 0.35), (467, 0.25), (742, 0.18), (1190, 0.1)))
    p.poner(clang, 0.02, 1.0)
    return reverb(p.entera(), 1.6, 0.25)


def pembe_dolor():
    """Le duele: un bramido corto y agudo."""
    return reverb(_bramido(0.7, 260, 420, 1.0) * 0.9, 1.4, 0.3)


def pembe_vencido():
    """El hierro se le cae y Pembe vuelve a ser el guardián del bosque: bramido que se calma y el bosque florece."""
    p = Pista(6.0)
    p.poner(_bramido(1.6, 300, 180, 0.9), 0.0, 1.0)
    for i in range(10):
        trozo = _crujido_piedra(0.3, 300, grave=False) * caida(_n(0.3), 0.08) * 0.5
        p.poner(trozo, 0.9 + i * 0.13, 1.0, pan=(i % 3 - 1) * 0.6)
    p.poner(_bramido(1.8, 160, 240, 0.2) * 0.6, 2.6, 1.0)
    for i, nota in enumerate(("E5", "G#5", "B5", "E6", "F#6", "G#6", "B6", "E7")):
        p.poner(campanita(nota, 1.8, 0.4), 3.2 + i * 0.12)
    return reverb(p.entera(), 3.0, 0.38)


def jabali_grunido():
    """El jabalí de hierro se prepara: gruñido corto y rasposo."""
    d = 0.5
    x = _rugido(d, 95, 130, 1.0) * 0.6 + paso_banda(ruido(d), 200, 900) * adsr(_n(d), 0.02, 0.1, 0.6, 0.2) * 0.4
    return reverb(x, 0.6, 0.12)


# =============================================================================
# LA CIÉNAGA QUIETA: Konokono, la caracola de óxido, y la sopa de Juncia
# =============================================================================

def _gorgoteo(dur, f0=90.0, f1=60.0, burbujas=18, semilla_g=4):
    """Una voz húmeda y grave: un tono que tiembla mucho, filtrado como bajo el agua, con burbujas."""
    n = _n(dur)
    rng = np.random.default_rng(semilla_g)
    f = _desliz(f0, f1, dur) * (1 + 0.12 * np.sin(2 * np.pi * 11 * t(dur)))
    voz = sierra(f, dur) * 0.5 + seno(f * 2, dur) * 0.3
    x = paso_banda(voz, 80, 700) * adsr(n, 0.08, 0.2, 0.8, dur * 0.4)
    for _ in range(burbujas):
        fb = rng.uniform(250, 900)
        d = rng.uniform(0.02, 0.06)
        m = _n(d)
        u = np.arange(m) / SR
        b = np.sin(2 * np.pi * np.cumsum(fb * (1 + 1.8 * u / d)) / SR) * np.exp(-u / (d * 0.4))
        i = rng.integers(0, max(1, n - m))
        x[i:i + m] += b * rng.uniform(0.1, 0.3)
    return x


def _concha(dur=0.4, f=180.0):
    """La concha que roza o golpea: un «toc» hueco de cerámica con un eco de hierro."""
    n = _n(dur)
    hueco = sum(seno(f * k, dur) * caida(n, 0.06 / k) * g for k, g in ((1, 0.6), (2.7, 0.25), (5.1, 0.1)))
    roce = paso_banda(ruido(dur), 900, 4000) * caida(n, 0.03) * 0.3
    return hueco + roce


def konokono_despierta():
    """Konokono despierta: un gorgoteo largo que sube desde el barro y la concha que cruje al moverse."""
    p = Pista(3.0)
    p.poner(_gorgoteo(2.2, 70, 110, 30), 0.0, 1.0)
    for i in range(5):
        p.poner(_crujido_piedra(0.25, 260, grave=True) * caida(_n(0.25), 0.1) * 0.5, 0.6 + i * 0.28, 1.0, pan=(i % 3 - 1) * 0.5)
    p.poner(_chapoteo(0.6, 1.0, 0.6), 1.9, 0.8)
    return reverb(p.entera(), 2.4, 0.35, 3500)


def konokono_rueda():
    """Se mete en la concha y sale rodando: un retumbo que crece y el barro que salpica."""
    d = 1.4
    p = Pista(d + 0.6)
    n = _n(d)
    retumbo = paso_bajo(ruido_rosa(d), 220) * np.linspace(0.3, 1.0, n) * 1.4
    giro = (0.6 + 0.4 * np.sin(2 * np.pi * _desliz(4, 12, d).cumsum() / SR))
    p.poner(retumbo * giro, 0.0, 1.0)
    p.poner(_concha(0.3, 160), 0.0, 0.9)
    for i in range(4):
        p.poner(_chapoteo(0.3, 0.6, 0.7), 0.35 + i * 0.28, 0.6, pan=(i % 2) * 0.8 - 0.4)
    return reverb(p.entera(), 1.2, 0.2)


def konokono_escondida():
    """Se esconde en la concha: un «chof» húmedo y un «toc» hueco."""
    p = Pista(0.9)
    p.poner(paso_banda(ruido(0.2), 200, 1200) * caida(_n(0.2), 0.05) * 0.7, 0.0)
    p.poner(_concha(0.5, 150), 0.08, 1.0)
    return reverb(p.entera(), 0.9, 0.2)


def konokono_traga():
    """Se traga la semilla: un «glup» que baja por la garganta."""
    d = 0.5
    glup = seno(_desliz(420, 110, d, 0.6), d) * adsr(_n(d), 0.01, 0.1, 0.6, 0.25) * 0.8
    garganta = np.pad(_gorgoteo(0.4, 120, 80, 6) * 0.4, (0, _n(d) - _n(0.4)))
    return reverb(paso_bajo(glup, 1400) + garganta, 0.7, 0.15)


def konokono_escupe():
    """Escupe una bola de óxido: un «ptú» húmedo con algo metálico."""
    d = 0.4
    p = Pista(0.7)
    p.poner(paso_banda(ruido(0.12), 500, 3500) * caida(_n(0.12), 0.03), 0.0, 0.9)
    p.poner(seno(_desliz(300, 700, 0.1), 0.1) * caida(_n(0.1), 0.04) * 0.6, 0.02, 1.0)
    p.poner(sum(seno(f, d) * caida(_n(d), 0.12) * g for f, g in ((640, 0.12), (980, 0.07))), 0.03, 1.0)
    return reverb(p.entera(), 0.8, 0.2)


def konokono_dolor():
    """Le duele (la semilla le estalla dentro): gorgoteo agudo y tembloroso."""
    return reverb(_gorgoteo(0.8, 160, 230, 14, 7) * 1.1, 1.2, 0.3)


def konokono_vencida():
    """La herrumbre se le cae, el agua se aclara y las ranas vuelven a cantar."""
    p = Pista(6.5)
    p.poner(_gorgoteo(1.4, 140, 90, 20, 2), 0.0, 1.0)
    for i in range(12):
        trozo = _crujido_piedra(0.25, 320, grave=False) * caida(_n(0.25), 0.07) * 0.45
        p.poner(trozo, 0.7 + i * 0.11, 1.0, pan=(i % 3 - 1) * 0.6)
    p.poner(_chapoteo(1.0, 1.4, 0.8), 2.1, 0.8)
    for i, nota in enumerate(("D5", "F#5", "A5", "D6", "E6", "F#6", "A6", "D7")):
        p.poner(campanita(nota, 1.8, 0.35), 2.6 + i * 0.12)
    for i in range(6):
        p.poner(_croar(0.18 + 0.03 * (i % 2), 150 + 30 * (i % 3)), 4.0 + i * 0.32, 0.5, pan=(i % 3 - 1) * 0.7)
    return reverb(p.entera(), 3.0, 0.35)


def _croar(dur=0.2, f=160.0):
    """Una rana: pulsos rápidos de un tono nasal."""
    n = _n(dur)
    pulsos = (np.sin(2 * np.pi * 38 * t(dur)) > 0.2).astype(float)
    voz = sierra(f, dur) * pulsos
    return paso_banda(voz, 300, 1800) * adsr(n, 0.01, 0.05, 0.8, 0.05) * 0.7


def babosa_chof():
    """La babosa de óxido avanza: un «chof» pegajoso."""
    return reverb(paso_banda(ruido(0.18), 250, 1500) * adsr(_n(0.18), 0.03, 0.05, 0.4, 0.1) * 0.6, 0.5, 0.1)


def sorber():
    """Maisha se toma la sopa: un sorbo, «ahh», y un brillito de vida."""
    p = Pista(1.0)
    p.poner(paso_banda(ruido(0.35), 800, 4500) * adsr(_n(0.35), 0.05, 0.1, 0.7, 0.15) * 0.5, 0.0)
    for i, nota in enumerate(("G5", "B5", "D6")):
        p.poner(campanita(nota, 0.8, 0.35), 0.35 + i * 0.08)
    return reverb(p.entera(), 1.0, 0.2)


def cienaga(dur=30.0):
    """La ciénaga: un zumbido bajo de agua quieta, gotas que caen, burbujas en el barro y alguna rana lejos."""
    rng = np.random.default_rng(13)
    n = _n(dur + 2)
    fondo = paso_bajo(ruido_rosa(dur + 2), 260) * 0.7
    x = fondo.copy()
    for _ in range(int(dur * 2.2)):            # gotas
        f = rng.uniform(900, 2200)
        d = rng.uniform(0.02, 0.05)
        m = _n(d)
        u = np.arange(m) / SR
        g = np.sin(2 * np.pi * np.cumsum(f * (1 + 1.2 * u / d)) / SR) * np.exp(-u / (d * 0.3))
        i = rng.integers(0, n - m)
        x[i:i + m] += g * rng.uniform(0.05, 0.18)
    for _ in range(int(dur * 1.2)):            # burbujas gordas del barro
        f = rng.uniform(120, 300)
        d = rng.uniform(0.06, 0.12)
        m = _n(d)
        u = np.arange(m) / SR
        b = np.sin(2 * np.pi * np.cumsum(f * (1 + 1.0 * u / d)) / SR) * np.exp(-u / (d * 0.4))
        i = rng.integers(0, n - m)
        x[i:i + m] += b * rng.uniform(0.08, 0.2)
    for _ in range(int(dur / 6)):              # ranas lejanas
        i = rng.integers(0, n - _n(0.6))
        c = _croar(0.2, rng.uniform(130, 190)) * 0.12
        x[i:i + len(c)] += c
        x[i + _n(0.3):i + _n(0.3) + len(c)] += c * 0.8
    y = np.stack([x, np.roll(x, 700)], axis=1)
    return _cerrar_bucle(reverb(y, 1.8, 0.3, 5000), dur)


# =============================================================================
# EL CAMPO SEGADO: la Cosechadora Oxidada (motor, cuchillas, vapor y chatarra)
# =============================================================================

def _motor(dur, f0=38.0, f1=38.0, aspereza=0.6):
    """Un motor viejo de vapor: pistonazos graves, traqueteo de chapa y un silbido."""
    n = _n(dur)
    f = _desliz(f0, f1, dur)
    fase = np.cumsum(f) / SR
    golpes = (np.sin(2 * np.pi * fase) > 0.6).astype(float)
    golpes = paso_bajo(golpes, 300) * 1.4
    chapa = paso_banda(ruido(dur), 900, 3500) * (0.5 + 0.5 * np.sin(2 * np.pi * fase * 2)) * 0.25 * aspereza
    fondo = paso_bajo(ruido_rosa(dur), 180) * 0.8
    return (golpes + chapa + fondo) * adsr(n, 0.05, 0.1, 0.9, 0.2)


def cosechadora_arranca():
    """Arranca: el motor tose, coge ritmo y suena el silbato de vapor."""
    p = Pista(2.8)
    p.poner(_motor(2.6, 12, 40, 0.7), 0.0, 1.0)
    silbato = (seno(_desliz(620, 660, 0.9), 0.9) * 0.5 + seno(_desliz(930, 990, 0.9), 0.9) * 0.3) * adsr(_n(0.9), 0.05, 0.1, 0.8, 0.3)
    p.poner(silbato + paso_banda(ruido(0.9), 2000, 6000) * 0.15 * adsr(_n(0.9), 0.02, 0.1, 0.7, 0.3), 1.4, 0.7)
    return reverb(p.entera(), 1.8, 0.3)


def cosechadora_tolva():
    """Abre la tolva de arriba: un chirrido de bisagra oxidada."""
    d = 0.6
    chirrido = sierra(_desliz(420, 260, d, 0.7), d) * (0.6 + 0.4 * np.sin(2 * np.pi * 31 * t(d)))
    return reverb(paso_banda(chirrido, 300, 2500) * adsr(_n(d), 0.02, 0.1, 0.6, 0.2) * 0.6, 0.9, 0.2)


def cosechadora_tuerca():
    """Una tuerca cae: «clonc» de hierro y la chatarra que se amontona."""
    p = Pista(0.8)
    p.poner(sum(seno(f, 0.5) * caida(_n(0.5), 0.12) * g for f, g in ((340, 0.4), (512, 0.3), (861, 0.2))), 0.0)
    p.poner(paso_banda(ruido(0.3), 500, 3000) * caida(_n(0.3), 0.06) * 0.5, 0.02)
    p.poner(_crujido_piedra(0.25, 260, grave=True) * caida(_n(0.25), 0.08) * 0.4, 0.06)
    return reverb(p.entera(), 0.8, 0.2)


def cosechadora_atascada():
    """Se enreda en los brotes: las cuchillas rechinan, el motor se ahoga y la caldera silba al abrirse."""
    p = Pista(2.0)
    p.poner(_motor(0.8, 40, 8, 1.0), 0.0, 0.9)
    rechina = sierra(_desliz(1200, 700, 0.5), 0.5) * adsr(_n(0.5), 0.01, 0.1, 0.6, 0.2)
    p.poner(paso_banda(rechina, 600, 4000) * 0.35, 0.05)
    vapor = paso_banda(ruido(1.2), 2500, 8000) * adsr(_n(1.2), 0.05, 0.2, 0.7, 0.6) * 0.5
    p.poner(vapor, 0.6)
    return reverb(p.entera(), 1.2, 0.25)


def cosechadora_ira():
    """Sube la Ira: el silbato, más agudo y furioso, y un pistonazo."""
    d = 0.8
    silbato = (seno(_desliz(780, 900, d), d) * 0.5 + seno(_desliz(1170, 1350, d), d) * 0.3) * adsr(_n(d), 0.02, 0.1, 0.8, 0.3)
    p = Pista(1.2)
    p.poner(taiko(0.8, 0.9), 0.0, 0.8)
    p.poner(silbato, 0.05, 0.7)
    return reverb(p.entera(), 1.4, 0.3)


def cosechadora_embiste():
    """Frenesí: acelera a fondo (el motor sube y sube)."""
    return reverb(_motor(1.4, 30, 110, 1.0), 0.8, 0.15)


def cosechadora_choque():
    """Se estampa contra el borde: golpe de chapa enorme."""
    p = Pista(1.8)
    p.poner(taiko(1.2, 1.0), 0.0, 1.0)
    p.poner(sum(seno(f, 1.5) * caida(_n(1.5), 0.4) * g for f, g in ((180, 0.35), (271, 0.25), (433, 0.18), (690, 0.1))), 0.0, 1.0)
    p.poner(paso_banda(ruido(0.5), 300, 3000) * caida(_n(0.5), 0.1) * 0.6, 0.0)
    return reverb(p.entera(), 1.6, 0.3)


def cosechadora_dolor():
    """Le dan en la caldera: un estallido de vapor y un quejido de metal."""
    p = Pista(1.0)
    p.poner(paso_banda(ruido(0.5), 1500, 7000) * caida(_n(0.5), 0.15) * 0.7, 0.0)
    quejido = sierra(_desliz(260, 140, 0.6), 0.6) * adsr(_n(0.6), 0.01, 0.1, 0.6, 0.3)
    p.poner(paso_banda(quejido, 150, 1500) * 0.5, 0.03)
    return reverb(p.entera(), 1.0, 0.25)


def cosechadora_vencida():
    """Se apaga: el motor se para, la caldera suspira, la chapa cruje... y crece el trigo (campanitas)."""
    p = Pista(6.5)
    p.poner(_motor(1.8, 40, 6, 0.8), 0.0, 1.0)
    p.poner(paso_banda(ruido(1.6), 1800, 7000) * adsr(_n(1.6), 0.05, 0.3, 0.6, 1.0) * 0.5, 1.2)
    for i in range(10):
        p.poner(_crujido_piedra(0.3, 280, grave=True) * caida(_n(0.3), 0.08) * 0.4, 1.6 + i * 0.15, 1.0, pan=(i % 3 - 1) * 0.6)
    for i, nota in enumerate(("G4", "B4", "D5", "G5", "A5", "B5", "D6", "G6")):
        p.poner(campanita(nota, 2.0, 0.4), 3.4 + i * 0.13)
    return reverb(p.entera(), 3.0, 0.35)


def comprar():
    """Comprar en la tienda de Tawi: cristales que tintinean al caer en la bolsa y un «¡chin!»."""
    p = Pista(1.2)
    for i, nota in enumerate(("E6", "B6", "G#6", "E7")):
        p.poner(campanita(nota, 0.7, 0.35), 0.0 + i * 0.06)
    for i in range(5):
        p.poner(seno(2800 + i * 310, 0.12) * caida(_n(0.12), 0.03) * 0.25, 0.25 + i * 0.05, 1.0, pan=(i % 3 - 1) * 0.5)
    p.poner(paso_banda(ruido(0.2), 400, 2000) * caida(_n(0.2), 0.05) * 0.3, 0.45)
    return reverb(p.entera(), 1.0, 0.25)


def cristal():
    """Se ganan Cristales del Nexo: un brillo frío de cristal."""
    p = Pista(1.0)
    for i, nota in enumerate(("B5", "F#6", "B6")):
        p.poner(campanita(nota, 0.9, 0.3), i * 0.08)
    p.poner(seno(4200, 0.4) * caida(_n(0.4), 0.15) * 0.08, 0.1)
    return reverb(p.entera(), 1.2, 0.3)


def cosechadora_fuego():
    """El acelerón infernal: un «fuuum» de llamarada que se enciende y crepita."""
    d = 1.6
    n = _n(d)
    rugido = paso_banda(ruido_rosa(d), 120, 1800) * adsr(n, 0.08, 0.3, 0.6, 0.6) * 1.2
    barrido = paso_banda(ruido(d), 800, 5000) * np.interp(np.arange(n), [0, n * 0.15, n], [0, 1, 0]) * 0.4
    x = rugido + barrido
    rng = np.random.default_rng(31)
    for _ in range(40):
        i = rng.integers(_n(0.2), n - 400)
        largo = rng.integers(60, 300)
        x[i:i + largo] += paso_banda(rng.normal(0, 1, largo), 1500, 7000) * np.exp(-np.arange(largo) / rng.uniform(15, 60)) * rng.uniform(0.1, 0.35)
    return reverb(x, 1.0, 0.2)


def fuego_quema():
    """Maisha pisa el fuego: un chisporroteo corto."""
    d = 0.35
    x = paso_banda(ruido(d), 2000, 8000) * caida(_n(d), 0.08) * 0.6 + paso_banda(ruido_rosa(d), 200, 1500) * caida(_n(d), 0.12) * 0.4
    return reverb(x, 0.5, 0.15)


def rana_croa():
    """La rana de piedra croa: dos «crooac» graves y rasposos, como piedra que rechina."""
    p = Pista(0.6)
    for k, dt in enumerate((0.0, 0.22)):
        d = 0.16
        base = sierra(_desliz(140 - k * 20, 90, d), d, 12) * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 45 * t(d))))
        p.poner(paso_bajo(base, 1200) * adsr(_n(d), 0.01, 0.05, 0.6, 0.06) * 0.55, dt)
    return reverb(p.entera(), 0.6, 0.15)


def rana_salta():
    """Salta: un «fuuup» que sube."""
    d = 0.3
    return paso_banda(ruido(d), 400, 3000) * np.linspace(0, 1, _n(d)) ** 0.5 * caida(_n(d), 0.25) * 0.4 + \
        seno(_desliz(200, 520, d), d) * caida(_n(d), 0.15) * 0.25


def rana_cae():
    """Aterriza: un golpe de piedra contra la madera, con salpicadura."""
    d = 0.45
    golpe = paso_bajo(ruido_rosa(d), 600) * caida(_n(d), 0.08) * 0.9
    chapoteo = paso_banda(ruido(d), 1500, 6000) * caida(_n(d), 0.18) * 0.35
    return reverb(golpe + chapoteo, 0.5, 0.15)


def eco_voz():
    """Un eco perdido despierta: campanitas que se repiten cada vez más lejos y un coro muy suave que sube."""
    p = Pista(3.2)
    for k, (nota, dt) in enumerate((("E6", 0.0), ("B5", 0.18), ("G#5", 0.42), ("E5", 0.7))):
        p.poner(campanita(nota, 1.6), dt, 0.55 * (0.82 ** k))
        p.poner(campanita(nota, 1.2), dt + 0.9, 0.18 * (0.82 ** k))       # el eco de cada nota
    d = 2.6
    f = 330.0
    voz = (seno(f, d) * 0.5 + seno(f * 1.5, d) * 0.3 + seno(f * 2.0, d) * 0.15) * adsr(_n(d), 1.1, 0.4, 0.6, 1.0)
    p.poner(paso_bajo(voz, 1800) * 0.18, 0.3, 1.0)
    return reverb(p.entera(), 2.4, 0.45)


def _papel(d, f0=1500, f1=7000, ataque=0.01):
    x = paso_banda(ruido(d), f0, f1)
    env = np.minimum(np.linspace(0, 1, _n(d)) / max(ataque / d, 1e-3), 1.0) * np.linspace(1, 0, _n(d)) ** 1.5
    return x * env


def topo_excava():
    """El topo de piedra cava bajo tierra: un rascar sordo y grave de tierra y piedrecitas."""
    p = Pista(0.7)
    for k in range(5):
        d = 0.08 + (k % 2) * 0.04
        p.poner(paso_banda(ruido_rosa(d), 150, 1400) * caida(_n(d), d * 0.5) * 0.7, k * 0.11)
        p.poner(paso_banda(ruido(0.03), 2500, 7000) * caida(_n(0.03), 0.01) * 0.2, k * 0.11 + 0.03)
    return reverb(p.entera(), 0.3, 0.1)


def topo_sale():
    """El topo sale de golpe: un reventón de tierra, piedras que saltan y un chasquido de dientes."""
    p = Pista(0.8)
    p.poner(paso_bajo(ruido_rosa(0.35), 700) * caida(_n(0.35), 0.1) * 1.0, 0.0)
    p.poner(seno(90, 0.2) * caida(_n(0.2), 0.06) * 0.5, 0.0)
    for k in range(4):
        p.poner(paso_banda(ruido(0.04), 1800, 6000) * caida(_n(0.04), 0.012) * 0.3, 0.06 + k * 0.07)
    p.poner(paso_banda(ruido(0.03), 3000, 9000) * caida(_n(0.03), 0.008) * 0.5, 0.12)    # el mordisco
    return reverb(p.entera(), 0.4, 0.12)


def campanilla():
    """Una campanilla de cobre de Fuko: un tilín cálido, con su vibrato."""
    p = Pista(1.4)
    p.poner(campanita("E6", 1.2, 0.5), 0.0)
    p.poner(campanita("B6", 1.0, 0.25), 0.05)
    p.poner(campanita("E6", 0.8, 0.2), 0.32)
    return reverb(p.entera(), 1.0, 0.25)


def cuervo_graznido():
    """El cuervo de óxido grazna: un «craa» áspero y metálico, con un chirrido de hierro."""
    p = Pista(0.6)
    for k, d in enumerate((0.16, 0.12)):
        n = _n(d)
        t = np.arange(n) / 44100
        base = np.sign(np.sin(2 * np.pi * (520 - 180 * t / d) * t)) * 0.3
        x = paso_banda(base + ruido(d) * 0.5, 700, 3200) * adsr(n, 0.01, 0.05, 0.6, 0.4)
        p.poner(x * 0.7, k * 0.2)
    p.poner(paso_banda(ruido(0.08), 4000, 9000) * caida(_n(0.08), 0.03) * 0.15, 0.05)
    return reverb(p.entera(), 0.5, 0.15)


def cuervo_picado():
    """El picado: un silbido de aire que sube y un aleteo de hierro."""
    d = 0.5
    n = _n(d)
    silbido = paso_banda(ruido(d), 1500, 6000) * np.interp(np.arange(n), [0, n * 0.7, n], [0, 1, 0]) * 0.5
    aleteo = paso_bajo(ruido_rosa(d), 500) * (np.sin(np.arange(n) / 44100 * 2 * np.pi * 14) > 0.6) * 0.4
    return reverb(silbido + aleteo, 0.4, 0.12)


def agua_baja():
    """La compuerta se cierra y el foso se vacía: un crujido de madera y un gorgoteo largo que se apaga."""
    p = Pista(3.0)
    p.poner(paso_banda(ruido(0.25), 300, 1500) * caida(_n(0.25), 0.1) * 0.5, 0.0)
    rng = np.random.default_rng(5)
    for k in range(26):
        f = 250 + rng.random() * 500
        d = 0.06 + rng.random() * 0.06
        t = np.arange(_n(d)) / 44100
        burbuja = np.sin(2 * np.pi * (f + 900 * t / d) * t) * caida(_n(d), d * 0.4)
        p.poner(burbuja * 0.35 * (1 - k / 30), 0.2 + k * 0.1 + rng.random() * 0.05)
    p.poner(paso_banda(ruido_rosa(2.6), 200, 1200) * np.linspace(0.4, 0, _n(2.6)), 0.2)
    return reverb(p.entera(), 0.8, 0.2)


def pagina():
    """Pasar una hoja del diario: un roce de papel que sube y un golpecito suave al caer."""
    p = Pista(0.45)
    d = 0.32
    x = _papel(d, 1200, 6500, 0.12) * (0.6 + 0.4 * np.sin(np.linspace(0, 9, _n(d))) ** 2)
    p.poner(x * 0.7, 0.0)
    p.poner(paso_bajo(ruido_rosa(0.06), 900) * caida(_n(0.06), 0.02) * 0.6, 0.3)
    return reverb(p.entera(), 0.4, 0.12)


def pluma():
    """La pluma que escribe en el diario: rasguños cortos y secos sobre el papel, a trompicones."""
    p = Pista(0.7)
    t = 0.0
    k = 0
    while t < 0.6:
        d = 0.03 + (k % 3) * 0.018
        x = paso_banda(ruido(d), 2500, 9000) * caida(_n(d), d * 0.6) * (0.35 + 0.25 * (k % 2))
        p.poner(x, t)
        t += d + 0.02 + (k % 4) * 0.012
        k += 1
    return reverb(p.entera(), 0.3, 0.1)


def libro_abrir():
    """Abrir el diario: el crujido del cuero, la tapa que gira y las hojas que se asientan."""
    p = Pista(0.9)
    p.poner(paso_banda(ruido(0.18), 300, 1800) * caida(_n(0.18), 0.08) * 0.5, 0.0)          # cuero que cruje
    p.poner(_papel(0.4, 900, 5000, 0.15) * 0.55, 0.12)
    p.poner(paso_bajo(ruido_rosa(0.09), 500) * caida(_n(0.09), 0.03) * 0.9, 0.5)            # la tapa cae
    p.poner(_papel(0.2, 2000, 8000, 0.05) * 0.25, 0.55)
    return reverb(p.entera(), 0.5, 0.15)


def libro_cerrar():
    """Cerrar el diario: hojas que se juntan y un golpe seco de la tapa."""
    p = Pista(0.6)
    p.poner(_papel(0.22, 1000, 6000, 0.08) * 0.45, 0.0)
    p.poner(paso_bajo(ruido_rosa(0.12), 450) * caida(_n(0.12), 0.035) * 1.0, 0.18)
    p.poner(seno(110, 0.12) * caida(_n(0.12), 0.03) * 0.35, 0.18)
    return reverb(p.entera(), 0.5, 0.15)


# =============================================================================
# CAÑADA DEL ECO: el murciélago de eco, la onda, los cencerros y la escala de cuerda
# =============================================================================

def murcielago_chillido():
    """El murciélago de eco despierta o avisa: tres chirridos agudos, muy rápidos, y la peña que los repite."""
    p = Pista(1.2)
    for k in range(3):
        d = 0.05
        f = _desliz(4200 - k * 300, 6800 - k * 500, d, 0.6)
        x = seno(f, d) * adsr(_n(d), 0.003, 0.02, 0.5, 0.02)
        x = x + paso_banda(ruido(d), 3000, 8000) * caida(_n(d), 0.01) * 0.25
        p.poner(x * 0.5, k * 0.07)
        p.poner(x * 0.16, 0.38 + k * 0.07)            # el eco de la peña, más lejos
        p.poner(x * 0.06, 0.72 + k * 0.07)
    return reverb(p.entera(), 1.4, 0.3)


def murcielago_grito():
    """El grito que suelta la onda: un chillido que baja y vuelve a subir, áspero y con anillo de piedra."""
    d = 0.42
    n = _n(d)
    u = np.linspace(0, 1, n)
    f = 2600 * (1 - 0.45 * np.sin(u * np.pi)) + 300 * np.sin(u * 2 * np.pi * 18)
    x = seno(f, d) * 0.6 + seno(f * 1.5, d) * 0.25
    x = x * (0.6 + 0.4 * np.sin(2 * np.pi * 70 * u * d))      # el anillo: un temblor rápido
    x = x * adsr(n, 0.01, 0.1, 0.7, 0.15)
    x = x + paso_banda(ruido(d), 1500, 5000) * adsr(n, 0.01, 0.1, 0.4, 0.15) * 0.25
    p = Pista(1.6)
    p.poner(x * 0.7, 0.0)
    p.poner(paso_bajo(x, 3500) * 0.22, 0.5)
    return reverb(p.entera(), 1.8, 0.35)


def onda_rebota():
    """La onda choca con la peña y se da la vuelta: un toc hueco de piedra y un silbido que se aleja al revés."""
    p = Pista(0.9)
    toc = seno(_desliz(420, 180, 0.12), 0.12) * caida(_n(0.12), 0.04) * 0.6
    p.poner(toc, 0.0)
    p.poner(paso_bajo(ruido_rosa(0.08), 900) * caida(_n(0.08), 0.02) * 0.6, 0.0)
    d = 0.4
    silbido = paso_banda(ruido(d), 1800, 6000) * np.linspace(0, 1, _n(d)) ** 2 * 0.3
    p.poner(silbido[::-1] * 0.8, 0.05)
    return reverb(p.entera(), 1.2, 0.3)


def murcielago_mareo():
    """Se traga su propio eco y se marea: un pitido que baja dando tumbos y un golpecito de piedra contra el suelo."""
    p = Pista(1.2)
    d = 0.7
    u = np.linspace(0, 1, _n(d))
    f = 1800 * (1 - 0.6 * u) * (1 + 0.08 * np.sin(2 * np.pi * 7 * u * d))
    p.poner(seno(f, d) * adsr(_n(d), 0.02, 0.1, 0.6, 0.3) * 0.35, 0.0)
    p.poner(paso_bajo(ruido_rosa(0.1), 700) * caida(_n(0.1), 0.03) * 0.7, 0.62)
    p.poner(seno(140, 0.1) * caida(_n(0.1), 0.03) * 0.4, 0.62)
    return reverb(p.entera(), 0.9, 0.25)


def murcielago_aleteo():
    """Despega: tres aletazos de piel, sordos y rápidos."""
    p = Pista(0.6)
    for k in range(3):
        d = 0.09
        x = paso_bajo(ruido_rosa(d), 700 + k * 100) * np.sin(np.linspace(0, np.pi, _n(d))) ** 2
        p.poner(x * 0.8, k * 0.12)
    return reverb(p.entera(), 0.5, 0.15)


def cencerro():
    """Un cencerro de Mbuzi: un «clonc» hueco de cobre viejo, con el badajo que repica dos veces."""
    p = Pista(1.6)
    for k, (dt, fuerza) in enumerate(((0.0, 0.6), (0.14, 0.35), (0.26, 0.18))):
        d = 1.0
        n = _n(d)
        x = (seno(620, d) * caida(n, 0.35) + 0.6 * seno(620 * 2.37, d) * caida(n, 0.18) +
             0.35 * seno(620 * 3.9, d) * caida(n, 0.08) + 0.25 * seno(310, d) * caida(n, 0.25))
        golpe = paso_banda(ruido(0.03), 1200, 5000) * caida(_n(0.03), 0.008)
        p.poner(x * fuerza * 0.5, dt)
        p.poner(golpe * fuerza, dt)
    return reverb(p.entera(), 1.6, 0.3)


def balido():
    """Una cabra que se queja: un «beee» nasal que tiembla deprisa y cae al final."""
    d = 0.55
    u = np.linspace(0, 1, _n(d))
    f = 430 * (1 + 0.10 * np.minimum(u * 8, 1) - 0.14 * u ** 2) * (1 + 0.035 * np.sin(2 * np.pi * 11 * u * d))
    voz = sierra(f, d, 14) * (0.65 + 0.35 * np.sin(2 * np.pi * 11 * u * d))
    x = paso_banda(voz, 700, 1500) + 0.6 * paso_banda(voz, 2100, 3200) + 0.25 * voz
    p = Pista(1.0)
    p.poner(x * adsr(_n(d), 0.03, 0.08, 0.8, 0.18) * 0.6, 0.0)
    return reverb(p.entera(), 1.0, 0.22)


def escala_tramo():
    """Un tramo de la escala de cuerda que se desenrolla: el zumbido de la cuerda y el peldaño que golpea la roca."""
    p = Pista(0.5)
    d = 0.14
    p.poner(paso_banda(ruido(d), 500, 2500) * np.linspace(0, 1, _n(d)) * 0.25, 0.0)
    toc = seno(_desliz(380, 260, 0.08), 0.08) * caida(_n(0.08), 0.025) * 0.5
    p.poner(toc, 0.13)
    p.poner(paso_banda(ruido(0.05), 800, 4000) * caida(_n(0.05), 0.012) * 0.5, 0.13)
    return reverb(p.entera(), 0.8, 0.2)


# =============================================================================
# KAMBARE, EL SILURO DE CIENO
# =============================================================================

def _chapoteo(d, f0=300, f1=2400, fuerza=1.0):
    """Un chapoteo de barro: ruido que se abre y se apaga deprisa, con borboteo."""
    n = _n(d)
    x = paso_banda(ruido_rosa(d), f0, f1) * caida(n, d * 0.3)
    burbujas = seno(_desliz(180, 90, d), d) * (np.sin(np.arange(n) / SR * 2 * np.pi * 22) > 0.4) * caida(n, d * 0.4) * 0.3
    return (x + burbujas) * fuerza


def kambare_ruge():
    """Kambare asoma del cieno: un gruñido grave y húmedo, con burbujas que revientan."""
    p = Pista(1.6)
    d = 1.0
    n = _n(d)
    f = _desliz(70, 52, d)
    voz = (sierra(f, d) * 0.5 + seno(f * 2, d) * 0.3) * adsr(n, 0.08, 0.2, 0.7, 0.4)
    p.poner(paso_bajo(voz, 600) * 0.8, 0.0)
    for k in range(5):
        p.poner(_chapoteo(0.12, 500, 2500, 0.4), 0.2 + k * 0.17)
    return reverb(p.entera(), 1.2, 0.25)


def kambare_salta():
    """El salto: el cieno se abre de golpe y un chorro de barro sube."""
    p = Pista(0.8)
    p.poner(_chapoteo(0.35, 300, 3000, 1.0), 0.0)
    p.poner(paso_banda(ruido(0.3), 1500, 5000) * np.linspace(1, 0, _n(0.3)) * 0.3, 0.05)
    return reverb(p.entera(), 0.6, 0.2)


def kambare_cae():
    """Cae en la orilla: un golpe sordo y pesado, y la ola de barro que se abre."""
    p = Pista(1.2)
    golpe = seno(_desliz(90, 40, 0.3), 0.3) * caida(_n(0.3), 0.1)
    p.poner(golpe * 1.0, 0.0)
    p.poner(paso_bajo(ruido_rosa(0.15), 500) * caida(_n(0.15), 0.05) * 0.9, 0.0)
    p.poner(_chapoteo(0.6, 250, 2000, 0.8), 0.04)
    return reverb(p.entera(), 0.9, 0.25)


def kambare_escupe():
    """Escupe chorros de cieno: tres «ploc» húmedos seguidos."""
    p = Pista(1.0)
    for k in range(3):
        d = 0.14
        p.poner(seno(_desliz(260, 520, d), d) * caida(_n(d), 0.05) * 0.5, k * 0.12)
        p.poner(_chapoteo(0.15, 600, 3000, 0.5), k * 0.12)
    return reverb(p.entera(), 0.6, 0.2)


def kambare_dolor():
    """Le duele: un gruñido que sube, ahogado en barro."""
    d = 0.5
    n = _n(d)
    f = _desliz(80, 150, d)
    x = (sierra(f, d) * 0.5 + seno(f * 3, d) * 0.2) * adsr(n, 0.01, 0.1, 0.6, 0.2)
    return reverb(paso_bajo(x, 900) * 0.9 + _chapoteo(d, 400, 2000, 0.3), 0.7, 0.2)


def kambare_vencido():
    """Vencido: el barro se le cae a trozos (chapoteos que se apagan) y queda un borboteo tranquilo y limpio."""
    p = Pista(3.0)
    for k in range(7):
        p.poner(_chapoteo(0.2, 300 + k * 60, 2500, 0.7 - k * 0.08), k * 0.18)
    for k, nota in enumerate(("E5", "G#5", "B5", "E6")):
        p.poner(campanita(nota, 1.4, 0.35), 1.5 + k * 0.15)
    return reverb(p.entera(), 1.8, 0.35)


def mamba_ruge():
    """Mamba: un bramido grave de cocodrilo que hace vibrar el agua (y un chirrido de hierro viejo)."""
    p = Pista(1.8)
    d = 1.2
    n = _n(d)
    f = _desliz(55, 42, d)
    voz = (sierra(f, d) * 0.5 + seno(f * 2, d) * 0.35) * adsr(n, 0.1, 0.2, 0.7, 0.5)
    temblor = 1 + 0.35 * np.sin(np.arange(n) / SR * 2 * np.pi * 9)
    p.poner(paso_bajo(voz * temblor, 450) * 0.9, 0.0)
    p.poner(paso_banda(ruido(0.5), 2500, 6000) * caida(_n(0.5), 0.2) * 0.12, 0.3)
    for k in range(4):
        p.poner(_chapoteo(0.1, 500, 2200, 0.3), 0.15 + k * 0.22)
    return reverb(p.entera(), 1.2, 0.25)


def mamba_salta():
    """Sale del agua (o se tira): un chapuzón grande."""
    p = Pista(0.9)
    p.poner(_chapoteo(0.45, 250, 3200, 1.0), 0.0)
    p.poner(paso_banda(ruido(0.35), 1800, 6000) * np.linspace(1, 0, _n(0.35)) * 0.3, 0.04)
    return reverb(p.entera(), 0.7, 0.2)


def mamba_muerde():
    """Las mandíbulas se cierran en el poste: un chasquido seco y madera que cruje y se astilla."""
    p = Pista(1.0)
    golpe = seno(_desliz(180, 60, 0.12), 0.12) * caida(_n(0.12), 0.04)
    p.poner(golpe * 1.0, 0.0)
    p.poner(paso_banda(ruido(0.08), 1500, 5000) * caida(_n(0.08), 0.02) * 0.8, 0.0)
    for k in range(5):
        d = 0.05
        p.poner(paso_banda(ruido(d), 800 + k * 300, 4000) * caida(_n(d), 0.015) * (0.5 - k * 0.07), 0.08 + k * 0.06)
    return reverb(p.entera(), 0.6, 0.18)


def mamba_dolor():
    """Le duele: un bufido que sube, con el hierro de las placas rechinando."""
    d = 0.5
    n = _n(d)
    f = _desliz(70, 130, d)
    x = (sierra(f, d) * 0.5 + seno(f * 3, d) * 0.2) * adsr(n, 0.01, 0.1, 0.6, 0.2)
    chirrido = paso_banda(ruido(d), 3000, 7000) * caida(n, 0.15) * 0.15
    return reverb(paso_bajo(x, 800) * 0.9 + chirrido, 0.6, 0.2)


def mamba_coletazo():
    """El coletazo: un latigazo de aire y agua que barre."""
    p = Pista(0.8)
    d = 0.35
    silbido = paso_banda(ruido(d), 600, 3000) * np.sin(np.linspace(0, np.pi, _n(d))) * 0.7
    p.poner(silbido, 0.0)
    p.poner(_chapoteo(0.3, 300, 2500, 0.6), 0.25)
    return reverb(p.entera(), 0.6, 0.2)


def mamba_vencido():
    """Vencido: las placas de herrumbre caen al agua una a una y queda un borboteo tranquilo y limpio."""
    p = Pista(3.2)
    for k in range(8):
        p.poner(paso_banda(ruido(0.06), 1200, 5000) * caida(_n(0.06), 0.02) * 0.4, k * 0.16)
        p.poner(_chapoteo(0.18, 400 + k * 50, 2600, 0.5 - k * 0.04), k * 0.16 + 0.05)
    for k, nota in enumerate(("D5", "F#5", "A5", "D6")):
        p.poner(campanita(nota, 1.4, 0.35), 1.6 + k * 0.15)
    return reverb(p.entera(), 1.8, 0.35)


def raiz_ronca():
    """Una raíz enorme que ronca: un rugido de madera muy grave, lento, que sube y baja."""
    d = 1.6
    n = _n(d)
    f = 38 + 6 * np.sin(np.linspace(0, np.pi, n))
    x = (sierra(f, d) * 0.4 + seno(f * 2, d) * 0.3) * np.sin(np.linspace(0, np.pi, n)) ** 2
    crujido = paso_banda(ruido(d), 600, 2000) * (np.sin(np.linspace(0, 40, n)) > 0.95) * 0.15
    return reverb(paso_bajo(x, 300) + crujido, 1.2, 0.3)


def raiz_despierta():
    """Se le abre el ojo: un crujido seco de madera que se tensa."""
    p = Pista(0.8)
    for k in range(6):
        d = 0.05
        p.poner(paso_banda(ruido(d), 900 + k * 200, 4000) * caida(_n(d), 0.02) * 0.5, k * 0.07)
    p.poner(seno(_desliz(60, 90, 0.5), 0.5) * caida(_n(0.5), 0.2) * 0.5, 0.0)
    return reverb(p.entera(), 0.8, 0.25)


def raiz_azota():
    """El latigazo de la raíz: aire que silba y un golpe de madera contra la roca."""
    p = Pista(0.9)
    d = 0.3
    p.poner(paso_banda(ruido(d), 500, 2600) * np.sin(np.linspace(0, np.pi, _n(d))) * 0.8, 0.0)
    golpe = seno(_desliz(120, 45, 0.25), 0.25) * caida(_n(0.25), 0.07)
    p.poner(golpe, 0.28)
    p.poner(paso_banda(ruido(0.1), 1500, 5000) * caida(_n(0.1), 0.03) * 0.6, 0.28)
    return reverb(p.entera(), 0.7, 0.22)


def guardian_brama():
    """El Guardián brama dormido: un bramido de ciervo enorme, ronco y hueco, con un eco de madera."""
    p = Pista(2.0)
    d = 1.4
    n = _n(d)
    f = np.concatenate([np.linspace(70, 140, n // 3), np.linspace(140, 60, n - n // 3)])
    voz = (sierra(f, d) * 0.45 + seno(f * 2, d) * 0.3 + seno(f * 3.01, d) * 0.12) * adsr(n, 0.15, 0.2, 0.7, 0.5)
    p.poner(paso_bajo(voz, 900) * 0.9, 0.0)
    p.poner(paso_banda(ruido(0.6), 300, 1200) * caida(_n(0.6), 0.3) * 0.15, 0.2)
    return reverb(p.entera(), 1.8, 0.4)


def guardian_carga():
    """Carga: pezuñas de madera que golpean la roca, cada vez más deprisa."""
    p = Pista(0.9)
    for k in range(6):
        t = 0.15 * (1 - k * 0.08) * k
        golpe = seno(_desliz(160, 70, 0.08), 0.08) * caida(_n(0.08), 0.03)
        p.poner(golpe * 0.8, t)
        p.poner(paso_banda(ruido(0.05), 800, 3000) * caida(_n(0.05), 0.02) * 0.4, t)
    return reverb(p.entera(), 0.9, 0.3)


def mascara_cruje():
    """La máscara de hueso se agrieta: un crujido seco y un pitido violeta."""
    p = Pista(0.6)
    p.poner(paso_banda(ruido(0.12), 2000, 7000) * caida(_n(0.12), 0.04) * 0.7, 0.0)
    p.poner(seno(_desliz(1800, 900, 0.3), 0.3) * caida(_n(0.3), 0.1) * 0.15, 0.02)
    return reverb(p.entera(), 0.7, 0.25)


def mascara_rompe():
    """La máscara estalla: cristal de hueso que se rompe y una nota limpia que sube, de alivio."""
    p = Pista(3.2)
    for k in range(10):
        p.poner(paso_banda(ruido(0.08), 1500 + k * 300, 8000) * caida(_n(0.08), 0.03) * (0.6 - k * 0.04), k * 0.05)
    for k, nota in enumerate(("D5", "A5", "D6", "F#6")):
        p.poner(campanita(nota, 1.6, 0.35), 0.9 + k * 0.18)
    return reverb(p.entera(), 2.0, 0.4)


def cangrejo_chasca():
    """El cangrejo de herrumbre chasca las pinzas: dos clics metálicos secos, con un rechinar de óxido."""
    p = Pista(0.5)
    for k in range(2):
        d = 0.05
        p.poner(paso_banda(ruido(d), 2500, 8000) * caida(_n(d), 0.008) * 0.8, k * 0.09)
        p.poner(seno(_desliz(1800, 1200, d), d) * caida(_n(d), 0.01) * 0.3, k * 0.09)
    p.poner(paso_banda(ruido(0.12), 900, 2600) * np.linspace(0.3, 0, _n(0.12)), 0.2)
    return reverb(p.entera(), 0.4, 0.15)


def cangrejo_vuelca():
    """La semilla vuelca al cangrejo: un golpe de chapa contra la arena y un pataleo de patitas."""
    p = Pista(0.9)
    p.poner(seno(_desliz(320, 140, 0.18), 0.18) * caida(_n(0.18), 0.06) * 0.6, 0.0)
    p.poner(paso_banda(ruido(0.1), 1500, 6000) * caida(_n(0.1), 0.03) * 0.5, 0.0)
    for k in range(6):
        p.poner(paso_banda(ruido(0.03), 3000, 9000) * caida(_n(0.03), 0.008) * 0.35, 0.25 + k * 0.07)
    return reverb(p.entera(), 0.5, 0.18)



# =============================================================================
# LOS HECHICEROS DE GIZA (Bundi, el búho-mago, y Buibui, la araña-bruja)
# =============================================================================

def bundi_ulula():
    """Bundi se fija en Maisha: un «u-uu» de búho, hueco y grave, con un temblor violeta por debajo."""
    p = Pista(1.4)
    for k, (f0, f1, d, en) in enumerate(((330, 300, 0.22, 0.0), (360, 290, 0.42, 0.32))):
        f = _desliz(f0, f1, d)
        x = seno(f, d) * 0.7 + seno(f * 2, d) * 0.12 + paso_bajo(ruido_rosa(d), 900) * 0.15
        x = x * adsr(_n(d), 0.04, 0.05, 0.8, 0.12)
        p.poner(x * 0.7, en)
    d = 1.0
    p.poner(seno(_desliz(110, 90, d), d) * adsr(_n(d), 0.2, 0.2, 0.5, 0.4) * 0.15, 0.1)
    return reverb(p.entera(), 1.6, 0.35)


def bundi_conjura():
    """Alza el bastón: un zumbido que sube y unas campanitas desafinadas que se van juntando."""
    d = 0.8
    p = Pista(1.3)
    f = _desliz(180, 720, d, 1.6)
    zumbido = (seno(f, d) * 0.4 + sierra(f * 0.5, d) * 0.08) * np.linspace(0, 1, _n(d)) ** 1.5
    p.poner(paso_bajo(zumbido, 2500) * 0.6, 0.0)
    for k in range(5):
        p.poner(campanita(1400 + k * 173, 0.25) * 0.12, 0.1 + k * 0.13)
    return reverb(p.entera(), 1.4, 0.3)


def bundi_lanza():
    """Suelta la bola de Giza: un «fsss» que se aleja con un tono que baja."""
    d = 0.45
    p = Pista(0.9)
    p.poner(paso_banda(ruido(d), 900, 4000) * caida(_n(d), 0.18) * 0.5, 0.0)
    p.poner(seno(_desliz(900, 300, d), d) * caida(_n(d), 0.2) * 0.35, 0.0)
    return reverb(p.entera(), 1.0, 0.3)


def bundi_esfuma():
    """Desaparece en plumas: un aleteo suave y un soplo que se cierra de golpe."""
    p = Pista(0.9)
    for k in range(2):
        d = 0.1
        x = paso_bajo(ruido_rosa(d), 1200) * np.sin(np.linspace(0, np.pi, _n(d))) ** 2
        p.poner(x * 0.5, k * 0.09)
    d = 0.35
    soplo = paso_banda(ruido(d), 2000, 7000) * np.linspace(1, 0, _n(d)) ** 2
    p.poner(soplo[::-1] * 0.35, 0.15)
    return reverb(p.entera(), 1.2, 0.35)


def orbe_rebota():
    """El escudo devuelve la bola: un «clinc» de cristal y la bola que vuelve silbando más aguda."""
    p = Pista(0.8)
    p.poner(campanita(2200, 0.3) * 0.5, 0.0)
    p.poner(campanita(3300, 0.2) * 0.25, 0.01)
    d = 0.35
    p.poner(seno(_desliz(500, 1300, d), d) * caida(_n(d), 0.2) * 0.3, 0.05)
    return reverb(p.entera(), 1.0, 0.3)


def buibui_invoca():
    """La araña-bruja abre su nido: un rasgueo de patas secas y un chirrido de bichos que salen."""
    p = Pista(1.2)
    for k in range(8):
        d = 0.03
        x = paso_banda(ruido(d), 2500, 7000) * caida(_n(d), 0.01)
        p.poner(x * 0.35, k * 0.045)
    for k in range(4):
        d = 0.08
        x = seno(_desliz(3200 + k * 200, 2600, d), d) * adsr(_n(d), 0.005, 0.02, 0.5, 0.03)
        p.poner(x * 0.18, 0.4 + k * 0.09)
    return reverb(p.entera(), 1.1, 0.3)


def mende_corre():
    """Un bicho de óxido correteando: tic-tic-tic metálico, muy rápido."""
    p = Pista(0.3)
    for k in range(5):
        d = 0.012
        p.poner(paso_alto(ruido(d), 3500) * caida(_n(d), 0.004) * 0.4, k * 0.035)
    return p.entera()


def mende_muere():
    """Se aplasta un bicho: un crujido de chapa pequeñita."""
    p = Pista(0.35)
    p.poner(paso_banda(ruido(0.06), 1500, 6000) * caida(_n(0.06), 0.02) * 0.6, 0.0)
    p.poner(seno(_desliz(900, 300, 0.08), 0.08) * caida(_n(0.08), 0.03) * 0.3, 0.0)
    return reverb(p.entera(), 0.6, 0.2)


def rango_nuevo():
    """Un rango nuevo del Bestiario: tres notas de kalimba que suben y una campanita."""
    p = Pista(1.4)
    for k, f in enumerate((523.25, 659.25, 783.99)):
        p.poner(kalimba(f, 0.5) * 0.4, k * 0.1)
    p.poner(campanita(1567.98, 0.6) * 0.25, 0.32)
    return reverb(p.entera(), 1.4, 0.3)

def hielo_runa():
    """El Sigilo de Hielo cristaliza la tinta: un crujido gélido que se endurece y tres esquirlas de cristal agudas."""
    p = Pista(1.1)
    d = 0.55
    soplo = paso_banda(ruido(d), 1800, 7500) * np.sin(np.linspace(0, np.pi, _n(d))) ** 1.4
    p.poner(soplo * 0.45, 0.0)
    for k in range(5):
        dk = 0.045
        crujido = paso_banda(ruido(dk), 1400 + k * 350, 6500) * caida(_n(dk), 0.015)
        p.poner(crujido * (0.55 - k * 0.06), 0.04 + k * 0.065)
    for k, nota in enumerate(("E6", "B6", "G6")):
        p.poner(campanita(nota, 0.55, 0.28 - k * 0.05), 0.08 + k * 0.09)
    return reverb(p.entera(), 0.9, 0.28)


def hielo_pisar():
    """Maisha salta sobre una placa de tinta helada: golpe hueco sobre el hielo, crujido corto y leve chapoteo debajo."""
    p = Pista(0.55)
    golpe = seno(_desliz(240, 95, 0.11), 0.11) * caida(_n(0.11), 0.04)
    p.poner(golpe * 0.65, 0.0)
    p.poner(paso_banda(ruido(0.06), 2200, 7200) * caida(_n(0.06), 0.018) * 0.55, 0.01)
    p.poner(campanita("B6", 0.25, 0.16), 0.02)
    p.poner(_chapoteo(0.18, 350, 1800, 0.28), 0.05)
    return reverb(p.entera(), 0.5, 0.18)


def hielo_romper():
    """La placa de tinta helada se agrieta y se deshace en la corriente: crujidos de hielo que estalla y chapuzón."""
    p = Pista(1.0)
    for k in range(7):
        dk = 0.05
        p.poner(paso_banda(ruido(dk), 1600 + k * 320, 8000) * caida(_n(dk), 0.018) * (0.65 - k * 0.06), k * 0.045)
    for k, nota in enumerate(("G6", "E6", "B5")):
        p.poner(campanita(nota, 0.4, 0.22 - k * 0.04), 0.05 + k * 0.08)
    p.poner(_chapoteo(0.35, 280, 2400, 0.55), 0.18)
    return reverb(p.entera(), 0.85, 0.25)


def carga_sismica():
    """Maisha embiste con la Carga Sísmica: golpe grave de tierra, deslizamiento de roca y destello de ámbar."""
    p = Pista(0.65)
    d = 0.48
    n = _n(d)
    empuje = seno(_desliz(170, 48, d), d) * caida(n, 0.12) * 0.85
    roca = _crujido_piedra(d, 220, grave=True) * adsr(n, 0.01, 0.08, 0.55, 0.2) * 0.65
    soplo = barrido_bajo(ruido_rosa(d), 1400, 260) * caida(n, 0.14) * 0.45
    p.poner(empuje + roca + soplo, 0.0)
    for k, nota in enumerate(("D5", "A5", "D6")):
        p.poner(campanita(nota, 0.42, 0.22 - k * 0.04), 0.03 + k * 0.045)
    return reverb(p.entera(), 0.75, 0.22)


def roca_romper():
    """Un muro agrietado o coraza de basalto salta en pedazos con destello de ámbar."""
    p = Pista(0.85)
    d = 0.65
    n = _n(d)
    golpe = taiko(0.45, 0.85)
    escombros = _crujido_piedra(d, 310, grave=True) * caida(n, 0.22) * 0.9
    p.poner(golpe, 0.0)
    p.poner(escombros, 0.02)
    for k, nota in enumerate(("A5", "D6", "F#6")):
        p.poner(campanita(nota, 0.5, 0.18), 0.08 + k * 0.06)
    return reverb(p.entera(), 0.95, 0.25)


def diapason_ambar():
    """Un pilar-diapasón o horno de Mji-Jiwe resuena al recibir un impacto sísmico."""
    p = Pista(1.5)
    for k, (nota, t0, vol) in enumerate((("D5", 0.0, 0.42), ("A5", 0.04, 0.34), ("D6", 0.09, 0.28), ("F#6", 0.15, 0.22))):
        p.poner(campanita(nota, 1.25 - k * 0.1, vol), t0)
    zumbido = seno(293.66, 1.2) * adsr(_n(1.2), 0.02, 0.2, 0.45, 0.6) * 0.22
    p.poner(zumbido, 0.0)
    return reverb(p.entera(), 1.6, 0.32)


def vagoneta_rodar():
    """Una vagoneta de hierro cargada de ámbar rueda por los raíles tras un golpe sísmico."""
    p = Pista(0.95)
    d = 0.85
    n = _n(d)
    rampa_v = np.sin(np.linspace(0, np.pi, n))
    rodar = paso_banda(ruido_rosa(d), 220, 1400) * rampa_v * 0.55
    p.poner(rodar, 0.0)
    for k in range(6):
        tk = 0.04 + k * 0.12
        p.poner(campanita("A4" if k % 2 == 0 else "D5", 0.12, 0.18), tk)
    return reverb(p.entera(), 0.6, 0.18)


def aguja_cambiar():
    """Chasquido metálico de una palanca de cambio de agujas al girar los raíles."""
    p = Pista(0.45)
    d = 0.22
    golpe = paso_banda(ruido(d), 600, 4200) * caida(_n(d), 0.04) * 0.7
    p.poner(golpe, 0.0)
    p.poner(campanita("A4", 0.25, 0.35), 0.02)
    p.poner(campanita("E5", 0.3, 0.38), 0.11)
    return reverb(p.entera(), 0.5, 0.18)


def geoda_encender():
    """Una geoda resonante se enciende en la oscuridad de la mina con un acorde cálido de ámbar."""
    p = Pista(1.4)
    for k, nota in enumerate(("D5", "F#5", "A5", "D6")):
        p.poner(campanita(nota, 1.1 - k * 0.1, 0.32 - k * 0.04), k * 0.055)
    brillo = seno(587.33, 1.0) * adsr(_n(1.0), 0.03, 0.2, 0.4, 0.5) * 0.18
    p.poner(brillo, 0.0)
    return reverb(p.entera(), 1.5, 0.32)


def kifaru_embiste():
    """El Kifaru de Basalto bufa y arranca su embestida pesada por la cámara."""
    p = Pista(0.95)
    d = 0.75
    n = _n(d)
    bramido = sierra(_desliz(115, 58, d), d, 16) * adsr(n, 0.04, 0.15, 0.65, 0.25) * 0.55
    roca = _crujido_piedra(d, 240, grave=True) * caida(n, 0.28) * 0.65
    p.poner(paso_bajo(bramido, 780) + roca, 0.0)
    p.poner(taiko(0.5, 0.75), 0.08)
    return reverb(p.entera(), 0.9, 0.24)


def rayo_runa():
    """El Sigilo de Rayo descarga en el suelo: chasquido eléctrico seco, arco voltaico y chispas."""
    p = Pista(0.65)
    d = 0.22
    n = _n(d)
    arco = paso_banda(ruido(d), 2200, 7800) * caida(n, 0.04) * 0.85
    chispa_tono = sierra(_desliz(3400, 480, d), d, 8) * caida(n, 0.06) * 0.5
    p.poner(arco + chispa_tono, 0.0)
    rng = np.random.default_rng(77)
    for k in range(4):
        tk = 0.03 + k * 0.04
        dk = 0.04
        ch = paso_alto(ruido(dk), 4000) * caida(_n(dk), 0.01) * 0.35
        p.poner(ch, tk, pan=float(rng.uniform(-0.5, 0.5)))
    return reverb(p.entera(), 0.6, 0.18)


def bobina_encender():
    """Una bobina astral se activa con rayo: zumbido ascendente armónico de corriente y destello cósmico."""
    p = Pista(1.1)
    d = 0.65
    n = _n(d)
    zumbido = (seno(_desliz(110, 220, d), d) * 0.5 + seno(_desliz(220, 440, d), d) * 0.35) * adsr(n, 0.08, 0.15, 0.6, 0.2)
    p.poner(zumbido, 0.0)
    for k, nota in enumerate(("D5", "A5", "D6", "F#6")):
        p.poner(campanita(nota, 0.8 - k * 0.1, 0.3 - k * 0.04), 0.08 + k * 0.07)
    return reverb(p.entera(), 1.2, 0.28)


def bobina_apagar():
    """Una bobina astral pierde la carga: zumbido descendente y disipación de energía."""
    p = Pista(0.7)
    d = 0.45
    n = _n(d)
    bajada = seno(_desliz(330, 75, d), d) * caida(n, 0.15) * 0.6
    soplo = paso_bajo(ruido_rosa(d), 1200) * caida(n, 0.18) * 0.4
    p.poner(bajada + soplo, 0.0)
    return reverb(p.entera(), 0.5, 0.15)


def saa_tictac():
    """El autómata Saa patrulla: tictac metálico de escape de reloj y engranajes finos."""
    p = Pista(0.5)
    d = 0.08
    tic = paso_banda(ruido(d), 1600, 4500) * caida(_n(d), 0.015) * 0.65
    tac = paso_banda(ruido(d), 1200, 3800) * caida(_n(d), 0.015) * 0.55
    p.poner(tic, 0.0)
    p.poner(tac, 0.22)
    p.poner(campanita(1760.0, 0.08, 0.2), 0.005)
    p.poner(campanita(1320.0, 0.08, 0.18), 0.225)
    return reverb(p.entera(), 0.35, 0.12)


def saa_mazazo():
    """Saa asesta un mazazo con su brazo de latón."""
    p = Pista(0.65)
    d = 0.4
    n = _n(d)
    golpe = taiko(0.35, 0.8)
    laton = paso_banda(ruido(d), 700, 3200) * caida(n, 0.08) * 0.7
    p.poner(golpe, 0.0)
    p.poner(laton, 0.01)
    p.poner(campanita("B4", 0.35, 0.3), 0.02)
    return reverb(p.entera(), 0.6, 0.2)


def saa_sobrecarga():
    """Saa es sobrecargado con el Sigilo de Rayo: muelles que saltan y engranajes desbocados."""
    p = Pista(1.2)
    d = 0.5
    descarga = paso_banda(ruido(d), 2500, 8000) * caida(_n(d), 0.1) * 0.75
    p.poner(descarga, 0.0)
    for k in range(5):
        tk = 0.06 + k * 0.07
        f_muelle = 800 + k * 260
        muelle = seno(f_muelle, 0.12) * caida(_n(0.12), 0.03) * 0.35
        p.poner(muelle, tk)
    p.poner(taiko(0.4, 0.7), 0.4)
    return reverb(p.entera(), 0.85, 0.25)


def kengele_tanido():
    """Un tañido mudo de Kengele: golpe grave de aire comprimido sin nota musical."""
    p = Pista(0.9)
    d = 0.6
    n = _n(d)
    aire = seno(_desliz(62, 38, d), d) * caida(n, 0.22) * 0.95
    soplo = paso_bajo(ruido_rosa(d), 320) * caida(n, 0.18) * 0.6
    p.poner(aire + soplo, 0.0)
    return reverb(p.entera(), 0.8, 0.2)


def kengele_embiste():
    """Kengele oscila pesadamente por la cúpula y embiste con su badajo de hielo."""
    p = Pista(1.1)
    d = 0.85
    n = _n(d)
    vuelo = barrido_bajo(ruido_rosa(d), 500, 180) * caida(n, 0.3) * 0.65
    crujido = paso_banda(ruido(d), 1400, 6000) * caida(n, 0.08) * 0.45
    p.poner(vuelo + crujido, 0.0)
    p.poner(taiko(0.5, 0.8), 0.1)
    return reverb(p.entera(), 1.0, 0.25)


def kengele_resuena():
    """¡Kengele resuena al chocar con los diapasones! Campanada colosal de bronce, plena y majestuosa."""
    p = Pista(3.2)
    dur = 2.8
    n = _n(dur)
    fundamentales = [164.81, 246.94, 329.63, 392.0, 493.88, 659.25]
    for i, f in enumerate(fundamentales):
        vol = 0.45 / (1.0 + i * 0.35)
        tau = 0.65 + i * 0.15
        camp = seno(f, dur) * caida(n, tau) * vol
        inarm = seno(f * 2.76, dur * 0.4) * caida(_n(dur * 0.4), 0.12) * (vol * 0.5)
        p.poner(camp, 0.0)
        p.poner(inarm, 0.005)
    impacto = paso_banda(ruido(0.3), 800, 4500) * caida(_n(0.3), 0.04) * 0.7
    p.poner(impacto, 0.0)
    return reverb(p.entera(), 2.4, 0.38)


def kengele_vencida():
    """Kengele es derrotada: el badajo de hielo se rompe y el bronce pierde el tono."""
    p = Pista(2.0)
    d = 0.9
    n = _n(d)
    hielo = paso_alto(ruido(d), 2000) * caida(n, 0.12) * 0.8
    p.poner(hielo, 0.0)
    for k, nota in enumerate(("E5", "B5", "E6")):
        p.poner(campanita(nota, 0.5, 0.25), 0.02 + k * 0.05)
    bronce_apagado = seno(_desliz(220, 110, 1.2), 1.2) * caida(_n(1.2), 0.3) * 0.4
    p.poner(bronce_apagado, 0.15)
    return reverb(p.entera(), 1.8, 0.3)


def pulso_magnetico():
    """El 2.º poder del Arte de la Tierra: onda expansiva magnética que polariza el hierro meteórico."""
    p = Pista(1.1)
    d = 0.75
    n = _n(d)
    zumbido = (seno(_desliz(80, 240, d), d) * 0.6 + seno(_desliz(160, 480, d), d) * 0.4) * adsr(n, 0.05, 0.18, 0.65, 0.25)
    onda = barrido_bajo(ruido_rosa(d), 2000, 300) * caida(n, 0.22) * 0.55
    p.poner(zumbido + onda, 0.0)
    for k, nota in enumerate(("D5", "G#5", "A5", "D6")):
        p.poner(campanita(nota, 0.7 - k * 0.1, 0.28 - k * 0.04), 0.05 + k * 0.06)
    return reverb(p.entera(), 1.2, 0.28)


def bloque_atraer():
    """Un bloque o puente-grúa de hierro meteórico es atraído por el pulso magnético y desliza con fuerza."""
    p = Pista(0.9)
    d = 0.65
    n = _n(d)
    arrastre = paso_banda(ruido(d), 350, 2200) * adsr(n, 0.04, 0.15, 0.7, 0.2) * 0.7
    impacto_tope = taiko(0.4, 0.75)
    p.poner(arrastre, 0.0)
    p.poner(impacto_tope, 0.35)
    p.poner(campanita("D5", 0.4, 0.3), 0.37)
    return reverb(p.entera(), 0.7, 0.2)


def kovu_sumerge():
    """La Kovu de Escoria se sumerge en el río de escoria incandescente con chapoteo de magma espeso."""
    p = Pista(0.85)
    d = 0.6
    n = _n(d)
    chof = paso_bajo(ruido_rosa(d), 650) * caida(n, 0.18) * 0.75
    burbujas = sierra(_desliz(280, 95, d), d, 8) * adsr(n, 0.03, 0.1, 0.4, 0.25) * 0.45
    p.poner(chof + burbujas, 0.0)
    return reverb(p.entera(), 0.75, 0.22)


def kovu_enfria():
    """El Kovu de Escoria cae sobre piedra fría: su coraza de hierro fundido se apaga con siseo de vapor y se agrieta."""
    p = Pista(1.2)
    d = 0.85
    n = _n(d)
    siseo = paso_alto(ruido(d), 2800) * caida(n, 0.28) * 0.75
    grieta = _crujido_piedra(0.45, 260) * caida(_n(0.45), 0.12) * 0.8
    p.poner(siseo, 0.0)
    p.poner(grieta, 0.12)
    p.poner(campanita("A5", 0.35, 0.25), 0.15)
    return reverb(p.entera(), 1.0, 0.25)


def nyundo_tenaza():
    """Chasquido metálico de las tenazas incandescentes de Nyundo al cerrarse y golpear."""
    p = Pista(0.6)
    d = 0.35
    n = _n(d)
    mordisco = paso_banda(ruido(d), 1200, 6500) * caida(n, 0.05) * 0.85
    yunque = taiko(0.3, 0.7)
    p.poner(mordisco, 0.0)
    p.poner(yunque, 0.02)
    p.poner(campanita("D6", 0.4, 0.35), 0.02)
    return reverb(p.entera(), 0.6, 0.22)


def resonancia_ambar():
    """El 3.º poder del Arte de la Tierra: acorde cálido de ámbar cristalino que vibra y despierta los puentes."""
    p = Pista(1.1)
    d = 0.9
    n = _n(d)
    halo = seno(_desliz(293.66, 440.0, d), d) * adsr(n, 0.06, 0.25, 0.55, 0.3) * 0.45
    brisa = barrido_bajo(ruido_rosa(d), 3200, 900) * caida(n, 0.25) * 0.3
    p.poner(halo + brisa, 0.0)
    for k, nota in enumerate(("D5", "F#5", "A5", "D6")):
        p.poner(campanita(nota, 0.85 - k * 0.1, 0.30 - k * 0.03), 0.02 + k * 0.055)
    return reverb(p.entera(), 1.6, 0.34)


def puente_cristal():
    """Un puente de cristal astral se materializa placa a placa en el aire sobre el abismo estelar."""
    p = Pista(0.95)
    notas = ("A5", "D6", "F#6", "A6", "D7")
    for k, nota in enumerate(notas):
        p.poner(campanita(nota, 0.55, 0.25 - k * 0.02), k * 0.08)
    d = 0.55
    brillo = paso_alto(ruido_rosa(d), 3200) * caida(_n(d), 0.14) * 0.35
    p.poner(brillo, 0.04)
    return reverb(p.entera(), 1.4, 0.3)


def popo_chillido():
    """Chillido sonar agudo de Popo Astral, el murciélago ciego de alas de ámbar."""
    p = Pista(0.5)
    for k in range(2):
        d = 0.14
        n = _n(d)
        chirp = (seno(_desliz(2200, 3600, d), d) * 0.65 + seno(_desliz(3600, 1400, d), d) * 0.35) * adsr(n, 0.01, 0.04, 0.5, 0.05)
        p.poner(chirp * 0.7, k * 0.17)
    aleteo = paso_banda(ruido(0.2), 1400, 4200) * caida(_n(0.2), 0.06) * 0.28
    p.poner(aleteo, 0.0)
    return reverb(p.entera(), 0.7, 0.25)


def kipanga_picado():
    """Silbido cortante de Kipanga Astral cayendo en picado desde lo alto entre nubes estelares."""
    p = Pista(0.75)
    d = 0.65
    n = _n(d)
    silbo = seno(_desliz(1750, 460, d), d) * adsr(n, 0.04, 0.15, 0.7, 0.2) * 0.42
    viento = barrido_bajo(ruido_rosa(d), 4200, 700) * adsr(n, 0.05, 0.2, 0.6, 0.2) * 0.72
    p.poner(silbo + viento, 0.0)
    return reverb(p.entera(), 0.9, 0.26)


def kipanga_pluma():
    """Ráfaga de plumas de cristal negro clavándose en las terrazas de obsidiana."""
    p = Pista(0.6)
    for k, nota in enumerate(("E6", "B5", "A6")):
        t0 = k * 0.08
        d = 0.16
        golpe = paso_banda(ruido(d), 2400, 7500) * caida(_n(d), 0.035) * 0.65
        p.poner(golpe, t0)
        p.poner(campanita(nota, 0.35, 0.28), t0 + 0.01)
    p.poner(taiko(0.25, 0.45), 0.02)
    return reverb(p.entera(), 0.75, 0.24)


def corazon_latido():
    """Latido profundo del Corazón del Meteorito resonando en las paredes del cráter."""
    p = Pista(1.1)
    for i, f0 in enumerate((64.0, 52.0)):
        t0 = i * 0.24
        d = 0.45
        n = _n(d)
        golpe = seno(_desliz(f0, 32.0, d), d) * caida(n, 0.14) * (0.85 if i == 0 else 0.55)
        p.poner(golpe, t0)
    p.poner(campanita("D5", 0.9, 0.18), 0.02)
    return reverb(p.entera(), 1.6, 0.35)


def corazon_aro():
    """Giro pesado de los aros de hierro meteórico encajando alrededor de la semilla estelar."""
    p = Pista(0.85)
    d = 0.65
    n = _n(d)
    roce = paso_banda(ruido_rosa(d), 450, 2600) * adsr(n, 0.05, 0.18, 0.65, 0.2) * 0.68
    cierre = taiko(0.32, 0.75)
    p.poner(roce, 0.0)
    p.poner(cierre, 0.36)
    p.poner(campanita("A5", 0.45, 0.28), 0.38)
    return reverb(p.entera(), 0.9, 0.26)


def corazon_abierto():
    """Un aro exterior cede y la luz dorada estalla al exponer la semilla estelar."""
    p = Pista(1.3)
    grieta = _crujido_piedra(0.45, 220) * caida(_n(0.45), 0.15) * 0.75
    p.poner(grieta, 0.0)
    for k, nota in enumerate(("D5", "F#5", "A5", "D6")):
        p.poner(campanita(nota, 0.9 - k * 0.1, 0.30 - k * 0.03), 0.05 + k * 0.06)
    return reverb(p.entera(), 1.8, 0.36)


def corazon_rayo():
    """Barrido luminoso de plasma estelar emitido por los aros del Corazón del Meteorito."""
    p = Pista(1.0)
    d = 0.85
    n = _n(d)
    haz = (sierra(_desliz(760, 260, d), d, 7) * 0.55 + seno(_desliz(380, 760, d), d) * 0.45) * adsr(n, 0.04, 0.2, 0.6, 0.25) * 0.45
    soplo = barrido_bajo(ruido_rosa(d), 3600, 800) * caida(n, 0.25) * 0.5
    p.poner(haz + soplo, 0.0)
    return reverb(p.entera(), 1.1, 0.28)


def cetro_nexo():
    """El Cetro del Nexo queda completo con los 3 poderes de Asterhaul brillando en la estrella."""
    p = Pista(1.8)
    notas = ("D5", "E5", "F#5", "A5", "D6", "F#6")
    for k, nota in enumerate(notas):
        p.poner(campanita(nota, 1.2 - k * 0.1, 0.28 - k * 0.02), k * 0.09)
    fondo = seno(_desliz(293.66, 587.33, 1.4), 1.4) * adsr(_n(1.4), 0.15, 0.4, 0.5, 0.45) * 0.28
    p.poner(fondo, 0.05)
    return reverb(p.entera(), 2.2, 0.38)


# =============================================================================
# LA SECCIÓN PROHIBIDA (SIGILIA)
# =============================================================================

def pedestal_encender():
    """Cuenco de oro y mármol de la Sección Prohibida resonando al prenderse con un sigilo."""
    p = Pista(1.0)
    d = 0.75
    n = _n(d)
    llama = paso_banda(ruido_rosa(0.32), 600, 3200) * adsr(_n(0.32), 0.02, 0.08, 0.45, 0.14) * 0.5
    aura = (seno(_desliz(293.66, 587.33, d), d) * 0.45 + triangulo(587.33, d, 3) * 0.25) * adsr(n, 0.03, 0.18, 0.45, 0.28)
    p.poner(llama, 0.0)
    p.poner(aura, 0.01)
    for k, nota in enumerate(("D5", "F#5", "A5", "D6")):
        p.poner(campanita(nota, 0.75 - k * 0.08, 0.26 - k * 0.02), 0.02 + k * 0.045)
    return reverb(p.entera(), 1.5, 0.30)


def sello_abrir():
    """El Triple Sello: tres cerrojos de latón que saltan uno a uno y una gran verja que se abre."""
    p = Pista(1.9)
    # tres cerrojos pesados (Fuego, Hielo, Rayo)
    for k, f0 in enumerate((380.0, 460.0, 560.0)):
        t0 = k * 0.18
        golpe = paso_banda(ruido(0.08), 1100, 5200) * caida(_n(0.08), 0.02) * 0.85
        metal = triangulo(f0, 0.14, 4) * caida(_n(0.14), 0.04) * 0.55
        p.poner(golpe, t0)
        p.poner(metal, t0 + 0.01)
        p.poner(campanita(("B5", "D6", "F#6")[k], 0.35, 0.24), t0 + 0.015)
    # y la gran verja de hierro y piedra abriéndose detrás
    d_verja = 1.05
    n_v = _n(d_verja)
    arrastre = (paso_banda(ruido_rosa(d_verja), 180, 950) * 0.65
                + sierra(_desliz(115, 72, d_verja), d_verja, 6) * 0.28) * adsr(n_v, 0.06, 0.25, 0.55, 0.30)
    p.poner(taiko(0.65, 0.72), 0.52)
    p.poner(arrastre, 0.54)
    p.poner(campanita("B4", 1.1, 0.22), 0.58)
    p.poner(campanita("F#5", 1.0, 0.18), 0.68)
    return reverb(p.entera(), 1.9, 0.34)


def sombra_repta():
    """Una Sombra de Renglón se desliza y arremete como tinta húmeda sobre el mármol."""
    d = 0.38
    n = _n(d)
    roce = paso_banda(ruido_rosa(d), 420, 2600) * adsr(n, 0.02, 0.10, 0.45, 0.16) * 0.68
    desliz = (sierra(_desliz(240, 110, d, 1.3), d, 6) * 0.35 + seno(_desliz(320, 140, d), d) * 0.25) * caida(n, 0.12)
    return reverb(roce + desliz, 0.7, 0.20)


def sombra_fijada():
    """Un sigilo fija la Sombra de Renglón en el suelo como tinta seca clavada en el papel."""
    p = Pista(0.55)
    chispazo = paso_banda(ruido(0.14), 1600, 6800) * caida(_n(0.14), 0.03) * 0.75
    sello = triangulo(_desliz(780, 340, 0.18), 0.18, 3) * caida(_n(0.18), 0.06) * 0.45
    p.poner(chispazo, 0.0)
    p.poner(sello, 0.0)
    p.poner(campanita("D6", 0.42, 0.28), 0.01)
    p.poner(campanita("A6", 0.36, 0.20), 0.05)
    return reverb(p.entera(), 1.0, 0.24)


def grimorio_hojas():
    """El Grimorio de Tinta pasa sus enormes páginas de pergamino a toda prisa."""
    p = Pista(0.72)
    p.poner(tambor("B1", 0.25, 0.5, golpe=0.3), 0.0)
    for k in range(5):
        t0 = k * 0.085
        d = 0.11
        n = _n(d)
        f_lo = 1300 + k * 240
        f_hi = 4600 + k * 350
        hoja = paso_banda(ruido(d), f_lo, f_hi) * adsr(n, 0.015, 0.03, 0.35, 0.04) * (0.65 - k * 0.05)
        golpecito = seno(_desliz(260 - k * 15, 130, 0.06), 0.06) * caida(_n(0.06), 0.02) * 0.22
        p.poner(hoja, t0)
        p.poner(golpecito, t0)
    return reverb(p.entera(), 1.1, 0.26)


def grimorio_rasga():
    """Una página enorme del Grimorio se rasga de arriba abajo al activarse el pedestal contrario."""
    p = Pista(1.1)
    d = 0.52
    n = _n(d)
    # desgarro nervioso de papel grueso + acorde que cede
    mod = 0.65 + 0.35 * np.sin(2 * np.pi * 28.0 * t(d))
    rasgado = paso_alto(ruido(d), 1400) * mod * adsr(n, 0.01, 0.14, 0.55, 0.16) * 0.85
    tono = sierra(_desliz(420, 140, 0.42), 0.42, 7) * caida(_n(0.42), 0.14) * 0.45
    p.poner(rasgado, 0.0)
    p.poner(tono, 0.02)
    p.poner(taiko(0.75, 0.8), 0.12)
    p.poner(campanita("B5", 0.65, 0.26), 0.14)
    return reverb(p.entera(), 1.5, 0.30)


def grimorio_mano():
    """Manotazo pesado de una mano de tinta gigante contra el suelo de mármol."""
    p = Pista(0.75)
    d = 0.32
    n = _n(d)
    chof = paso_bajo(ruido_rosa(d), 950) * caida(n, 0.08) * 0.85
    zumb = seno(_desliz(170, 52, 0.28), 0.28) * caida(_n(0.28), 0.09) * 0.72
    palmada = paso_banda(ruido(0.12), 800, 3600) * caida(_n(0.12), 0.025) * 0.8
    p.poner(taiko(0.45, 0.85), 0.0)
    p.poner(chof, 0.0)
    p.poner(palmada, 0.0)
    p.poner(zumb, 0.01)
    return reverb(p.entera(), 1.2, 0.28)


def grimorio_vencido():
    """El Grimorio queda vencido, deja de esconder los nombres y se abre limpio con un destello dorado."""
    p = Pista(2.4)
    # cuero y hojas asentándose en silencio
    d_hoja = 0.45
    p.poner(taiko(0.9, 0.7), 0.0)
    p.poner(paso_banda(ruido_rosa(d_hoja), 700, 3400) * caida(_n(d_hoja), 0.18) * 0.5, 0.06)
    # acorde luminoso de si mayor (liberación)
    notas = ("B4", "D#5", "F#5", "B5", "D#6", "F#6")
    for k, nota in enumerate(notas):
        p.poner(campanita(nota, 1.7 - k * 0.12, 0.28 - k * 0.02), 0.18 + k * 0.11)
    halo = coro(["B3", "F#4", "D#5"], 1.8, "a", 0.5) * 0.28
    p.poner(halo, 0.25)
    return reverb(p.entera(), 2.4, 0.38)


def kaa_avisa():
    """El Cangrejo de Geoda Kaa-Jiwe chasca las pinzas minerales antes de embestir."""
    p = Pista(0.55)
    for k in range(2):
        t0 = k * 0.11
        p.poner(paso_banda(ruido(0.05), 2400, 7200) * caida(_n(0.05), 0.009) * 0.72, t0)
        p.poner(seno(_desliz(1650, 1080, 0.07), 0.07) * caida(_n(0.07), 0.018) * 0.36, t0)
        p.poner(campanita("F#6" if k == 0 else "A6", 0.16, 0.14), t0)
    p.poner(_crujido_piedra(0.18, 420, grave=False) * caida(_n(0.18), 0.06) * 0.48, 0.22)
    return reverb(p.entera(), 0.55, 0.18)


def kaa_embiste():
    """Kaa-Jiwe arranca su embestida pesada arrastrando geoda y gravilla."""
    p = Pista(0.75)
    d = 0.55
    n = _n(d)
    roca = _crujido_piedra(d, 260, grave=True) * caida(n, 0.22) * 0.75
    impulso = paso_bajo(sierra(_desliz(145, 72, 0.35), 0.35, 14), 680) * adsr(_n(0.35), 0.02, 0.08, 0.55, 0.12) * 0.52
    p.poner(taiko(0.38, 0.78), 0.0)
    p.poner(roca, 0.0)
    p.poner(impulso, 0.02)
    for k in range(4):
        p.poner(paso_banda(ruido(0.04), 1900, 5800) * caida(_n(0.04), 0.01) * 0.38, 0.08 + k * 0.075)
    return reverb(p.entera(), 0.75, 0.22)


def kaa_vuelca():
    """La Carga Sísmica vuelca a Kaa-Jiwe sobre su caparazón de cristal."""
    p = Pista(0.95)
    p.poner(taiko(0.45, 0.85), 0.0)
    p.poner(_crujido_piedra(0.28, 340, grave=True) * caida(_n(0.28), 0.08) * 0.75, 0.02)
    p.poner(campanita("D5", 0.32, 0.24), 0.04)
    p.poner(campanita("A5", 0.26, 0.16), 0.06)
    for k in range(6):
        p.poner(paso_banda(ruido(0.035), 2600, 7800) * caida(_n(0.035), 0.009) * 0.32, 0.26 + k * 0.08)
    return reverb(p.entera(), 0.65, 0.20)


def puerta_crater():
    """Los 3 pilares-diapasón abren la pesada Puerta del Cráter hacia Mji-Jiwe."""
    p = Pista(1.65)
    d = 1.25
    n = _n(d)
    losa = _crujido_piedra(d, 210, grave=True) * adsr(n, 0.08, 0.25, 0.65, 0.35) * 0.82
    grave = paso_bajo(sierra(_desliz(98, 62, d), d, 12), 420) * adsr(n, 0.10, 0.20, 0.6, 0.35) * 0.48
    p.poner(taiko(0.65, 0.85), 0.0)
    p.poner(losa, 0.04)
    p.poner(grave, 0.04)
    for k, nota in enumerate(("D5", "A5", "F#6")):
        p.poner(campanita(nota, 0.85, 0.26 - k * 0.03), 0.14 + k * 0.16)
    p.poner(taiko(0.50, 0.72), 1.05)
    return reverb(p.entera(), 1.6, 0.32)


def horno_encender():
    """Un horno-diapasón de Mji-Jiwe prende su fuego de ámbar tras el golpe sísmico."""
    p = Pista(1.35)
    p.poner(taiko(0.35, 0.72), 0.0)
    p.poner(campanita("D5", 1.05, 0.34), 0.0)
    p.poner(campanita("A5", 0.95, 0.24), 0.04)
    d = 0.95
    n = _n(d)
    llama = paso_banda(ruido_rosa(d), 220, 1500) * adsr(n, 0.08, 0.22, 0.52, 0.38) * 0.58
    brillo_aire = paso_banda(ruido(0.45), 2600, 6800) * adsr(_n(0.45), 0.04, 0.15, 0.3, 0.2) * 0.18
    p.poner(llama, 0.06)
    p.poner(brillo_aire, 0.12)
    p.poner(seno(293.66, 0.9) * adsr(_n(0.9), 0.05, 0.2, 0.4, 0.45) * 0.20, 0.08)
    return reverb(p.entera(), 1.3, 0.28)


def yunque_canta():
    """Un artesano de Mji-Jiwe recupera el pulso y su Yunque de Memoria canta con brillo metálico."""
    p = Pista(1.5)
    martillo = paso_banda(ruido(0.08), 1900, 7400) * caida(_n(0.08), 0.018) * 0.58
    p.poner(taiko(0.24, 0.65), 0.0)
    p.poner(martillo, 0.0)
    for k, (nota, t0, vol) in enumerate((("D5", 0.01, 0.42), ("A5", 0.03, 0.36), ("F#6", 0.06, 0.28), ("A6", 0.12, 0.20))):
        p.poner(campanita(nota, 1.25 - k * 0.1, vol), t0)
    p.poner(seno(587.33, 1.0) * adsr(_n(1.0), 0.02, 0.18, 0.42, 0.5) * 0.16, 0.04)
    return reverb(p.entera(), 1.6, 0.30)


def mercado_abre():
    """Chuma descorre la lona y abre el Mercado de la Escoria en Mji-Jiwe."""
    p = Pista(1.45)
    lona = paso_banda(ruido_rosa(0.32), 650, 2600) * adsr(_n(0.32), 0.04, 0.10, 0.45, 0.14) * 0.44
    p.poner(lona, 0.0)
    for k, nota in enumerate(("D5", "F#5", "A5", "D6")):
        p.poner(kalimba(nota, 0.65) * 0.55, 0.10 + k * 0.07)
        p.poner(campanita(nota, 0.55, 0.22), 0.16 + k * 0.08)
    p.poner(campanita("A6", 0.85, 0.22), 0.44)
    return reverb(p.entera(), 1.35, 0.26)


# =============================================================================
# ASTERHAUL · GALERÍAS, FUNDICIÓN Y AGUJA CAÍDA
# =============================================================================

def mchimbaji_rueda():
    """El Mchimbaji rueda sobre su barrena de piedra por los túneles."""
    p = Pista(0.55)
    d = 0.45
    n = _n(d)
    rodar = paso_banda(ruido_rosa(d), 140, 950) * adsr(n, 0.03, 0.08, 0.7, 0.14) * 0.65
    barrena = sierra(_desliz(78, 96, d), d, 6) * adsr(n, 0.04, 0.1, 0.6, 0.12) * 0.35
    p.poner(paso_bajo(rodar + barrena, 1100), 0.0)
    for k in range(3):
        p.poner(tambor(0.08) * 0.38, 0.05 + k * 0.13)
    return reverb(p.entera(), 0.6, 0.18)


def mchimbaji_estampa():
    """El Mchimbaji estampa su taladro contra la galería al chocar."""
    p = Pista(0.65)
    d = 0.42
    n = _n(d)
    p.poner(taiko(0.38, 0.85), 0.0)
    p.poner(_crujido_piedra(d, 260, grave=True) * caida(n, 0.16) * 0.75, 0.01)
    p.poner(campanita("D5", 0.35, 0.25), 0.03)
    return reverb(p.entera(), 0.75, 0.22)


def kifaru_avisa():
    """El Kifaru de Basalto escarba la vía y brama antes de embestir."""
    p = Pista(0.85)
    d = 0.68
    n = _n(d)
    for k in range(2):
        scrape = paso_banda(ruido(0.14), 500, 2400) * caida(_n(0.14), 0.05) * 0.55
        p.poner(scrape, k * 0.16)
    bramido = paso_bajo(sierra(_desliz(95, 165, 0.45), 0.45, 12), 820) * adsr(_n(0.45), 0.05, 0.12, 0.65, 0.14) * 0.65
    p.poner(bramido, 0.18)
    return reverb(p.entera(), 0.85, 0.22)


def kifaru_choca():
    """El Kifaru se estrella contra una vagoneta o un pilar de hierro."""
    p = Pista(1.1)
    d = 0.7
    n = _n(d)
    p.poner(taiko(0.55, 0.95), 0.0)
    p.poner(_crujido_piedra(d, 300, grave=True) * caida(n, 0.22) * 0.85, 0.0)
    hierro = paso_banda(ruido(0.35), 900, 4800) * caida(_n(0.35), 0.08) * 0.75
    p.poner(hierro, 0.01)
    p.poner(campanita("A4", 0.75, 0.42), 0.01)
    p.poner(campanita("E5", 0.55, 0.28), 0.02)
    return reverb(p.entera(), 1.15, 0.26)


def kifaru_abre():
    """La coraza de basalto del Kifaru se resquebraja y abre su núcleo de ámbar."""
    p = Pista(0.95)
    d = 0.55
    n = _n(d)
    grieta = _crujido_piedra(d, 340, grave=False) * caida(n, 0.16) * 0.85
    p.poner(grieta, 0.0)
    for k, nota in enumerate(("D5", "A5", "D6")):
        p.poner(campanita(nota, 0.65 - k * 0.08, 0.34), 0.04 + k * 0.055)
    return reverb(p.entera(), 1.0, 0.25)


def kifaru_vencido():
    """El Kifaru de Basalto se derrumba en pedazos en las profundidades."""
    p = Pista(1.85)
    p.poner(taiko(0.65, 0.95), 0.0)
    p.poner(_crujido_piedra(1.1, 240, grave=True) * caida(_n(1.1), 0.42) * 0.9, 0.03)
    for k, nota in enumerate(("D6", "A5", "F#5", "D5")):
        p.poner(campanita(nota, 0.85, 0.28), 0.18 + k * 0.14)
    return reverb(p.entera(), 1.6, 0.30)


def barcaza_mueve():
    """La barcaza de hierro se despega del muelle sobre la escoria fundida."""
    p = Pista(0.9)
    d = 0.75
    n = _n(d)
    roce = paso_banda(ruido(d), 260, 1600) * adsr(n, 0.05, 0.15, 0.6, 0.25) * 0.62
    cadena = paso_alto(ruido(0.28), 2200) * caida(_n(0.28), 0.07) * 0.36
    p.poner(roce, 0.0)
    p.poner(cadena, 0.02)
    p.poner(seno(_desliz(72, 110, 0.45), 0.45) * adsr(_n(0.45), 0.04, 0.1, 0.5, 0.2) * 0.4, 0.05)
    return reverb(p.entera(), 0.85, 0.22)


def cabrestante_gira():
    """El cabrestante de hierro gira diente a diente tensando la cadena."""
    p = Pista(0.7)
    for k in range(4):
        tk = k * 0.11
        clic = paso_banda(ruido(0.06), 1400, 5600) * caida(_n(0.06), 0.018) * 0.72
        p.poner(clic, tk)
        p.poner(campanita("D5" if k < 3 else "A5", 0.16, 0.26), tk + 0.005)
    p.poner(tambor(0.18) * 0.55, 0.35)
    return reverb(p.entera(), 0.65, 0.18)


def compuerta_abre():
    """Una compuerta pesada de fundición sube rechinando sobre cadenas."""
    p = Pista(1.15)
    d = 0.9
    n = _n(d)
    roce = paso_banda(ruido_rosa(d), 180, 1300) * adsr(n, 0.06, 0.2, 0.65, 0.25) * 0.65
    p.poner(roce, 0.0)
    for k in range(3):
        p.poner(campanita("A4", 0.22, 0.25), 0.08 + k * 0.18)
    p.poner(taiko(0.32, 0.72), 0.72)
    return reverb(p.entera(), 1.0, 0.24)


def placa_pisa():
    """Un bloque-imán encaja con peso magnético sobre una placa de presión."""
    p = Pista(0.55)
    p.poner(taiko(0.24, 0.75), 0.0)
    golpe = paso_banda(ruido(0.12), 900, 3800) * caida(_n(0.12), 0.03) * 0.65
    p.poner(golpe, 0.0)
    p.poner(campanita("F#5", 0.38, 0.34), 0.02)
    p.poner(campanita("B5", 0.42, 0.26), 0.07)
    return reverb(p.entera(), 0.7, 0.2)


def kovu_escupe():
    """Un Kovu lanza goterones ardientes de escoria desde el crisol."""
    p = Pista(0.55)
    d = 0.38
    n = _n(d)
    pop = seno(_desliz(240, 90, 0.16), 0.16) * caida(_n(0.16), 0.05) * 0.6
    chispa = barrido_bajo(ruido(d), 4200, 950) * caida(n, 0.12) * 0.58
    p.poner(pop, 0.0)
    p.poner(chispa, 0.02)
    return reverb(p.entera(), 0.6, 0.18)


def nyundo_avisa():
    """Nyundo chasquea sus tenazas al rojo vivo antes de lanzar el agarre."""
    p = Pista(0.75)
    for k, fnota in enumerate(("D5", "F#5", "A5")):
        tk = k * 0.11
        chas = paso_banda(ruido(0.08), 1800, 6800) * caida(_n(0.08), 0.022) * 0.78
        p.poner(chas, tk)
        p.poner(campanita(fnota, 0.24, 0.3), tk)
    brasa = paso_bajo(sierra(_desliz(120, 210, 0.3), 0.3, 10), 950) * adsr(_n(0.3), 0.04, 0.08, 0.5, 0.1) * 0.45
    p.poner(brasa, 0.25)
    return reverb(p.entera(), 0.85, 0.22)


def nyundo_abolla():
    """El hierro candente de Nyundo se abolla bajo el golpe del cetro o del imán."""
    p = Pista(0.7)
    d = 0.35
    n = _n(d)
    p.poner(taiko(0.3, 0.75), 0.0)
    lata = paso_banda(ruido(d), 1000, 4400) * caida(n, 0.08) * 0.75
    p.poner(lata, 0.0)
    p.poner(seno(_desliz(460, 290, 0.28), 0.28) * caida(_n(0.28), 0.09) * 0.45, 0.01)
    p.poner(campanita("E5", 0.35, 0.3), 0.02)
    return reverb(p.entera(), 0.8, 0.22)


def nyundo_abre():
    """Las compuertas del horno pectoral de Nyundo saltan al quedar aturdido."""
    p = Pista(1.0)
    d = 0.65
    n = _n(d)
    cerrojo = paso_banda(ruido(0.18), 1600, 6000) * caida(_n(0.18), 0.04) * 0.8
    soplo = paso_banda(ruido_rosa(d), 500, 3000) * caida(n, 0.22) * 0.55
    p.poner(cerrojo, 0.0)
    p.poner(soplo, 0.04)
    for k, nota in enumerate(("D5", "G5", "A5", "D6")):
        p.poner(campanita(nota, 0.65, 0.30 - k * 0.03), 0.05 + k * 0.05)
    return reverb(p.entera(), 1.15, 0.26)


def nyundo_vencido():
    """Nyundo, el Herrero de Cuatro Tenazas, se apaga y se desploma en la Gran Fragua."""
    p = Pista(2.1)
    p.poner(taiko(0.7, 0.95), 0.0)
    vapor = paso_alto(ruido_rosa(1.2), 1800) * caida(_n(1.2), 0.42) * 0.62
    p.poner(vapor, 0.06)
    for k, nota in enumerate(("D5", "B4", "G4", "D4")):
        tk = 0.08 + k * 0.19
        p.poner(paso_banda(ruido(0.12), 1200, 5200) * caida(_n(0.12), 0.03) * 0.68, tk)
        p.poner(campanita(nota, 0.65, 0.36 - k * 0.04), tk)
    p.poner(taiko(0.6, 0.85), 0.72)
    return reverb(p.entera(), 1.75, 0.32)


def caida_vacio():
    """Maisha resbala por el borde y se precipita al vacío astral."""
    p = Pista(0.95)
    d = 0.78
    n = _n(d)
    silbido = seno(_desliz(760, 175, d, 0.8), d) * adsr(n, 0.03, 0.15, 0.5, 0.28) * 0.46
    viento = barrido_bajo(ruido_rosa(d), 2400, 320) * caida(n, 0.32) * 0.55
    p.poner(silbido + viento, 0.0)
    p.poner(campanita("A5", 0.3, 0.18), 0.02)
    p.poner(campanita("D5", 0.35, 0.15), 0.18)
    return reverb(p.entera(), 1.25, 0.28)


def monolito_calla():
    """Un monolito-diapasón deja de cantar y el cristal vuelve al silencio."""
    p = Pista(0.85)
    d = 0.65
    n = _n(d)
    zumbido = seno(_desliz(440, 220, d), d) * caida(n, 0.24) * 0.34
    p.poner(zumbido, 0.0)
    for k, nota in enumerate(("D6", "A5", "D5")):
        p.poner(campanita(nota, 0.45, 0.22 - k * 0.04), k * 0.08)
    return reverb(p.entera(), 1.15, 0.26)


def penasco_llega():
    """Un peñasco flotante atraca suavemente en su muelle astral."""
    p = Pista(0.65)
    d = 0.45
    n = _n(d)
    p.poner(taiko(0.28, 0.62), 0.0)
    grava = _crujido_piedra(d, 210, grave=True) * caida(n, 0.15) * 0.55
    p.poner(grava, 0.01)
    p.poner(campanita("A5", 0.5, 0.22), 0.04)
    return reverb(p.entera(), 0.9, 0.24)


def popo_cae():
    """Un Popo Astral cae aturdido por la resonancia entre sus alas de ámbar."""
    p = Pista(0.6)
    d = 0.35
    chirp = seno(_desliz(1850, 520, d), d) * adsr(_n(d), 0.01, 0.08, 0.4, 0.15) * 0.48
    aleteo = paso_banda(ruido_rosa(0.22), 700, 2800) * caida(_n(0.22), 0.08) * 0.38
    p.poner(chirp, 0.0)
    p.poner(aleteo, 0.05)
    p.poner(tambor(0.14) * 0.48, 0.24)
    return reverb(p.entera(), 0.75, 0.22)


def kipanga_avisa():
    """Kipanga Astral lanza un grito agudo en lo alto antes de caer en picado."""
    p = Pista(0.85)
    d = 0.55
    n = _n(d)
    grito = (seno(_desliz(1550, 2850, d, 0.65), d) * 0.68 + seno(_desliz(2850, 1380, d, 1.3), d) * 0.32) * adsr(n, 0.02, 0.12, 0.65, 0.2) * 0.58
    viento = paso_banda(ruido_rosa(d), 1100, 4200) * adsr(n, 0.08, 0.1, 0.5, 0.2) * 0.38
    p.poner(grito + viento, 0.0)
    return reverb(p.entera(), 1.25, 0.28)


def kipanga_cae():
    """Kipanga se desploma desde el viento astral sobre la piedra de estrella."""
    p = Pista(1.0)
    d = 0.6
    n = _n(d)
    p.poner(taiko(0.45, 0.9), 0.0)
    plumas = paso_banda(ruido_rosa(0.35), 500, 3200) * caida(_n(0.35), 0.12) * 0.62
    roca = _crujido_piedra(d, 280, grave=True) * caida(n, 0.18) * 0.65
    p.poner(plumas, 0.0)
    p.poner(roca, 0.02)
    p.poner(campanita("D5", 0.55, 0.28), 0.03)
    return reverb(p.entera(), 1.1, 0.26)


def kipanga_remonta():
    """Kipanga bate sus alas estelares y vuelve a remontar el vuelo."""
    p = Pista(0.95)
    for k in range(3):
        tk = k * 0.16
        ala = paso_banda(ruido_rosa(0.24), 320, 1900) * adsr(_n(0.24), 0.03, 0.06, 0.5, 0.1) * (0.55 + k * 0.08)
        p.poner(ala, tk)
    vuelo = seno(_desliz(320, 980, 0.55), 0.55) * adsr(_n(0.55), 0.08, 0.12, 0.5, 0.2) * 0.3
    p.poner(vuelo, 0.15)
    return reverb(p.entera(), 1.1, 0.26)


def pluma_rompe():
    """Una pluma-cuchilla de obsidiana estelar estalla en esquirlas."""
    p = Pista(0.55)
    d = 0.28
    n = _n(d)
    filo = paso_alto(ruido(d), 2600) * caida(n, 0.06) * 0.72
    p.poner(filo, 0.0)
    for k, nota in enumerate(("A6", "F#6", "D6")):
        p.poner(campanita(nota, 0.28, 0.26 - k * 0.04), k * 0.035)
    return reverb(p.entera(), 0.75, 0.22)


def kipanga_vencido():
    """Kipanga Astral cae definitivamente en lluvia de estrellas sobre el Nido."""
    p = Pista(2.15)
    p.poner(taiko(0.6, 0.9), 0.0)
    grito = seno(_desliz(2400, 480, 0.9), 0.9) * caida(_n(0.9), 0.35) * 0.48
    brillo = paso_alto(ruido_rosa(1.2), 2400) * caida(_n(1.2), 0.45) * 0.45
    p.poner(grito, 0.02)
    p.poner(brillo, 0.02)
    for k, nota in enumerate(("D6", "B5", "A5", "F#5", "D5")):
        p.poner(campanita(nota, 0.95, 0.30), 0.12 + k * 0.14)
    return reverb(p.entera(), 1.85, 0.34)


def cadena_rota():
    """¡Una de las tres grandes cadenas de hierro del Cráter se parte en dos!"""
    p = Pista(2.1)
    tension = paso_banda(ruido(0.22), 1800, 6200) * adsr(_n(0.22), 0.08, 0.05, 0.6, 0.04) * 0.52
    p.poner(tension, 0.0)
    p.poner(taiko(0.75, 0.95), 0.14)
    estallido = paso_banda(ruido(0.45), 900, 5800) * caida(_n(0.45), 0.12) * 0.88
    p.poner(estallido, 0.14)
    for k in range(4):
        p.poner(campanita(("A4", "D5", "F#5", "A5")[k], 1.15, 0.36), 0.16 + k * 0.09)
    return reverb(p.entera(), 1.9, 0.34)


def pozo_abre():
    """La gran Losa del Núcleo de Mji-Jiwe se desliza y abre el pozo hacia la estrella."""
    p = Pista(2.6)
    p.poner(taiko(1.1, 0.92), 0.0)
    roce = paso_bajo(ruido_rosa(1.65), 420) * adsr(_n(1.65), 0.14, 0.25, 0.72, 0.55) * 0.68
    p.poner(roce, 0.06)
    grave = seno(_desliz(78, 52, 1.8), 1.8) * adsr(_n(1.8), 0.18, 0.35, 0.65, 0.55) * 0.38
    p.poner(grave, 0.08)
    for k, nota in enumerate(("D4", "A4", "D5", "F#5")):
        p.poner(campanita(nota, 1.25, 0.24), 0.95 + k * 0.16)
    return reverb(p.entera(), 2.2, 0.38)


def puerta_triple():
    """Las tres hojas de basalto de la Puerta Triple se recogen hacia el Santuario."""
    p = Pista(2.4)
    for k in range(3):
        t0 = k * 0.34
        p.poner(taiko(0.55, 0.78), t0)
        hoja = paso_banda(ruido_rosa(0.48), 180, 950) * adsr(_n(0.48), 0.05, 0.12, 0.6, 0.16) * 0.56
        p.poner(hoja, t0 + 0.04)
        p.poner(campanita(("D5", "F#5", "A5")[k], 1.15, 0.26), t0 + 0.08)
    p.poner(campanita("D6", 1.5, 0.32), 1.12)
    return reverb(p.entera(), 2.0, 0.36)


def sello_enciende():
    """Uno de los tres ojos de la Puerta Triple se enciende con luz de ámbar/estrella."""
    p = Pista(1.5)
    p.poner(tambor("D2", 0.32, 0.44, golpe=0.45), 0.0)
    for k, nota in enumerate(("D5", "A5", "D6")):
        p.poner(campanita(nota, 1.15, 0.32 - k * 0.05), k * 0.09)
    brillo = seno(_desliz(440, 880, 0.45), 0.45) * adsr(_n(0.45), 0.06, 0.12, 0.45, 0.18) * 0.18
    p.poner(brillo, 0.05)
    return reverb(p.entera(), 1.65, 0.34)


def reloj_sol():
    """El Reloj de Sol gira un tercio: arenisca que rueda y un tañido cálido de bronce."""
    p = Pista(1.35)
    roce = paso_banda(ruido_rosa(0.42), 240, 1200) * adsr(_n(0.42), 0.03, 0.10, 0.55, 0.18) * 0.58
    p.poner(roce, 0.0)
    p.poner(tambor("F2", 0.28, 0.36, golpe=0.4), 0.02)
    p.poner(campanita("C5", 0.95, 0.28), 0.10)
    p.poner(campanita("G5", 1.05, 0.24), 0.22)
    return reverb(p.entera(), 1.75, 0.32)


def sombra_tiende():
    """Las sombras largas de los obeliscos se tienden en silencio sobre el abismo del atardecer."""
    p = Pista(1.25)
    soplo = paso_banda(ruido_rosa(0.95), 140, 720) * adsr(_n(0.95), 0.14, 0.22, 0.50, 0.38) * 0.52
    p.poner(soplo, 0.0)
    velo = seno(_desliz(240, 155, 0.9), 0.9) * adsr(_n(0.9), 0.12, 0.20, 0.55, 0.35) * 0.22
    p.poner(velo, 0.05)
    p.poner(campanita("A4", 0.95, 0.14), 0.18)
    return reverb(p.entera(), 2.1, 0.38)


def espejo_gira():
    """Un espejo de bronce gira un cuarto sobre su eje tallado."""
    p = Pista(0.55)
    clic = paso_banda(ruido(0.08), 900, 3200) * adsr(_n(0.08), 0.004, 0.02, 0.25, 0.04) * 0.48
    p.poner(clic, 0.0)
    p.poner(campanita("E5", 0.42, 0.22), 0.02)
    p.poner(campanita("B5", 0.36, 0.12), 0.08)
    return reverb(p.entera(), 0.9, 0.22)


def espejo_enciende():
    """El espejo atrapa el rayo del sol detenido y destella en bronce dorado."""
    p = Pista(1.4)
    brillo = seno(_desliz(520, 1046, 0.52), 0.52) * adsr(_n(0.52), 0.05, 0.14, 0.45, 0.22) * 0.20
    p.poner(brillo, 0.0)
    for k, nota in enumerate(("F5", "A5", "C6", "E6")):
        p.poner(campanita(nota, 1.05, 0.26 - k * 0.03), k * 0.07)
    return reverb(p.entera(), 1.8, 0.36)


def arco_ocaso():
    """El velo púrpura del Arco del Atardecer se disuelve y abre la bajada a Jioni."""
    p = Pista(2.5)
    p.poner(taiko(0.95, 0.72), 0.0)
    velo = paso_banda(ruido_rosa(1.4), 220, 1500) * adsr(_n(1.4), 0.16, 0.30, 0.60, 0.50) * 0.42
    p.poner(velo, 0.08)
    for k, nota in enumerate(("F4", "A4", "C5", "E5", "G5", "C6")):
        p.poner(campanita(nota, 1.45, 0.24 - k * 0.015), 0.18 + k * 0.14)
    return reverb(p.entera(), 2.4, 0.42)


def kivuli_pica():
    """El alacrán de sombra Kivuli menor suelta un aguijonazo seco en penumbra."""
    p = Pista(0.55)
    chasq = paso_banda(ruido(0.11), 1200, 4600) * adsr(_n(0.11), 0.003, 0.03, 0.2, 0.05) * 0.62
    p.poner(chasq, 0.0)
    siseo = seno(_desliz(640, 190, 0.28), 0.28) * adsr(_n(0.28), 0.01, 0.06, 0.35, 0.12) * 0.42
    p.poner(siseo, 0.02)
    return reverb(p.entera(), 0.75, 0.20)


def kivuli_deslumbra():
    """La luz directa del sol deslumbra al Kivuli: chisporroteo solar y quejido breve."""
    p = Pista(0.75)
    luz = seno(_desliz(780, 1320, 0.26), 0.26) * adsr(_n(0.26), 0.02, 0.06, 0.40, 0.12) * 0.26
    p.poner(luz, 0.0)
    chispa = paso_banda(ruido(0.32), 2000, 6200) * adsr(_n(0.32), 0.01, 0.08, 0.35, 0.15) * 0.35
    p.poner(chispa, 0.02)
    p.poner(campanita("A5", 0.55, 0.20), 0.06)
    return reverb(p.entera(), 1.1, 0.28)


def kivuli_muere():
    """El Kivuli se deshace al sol en astillas de sombra cristalina."""
    p = Pista(1.1)
    polvo = paso_banda(ruido_rosa(0.68), 450, 3200) * adsr(_n(0.68), 0.01, 0.14, 0.35, 0.35) * 0.54
    p.poner(polvo, 0.0)
    caida = seno(_desliz(540, 120, 0.55), 0.55) * adsr(_n(0.55), 0.01, 0.12, 0.30, 0.28) * 0.32
    p.poner(caida, 0.0)
    for k, nota in enumerate(("E5", "C5", "A4")):
        p.poner(campanita(nota, 0.52, 0.18 - k * 0.03), 0.04 + k * 0.07)
    return reverb(p.entera(), 1.35, 0.32)


def farol_colgar():
    """Un Farol de la Hora se cuelga del gancho de hierro y prende su luz tibia en la plaza."""
    p = Pista(1.35)
    gancho = paso_banda(ruido(0.06), 1400, 4200) * adsr(_n(0.06), 0.002, 0.02, 0.2, 0.03) * 0.42
    p.poner(gancho, 0.0)
    p.poner(campanita("G5", 0.55, 0.20), 0.01)
    llama = paso_banda(ruido_rosa(0.52), 260, 1100) * adsr(_n(0.52), 0.08, 0.14, 0.45, 0.22) * 0.34
    p.poner(llama, 0.08)
    for k, nota in enumerate(("C5", "E5", "G5", "B5")):
        p.poner(campanita(nota, 1.05, 0.22 - k * 0.025), 0.10 + k * 0.07)
    return reverb(p.entera(), 1.85, 0.36)


def vecino_descansa():
    """Suspiro largo de alivio y suave arrullo cuando un vecino desvelado por fin descansa."""
    p = Pista(1.7)
    suspiro = paso_banda(ruido_rosa(1.15), 220, 920) * adsr(_n(1.15), 0.22, 0.28, 0.45, 0.45) * 0.46
    p.poner(suspiro, 0.0)
    voz = seno(_desliz(320, 210, 0.95), 0.95) * adsr(_n(0.95), 0.18, 0.22, 0.40, 0.38) * 0.20
    p.poner(voz, 0.06)
    p.poner(campanita("A4", 1.15, 0.16), 0.32)
    p.poner(campanita("E5", 1.25, 0.14), 0.52)
    return reverb(p.entera(), 2.0, 0.38)


def arena_hunde():
    """Hundirse despacio en la arena movediza de las Dunas de Penumbra."""
    p = Pista(0.95)
    succion = paso_banda(ruido_rosa(0.75), 140, 680) * adsr(_n(0.75), 0.08, 0.18, 0.55, 0.32) * 0.62
    p.poner(succion, 0.0)
    granos = paso_banda(ruido(0.68), 1800, 5200) * adsr(_n(0.68), 0.06, 0.15, 0.40, 0.28) * 0.28
    p.poner(granos, 0.04)
    caida = seno(_desliz(170, 72, 0.72), 0.72) * adsr(_n(0.72), 0.05, 0.15, 0.45, 0.28) * 0.30
    p.poner(caida, 0.0)
    return reverb(p.entera(), 1.1, 0.22)


def kivuli_arena():
    """El gran alacrán Kivuli se entierra y avanza rápido bajo la arena del Cráter."""
    p = Pista(1.15)
    temblor = paso_bajo(ruido_rosa(0.92), 380) * adsr(_n(0.92), 0.10, 0.18, 0.62, 0.35) * 0.68
    p.poner(temblor, 0.0)
    arena = paso_banda(ruido(0.85), 1600, 4800) * adsr(_n(0.85), 0.08, 0.16, 0.45, 0.30) * 0.32
    p.poner(arena, 0.04)
    p.poner(tambor("D1", 0.45, 0.42, golpe=0.35), 0.02)
    return reverb(p.entera(), 1.35, 0.26)


def kivuli_emerge():
    """Kivuli rompe la superficie del Cráter lanzando arena y chasqueando sus pinzas."""
    p = Pista(1.05)
    p.poner(taiko(0.60, 0.85), 0.0)
    chorro = paso_banda(ruido_rosa(0.55), 350, 2600) * adsr(_n(0.55), 0.02, 0.12, 0.45, 0.26) * 0.65
    p.poner(chorro, 0.02)
    pinza = paso_banda(ruido(0.09), 1500, 4800) * adsr(_n(0.09), 0.003, 0.02, 0.25, 0.04) * 0.58
    p.poner(pinza, 0.12)
    p.poner(pinza, 0.24)
    return reverb(p.entera(), 1.4, 0.28)


def kivuli_vuelca():
    """El sol deslumbra a Kivuli: chispazo solar, vuelco pesado de obsidiana y reloj de cristal expuesto."""
    p = Pista(1.45)
    p.poner(taiko(0.75, 0.88), 0.12)
    luz = seno(_desliz(720, 1480, 0.36), 0.36) * adsr(_n(0.36), 0.02, 0.08, 0.40, 0.16) * 0.28
    p.poner(luz, 0.0)
    cruje = paso_banda(ruido_rosa(0.42), 280, 1800) * adsr(_n(0.42), 0.02, 0.10, 0.45, 0.18) * 0.52
    p.poner(cruje, 0.10)
    for k, nota in enumerate(("F5", "A5", "D6")):
        p.poner(campanita(nota, 0.95, 0.24 - k * 0.03), 0.16 + k * 0.07)
    return reverb(p.entera(), 1.75, 0.34)


def espejo_desentierra():
    """Una Carga Sísmica libera un espejo de bronce enterrado en la arena."""
    p = Pista(1.1)
    p.poner(tambor("E2", 0.34, 0.55, golpe=0.50), 0.0)
    arena = paso_banda(ruido_rosa(0.46), 360, 2800) * adsr(_n(0.46), 0.02, 0.10, 0.40, 0.20) * 0.58
    p.poner(arena, 0.02)
    p.poner(campanita("E5", 0.85, 0.28), 0.10)
    p.poner(campanita("B5", 0.95, 0.24), 0.20)
    return reverb(p.entera(), 1.5, 0.32)


def puente_funde():
    """El rayo de los dos espejos funde la arena movediza en un puente de cristal dorado."""
    p = Pista(2.3)
    calor = paso_banda(ruido_rosa(1.25), 320, 2400) * adsr(_n(1.25), 0.14, 0.26, 0.55, 0.45) * 0.44
    p.poner(calor, 0.0)
    rayo = seno(_desliz(420, 1180, 0.95), 0.95) * adsr(_n(0.95), 0.10, 0.20, 0.50, 0.35) * 0.22
    p.poner(rayo, 0.05)
    for k, nota in enumerate(("D5", "F#5", "A5", "C#6", "D6")):
        p.poner(campanita(nota, 1.35, 0.26 - k * 0.02), 0.35 + k * 0.14)
    return reverb(p.entera(), 2.2, 0.40)


def prisma_gira():
    """El prisma de cristal gira un cuarto y reparte el haz violeta."""
    p = Pista(0.75)
    clic = paso_banda(ruido(0.06), 1600, 5200) * adsr(_n(0.06), 0.002, 0.015, 0.2, 0.03) * 0.38
    p.poner(clic, 0.0)
    p.poner(campanita("A5", 0.55, 0.26), 0.01)
    p.poner(campanita("E6", 0.62, 0.20), 0.07)
    return reverb(p.entera(), 1.35, 0.34)


def polilla_posa():
    """Una Polilla de Papel aterriza suavemente sobre un espejo y tapa la luz."""
    p = Pista(0.55)
    papel = paso_banda(ruido_rosa(0.24), 900, 3600) * adsr(_n(0.24), 0.02, 0.06, 0.35, 0.12) * 0.46
    p.poner(papel, 0.0)
    apaga = seno(_desliz(520, 280, 0.22), 0.22) * adsr(_n(0.22), 0.02, 0.05, 0.35, 0.10) * 0.18
    p.poner(apaga, 0.04)
    return reverb(p.entera(), 0.85, 0.22)


def polilla_rompe():
    """La Polilla de Papel se rasga y se deshace en virutas de luz."""
    p = Pista(0.72)
    rasga = paso_banda(ruido(0.18), 1400, 5400) * adsr(_n(0.18), 0.005, 0.04, 0.3, 0.09) * 0.56
    p.poner(rasga, 0.0)
    p.poner(campanita("C#6", 0.48, 0.22), 0.05)
    p.poner(campanita("A5", 0.50, 0.16), 0.11)
    return reverb(p.entera(), 1.15, 0.28)


def celosia_deshace():
    """La luz violeta disuelve la celosía ilusoria del Pabellón del Té."""
    p = Pista(1.8)
    velo = paso_banda(ruido_rosa(1.05), 360, 2600) * adsr(_n(1.05), 0.12, 0.24, 0.48, 0.42) * 0.40
    p.poner(velo, 0.0)
    for k, nota in enumerate(("F#5", "A5", "C#6", "E6", "F#6")):
        p.poner(campanita(nota, 1.15, 0.24 - k * 0.02), 0.08 + k * 0.11)
    return reverb(p.entera(), 2.1, 0.40)


def verja_abre():
    """La luz dorada enciende el disco solar y la verja de bronce del Invernadero baja."""
    p = Pista(1.9)
    p.poner(taiko(0.65, 0.68), 0.0)
    reja = paso_banda(ruido_rosa(0.85), 220, 1400) * adsr(_n(0.85), 0.08, 0.18, 0.55, 0.30) * 0.48
    p.poner(reja, 0.06)
    for k, nota in enumerate(("A4", "C#5", "E5", "A5")):
        p.poner(campanita(nota, 1.20, 0.26 - k * 0.02), 0.18 + k * 0.12)
    return reverb(p.entera(), 1.9, 0.36)


def reflejo_delata():
    """El haz violeta desenmascara la pasarela falsa sobre el Estanque de los Reflejos."""
    p = Pista(1.45)
    onda = seno(_desliz(680, 420, 0.65), 0.65) * adsr(_n(0.65), 0.04, 0.14, 0.45, 0.25) * 0.24
    p.poner(onda, 0.0)
    for k, nota in enumerate(("E5", "G#5", "B5", "E6")):
        p.poner(campanita(nota, 1.05, 0.24 - k * 0.02), k * 0.08)
    return reverb(p.entera(), 1.85, 0.38)


def mondo_divide():
    """Mondo se multiplica en espejismos brillantes delante de los espejos del Invernadero."""
    p = Pista(1.15)
    for k, nota in enumerate(("F#5", "A5", "C#6", "F#6")):
        p.poner(campanita(nota, 0.72, 0.24 - k * 0.02), k * 0.06)
    aire = paso_banda(ruido_rosa(0.45), 600, 3400) * adsr(_n(0.45), 0.03, 0.10, 0.40, 0.18) * 0.38
    p.poner(aire, 0.0)
    return reverb(p.entera(), 1.5, 0.34)


def mondo_salta():
    """Salto felino elástico de Mondo o uno de sus reflejos."""
    p = Pista(0.50)
    impulso = paso_banda(ruido_rosa(0.24), 380, 2200) * adsr(_n(0.24), 0.015, 0.06, 0.35, 0.10) * 0.50
    p.poner(impulso, 0.0)
    tono = seno(_desliz(260, 620, 0.22), 0.22) * adsr(_n(0.22), 0.01, 0.05, 0.30, 0.10) * 0.24
    p.poner(tono, 0.0)
    p.poner(campanita("C#6", 0.32, 0.14), 0.04)
    return reverb(p.entera(), 0.85, 0.22)


def mondo_zarpa():
    """Zarpazo metálico y rápido de Mondo al aterrizar."""
    p = Pista(0.55)
    corte = paso_banda(ruido(0.14), 1600, 5800) * adsr(_n(0.14), 0.004, 0.03, 0.25, 0.06) * 0.64
    p.poner(corte, 0.0)
    metal = seno(_desliz(880, 240, 0.22), 0.22) * adsr(_n(0.22), 0.005, 0.05, 0.30, 0.09) * 0.34
    p.poner(metal, 0.01)
    return reverb(p.entera(), 0.80, 0.20)


def mondo_esfuma():
    """Un reflejo falso de Mondo se desvanece en cristal al tocar el rayo solar."""
    p = Pista(0.85)
    polvo = paso_banda(ruido(0.32), 2000, 6400) * adsr(_n(0.32), 0.01, 0.08, 0.32, 0.16) * 0.42
    p.poner(polvo, 0.0)
    for k, nota in enumerate(("E6", "C#6", "A5")):
        p.poner(campanita(nota, 0.58, 0.22 - k * 0.03), k * 0.05)
    return reverb(p.entera(), 1.4, 0.34)


def mondo_aturdido():
    """El Mondo verdadero queda descubierto por el rayo del espejo y cae aturdido."""
    p = Pista(1.35)
    p.poner(taiko(0.60, 0.82), 0.06)
    destello = seno(_desliz(660, 1320, 0.34), 0.34) * adsr(_n(0.34), 0.02, 0.08, 0.40, 0.15) * 0.28
    p.poner(destello, 0.0)
    for k, nota in enumerate(("A5", "C#6", "F#6")):
        p.poner(campanita(nota, 0.95, 0.26 - k * 0.03), 0.08 + k * 0.07)
    return reverb(p.entera(), 1.7, 0.36)


def mondo_muere():
    """Mondo cae vencido: cascada de espejos y campanitas de bronce en calma."""
    p = Pista(1.9)
    p.poner(taiko(0.85, 0.85), 0.0)
    cristal = paso_banda(ruido(0.55), 1600, 6200) * adsr(_n(0.55), 0.01, 0.12, 0.35, 0.26) * 0.52
    p.poner(cristal, 0.04)
    for k, nota in enumerate(("F#6", "E6", "C#6", "A5", "F#5")):
        p.poner(campanita(nota, 1.25, 0.26 - k * 0.02), 0.08 + k * 0.10)
    return reverb(p.entera(), 2.2, 0.40)


def centinela_piedra():
    """El Centinela de Reloj queda petrificado al darle la luz directa del sol."""
    p = Pista(0.85)
    p.poner(tambor("C2", 0.30, 0.48, golpe=0.45), 0.0)
    grano = paso_banda(ruido_rosa(0.38), 300, 1800) * adsr(_n(0.38), 0.02, 0.10, 0.45, 0.18) * 0.52
    p.poner(grano, 0.02)
    p.poner(campanita("G4", 0.65, 0.20), 0.06)
    return reverb(p.entera(), 1.25, 0.28)


def centinela_golpe():
    """Alabardazo pesado de bronce del Centinela de Reloj."""
    p = Pista(0.65)
    corte = paso_banda(ruido_rosa(0.22), 340, 2600) * adsr(_n(0.22), 0.01, 0.06, 0.35, 0.10) * 0.64
    p.poner(corte, 0.0)
    p.poner(taiko(0.34, 0.58), 0.05)
    p.poner(campanita("C5", 0.42, 0.18), 0.06)
    return reverb(p.entera(), 0.95, 0.24)


def centinela_rompe():
    """Una Carga Sísmica vuelca y hace pedazos al Centinela petrificado."""
    p = Pista(1.15)
    p.poner(taiko(0.55, 0.80), 0.0)
    piedra = paso_banda(ruido_rosa(0.58), 260, 2400) * adsr(_n(0.58), 0.01, 0.14, 0.42, 0.26) * 0.66
    p.poner(piedra, 0.02)
    for k, nota in enumerate(("E5", "C5", "G4")):
        p.poner(campanita(nota, 0.55, 0.18 - k * 0.03), 0.05 + k * 0.08)
    return reverb(p.entera(), 1.45, 0.30)


def saa_barre():
    """El ojo de Saa-Mchanga dispara su rayo solar y empieza a barrer la Rotonda."""
    p = Pista(1.65)
    p.poner(taiko(0.65, 0.72), 0.0)
    haz = seno(_desliz(320, 880, 1.15), 1.15) * adsr(_n(1.15), 0.10, 0.22, 0.58, 0.40) * 0.26
    p.poner(haz, 0.04)
    soplo = paso_banda(ruido_rosa(1.25), 520, 3200) * adsr(_n(1.25), 0.12, 0.24, 0.55, 0.42) * 0.46
    p.poner(soplo, 0.02)
    p.poner(campanita("G5", 1.25, 0.24), 0.08)
    p.poner(campanita("C6", 1.20, 0.20), 0.18)
    return reverb(p.entera(), 1.9, 0.36)


def saa_inclina():
    """Con la arena gastada, el coloso de bronce cruje y se inclina vulnerable."""
    p = Pista(1.15)
    cruje = paso_banda(ruido_rosa(0.62), 180, 1100) * adsr(_n(0.62), 0.06, 0.16, 0.52, 0.24) * 0.58
    p.poner(cruje, 0.0)
    caida = seno(_desliz(240, 115, 0.70), 0.70) * adsr(_n(0.70), 0.05, 0.15, 0.45, 0.28) * 0.30
    p.poner(caida, 0.02)
    p.poner(campanita("D5", 0.75, 0.20), 0.12)
    return reverb(p.entera(), 1.4, 0.30)


def saa_endereza():
    """Saa-Mchanga vuelve a erguirse con un golpe de engranajes y arena."""
    p = Pista(1.10)
    p.poner(tambor("C2", 0.36, 0.54, golpe=0.46), 0.0)
    sube = seno(_desliz(120, 290, 0.65), 0.65) * adsr(_n(0.65), 0.08, 0.14, 0.50, 0.24) * 0.28
    p.poner(sube, 0.04)
    engrane = paso_banda(ruido(0.28), 900, 3600) * adsr(_n(0.28), 0.02, 0.08, 0.40, 0.12) * 0.36
    p.poner(engrane, 0.12)
    p.poner(campanita("G5", 0.75, 0.22), 0.16)
    return reverb(p.entera(), 1.35, 0.28)


def saa_vuelca():
    """Una Carga Sísmica o un giro del sol vuelca al coloso con estruendo de bronce y cristal."""
    p = Pista(1.55)
    p.poner(taiko(0.85, 0.92), 0.08)
    golpe = paso_banda(ruido_rosa(0.55), 220, 2000) * adsr(_n(0.55), 0.02, 0.12, 0.48, 0.22) * 0.64
    p.poner(golpe, 0.06)
    for k, nota in enumerate(("G5", "D#5", "C5")):
        p.poner(campanita(nota, 1.15, 0.28 - k * 0.03), 0.12 + k * 0.08)
    return reverb(p.entera(), 1.85, 0.36)


def saa_muere():
    """Saa-Mchanga se detiene para siempre: gran campanada grave y cascada de arena liberada."""
    p = Pista(2.3)
    p.poner(taiko(1.1, 0.92), 0.0)
    arena = paso_banda(ruido_rosa(1.25), 360, 3200) * adsr(_n(1.25), 0.04, 0.26, 0.45, 0.50) * 0.50
    p.poner(arena, 0.08)
    for k, nota in enumerate(("C5", "G5", "D#5", "C6", "G4")):
        p.poner(campanita(nota, 1.45, 0.28 - k * 0.02), 0.10 + k * 0.13)
    return reverb(p.entera(), 2.4, 0.42)


def bendicion():
    """La Bendición del Crepúsculo de Kibatari tras colgar los 12 Faroles: acorde cálido ascendente y halo dorado."""
    p = Pista(2.1)
    brillo = seno(_desliz(330, 660, 1.1), 1.1) * adsr(_n(1.1), 0.14, 0.28, 0.42, 0.48) * 0.18
    p.poner(brillo, 0.04)
    for k, nota in enumerate(("D5", "F#5", "A5", "D6", "F#6", "A6")):
        p.poner(campanita(nota, 1.45 - k * 0.08, 0.26 - k * 0.02), 0.04 + k * 0.11, pan=-0.25 + k * 0.10)
    return reverb(p.entera(), 2.3, 0.42)


def pesas_encajan():
    """Las tres Pesas del Reloj encajan en el Pedestal del Horizonte: tres golpes firmes de bronce y cierre de piedra."""
    p = Pista(1.5)
    for k, (f0, nota) in enumerate(((165, "D4"), (196, "A4"), (247, "D5"))):
        t0 = k * 0.22
        p.poner(tambor("D2", 0.22, 0.48, golpe=0.44), t0)
        golpe = seno(_desliz(f0 * 1.4, f0 * 0.85, 0.14), 0.14) * caida(_n(0.14), 0.05) * 0.45
        p.poner(golpe, t0)
        p.poner(campanita(nota, 0.72, 0.24), t0 + 0.03)
    cierre = paso_banda(ruido_rosa(0.45), 140, 900) * adsr(_n(0.45), 0.02, 0.12, 0.45, 0.22) * 0.42
    p.poner(cierre, 0.62)
    p.poner(campanita("A5", 1.1, 0.26), 0.68)
    return reverb(p.entera(), 1.6, 0.34)


def pilar_enciende():
    """Un Pilar Dorado de la Pasarela se enciende con llama solar al superar su prueba."""
    p = Pista(1.35)
    soplo = paso_banda(ruido_rosa(0.42), 420, 3200) * adsr(_n(0.42), 0.04, 0.12, 0.42, 0.20) * 0.42
    p.poner(soplo, 0.0)
    for k, nota in enumerate(("D5", "A5", "D6", "F#6")):
        p.poner(campanita(nota, 1.05, 0.28 - k * 0.03), 0.03 + k * 0.08)
    return reverb(p.entera(), 1.65, 0.36)


def jua_aviso():
    """Jua-Giza reúne luz antes de la llamarada: zumbido solar ascendente y destello agudo de corona."""
    p = Pista(1.25)
    sube = (seno(_desliz(220, 660, 0.95), 0.95) * 0.32 + seno(_desliz(440, 1320, 0.95), 0.95) * 0.22) * adsr(_n(0.95), 0.22, 0.20, 0.55, 0.26)
    p.poner(sube, 0.0)
    soplo = paso_banda(ruido_rosa(0.95), 700, 4200) * adsr(_n(0.95), 0.28, 0.18, 0.50, 0.24) * 0.34
    p.poner(soplo, 0.04)
    p.poner(campanita("A5", 0.85, 0.24), 0.26)
    p.poner(campanita("D6", 0.90, 0.26), 0.54)
    return reverb(p.entera(), 1.7, 0.36)


def jua_llamarada():
    """La llamarada solar barre el Altar: estallido cálido monumental y ola de luz blanca."""
    p = Pista(1.65)
    p.poner(taiko(0.85, 0.88), 0.0)
    estallido = paso_banda(ruido_rosa(1.15), 260, 4600) * adsr(_n(1.15), 0.03, 0.25, 0.50, 0.45) * 0.68
    p.poner(estallido, 0.02)
    ola = (seno(_desliz(580, 190, 1.05), 1.05) * 0.34 + sierra(_desliz(290, 110, 1.05), 1.05, 10) * 0.18) * caida(_n(1.05), 0.32)
    p.poner(paso_bajo(ola, 2200), 0.02)
    p.poner(campanita("D6", 1.15, 0.26), 0.06)
    return reverb(p.entera(), 2.1, 0.40)


def contrapeso_cruje():
    """La Carga Sísmica agrieta el Contrapeso de basalto del oeste y tensa su cadena."""
    p = Pista(1.0)
    p.poner(taiko(0.55, 0.78), 0.0)
    roca = _crujido_piedra(0.58, 260, grave=True) * adsr(_n(0.58), 0.01, 0.12, 0.48, 0.24) * 0.72
    p.poner(roca, 0.02)
    cadena = paso_banda(ruido(0.32), 1400, 5200) * caida(_n(0.32), 0.09) * 0.40
    p.poner(cadena, 0.08)
    p.poner(campanita("E5", 0.55, 0.20), 0.10)
    return reverb(p.entera(), 1.2, 0.28)


def cadena_suelta():
    """Una de las tres cadenas del Sol Encadenado se suelta: chasquido metálico enorme y acorde liberador."""
    p = Pista(2.1)
    p.poner(taiko(1.05, 0.90), 0.0)
    eslabon = paso_banda(ruido(0.46), 1100, 6200) * adsr(_n(0.46), 0.01, 0.12, 0.42, 0.22) * 0.55
    p.poner(eslabon, 0.04)
    for k, nota in enumerate(("D5", "A5", "D6", "F#6", "A6")):
        p.poner(campanita(nota, 1.55 - k * 0.08, 0.30 - k * 0.02), 0.08 + k * 0.11, pan=-0.22 + k * 0.11)
    return reverb(p.entera(), 2.4, 0.42)


def velo_abre():
    """Los dos rayos de los espejos abren el velo violeta de Giza sobre Jua-Giza."""
    p = Pista(1.4)
    velo = paso_banda(ruido_rosa(0.85), 600, 5000) * adsr(_n(0.85), 0.06, 0.18, 0.46, 0.34) * 0.44
    p.poner(velo, 0.0)
    sube = seno(_desliz(320, 960, 0.72), 0.72) * adsr(_n(0.72), 0.06, 0.14, 0.45, 0.26) * 0.26
    p.poner(sube, 0.02)
    for k, nota in enumerate(("F#5", "A5", "C#6", "F#6")):
        p.poner(campanita(nota, 1.05, 0.26 - k * 0.03), 0.06 + k * 0.08)
    return reverb(p.entera(), 1.85, 0.38)


def jua_ola():
    """Una ola circular de penumbra violeta brota de Jua-Giza por el Altar."""
    p = Pista(1.15)
    p.poner(tambor("D2", 0.42, 0.60, golpe=0.40), 0.0)
    pulso = seno(_desliz(175, 68, 0.75), 0.75) * adsr(_n(0.75), 0.05, 0.18, 0.46, 0.28) * 0.42
    p.poner(pulso, 0.0)
    sombra = paso_banda(ruido_rosa(0.80), 220, 1600) * adsr(_n(0.80), 0.08, 0.18, 0.48, 0.30) * 0.44
    p.poner(sombra, 0.04)
    p.poner(campanita("A4", 0.70, 0.18), 0.08)
    return reverb(p.entera(), 1.5, 0.32)


def candado_brilla():
    """El Candado del Sur destella entre las olas indicando que se puede golpear."""
    p = Pista(1.0)
    for k, nota in enumerate(("A5", "D6", "F#6")):
        p.poner(campanita(nota, 0.85, 0.28 - k * 0.03), k * 0.07)
    return reverb(p.entera(), 1.4, 0.32)


def candado_golpe():
    """Golpe de cetro sobre el Candado del Sur: repique brillante de oro y bronce."""
    p = Pista(0.85)
    p.poner(tambor("A2", 0.20, 0.42, golpe=0.45), 0.0)
    metal = paso_banda(ruido(0.18), 1600, 6400) * caida(_n(0.18), 0.05) * 0.42
    p.poner(metal, 0.0)
    p.poner(campanita("D6", 0.70, 0.32), 0.02)
    p.poner(campanita("A6", 0.65, 0.24), 0.07)
    return reverb(p.entera(), 1.15, 0.28)


def viento_arena(dur=30.0):
    """Viento cálido de las Dunas de Penumbra arrastrando arena fina sobre la arenisca."""
    n = _n(dur + 4)
    x = ruido_rosa(dur + 4)
    rng = np.random.default_rng(19)
    lento = np.interp(np.arange(n), np.linspace(0, n, 14), rng.uniform(0.35, 1.0, 14))
    rafaga = np.interp(np.arange(n), np.linspace(0, n, 28), rng.uniform(0.15, 1.0, 28)) ** 2
    grave = barrido_bajo(x, 260, 260) * lento * 0.95
    arena = paso_banda(ruido(dur + 4), 2200, 5600) * rafaga * 0.22
    silbido = paso_banda(x, 520, 1200) * (lento ** 2.5) * 0.30
    y = np.stack([grave + silbido * 0.65 + arena * 0.85, np.roll(grave, 1100) + silbido + np.roll(arena, 450)], axis=1)
    return _cerrar_bucle(y, dur)


EFECTOS = {
    "dialogo_pasar": (dialogo_pasar, 0.5), "dialogo_cerrar": (dialogo_cerrar, 0.45),
    "menu_mover": (menu_mover, 0.35), "menu_aceptar": (menu_aceptar, 0.55), "menu_atras": (menu_atras, 0.5),
    "mochila_abrir": (mochila_abrir, 0.55), "mochila_cerrar": (mochila_cerrar, 0.5), "pausa": (pausa, 0.5),
    "cetro_golpe": (cetro_golpe, 0.45), "golpe_acierto": (golpe_acierto, 0.75), "clinc": (clinc, 0.55),
    "semilla_plantar": (semilla_plantar, 0.6), "semilla_mecha": (semilla_mecha, 0.35), "explosion": (explosion, 0.95),
    "brotes": (brotes, 0.4), "latido": (latido, 0.8), "maisha_herida": (maisha_herida, 0.7), "maisha_cae": (maisha_cae, 0.6),
    "recoger": (recoger, 0.6), "esencia": (esencia, 0.6), "puerta": (puerta, 0.5),
    "petrino_aparece": (petrino_aparece, 0.75), "petrino_golpeado": (petrino_golpeado, 0.65),
    "petrino_muere": (petrino_muere, 0.75), "petrino_embiste": (petrino_embiste, 0.5),
    "zona_aviso": (zona_aviso, 0.6), "espinas_suben": (espinas_suben, 0.85),
    "corazon_golpeado": (corazon_golpeado, 0.8), "corazon_roto": (corazon_roto, 0.85), "ola_purga": (ola_purga, 0.55),
    "mzizi_rugido": (mzizi_rugido, 0.95), "mzizi_dolor": (mzizi_dolor, 0.9), "mzizi_aviso": (mzizi_aviso, 0.8),
    "mzizi_sale": (mzizi_sale, 0.95), "mzizi_escupe": (mzizi_escupe, 0.7), "piedra_rompe": (piedra_rompe, 0.55),
    "mzizi_vencido": (mzizi_vencido, 0.9), "temblor": (temblor, 0.85), "portal_abre": (portal_abre, 0.75),
    "pesca_lanzar": (pesca_lanzar, 0.6), "pesca_espera": (pesca_espera, 0.3), "pesca_pica": (pesca_pica, 0.7),
    "pesca_saca": (pesca_saca, 0.75), "pesca_escapa": (pesca_escapa, 0.6), "zanahoria_arrancar": (zanahoria_arrancar, 0.7),
    "tablas_coger": (tablas_coger, 0.7), "cerca_martillo": (cerca_martillo, 0.8), "cerca_arreglada": (cerca_arreglada, 0.5),
    "espantapajaros_golpe": (espantapajaros_golpe, 0.6), "seta_recoger": (seta_recoger, 0.55), "mineral_romper": (mineral_romper, 0.7),
    "entregar": (entregar, 0.55), "construir": (construir, 0.8), "estatua_despierta": (estatua_despierta, 0.8),
    "chispa": (chispa, 0.45), "chispa_entra": (chispa_entra, 0.6), "gallina_cacareo": (gallina_cacareo, 0.6),
    "gallina_asustada": (gallina_asustada, 0.6), "llamar_puerta": (llamar_puerta, 0.7), "sopa": (sopa, 0.4),
    "mision_nueva": (mision_nueva, 0.55), "mision_cumplida": (mision_cumplida, 0.6), "mision_paso": (mision_paso, 0.45),
    "rueda_abrir": (rueda_abrir, 0.4), "meditar": (meditar, 0.55), "arte_sube": (arte_sube, 0.65),
    "pembe_bramido": (pembe_bramido, 0.9), "pembe_escarba": (pembe_escarba, 0.6), "pembe_galope": (pembe_galope, 0.75),
    "pembe_choque": (pembe_choque, 0.9), "pembe_dolor": (pembe_dolor, 0.8), "pembe_vencido": (pembe_vencido, 0.85),
    "jabali_grunido": (jabali_grunido, 0.65),
    "konokono_despierta": (konokono_despierta, 0.9), "konokono_rueda": (konokono_rueda, 0.85),
    "konokono_escondida": (konokono_escondida, 0.7), "konokono_traga": (konokono_traga, 0.75),
    "konokono_escupe": (konokono_escupe, 0.65), "konokono_dolor": (konokono_dolor, 0.8),
    "konokono_vencida": (konokono_vencida, 0.85), "babosa_chof": (babosa_chof, 0.4), "sorber": (sorber, 0.55),
    "cosechadora_arranca": (cosechadora_arranca, 0.85), "cosechadora_tolva": (cosechadora_tolva, 0.55),
    "cosechadora_tuerca": (cosechadora_tuerca, 0.6), "cosechadora_atascada": (cosechadora_atascada, 0.8),
    "cosechadora_ira": (cosechadora_ira, 0.75), "cosechadora_embiste": (cosechadora_embiste, 0.8),
    "cosechadora_choque": (cosechadora_choque, 0.9), "cosechadora_dolor": (cosechadora_dolor, 0.8),
    "cosechadora_vencida": (cosechadora_vencida, 0.85), "cosechadora_fuego": (cosechadora_fuego, 0.8),
    "fuego_quema": (fuego_quema, 0.6),
    "comprar": (comprar, 0.6), "cristal": (cristal, 0.5),
    "eco_voz": (eco_voz, 0.6),
    "pagina": (pagina, 0.5), "libro_abrir": (libro_abrir, 0.6), "libro_cerrar": (libro_cerrar, 0.6), "pluma": (pluma, 0.35), "topo_excava": (topo_excava, 0.55), "topo_sale": (topo_sale, 0.85), "campanilla": (campanilla, 0.5), "cuervo_graznido": (cuervo_graznido, 0.6), "cuervo_picado": (cuervo_picado, 0.7), "agua_baja": (agua_baja, 0.6), "rana_croa": (rana_croa, 0.6), "rana_salta": (rana_salta, 0.5), "rana_cae": (rana_cae, 0.8),
    "murcielago_chillido": (murcielago_chillido, 0.55), "murcielago_grito": (murcielago_grito, 0.7),
    "onda_rebota": (onda_rebota, 0.6), "murcielago_mareo": (murcielago_mareo, 0.6),
    "murcielago_aleteo": (murcielago_aleteo, 0.5),
    "bundi_ulula": (bundi_ulula, 0.55), "bundi_conjura": (bundi_conjura, 0.5), "bundi_lanza": (bundi_lanza, 0.5),
    "bundi_esfuma": (bundi_esfuma, 0.5), "orbe_rebota": (orbe_rebota, 0.55), "buibui_invoca": (buibui_invoca, 0.5),
    "mende_corre": (mende_corre, 0.35), "mende_muere": (mende_muere, 0.45), "rango_nuevo": (rango_nuevo, 0.6), "cencerro": (cencerro, 0.6), "balido": (balido, 0.5), "escala_tramo": (escala_tramo, 0.6),
    "kambare_ruge": (kambare_ruge, 0.85), "kambare_salta": (kambare_salta, 0.7), "kambare_cae": (kambare_cae, 0.9),
    "kambare_escupe": (kambare_escupe, 0.65), "kambare_dolor": (kambare_dolor, 0.8), "kambare_vencido": (kambare_vencido, 0.85),
    "raiz_ronca": (raiz_ronca, 0.7), "raiz_despierta": (raiz_despierta, 0.8), "raiz_azota": (raiz_azota, 0.9),
    "guardian_brama": (guardian_brama, 0.85), "guardian_carga": (guardian_carga, 0.8),
    "mascara_cruje": (mascara_cruje, 0.75), "mascara_rompe": (mascara_rompe, 0.85),
    "mamba_ruge": (mamba_ruge, 0.85), "mamba_salta": (mamba_salta, 0.7), "mamba_muerde": (mamba_muerde, 0.85),
    "mamba_dolor": (mamba_dolor, 0.8), "mamba_coletazo": (mamba_coletazo, 0.7), "mamba_vencido": (mamba_vencido, 0.85),
    "cangrejo_chasca": (cangrejo_chasca, 0.55), "cangrejo_vuelca": (cangrejo_vuelca, 0.65),
    "hielo_runa": (hielo_runa, 0.65), "hielo_pisar": (hielo_pisar, 0.55), "hielo_romper": (hielo_romper, 0.65),
    "carga_sismica": (carga_sismica, 0.75), "roca_romper": (roca_romper, 0.8),
    "diapason_ambar": (diapason_ambar, 0.65), "vagoneta_rodar": (vagoneta_rodar, 0.65),
    "aguja_cambiar": (aguja_cambiar, 0.6), "geoda_encender": (geoda_encender, 0.65),
    "kifaru_embiste": (kifaru_embiste, 0.8),
    "rayo_runa": (rayo_runa, 0.7), "bobina_encender": (bobina_encender, 0.65),
    "bobina_apagar": (bobina_apagar, 0.55), "saa_tictac": (saa_tictac, 0.5),
    "saa_mazazo": (saa_mazazo, 0.75), "saa_sobrecarga": (saa_sobrecarga, 0.8),
    "kengele_tanido": (kengele_tanido, 0.75), "kengele_embiste": (kengele_embiste, 0.8),
    "kengele_resuena": (kengele_resuena, 0.85), "kengele_vencida": (kengele_vencida, 0.75),
    "pulso_magnetico": (pulso_magnetico, 0.75), "bloque_atraer": (bloque_atraer, 0.7),
    "kovu_sumerge": (kovu_sumerge, 0.65), "kovu_enfria": (kovu_enfria, 0.7),
    "nyundo_tenaza": (nyundo_tenaza, 0.75),
    "resonancia_ambar": (resonancia_ambar, 0.7), "puente_cristal": (puente_cristal, 0.65),
    "popo_chillido": (popo_chillido, 0.65), "kipanga_picado": (kipanga_picado, 0.75),
    "kipanga_pluma": (kipanga_pluma, 0.75),
    "corazon_latido": (corazon_latido, 0.8), "corazon_aro": (corazon_aro, 0.7),
    "corazon_abierto": (corazon_abierto, 0.75), "corazon_rayo": (corazon_rayo, 0.75),
    "cetro_nexo": (cetro_nexo, 0.75),
    "pedestal_encender": (pedestal_encender, 0.7), "sello_abrir": (sello_abrir, 0.8),
    "sombra_repta": (sombra_repta, 0.6), "sombra_fijada": (sombra_fijada, 0.7),
    "grimorio_hojas": (grimorio_hojas, 0.65), "grimorio_rasga": (grimorio_rasga, 0.8),
    "grimorio_mano": (grimorio_mano, 0.85), "grimorio_vencido": (grimorio_vencido, 0.85),
    "halo_chispa": (halo_chispa, 0.72),
    "kaa_avisa": (kaa_avisa, 0.65),
    "kaa_embiste": (kaa_embiste, 0.80),
    "kaa_vuelca": (kaa_vuelca, 0.72),
    "puerta_crater": (puerta_crater, 0.85),
    "horno_encender": (horno_encender, 0.78),
    "yunque_canta": (yunque_canta, 0.78),
    "mercado_abre": (mercado_abre, 0.75),
    "mchimbaji_rueda": (mchimbaji_rueda, 0.65),
    "mchimbaji_estampa": (mchimbaji_estampa, 0.75),
    "kifaru_avisa": (kifaru_avisa, 0.78),
    "kifaru_choca": (kifaru_choca, 0.88),
    "kifaru_abre": (kifaru_abre, 0.78),
    "kifaru_vencido": (kifaru_vencido, 0.88),
    "barcaza_mueve": (barcaza_mueve, 0.72),
    "cabrestante_gira": (cabrestante_gira, 0.68),
    "compuerta_abre": (compuerta_abre, 0.75),
    "placa_pisa": (placa_pisa, 0.65),
    "kovu_escupe": (kovu_escupe, 0.65),
    "nyundo_avisa": (nyundo_avisa, 0.75),
    "nyundo_abolla": (nyundo_abolla, 0.75),
    "nyundo_abre": (nyundo_abre, 0.78),
    "nyundo_vencido": (nyundo_vencido, 0.88),
    "caida_vacio": (caida_vacio, 0.72),
    "monolito_calla": (monolito_calla, 0.62),
    "penasco_llega": (penasco_llega, 0.68),
    "popo_cae": (popo_cae, 0.68),
    "kipanga_avisa": (kipanga_avisa, 0.75),
    "kipanga_cae": (kipanga_cae, 0.82),
    "kipanga_remonta": (kipanga_remonta, 0.75),
    "pluma_rompe": (pluma_rompe, 0.65),
    "kipanga_vencido": (kipanga_vencido, 0.88),
    "cadena_rota": (cadena_rota, 0.90),
    "pozo_abre": (pozo_abre, 0.88),
    "puerta_triple": (puerta_triple, 0.86),
    "sello_enciende": (sello_enciende, 0.78),
    "reloj_sol": (reloj_sol, 0.76),
    "sombra_tiende": (sombra_tiende, 0.68),
    "espejo_gira": (espejo_gira, 0.66),
    "espejo_enciende": (espejo_enciende, 0.76),
    "arco_ocaso": (arco_ocaso, 0.84),
    "kivuli_pica": (kivuli_pica, 0.72),
    "kivuli_deslumbra": (kivuli_deslumbra, 0.68),
    "kivuli_muere": (kivuli_muere, 0.76),
    "farol_colgar": (farol_colgar, 0.78),
    "vecino_descansa": (vecino_descansa, 0.72),
    "arena_hunde": (arena_hunde, 0.74),
    "kivuli_arena": (kivuli_arena, 0.76),
    "kivuli_emerge": (kivuli_emerge, 0.84),
    "kivuli_vuelca": (kivuli_vuelca, 0.84),
    "espejo_desentierra": (espejo_desentierra, 0.76),
    "puente_funde": (puente_funde, 0.84),
    "prisma_gira": (prisma_gira, 0.70),
    "polilla_posa": (polilla_posa, 0.62),
    "polilla_rompe": (polilla_rompe, 0.72),
    "celosia_deshace": (celosia_deshace, 0.78),
    "verja_abre": (verja_abre, 0.80),
    "reflejo_delata": (reflejo_delata, 0.76),
    "mondo_divide": (mondo_divide, 0.76),
    "mondo_salta": (mondo_salta, 0.70),
    "mondo_zarpa": (mondo_zarpa, 0.76),
    "mondo_esfuma": (mondo_esfuma, 0.74),
    "mondo_aturdido": (mondo_aturdido, 0.84),
    "mondo_muere": (mondo_muere, 0.86),
    "centinela_piedra": (centinela_piedra, 0.74),
    "centinela_golpe": (centinela_golpe, 0.78),
    "centinela_rompe": (centinela_rompe, 0.84),
    "saa_barre": (saa_barre, 0.82),
    "saa_inclina": (saa_inclina, 0.76),
    "saa_endereza": (saa_endereza, 0.76),
    "saa_vuelca": (saa_vuelca, 0.88),
    "saa_muere": (saa_muere, 0.90),
    "bendicion": (bendicion, 0.82),
    "pesas_encajan": (pesas_encajan, 0.84),
    "pilar_enciende": (pilar_enciende, 0.80),
    "jua_aviso": (jua_aviso, 0.78),
    "jua_llamarada": (jua_llamarada, 0.90),
    "contrapeso_cruje": (contrapeso_cruje, 0.84),
    "cadena_suelta": (cadena_suelta, 0.92),
    "velo_abre": (velo_abre, 0.82),
    "jua_ola": (jua_ola, 0.80),
    "candado_brilla": (candado_brilla, 0.78),
    "candado_golpe": (candado_golpe, 0.82),
    "paso_surco": (paso_surco, 0.7),
}

AMBIENTES = {
    "pajaros": lambda: pajaros(36.0, 1.0),
    "viento": viento,
    "viento_arena": viento_arena,
    "fuego": fuego,
    "agua": agua,
    "brisa": brisa,
    "cienaga": cienaga,
}


if __name__ == "__main__":
    solo = sys.argv[1:]
    for nombre, (funcion, pico) in EFECTOS.items():
        if solo and nombre not in solo:
            continue
        semilla(sum(ord(c) * (i + 1) for i, c in enumerate(nombre)))
        x = suavizar_bordes(estereo(funcion()), 0.002, 0.02)
        guardar(x, os.path.join(DESTINO, "sonidos", nombre + ".ogg"), pico)
        print("efecto:", nombre)
    for nombre, funcion in AMBIENTES.items():
        if solo and nombre not in solo:
            continue
        semilla(len(nombre))
        guardar(funcion(), os.path.join(DESTINO, "ambiente", nombre + ".ogg"), 0.7)
        print("ambiente:", nombre)
