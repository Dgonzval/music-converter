# Convertidor de Audio

Aplicación web local (Flask) para convertir audio, extraer audio de video y descargar audio desde YouTube.

## Funciones

- **Convertir audio**: sube un archivo (MP3, WAV, M4A, AAC, FLAC, OGG, WMA, OPUS, AIFF) y conviértelo a MP3, WAV o MP4.
- **Extraer de video**: sube un video (MP4, MOV, MKV, AVI, WEBM, FLV, WMV) y descarga solo su audio en MP3 o WAV.
- **YouTube**: pega un link de YouTube y descarga su audio en MP3, WAV o MP4.

## Requisitos

- Python 3.10+
- [ffmpeg](https://www.gyan.dev/ffmpeg/builds/) instalado y accesible (por ejemplo vía `winget install ffmpeg`)

## Instalación

```
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Uso

Interfaz web:

```
.\.venv\Scripts\python.exe app.py
```

Abre `http://127.0.0.1:5000` en el navegador.

También existe un script de línea de comandos (`convertir.py`) para convertir archivos `.m4a` o descargar de YouTube sin abrir el navegador:

```
python convertir.py cancion.m4a -f mp3
python convertir.py carpeta_con_m4a/ -f wav -o carpeta_salida/
python convertir.py -y "https://www.youtube.com/watch?v=XXXXXXX"
```

## Estructura del proyecto

```
app.py                 servidor Flask y endpoints
core.py                lógica de conversión (ffmpeg) y descarga (yt-dlp)
convertir.py           script de línea de comandos
requirements.txt       dependencias de Python
templates/index.html   interfaz web
static/style.css       estilos
static/app.js          lógica del frontend
storage/               archivos generados por la app web (ignorado por git, se limpia automáticamente tras 2 horas)
ejemplos/              audios de prueba locales (ignorado por git)
.venv/                 entorno virtual (ignorado por git)
.gitignore
```

## Notas

- Usa la descarga de YouTube solo con contenido que tengas derecho a descargar (videos propios, licencias libres, o uso personal permitido por ley).
- La app corre en `127.0.0.1` (solo accesible desde tu propia máquina).
- Las carpetas `storage/`, `ejemplos/` y `.venv/` están en `.gitignore`: no se suben al repositorio.
