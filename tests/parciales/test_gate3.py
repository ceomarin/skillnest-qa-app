from pathlib import Path

import rubrica_gate3 as r
import verificar_gate3 as g


def perfectos():
    return {nombre: (1, 1) for nombre in g.FUENTES}


def test_los_pesos_suman_cien():
    assert sum(c["peso"] for c in r.CRITERIOS) == 100


def test_toda_fuente_de_la_rubrica_tiene_un_comando_y_al_reves():
    de_la_rubrica = {f for c in r.CRITERIOS for f in c["fuentes"]} | {
        f for nc in r.NO_COMPENSABLES for f in nc["fuentes"]
    }
    assert de_la_rubrica == set(g.FUENTES)


def test_cada_comando_apunta_a_un_archivo_que_existe():
    for orden, _ in g.FUENTES.values():
        archivos = [p for p in orden if p.endswith(".py")]
        for archivo in archivos:
            assert Path(archivo).is_file(), archivo


def test_una_fuente_a_medias_resta_solo_su_parte():
    resultados = perfectos()
    resultados["readme"] = (4, 8)
    por_id = {c["id"]: p for c, p, _ in g.puntuar(resultados)}
    assert por_id["C7"] == 5 * (0.5 + 1) / 2
    assert por_id["C1"] == 10


def test_un_criterio_sin_evidencia_vale_cero():
    resultados = {
        f: v for f, v in perfectos().items() if f not in ("readme", "transferencia")
    }
    por_id = {c["id"]: p for c, p, _ in g.puntuar(resultados)}
    assert por_id["C7"] == 0


def test_un_secreto_expuesto_no_se_compensa_con_el_resto():
    resultados = perfectos()
    resultados["secretos"] = (4, 5)
    fallan = g.no_compensables_que_fallan(resultados)
    assert [nc["id"] for nc, _ in fallan] == ["NC-4"]
    assert g.decidir(95.0, fallan, [])[0] == "NO APRUEBA"


def test_sin_evidencia_de_un_no_compensable_tambien_falla():
    resultados = perfectos()
    del resultados["secretos"]
    fallan = g.no_compensables_que_fallan(resultados)
    assert "sin evidencia" in fallan[0][1]
    # lo que solo confirma el evaluador no lo decide ningún programa
    assert "NC-3" not in [nc["id"] for nc, _ in fallan]
    assert [i for i, _ in g.confirma_el_evaluador()] == ["NC-3", "NC-4"]
