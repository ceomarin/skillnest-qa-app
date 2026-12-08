
import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))


@pytest.fixture(autouse=True)
def entorno_aislado(monkeypatch):
    """Importar el servicio carga `.env`; cada prueba parte sin esas variables.

    `PROBAR_MODELO_REAL=1` conserva la clave para las pruebas de contrato del
    modelo real, que son las únicas que podrían usarla.
    """
    nombres = ["ENTORNO", "MODELO", "PERMITIR_RESPALDO"]
    if os.environ.get("PROBAR_MODELO_REAL") != "1":
        nombres.append("GEMINI_API_KEY")
    for nombre in nombres:
        monkeypatch.delenv(nombre, raising=False)
