import argparse
import sys
from pathlib import Path

from pydub import AudioSegment
from yt_dlp import YoutubeDL


def convertir_archivo(ruta_entrada: Path, formato_salida: str, carpeta_salida: Path) -> None:
    salida = carpeta_salida / f"{ruta_entrada.stem}.{formato_salida}"
    audio = AudioSegment.from_file(ruta_entrada, format="m4a")
    audio.export(salida, format=formato_salida)
    print(f"OK: {ruta_entrada.name} -> {salida.name}")


def descargar_de_youtube(url: str, carpeta_salida: Path) -> None:
    carpeta_salida.mkdir(parents=True, exist_ok=True)
    opciones = {
        "format": "bestaudio/best",
        "outtmpl": str(carpeta_salida / "%(title)s.%(ext)s"),
        "noplaylist": True,
        "postprocessors": [{
            "key": "FFmpegExtractAudio",
            "preferredcodec": "mp3",
            "preferredquality": "192",
        }],
    }
    with YoutubeDL(opciones) as ydl:
        ydl.download([url])


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Convierte archivos de audio M4A a MP3 o WAV, o descarga audio de YouTube a MP3."
    )
    parser.add_argument(
        "entrada",
        type=Path,
        nargs="?",
        default=None,
        help="Archivo .m4a o carpeta que contiene archivos .m4a",
    )
    parser.add_argument(
        "-y", "--youtube",
        metavar="URL",
        default=None,
        help="Link de YouTube: descarga el audio y lo guarda como MP3",
    )
    parser.add_argument(
        "-f", "--formato",
        choices=["mp3", "wav"],
        default="mp3",
        help="Formato de salida (por defecto: mp3)",
    )
    parser.add_argument(
        "-o", "--salida",
        type=Path,
        default=None,
        help="Carpeta donde guardar los archivos convertidos (por defecto: misma carpeta de entrada)",
    )
    args = parser.parse_args()

    if args.youtube:
        carpeta_salida = args.salida or Path.cwd()
        try:
            descargar_de_youtube(args.youtube, carpeta_salida)
        except Exception as e:
            print(f"Error al descargar de YouTube: {e}", file=sys.stderr)
            sys.exit(1)
        return

    if args.entrada is None:
        parser.error("debes indicar 'entrada' o usar -y/--youtube")

    entrada: Path = args.entrada
    if not entrada.exists():
        print(f"Error: no existe la ruta '{entrada}'", file=sys.stderr)
        sys.exit(1)

    if entrada.is_dir():
        archivos = sorted(entrada.glob("*.m4a"))
        if not archivos:
            print(f"No se encontraron archivos .m4a en '{entrada}'", file=sys.stderr)
            sys.exit(1)
        carpeta_salida = args.salida or entrada
    else:
        if entrada.suffix.lower() != ".m4a":
            print("Error: el archivo de entrada debe tener extensión .m4a", file=sys.stderr)
            sys.exit(1)
        archivos = [entrada]
        carpeta_salida = args.salida or entrada.parent

    carpeta_salida.mkdir(parents=True, exist_ok=True)

    for archivo in archivos:
        try:
            convertir_archivo(archivo, args.formato, carpeta_salida)
        except Exception as e:
            print(f"Error al convertir '{archivo.name}': {e}", file=sys.stderr)


if __name__ == "__main__":
    main()
