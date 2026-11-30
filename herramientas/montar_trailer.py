"""Monta el tráiler de Maisha a partir de las grabaciones de pruebas/grabar_trailer.gd.

Cada sitio se graba aparte en <carpeta>/<escena>.avi, y cada pelea en <carpeta>/jefe_<escena>.avi.
De cada grabación se coge un trozo, se agranda a 1920×1080 sin suavizar (píxel nítido), se le pone el nombre con
la fuente del juego y funde a negro entre trozos. Primero los cuatro mundos, con la música de cada uno; luego un
cartel y las peleas, más rápidas, con la música de Jua-Giza; y el cartel del final.

    python3 herramientas/montar_trailer.py <carpeta_de_grabaciones> <salida.mp4>
"""
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
FUENTE = RAIZ / "fuentes" / "pixelify_sans.woff"
MUSICA = RAIZ / "audio" / "musica"

FUNDIDO = 0.3
TITULO = 4.0        # cartel del principio
PUENTE = 2.6        # cartel antes de los jefes
FINAL = 5.0         # cartel del final
SITIO = (2.3, 3.3)  # (desde, cuánto): se empieza cuando Maisha ya anda
PELEA = (4.0, 2.9)  # en las peleas, cuando el jefe ya se ha despertado

# (grabación, nombre en pantalla, tramo de música), en el orden del tráiler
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
JEFES = [
    ("jefe_campo_segado", "La Cosechadora Oxidada"),
    ("jefe_lago_espejo", "Kambare"),
    ("jefe_canal_tinta", "Pweza"),
    ("jefe_observatorio_aurora", "Kengele"),
    ("jefe_seccion_prohibida", "El Grimorio de Tinta"),
    ("jefe_fundicion_escoria", "Nyundo"),
    ("jefe_aguja_caida", "Kipanga Astral"),
    ("jefe_dunas_penumbra", "Kivuli, el Alacrán de Reloj de Arena"),
    ("jefe_jardin_faroles", "Mondo, el Serval de Mil Reflejos"),
    ("jefe_calzada_obeliscos", "Saa-Mchanga"),
    ("jefe_horizonte_inmovil", "Jua-Giza, el Sol Encadenado"),
]
MUSICA_DE = {"titulo": "inicio", "Raíz": "lago", "Sigilia": "maandiko", "Asterhaul": "mji_jiwe",
             "El Valle del Ocaso": "horizonte_inmovil", "jefes": "jefe_jua_giza"}


def texto(t: str) -> str:
    """Escapa un texto para drawtext."""
    return t.replace("\\", "\\\\").replace(":", "\\:").replace("'", "’").replace(",", "\\,")


def letrero(t: str, tam: int, x: str, y: str, desde: float, hasta: float, color="white", fundido=0.4) -> str:
    a = (f"if(lt(t-{desde},{fundido}),(t-{desde})/{fundido},"
         f"if(gt(t,{hasta - fundido}),({hasta}-t)/{fundido},1))")
    return (f"drawtext=fontfile='{FUENTE}':text='{texto(t)}':fontsize={tam}:fontcolor={color}:"
            f"borderw={max(2, tam // 14)}:bordercolor=0x1a1020:x={x}:y={y}:"
            f"enable='between(t,{desde},{hasta})':alpha='{a}'")


def cartel(dur: float, grande: str, tam: int, chico: str = "", tam_chico: int = 0) -> str:
    capas = [f"color=c=black:s=1920x1080:r=30:d={dur}",
             letrero(grande, tam, "(w-text_w)/2", "(h-text_h)/2-60", 0.4, dur - 0.2)]
    if chico:
        capas.append(letrero(chico, tam_chico, "(w-text_w)/2", "(h/2)+80", 1.0, dur - 0.2))
    return ",".join(capas)


def main() -> None:
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    carpeta, salida = Path(sys.argv[1]), sys.argv[2]
    # los trozos: (grabación, [letreros], tramo de música, (desde, cuánto))
    trozos = []
    antes = None
    for archivo, nombre, mundo in SITIOS:
        letreros = [(nombre, 60, "h-150", "white")]
        if mundo != antes:
            letreros.insert(0, (mundo.upper(), 44, "h-210", "white"))
        trozos.append((archivo, letreros, mundo, SITIO))
        antes = mundo
    for archivo, nombre in JEFES:
        trozos.append((archivo, [(nombre, 60, "h-150", "0xffd27a")], "jefes", PELEA))

    entradas, filtros, partes = [], [], []
    filtros.append(cartel(TITULO, "MAISHA", 190, "Cuatro mundos que han olvidado", 52) + "[titulo]")
    partes.append(("[titulo]", "titulo", TITULO))
    for i, (archivo, letreros, tramo, (desde, dur)) in enumerate(trozos):
        entradas += ["-i", str(carpeta / f"{archivo}.avi")]
        capas = [f"[{i}:v]trim=start={desde}:duration={dur},setpts=PTS-STARTPTS,fps=30,"
                 f"scale=1920:1080:flags=neighbor,setsar=1,"
                 f"fade=t=in:st=0:d={FUNDIDO},fade=t=out:st={dur - FUNDIDO}:d={FUNDIDO}"]
        for t, tam, y, color in letreros:
            capas.append(letrero(t, tam, "70", y, 0.25, dur - 0.15, color))
        if tramo == "jefes" and partes[-1][1] != "jefes":
            filtros.append(cartel(PUENTE, "Y en el corazón de cada olvido...", 72) + "[puente]")
            partes.append(("[puente]", "jefes", PUENTE))
        filtros.append(",".join(capas) + f"[v{i}]")
        partes.append((f"[v{i}]", tramo, dur))
    filtros.append(cartel(FINAL, "MAISHA", 150, "Raíz · Sigilia · Asterhaul · El Valle del Ocaso", 44) + "[fin]")
    partes.append(("[fin]", "jefes", FINAL))
    filtros.append("".join(p[0] for p in partes) + f"concat=n={len(partes)}:v=1:a=0[video]")

    # la música: un tramo por cada cambio, fundiendo de uno a otro
    tramos = []
    for _, tramo, dur in partes:
        if tramos and tramos[-1][0] == tramo:
            tramos[-1][1] += dur
        else:
            tramos.append([tramo, dur])
    cruce = 1.2
    base = len(trozos)
    for k, (tramo, dur) in enumerate(tramos):
        entradas += ["-stream_loop", "-1", "-i", str(MUSICA / f"{MUSICA_DE[tramo]}.ogg")]
        extra = cruce if k < len(tramos) - 1 else 0.0
        filtros.append(f"[{base + k}:a]atrim=duration={dur + extra},asetpts=PTS-STARTPTS,"
                       f"aformat=sample_rates=44100:channel_layouts=stereo[m{k}]")
    voz = "[m0]"
    for k in range(1, len(tramos)):
        filtros.append(f"{voz}[m{k}]acrossfade=d={cruce}[x{k}]")
        voz = f"[x{k}]"
    total = sum(p[2] for p in partes)
    filtros.append(f"{voz}afade=t=in:d=0.8,afade=t=out:st={total - 2.5}:d=2.5[audio]")

    orden = ["ffmpeg", "-y", "-v", "error", *entradas, "-filter_complex", ";".join(filtros),
             "-map", "[video]", "-map", "[audio]", "-t", str(total),
             "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p",
             "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", salida]
    subprocess.run(orden, check=True)
    print(f"Tráiler: {salida} ({total:.1f} s)")


if __name__ == "__main__":
    main()
