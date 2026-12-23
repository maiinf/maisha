"""
ALDEANOS DE RAÍZ dibujados píxel a píxel (paleta oficial de Raíz).

Cada aldeano se monta con formas sencillas (óvalos sombreados con luz arriba a la izquierda)
y un contorno selectivo: cada material se contornea con su tono más oscuro.

Uso:  python3 herramientas/dibujar_aldeanos.py
Genera arte/personajes/aldeanos/<nombre>_frente.png (24x32, los pies abajo en el centro) y <nombre>_anim.png
(4 fotogramas: quieto, respira, parpadea y su gesto; los usa scripts/mundo/aldea/aldeano.gd)
"""
import math
import os
from PIL import Image

# Materiales: tonos de oscuro (contorno) a claro, todos de la paleta de Raíz
MATERIALES = {
    "tortuga":  ["1D2E18", "3F582F", "6A8246", "9AA95F"],   # piel (Hierba 1-4)
    "concha":   ["251812", "492E23", "6D4534", "905C45"],   # Madera
    "musgo":    ["152814", "355029", "5D793E", "90A153"],   # Follaje
    "cana":     ["5C3E26", "C9B07E", "E2CEA0", "FFF8E8"],   # cejas blancas (Pergamino)
    "seta":     ["B02531", "D53946", "DE6771", "E8959C"],   # sombrero rojo (Flor roja 1-4)
    "pie_seta": ["5C3E26", "C9B07E", "E2CEA0", "FFF3C4"],   # cuerpo de seta (Pergamino)
    "escarabajo": ["1C3535", "346161", "4C8D8D", "6DB0B0"], # caparazón (Agua)
    "delantal": ["3D3214", "705425", "A37036", "C68756"],   # cuero (Follaje cobre)
    "rana":     ["152814", "355029", "3E9A35", "6FCF4F"],   # Follaje y Brote
    "panuelo":  ["5C3E26", "C9B07E", "E2CEA0", "FFF8E8"],   # Pergamino
    "pajaro":   ["705425", "B27219", "DF9022", "E6A852"],   # Flor ámbar
    "pecho":    ["A37036", "E6A852", "EDC082", "FFF3C4"],
    "mochila":  ["251812", "492E23", "6D4534", "905C45"],
    "metal":    ["292C25", "525649", "7A806D", "A0A596"],   # Piedra
    "ojo":      ["140E18", "140E18", "140E18", "140E18"],
    "brillo":   ["FFF8E8", "FFF8E8", "FFF8E8", "FFF8E8"],
    "rubor":    ["DE6771", "DE6771", "DE6771", "DE6771"],
    "punto":    ["FFF3C4", "FFF3C4", "FFF3C4", "FFF3C4"],
    "pelo":     ["2B1E17", "533B2D", "7C5843", "A57559"],   # Tierra (castor)
    "cola":     ["251812", "492E23", "6D4534", "6D4534"],   # Madera oscura
    "hocico":   ["5C3E26", "C9B07E", "E2CEA0", "FFF8E8"],   # Pergamino
    "nariz":    ["140E18", "140E18", "140E18", "140E18"],
    "escama":   ["3D3214", "705425", "A37036", "C68756"],   # escamas del pangolín (Follaje cobre)
    "piel_p":   ["5C3E26", "A57559", "C9B07E", "E2CEA0"],   # cara y barriga del pangolín
    "bufanda":  ["1C3535", "346161", "4C8D8D", "6DB0B0"],   # bufanda (Agua)
    "garza":    ["292C25", "525649", "7A806D", "A0A596"],   # plumas grises (Piedra)
    "pecho_g":  ["7A806D", "C9B07E", "E2CEA0", "FFF8E8"],   # pechuga clara
    "pico":     ["705425", "B27219", "DF9022", "E6A852"],   # pico y patas (Flor ámbar)
    "paja":     ["5C3E26", "A37036", "C68756", "E2CEA0"],   # sombrero de paja
    "topo":     ["16131A", "2A2430", "41384A", "5C5066"],   # pelo de topo (negro aterciopelado, violáceo)
    "rosa":     ["7A3348", "B85A70", "DE8A98", "F4BCC4"],   # hocico y manos del topo
    "cobre":    ["6A3418", "9A4E24", "C06A32", "F4B470"],   # el casco de minero
    "liebre":   ["5C3E26", "8E6A44", "B8936A", "D9BC94"],   # pelo de liebre (pardo dorado)
    "maiz":     ["8A4418", "C0702A", "F2C45A", "FDE27E"],   # mazorcas
    "cabra":    ["525649", "A0A596", "D6D4C8", "FFF8E8"],   # pelo blanco de cabra (Piedra y Pergamino)
    "gris_c":   ["292C25", "525649", "7A806D", "A0A596"],   # manchas grises de la cabra
    "cuerno":   ["5C3E26", "A57559", "C9B07E", "E2CEA0"],   # cuernos curvos, color hueso
    "rojo":     ["5A1418", "8C2028", "B02531", "D53946"],   # pañuelo rojo
    "lente":    ["1E3A2A", "3A8A5A", "8AE0B0", "C8FFE0"],   # cristal verdoso (gafas de forja)
    "laton":    ["3A2A10", "9A7430", "E8C46A", "FBE6A2"],   # latón
    "hollin":   ["1A1A1A", "1A1A1A", "1A1A1A", "1A1A1A"],
    "ceja":     ["0A1418", "0A1418", "0A1418", "0A1418"],
    "brasa":    ["A8380F", "EF8A26", "F9B947", "FDE27E"],
    "vapor":    ["C8C4C0", "D8D4D0", "E8E4E0", "F8F4F0"],
    "flor":     ["8F2532", "D5525E", "F4B39A", "FFE0D8"],
    "azul":     ["1E3A5A", "2E5A8A", "4A82B8", "8AB8E0"],
    # SIGILIA
    "armino":   ["4E4870", "A8A0C4", "E2DEEE", "FFFFFF"],   # pelo blanco de armiño (sombra lila)
    "tinta":    ["0A0814", "16122A", "241E3C", "342C50"],   # la punta negra de la cola
    "morado":   ["2E1A44", "5A3480", "7A52A6", "A07AC4"],   # bufanda morada de escriba
    # ASTERHAUL
    "daman":    ["3A2A22", "6E5444", "9A7A62", "C2A486"],   # pelo pardo de damán de roca
    "daman_c":  ["4A2416", "8A4E2C", "B87A48", "DCAA78"],   # damán canela
    "daman_o":  ["1E1614", "42322C", "64504A", "8A7468"],   # damán oscuro, casi tizne
    "daman_g":  ["34302E", "66605C", "928A84", "BEB6AC"],   # damán ceniciento
    "daman_r":  ["4E3020", "98704E", "C6A07A", "E8CCA4"],   # damán arena, muy claro
    "polvo":    ["5E5A58", "86827E", "A6A29C", "C4C0B8"],   # el polvo gris que deja mudos a los canteros
    "ropa_blanca": ["5A566C", "868296", "A09CB0", "BAB6C8"],  # (y la ropa y las cosas, un poco más oscuras: que se vean en la nieve)
    "en_blanco": ["8A869A", "B4B0C2", "CDCAD8", "E0DEE8"],  # lo que la Tinta Quieta deja sin color
    # EL VALLE DEL OCASO
    "fenec":    ["6A4424", "B8864E", "E0B47A", "F6DCA8"],   # pelo de zorro fénec (arena al atardecer)
    "oreja_i":  ["8A4A4A", "C87A6E", "E8A898", "F8CCC0"],   # el dentro de las orejas
    "malva":    ["2A1638", "4E2A5E", "7A4A86", "A276AA"],   # la túnica malva del farolillero
    "coral":    ["6A2420", "A8443A", "D8705A", "F4A080"],   # la bufanda coral
    "ambar_f":  ["8A4A10", "E89A2A", "FCC860", "FFF0B0"],   # la luz del farol
}
ANCHO, ALTO = 24, 32


class Lienzo:
    def __init__(self):
        self.m = [[None] * ANCHO for _ in range(ALTO)]   # (material, tono) o None

    def ovalo(self, cx, cy, rx, ry, material, plano=False, recorte=None):
        """Óvalo sombreado. plano=True: un solo tono (base)."""
        for y in range(ALTO):
            for x in range(ANCHO):
                nx, ny = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
                if nx * nx + ny * ny <= 1.0:
                    if recorte and not recorte(x, y):
                        continue
                    if plano:
                        t = 2
                    else:
                        luz = -nx * 0.55 - ny * 0.8
                        t = 3 if luz > 0.55 else (2 if luz > -0.1 else 1)
                    self.m[y][x] = (material, t)

    def rect(self, x0, y0, x1, y1, material, tono=2):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < ANCHO and 0 <= y < ALTO:
                    self.m[y][x] = (material, tono)

    def px(self, x, y, material, tono=2):
        if 0 <= x < ANCHO and 0 <= y < ALTO:
            self.m[y][x] = (material, tono)

    def imagen(self):
        img = Image.new("RGBA", (ANCHO, ALTO), (0, 0, 0, 0))
        hexa = lambda c: tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
        # contorno selectivo: píxel vacío junto a un material → tono más oscuro de ese material
        contorno = {}
        for y in range(ALTO):
            for x in range(ANCHO):
                if self.m[y][x] is None:
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < ANCHO and 0 <= ny < ALTO and self.m[ny][nx] is not None:
                            mat = self.m[ny][nx][0]
                            if mat not in ("brillo", "punto"):
                                contorno[(x, y)] = mat
                                break
        for y in range(ALTO):
            for x in range(ANCHO):
                if self.m[y][x] is not None:
                    mat, t = self.m[y][x]
                    img.putpixel((x, y), hexa(MATERIALES[mat][t]))
                elif (x, y) in contorno:
                    img.putpixel((x, y), hexa(MATERIALES[contorno[(x, y)]][0]))
        # contorno interior entre materiales distintos (solo abajo y a la derecha: da volumen)
        return img


def ojos(l, y, x1, x2, alto=3):
    """Dos ojos de 2 píxeles de ancho (x1 y x2 son su columna izquierda), con brillo arriba a la izquierda."""
    for x in (x1, x2):
        for k in range(alto):
            l.px(x, y + k, "ojo")
            l.px(x + 1, y + k, "ojo")
        l.px(x, y, "brillo")


def bibi():
    """BIBI MUSGO: anciana tortuga, guardiana del Gran Árbol. Concha cubierta de musgo y bastón."""
    l = Lienzo()
    l.ovalo(12, 21, 9.5, 8, "concha")                       # concha (detrás)
    l.ovalo(12, 16.5, 8, 4, "musgo", recorte=lambda x, y: y <= 17)   # musgo sobre la concha
    for (x, y) in [(5, 16), (8, 13), (16, 13), (19, 16)]:
        l.px(x, y, "musgo", 3)
    l.ovalo(12, 22.5, 5.5, 5.5, "tortuga")                  # barriga (delante)
    l.ovalo(12, 14, 5.5, 5, "tortuga")                      # cabeza, delante de la concha
    l.ovalo(12, 15, 4, 3.2, "tortuga", plano=True)          # cara más clara
    for y in range(14, 17):
        for x in range(9, 16):
            if l.m[y][x] and l.m[y][x][0] == "tortuga":
                l.m[y][x] = ("tortuga", 3)
    ojos(l, 13, 9, 13, alto=2)
    for x in (8, 9, 10): l.px(x, 11, "cana", 3)             # cejas blancas
    for x in (13, 14, 15): l.px(x, 11, "cana", 3)
    l.px(11, 17, "tortuga", 1); l.px(12, 17, "tortuga", 1)   # boca
    l.rect(7, 28, 9, 30, "tortuga", 1); l.rect(14, 28, 16, 30, "tortuga", 1)   # patas
    for y in range(12, 31):                                  # bastón
        l.px(21, y, "concha", 2 if y % 3 else 3)
    l.px(20, 12, "musgo", 3); l.px(22, 11, "musgo", 3)
    l.ovalo(20.5, 21, 1.7, 1.7, "tortuga")                  # mano en el bastón
    # detalle: el dibujo de la concha, una florecita en el musgo y arrugas de abuela
    for (x, y) in [(5, 20), (6, 23), (18, 20), (19, 23), (6, 26), (18, 26)]:
        l.px(x, y, "concha", 1)
    l.px(15, 12, "flor", 2); l.px(16, 12, "flor", 3); l.px(15, 11, "flor", 1); l.px(16, 11, "punto")
    l.px(9, 15, "tortuga", 1); l.px(14, 15, "tortuga", 1)
    return l


def pino():
    """PINO: niño-seta, curioso y travieso. Sombrero rojo con motas, láminas bajo la copa, pañuelo y bandolera de explorador."""
    l = Lienzo()
    l.ovalo(12, 24, 5, 6, "pie_seta")                        # cuerpo
    l.rect(9, 29, 10, 30, "pie_seta", 1); l.rect(13, 29, 14, 30, "pie_seta", 1)
    l.ovalo(12, 17, 5.5, 4.5, "pie_seta")                    # cara
    l.ovalo(12, 12, 10, 5.5, "seta", recorte=lambda x, y: y <= 14)   # sombrero
    for x in range(4, 21):                                   # láminas bajo el sombrero
        if l.m[14][x]:
            l.px(x, 14, "pie_seta", 1 if x % 2 == 0 else 2)
    for (x, y) in [(6, 11), (7, 10), (11, 9), (12, 8), (15, 11), (18, 12), (9, 12)]:
        l.px(x, y, "punto"); l.px(x + 1, y, "punto")
    ojos(l, 16, 9, 13, alto=3)
    l.px(9, 19, "rubor"); l.px(15, 19, "rubor")
    l.px(12, 19, "pie_seta", 1)                              # sonrisilla traviesa
    # pañuelo verde de explorador al cuello y bandolera cruzada con bolsito
    l.rect(9, 20, 15, 20, "musgo", 2); l.px(11, 21, "musgo", 3); l.px(12, 21, "musgo", 2)
    for k in range(5):
        l.px(9 + k, 21 + k, "delantal", 2)
    l.px(11, 23, "laton", 3)                                 # hebilla
    l.rect(14, 25, 16, 27, "delantal", 1); l.px(15, 25, "delantal", 2)   # bolsito de semillas
    l.ovalo(6.5, 24, 1.6, 2.2, "pie_seta"); l.ovalo(17.5, 24, 1.6, 2.2, "pie_seta")   # brazos
    # detalle: pecas y una hoja en la mano
    l.px(10, 18, "pie_seta", 1); l.px(14, 18, "pie_seta", 1)
    l.px(5, 25, "musgo", 3); l.px(5, 26, "musgo", 2); l.px(4, 25, "musgo", 2); l.px(4, 26, "musgo", 1)
    return l


def corteza():
    """CORTEZA: escarabaja herrera, gruñona y orgullosa. Caparazón brillante, gafas de forja en la frente, cejas
    fruncidas, hollín en las mejillas, delantal de cuero con bolsillo (asoman unas tenazas) y cinto, y el martillo."""
    l = Lienzo()
    l.ovalo(12, 22, 7.5, 8, "escarabajo")                    # cuerpo
    l.px(7, 17, "escarabajo", 3); l.px(8, 16, "escarabajo", 3)   # brillo del caparazón
    l.rect(8, 20, 15, 28, "delantal", 2)                     # delantal
    for y in range(20, 29): l.px(15, y, "delantal", 1)
    l.rect(8, 20, 15, 20, "delantal", 3)
    l.rect(9, 24, 12, 26, "delantal", 1)                     # bolsillo
    l.px(10, 23, "metal", 3); l.px(11, 23, "metal", 2)       # tenazas asomando
    l.px(13, 26, "hollin"); l.px(14, 22, "hollin")           # quemaduras
    l.rect(8, 27, 15, 27, "concha", 1)                       # cinto
    l.px(12, 27, "laton", 2)
    l.ovalo(12, 12, 6, 5, "escarabajo")                      # cabeza
    for (x, y) in [(9, 7), (8, 6), (15, 7), (16, 6)]:        # antenas
        l.px(x, y, "escarabajo", 1)
    l.px(7, 5, "escarabajo", 3); l.px(17, 5, "escarabajo", 3)
    for x in (9, 13):                                        # las gafas de forja en la frente
        l.rect(x, 8, x + 2, 9, "laton", 2)
        l.px(x + 1, 8, "lente", 3); l.px(x + 1, 9, "lente", 2)
    l.px(12, 8, "laton", 1)
    ojos(l, 11, 9, 13, alto=2)
    l.px(8, 10, "ceja"); l.px(9, 10, "ceja"); l.px(10, 11, "ceja")   # cejas fruncidas
    l.px(15, 10, "ceja"); l.px(14, 10, "ceja"); l.px(13, 11, "ceja")
    l.px(11, 14, "ceja"); l.px(12, 14, "ceja")               # boca seria
    l.px(8, 13, "hollin"); l.px(16, 12, "hollin")            # hollín en las mejillas
    l.rect(9, 29, 10, 30, "escarabajo", 1); l.rect(14, 29, 15, 30, "escarabajo", 1)
    l.ovalo(4.5, 22, 1.8, 2.5, "escarabajo")                 # brazo
    l.ovalo(19.5, 21, 1.8, 2.5, "escarabajo")
    for y in range(14, 23): l.px(20, y, "concha", 2)          # mango del martillo
    l.rect(18, 12, 22, 14, "metal", 2); l.rect(18, 12, 22, 12, "metal", 3)
    return l


def juncia():
    """JUNCIA: rana cocinera de la Ciénaga. Pañuelo en la cabeza y cuchara de madera."""
    l = Lienzo()
    l.ovalo(12, 23, 8, 7, "rana")                            # cuerpo
    l.ovalo(12, 24.5, 5, 4.5, "pecho", plano=True)           # barriga
    l.ovalo(12, 15, 7.5, 5, "rana")                          # cabeza ancha
    l.ovalo(8, 11, 2.6, 2.6, "rana"); l.ovalo(16, 11, 2.6, 2.6, "rana")   # ojos saltones
    ojos(l, 10, 7, 15, alto=2)
    l.rect(9, 17, 15, 17, "rana", 1)                         # boca
    l.rect(6, 8, 18, 9, "panuelo", 2)                        # pañuelo
    l.rect(6, 8, 18, 8, "panuelo", 3)
    l.px(19, 9, "panuelo", 2); l.px(20, 10, "panuelo", 2)
    l.rect(7, 29, 10, 30, "rana", 1); l.rect(14, 29, 17, 30, "rana", 1)
    l.ovalo(4.5, 23, 1.8, 2.4, "rana")
    for y in range(16, 26): l.px(20, y, "concha", 3)          # cuchara
    l.ovalo(20, 15, 1.6, 2, "concha")
    l.ovalo(19.5, 23, 1.8, 2.4, "rana")
    # detalle: el delantal blanco con manchas de sopa, rubor, lunares del pañuelo y una gota en la cuchara
    l.rect(9, 21, 15, 27, "panuelo", 2); l.rect(9, 21, 15, 21, "panuelo", 3)
    l.px(10, 24, "musgo", 2); l.px(13, 26, "pajaro", 2)
    l.px(8, 16, "rubor"); l.px(16, 16, "rubor")
    for x in (8, 11, 14, 17): l.px(x, 9, "seta", 2)
    l.px(20, 13, "musgo", 3)
    return l


def tawi():
    """TAWI: pájaro mercader, siempre de viaje. Mochila enorme llena de cosas."""
    l = Lienzo()
    l.ovalo(16, 12, 6, 7, "mochila")                         # mochila a la espalda (asoma por un lado)
    l.rect(14, 4, 16, 6, "seta", 2); l.rect(18, 5, 20, 6, "musgo", 3)    # cosas que sobresalen
    l.px(21, 9, "metal", 3); l.px(21, 10, "metal", 2)
    l.ovalo(11, 23, 7, 6.5, "pajaro")                        # cuerpo
    l.ovalo(11, 24, 4, 4, "pecho", plano=True)
    l.ovalo(10, 13.5, 6, 5.5, "pajaro")                      # cabeza redonda
    l.ovalo(9.5, 15, 3.5, 2.5, "pecho", plano=True)          # cara clara
    ojos(l, 12, 7, 11, alto=2)
    l.px(9, 15, "delantal", 3); l.px(10, 15, "delantal", 3); l.px(9, 16, "delantal", 1)   # pico
    for (x, y) in [(8, 8), (9, 7), (10, 8)]: l.px(x, y, "pajaro", 3)    # copete
    l.ovalo(4, 23, 1.8, 3.2, "pajaro")                       # ala
    l.rect(15, 17, 15, 22, "delantal", 1)                    # correa
    for x in (8, 9, 12, 13): l.px(x, 29, "delantal", 2); l.px(x, 30, "delantal", 1)   # patas
    # detalle: plumas de colores en la mochila, la bolsa de monedas y una gorrita de viaje
    l.px(13, 5, "azul", 3); l.px(13, 4, "azul", 2); l.px(17, 4, "flor", 2); l.px(17, 3, "flor", 3)
    l.ovalo(15.5, 26, 1.6, 1.8, "delantal"); l.px(15, 25, "laton", 3)
    l.px(9, 11, "rojo", 2); l.px(10, 11, "rojo", 3); l.px(11, 11, "rojo", 2)
    return l


def shamba():
    """MZEE SHAMBA: castor anciano, agricultor. Sombrero de paja, cejas y barba blancas,
    gafas redondas, dientes de castor, bastón de madera y la cola plana asomando por detrás."""
    l = Lienzo()
    # cola plana detrás (sale a la derecha), con su trama de escamas
    l.ovalo(19.5, 26, 4.5, 3.4, "cola")
    for (x, y) in [(18, 25), (20, 24), (21, 26), (19, 27), (22, 25), (20, 28)]:
        l.px(x, y, "cola", 1)
    l.ovalo(12, 23, 7, 7, "pelo")                               # cuerpo
    l.ovalo(12, 24.5, 4.2, 4.5, "hocico", plano=2)              # barriga clara
    l.ovalo(7, 9.5, 2, 2, "pelo"); l.ovalo(17, 9.5, 2, 2, "pelo")   # orejas redondas
    l.px(7, 9, "pelo", 1); l.px(17, 9, "pelo", 1)
    l.ovalo(12, 13.5, 6.5, 5.5, "pelo")                         # cabeza
    l.ovalo(12, 16.5, 3.8, 2.6, "hocico")                       # hocico claro
    l.rect(11, 14, 12, 15, "nariz")                             # nariz
    l.px(11, 14, "metal", 3)
    l.rect(11, 18, 12, 20, "punto")                             # dientes de castor
    l.px(11, 20, "hocico", 1); l.px(12, 20, "hocico", 2)
    for (x, y) in [(8, 18), (9, 19), (14, 19), (15, 18), (10, 19), (13, 19)]:   # barba blanca
        l.px(x, y, "cana", 3)
    # ojos con gafas redondas (aro fino) y cejas blancas pobladas
    for cx in (9, 14):
        for (dx, dy) in [(-1, -2), (0, -2), (1, -2), (-2, -1), (2, -1), (-2, 0), (2, 0), (-1, 1), (0, 1), (1, 1)]:
            l.px(cx + dx, 12 + dy, "metal", 2)
        l.px(cx - 1, 11, "ojo"); l.px(cx, 11, "ojo"); l.px(cx - 1, 12, "ojo"); l.px(cx, 12, "ojo")
        l.px(cx - 1, 11, "brillo")
    l.px(11, 11, "metal", 2); l.px(12, 11, "metal", 2)          # puente de las gafas
    for (x, y) in [(6, 9), (7, 9), (8, 9), (15, 9), (16, 9), (17, 9)]:
        l.px(x, y, "cana", 3)
    # sombrero de paja: copa y ala ancha
    l.rect(8, 3, 15, 6, "pajaro", 2)
    l.rect(8, 3, 15, 3, "pajaro", 3)
    l.rect(8, 6, 15, 6, "seta", 1)                              # cinta roja
    l.rect(4, 7, 19, 8, "pajaro", 2)
    l.rect(4, 7, 19, 7, "pajaro", 3)
    for x in range(5, 19, 3):
        l.px(x, 8, "pajaro", 1)
    # patas
    l.rect(8, 29, 10, 30, "pelo", 1); l.rect(13, 29, 15, 30, "pelo", 1)
    # bastón tallado con una hoja atada
    for y in range(13, 31):
        l.px(3, y, "concha", 3 if y % 4 else 2)
    l.ovalo(3, 12, 1.6, 1.6, "concha")
    l.px(4, 11, "musgo", 3); l.px(5, 10, "musgo", 3)
    l.ovalo(4.5, 21, 1.8, 2.2, "pelo")                          # mano en el bastón
    l.ovalo(18.5, 21.5, 1.8, 2.4, "pelo")                       # otra mano
    return l


# (Mzee Shamba, más grande, lo dibuja herramientas/dibujar_kitovu.py)
def msafiri():
    """MSAFIRI: pangolín viajero y cronista. Cubierto de escamas cobrizas (placas en filas), hocico largo y fino,
    bufanda, una mochila enorme con un mapa enrollado atravesado encima y un farolillo, y un bastón de caminante."""
    l = Lienzo()
    l.ovalo(12.5, 12.5, 7.5, 6, "mochila")                   # mochila enorme detrás
    for x in range(4, 21):                                    # el mapa enrollado, atravesado encima
        l.px(x, 6, "panuelo", 3); l.px(x, 7, "panuelo", 2); l.px(x, 8, "panuelo", 1)
    l.px(4, 7, "pajaro", 2); l.px(20, 7, "pajaro", 2)
    l.rect(18, 10, 20, 12, "metal", 2); l.px(19, 11, "pecho", 3)         # farolillo
    l.ovalo(12, 23, 6.6, 7.2, "escama")                       # cuerpo
    def placas(y0, y1, x0, x1, cabeza=False):
        # placas en filas: cada placa es un arco claro arriba con sombra debajo; filas alternas desplazadas
        for k, y in enumerate(range(y0, y1, 2)):
            for x in range(x0 + (k % 2), x1, 3):
                for dx in (0, 1):
                    if l.m[y][x + dx] and l.m[y][x + dx][0] == "escama":
                        l.px(x + dx, y, "escama", 3)
                if l.m[y + 1][x + 2] and l.m[y + 1][x + 2][0] == "escama":
                    l.px(x + 2, y + 1, "escama", 1)
    placas(17, 30, 5, 20)
    l.ovalo(12, 25.5, 2.4, 3.6, "piel_p", plano=True)         # barriga clara (estrecha)
    l.ovalo(12, 13, 4.6, 3.6, "escama")                       # cabeza: la coronilla de escamas
    placas(10, 14, 8, 17)
    l.ovalo(12, 16, 3.4, 2.4, "piel_p")                       # cara
    for y in range(17, 21):                                   # hocico largo y fino hacia abajo
        l.px(12, y, "piel_p", 2); l.px(11, y, "piel_p", 3 if y < 19 else 2)
    l.px(11, 21, "nariz"); l.px(12, 21, "nariz")
    l.px(10, 15, "ojo"); l.px(14, 15, "ojo"); l.px(10, 14, "brillo"); l.px(14, 14, "brillo")
    l.px(9, 17, "rubor"); l.px(15, 17, "rubor")
    l.rect(7, 20, 9, 21, "bufanda", 2); l.rect(14, 20, 17, 21, "bufanda", 2)   # bufanda (el hocico por delante)
    l.rect(15, 22, 16, 25, "bufanda", 2); l.px(16, 25, "bufanda", 1); l.px(15, 22, "bufanda", 3)
    l.ovalo(5, 24, 1.5, 2.6, "escama")                        # brazos
    l.ovalo(19, 22.5, 1.5, 2.4, "escama")
    for y in range(12, 31): l.px(21, y, "concha", 2 if y % 3 else 3)   # bastón
    l.px(20, 12, "musgo", 3); l.px(22, 11, "musgo", 3)
    l.ovalo(20.5, 22, 1.5, 1.5, "piel_p")
    l.rect(8, 29, 10, 30, "escama", 1); l.rect(14, 29, 16, 30, "escama", 1)   # patas
    for (x, y) in ((3, 28), (2, 27), (2, 26), (3, 25)):        # cola de escamas que se enrosca
        l.px(x, y, "escama", 2)
    l.px(2, 26, "escama", 3)
    # detalle: una brújula colgada y la bufanda con rayas
    l.px(8, 22, "laton", 3); l.px(8, 23, "laton", 2)
    l.px(15, 23, "bufanda", 3); l.px(15, 24, "bufanda", 1)
    return l


def korongo():
    """KORONGO: garza pescadora de Las Pasarelas. Alta y flaca, plumas grises, pechuga clara, pico largo y amarillo,
    patas finas, un sombrero de paja ancho y su caña de pescar con el sedal y un corcho rojo."""
    l = Lienzo()
    for y in range(24, 31):                                   # patas largas y finas
        l.px(10, y, "pico", 1); l.px(14, y, "pico", 1)
    l.rect(8, 30, 10, 30, "pico", 1); l.rect(14, 30, 16, 30, "pico", 1)
    l.ovalo(12, 19, 5.5, 6, "garza")                          # cuerpo
    l.ovalo(12.5, 20, 3, 4.2, "pecho_g", plano=True)          # pechuga
    for (x, y) in ((7, 17), (7, 19), (7, 21), (16, 18), (17, 20)):   # plumas del ala
        l.px(x, y, "garza", 3)
    l.ovalo(5.5, 21, 1.6, 3.4, "garza")                       # ala recogida
    for y in range(9, 15):                                    # cuello largo, curvado
        l.px(12 + (1 if 10 <= y <= 12 else 0), y, "pecho_g", 2)
        l.px(13 + (1 if 10 <= y <= 12 else 0), y, "garza", 2)
    l.ovalo(13, 8, 2.8, 2.4, "garza")                         # cabeza
    l.px(12, 8, "ojo"); l.px(11, 7, "brillo")
    for x in range(15, 21):                                   # pico largo
        l.px(x, 8, "pico", 3 if x < 19 else 2); l.px(x, 9, "pico", 1 if x > 17 else 2)
    l.rect(6, 4, 19, 5, "paja", 2); l.rect(6, 4, 19, 4, "paja", 3)   # sombrero de paja, ancho
    l.rect(9, 2, 16, 3, "paja", 2); l.rect(9, 2, 16, 2, "paja", 3)
    l.rect(9, 3, 16, 3, "seta", 1)                            # cinta roja
    for y in range(6, 27): l.px(20, y, "concha", 2 if y % 3 else 3)   # la caña, apoyada
    l.px(21, 5, "concha", 3); l.px(22, 4, "concha", 3)
    for y in range(5, 14): l.px(23, y, "cana", 3)                    # el sedal
    l.px(23, 14, "seta", 2); l.px(23, 15, "punto")                   # el corcho
    l.ovalo(18.5, 19, 1.4, 1.6, "garza")                      # la punta del ala sujetando la caña
    # detalle: un pececillo colgando del cinto
    l.px(9, 22, "metal", 3); l.px(9, 23, "metal", 2); l.px(9, 24, "azul", 3)
    return l


def korongo_anda(paso):
    """Korongo de lado (hacia la derecha), de puntillas: zancadas largas con la rodilla muy arriba y el cuello en ese.
    paso 0-3 anda · 4 se queda tiesa sobre una pata, con el ala en el pico (chsss) · 5 y 6 vuela (alas arriba y abajo)."""
    l = Lienzo()
    vuela = paso >= 5
    b = -1 if paso in (1, 3) else 0
    if vuela:                                                 # las patas, estiradas hacia atrás
        l.rect(1, 23, 7, 23, "pico", 1); l.rect(0, 25, 6, 25, "pico", 1)
    elif paso == 4:                                           # una pata recta y la otra encogida
        for y in range(24, 31): l.px(11, y, "pico", 1)
        l.rect(11, 30, 13, 30, "pico", 1)
        l.px(13, 24, "pico", 1); l.px(14, 25, "pico", 1); l.px(13, 26, "pico", 1); l.px(12, 27, "pico", 1)
    else:
        atras, alante = ((6, 15), (9, 13), (14, 7), (12, 10))[paso]
        for (x1, tono, alto) in ((atras, 0, 0), (alante, 1, 2 if paso % 2 else 0)):      # cada pata: muslo, rodilla y pie
            for y in range(24 + b, 31 - alto):
                f = (y - 24 - b) / (6.0 - alto - b)
                l.px(round(11 + (x1 - 11) * f + math.sin(f * math.pi) * 1.4), y, "pico", tono)
            l.rect(x1, 30 - alto, x1 + 2, 30 - alto, "pico", tono)
    l.ovalo(10, 20 + b, 6.4, 4.6, "garza")                    # el cuerpo, tumbado
    l.ovalo(13, 21 + b, 2.8, 3.2, "pecho_g", plano=True)
    l.px(3, 21 + b, "garza", 2); l.px(2, 22 + b, "garza", 1); l.px(4, 20 + b, "garza", 3)     # la cola
    if paso == 5:                                             # alas arriba
        for i in range(9):
            l.rect(5 + i // 2, 17 - i, 11 - i // 3, 17 - i, "garza", 3 if i % 3 == 0 else 2)
        l.rect(8, 7, 10, 9, "garza", 1)
    elif paso == 6:                                           # alas abajo
        for i in range(9):
            l.rect(5 + i // 3, 20 + i, 11 - i // 3, 20 + i, "garza", 3 if i % 3 == 0 else 2)
        l.rect(8, 28, 9, 29, "garza", 1)
    else:                                                     # el ala recogida, con sus plumas
        l.ovalo(8.5, 19.5 + b, 4.4, 2.8, "garza")
        for x in (5, 7, 9, 11): l.px(x, 21 + b, "garza", 3)
        l.px(9, 21 + b, "metal", 3); l.px(9, 22 + b, "metal", 2); l.px(9, 23 + b, "azul", 3)  # el pececillo del cinto
    c = 1 if paso in (0, 2) else 0                            # al andar, la cabeza va y viene
    for (x, y) in ((15, 18), (16, 17), (16, 16), (15, 15), (14, 14), (14, 13), (14, 12), (15, 11)):       # el cuello en ese
        l.px(x + (c if y < 16 else 0), y + b, "pecho_g", 2); l.px(x - 1 + (c if y < 16 else 0), y + b, "garza", 2)
    l.ovalo(15.5 + c, 9 + b, 2.6, 2.2, "garza")               # cabeza y pico
    l.px(16 + c, 9 + b, "ojo"); l.px(15 + c, 8 + b, "brillo")
    for x in range(18, 23):
        l.px(x + c, 9 + b, "pico", 3); l.px(x + c, 10 + b, "pico", 1)
    l.rect(9 + c, 5 + b, 21 + c, 6 + b, "paja", 2); l.rect(9 + c, 5 + b, 21 + c, 5 + b, "paja", 3)    # el sombrero
    l.rect(12 + c, 3 + b, 18 + c, 4 + b, "paja", 2); l.rect(12 + c, 3 + b, 18 + c, 3 + b, "paja", 3)
    l.rect(12 + c, 4 + b, 18 + c, 4 + b, "seta", 1)
    if paso == 4:                                             # la punta del ala, delante del pico
        l.rect(16, 13, 18, 16, "garza", 2); l.rect(18, 10, 19, 14, "garza", 3); l.px(19, 9, "garza", 3); l.px(17, 16, "garza", 1)
    return l


def fuko():
    """FUKO: topo minero del Camino Cobrizo. Pelo negro aterciopelado, hocico rosa en forma de estrella, manos
    rosadas enormes de cavar, gafas redondas de cristal muy gordo (casi no ve), casco de cobre con una vela
    encendida, y un cinturón con una campanilla y una bolsa."""
    l = Lienzo()
    l.ovalo(12, 22, 7.2, 8, "topo")                           # cuerpo, rechoncho
    l.ovalo(12, 24.5, 3.6, 4.4, "topo", plano=True)          # barriga algo más clara
    for y in range(22, 27):
        for x in range(9, 16):
            if l.m[y][x] and l.m[y][x][0] == "topo" and (x + y) % 3 == 0:
                l.px(x, y, "topo", 3)
    l.rect(5, 23, 19, 24, "delantal", 1)                     # cinturón de cuero
    l.px(12, 23, "metal", 3); l.px(12, 24, "metal", 2)       # hebilla
    l.rect(15, 25, 17, 27, "delantal", 2); l.px(15, 25, "delantal", 3)   # bolsa
    l.px(8, 25, "cobre", 3); l.px(8, 26, "cobre", 2); l.px(7, 26, "cobre", 1); l.px(9, 26, "cobre", 1)   # campanilla
    l.ovalo(12, 13.5, 6, 5, "topo")                           # cabeza
    for x in range(10, 15):                                   # hocico en estrella, rosa
        l.px(x, 17, "rosa", 2)
    l.px(11, 18, "rosa", 2); l.px(12, 18, "rosa", 3); l.px(13, 18, "rosa", 2)
    l.px(10, 16, "rosa", 1); l.px(14, 16, "rosa", 1); l.px(12, 16, "rosa", 3)
    l.px(12, 19, "nariz")
    for (x0) in (8, 13):                                      # gafas redondas de cristal gordo
        l.rect(x0, 13, x0 + 2, 15, "pecho_g", 3)
        l.px(x0, 13, "metal", 2); l.px(x0 + 2, 13, "metal", 2); l.px(x0, 15, "metal", 2); l.px(x0 + 2, 15, "metal", 2)
        l.px(x0 + 1, 14, "ojo"); l.px(x0, 14, "brillo")
    l.px(11, 14, "metal", 2); l.px(12, 14, "metal", 2)       # el puente de las gafas
    l.rect(6, 8, 18, 10, "cobre", 2); l.rect(6, 8, 18, 8, "cobre", 3)   # casco de minero, de cobre
    l.rect(8, 6, 16, 7, "cobre", 2); l.rect(9, 5, 15, 5, "cobre", 3)
    l.rect(5, 10, 19, 10, "cobre", 1)                        # el ala del casco
    l.rect(11, 3, 13, 5, "pie_seta", 3)                      # la vela en el casco
    l.px(12, 2, "pecho", 3); l.px(12, 1, "punto"); l.px(11, 2, "pajaro", 3)
    l.ovalo(4.5, 21, 2.4, 2.6, "rosa")                        # manos enormes de cavar
    l.ovalo(19.5, 21, 2.4, 2.6, "rosa")
    for x in (3, 5):
        l.px(x, 23, "rosa", 3)
    for x in (19, 21):
        l.px(x, 23, "rosa", 3)
    l.rect(8, 29, 10, 30, "rosa", 1); l.rect(14, 29, 16, 30, "rosa", 1)   # pies
    # detalle: más destello en las gafas y hollín de mina en la cara
    l.px(14, 13, "brillo"); l.px(9, 13, "brillo")
    l.px(7, 15, "hollin"); l.px(17, 16, "hollin")
    return l


def fuko_a_tientas(paso):
    """Fuko andando de lado (hacia la derecha), a tientas: los brazos estirados por delante y la nariz arriba.
    paso 0-3: 0 y 2 con las piernas abiertas (una y otra), 1 y 3 al juntarlas (sube un píxel y mueve las manos)."""
    l = Lienzo()
    b = -1 if paso % 2 else 0                                 # el bote
    atras, delante = ((7, 14), (10, 11), (14, 7), (11, 10))[paso]
    l.rect(atras, 29, atras + 2, 30, "rosa", 0)               # el pie de atrás, en sombra
    l.ovalo(11, 22 + b, 6.6, 7.6, "topo")                     # cuerpo
    l.ovalo(14, 24 + b, 2.6, 4, "topo", plano=True)          # barriga
    l.rect(5, 23 + b, 17, 24 + b, "delantal", 1)             # cinturón
    l.rect(6, 25 + b, 8, 27 + b, "delantal", 2); l.px(6, 25 + b, "delantal", 3)      # la bolsa, detrás
    l.px(4, 26 + b, "topo", 2); l.px(3, 25 + b, "topo", 2)  # el rabito
    l.rect(delante, 29, delante + 2, 30, "rosa", 1); l.px(delante + 2, 29, "rosa", 3)
    l.ovalo(12.5, 13.5 + b, 5.8, 5, "topo")                   # cabeza
    l.px(18, 14 + b, "rosa", 2); l.px(19, 13 + b, "rosa", 3); l.px(19, 14 + b, "rosa", 2)       # el hocico en estrella
    l.px(19, 15 + b, "rosa", 1); l.px(18, 15 + b, "rosa", 1); l.px(20, 14 + b, "nariz"); l.px(20, 12 + b, "rosa", 2)
    l.rect(14, 12 + b, 16, 14 + b, "pecho_g", 3)             # la gafa de este lado, y la patilla
    for (x, y) in ((14, 12), (16, 12), (14, 14), (16, 14), (13, 13), (12, 13), (11, 13)):
        l.px(x, y + b, "metal", 2)
    l.px(15, 13 + b, "ojo"); l.px(14, 13 + b, "brillo")
    l.rect(6, 8 + b, 19, 10 + b, "cobre", 2); l.rect(6, 8 + b, 19, 8 + b, "cobre", 3)     # el casco
    l.rect(8, 6 + b, 16, 7 + b, "cobre", 2); l.rect(9, 5 + b, 15, 5 + b, "cobre", 3)
    l.rect(6, 10 + b, 20, 10 + b, "cobre", 1)
    l.rect(11, 3 + b, 13, 5 + b, "pie_seta", 3)              # la vela: la llama se queda atrás al andar
    l.px(11, 2 + b, "pecho", 3); l.px(11 if paso % 2 else 10, 1 + b, "punto"); l.px(10, 2 + b, "pajaro", 3)
    m = (0, -1, 0, 1)[paso]                                   # los brazos: una mano sube cuando la otra baja
    l.rect(16, 19 + b - m, 21, 20 + b - m, "topo", 1)        # (la de atrás, en sombra)
    l.rect(21, 18 + b - m, 22, 20 + b - m, "rosa", 1); l.px(22, 18 + b - m, "rosa", 2)
    l.rect(12, 22 + b + m, 18, 23 + b + m, "topo", 3)
    l.ovalo(20.5, 23.2 + b + m, 2.4, 2.2, "rosa")
    l.px(22, 22 + b + m, "rosa", 3); l.px(22, 24 + b + m, "rosa", 3)
    return l


def fuko_escucha():
    """Fuko se para a oír: una mano detrás de la oreja y la cabeza torcida."""
    l = fuko()
    for y in range(18, 25):
        for x in range(17, 24):
            if l.m[y][x] and l.m[y][x][0] == "rosa":
                l.m[y][x] = None
    for y in range(0, 20):                                    # la cabeza se inclina hacia la mano
        l.m[y] = [None] + l.m[y][:-1]
    l.rect(18, 17, 20, 21, "topo", 1)
    l.ovalo(20.5, 14.5, 2.4, 2.8, "rosa")
    l.px(21, 13, "rosa", 3); l.px(20, 17, "rosa", 1)
    return l


def fuko_susto():
    """Fuko da un bote: las manos en alto y el casco por los aires."""
    base = fuko()
    l = Lienzo()
    for y in range(11, 32):
        for x in range(24):
            c = base.m[y][x]
            if c and not (c[0] == "rosa" and 18 <= y < 25 and (x < 8 or x > 16)):
                l.m[y][x] = c
    l.rect(8, 9, 16, 11, "topo", 2); l.rect(9, 8, 15, 8, "topo", 3)      # la coronilla, que nunca se le ve
    l.px(11, 7, "topo", 3); l.px(13, 7, "topo", 3)
    for y in range(1, 11):                                    # el casco, cinco píxeles más arriba (sin la vela)
        for x in range(24):
            if base.m[y][x] and base.m[y][x][0] == "cobre" and y - 5 >= 0:
                l.m[y - 5][x] = base.m[y][x]
    for lado in (0, 1):
        x = 3.5 if lado == 0 else 20.5
        l.rect(4 if lado == 0 else 18, 15, 5 if lado == 0 else 19, 20, "topo", 1)
        l.ovalo(x, 12.5, 2.4, 2.6, "rosa")
        l.px(int(x) - 1, 10, "rosa", 3); l.px(int(x) + 1, 10, "rosa", 3)
    l.rect(11, 19, 13, 20, "nariz")                           # la boca abierta
    return l


def sungura():
    """SUNGURA: liebre guardasemillas de la Senda de los Surcos. Orejas larguísimas (una doblada), pelo pardo
    dorado con la barriga clara, delantal de saco con bolsillos llenos de semillas, un pañuelo verde al cuello
    y una mazorca bajo el brazo."""
    l = Lienzo()
    for (x0, inclina) in ((9, 0), (14, 1)):                   # las orejas (la derecha, doblada en la punta)
        for y in range(1, 10):
            dx = 0 if not inclina or y > 3 else (3 - y)
            l.px(x0 + dx, y, "liebre", 2); l.px(x0 + dx + 1, y, "liebre", 2 if y % 3 else 3)
            if 2 < y < 9:
                l.px(x0 + dx + (1 if x0 < 12 else 0), y, "rubor", 0)
        l.px(x0 + (3 if inclina else 0), 1, "liebre", 3)
    l.ovalo(12, 23, 6.6, 7.4, "liebre")                       # cuerpo
    l.ovalo(12, 24.5, 3.4, 4.6, "hocico", plano=True)         # barriga clara
    l.rect(7, 21, 17, 28, "delantal", 1)                     # delantal de saco
    l.rect(8, 21, 16, 27, "pie_seta", 1)
    for x in (9, 14):                                         # bolsillos con semillas asomando
        l.rect(x, 24, x + 1, 26, "pie_seta", 0)
        l.px(x, 23, "maiz", 3); l.px(x + 1, 23, "musgo", 3)
    l.ovalo(12, 14, 5.4, 4.8, "liebre")                       # cabeza
    l.ovalo(12, 16.2, 2.6, 1.8, "hocico", plano=True)         # morro claro
    l.px(12, 15, "rubor"); l.px(11, 15, "rubor")              # naricilla rosa
    l.px(11, 17, "nariz"); l.px(12, 17, "nariz")              # boquita
    ojos(l, 12, 8, 14, alto=2)
    l.px(7, 15, "rubor"); l.px(17, 15, "rubor")
    l.rect(8, 18, 16, 19, "musgo", 2); l.px(15, 20, "musgo", 2); l.px(16, 20, "musgo", 1)   # pañuelo verde
    l.ovalo(5, 23, 1.6, 2.6, "liebre")                        # brazos
    l.ovalo(19, 22.5, 1.6, 2.4, "liebre")
    for y in range(18, 27):                                   # la mazorca bajo el brazo
        l.px(20, y, "maiz", 3 if y % 2 else 2); l.px(21, y, "maiz", 2 if y % 2 else 1)
    l.px(20, 17, "musgo", 3); l.px(21, 16, "musgo", 2); l.px(19, 17, "musgo", 2)
    l.ovalo(9, 30, 2.4, 1.2, "liebre"); l.ovalo(15, 30, 2.4, 1.2, "liebre")   # patas largas
    l.px(18, 28, "hocico", 3); l.px(19, 29, "hocico", 3)      # el rabito blanco
    # detalle: unas flores en el bolsillo
    l.px(14, 22, "flor", 3); l.px(15, 22, "flor", 2)
    return l


def sungura_corre(paso):
    """Sungura de lado (hacia la derecha), a brincos por el bancal: 0 recogida para saltar · 1 estirada en el aire ·
    2 cae sobre las manos · 3 sentada, muy tiesa, con las orejas arriba · 4 brinca de alegría con los brazos en alto ·
    5 agachada, tapándose los ojos con las orejas."""
    l = Lienzo()

    def oreja(x, y, dx, dy, largo, tono):
        for i in range(largo):
            a, b = round(x + dx * i), round(y + dy * i)
            l.px(a, b, "liebre", tono); l.px(a + 1, b, "liebre", tono if i < largo - 1 else 3)
            if 1 < i < largo - 1 and tono > 1:
                l.px(a + 1, b, "rubor", 0)

    # cuerpo (x, y, ancho, alto), cabeza y orejas (hacia dónde van) de cada postura
    cx, cy, rx, ry, hx, hy, ox, oy = {
        0: (9.5, 23.5, 6.2, 5.4, 15, 17.5, -0.55, -0.85), 1: (10.5, 19.5, 7.6, 4.0, 18, 14.5, -1.0, -0.3),
        2: (10, 21.5, 6.6, 4.8, 16.5, 19.5, -0.8, -0.65), 3: (10.5, 23, 5.4, 6.4, 13, 13.5, 0.05, -1.0),
        4: (11, 20.5, 5.0, 6.2, 12.5, 11.5, -0.3, -0.95), 5: (11, 25.5, 6.6, 4.6, 14.5, 23, 0.0, 0.0)}[paso]
    if paso == 1:                                             # las patas: estiradas, atrás y delante
        l.rect(0, 22, 5, 23, "liebre", 1); l.rect(0, 23, 3, 24, "liebre", 2); l.rect(16, 21, 22, 21, "liebre", 1); l.rect(17, 20, 23, 20, "liebre", 2)
    elif paso == 2:
        l.rect(3, 26, 9, 27, "liebre", 1); l.rect(7, 28, 12, 28, "liebre", 2); l.rect(15, 24, 16, 30, "liebre", 1); l.rect(17, 23, 18, 30, "liebre", 2)
    elif paso == 4:
        l.rect(7, 26, 9, 28, "liebre", 1); l.rect(12, 26, 14, 28, "liebre", 2); l.rect(8, 29, 11, 29, "liebre", 2); l.rect(13, 29, 17, 29, "liebre", 3)
        for i in range(5):
            l.rect(4 - i // 2, 17 - i, 5 - i // 2, 17 - i, "liebre", 2); l.rect(17 + i // 2, 17 - i, 18 + i // 2, 17 - i, "liebre", 3)
    else:
        l.rect(5, 28, 9, 30, "liebre", 1); l.rect(6, 30, 14, 30, "liebre", 2)
        if paso != 5:
            l.rect(14, 24, 15, 29, "liebre", 2); l.rect(14, 30, 17, 30, "liebre", 3)
    if paso not in (3, 4, 5):
        oreja(hx - 1, hy - 3, ox * 0.9, oy * 1.05, 8, 1)      # la oreja de detrás
    elif paso != 5:
        oreja(hx + 1, hy - 3, ox + 0.3, oy, 8, 1)
    l.ovalo(cx, cy, rx, ry, "liebre")
    l.ovalo(cx + 1.5, cy + 1.6, rx * 0.6, ry * 0.55, "pie_seta", plano=True)   # el delantal de saco
    l.px(int(cx) + 1, int(cy) + 1, "maiz", 3); l.px(int(cx) + 3, int(cy) + 1, "musgo", 3); l.px(int(cx) + 2, int(cy) + 2, "pie_seta", 0)
    rabo = (int(cx - rx), int(cy - 1))
    l.rect(rabo[0] - 1, rabo[1], rabo[0], rabo[1] + 1, "hocico", 3)
    if paso != 1:
        l.ovalo(cx - 1.6, cy + 2.2, 3.0, 2.8, "liebre")       # el muslo
    l.ovalo(hx, hy, 4.0, 3.5, "liebre")                       # cabeza
    l.ovalo(hx + 2.2, hy + 1.2, 1.9, 1.5, "hocico", plano=True)
    l.px(int(hx) + 4, int(hy), "rubor")
    if paso == 5:                                             # las orejas, delante de los ojos
        for y in range(7):
            l.rect(11, 20 + y, 14, 20 + y, "liebre", 1); l.rect(15, 20 + y, 18, 20 + y, "liebre", 1)
            l.rect(12, 19 + y, 13, 19 + y, "liebre", 3); l.rect(16, 19 + y, 17, 19 + y, "liebre", 3)
        l.rect(12, 21, 12, 24, "rubor", 0); l.rect(16, 21, 16, 24, "rubor", 0)
        return l
    l.rect(int(hx) + 1, int(hy) - 1, int(hx) + 1, int(hy), "ojo"); l.px(int(hx) + 1, int(hy) - 1, "brillo")
    if paso == 4:
        l.rect(int(hx) + 3, int(hy) + 2, int(hx) + 4, int(hy) + 2, "nariz")
    oreja(hx - 1, hy - 3, ox, oy, 9 if paso != 4 else 8, 2)
    # el pañuelo verde, con la punta al viento
    px, py = int((cx + hx) / 2 + 1), int((cy + hy) / 2 + (0 if paso in (3, 4) else 1))
    l.rect(px - 2, py, px + 1, py + 1, "musgo", 2); l.px(px - 3, py + (1 if paso != 1 else -1), "musgo", 3); l.px(px - 4, py + (2 if paso != 1 else -1), "musgo", 1)
    return l


def mbuzi():
    """MBUZI: cabra montés pastora de la Cañada del Eco, mayor y tranquila. Pelo blanco con manchas grises, cuernos
    gruesos que se curvan hacia atrás y hacia fuera, barba larga, ojos entornados con cejas blancas, orejas caídas
    a los lados, pañuelo rojo al cuello y un cayado de pastora con la punta curva."""
    l = Lienzo()
    for y in range(5, 31):                                    # el cayado, apoyado a su derecha
        l.px(21, y, "concha", 2 if y % 4 else 3)
    for (x, y) in ((21, 4), (20, 3), (19, 3), (18, 4), (18, 5)):   # la punta curva
        l.px(x, y, "concha", 3 if y == 3 else 2)
    l.ovalo(11.5, 23.5, 6.2, 7.0, "cabra")                    # cuerpo
    for (x, y) in ((7, 21), (7, 22), (8, 22), (15, 25), (16, 26), (15, 26), (9, 28), (10, 28)):   # manchas grises
        l.px(x, y, "gris_c", 2)
    # los cuernos: gruesos en la base, suben y se curvan hacia atrás y hacia fuera (con anillos)
    for lado in (-1, 1):
        base = 9 if lado < 0 else 14
        tramo = ((0, 8), (0, 7), (0, 6), (lado, 5), (lado * 2, 4), (lado * 3, 4), (lado * 4, 5), (lado * 4, 6))
        for k, (dx, dy) in enumerate(tramo):
            l.px(base + dx, dy, "cuerno", 3 if k % 2 == 0 else 2)
            if k < 4:
                l.px(base + dx - lado, dy, "cuerno", 1 if k % 2 else 2)   # la base, de dos píxeles
    l.ovalo(11.5, 12.5, 4.4, 4.0, "cabra")                    # cabeza
    l.ovalo(11.5, 16, 2.5, 2.8, "cabra")                      # el hocico largo de cabra
    l.ovalo(11.5, 16.8, 1.8, 1.5, "pie_seta", plano=True)     # morro claro
    l.px(10, 16, "nariz"); l.px(13, 16, "nariz")              # los agujeros de la nariz
    l.px(11, 18, "gris_c", 1); l.px(12, 18, "gris_c", 1)      # la boca, tranquila
    for (x0, x1, y) in ((5, 7, 12), (16, 18, 12)):            # orejas caídas a los lados, con el dentro gris
        for x in range(x0, x1 + 1):
            l.px(x, y, "cabra", 2)
            l.px(x, y + 1, "gris_c", 2 if x != (x0 if x0 < 10 else x1) else 3)
    for x in (8, 13):                                         # ojos entornados, con ceja blanca encima
        l.px(x, 11, "cabra", 3); l.px(x + 1, 11, "cabra", 3)
        l.px(x, 12, "ojo"); l.px(x + 1, 12, "ojo")
        l.px(x, 13, "gris_c", 2); l.px(x + 1, 13, "gris_c", 2)
    l.rect(7, 19, 16, 20, "rojo", 2); l.rect(7, 19, 16, 19, "rojo", 3)   # el pañuelo rojo, anudado al lado
    l.px(15, 21, "rojo", 2); l.px(16, 21, "rojo", 1); l.px(16, 22, "rojo", 1)
    for y in range(19, 25):                                   # la barba larga, por encima del pañuelo
        for x in range(11, 13):
            l.px(x, y, "cabra", 3 if (x + y) % 2 else 2)
    l.px(11, 25, "cabra", 2)
    l.ovalo(5, 23, 1.6, 2.6, "cabra")                         # brazos (el derecho sujeta el cayado)
    l.ovalo(19.5, 20.5, 1.7, 2.0, "cabra")
    l.px(20, 21, "gris_c", 1)
    for x in (8, 15):                                         # pezuñas
        l.rect(x - 1, 29, x + 1, 30, "gris_c", 1); l.px(x, 30, "nariz")
    # detalle: un cencerro de latón colgado del pañuelo
    l.px(9, 21, "laton", 3); l.px(9, 22, "laton", 2); l.px(8, 22, "laton", 1); l.px(10, 22, "laton", 1)
    return l


def mdiria():
    """MDIRIA: martín pescador viejo del Lago Espejo. Cabeza grande, lomo turquesa, pecho naranja y garganta blanca,
    un pico larguísimo y oscuro, cejas blancas de viejo, una bufanda de lana amarilla y una red de pescar al hombro."""
    l = Lienzo()
    l.ovalo(12, 22, 6, 6.5, "escarabajo")                     # cuerpo
    l.ovalo(12.5, 23.5, 3.6, 4.6, "pajaro")                   # pecho naranja
    l.ovalo(6.5, 21.5, 2, 4.5, "escarabajo")                  # ala recogida
    for (x, y) in ((6, 19), (6, 21), (7, 23)):
        l.px(x, y, "escarabajo", 3)
    for x in range(4, 8):                                     # la cola, cortita
        l.px(x, 27, "escarabajo", 1)
    l.ovalo(11, 11, 5.5, 5, "escarabajo")                     # cabeza grande
    l.ovalo(10.5, 14.6, 2.6, 1.4, "pecho_g", plano=True)      # garganta blanca
    l.ovalo(8.5, 11.6, 1.6, 1.0, "pajaro", plano=True)        # la mejilla naranja
    l.px(12, 10, "ojo"); l.px(12, 11, "ojo"); l.px(11, 10, "brillo")
    for x in (10, 11, 12, 13):                                # cejas blancas, de viejo
        l.px(x, 8, "cana", 3 if x % 2 else 2)
    l.px(9, 7, "cana", 3)
    for x in range(16, 23):                                   # el pico, largo y oscuro
        l.px(x, 11, "metal", 1 if x > 19 else 2)
        if x < 21:
            l.px(x, 12, "metal", 0 if x > 18 else 1)
    l.rect(7, 16, 15, 17, "maiz", 2); l.rect(7, 16, 15, 16, "maiz", 3)   # bufanda de lana
    l.px(14, 18, "maiz", 2); l.px(14, 19, "maiz", 1)
    for y in range(17, 27):                                   # la red al hombro, con sus nudos
        for x in range(16, 21):
            if (x + y) % 2 == 0:
                l.px(x, y, "delantal", 2 if (x * y) % 3 else 3)
    l.px(17, 17, "seta", 2); l.px(19, 22, "seta", 2)          # flotadores rojos
    for x in (10, 14):                                        # patitas rojas
        l.px(x, 29, "seta", 2); l.px(x - 1, 30, "seta", 1); l.px(x + 1, 30, "seta", 1)
    return l


def bata():
    """BATA: el pato barquero del Embarcadero Junco. Viejo y orondo, de plumas blancas, con el pico ancho y las patas
    naranjas, una gorra de barquero azul con visera, un pañuelo rojo al cuello y la pértiga larga en el ala."""
    l = Lienzo()
    l.ovalo(12, 22, 7, 6.5, "cabra")                          # cuerpo orondo
    l.ovalo(11.5, 23.5, 4.2, 4.4, "pecho_g")                  # la pechuga
    l.ovalo(5.8, 21.5, 2.2, 4.4, "cabra")                     # ala recogida
    for (x, y) in ((5, 20), (5, 22), (6, 24)):
        l.px(x, y, "gris_c", 2)
    for x in range(17, 21):                                   # la cola, levantada
        l.px(x, 19 - (x - 17) // 2, "cabra", 2)
    l.ovalo(12, 11, 5, 4.8, "cabra")                          # cabeza
    ojos(l, 10, 10, 13, alto=2)
    for x in range(8, 16):                                    # el pico ancho y plano
        l.px(x, 14, "pico", 2 if 9 < x < 14 else 1)
        l.px(x, 15, "pico", 1)
    l.px(10, 14, "pico", 3); l.px(11, 14, "pico", 3)
    l.rect(7, 6, 17, 7, "bufanda", 1)                         # la gorra de barquero, con visera
    l.rect(8, 4, 16, 6, "bufanda", 2); l.rect(9, 4, 15, 4, "bufanda", 3)
    l.rect(6, 7, 11, 7, "bufanda", 0)
    l.px(12, 5, "maiz", 3)                                    # el ancla bordada
    l.rect(8, 16, 16, 17, "rojo", 3); l.rect(8, 17, 16, 17, "rojo", 2)   # el pañuelo
    l.px(15, 18, "rojo", 2); l.px(16, 19, "rojo", 1)
    for y in range(3, 31):                                    # la pértiga, larga
        l.px(20 + (1 if y < 12 else 0), y, "concha", 2 if y % 5 else 3)
    l.px(19, 21, "cabra", 3); l.px(19, 22, "cabra", 2)        # el ala que la sujeta
    for x in (9, 15):                                         # patas naranjas, palmeadas
        l.px(x, 29, "pico", 2); l.px(x - 1, 30, "pico", 1); l.px(x, 30, "pico", 2); l.px(x + 1, 30, "pico", 1)
    return l


def kasia():
    """KASIA: nutria barquera de la Orilla de Juncos. Risueña y charlatana: pelo pardo brillante, barriga y morro
    claros, orejitas redondas, bigotes, un sombrero de paja con una cinta azul y un remo al hombro."""
    l = Lienzo()
    for y in range(4, 29):                                    # el remo al hombro (la pala arriba)
        l.px(19, y, "concha", 2 if y % 4 else 3)
    l.ovalo(19.5, 4.5, 1.6, 3.2, "concha")
    l.px(19, 3, "concha", 3)
    l.ovalo(12, 22, 6.2, 7.5, "pelo")                         # cuerpo, alargado
    l.ovalo(12, 23.5, 3.4, 5, "hocico", plano=True)           # barriga clara
    l.ovalo(5, 22, 1.6, 2.6, "pelo")                          # brazos (el derecho, sujetando el remo)
    l.ovalo(18, 19, 1.8, 2.0, "pelo")
    for (x, y) in ((3, 28), (2, 29), (2, 30), (3, 30)):        # la cola, gruesa
        l.px(x, y, "pelo", 2)
    l.ovalo(12, 12.5, 5.2, 4.6, "pelo")                       # cabeza
    l.ovalo(12, 15, 3.0, 2.0, "hocico", plano=True)           # morro claro
    l.px(11, 14, "nariz"); l.px(12, 14, "nariz"); l.px(13, 14, "nariz")
    l.px(12, 16, "rubor")                                      # la sonrisa
    ojos(l, 11, 8, 14, alto=2)
    for (x0, lado) in ((7, -1), (16, 1)):                     # bigotes
        for k in range(3):
            l.px(x0 + lado * k, 15 + (k % 2), "cana", 3)
    l.px(7, 9, "pelo", 1); l.px(17, 9, "pelo", 1)             # orejitas redondas
    l.rect(6, 6, 18, 7, "paja", 2); l.rect(6, 6, 18, 6, "paja", 3)   # el sombrero de paja
    l.rect(8, 3, 16, 5, "paja", 2); l.rect(8, 3, 16, 3, "paja", 3)
    l.rect(8, 5, 16, 5, "bufanda", 2)                         # la cinta azul
    for x in (9, 15):                                         # patas
        l.rect(x - 1, 29, x + 1, 30, "pelo", 1)
    # detalle: un pez asomando del bolsillo y una flor en el sombrero
    l.px(10, 25, "azul", 3); l.px(10, 26, "azul", 2); l.px(9, 25, "azul", 2)
    l.px(15, 4, "flor", 3); l.px(16, 4, "flor", 2)
    return l


# --- Los fotogramas de cada aldeano (para que estén vivos) -----------------------------------------
# 0 quieto · 1 respira (todo lo de arriba baja un píxel; los pies, no) · 2 parpadea (los ojos se cierran) · 3 su gesto

def taa(blanco=False):
    """TAA: el armiño farolero de Sigilia, el que enciende los faroles del Paso de la Escarcha. Esbelto y de cuello
    largo, de pelo blanco con la punta de la cola negra, gafas redondas de latón, bufanda morada de escriba y la
    pértiga de farolero con su ganchito y una llamita en lo alto. EN BLANCO (blanco=True): la Tinta Quieta le ha
    borrado el nombre: todo pálido y sin color, los ojos vacíos y la llamita apagada."""
    l = Lienzo()
    for y in range(3, 31):                                    # la pértiga de farolero
        l.px(19, y, "laton", 2 if y % 6 else 3)
    l.px(20, 3, "laton", 2); l.px(21, 4, "laton", 2); l.px(21, 5, "laton", 1)       # el gancho
    l.px(18, 2, "brasa", 2); l.px(18, 1, "brasa", 3); l.px(17, 2, "brasa", 1)       # la llamita
    for (x, y) in ((3, 29), (2, 28), (2, 27), (3, 26), (4, 25), (5, 25)):            # la cola, larga, con la punta negra
        l.px(x, y, "armino", 2)
    for (x, y) in ((3, 29), (2, 28), (2, 27)):
        l.px(x, y, "tinta", 2)
    l.ovalo(11.5, 23, 4.3, 7.0, "armino")                     # el cuerpo, esbelto
    l.ovalo(11.5, 24.5, 2.2, 4.5, "hocico", plano=True)       # la tripa crema
    l.ovalo(7.5, 22, 1.4, 3.0, "armino")                      # el brazo de la izquierda
    l.ovalo(17.5, 19.5, 1.6, 2.0, "armino")                   # la mano que sujeta la pértiga
    l.ovalo(11.5, 15.5, 2.6, 2.8, "armino")                   # el cuello largo
    l.ovalo(11.5, 10, 5.0, 4.0, "armino")                     # la cabeza
    l.ovalo(11.5, 12.6, 2.4, 1.5, "hocico", plano=True)       # el morro claro
    l.px(11, 12, "rosa", 2); l.px(12, 12, "rosa", 2)          # la naricilla
    l.px(7, 6, "armino", 2); l.px(8, 5, "armino", 2); l.px(8, 6, "rosa", 1)       # orejas redondas
    l.px(15, 6, "armino", 2); l.px(14, 5, "armino", 2); l.px(14, 6, "rosa", 1)
    ojos(l, 9, 9, 14, alto=2)
    for x0 in (9, 14):                                        # las gafas redondas de latón: la montura, fina
        l.px(x0, 8, "laton", 3); l.px(x0 + 1, 8, "laton", 3)
        l.px(x0, 11, "laton", 1); l.px(x0 + 1, 11, "laton", 1)
    for y in (9, 10):
        l.px(8, y, "laton", 2); l.px(16, y, "laton", 2)
    for x in (11, 12, 13):                                    # el puente
        l.px(x, 9, "laton", 3 if x == 12 else 2)
    for (x0, lado) in ((8, -1), (15, 1)):                     # bigotes finos
        for k in range(2):
            l.px(x0 + lado * k, 12 + k, "cana", 3)
    l.rect(8, 16, 15, 17, "morado", 2); l.rect(8, 16, 15, 16, "morado", 3)          # la bufanda morada
    l.px(9, 18, "morado", 2); l.px(9, 19, "morado", 1); l.px(10, 20, "morado", 1)
    l.px(13, 17, "laton", 3)                                  # el broche de pluma
    for x in (9, 14):                                         # las patas
        l.rect(x - 1, 29, x + 1, 30, "armino", 1)
    if blanco:
        # la Tinta Quieta: todo pálido y sin color, los ojos vacíos, la llamita apagada
        for y in range(ALTO):
            for x in range(ANCHO):
                c = l.m[y][x]
                if c is None:
                    continue
                mat, t = c
                if mat == "brasa":
                    l.m[y][x] = None
                elif mat == "ojo":
                    l.m[y][x] = ("en_blanco", 0)
                elif mat == "brillo":
                    l.m[y][x] = ("en_blanco", 1)
                else:
                    l.m[y][x] = ("en_blanco", max(1, min(3, t + (1 if mat in ("tinta", "morado", "laton") else 0))))
    return l


def taa_blanco():
    return taa(True)


def mfereji(blanco=False):
    """MFEREJI: el armiño esclusista del Canal de Tinta, el que abría y cerraba las compuertas. Fornido para ser
    armiño, con un chubasquero de hule ocre abrochado con botones de hierro, botas altas de goma, una gorra de
    visera azul marino, el silbato de latón colgado del cuello y, al hombro, la LLAVE DE COMPUERTA: una manivela
    de hierro en T casi tan alta como él. Bajo la gorra asoma la bufanda morada de los escribas (todos lo son).
    EN BLANCO (blanco=True): pálido y sin color, los ojos vacíos y el silbato mudo."""
    l = Lienzo()
    for y in range(5, 30):                                    # la llave de compuerta: la barra...
        l.px(19, y, "metal", 2 if y % 5 else 1)
    for x in range(16, 23):                                   # ...el mango en T...
        l.px(x, 5, "metal", 3 if x in (16, 22) else 2)
        l.px(x, 6, "metal", 1)
    l.rect(18, 28, 20, 30, "metal", 1); l.px(19, 29, "hollin", 2)   # ...y la boca cuadrada que encaja en la rueda
    _armino_base(l)
    l.ovalo(11.5, 23.5, 5.0, 6.6, "delantal")                 # el chubasquero de hule, ancho
    l.ovalo(10.5, 21.0, 2.0, 2.6, "delantal")                 # (con brillo de hule arriba a la izquierda)
    for y in range(18, 29):                                   # la tira de botones
        l.px(11 if y % 2 else 12, y, "delantal", 1)
    for y in (19, 22, 25):
        l.px(12, y, "metal", 3)
    l.rect(7, 26, 16, 26, "delantal", 1)                      # el bajo del chubasquero
    l.ovalo(7.0, 22, 1.5, 3.2, "delantal")                    # la manga de la izquierda
    l.ovalo(17.5, 18.5, 1.7, 2.0, "armino")                   # la mano en la llave
    l.rect(16, 18, 17, 20, "delantal", 2)                     # (la manga, remangada)
    for x in (9, 14):                                         # las botas altas de goma
        l.rect(x - 1, 27, x + 1, 30, "hollin", 2)
        l.px(x - 1, 27, "hollin", 3)
    ojos(l, 9, 9, 14, alto=2)
    l.px(9, 8, "armino", 1); l.px(14, 8, "armino", 1)         # el ceño de quien mira el agua
    l.ovalo(11.5, 6.5, 5.0, 2.0, "azul")                      # la gorra de visera azul marino
    l.rect(7, 7, 16, 7, "azul", 1)                            # la visera
    l.px(11, 5, "laton", 3); l.px(12, 5, "laton", 2)          # la insignia de la esclusa
    l.rect(8, 16, 15, 16, "morado", 3)                        # la bufanda de escriba, asomando
    for y in range(16, 20):                                   # el cordón del silbato y el silbato
        l.px(14 - (y - 16) // 2, y, "laton", 1)
    l.px(13, 20, "laton", 3); l.px(12, 20, "laton", 2)
    if blanco:
        for y in range(ALTO):
            for x in range(ANCHO):
                c = l.m[y][x]
                if c is None:
                    continue
                mat, t = c
                if mat == "ojo":
                    l.m[y][x] = ("en_blanco", 0)
                elif mat == "brillo":
                    l.m[y][x] = ("en_blanco", 1)
                else:
                    l.m[y][x] = ("en_blanco", max(1, min(3, t + (1 if mat in ("tinta", "morado", "laton", "hollin", "azul") else 0))))
    return l


def mfereji_blanco():
    return mfereji(True)


def nyota(blanco=False):
    """NYOTA: la astrónoma armiño del Observatorio de la Aurora. Menuda, con un gorro de astrónoma alto y puntiagudo,
    azul noche con estrellas de latón y la punta doblada; una capa azul hasta los pies abrochada con un broche de
    estrella, las gafas redondas de latón subidas a la frente y, bajo el brazo, un catalejo de latón plegado.
    Bajo la capa asoma la bufanda morada de los escribas (todos lo son).
    EN BLANCO (blanco=True): pálida y sin color, los ojos vacíos, las estrellas del gorro apagadas."""
    l = Lienzo()
    _armino_base(l)
    l.ovalo(11.5, 23.5, 5.2, 6.8, "azul")                     # la capa azul, hasta los pies
    for y in range(18, 30):                                   # la abertura de la capa, por delante
        l.px(11, y, "azul", 0); l.px(12, y, "armino", 2 if y < 27 else 1)
    l.rect(7, 29, 16, 29, "azul", 1)                          # el bajo de la capa
    l.px(8, 27, "laton", 2); l.px(15, 25, "laton", 2); l.px(9, 22, "laton", 3)     # estrellitas bordadas
    l.rect(8, 16, 15, 17, "morado", 2)                        # la bufanda de escriba...
    l.rect(8, 16, 15, 16, "morado", 3)
    l.px(11, 18, "laton", 3); l.px(12, 18, "laton", 2); l.px(11, 19, "laton", 1)   # ...y el broche de estrella
    for x in range(15, 22):                                   # el catalejo plegado, bajo el brazo
        l.px(x, 22, "laton", 2 if x % 3 else 1)
        l.px(x, 21, "laton", 3)
    l.px(21, 21, "azul", 3); l.px(21, 22, "azul", 2)          # la lente
    l.ovalo(16.5, 20.5, 1.5, 1.8, "armino")                   # la mano que lo sujeta
    ojos(l, 10, 9, 14, alto=2)
    for x in (8, 9, 10, 13, 14, 15):                          # las gafas, subidas a la frente
        l.px(x, 8, "laton", 2)
    l.px(9, 8, "lente", 3); l.px(14, 8, "lente", 3); l.px(11, 8, "laton", 1); l.px(12, 8, "laton", 1)
    for y in range(0, 8):                                     # el gorro puntiagudo: ancho abajo, la punta doblada
        medio = max(0.6, (y - 0.5) * 0.72)
        for x in range(int(round(11.5 - medio)), int(round(11.5 + medio)) + 1):
            l.px(x + (2 if y < 2 else (1 if y < 4 else 0)), y, "azul", 3 if x < 11 else (2 if x < 13 else 1))
    l.rect(6, 7, 17, 7, "azul", 1)                            # el ala del gorro
    l.px(10, 5, "laton", 3); l.px(13, 3, "laton", 2); l.px(12, 6, "laton", 2); l.px(14, 1, "laton", 3)
    if blanco:
        for y in range(ALTO):
            for x in range(ANCHO):
                c = l.m[y][x]
                if c is None:
                    continue
                mat, t = c
                if mat == "ojo":
                    l.m[y][x] = ("en_blanco", 0)
                elif mat == "brillo":
                    l.m[y][x] = ("en_blanco", 1)
                else:
                    l.m[y][x] = ("en_blanco", max(1, min(3, t + (1 if mat in ("tinta", "morado", "laton", "azul", "lente") else 0))))
    return l


def nyota_blanco():
    return nyota(True)


def _daman_base(l):
    """El cuerpo de un damán de roca de Asterhaul (sin ropa): rechoncho, sin cola, cabeza ancha y orejas redondas."""
    l.ovalo(11.5, 23.5, 5.6, 6.6, "daman")
    l.ovalo(11.5, 25.0, 3.0, 4.2, "hocico", plano=True)
    l.ovalo(6.0, 22.5, 1.6, 2.8, "daman")
    l.ovalo(11.5, 11.5, 5.8, 4.8, "daman")
    l.ovalo(11.5, 14.2, 3.0, 1.8, "hocico", plano=True)
    l.px(11, 13, "nariz"); l.px(12, 13, "nariz")
    for (x, y) in ((6, 7), (7, 6), (7, 7), (16, 6), (16, 7), (17, 7)):
        l.px(x, y, "daman", 2)
    l.px(7, 7, "rosa", 1); l.px(16, 7, "rosa", 1)
    for x in (9, 14):
        l.rect(x - 1, 29, x + 1, 30, "daman", 1)


def mwamba(gris=False):
    """MWAMBA: el viejo cantero del Desfiladero del Meteorito, un damán de roca. Rechoncho, con las cejas blancas
    muy pobladas, un mandil de cuero con el cincel en el bolsillo, un pañuelo rojo al cuello y, apoyada en el
    hombro, una maza de cantero de cabeza de piedra casi tan alta como él.
    EN GRIS (gris=True): cubierto de polvo gris, sin color, los ojos apagados."""
    l = Lienzo()
    for y in range(9, 30):                                    # la maza: el mango...
        l.px(19, y, "concha", 2 if y % 4 else 1)
    l.rect(16, 4, 22, 9, "metal", 2)                          # ...y la cabeza de piedra
    l.rect(16, 4, 22, 4, "metal", 3); l.rect(16, 9, 22, 9, "metal", 1)
    l.px(16, 5, "metal", 3); l.px(22, 8, "metal", 0)
    _daman_base(l)
    l.ovalo(11.5, 24.5, 4.4, 5.2, "delantal")                 # el mandil de cuero
    l.rect(8, 19, 15, 19, "delantal", 1)
    l.px(9, 17, "delantal", 1); l.px(14, 17, "delantal", 1); l.px(9, 18, "delantal", 2); l.px(14, 18, "delantal", 2)   # los tirantes
    l.rect(9, 24, 11, 26, "delantal", 1)                      # el bolsillo...
    l.px(10, 22, "metal", 3); l.px(10, 23, "metal", 2)        # ...con el cincel asomando
    l.rect(8, 16, 15, 16, "rojo", 3)                          # el pañuelo rojo
    l.px(12, 17, "rojo", 2); l.px(13, 18, "rojo", 2)
    l.ovalo(17.5, 19.0, 1.7, 2.0, "daman")                    # la mano en la maza
    ojos(l, 10, 9, 14, alto=2)
    for x in (8, 9, 10, 13, 14, 15):                          # las cejas blancas, pobladas
        l.px(x, 9, "cana", 3)
    l.px(8, 8, "cana", 2); l.px(15, 8, "cana", 2)
    l.px(9, 15, "cana", 2); l.px(14, 15, "cana", 2)           # los bigotes
    if gris:
        for y in range(ALTO):
            for x in range(ANCHO):
                c = l.m[y][x]
                if c is None:
                    continue
                mat, t = c
                if mat in ("ojo", "nariz"):
                    l.m[y][x] = ("polvo", 0)
                elif mat == "brillo":
                    l.m[y][x] = ("polvo", 1)
                else:
                    l.m[y][x] = ("polvo", max(1, min(3, t + (1 if mat in ("concha", "delantal", "rojo") else 0))))
    return l


def mwamba_gris():
    return mwamba(True)


def mwanga():
    """MWANGA: el viejo farolillero de los zorros fénec (mbweha) del Valle del Ocaso. Orejas altísimas que oyen
    pasar el tiempo, unas gafas de latón subidas a la frente, una bufanda coral, la túnica malva hasta los pies y,
    en la mano, la vara con el farol de ámbar que encendió antes de que pararan el sol."""
    l = Lienzo()
    for y in range(6, 30):                                    # la vara...
        l.px(19, y, "concha", 2 if y % 4 else 1)
    l.rect(20, 6, 21, 6, "concha", 2)                         # ...su gancho...
    l.rect(20, 7, 22, 12, "laton", 1)                         # ...y el farol colgado
    l.rect(21, 8, 21, 11, "ambar_f", 3); l.px(20, 9, "ambar_f", 2); l.px(22, 10, "ambar_f", 2)
    l.rect(20, 7, 22, 7, "laton", 3)
    def oreja(tri, mat):                                       # un triángulo relleno
        (ax, ay), (bx, by), (cx, cy) = tri
        for y in range(ALTO):
            for x in range(ANCHO):
                px_, py_ = x + 0.5, y + 0.5
                d1 = (px_ - bx) * (ay - by) - (ax - bx) * (py_ - by)
                d2 = (px_ - cx) * (by - cy) - (bx - cx) * (py_ - cy)
                d3 = (px_ - ax) * (cy - ay) - (cx - ax) * (py_ - ay)
                if not ((d1 < 0 or d2 < 0 or d3 < 0) and (d1 > 0 or d2 > 0 or d3 > 0)):
                    l.px(x, y, mat, 2)
    for lado in (0, 1):                                       # las orejas, enormes y abiertas hacia fuera
        f = (lambda x: x) if lado == 0 else (lambda x: 24 - x)
        oreja(((f(6.5), 10.0), (f(0.5), 0.5), (f(11.0), 7.5)), "fenec")
        oreja(((f(7.0), 8.5), (f(2.5), 2.5), (f(9.5), 7.0)), "oreja_i")
    l.ovalo(11.5, 23.0, 5.2, 7.0, "malva")                    # la túnica hasta los pies
    l.rect(8, 28, 15, 29, "malva", 1)
    l.ovalo(11.5, 11.0, 5.2, 4.4, "fenec")                    # la cabeza
    l.ovalo(11.5, 13.6, 2.8, 1.8, "hocico", plano=True)
    l.px(11, 12, "nariz"); l.px(12, 12, "nariz")
    l.rect(7, 7, 16, 7, "laton", 2)                           # las gafas de latón, en la frente
    l.ovalo(9.0, 7.5, 1.4, 1.2, "ambar_f"); l.ovalo(14.0, 7.5, 1.4, 1.2, "ambar_f")
    ojos(l, 10, 9, 14, alto=2)
    for x in (8, 9, 14, 15):                                  # las cejas blancas de viejo
        l.px(x, 9, "cana", 3)
    l.rect(7, 16, 16, 17, "coral", 2)                         # la bufanda coral...
    l.rect(13, 18, 14, 21, "coral", 1)                        # ...con su punta colgando
    l.px(13, 22, "coral", 1)
    l.ovalo(17.5, 18.5, 1.7, 1.9, "fenec")                    # la mano en la vara
    l.ovalo(4.5, 26.0, 2.6, 2.0, "fenec")                     # la cola asomando...
    l.px(3, 26, "cana", 3); l.px(2, 26, "cana", 2)            # ...con la punta clara
    l.rect(9, 30, 10, 30, "fenec", 1); l.rect(13, 30, 14, 30, "fenec", 1)
    return l


def _mbweha_base(l, ropa, cansado=False, joven=False):
    """El cuerpo de un zorro fénec (mbweha) del Valle del Ocaso, con su ropa (un material) hasta los pies. Cansado: las
    orejas caídas hacia los lados y ojeras moradas (no duerme desde que se paró el sol). Joven: más pequeño."""
    def tri(p, mat):
        (ax, ay), (bx, by), (cx, cy) = p
        for y in range(ALTO):
            for x in range(ANCHO):
                px_, py_ = x + 0.5, y + 0.5
                d1 = (px_ - bx) * (ay - by) - (ax - bx) * (py_ - by)
                d2 = (px_ - cx) * (by - cy) - (bx - cx) * (py_ - cy)
                d3 = (px_ - ax) * (cy - ay) - (cx - ax) * (py_ - ay)
                if not ((d1 < 0 or d2 < 0 or d3 < 0) and (d1 > 0 or d2 > 0 or d3 > 0)):
                    l.px(x, y, mat, 2)
    cab = 12.5 if joven else 11.0
    punta = (0.5, 7.0) if cansado else (1.0, 1.5 if not joven else 3.5)
    for lado in (0, 1):
        f = (lambda x: x) if lado == 0 else (lambda x: 24 - x)
        tri(((f(7.0), cab - 0.5), (f(punta[0]), punta[1]), (f(11.0), cab - 3.5)), "fenec")
        tri(((f(7.5), cab - 1.5), (f(punta[0] + 2.0), punta[1] + 1.8), (f(9.8), cab - 3.5)), "oreja_i")
    alto_cuerpo = 5.5 if joven else 7.0
    l.ovalo(11.5, 30 - alto_cuerpo, 4.6 if joven else 5.2, alto_cuerpo, ropa)
    l.rect(8, 28, 15, 29, ropa, 1)
    l.ovalo(11.5, cab, 4.8 if joven else 5.2, 4.2, "fenec")
    l.ovalo(11.5, cab + 2.6, 2.6, 1.7, "hocico", plano=True)
    l.px(11, int(cab + 1), "nariz"); l.px(12, int(cab + 1), "nariz")
    ojos(l, int(cab - 1), 9, 14, alto=1 if cansado else 2)
    if cansado:
        for x in (8, 9, 14, 15):
            l.px(x, int(cab), "malva", 3)
    l.ovalo(4.5, 26.0, 2.4, 1.8, "fenec")
    l.px(3, 26, "cana", 3)
    l.rect(9, 30, 10, 30, "fenec", 1); l.rect(13, 30, 14, 30, "fenec", 1)


def kibatari():
    """KIBATARI: el aprendiz de Mwanga, en Jioni. Joven, con una capa corta del color del crepúsculo y una linterna
    de mano atada a la cintura. Nunca ha visto la noche."""
    l = Lienzo()
    _mbweha_base(l, "malva", joven=True)
    l.rect(7, 19, 16, 20, "coral", 3)                         # la capa corta, coral por dentro
    l.rect(6, 21, 7, 25, "coral", 2); l.rect(16, 21, 17, 25, "coral", 2)
    l.rect(13, 24, 15, 27, "laton", 2)                        # la linterna de la cintura...
    l.px(14, 25, "ambar_f", 3); l.px(14, 26, "ambar_f", 2)    # ...apagada a medias
    return l


def _triangulo(l, a, b, c, mat, tono=2):
    for y in range(ALTO):
        for x in range(ANCHO):
            p = (x + 0.5, y + 0.5)
            d = [(p[0] - v[0]) * (u[1] - v[1]) - (u[0] - v[0]) * (p[1] - v[1]) for u, v in ((a, b), (b, c), (c, a))]
            if not (min(d) < 0 < max(d)):
                l.px(x, y, mat, tono)


def _cabeza_fenec(l, cx, cy, cansado, rx=5.0, ry=4.0, oreja=9.0, abre=5.5, pelo="fenec"):
    """La cabeza de un fénec: orejas enormes (tiesas, o caídas a los lados si no duerme), hocico claro, mejillas"""
    for s in (-1, 1):
        punta = (cx + s * (rx + 2.2 + oreja * 0.42), cy + 5.2) if cansado else (cx + s * abre, cy - ry - oreja + 2.5)
        dentro = (cx + s * (rx + 0.8 + oreja * 0.42), cy + 3.8) if cansado else (cx + s * (abre - 0.6), cy - ry - oreja + 5.0)
        _triangulo(l, (cx + s * (rx - 1.0), cy + 2.2) if cansado else (cx + s * (rx + 0.2), cy + 0.6), punta, (cx + s * 1.2, cy - ry + 0.4), pelo, 2 if s < 0 else 1)
        _triangulo(l, (cx + s * (rx - 0.8), cy - 0.6), dentro, (cx + s * 2.6, cy - ry + 0.8), "oreja_i", 2)
    l.ovalo(cx, cy, rx, ry, pelo)
    l.ovalo(cx, cy + 2.2, 2.8, 1.8, "hocico", plano=True)
    x = int(cx)
    l.px(x - 1, int(cy + 1), "nariz"); l.px(x, int(cy + 1), "nariz")
    ojos(l, int(cy - 1), x - 4, x + 2, alto=1 if cansado else 2)
    for q in (x - 4, x - 3, x + 2, x + 3):
        if cansado:
            l.px(q, int(cy), "malva", 3)                            # las ojeras
    if not cansado:
        l.px(x - 5, int(cy + 1), "rubor"); l.px(x + 4, int(cy + 1), "rubor")


def _pies_fenec(l, x1, x2):
    for x in (x1, x2):
        l.rect(x, 30, x + 2, 30, "fenec", 2); l.px(x, 30, "fenec", 1)


def _cola_fenec(l, cx, cy):
    l.ovalo(cx, cy, 2.6, 2.1, "fenec"); l.px(int(cx) - 2, int(cy), "cana", 3); l.px(int(cx) - 1, int(cy) + 1, "cana", 2)


def _kesho(l, cansado):
    """KESHO, quien amasa: corpulento, gorro de panadero, delantal blanco con harina y la hogaza entre las manos"""
    _cola_fenec(l, 3.4, 26.5)
    l.ovalo(12, 23.5, 8.2, 7.0, "delantal")
    l.ovalo(12, 24.5, 6.0, 6.0, "panuelo", recorte=lambda x, y: y >= 19)      # el delantal
    l.px(8, 18, "panuelo", 2); l.px(15, 18, "panuelo", 2)
    l.rect(7, 25, 16, 25, "panuelo", 1)
    _cabeza_fenec(l, 12, 12.5, cansado, rx=5.6, ry=4.4, oreja=6.0, abre=8.0)
    l.ovalo(12, 4.5, 5.0, 3.0, "cana"); l.rect(8, 7, 15, 8, "cana", 2); l.px(9, 8, "cana", 1); l.px(12, 8, "cana", 1); l.px(14, 8, "cana", 1)
    l.ovalo(5.0, 21.5, 2.2, 2.6, "fenec"); l.ovalo(19.0, 21.5, 2.2, 2.6, "fenec")     # los brazos, remangados
    l.ovalo(12, 22.0, 5.2, 2.4, "pecho"); l.px(9, 21, "pecho", 3); l.px(12, 22, "pecho", 1); l.px(14, 21, "pecho", 1)
    l.px(17, 26, "cana", 3); l.px(8, 28, "cana", 3); l.px(5, 11, "cana", 3)            # harina por todas partes
    _pies_fenec(l, 7, 14)


def _mto(l, cansado):
    """MTO, quien hace cojines: menudo, con pañuelo en la cabeza y una pila de cojines que le tapa medio cuerpo"""
    _cola_fenec(l, 3.0, 25.5)
    l.ovalo(9.5, 23.5, 4.6, 7.0, "flor")
    for x, y, m in ((7, 22, "azul"), (10, 25, "ambar_f"), (7, 27, "morado"), (11, 28, "azul")):       # la túnica de retales
        l.rect(x, y, x + 1, y + 1, m, 2)
    _cabeza_fenec(l, 9.5, 12.5, cansado, rx=4.6, ry=4.0, oreja=8.0, abre=5.5)
    l.rect(6, 9, 13, 9, "azul", 2); l.rect(7, 8, 12, 8, "azul", 3); l.px(14, 10, "azul", 1); l.px(15, 11, "azul", 2)
    for y, m in ((26, "morado"), (22, "ambar_f"), (18, "azul"), (14, "rosa")):         # la pila, torcida
        d = 1 if m in ("ambar_f", "rosa") else 0
        l.rect(14 + d, y, 21 + d, y + 2, m, 2); l.rect(15 + d, y, 20 + d, y, m, 3); l.rect(15 + d, y + 3, 20 + d, y + 3, m, 1)
        l.px(18 + d, y + 1, m, 0); l.px(14 + d, y, "laton", 3); l.px(21 + d, y, "laton", 3)
    l.ovalo(13.5, 23.5, 1.8, 1.6, "fenec"); l.ovalo(15.0, 28.8, 1.8, 1.2, "fenec")
    _pies_fenec(l, 6, 10)


def _ndoto(l, cansado):
    """NDOTO, el pequeño: medio metro de camisón con una estrella, orejas más grandes que el cuerpo y su mantita"""
    l.ovalo(12, 26.5, 4.2, 4.6, "azul")
    l.rect(8, 29, 15, 29, "azul", 1); l.px(11, 26, "ambar_f", 3); l.px(12, 26, "ambar_f", 3); l.px(12, 25, "ambar_f", 3); l.px(12, 27, "ambar_f", 2)
    _cabeza_fenec(l, 12, 18.5, cansado, rx=5.2, ry=4.2, oreja=11.0, abre=7.5)
    l.px(12, 13, "fenec", 3); l.px(11, 13, "fenec", 2); l.px(13, 12, "fenec", 3)       # el remolino del pelo
    l.ovalo(7.0, 25.5, 1.5, 1.5, "fenec"); l.ovalo(17.0, 25.0, 1.5, 1.5, "fenec")
    for y in range(26, 31):                                                           # la mantita, a rastras
        l.rect(17 + (y - 26) // 2, y, 19 + (y - 26) // 2, y, "malva" if y % 2 else "cana", 3 if y % 2 else 2)
    l.rect(19, 30, 22, 30, "malva", 2)
    _pies_fenec(l, 8, 13)


def _pazia(l, cansado):
    """PAZIA, quien cose cortinas: alta y delgada, manto morado de un hombro al suelo, cinta de medir y una aguja"""
    l.ovalo(12, 22.5, 4.0, 9.0, "malva")
    l.rect(8, 27, 15, 29, "malva", 1)
    for y in range(15, 29):                                                           # el manto, en diagonal
        x0 = 15 - (y - 15) // 2
        l.rect(max(8, x0 - 3), y, x0, y, "morado", 3 if (y % 4) < 2 else 2)
    l.rect(8, 28, 15, 28, "ambar_f", 2)
    _cabeza_fenec(l, 12, 9.5, cansado, rx=4.2, ry=3.7, oreja=7.0, abre=4.6)
    l.rect(9, 14, 15, 14, "maiz", 3)                                                  # la cinta de medir, al cuello
    for y in range(15, 23):
        l.px(9, y, "maiz", 3 if y % 2 else 1)
    l.px(15, 6, "morado", 3); l.px(16, 5, "morado", 2); l.px(16, 6, "rosa", 3)        # una flor de tela
    for y in range(17, 30):                                                           # la cortina doblada en el brazo
        l.rect(17, y, 20, y, "morado", 1 if y % 3 == 0 else 2)
        l.px(17, y, "morado", 3)
    l.rect(17, 28, 20, 28, "ambar_f", 2)
    l.ovalo(17.5, 17.5, 2.6, 1.6, "fenec")
    l.ovalo(6.5, 20.0, 1.6, 1.8, "fenec"); l.px(5, 18, "metal", 3); l.px(4, 17, "metal", 3); l.px(3, 16, "metal", 3)
    _pies_fenec(l, 8, 13)


def _ufagio(l, cansado):
    """UFAGIO, quien barre: ya mayor, de pelo canoso, encorvado sobre la escoba, con turbante y chaleco"""
    _cola_fenec(l, 20.0, 27.0)
    l.ovalo(13.5, 22.0, 6.2, 6.6, "concha")                                           # la chepa
    l.ovalo(12.5, 25.5, 5.6, 5.4, "panuelo")
    l.rect(8, 21, 9, 28, "concha", 2); l.rect(15, 21, 17, 28, "concha", 2); l.px(9, 23, "laton", 3); l.px(9, 26, "laton", 3)
    _cabeza_fenec(l, 9.5, 15.5, cansado, rx=4.8, ry=3.9, oreja=0.0 if cansado else 5.0, abre=7.0, pelo="liebre")
    l.ovalo(9.5, 18.6, 3.0, 2.2, "cana"); l.px(8, 16, "nariz"); l.px(9, 16, "nariz"); l.px(9, 21, "cana", 3); l.px(8, 21, "cana", 2)
    l.px(5, 13, "cana", 3); l.px(6, 13, "cana", 3); l.px(11, 13, "cana", 3); l.px(12, 13, "cana", 3)
    l.ovalo(9.5, 10.6, 5.0, 2.6, "coral"); l.rect(6, 11, 12, 11, "coral", 1); l.px(9, 9, "ambar_f", 3); l.px(14, 12, "coral", 2); l.px(15, 13, "coral", 1)
    for y in range(9, 28):                                                            # la escoba
        l.px(19, y, "concha", 3 if y % 5 else 2)
    l.rect(18, 25, 20, 25, "rojo", 2)
    for y in range(26, 31):
        l.rect(18 - (y - 26) // 2, y, 20 + (y - 26) // 2, y, "paja", 2 if y % 2 else 1)
    l.ovalo(17.5, 19.0, 1.8, 1.5, "liebre"); l.ovalo(18.0, 23.0, 1.8, 1.5, "liebre")
    _pies_fenec(l, 7, 13)


def _kikombe(l, cansado):
    """KIKOMBE, quien sirve el té: redonda, fez con borla, falda de vuelo y la bandeja en alto con la tetera"""
    l.ovalo(10.5, 27.0, 8.0, 5.0, "coral", recorte=lambda x, y: y <= 29)
    l.rect(3, 28, 18, 29, "coral", 1)
    for x in range(3, 19, 3):
        l.px(x, 27, "ambar_f", 3); l.px(x + 1, 28, "ambar_f", 2)
    l.ovalo(10.5, 21.0, 5.2, 4.6, "coral")
    l.ovalo(10.5, 25.0, 3.8, 4.0, "cana", recorte=lambda x, y: y >= 21)
    _cabeza_fenec(l, 10.5, 13.0, cansado, rx=5.2, ry=4.2, oreja=6.5, abre=7.0)
    l.rect(8, 6, 12, 9, "rojo", 2); l.rect(8, 6, 9, 8, "rojo", 3); l.px(13, 6, "laton", 3); l.px(14, 7, "laton", 3); l.px(14, 8, "laton", 2)
    l.ovalo(4.6, 21.5, 1.8, 2.4, "fenec")
    l.rect(16, 18, 17, 20, "coral", 2); l.ovalo(18.0, 17.5, 1.8, 1.6, "fenec")       # el brazo que sostiene la bandeja
    l.rect(14, 15, 23, 15, "laton", 3); l.rect(15, 16, 22, 16, "laton", 1)
    l.ovalo(18.5, 12.5, 2.7, 2.4, "azul"); l.px(18, 9, "laton", 3); l.px(21, 12, "azul", 3); l.px(22, 11, "azul", 3)
    l.rect(15, 13, 15, 14, "cana", 3)
    l.px(22, 8, "vapor", 3); l.px(21, 7, "vapor", 2); l.px(22, 6, "vapor", 3)
    _pies_fenec(l, 7, 12)


VECINOS_OCASO = {"kesho": _kesho, "mto": _mto, "ndoto": _ndoto, "pazia": _pazia, "ufagio": _ufagio, "kikombe": _kikombe}


def vecino_ocaso(nombre, cansado):
    l = Lienzo()
    VECINOS_OCASO[nombre](l, cansado)
    return l


def _engrisar(l, oscuros=("concha", "delantal", "rojo", "azul", "metal", "cobre")):
    """Cubre un dibujo de POLVO GRIS (los artesanos de Mji-Jiwe sin pulso): todo gris, los ojos apagados."""
    for y in range(ALTO):
        for x in range(ANCHO):
            c = l.m[y][x]
            if c is None:
                continue
            mat, t = c
            if mat in ("ojo", "nariz"):
                l.m[y][x] = ("polvo", 0)
            elif mat == "brillo":
                l.m[y][x] = ("polvo", 1)
            else:
                l.m[y][x] = ("polvo", max(1, min(3, t + (1 if mat in oscuros else 0))))
    return l


def mhunzi():
    """MHUNZI: la vieja maestra fundidora de Mji-Jiwe, una damán de roca. Menuda y tiesa, con el pelo de la cabeza
    encanecido, las gafas de soldar de ámbar subidas a la frente, un mandil de cuero largo hasta los pies lleno de
    quemaduras, un pañuelo azul al cuello y, en la mano, unas tenazas de fragua casi tan altas como ella."""
    l = Lienzo()
    for y in range(8, 30):                                    # las tenazas: dos varas que se cruzan...
        l.px(19, y, "metal", 2 if y % 4 else 1)
    for y in range(8, 16):
        l.px(21 if y < 12 else 20, y, "metal", 3)
    l.px(18, 7, "metal", 3); l.px(22, 7, "metal", 3); l.px(18, 6, "metal", 2); l.px(22, 6, "metal", 2)   # ...y las bocas
    l.px(20, 15, "laton", 3)                                  # el remache
    _daman_base(l)
    l.ovalo(11.5, 9.0, 4.0, 2.0, "cana")                      # el pelo de la cabeza, encanecido
    l.ovalo(11.5, 24.5, 4.8, 6.0, "delantal")                 # el mandil largo
    l.rect(7, 29, 16, 29, "delantal", 1)
    l.px(9, 17, "delantal", 1); l.px(14, 17, "delantal", 1); l.px(9, 18, "delantal", 2); l.px(14, 18, "delantal", 2)
    for (x, y) in ((9, 23), (13, 26), (11, 21), (14, 22)):    # quemaduras
        l.px(x, y, "hollin", 2)
    l.rect(8, 16, 15, 16, "azul", 3)                          # el pañuelo azul
    l.px(10, 17, "azul", 2)
    l.ovalo(17.5, 19.0, 1.7, 2.0, "daman")                    # la mano en las tenazas
    ojos(l, 11, 9, 14, alto=2)
    for x in (8, 9, 10, 13, 14, 15):                          # las gafas de soldar, subidas a la frente
        l.px(x, 8, "cobre", 2)
        l.px(x, 9, "brasa", 3 if x in (9, 14) else 2)
    l.px(11, 8, "cobre", 1); l.px(12, 8, "cobre", 1); l.px(7, 8, "cobre", 1); l.px(16, 8, "cobre", 1)
    l.px(9, 15, "cana", 2); l.px(14, 15, "cana", 2)
    return l


def chuma():
    """CHUMA: el mercader herrero del Mercado de la Escoria, un damán de roca grandote y bonachón. Gorra plana azul,
    un bigotazo blanco que le tapa media cara, chaleco rojo sobre el mandil, el cinturón de herramientas y, al
    hombro, un martillo de herrero."""
    l = Lienzo()
    for y in range(8, 30):                                    # el martillo: el mango...
        l.px(19, y, "concha", 2 if y % 4 else 1)
    l.rect(17, 4, 22, 8, "metal", 2)                          # ...y la cabeza
    l.rect(17, 4, 22, 4, "metal", 3); l.px(17, 8, "metal", 1); l.px(22, 8, "metal", 1)
    _daman_base(l)
    l.ovalo(11.5, 24.0, 6.2, 6.4, "daman")                    # más barriga
    l.ovalo(11.5, 24.5, 5.0, 5.4, "delantal")                 # el mandil
    for x in (7, 8, 15, 16):                                  # el chaleco rojo, abierto
        for y in range(18, 26):
            l.px(x, y, "rojo", 2 if x in (8, 15) else 1)
    l.rect(6, 26, 17, 26, "concha", 1)                        # el cinturón...
    l.px(9, 27, "metal", 3); l.px(9, 28, "metal", 2); l.px(14, 27, "laton", 3); l.px(14, 28, "laton", 1)   # ...con sus herramientas
    l.ovalo(17.5, 19.0, 1.8, 2.1, "daman")
    ojos(l, 10, 9, 14, alto=2)
    l.ovalo(11.5, 15.0, 4.2, 1.5, "cana")                     # el bigotazo
    l.px(11, 13, "nariz"); l.px(12, 13, "nariz")
    l.ovalo(11.5, 7.2, 5.6, 1.9, "azul")                      # la gorra plana
    l.rect(6, 8, 13, 8, "azul", 1)                            # la visera
    return l


def pigo():
    """PIGO: la afinadora de campanas de la Aguja Caída, una damán de roca flaca y muy tiesa. Orejeras de fieltro
    turquesa (trabaja entre campanas), una bufanda a juego, mandil corto y, al hombro, una vara con tres
    campanillas de latón de tamaños distintos y un martillito de afinar colgado del cinto."""
    l = Lienzo()
    for y in range(4, 30):                                    # la vara
        l.px(19, y, "concha", 2 if y % 4 else 1)
    for (x, y, t) in ((17, 7, 3), (21, 10, 3), (17, 13, 2)):  # las tres campanillas, a un lado y a otro
        l.px(x, y - 1, "laton", 1)
        l.px(x, y, "laton", t); l.px(x - 1, y + 1, "laton", 2); l.px(x, y + 1, "laton", 3); l.px(x + 1, y + 1, "laton", 1)
        l.px(x, y + 2, "hollin", 2)
    _daman_base(l)
    l.ovalo(11.5, 24.0, 4.0, 4.6, "delantal")                 # el mandil corto
    l.rect(8, 19, 15, 19, "delantal", 1)
    l.px(9, 17, "delantal", 1); l.px(14, 17, "delantal", 1); l.px(9, 18, "delantal", 2); l.px(14, 18, "delantal", 2)
    l.rect(7, 26, 16, 26, "concha", 1)                        # el cinto...
    l.px(14, 27, "metal", 3); l.px(14, 28, "concha", 2); l.px(13, 27, "metal", 2)   # ...con el martillito
    l.rect(8, 16, 15, 16, "escarabajo", 3)                    # la bufanda turquesa
    l.px(9, 17, "escarabajo", 2); l.px(9, 18, "escarabajo", 1)
    l.ovalo(17.5, 19.0, 1.7, 2.0, "daman")                    # la mano en la vara
    ojos(l, 10, 9, 14, alto=2)
    for x in range(7, 17):                                    # la diadema de las orejeras
        l.px(x, 6, "metal", 2)
    for cx_ in (6, 17):                                       # las orejeras, redondas
        l.ovalo(cx_, 9.5, 1.6, 2.4, "escarabajo")
        l.px(cx_, 9, "escarabajo", 3)
    return l


def moto():
    """MOTO: el maestro gruista de la Fundición, un damán de roca ancho de hombros. Casco de cobre abollado con
    una lamparilla, chaleco azul de faena sobre el mandil, guantes de cuero gordos y, al hombro, un gancho de grúa
    de hierro con su trozo de cadena."""
    l = Lienzo()
    for y in range(9, 24):                                    # la cadena...
        l.px(19, y, "metal", 3 if y % 2 else 1)
    for (x, y) in ((19, 24), (19, 25), (19, 26), (20, 27), (21, 27), (22, 26), (22, 25), (22, 24)):   # ...y el gancho
        l.px(x, y, "metal", 2)
    l.px(19, 8, "metal", 2); l.px(18, 8, "metal", 1); l.px(20, 8, "metal", 1)
    _daman_base(l)
    l.ovalo(11.5, 24.0, 6.0, 6.2, "daman")                    # ancho
    l.ovalo(11.5, 24.5, 4.6, 5.2, "delantal")
    for x in (6, 7, 8, 15, 16, 17):                           # el chaleco azul
        for y in range(18, 27):
            l.px(x, y, "azul", 2 if x in (8, 15) else 1)
    l.px(8, 21, "laton", 3); l.px(15, 21, "laton", 3)         # los botones
    l.ovalo(17.5, 18.5, 2.0, 2.2, "concha")                   # el guante en la cadena
    l.ovalo(5.5, 24.5, 1.8, 2.0, "concha")                    # el otro guante
    ojos(l, 10, 9, 14, alto=2)
    l.ovalo(11.5, 6.6, 5.6, 3.0, "cobre")                     # el casco de cobre
    l.rect(6, 8, 17, 8, "cobre", 1)
    l.px(11, 5, "brasa", 3); l.px(12, 5, "brasa", 3); l.px(11, 4, "laton", 2); l.px(12, 4, "laton", 2)   # la lamparilla
    l.px(14, 6, "cobre", 0)                                   # la abolladura
    return l


def kito():
    """KITO: la talladora de ámbar de las Galerías, una damán de roca joven y menuda. Una cinta de ámbar en la
    frente, una lupa de latón sujeta sobre un ojo, mandil corto con el bolsillo lleno de buriles y, en la mano, un
    trozo de ámbar a medio tallar que mira muy de cerca."""
    l = Lienzo()
    _daman_base(l)
    l.ovalo(11.5, 24.0, 4.2, 4.4, "delantal")                 # el mandil corto
    l.rect(8, 19, 15, 19, "delantal", 1)
    l.px(9, 17, "delantal", 1); l.px(14, 17, "delantal", 1); l.px(9, 18, "delantal", 2); l.px(14, 18, "delantal", 2)
    l.rect(9, 23, 13, 25, "delantal", 1)                      # el bolsillo...
    for (x, c) in ((10, "metal"), (11, "laton"), (12, "metal")):   # ...con los buriles
        l.px(x, 21, c, 3); l.px(x, 22, c, 2)
    l.ovalo(17.5, 18.0, 1.7, 2.0, "daman")                    # la mano con el ámbar
    l.rect(17, 13, 20, 16, "brasa", 2)
    l.px(17, 13, "brasa", 3); l.px(18, 13, "brasa", 3); l.px(20, 16, "brasa", 1); l.px(19, 12, "brasa", 3)
    ojos(l, 10, 9, 14, alto=2)
    for (x, y) in ((13, 9), (14, 9), (15, 9), (16, 9), (13, 12), (14, 12), (15, 12), (16, 12), (12, 10), (12, 11), (17, 10), (17, 11)):   # la lupa
        l.px(x, y, "laton", 2)
    l.px(14, 10, "lente", 3); l.px(15, 10, "lente", 2); l.px(14, 11, "ojo"); l.px(15, 11, "ojo")
    l.rect(7, 8, 16, 8, "pajaro", 3)                          # la cinta de ámbar
    l.px(6, 9, "pajaro", 2); l.px(5, 10, "pajaro", 1)
    return l


# ---- LOS OCHO ARTESANOS DE MJI-JIWE: cada cual con su cuerpo y su oficio (lo mismo que cuentan sus conversaciones) ----
def _daman(l, y=11, rx=5.6, pelo="daman", cabeza=5.6, cx=11.5):
    """Un damán a medida: «y» es la altura de la cabeza (menos = más alto) y «rx» lo ancho que es"""
    alto = 30 - (y + 5)
    l.ovalo(cx, y + 5 + alto / 2, rx, alto / 2, pelo)
    l.ovalo(cx, y + 7 + alto / 2, rx * 0.55, alto / 2 - 2.4, "hocico", plano=True)
    l.ovalo(cx, y, cabeza, 4.6, pelo)
    l.ovalo(cx, y + 2.8, 3.0, 1.8, "hocico", plano=True)
    a, b = int(cx - 0.5), int(cx + 0.5)
    l.px(a, y + 2, "nariz"); l.px(b, y + 2, "nariz")
    for lado, x0 in ((-1, int(cx - cabeza + 0.5)), (1, int(cx + cabeza - 0.5))):
        l.px(x0, y - 4, pelo, 2); l.px(x0, y - 5, pelo, 3); l.px(x0 - lado, y - 5, pelo, 2); l.px(x0, y - 3, pelo, 1); l.px(x0 - lado, y - 4, "rosa", 1)
        l.px(x0 + lado, y + 2, "cana", 3)                                                   # los bigotes
    for x in (int(cx) - 2, int(cx) + 3):
        l.rect(x - 1, 29, x + 1, 30, pelo, 1)


def _mandil(l, x0, x1, y0, y1, mat="delantal"):
    l.rect(x0, y0, x1, y1, mat, 2); l.rect(x0, y0, x0, y1, mat, 3); l.rect(x1, y0, x1, y1, mat, 1); l.rect(x0, y1, x1, y1, mat, 1)
    for x in (x0 + 1, x1 - 1):
        l.rect(x, y0 - 3, x, y0 - 1, mat, 1)


def _jabali(l):
    """El cantero de bloque grande: ancho como una puerta, gorro de fieltro y la maceta en alto, a medio golpe."""
    _daman(l, 12, 7.0)
    _mandil(l, 7, 15, 20, 27); l.rect(9, 24, 13, 24, "delantal", 1); l.px(10, 22, "metal", 3); l.px(10, 23, "metal", 2)
    l.ovalo(11.5, 8.0, 5.2, 2.8, "concha", recorte=lambda x, y: y < 10); l.rect(6, 9, 16, 9, "concha", 1); l.px(10, 5, "concha", 3); l.px(11, 4, "concha", 2)
    ojos(l, 11, 9, 14, alto=2); l.px(8, 10, "daman", 0); l.px(9, 10, "daman", 0); l.px(14, 10, "daman", 0); l.px(15, 10, "daman", 0)
    for x, y in ((17, 19), (18, 18), (18, 17), (19, 16), (19, 15), (18, 19), (19, 18), (19, 17), (20, 16)):          # el brazo en alto
        l.px(x, y, "daman", 2)
    l.ovalo(20, 13.5, 1.7, 1.6, "daman")
    for y in range(6, 13):
        l.px(20, y, "concha", 3 if y % 3 else 1)
    l.rect(16, 1, 23, 5, "metal", 2); l.rect(16, 1, 23, 1, "metal", 3); l.rect(16, 5, 23, 5, "metal", 1); l.px(23, 3, "metal", 1); l.px(18, 3, "metal", 1)
    l.ovalo(4.5, 23, 1.7, 3.0, "daman"); l.rect(3, 26, 3, 30, "metal", 3); l.px(3, 25, "metal", 2)                    # el cincel


def _kokoto(l):
    """El de la grava: pequeño, sentado en el suelo, chaleco verde lleno de bolsillos y sus piedrecitas por tamaños."""
    _daman(l, 16, 5.0, "daman_g", 5.0)
    l.rect(7, 22, 9, 27, "musgo", 2); l.rect(14, 22, 16, 27, "musgo", 1); l.rect(7, 22, 7, 27, "musgo", 3); l.px(8, 25, "musgo", 0); l.px(15, 25, "musgo", 0)
    ojos(l, 15, 9, 14, alto=2)
    l.rect(8, 11, 15, 11, "paja", 1); l.ovalo(11.5, 10.6, 3.6, 2.2, "paja", recorte=lambda x, y: y < 11); l.rect(6, 11, 6, 11, "paja", 2); l.rect(16, 11, 17, 11, "paja", 1)
    l.ovalo(7, 28.5, 2.4, 1.8, "daman_g"); l.ovalo(16, 28.5, 2.4, 1.8, "daman_g")                                    # las patas, estiradas
    for x, y, t in ((1, 30, 2), (2, 30, 3), (1, 29, 3), (2, 29, 2), (0, 30, 1), (4, 30, 3), (4, 29, 2), (19, 30, 2), (20, 30, 3), (20, 29, 3), (21, 30, 1), (23, 30, 2)):
        l.px(x, y, "metal", t)
    l.ovalo(18.5, 23, 1.5, 1.5, "daman_g"); l.px(18, 21, "metal", 3); l.px(19, 21, "metal", 2)                        # la que está contando
    l.ovalo(5.5, 24, 1.3, 2.0, "daman_g")


def _tofali(l):
    """La de los sillares: pulcra, pañuelo blanco en la cabeza, la regla en el bolsillo y el bloque perfecto delante, sin soltarlo."""
    _daman(l, 10, 4.8, "daman_r", 5.2)
    _mandil(l, 8, 14, 18, 27, "azul"); l.rect(13, 14, 13, 19, "laton", 3); l.px(13, 16, "laton", 1); l.px(13, 18, "laton", 1)
    l.ovalo(11.5, 6.6, 5.2, 2.6, "panuelo", recorte=lambda x, y: y < 8); l.px(5, 8, "panuelo", 2); l.px(4, 9, "panuelo", 1); l.px(5, 9, "panuelo", 3)
    ojos(l, 9, 9, 14, alto=2); l.px(8, 8, "daman_r", 0); l.px(15, 8, "daman_r", 0)
    l.rect(13, 21, 22, 30, "panuelo", 2); l.rect(13, 21, 22, 22, "panuelo", 3); l.rect(22, 23, 22, 30, "panuelo", 1); l.rect(13, 30, 22, 30, "panuelo", 1); l.rect(13, 23, 21, 23, "panuelo", 1)
    l.px(15, 26, "panuelo", 3); l.px(18, 28, "panuelo", 3)
    l.ovalo(17, 18.5, 1.8, 1.4, "daman_r"); l.px(17, 20, "daman_r", 1)                                               # la zarpa, a un dedo de la piedra
    l.ovalo(6, 22, 1.4, 2.6, "daman_r")


def _cheche(l):
    """La herrera de lo pequeño: menuda y nerviosa, pañuelo rojo con nudo, guantes enormes y una herradura en las tenazas."""
    _daman(l, 13, 4.8, "daman_c", 5.4)
    _mandil(l, 8, 15, 20, 28); l.px(10, 23, "hollin"); l.px(13, 26, "hollin"); l.px(12, 21, "hollin")
    l.ovalo(11.5, 9.4, 5.6, 3.0, "rojo", recorte=lambda x, y: y < 11); l.rect(6, 10, 16, 10, "rojo", 1)
    for x, y, t in ((4, 9, 3), (3, 8, 2), (4, 11, 2), (3, 12, 1), (5, 10, 2)):
        l.px(x, y, "rojo", t)
    l.px(9, 8, "punto"); l.px(13, 7, "punto")
    ojos(l, 12, 9, 14, alto=2); l.px(8, 14, "hollin"); l.px(15, 15, "hollin")
    for k in range(9):                                                                                                # las tenazas
        l.px(16 + k // 2, 23 - k, "metal", 3); l.px(17 + k // 2, 23 - k, "metal", 1)
    for x, y in ((18, 13), (18, 12), (18, 11), (19, 10), (20, 9), (21, 9), (22, 10), (23, 11), (23, 12), (23, 13)):
        l.px(x, y, "brasa", 3 if y < 11 else 2)
    l.ovalo(16.5, 23, 2.2, 2.1, "concha"); l.ovalo(5.5, 23.5, 1.9, 2.4, "concha")


def _makaa(l):
    """La carbonera: grandota, casi negra de tizne, trenza, camisa remangada y el saco de los tres nudos agarrado contra el cuerpo."""
    _daman(l, 9, 7.2, "daman_o", 5.8)
    l.rect(6, 15, 17, 21, "coral", 1); l.rect(6, 15, 9, 20, "coral", 2); l.rect(6, 15, 16, 15, "coral", 2); _mandil(l, 7, 14, 21, 28, "topo")
    l.ovalo(11.5, 5.2, 4.8, 2.0, "topo"); l.rect(4, 7, 5, 15, "topo", 2); l.px(4, 9, "topo", 3); l.px(4, 12, "topo", 3); l.rect(4, 14, 5, 14, "rojo", 3)
    ojos(l, 8, 9, 14, alto=2); l.px(8, 7, "daman_o", 0); l.px(15, 7, "daman_o", 0)
    l.ovalo(18.5, 24.5, 4.4, 6.0, "paja"); l.rect(17, 16, 20, 18, "paja", 2); l.rect(17, 16, 17, 18, "paja", 3)            # el saco...
    for y in (17, 19, 21):                                                                                              # ...y sus tres nudos
        l.rect(16, y, 20, y, "rojo", 2 if y < 21 else 1); l.px(21, y, "rojo", 3)
    l.px(18, 26, "hollin"); l.px(20, 27, "hollin"); l.px(17, 28, "hollin")
    l.ovalo(15.5, 23.5, 1.9, 1.7, "daman_o"); l.ovalo(4.8, 22, 1.7, 3.2, "daman_o")


def _bati(l):
    """El hojalatero: flaco y alto, un embudo por sombrero, tijeras al cinto y la estrella de chapa a medio cortar."""
    _daman(l, 9, 3.8, "daman_c", 4.8)
    l.rect(8, 15, 14, 27, "escarabajo", 2); l.rect(8, 15, 9, 27, "escarabajo", 3); l.rect(14, 15, 14, 27, "escarabajo", 1); l.rect(8, 22, 14, 22, "delantal", 1)
    l.px(9, 23, "metal", 3); l.px(10, 24, "metal", 3); l.px(10, 23, "metal", 2); l.px(9, 25, "rojo", 3); l.px(11, 25, "rojo", 3)
    l.rect(7, 6, 16, 6, "metal", 1); l.rect(8, 5, 15, 5, "metal", 2); l.rect(9, 3, 13, 4, "metal", 2); l.rect(9, 3, 10, 5, "metal", 3); l.rect(11, 0, 12, 2, "metal", 3); l.px(12, 1, "metal", 1)
    ojos(l, 8, 9, 13, alto=2)
    cx, cy = 18.5, 18.5                                                                                                # la estrella
    for y in range(ALTO):
        for x in range(ANCHO):
            dx, dy = x + 0.5 - cx, y + 0.5 - cy
            d, ax, ay = math.hypot(dx, dy), abs(dx), abs(dy)
            if (d < 2.6 or (min(ax, ay) < 0.8 and d < 5.4) or (abs(ax - ay) < 0.8 and d < 4.8)) and not (dx > 1 and dy < -1):
                l.px(x, y, "metal", 3 if dx + dy < 0.6 else 2)
    l.px(18, 18, "laton", 3); l.px(21, 14, "punto"); l.px(22, 15, "punto")                                             # (lo que falta, a tiza)
    l.ovalo(15.5, 22.5, 1.5, 1.5, "daman_c"); l.ovalo(6.4, 20, 1.3, 3.0, "daman_c")


def _mlio(l):
    """El afinador: delgado, bufanda ámbar larguísima, los ojos medio cerrados y el diapasón pegado a la oreja."""
    _daman(l, 10, 4.4, "daman", 5.2)
    l.rect(8, 18, 14, 26, "malva", 2); l.rect(8, 18, 9, 26, "malva", 3); l.rect(14, 18, 14, 26, "malva", 1); l.px(11, 20, "laton", 3); l.px(11, 23, "laton", 3)
    l.rect(7, 15, 16, 17, "pajaro", 2); l.rect(7, 15, 15, 15, "pajaro", 3); l.rect(7, 17, 16, 17, "pajaro", 1)
    l.rect(6, 17, 8, 26, "pajaro", 2); l.rect(6, 17, 6, 26, "pajaro", 3); l.rect(6, 21, 8, 21, "pajaro", 1); l.rect(6, 24, 8, 24, "pajaro", 1); l.px(6, 27, "pajaro", 2); l.px(8, 27, "pajaro", 2)
    ojos(l, 9, 9, 13, alto=2); l.rect(8, 8, 10, 8, "daman", 1); l.rect(13, 8, 15, 8, "daman", 1)
    for x in (18, 21):                                                                                                 # el diapasón, en la oreja
        l.rect(x, 2, x, 9, "metal", 3 if x == 18 else 2)
    l.rect(18, 10, 21, 10, "metal", 2); l.rect(19, 11, 20, 14, "laton", 2); l.rect(19, 11, 19, 14, "laton", 3)
    for x, y in ((16, 20), (17, 19), (18, 18), (17, 20), (18, 19), (19, 17), (19, 18)):
        l.px(x, y, "malva", 2)
    l.ovalo(19.8, 15.5, 1.8, 1.6, "daman")


def _sauti(l):
    """La que canta la hora: vestido teja con cuello blanco, una flor de ámbar en la oreja, la boca abierta y una zarpa en el pecho."""
    _daman(l, 11, 4.8, "daman_r", 5.4)
    l.ovalo(11.5, 24.5, 6.0, 6.0, "coral", recorte=lambda x, y: y < 30); l.rect(8, 17, 15, 20, "coral", 2); l.rect(6, 28, 17, 28, "coral", 3); l.rect(6, 29, 17, 29, "coral", 1)
    l.rect(7, 16, 16, 17, "panuelo", 3); l.px(8, 18, "panuelo", 2); l.px(15, 18, "panuelo", 2); l.px(11, 18, "brasa", 2); l.px(12, 18, "brasa", 3)
    ojos(l, 9, 8, 14, alto=2); l.px(7, 12, "rubor"); l.px(16, 12, "rubor")
    l.rect(11, 14, 12, 15, "ojo"); l.px(11, 15, "rojo", 3); l.px(12, 15, "rojo", 3)                                      # la primera nota
    for x, y, t in ((5, 6, 3), (4, 7, 2), (6, 7, 2), (5, 8, 1), (5, 7, 0)):
        l.px(x, y, "brasa", t)
    l.ovalo(9, 21.5, 1.9, 1.6, "daman_r")                                                                              # la zarpa en el pecho
    for x in (18, 21):
        l.rect(x, 11, x, 17, "metal", 3 if x == 18 else 2)
    l.rect(18, 18, 21, 18, "metal", 2); l.rect(19, 19, 20, 24, "laton", 2); l.rect(19, 19, 19, 24, "laton", 3)
    l.ovalo(19, 22.5, 1.8, 1.7, "daman_r")


ARTESANOS = {"jabali": _jabali, "kokoto": _kokoto, "tofali": _tofali, "cheche": _cheche, "makaa": _makaa, "bati": _bati,
             "mlio": _mlio, "sauti": _sauti}


def artesano_con_nombre(nombre, gris):
    l = Lienzo()
    ARTESANOS[nombre](l)
    if not gris:
        return l
    if nombre == "jabali":                                    # la telaraña entre la maceta y el gorro
        for x, y in ((15, 6), (14, 6), (15, 7), (13, 7), (14, 8)):
            l.px(x, y, "metal", 3)
    return _engrisar(l, ("concha", "delantal", "rojo", "azul", "metal", "topo", "daman_o", "malva", "coral", "escarabajo", "musgo"))


def _armino_base(l, cola_x=3):
    """El cuerpo de un armiño de Sigilia (sin ropa): esbelto, de cuello largo, cola con la punta negra."""
    for (x, y) in ((cola_x, 29), (cola_x - 1, 28), (cola_x - 1, 27), (cola_x, 26), (cola_x + 1, 25), (cola_x + 2, 25)):
        l.px(x, y, "armino", 2)
    for (x, y) in ((cola_x, 29), (cola_x - 1, 28), (cola_x - 1, 27)):
        l.px(x, y, "tinta", 2)
    l.ovalo(11.5, 23, 4.3, 7.0, "armino")
    l.ovalo(11.5, 24.5, 2.2, 4.5, "hocico", plano=True)
    l.ovalo(7.5, 22, 1.4, 3.0, "armino")
    l.ovalo(11.5, 15.5, 2.6, 2.8, "armino")
    l.ovalo(11.5, 10, 5.0, 4.0, "armino")
    l.ovalo(11.5, 12.6, 2.4, 1.5, "hocico", plano=True)
    l.px(11, 12, "rosa", 2); l.px(12, 12, "rosa", 2)
    l.px(7, 6, "armino", 2); l.px(8, 5, "armino", 2); l.px(8, 6, "rosa", 1)
    l.px(15, 6, "armino", 2); l.px(14, 5, "armino", 2); l.px(14, 6, "rosa", 1)
    for (x0, lado) in ((8, -1), (15, 1)):
        for k in range(2):
            l.px(x0 + lado * k, 12 + k, "cana", 3)
    for x in (9, 14):
        l.rect(x - 1, 29, x + 1, 30, "armino", 1)


def kalamu():
    """KALAMU: la archivera mayor de Maandiko, una armiña muy anciana. Encorvada, con el pelo de la cabeza más ralo,
    unas gafas pequeñas con su cadenita, un chal morado con flecos sobre los hombros y, de bastón, una pluma de cobre
    enorme. Guarda el trozo del norte del mapa de Mzee Shamba."""
    l = Lienzo()
    for y in range(7, 31):                                    # el bastón de madera oscura...
        l.px(19, y, "concha", 1 if y % 4 else 2)
    for (x, y) in ((18, 6), (20, 6), (17, 5), (21, 5), (18, 4), (20, 4), (17, 3), (19, 3), (18, 2), (19, 1)):   # ...que acaba en una pluma blanca
        l.px(x, y, "cana", 3 if (x + y) % 2 else 2)
    _armino_base(l)
    l.ovalo(17.5, 19.5, 1.6, 2.0, "armino")                   # la mano en la pluma
    ojos(l, 9, 9, 14, alto=2)
    l.px(9, 8, "cana", 3); l.px(10, 8, "cana", 3); l.px(14, 8, "cana", 3); l.px(15, 8, "cana", 3)   # cejas blancas, pobladas
    for x0 in (9, 14):                                        # medias gafas, bajitas, en la punta del hocico
        l.px(x0 - 1, 10, "laton", 2); l.px(x0, 11, "laton", 3); l.px(x0 + 1, 11, "laton", 3); l.px(x0 + 2, 10, "laton", 2)
    for y in range(10, 17):                                   # la cadenita de las gafas
        l.px(16 + (y - 10) // 3, y, "laton", 1)
    l.rect(6, 15, 17, 18, "morado", 2); l.rect(6, 15, 17, 15, "morado", 3)   # el chal
    for x in range(6, 18, 2):
        l.px(x, 19, "morado", 1)
    l.px(7, 16, "laton", 3); l.px(16, 16, "laton", 3)         # el broche
    l.px(10, 6, "cana", 2); l.px(12, 5, "cana", 2); l.px(13, 6, "cana", 1)   # los pelos blancos sueltos
    return l


def wino():
    """WINO: el comerciante del Mercado de Tinta, un armiño joven y rechoncho, con una boina de lana, un delantal de
    cuero manchado de tinta de todos los colores y una pluma detrás de la oreja. Siempre sonríe."""
    l = Lienzo()
    _armino_base(l)
    l.ovalo(11.5, 23, 4.8, 7.0, "armino")                     # (más rechoncho)
    l.ovalo(11.5, 25, 3.2, 4.6, "delantal")                   # el delantal de cuero
    for (x, y, c) in ((10, 23, "azul"), (13, 25, "rojo"), (11, 27, "morado"), (12, 22, "rana")):
        l.px(x, y, c, 2)                                      # manchas de tinta
    l.ovalo(17, 22, 1.4, 3.0, "armino")
    ojos(l, 9, 9, 14, alto=2)
    l.px(11, 13, "rubor", 0); l.px(12, 13, "rubor", 0)         # la sonrisa
    l.px(8, 11, "rubor"); l.px(15, 11, "rubor")
    l.ovalo(11.5, 6.5, 5.2, 2.2, "morado")                    # la boina
    l.px(11, 4, "morado", 3); l.px(12, 3, "morado", 2)
    for y in range(4, 9):                                     # la pluma detrás de la oreja
        l.px(16 + (8 - y) // 2, y, "cana", 3)
    return l


def escriba(blanco=False):
    """UN ESCRIBA de Maandiko: un armiño con su bufanda morada de escriba, un libro abierto y una pluma.
    EN BLANCO (blanco=True): la Tinta Quieta le ha borrado el nombre: pálido y sin color, con los ojos vacíos,
    la pluma seca y el libro en blanco."""
    l = Lienzo()
    _armino_base(l)
    l.ovalo(17, 21, 1.6, 2.0, "armino")
    l.rect(14, 19, 20, 22, "panuelo", 3)                      # el libro abierto, en blanco
    l.px(17, 19, "panuelo", 1); l.px(17, 20, "panuelo", 1); l.px(17, 21, "panuelo", 1)
    for y in range(14, 20):                                   # la pluma seca
        l.px(6 + (19 - y) // 3, y, "cana", 2)
    l.rect(8, 16, 15, 17, "morado", 2)                        # la bufanda de escriba
    l.rect(8, 16, 15, 16, "morado", 3)
    l.px(9, 18, "morado", 2); l.px(9, 19, "morado", 1)
    if not blanco:
        ojos(l, 9, 9, 14, alto=2)
        l.px(15, 20, "tinta", 2); l.px(16, 20, "tinta", 2); l.px(18, 20, "tinta", 2)     # lo escrito en el libro
        l.px(15, 21, "tinta", 1); l.px(17, 21, "tinta", 1)
        l.px(6, 13, "azul", 2)                                # la punta de la pluma, con tinta
        return l
    for y in range(ALTO):
        for x in range(ANCHO):
            c = l.m[y][x]
            if c is None:
                continue
            mat, t = c
            if mat in ("ojo", "brillo"):
                continue
            l.m[y][x] = ("en_blanco", max(1, min(3, t + (1 if mat in ("tinta", "morado", "laton") else 0))))
    ojos(l, 9, 9, 14, alto=2)
    for y in range(ALTO):                                     # los ojos, vacíos (huecos grises, sin brillo)
        for x in range(ANCHO):
            if l.m[y][x] and l.m[y][x][0] in ("ojo", "brillo"):
                l.m[y][x] = ("gris_c", 1)
    return l


def escriba_blanco():
    return escriba(True)


# ---- LOS OCHO ESCRIBAS CON NOMBRE: cada cual con su cuerpo y su oficio ----
def _armino(l, y=10, rx=4.3, cola=True, cx=11.5, cabeza=5.0):
    """Un armiño a medida: «y» es la altura de la cabeza (menos = más alto) y «rx» lo ancho que es"""
    if cola:
        for k, (x, yy) in enumerate(((3, 29), (2, 28), (2, 27), (3, 26), (4, 25), (5, 25))):
            l.px(x, yy, "tinta" if k < 3 else "armino", 2)
    alto = 30 - (y + 6)
    l.ovalo(cx, y + 6 + alto / 2, rx, alto / 2, "armino")
    l.ovalo(cx, y + 5.5, 2.6, 2.8, "armino")
    l.ovalo(cx, y, cabeza, 4.0, "armino")
    l.ovalo(cx, y + 2.6, 2.4, 1.5, "hocico", plano=True)
    l.px(int(cx - 0.5), y + 2, "rosa", 2); l.px(int(cx + 0.5), y + 2, "rosa", 2)
    for lado, x0 in ((-1, int(cx - cabeza + 1)), (1, int(cx + cabeza - 1))):
        l.px(x0, y - 4, "armino", 2); l.px(x0 - lado, y - 5, "armino", 2); l.px(x0 - lado, y - 4, "rosa", 1)
        l.px(x0 + lado * 1, y + 2, "cana", 3); l.px(x0 + lado * 2, y + 3, "cana", 3)
    for x in (int(cx) - 2, int(cx) + 3):
        l.rect(x - 1, 29, x + 1, 30, "armino", 1)


def _daftari(l):
    """El encuadernador: ancho y tranquilo, mandil de cuero, gafas en la frente, el libro que cose y su aguja."""
    _armino(l, 11, 5.6)
    l.ovalo(11.5, 25, 4.4, 4.8, "delantal"); l.rect(8, 18, 15, 18, "delantal", 1)
    for x in (9, 14):
        l.rect(x, 17, x, 20, "delantal", 1)
    l.px(9, 26, "rojo", 3); l.px(10, 26, "rojo", 2); l.px(9, 27, "rojo", 2); l.px(10, 27, "rojo", 1)      # el carrete en el bolsillo
    ojos(l, 10, 9, 14, alto=2)
    l.rect(8, 8, 15, 8, "laton", 1)
    for x in (9, 13):
        l.rect(x, 7, x + 1, 8, "lente", 3)
    l.rect(15, 20, 21, 25, "rojo", 2); l.rect(16, 20, 20, 24, "panuelo", 3); l.rect(18, 20, 18, 25, "panuelo", 1)
    l.px(16, 22, "tinta", 2); l.px(20, 22, "tinta", 2)
    for x, yy in ((18, 19), (19, 18), (20, 17), (21, 16), (21, 15)):
        l.px(x, yy, "metal", 3)
    l.ovalo(16, 22.5, 1.5, 1.8, "armino")


def _karatasi(l):
    """Copia planos: alto y estrecho, chaleco azul, un lápiz en la oreja, la escuadra al pecho y un rollo más largo que su cuerpo."""
    _armino(l, 8, 3.6)
    l.rect(8, 16, 14, 24, "azul", 2); l.rect(8, 16, 9, 24, "azul", 3); l.rect(14, 16, 14, 24, "azul", 1); l.rect(11, 15, 12, 24, "panuelo", 3)
    for k in range(4):
        l.px(9 + k, 19 + k, "laton", 3); l.px(9, 19 + k, "laton", 2); l.px(9 + k, 22, "laton", 2)
    ojos(l, 7, 9, 14, alto=2)
    for k in range(5):
        l.px(16 + k // 2, 6 - k, "maiz", 2)
    for y in range(9, 28):                                                          # el rollo
        x = 19 - (y - 9) // 6
        l.rect(x - 1, y, x + 1, y, "panuelo", 3 if y % 7 else 1); l.px(x + 1, y, "panuelo", 2)
        if y in (15, 16, 23):
            l.rect(x - 1, y, x + 1, y, "azul", 2)
    l.ovalo(17, 21, 1.7, 1.6, "armino")


def _chapa(l):
    """La impresora: fuerte, pañuelo rojo en la cabeza, mandil negro tieso de tinta, los dedos negros y un pliego recién salido."""
    _armino(l, 11, 5.0)
    l.rect(7, 18, 15, 28, "topo", 1); l.rect(8, 18, 9, 28, "topo", 2); l.rect(9, 16, 13, 18, "topo", 1)
    for x, yy, c in ((10, 21, "azul"), (13, 24, "rojo"), (11, 26, "morado")):
        l.px(x, yy, c, 2)
    l.ovalo(11.5, 7.6, 5.4, 2.8, "rojo", recorte=lambda x, y: y < 9); l.px(17, 8, "rojo", 2); l.px(18, 7, "rojo", 3); l.px(18, 9, "rojo", 1)
    l.px(9, 7, "punto"); l.px(12, 6, "punto"); l.px(14, 8, "punto")
    ojos(l, 10, 9, 14, alto=2); l.px(7, 12, "tinta", 3); l.px(8, 13, "tinta", 3)
    l.ovalo(6.5, 22, 1.5, 3.2, "armino"); l.rect(5, 24, 7, 25, "tinta", 2)
    l.rect(16, 16, 22, 25, "panuelo", 3); l.rect(22, 16, 22, 25, "panuelo", 2)
    for y in range(18, 24, 2):
        l.rect(17, y, 20 + (y // 2) % 2, y, "tinta", 2)
    l.ovalo(16.5, 24, 1.6, 1.6, "tinta")


def _darubini(l):
    """Talla lentes: gorro verde con borla, una lupa de joyero en un ojo (lo ve todo enorme) y una lente grande en la mano."""
    _armino(l, 11, 4.4)
    l.rect(7, 17, 15, 19, "bufanda", 2); l.rect(7, 17, 15, 17, "bufanda", 3); l.rect(8, 20, 9, 23, "bufanda", 1)
    l.rect(8, 21, 14, 27, "delantal", 2); l.rect(8, 21, 8, 27, "delantal", 3); l.px(11, 24, "panuelo", 3); l.px(12, 25, "panuelo", 2); l.px(12, 24, "panuelo", 3)
    l.ovalo(11.5, 7, 5.0, 2.8, "rana", recorte=lambda x, y: y < 9); l.rect(7, 8, 15, 8, "rana", 3); l.px(11, 3, "panuelo", 3); l.px(12, 3, "panuelo", 3); l.px(12, 4, "rana", 2)
    ojos(l, 10, 9, 14, alto=2)
    l.ovalo(14.5, 11, 2.8, 2.6, "laton"); l.ovalo(14.5, 11, 1.8, 1.7, "lente", plano=True); l.px(14, 11, "ojo"); l.px(15, 11, "ojo"); l.px(14, 10, "brillo")
    l.ovalo(20, 18.5, 3.3, 3.5, "laton"); l.ovalo(20, 18.5, 2.2, 2.4, "azul"); l.px(19, 17, "brillo"); l.rect(19, 22, 20, 26, "concha", 2)
    l.ovalo(18.5, 24, 1.6, 1.6, "armino")


def _mlinzi(l):
    """El campanero: el más alto de todos, abrigo largo con botones, gorra de plato, y las manos arriba tirando de una cuerda que ya no cuelga."""
    _armino(l, 7, 4.0)
    l.rect(8, 14, 15, 27, "malva", 2); l.rect(8, 14, 9, 27, "malva", 3); l.rect(15, 14, 15, 27, "malva", 1); l.rect(7, 25, 16, 27, "malva", 1)
    for y in range(16, 26, 3):
        l.px(11, y, "laton", 3)
    l.rect(8, 21, 15, 21, "delantal", 1)
    l.rect(7, 4, 16, 4, "malva", 1); l.rect(8, 1, 15, 3, "malva", 2); l.rect(8, 1, 10, 2, "malva", 3); l.px(11, 2, "laton", 3); l.px(12, 2, "laton", 2)
    ojos(l, 6, 9, 14, alto=2)
    for y in range(0, 26):
        l.px(20 + (1 if y % 6 < 3 else 0), y, "paja", 3 if y % 2 else 1)
    l.ovalo(20.5, 26.5, 1.4, 2.0, "rojo")
    for x, y in ((16, 15), (17, 14), (18, 13), (19, 12), (17, 15), (18, 14), (16, 18), (17, 17), (18, 17), (19, 16), (17, 18)):
        l.px(x, y, "malva", 2)
    l.ovalo(20.5, 11, 1.7, 1.5, "armino"); l.ovalo(20.5, 16, 1.7, 1.5, "armino")


def _kurasa(l):
    """La lectora: menuda, con un lazo en la oreja y un chal rosa; se esconde detrás de un libro casi tan grande como su cuerpo."""
    _armino(l, 14, 4.4)
    l.rect(7, 20, 15, 24, "rosa", 2); l.rect(7, 20, 15, 20, "rosa", 3)
    for x in range(7, 16, 2):
        l.px(x, 25, "rosa", 1)
    ojos(l, 13, 9, 14, alto=2); l.px(7, 15, "rubor"); l.px(16, 15, "rubor")
    for x, y, t in ((14, 8, 2), (15, 9, 3), (16, 8, 2), (14, 10, 1), (16, 10, 1)):
        l.px(x, y, "rojo", t)
    l.rect(5, 21, 18, 27, "morado", 1); l.rect(6, 20, 11, 26, "panuelo", 3); l.rect(12, 20, 17, 26, "panuelo", 2); l.rect(11, 20, 12, 27, "panuelo", 1)
    for y in (22, 24):
        l.rect(7, y, 9, y, "tinta", 2); l.rect(14, y, 16, y, "tinta", 2)
    l.ovalo(5.5, 24, 1.3, 1.6, "armino"); l.ovalo(18.5, 24, 1.3, 1.6, "armino")


def _muhuri(l):
    """La selladora: capa roja con capucha caída y broche, la barra de lacre goteando y un sello de latón colgado al cuello."""
    _armino(l, 10, 4.6)
    l.ovalo(11.5, 24, 6.4, 7.6, "rojo", recorte=lambda x, y: y < 29 and not (9 <= x <= 13 and y > 18))
    l.rect(6, 15, 17, 17, "rojo", 3); l.rect(6, 17, 17, 17, "rojo", 1)
    for x, y in ((9, 18), (10, 19), (13, 18), (12, 19)):
        l.px(x, y, "laton", 1)
    l.ovalo(11.5, 22, 1.9, 1.9, "laton"); l.px(11, 22, "laton", 1)
    ojos(l, 9, 9, 14, alto=2); l.px(9, 7, "cana", 1); l.px(10, 7, "cana", 1); l.px(13, 7, "cana", 1); l.px(14, 7, "cana", 1)
    l.rect(18, 13, 20, 21, "rojo", 2); l.rect(18, 13, 18, 21, "rojo", 3); l.px(19, 11, "brasa", 2); l.px(19, 12, "brasa", 3); l.px(20, 12, "brasa", 1); l.px(21, 15, "rojo", 3); l.px(21, 16, "rojo", 2)
    l.ovalo(18.5, 22, 1.8, 1.7, "armino")


def _wimbo(l):
    """El cantor: boina verde con una pluma, chaleco teja, la boca abierta en la nota que le falta y un laúd cruzado al cuerpo."""
    _armino(l, 10, 4.4)
    l.rect(8, 16, 15, 25, "coral", 1); l.rect(8, 16, 9, 25, "coral", 2); l.rect(11, 16, 12, 25, "panuelo", 3)
    l.ovalo(10.8, 6.2, 5.8, 2.4, "rana"); l.px(6, 7, "rana", 1); l.px(5, 7, "rana", 1)
    for x, y in ((15, 5), (16, 4), (17, 3), (17, 2), (18, 1)):
        l.px(x, y, "maiz", 3 if y % 2 else 2)
    ojos(l, 9, 9, 14, alto=2)
    l.px(11, 14, "ojo"); l.px(12, 14, "ojo"); l.px(11, 13, "ojo"); l.px(12, 13, "ojo")
    for k in range(9):                                                               # el mástil
        l.px(14 + k, 21 - k, "concha", 2); l.px(14 + k, 22 - k, "concha", 1)
    l.rect(21, 11, 22, 12, "laton", 2)
    l.ovalo(10.5, 23.5, 4.4, 3.8, "delantal"); l.ovalo(11, 23, 1.3, 1.2, "tinta", plano=True)
    l.ovalo(6.5, 22, 1.4, 1.8, "armino"); l.ovalo(18, 18.5, 1.6, 1.5, "armino")


ESCRIBAS = {"daftari": _daftari, "karatasi": _karatasi, "chapa": _chapa, "darubini": _darubini, "mlinzi": _mlinzi,
            "kurasa": _kurasa, "muhuri": _muhuri, "wimbo": _wimbo}


def escriba_con_nombre(nombre, blanco):
    l = Lienzo()
    ESCRIBAS[nombre](l)
    if blanco:                                                # la Tinta Quieta: sin color y con los ojos vacíos
        for y in range(ALTO):
            for x in range(ANCHO):
                if l.m[y][x]:
                    mat, t = l.m[y][x]
                    l.m[y][x] = ("gris_c", 1) if mat in ("ojo", "brillo") else ("en_blanco" if mat in ("armino", "hocico", "cana", "panuelo", "rosa") else "ropa_blanca", max(1, t))
    return l


def _copia(l):
    n = Lienzo()
    n.m = [fila[:] for fila in l.m]
    return n


def respira(l):
    n = _copia(l)
    for y in range(27, 0, -1):
        n.m[y] = l.m[y - 1][:]
    n.m[0] = [None] * ANCHO
    return n


def parpadea(l):
    """Los ojos se cierran: de cada ojo queda solo la fila de abajo (las pestañas); lo de encima, del color de la piel."""
    n = _copia(l)
    for y in range(ALTO - 1):
        for x in range(ANCHO):
            c = l.m[y][x]
            if c and c[0] in ("ojo", "brillo"):
                abajo = l.m[y + 1][x]
                if abajo and abajo[0] in ("ojo", "brillo"):
                    piel = None
                    for yy in range(y - 1, -1, -1):
                        cc = l.m[yy][x]
                        if cc and cc[0] not in ("ojo", "brillo"):
                            piel = cc
                            break
                    n.m[y][x] = piel
                elif c[0] == "brillo":
                    n.m[y][x] = ("ojo", 2)
    return n


def alza_derecha(l, filas=2, desde_x=17, desde_y=0):
    """Gesto por defecto: levanta lo que lleva en la mano derecha (lo que hay a la derecha de «desde_x» y por debajo de
    «desde_y», levantando todo el objeto hasta el suelo)."""
    n = _copia(l)
    for x in range(desde_x, ANCHO):
        for y in range(desde_y, ALTO):
            n.m[y][x] = l.m[y + filas][x] if y + filas < ALTO else None
    return n


## Desde qué columna (y fila) se levanta lo de la mano derecha en el gesto por defecto (para no mover picos ni orejas)
ALZA = {**{n + s: (16, 0 if n in ("ufagio", "mto") else 16) for n in VECINOS_OCASO for s in ("", "_desvelado")}, "kikombe": (14, 5), "kikombe_desvelado": (14, 18),
        "mwanga": (16, 0), "mwamba": (16, 0), "mwamba_gris": (16, 0), "mhunzi": (16, 0), "chuma": (16, 0), "kito": (16, 0), "kito_gris": (16, 0), "moto": (16, 0), "moto_gris": (16, 0), "pigo": (16, 0), "pigo_gris": (16, 0),
        **{n + s: d for n, d in {"jabali": (16, 0), "kokoto": (17, 20), "tofali": (15, 17), "cheche": (16, 8), "makaa": (18, 32), "bati": (14, 13), "mlio": (16, 0), "sauti": (17, 10)}.items() for s in ("", "_gris")}, "bibi": (19, 0), "mfereji": (16, 0), "mfereji_blanco": (16, 0), "nyota": (15, 18), "nyota_blanco": (15, 18), "msafiri": (20, 0), "korongo": (20, 0), "mbuzi": (19, 0), "mdiria": (16, 15), "bata": (19, 0),
        "kasia": (17, 0), "sungura": (19, 0)}


def _gesto_corteza():
    """Corteza alza el martillo por encima del hombro, y saltan chispas."""
    l = alza_derecha(corteza(), filas=8)
    l.px(23, 2, "brasa", 3); l.px(17, 1, "brasa", 2); l.px(22, 0, "brasa", 2)
    return l


def _gesto_pino():
    """Pino saluda con la mano, muy alto."""
    l = pino()
    for y in range(20, 27):
        for x in range(15, 20):
            if l.m[y][x] and l.m[y][x][0] == "pie_seta" and x >= 16:
                l.m[y][x] = None
    l.ovalo(18.5, 16, 1.6, 2.4, "pie_seta")
    l.px(19, 13, "pie_seta", 3); l.px(18, 13, "pie_seta", 2)
    return l


def _gesto_juncia():
    """Juncia levanta el cucharón y sale vapor."""
    l = alza_derecha(juncia(), filas=4)
    for (x, y) in ((20, 7), (21, 6), (19, 5), (20, 4)):
        l.px(x, y, "vapor", 2 + (x + y) % 2)
    return l


def _gesto_tawi():
    """Tawi agita el ala."""
    l = tawi()
    for y in range(19, 28):
        for x in range(1, 7):
            if l.m[y][x] and l.m[y][x][0] == "pajaro":
                l.m[y][x] = None
    l.ovalo(4, 17, 2.4, 3.2, "pajaro")
    l.px(2, 14, "pajaro", 3); l.px(3, 14, "pajaro", 3)
    return l


def _gesto_fuko():
    """Fuko se sube las gafas con las dos manos (casi no ve)."""
    l = fuko()
    for y in range(18, 25):
        for x in list(range(1, 8)) + list(range(17, 24)):
            if l.m[y][x] and l.m[y][x][0] == "rosa":
                l.m[y][x] = None
    l.ovalo(7, 15, 2.2, 2.2, "rosa")
    l.ovalo(17, 15, 2.2, 2.2, "rosa")
    return l


GESTOS = {"corteza": _gesto_corteza, "pino": _gesto_pino, "juncia": _gesto_juncia, "tawi": _gesto_tawi, "fuko": _gesto_fuko}


def fotogramas(nombre):
    fn = ALDEANOS[nombre]
    base = fn()
    gesto = GESTOS.get(nombre)
    dx, dy = ALZA.get(nombre, (17, 0))
    g = gesto() if gesto else alza_derecha(base, desde_x=dx, desde_y=dy)
    return [base, respira(base), parpadea(base), g]


ALZA.update({n + b: d for n, d in {"daftari": (15, 14), "karatasi": (16, 9), "chapa": (15, 16), "darubini": (17, 15), "mlinzi": (19, 0),
                                   "kurasa": (17, 20), "muhuri": (17, 11), "wimbo": (16, 9)}.items() for b in ("", "_blanco")})
ALDEANOS = {**{n + b: (lambda n=n, b=b: escriba_con_nombre(n, b != "")) for n in ESCRIBAS for b in ("", "_blanco")}, "mwanga": mwanga, "kibatari": kibatari,
            **{n: (lambda n=n: vecino_ocaso(n, False)) for n in VECINOS_OCASO},
            **{n + "_desvelado": (lambda n=n: vecino_ocaso(n, True)) for n in VECINOS_OCASO}, "mwamba": mwamba, "mwamba_gris": mwamba_gris, "mhunzi": mhunzi, "chuma": chuma, "pigo": pigo, "pigo_gris": (lambda: _engrisar(pigo(), ("delantal", "laton", "escarabajo", "concha", "metal", "hollin"))), "moto": moto, "moto_gris": (lambda: _engrisar(moto(), ("delantal", "cobre", "azul", "concha", "metal", "brasa", "laton"))), "kito": kito, "kito_gris": (lambda: _engrisar(kito(), ("delantal", "laton", "pajaro", "brasa", "metal"))),
            **{n + g: (lambda n=n, g=g: artesano_con_nombre(n, g != "")) for n in ARTESANOS for g in ("", "_gris")}, "kalamu": kalamu, "wino": wino, "escriba": escriba, "escriba_blanco": escriba_blanco, "taa": taa, "taa_blanco": taa_blanco, "mfereji": mfereji, "mfereji_blanco": mfereji_blanco, "nyota": nyota, "nyota_blanco": nyota_blanco, "bata": bata, "kasia": kasia, "mdiria": mdiria, "mbuzi": mbuzi, "sungura": sungura, "fuko": fuko, "korongo": korongo, "msafiri": msafiri, "bibi": bibi, "pino": pino, "corteza": corteza, "juncia": juncia, "tawi": tawi}

if __name__ == "__main__":
    raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    destino = os.path.join(raiz, "arte", "personajes", "aldeanos")
    os.makedirs(destino, exist_ok=True)
    for nombre in ALDEANOS:
        fotos = fotogramas(nombre)
        fotos[0].imagen().save(os.path.join(destino, f"{nombre}_frente.png"))
        tira = Image.new("RGBA", (ANCHO * len(fotos), ALTO), (0, 0, 0, 0))
        for i, f in enumerate(fotos):
            tira.paste(f.imagen(), (i * ANCHO, 0))
        tira.save(os.path.join(destino, f"{nombre}_anim.png"))
    fotos = [fuko_a_tientas(k) for k in range(4)] + [fuko_escucha(), fuko_susto()]     # Fuko, perdido (fuko_perdido.gd)
    tira = Image.new("RGBA", (ANCHO * len(fotos), ALTO), (0, 0, 0, 0))
    for i, f in enumerate(fotos):
        tira.paste(f.imagen(), (i * ANCHO, 0))
    tira.save(os.path.join(destino, "fuko_anda.png"))
    fotos = [korongo_anda(k) for k in range(7)]                # Korongo, detrás del pez gordo (pasarelas/pez_gordo.gd)
    tira = Image.new("RGBA", (ANCHO * len(fotos), ALTO), (0, 0, 0, 0))
    for i, f in enumerate(fotos):
        tira.paste(f.imagen(), (i * ANCHO, 0))
    tira.save(os.path.join(destino, "korongo_anda.png"))
    fotos = [sungura_corre(k) for k in range(6)]               # Sungura, por el bancal (senda/camino_sungura.gd)
    tira = Image.new("RGBA", (ANCHO * len(fotos), ALTO), (0, 0, 0, 0))
    for i, f in enumerate(fotos):
        tira.paste(f.imagen(), (i * ANCHO, 0))
    tira.save(os.path.join(destino, "sungura_corre.png"))
    print("Aldeanos dibujados en", destino)
