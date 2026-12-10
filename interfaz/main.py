import asyncio
import json
import os
import urllib.error
import urllib.request

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse

API_URL = os.environ.get("API_URL", "http://api:8000")
# Mayor que el peor caso del modelo real en la API.
TIEMPO_ESPERA_SEGUNDOS = 90

app = FastAPI(title="Interfaz del copiloto de QA", version="0.1.0")

PAGINA = """<!doctype html>
<meta charset="utf-8">
<title>Copiloto de QA</title>
<h1>Copiloto de QA</h1>
<p>Pega una historia de usuario con sus criterios numerados después de
"Criterios:".</p>
<textarea id="hu" rows="8" cols="80"></textarea><br>
<button onclick="analizar()">Analizar</button>
<pre id="r"></pre>
<script>
async function analizar() {
  const r = await fetch("/analizar", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({hu: document.getElementById("hu").value}),
  });
  document.getElementById("r").textContent =
    r.status + "\\n" + JSON.stringify(await r.json(), null, 2);
}
</script>"""


def _reenviar(cuerpo: bytes) -> tuple[int, object]:
    peticion = urllib.request.Request(
        API_URL + "/hus",
        data=cuerpo,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(peticion, timeout=TIEMPO_ESPERA_SEGUNDOS) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read())
    except OSError:
        return 502, {
            "codigo": "api_no_disponible",
            "mensaje": "No se pudo contactar a la API.",
        }


@app.get("/", response_class=HTMLResponse)
def inicio():
    return PAGINA


@app.get("/salud")
def salud():
    return {"estado": "ok", "api": API_URL}


@app.post(
    "/analizar",
    description=(
        "Reenvía la HU a `POST /hus` de la API sin bloquear el servidor.\n"
        "\n"
        "La ruta no se llama `/hus` a propósito: si `API_URL` apuntara por error a la\n"
        "propia interfaz, una ruta igual se reenviaría a sí misma en bucle; así, el\n"
        "error es un 404 inmediato."
    ),
)
async def analizar(request: Request):
    estado, datos = await asyncio.to_thread(_reenviar, await request.body())
    return JSONResponse(datos, status_code=estado)
