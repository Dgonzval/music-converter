from pathlib import Path

import gradio as gr
import spaces

from core import convertir, descargar_audio_youtube, ffmpeg_path, nuevo_job

CUSTOM_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

:root {
  --accent: #6366f1;
  --accent-soft: #818cf8;
  --accent-glow: rgba(99, 102, 241, 0.35);
  --surface: rgba(255, 255, 255, 0.06);
  --surface-hover: rgba(255, 255, 255, 0.09);
  --border: rgba(255, 255, 255, 0.12);
  --text-muted: rgba(255, 255, 255, 0.62);
  --success: #34d399;
  --error: #f87171;
}

.gradio-container {
  max-width: 1080px !important;
  width: 95% !important;
  margin: 0 auto !important;
  font-family: 'Inter', system-ui, sans-serif !important;
  padding: 0 1.25rem !important;
}

/* Fondo con gradiente animado */
.gradio-container .main {
  background:
    radial-gradient(ellipse 80% 50% at 50% -20%, rgba(99, 102, 241, 0.25), transparent),
    radial-gradient(ellipse 60% 40% at 100% 100%, rgba(168, 85, 247, 0.15), transparent),
    radial-gradient(ellipse 50% 30% at 0% 80%, rgba(59, 130, 246, 0.12), transparent),
    #0f0f14 !important;
  min-height: 100vh;
}

/* Hero */
.hero {
  text-align: center;
  padding: 2.5rem 1rem 1.5rem;
}
.hero-badge {
  display: inline-flex;
  align-items: center;
  gap: 0.4rem;
  padding: 0.35rem 0.9rem;
  border-radius: 999px;
  background: var(--surface);
  border: 1px solid var(--border);
  font-size: 0.75rem;
  font-weight: 600;
  letter-spacing: 0.04em;
  text-transform: uppercase;
  color: var(--accent-soft);
  margin-bottom: 1rem;
}
.hero h1 {
  font-size: 2.4rem;
  font-weight: 700;
  margin: 0 0 0.6rem;
  background: linear-gradient(135deg, #fff 30%, var(--accent-soft));
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}
.hero p {
  color: var(--text-muted);
  font-size: 1rem;
  max-width: 640px;
  margin: 0 auto;
  line-height: 1.6;
}
.hero-icons {
  display: flex;
  justify-content: center;
  gap: 1.5rem;
  margin-top: 1.5rem;
}
.hero-icon-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.3rem;
  font-size: 0.75rem;
  color: var(--text-muted);
}
.hero-icon-item span:first-child {
  font-size: 1.5rem;
}

/* Tabs */
.tab-nav button {
  font-family: 'Inter', sans-serif !important;
  font-weight: 600 !important;
  font-size: 0.875rem !important;
  border-radius: 10px 10px 0 0 !important;
  padding: 0.75rem 1.25rem !important;
  transition: all 0.2s ease !important;
}
.tab-nav button.selected {
  background: var(--surface) !important;
  border-bottom: 2px solid var(--accent) !important;
  color: #fff !important;
}

/* Panel cards */
.panel-card {
  background: var(--surface) !important;
  border: 1px solid var(--border) !important;
  border-radius: 16px !important;
  padding: 1.75rem !important;
  backdrop-filter: blur(12px);
}
.panel-desc {
  color: var(--text-muted) !important;
  font-size: 0.9rem !important;
  margin-bottom: 1.25rem !important;
  line-height: 1.5 !important;
}

/* File upload zone */
.panel-card .wrap.svelte-1cl284s,
.panel-card .upload-container {
  border: 2px dashed var(--border) !important;
  border-radius: 14px !important;
  background: rgba(255,255,255,0.02) !important;
  transition: border-color 0.2s, background 0.2s !important;
}
.panel-card .wrap.svelte-1cl284s:hover {
  border-color: var(--accent-soft) !important;
  background: rgba(99, 102, 241, 0.06) !important;
}

/* Radio chips */
.format-chips .wrap {
  gap: 0.5rem !important;
}
.format-chips label {
  background: var(--surface) !important;
  border: 1px solid var(--border) !important;
  border-radius: 999px !important;
  padding: 0.45rem 1.1rem !important;
  font-weight: 600 !important;
  font-size: 0.8rem !important;
  text-transform: uppercase !important;
  letter-spacing: 0.03em !important;
  transition: all 0.2s ease !important;
  cursor: pointer !important;
}
.format-chips label:hover {
  border-color: var(--accent-soft) !important;
  background: var(--surface-hover) !important;
}
.format-chips input:checked + span,
.format-chips label.selected {
  background: linear-gradient(135deg, var(--accent), #a855f7) !important;
  border-color: transparent !important;
  color: #fff !important;
  box-shadow: 0 4px 14px var(--accent-glow) !important;
}

/* Botones principales */
.primary-btn button {
  width: 100% !important;
  padding: 0.85rem !important;
  border-radius: 12px !important;
  font-weight: 600 !important;
  font-size: 0.95rem !important;
  background: linear-gradient(135deg, var(--accent), #a855f7) !important;
  border: none !important;
  box-shadow: 0 4px 20px var(--accent-glow) !important;
  transition: transform 0.15s, box-shadow 0.15s !important;
}
.primary-btn button:hover {
  transform: translateY(-1px) !important;
  box-shadow: 0 6px 28px var(--accent-glow) !important;
}

/* Estado */
.status-box textarea {
  border-radius: 10px !important;
  font-size: 0.875rem !important;
  font-weight: 500 !important;
  border: 1px solid var(--border) !important;
  background: rgba(255,255,255,0.03) !important;
}
.status-box.ok textarea {
  border-color: rgba(52, 211, 153, 0.4) !important;
  color: var(--success) !important;
}
.status-box.error textarea {
  border-color: rgba(248, 113, 113, 0.4) !important;
  color: var(--error) !important;
}

/* Resultado descarga */
.result-row {
  width: 100% !important;
  gap: 0.75rem !important;
}
.result-file,
.result-file .block,
.result-file .wrap {
  width: 100% !important;
  min-width: 0 !important;
}
.result-file .file-preview,
.panel-card .file-preview {
  border-radius: 12px !important;
  border: 1px solid var(--border) !important;
  background: rgba(52, 211, 153, 0.08) !important;
  width: 100% !important;
}
.panel-card .file-name,
.result-file .file-name,
.panel-card .file-preview span,
.result-file .file-preview span {
  white-space: normal !important;
  word-break: break-word !important;
  overflow: visible !important;
  text-overflow: unset !important;
  max-width: 100% !important;
  line-height: 1.4 !important;
}
.status-box {
  width: 100% !important;
}
.status-box textarea {
  min-height: 2.75rem !important;
}

/* Footer */
.footer-note {
  text-align: center;
  padding: 1.5rem 1rem 2rem;
  font-size: 0.78rem;
  color: var(--text-muted);
  line-height: 1.5;
}

/* Labels */
.panel-card label span {
  font-weight: 600 !important;
  font-size: 0.8rem !important;
  text-transform: uppercase !important;
  letter-spacing: 0.04em !important;
  color: var(--text-muted) !important;
}

@media (max-width: 640px) {
  .hero h1 { font-size: 1.75rem; }
  .hero-icons { gap: 1rem; }
}
"""

THEME = gr.themes.Base(
    primary_hue=gr.themes.colors.indigo,
    secondary_hue=gr.themes.colors.purple,
    neutral_hue=gr.themes.colors.gray,
    font=gr.themes.GoogleFont("Inter"),
).set(
    body_background_fill="#0f0f14",
    body_background_fill_dark="#0f0f14",
    block_background_fill="transparent",
    block_background_fill_dark="transparent",
    block_border_width="0",
    block_label_text_color="rgba(255,255,255,0.62)",
    block_label_text_color_dark="rgba(255,255,255,0.62)",
    block_title_text_color="#ffffff",
    block_title_text_color_dark="#ffffff",
    input_background_fill="rgba(255,255,255,0.05)",
    input_background_fill_dark="rgba(255,255,255,0.05)",
    input_border_color="rgba(255,255,255,0.12)",
    input_border_color_dark="rgba(255,255,255,0.12)",
    button_primary_background_fill="linear-gradient(135deg, #6366f1, #a855f7)",
    button_primary_background_fill_dark="linear-gradient(135deg, #6366f1, #a855f7)",
    button_primary_text_color="#ffffff",
    button_primary_text_color_dark="#ffffff",
)


def _estado_clase(mensaje: str) -> dict:
    if not mensaje:
        return gr.update(value="", elem_classes=["status-box"])
    if "completad" in mensaje.lower():
        return gr.update(value=f"✓  {mensaje}", elem_classes=["status-box", "ok"])
    if any(x in mensaje.lower() for x in ("error", "no ", "sube", "pega", "inválid", "disponible")):
        return gr.update(value=f"✕  {mensaje}", elem_classes=["status-box", "error"])
    return gr.update(value=mensaje, elem_classes=["status-box"])


@spaces.GPU(duration=120)
def _convertir_archivo(archivo: str | None, formato: str) -> tuple[str | None, dict]:
    if not archivo:
        return None, _estado_clase("Sube un archivo primero.")
    if not ffmpeg_path():
        return None, _estado_clase("ffmpeg no está disponible en el servidor.")

    entrada = Path(archivo)
    job = nuevo_job()
    destino = job / f"{entrada.stem}.{formato}"
    try:
        convertir(entrada, destino, formato)
    except Exception as e:
        return None, _estado_clase(str(e))
    return str(destino), _estado_clase(f"Conversión completada — {formato.upper()}")


@spaces.GPU(duration=180)
def _descargar_youtube(url: str, formato: str) -> tuple[str | None, dict]:
    url = (url or "").strip()
    if not url:
        return None, _estado_clase("Pega un link de YouTube.")
    if not ffmpeg_path():
        return None, _estado_clase("ffmpeg no está disponible en el servidor.")

    job = nuevo_job()
    try:
        salida = descargar_audio_youtube(url, job, formato)
    except Exception as e:
        return None, _estado_clase(str(e))
    return str(salida), _estado_clase(f"Descarga completada — {formato.upper()}")


def _panel_convertir():
    gr.Markdown(
        "Sube un archivo de audio y elige el formato de salida.",
        elem_classes=["panel-desc"],
    )
    archivo = gr.File(
        label="Archivo de audio",
        file_types=["audio"],
        file_count="single",
    )
    formato = gr.Radio(
        ["mp3", "wav", "mp4"],
        value="mp3",
        label="Formato de salida",
        elem_classes=["format-chips"],
    )
    btn = gr.Button("Convertir audio", variant="primary", elem_classes=["primary-btn"])
    with gr.Column(elem_classes=["result-row"]):
        estado = gr.Textbox(label="Estado", interactive=False, elem_classes=["status-box"])
        salida = gr.File(label="Descargar resultado", elem_classes=["result-file"])
    btn.click(
        _convertir_archivo,
        [archivo, formato],
        [salida, estado],
        show_progress="full",
    )


def _panel_video():
    gr.Markdown(
        "Sube un video y extrae solo la pista de audio.",
        elem_classes=["panel-desc"],
    )
    archivo = gr.File(
        label="Archivo de video",
        file_types=["video"],
        file_count="single",
    )
    formato = gr.Radio(
        ["mp3", "wav"],
        value="mp3",
        label="Formato de salida",
        elem_classes=["format-chips"],
    )
    btn = gr.Button("Extraer audio", variant="primary", elem_classes=["primary-btn"])
    with gr.Column(elem_classes=["result-row"]):
        estado = gr.Textbox(label="Estado", interactive=False, elem_classes=["status-box"])
        salida = gr.File(label="Descargar resultado", elem_classes=["result-file"])
    btn.click(
        _convertir_archivo,
        [archivo, formato],
        [salida, estado],
        show_progress="full",
    )


def _panel_youtube():
    gr.Markdown(
        "Pega un enlace de YouTube para descargar el audio.",
        elem_classes=["panel-desc"],
    )
    url = gr.Textbox(
        label="URL de YouTube",
        placeholder="https://www.youtube.com/watch?v=...",
        max_lines=1,
    )
    formato = gr.Radio(
        ["mp3", "wav", "mp4"],
        value="mp3",
        label="Formato de salida",
        elem_classes=["format-chips"],
    )
    btn = gr.Button("Descargar audio", variant="primary", elem_classes=["primary-btn"])
    with gr.Column(elem_classes=["result-row"]):
        estado = gr.Textbox(label="Estado", interactive=False, elem_classes=["status-box"])
        salida = gr.File(label="Descargar resultado", elem_classes=["result-file"])
    btn.click(
        _descargar_youtube,
        [url, formato],
        [salida, estado],
        show_progress="full",
    )


with gr.Blocks(title="Convertidor de Audio", theme=THEME, css=CUSTOM_CSS) as demo:
    gr.HTML(
        """
        <div class="hero">
          <div class="hero-badge">✦ Audio Toolkit</div>
          <h1>Convertidor de Audio</h1>
          <p>Convierte formatos, extrae audio de video o descarga desde YouTube — todo en un solo lugar.</p>
          <div class="hero-icons">
            <div class="hero-icon-item"><span>🎵</span><span>Convertir</span></div>
            <div class="hero-icon-item"><span>🎬</span><span>Extraer</span></div>
            <div class="hero-icon-item"><span>▶️</span><span>YouTube</span></div>
          </div>
        </div>
        """
    )

    with gr.Tabs():
        with gr.Tab("🎵  Convertir"):
            with gr.Group(elem_classes=["panel-card"]):
                _panel_convertir()
        with gr.Tab("🎬  Extraer"):
            with gr.Group(elem_classes=["panel-card"]):
                _panel_video()
        with gr.Tab("▶️  YouTube"):
            with gr.Group(elem_classes=["panel-card"]):
                _panel_youtube()

    gr.HTML(
        """
        <div class="footer-note">
          Usa la descarga de YouTube solo con contenido que tengas derecho a descargar.<br>
          Los archivos temporales se eliminan automáticamente tras 2 horas.
        </div>
        """
    )

if __name__ == "__main__":
    demo.launch()
