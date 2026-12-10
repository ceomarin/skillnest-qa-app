import ensayo_demo as e


def test_si_el_servicio_no_arranca_ningun_paso_pasa_en_vacio():
    resultados, _, _ = e.ensayar({"con_modelo": None, "sin_modelo": None})
    assert len(resultados) == len(e.PASOS)
    assert not any(ok for _, _, ok, _ in resultados)


def test_hablar_mas_de_la_cuenta_no_cabe():
    ok, _ = e.tiempo(habla=70, servicio=0.0)
    assert not ok
    ok, _ = e.tiempo(habla=40, servicio=0.0)
    assert ok


def test_un_paso_con_la_respuesta_esperada_pasa():
    paso = e.PASOS[3]
    ok, _ = e.evaluar(paso, 404, '{"codigo":"no_encontrado"}', 0.1)
    assert ok


def test_un_estado_distinto_falla():
    ok, evidencia = e.evaluar(e.PASOS[3], 200, '{"codigo":"no_encontrado"}', 0.1)
    assert not ok
    assert "se esperaba 404" in evidencia


def test_un_texto_ausente_falla():
    ok, evidencia = e.evaluar(e.PASOS[3], 404, "{}", 0.1)
    assert not ok
    assert "no contiene" in evidencia


def test_una_respuesta_lenta_falla():
    ok, evidencia = e.evaluar(e.PASOS[3], 404, '{"codigo":"no_encontrado"}', 3.0)
    assert not ok
    assert "el tope es 2" in evidencia


# Adaptado: ninguna copia del ensayo puede leer la clave de un .env local.
def test_ninguna_copia_del_ensayo_recibe_la_clave(monkeypatch):
    vistos = []

    class Proceso:
        pid = 0

    def popen(orden, env, **_):
        vistos.append(env)
        return Proceso()

    monkeypatch.setenv("GEMINI_API_KEY", "valor-ficticio")
    monkeypatch.setattr(e.subprocess, "Popen", popen)
    monkeypatch.setattr(e, "pedir", lambda *a: (200, "", 0.0))
    for clave in e.PUERTOS:
        e.arrancar(clave)
    assert [v["GEMINI_API_KEY"] for v in vistos] == ["", ""]
