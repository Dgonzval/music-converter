import os
from pathlib import Path

from flask import Flask, jsonify, render_template, request, send_from_directory

from core import (
    STORAGE_DIR,
    convertir,
    descargar_audio_youtube,
    ffmpeg_path,
    nuevo_job,
    sanitizar_nombre,
)

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 500 * 1024 * 1024  # 500 MB

FORMATOS_VALIDOS = {"mp3", "wav", "mp4"}
EXT_AUDIO_PERMITIDAS = {".mp3", ".wav", ".m4a", ".aac", ".flac", ".ogg", ".wma", ".opus", ".aiff"}
EXT_VIDEO_PERMITIDAS = {".mp4", ".mov", ".mkv", ".avi", ".webm", ".flv", ".wmv"}


@app.route("/")
def index():
    return render_template("index.html")


def _guardar_subida(archivo, carpeta: Path, extensiones_permitidas: set) -> Path:
    nombre = sanitizar_nombre(archivo.filename or "archivo")
    ext = Path(nombre).suffix.lower()
    if ext not in extensiones_permitidas:
        raise ValueError(f"Extensión no permitida: {ext or '(sin extensión)'}")
    ruta = carpeta / nombre
    archivo.save(ruta)
    return ruta


def _procesar_subida(extensiones_permitidas: set):
    formato = request.form.get("formato", "")
    archivo = request.files.get("archivo")
    if not archivo or formato not in FORMATOS_VALIDOS:
        return None, (jsonify(ok=False, error="Solicitud inválida"), 400)

    job = nuevo_job()
    try:
        entrada = _guardar_subida(archivo, job, extensiones_permitidas)
    except ValueError as e:
        return None, (jsonify(ok=False, error=str(e)), 400)

    salida = job / f"{entrada.stem}.{formato}"
    try:
        convertir(entrada, salida, formato)
    except Exception as e:
        return None, (jsonify(ok=False, error=str(e)), 500)

    return (job, salida), None


@app.route("/api/convertir-audio", methods=["POST"])
def api_convertir_audio():
    resultado, error = _procesar_subida(EXT_AUDIO_PERMITIDAS)
    if error:
        return error
    job, salida = resultado
    return jsonify(ok=True, job=job.name, archivo=salida.name)


@app.route("/api/extraer-audio", methods=["POST"])
def api_extraer_audio():
    resultado, error = _procesar_subida(EXT_VIDEO_PERMITIDAS)
    if error:
        return error
    job, salida = resultado
    return jsonify(ok=True, job=job.name, archivo=salida.name)


@app.route("/api/youtube", methods=["POST"])
def api_youtube():
    datos = request.get_json(silent=True) or {}
    url = (datos.get("url") or "").strip()
    formato = datos.get("formato", "mp3")
    if formato not in FORMATOS_VALIDOS:
        return jsonify(ok=False, error="Formato no soportado"), 400

    job = nuevo_job()
    try:
        salida = descargar_audio_youtube(url, job, formato)
    except ValueError as e:
        return jsonify(ok=False, error=str(e)), 400
    except Exception as e:
        return jsonify(ok=False, error=str(e)), 500

    return jsonify(ok=True, job=job.name, archivo=salida.name)


@app.route("/api/descargar/<job>/<path:nombre>")
def api_descargar(job, nombre):
    carpeta = (STORAGE_DIR / sanitizar_nombre(job)).resolve()
    if not carpeta.is_relative_to(STORAGE_DIR) or not carpeta.is_dir():
        return jsonify(ok=False, error="No encontrado"), 404
    return send_from_directory(carpeta, sanitizar_nombre(nombre), as_attachment=True)


if __name__ == "__main__":
    if not ffmpeg_path():
        print("ADVERTENCIA: no se encontró ffmpeg instalado. Las conversiones fallarán hasta instalarlo.")
    en_space = bool(os.environ.get("SPACE_ID"))
    host = os.environ.get("HOST", "0.0.0.0" if en_space else "127.0.0.1")
    port = int(os.environ.get("PORT", 7860 if en_space else 5000))
    app.run(host=host, port=port, debug=False)
