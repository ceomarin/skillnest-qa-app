"""Ejecuta los casos de `casos.py` desde dentro, sin servidor ni red."""

import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from casos import CASOS, ejecutar_caso
from servicio.main import app

# Una excepción interna llega como respuesta 500, igual que en el servicio real.
cliente = TestClient(app, raise_server_exceptions=False)


@pytest.fixture(autouse=True)
def modelo_simulado(monkeypatch):
    """La suite no llama a la API, aunque el entorno pida otro modelo."""
    monkeypatch.setenv("MODELO", "simulado")


@pytest.mark.parametrize("caso", CASOS, ids=[str(caso["id"]) for caso in CASOS])
def test_caso(caso):
    ok, estado, cuerpo = ejecutar_caso(cliente, caso)
    assert ok, (
        f"{caso['id']}: esperado {caso['estado']} con "
        f"{caso['contiene']!r}, obtenido {estado}: {cuerpo[:200]}"
    )
