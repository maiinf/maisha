"""Monta el tráiler de Maisha a partir de la grabación de pruebas/grabar_trailer.gd.

Cada sitio se graba aparte en <carpeta>/<escena>.avi (un sitio por grabación). De cada uno se coge un trozo,
se agranda a 1920×1080 sin suavizar (píxel nítido), se le pone el nombre del sitio y del mundo con la fuente del juego,
funde a negro entre trozos, y debajo suena la música de cada mundo (fundiendo de una a otra).

    python3 herramientas/montar_trailer.py <carpeta_de_grabaciones> <salida.mp4>
"""
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
FUENTE = RAIZ / "fuentes" / "pixelify_sans.woff"
MUSICA = RAIZ / "audio" / "musica"

DESDE = 2.3         # se empieza cuando Maisha ya anda
TROZO = 3.6         # lo que dura cada sitio en el tráiler
FUNDIDO = 0.35
TITULO = 4.0        # cartel del principio
FINAL = 5.0         # cartel del final

# (escena, nombre en pantalla, mundo), en el orden del tráiler
SITIOS = [
    ("kitovu", "Kitovu", "Raíz"),
    ("prados_del_eco", "Prados del Eco", "Raíz"),
    ("lago_espejo", "Lago Espejo", "Raíz"),
    ("la_travesia", "La Travesía", "Raíz"),
    ("sendero_olvidado", "Sendero Olvidado", "Raíz"),
    ("ruinas_primer_arbol", "Ruinas del Primer Árbol", "Raíz"),
    ("paso_escarcha", "Paso de la Escarcha", "Sigilia"),
    ("maandiko", "Maandiko, la Ciudad-Archivo", "Sigilia"),
    ("canal_tinta", "El Canal de Tinta", "Sigilia"),
    ("observatorio_aurora", "El Observatorio de la Aurora", "Sigilia"),
    ("mji_jiwe", "Mji-Jiwe, la Ciudad del Cráter", "Asterhaul"),
    ("fundicion_escoria", "La Fundición de Escoria", "Asterhaul"),
    ("aguja_caida", "La Aguja Caída", "Asterhaul"),
    ("mirador_ocaso", "El Mirador del Ocaso", "El Valle del Ocaso"),
    ("jioni", "Jioni, la Ciudad de los Faroles", "El Valle del Ocaso"),
    ("jardin_faroles", "El Jardín de los Faroles", "El Valle del Ocaso"),
    ("dunas_penumbra", "Las Dunas de Penumbra", "El Valle del Ocaso"),
    ("horizonte_inmovil", "El Horizonte Inmóvil", "El Valle del Ocaso"),
]
# la música de cada mundo (y la del título)
MUSICA_DE = {"titulo": "inicio", "Raíz": "lago", "Sigilia": "maandiko", "Asterhaul": "mji_jiwe",
             "El Valle del Ocaso": "horizonte_inmovil"}


def texto(t: str) -> str:
    """Escapa un texto para drawtext."""
    return t.replace("\\", "\\\\").replace(":", "\\:").replace("'", "’").replace(",", "\\,")


def letrero(t: str, tam: int, x: str, y: str, desde: float, hasta: float, alfa_fundido=0.4) -> str:
    a = (f"if(lt(t-{desde},{alfa_fundido}),(t-{desde})/{alfa_fundido},"
         f"if(gt(t,{hasta - alfa_fundido}),({hasta}-t)/{alfa_fundido},1))")
    return (f"drawtext=fontfile='{FUENTE}':text='{texto(t)}':fontsize={tam}:fontcolor=white:"
            f"borderw={max(2, tam // 14)}:bordercolor=0x1a1020:x={x}:y={y}:"
            f"enable='between(t,{desde},{hasta})':alpha='{a}'")


def main() -> None:
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    carpeta, salida = Path(sys.argv[1]), sys.argv[2]
    entradas = []
    for escena, _, _ in SITIOS:
        entradas += ["-i", str(carpeta / f"{escena}.avi")]
    filtros = []
    # el cartel del principio
    filtros.append(
        f"color=c=black:s=1920x1080:r=30:d={TITULO}," +
        letrero("MAISHA", 190, "(w-text_w)/2", "(h-text_h)/2-60", 0.5, TITULO - 0.2) + "," +
        letrero("Cuatro mundos que han olvidado", 52, "(w-text_w)/2", "(h/2)+90", 1.2, TITULO - 0.2) +
        "[v0]")
    mundo_antes = None
    for i, (_, nombre, mundo) in enumerate(SITIOS):
        capas = [f"[{i}:v]trim=start={DESDE}:duration={TROZO},setpts=PTS-STARTPTS,fps=30,"
                 f"scale=1920:1080:flags=neighbor,setsar=1,"
                 f"fade=t=in:st=0:d={FUNDIDO},fade=t=out:st={TROZO - FUNDIDO}:d={FUNDIDO}"]
        y_nombre = "h-150"
        if mundo != mundo_antes:
            capas.append(letrero(mundo.upper(), 46, "70", "h-215", 0.2, TROZO - 0.2))
        capas.append(letrero(nombre, 64, "70", y_nombre, 0.4, TROZO - 0.2))
        filtros.append(",".join(capas) + f"[v{i + 1}]")
        mundo_antes = mundo
    n = len(SITIOS) + 1
    filtros.append(
        f"color=c=black:s=1920x1080:r=30:d={FINAL}," +
        letrero("MAISHA", 150, "(w-text_w)/2", "(h-text_h)/2-70", 0.4, FINAL - 0.3) + "," +
        letrero("Raíz · Sigilia · Asterhaul · El Valle del Ocaso", 44, "(w-text_w)/2", "(h/2)+70", 1.0,
                FINAL - 0.3) +
        f"[v{n}]")
    filtros.append("".join(f"[v{k}]" for k in range(n + 1)) + f"concat=n={n + 1}:v=1:a=0[video]")

    # la música: el título, y luego un trozo de la de cada mundo, fundiendo de una a otra
    tramos = [("titulo", TITULO)]
    for _, _, mundo in SITIOS:
        if tramos[-1][0] == mundo:
            tramos[-1] = (mundo, tramos[-1][1] + TROZO)
        else:
            tramos.append((mundo, TROZO))
    tramos[-1] = (tramos[-1][0], tramos[-1][1] + FINAL)
    cruce = 1.2
    for k, (clave, dur) in enumerate(tramos):
        entradas += ["-stream_loop", "-1", "-i", str(MUSICA / f"{MUSICA_DE[clave]}.ogg")]
        extra = cruce if k < len(tramos) - 1 else 0.0
        filtros.append(f"[{len(SITIOS) + k}:a]atrim=duration={dur + extra},asetpts=PTS-STARTPTS,"
                       f"aformat=sample_rates=44100:channel_layouts=stereo[m{k}]")
    voz = "[m0]"
    for k in range(1, len(tramos)):
        filtros.append(f"{voz}[m{k}]acrossfade=d={cruce}[x{k}]")
        voz = f"[x{k}]"
    total = TITULO + TROZO * len(SITIOS) + FINAL
    filtros.append(f"{voz}afade=t=in:d=0.8,afade=t=out:st={total - 2.5}:d=2.5[audio]")

    orden = ["ffmpeg", "-y", "-v", "error", *entradas, "-filter_complex", ";".join(filtros),
             "-map", "[video]", "-map", "[audio]", "-t", str(total),
             "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p",
             "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", salida]
    subprocess.run(orden, check=True)
    print(f"Tráiler: {salida} ({total:.1f} s)")


if __name__ == "__main__":
    main()
