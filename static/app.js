(() => {
  const tabs = document.querySelectorAll(".tab");
  const panels = document.querySelectorAll(".panel");

  tabs.forEach((tab) => {
    tab.addEventListener("click", () => {
      tabs.forEach((t) => { t.classList.remove("active"); t.setAttribute("aria-selected", "false"); });
      panels.forEach((p) => p.classList.remove("active"));
      tab.classList.add("active");
      tab.setAttribute("aria-selected", "true");
      document.getElementById(`panel-${tab.dataset.tab}`).classList.add("active");
    });
  });

  document.querySelectorAll(".formatos").forEach((grupo) => {
    grupo.querySelectorAll(".chip").forEach((chip) => {
      chip.addEventListener("click", () => {
        grupo.querySelectorAll(".chip").forEach((c) => c.classList.remove("selected"));
        chip.classList.add("selected");
      });
    });
  });

  function formatoSeleccionado(grupoNombre) {
    const grupo = document.querySelector(`.formatos[data-group="${grupoNombre}"]`);
    return grupo.querySelector(".chip.selected").dataset.formato;
  }

  function formatearTamano(bytes) {
    if (bytes < 1024) return `${bytes} B`;
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
    return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
  }

  function configurarSubida(nombre) {
    const dropzone = document.querySelector(`.dropzone[data-target="${nombre}"]`);
    const input = document.getElementById(`file-${nombre}`);
    const info = document.getElementById(`file-info-${nombre}`);
    const btn = document.getElementById(`btn-${nombre}`);
    let archivoActual = null;

    function seleccionar(archivo) {
      archivoActual = archivo;
      info.querySelector(".file-name").textContent = archivo.name;
      info.querySelector(".file-size").textContent = formatearTamano(archivo.size);
      info.hidden = false;
      dropzone.hidden = true;
      btn.disabled = false;
    }

    function limpiar() {
      archivoActual = null;
      input.value = "";
      info.hidden = true;
      dropzone.hidden = false;
      btn.disabled = true;
    }

    dropzone.addEventListener("click", () => input.click());
    input.addEventListener("change", () => {
      if (input.files[0]) seleccionar(input.files[0]);
    });

    ["dragover", "dragenter"].forEach((evento) => {
      dropzone.addEventListener(evento, (e) => {
        e.preventDefault();
        dropzone.classList.add("dragover");
      });
    });
    ["dragleave", "dragend", "drop"].forEach((evento) => {
      dropzone.addEventListener(evento, () => dropzone.classList.remove("dragover"));
    });
    dropzone.addEventListener("drop", (e) => {
      e.preventDefault();
      const archivo = e.dataTransfer.files[0];
      if (archivo) seleccionar(archivo);
    });

    info.querySelector(".remove-file").addEventListener("click", limpiar);

    return () => archivoActual;
  }

  function mostrarCargando(contenedor) {
    contenedor.innerHTML = `
      <div class="estado cargando">
        <div class="spinner"></div>
        <span>Procesando, esto puede tardar unos segundos...</span>
      </div>`;
  }

  function mostrarExito(contenedor, job, archivo) {
    const url = `/api/descargar/${encodeURIComponent(job)}/${encodeURIComponent(archivo)}`;
    contenedor.innerHTML = `
      <div class="estado ok">
        <span class="material-symbols-outlined">check_circle</span>
        <span class="file-name">${archivo}</span>
        <a class="descargar" href="${url}" download>
          <span class="material-symbols-outlined">download</span>
          Descargar
        </a>
      </div>`;
  }

  function mostrarError(contenedor, mensaje) {
    contenedor.innerHTML = `
      <div class="estado error">
        <span class="material-symbols-outlined">error</span>
        <span class="file-name">${mensaje}</span>
      </div>`;
  }

  async function enviarArchivo(url, archivo, formato, contenedor, boton) {
    const datos = new FormData();
    datos.append("archivo", archivo);
    datos.append("formato", formato);

    boton.disabled = true;
    mostrarCargando(contenedor);

    try {
      const respuesta = await fetch(url, { method: "POST", body: datos });
      const json = await respuesta.json();
      if (json.ok) {
        mostrarExito(contenedor, json.job, json.archivo);
      } else {
        mostrarError(contenedor, json.error || "Ocurrió un error inesperado");
      }
    } catch (err) {
      mostrarError(contenedor, "No se pudo conectar con el servidor");
    } finally {
      boton.disabled = false;
    }
  }

  const obtenerArchivoConvertir = configurarSubida("convertir");
  document.getElementById("btn-convertir").addEventListener("click", () => {
    const archivo = obtenerArchivoConvertir();
    if (!archivo) return;
    enviarArchivo(
      "/api/convertir-audio",
      archivo,
      formatoSeleccionado("convertir"),
      document.getElementById("resultado-convertir"),
      document.getElementById("btn-convertir")
    );
  });

  const obtenerArchivoExtraer = configurarSubida("extraer");
  document.getElementById("btn-extraer").addEventListener("click", () => {
    const archivo = obtenerArchivoExtraer();
    if (!archivo) return;
    enviarArchivo(
      "/api/extraer-audio",
      archivo,
      formatoSeleccionado("extraer"),
      document.getElementById("resultado-extraer"),
      document.getElementById("btn-extraer")
    );
  });

  document.getElementById("btn-youtube").addEventListener("click", async () => {
    const input = document.getElementById("input-youtube");
    const url = input.value.trim();
    const contenedor = document.getElementById("resultado-youtube");
    const boton = document.getElementById("btn-youtube");
    if (!url) {
      mostrarError(contenedor, "Ingresa un link de YouTube");
      return;
    }

    boton.disabled = true;
    mostrarCargando(contenedor);

    try {
      const respuesta = await fetch("/api/youtube", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ url, formato: formatoSeleccionado("youtube") }),
      });
      const json = await respuesta.json();
      if (json.ok) {
        mostrarExito(contenedor, json.job, json.archivo);
      } else {
        mostrarError(contenedor, json.error || "Ocurrió un error inesperado");
      }
    } catch (err) {
      mostrarError(contenedor, "No se pudo conectar con el servidor");
    } finally {
      boton.disabled = false;
    }
  });
})();
