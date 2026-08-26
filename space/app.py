from pathlib import Path

import gradio as gr
import spaces

from core import convertir, descargar_audio_youtube, ffmpeg_path, nuevo_job


@spaces.GPU(duration=120)
def _convertir_archivo(archivo: str | None, formato: str) -> tuple[str | None, str]:
    if not archivo:
        return None, "Sube un archivo primero."
    if not ffmpeg_path():
        return None, "ffmpeg no está disponible en el servidor."

    entrada = Path(archivo)
    job = nuevo_job()
    destino = job / f"{entrada.stem}.{formato}"
    try:
        convertir(entrada, destino, formato)
    except Exception as e:
        return None, str(e)
    return str(destino), f"Conversión completada ({formato.upper()})."


@spaces.GPU(duration=180)
def _descargar_youtube(url: str, formato: str) -> tuple[str | None, str]:
    url = (url or "").strip()
    if not url:
        return None, "Pega un link de YouTube."
    if not ffmpeg_path():
        return None, "ffmpeg no está disponible en el servidor."

    job = nuevo_job()
    try:
        salida = descargar_audio_youtube(url, job, formato)
    except Exception as e:
        return None, str(e)
    return str(salida), f"Descarga completada ({formato.upper()})."


with gr.Blocks(title="Convertidor de Audio") as demo:
    gr.Markdown(
        "# Convertidor de Audio\n"
        "Convierte audio, extrae audio de video o descarga audio desde YouTube."
    )

    with gr.Tab("Convertir audio"):
        gr.Markdown("Sube un archivo de audio (MP3, WAV, M4A, AAC, FLAC, OGG, WMA...).")
        archivo_convertir = gr.File(label="Archivo de audio", file_types=["audio"])
        formato_convertir = gr.Radio(["mp3", "wav", "mp4"], value="mp3", label="Formato de salida")
        btn_convertir = gr.Button("Convertir", variant="primary")
        salida_convertir = gr.File(label="Descargar resultado")
        estado_convertir = gr.Textbox(label="Estado", interactive=False)
        btn_convertir.click(_convertir_archivo, [archivo_convertir, formato_convertir], [salida_convertir, estado_convertir])

    with gr.Tab("Extraer de video"):
        gr.Markdown("Sube un video (MP4, MOV, MKV, AVI, WEBM...) y descarga solo el audio.")
        archivo_video = gr.File(label="Archivo de video", file_types=["video"])
        formato_extraer = gr.Radio(["mp3", "wav"], value="mp3", label="Formato de salida")
        btn_extraer = gr.Button("Extraer audio", variant="primary")
        salida_extraer = gr.File(label="Descargar resultado")
        estado_extraer = gr.Textbox(label="Estado", interactive=False)
        btn_extraer.click(_convertir_archivo, [archivo_video, formato_extraer], [salida_extraer, estado_extraer])

    with gr.Tab("YouTube"):
        gr.Markdown("Pega un link de YouTube. Usa solo contenido que tengas derecho a descargar.")
        url_youtube = gr.Textbox(label="URL de YouTube", placeholder="https://www.youtube.com/watch?v=...")
        formato_youtube = gr.Radio(["mp3", "wav", "mp4"], value="mp3", label="Formato de salida")
        btn_youtube = gr.Button("Descargar", variant="primary")
        salida_youtube = gr.File(label="Descargar resultado")
        estado_youtube = gr.Textbox(label="Estado", interactive=False)
        btn_youtube.click(_descargar_youtube, [url_youtube, formato_youtube], [salida_youtube, estado_youtube])

if __name__ == "__main__":
    demo.launch()
