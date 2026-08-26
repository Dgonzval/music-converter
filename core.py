import os
import re
import shutil
import subprocess
import time
import uuid
from pathlib import Path

from yt_dlp import YoutubeDL

BASE_DIR = Path(__file__).parent
STORAGE_DIR = (BASE_DIR / "storage").resolve()

FORMATOS_SALIDA = {
    "mp3": ["-vn", "-c:a", "libmp3lame", "-b:a", "192k"],
    "wav": ["-vn", "-c:a", "pcm_s16le"],
    "mp4": ["-vn", "-c:a", "aac", "-b:a", "192k"],
}

RE_YOUTUBE = re.compile(r"^https?://(www\.|m\.)?(youtube\.com|youtu\.be)/", re.IGNORECASE)
_CARACTERES_INVALIDOS = re.compile(r'[\\/:*?"<>|\r\n]')

_ffmpeg_cache: str | None = None


def _buscar_ffmpeg_winget() -> str | None:
    base = Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft" / "WinGet" / "Packages"
    if not base.is_dir():
        return None
    for carpeta in base.glob("Gyan.FFmpeg_*"):
        for exe in carpeta.rglob("ffmpeg.exe"):
            return str(exe)
    return None


def ffmpeg_path() -> str | None:
    global _ffmpeg_cache
    if _ffmpeg_cache:
        return _ffmpeg_cache
    ruta = shutil.which("ffmpeg")
    if not ruta:
        ruta = _buscar_ffmpeg_winget()
        if ruta:
            os.environ["PATH"] = str(Path(ruta).parent) + os.pathsep + os.environ.get("PATH", "")
    _ffmpeg_cache = ruta
    return ruta


def sanitizar_nombre(nombre: str, por_defecto: str = "archivo") -> str:
    nombre = Path(nombre).name
    limpio = _CARACTERES_INVALIDOS.sub("", nombre).strip(" .")
    return limpio or por_defecto


def nuevo_job() -> Path:
    STORAGE_DIR.mkdir(exist_ok=True)
    _limpiar_jobs_viejos()
    carpeta = STORAGE_DIR / uuid.uuid4().hex
    carpeta.mkdir()
    return carpeta


def _limpiar_jobs_viejos(max_horas: float = 2) -> None:
    ahora = time.time()
    for carpeta in STORAGE_DIR.iterdir():
        try:
            if carpeta.is_dir() and ahora - carpeta.stat().st_mtime > max_horas * 3600:
                shutil.rmtree(carpeta, ignore_errors=True)
        except OSError:
            pass


def _ejecutar_ffmpeg(args: list[str]) -> None:
    ffmpeg = ffmpeg_path()
    if not ffmpeg:
        raise RuntimeError("No se encontró ffmpeg instalado en el sistema.")
    resultado = subprocess.run(
        [ffmpeg, "-y", *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if resultado.returncode != 0:
        raise RuntimeError((resultado.stderr or "Error desconocido de ffmpeg")[-1500:])


def convertir(entrada: Path, salida: Path, formato: str) -> None:
    if formato not in FORMATOS_SALIDA:
        raise ValueError(f"Formato no soportado: {formato}")
    _ejecutar_ffmpeg(["-i", str(entrada), *FORMATOS_SALIDA[formato], str(salida)])


def descargar_audio_youtube(url: str, carpeta: Path, formato: str) -> Path:
    if formato not in FORMATOS_SALIDA:
        raise ValueError(f"Formato no soportado: {formato}")
    if not RE_YOUTUBE.match(url):
        raise ValueError("Ingresa un link válido de YouTube")

    ffmpeg = ffmpeg_path()
    if not ffmpeg:
        raise RuntimeError("No se encontró ffmpeg instalado en el sistema.")

    opciones = {
        "format": "bestaudio/best",
        "outtmpl": str(carpeta / "descarga.%(ext)s"),
        "noplaylist": True,
        "quiet": True,
        "no_warnings": True,
        "ffmpeg_location": str(Path(ffmpeg).parent),
    }
    with YoutubeDL(opciones) as ydl:
        info = ydl.extract_info(url, download=True)
        archivo_descargado = Path(ydl.prepare_filename(info))

    titulo = sanitizar_nombre(info.get("title") or "audio")
    salida = carpeta / f"{titulo}.{formato}"
    convertir(archivo_descargado, salida, formato)
    return salida
