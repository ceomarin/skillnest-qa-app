from servicio.fundamentacion import problemas_de_respaldo

FUENTE = "cancelacion-penalizaciones.md#0"
REGLA = [
    {
        "fuente": FUENTE,
        "texto": "Cancelar con menos de 24 horas suma 1 punto de penalización.",
    }
]


def caso(resultado, fuentes=(FUENTE,)):
    return {
        "criterio_id": "CA-1",
        "resultado_esperado": resultado,
        "fuentes": list(fuentes),
    }


def codigos(un_caso, fragmentos, criterio=""):
    problemas = problemas_de_respaldo(un_caso, fragmentos, criterio)
    return [codigo for codigo, _ in problemas]


def test_un_resultado_que_copia_la_regla_no_tiene_problemas():
    assert codigos(caso("Se suma 1 punto de penalización."), REGLA) == []


def test_una_cifra_que_no_esta_en_el_apoyo_se_detecta():
    assert codigos(caso("Se suman 3 puntos de penalización."), REGLA) == [
        "cifra_inventada"
    ]


def test_una_fuente_que_no_se_recupero_se_detecta():
    inventada = caso("Se suma 1 punto.", fuentes=["politica-cancelacion.md#0"])
    assert codigos(inventada, REGLA) == ["fuente_inventada"]


def test_las_cifras_del_nombre_de_un_documento_no_cuentan():
    respuesta = caso("Se suma 1 punto según politica-2024.md.")
    assert codigos(respuesta, REGLA) == ["fuente_inventada"]


def test_proponer_un_caso_sin_fragmentos_se_detecta():
    assert codigos(caso("La reserva queda cancelada.", fuentes=[]), []) == [
        "sin_respaldo"
    ]


def test_la_cifra_del_criterio_cuenta_como_respaldo():
    criterio = "Si cancelo con 2 horas de antelación, la reserva queda cancelada."
    assert (
        codigos(caso("La reserva queda cancelada a las 2 horas."), REGLA, criterio)
        == []
    )


def test_contrato_cada_problema_es_codigo_y_detalle_de_texto():
    problemas = problemas_de_respaldo(caso("Se suman 45 puntos.", fuentes=[]), [])
    assert problemas
    for problema in problemas:
        assert len(problema) == 2
        assert all(isinstance(parte, str) for parte in problema)


def test_limite_no_ve_una_cifra_escrita_con_letras():
    assert codigos(caso("Se suman tres puntos de penalización."), REGLA) == []
