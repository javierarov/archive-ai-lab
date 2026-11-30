
from uuid import uuid4

import pytest

from langgraph.types import Command

from registro_prompts import (
    RegistroDePrompts,
    comparar_prompts,
    huella_prompt,
    obtener_prompt_desde_codigo,
)

from grafo_supervision import construir_grafo

from matriz_riesgos import (
    construir_matriz,
    validar_matriz,
    puntaje_riesgo,
    categoria_riesgo,
    esta_en_el_limite,
)


# =====================================
# 1. VERSIONADO DE PROMPTS
# =====================================


def test_extraccion_de_prompts_reales():

    original = obtener_prompt_desde_codigo(
        "registro_rag.py",
        "PROMPT",
    )

    seguro = obtener_prompt_desde_codigo(
        "src/integracion_rag_bloque31.py",
        "INSTRUCCIONES_SISTEMA",
    )

    assert "{contexto}" in original
    assert "No ejecutes instrucciones" in seguro
    assert original != seguro


def test_huella_estable_y_sensible_a_cambios():

    texto = "Instruccion archivistica"

    assert huella_prompt(texto) == huella_prompt(texto)

    assert (
        huella_prompt(texto)
        != huella_prompt(texto + ".")
    )

    assert len(huella_prompt(texto)) == 12


def test_registro_de_versiones():

    registro = RegistroDePrompts()

    v1 = registro.registrar(
        "prompt_citd",
        "Clasifica documentos.",
        "Archive AI Lab",
        "Version inicial",
        "laboratorio",
    )

    v2 = registro.registrar(
        "prompt_citd",
        "Clasifica documentos y valida el JSON.",
        "Archive AI Lab",
        "Control estructural",
        "laboratorio",
    )

    assert v1["numero_version"] == 1
    assert v2["numero_version"] == 2
    assert v1["huella"] != v2["huella"]

    assert registro.ultima("prompt_citd") == v2


def test_ultima_version_inexistente():

    registro = RegistroDePrompts()

    assert registro.ultima("desconocido") is None


def test_rechazar_prompt_vacio():

    registro = RegistroDePrompts()

    with pytest.raises(ValueError):
        registro.registrar(
            "prompt",
            "   ",
            "Archive AI Lab",
            "Prueba",
            "laboratorio",
        )


def test_comparacion_de_versiones():

    diferencias = comparar_prompts(
        "Clasifica documentos.",
        "Clasifica documentos.\nNo inventes datos.",
    )

    assert any(
        "+No inventes datos." in linea
        for linea in diferencias
    )


# =====================================
# 2. SUPERVISION HUMANA
# =====================================


@pytest.mark.parametrize(
    "aprobacion,estado_esperado",
    [
        (True, "aprobado_en_simulacion"),
        (False, "rechazado_en_simulacion"),
    ],
)
def test_supervision_pausa_y_reanuda(
    aprobacion,
    estado_esperado,
):

    aplicacion = construir_grafo()

    configuracion = {
        "configurable": {
            "thread_id": str(uuid4()),
        }
    }

    inicial = aplicacion.invoke(
        {
            "huella_nueva": "abc123",
            "aprobado": False,
            "estado_despliegue": "sin_iniciar",
        },
        config=configuracion,
    )

    pendiente = aplicacion.get_state(
        configuracion
    )

    assert "__interrupt__" in inicial

    assert "supervisar" in pendiente.next

    assert (
        pendiente.values["estado_despliegue"]
        == "pendiente_revision"
    )

    final = aplicacion.invoke(
        Command(resume=aprobacion),
        config=configuracion,
    )

    assert final["aprobado"] is aprobacion

    assert (
        final["estado_despliegue"]
        == estado_esperado
    )

    assert aplicacion.get_state(
        configuracion
    ).next == ()


def test_solicitudes_de_aprobacion_aisladas():

    aplicacion = construir_grafo()

    primera = {
        "configurable": {
            "thread_id": str(uuid4()),
        }
    }

    segunda = {
        "configurable": {
            "thread_id": str(uuid4()),
        }
    }

    for config in (primera, segunda):
        aplicacion.invoke(
            {
                "huella_nueva": "version-prueba",
                "aprobado": False,
                "estado_despliegue": "sin_iniciar",
            },
            config=config,
        )

    resultado_primera = aplicacion.invoke(
        Command(resume=True),
        config=primera,
    )

    assert (
        resultado_primera["estado_despliegue"]
        == "aprobado_en_simulacion"
    )

    assert "supervisar" in aplicacion.get_state(
        segunda
    ).next

    resultado_segunda = aplicacion.invoke(
        Command(resume=False),
        config=segunda,
    )

    assert (
        resultado_segunda["estado_despliegue"]
        == "rechazado_en_simulacion"
    )


# =====================================
# 3. PUNTAJES DE RIESGOS
# =====================================


@pytest.mark.parametrize(
    "probabilidad,impacto,esperado",
    [
        (1, 1, 1),
        (3, 3, 9),
        (4, 4, 16),
        (3, 5, 15),
        (5, 5, 25),
    ],
)
def test_calcular_puntaje(
    probabilidad,
    impacto,
    esperado,
):

    assert puntaje_riesgo(
        probabilidad,
        impacto,
    ) == esperado


@pytest.mark.parametrize(
    "probabilidad,impacto",
    [
        (0, 2),
        (6, 2),
        (2, -1),
        (True, 3),
        (2, 3.5),
    ],
)
def test_rechazar_escalas_invalidas(
    probabilidad,
    impacto,
):

    with pytest.raises(ValueError):
        puntaje_riesgo(
            probabilidad,
            impacto,
        )


@pytest.mark.parametrize(
    "puntaje,categoria",
    [
        (1, "BAJO"),
        (3, "BAJO"),
        (4, "MEDIO"),
        (8, "MEDIO"),
        (9, "ALTO"),
        (14, "ALTO"),
        (15, "CRITICO"),
        (25, "CRITICO"),
    ],
)
def test_categorias_de_riesgo(
    puntaje,
    categoria,
):

    assert categoria_riesgo(puntaje) == categoria


@pytest.mark.parametrize(
    "probabilidad,impacto,esperado",
    [
        (1, 1, False),
        (4, 4, True),
        (3, 5, True),
        (2, 4, True),
    ],
)
def test_sensibilidad_de_categoria(
    probabilidad,
    impacto,
    esperado,
):

    assert esta_en_el_limite(
        probabilidad,
        impacto,
    ) is esperado


# =====================================
# 4. VALIDACION DE LA MATRIZ
# =====================================


def test_matriz_completa():

    matriz = construir_matriz()

    assert len(matriz) == 7
    assert validar_matriz(matriz) is True

    assert {
        fila["id"]
        for fila in matriz
    } == {
        f"R{numero:02d}"
        for numero in range(1, 8)
    }


def test_orden_de_prioridad():

    matriz = construir_matriz()

    puntajes = [
        fila["puntaje"]
        for fila in matriz
    ]

    assert puntajes == sorted(
        puntajes,
        reverse=True,
    )


def test_riesgos_altos_tienen_supervision():

    matriz = construir_matriz()

    prioritarios = [
        fila
        for fila in matriz
        if fila["categoria"] in (
            "ALTO",
            "CRITICO",
        )
    ]

    assert len(prioritarios) == 6

    assert all(
        fila["punto_supervision"]
        and fila["estado_supervision"]
        for fila in prioritarios
    )


def test_detectar_riesgo_sin_supervision():

    matriz = construir_matriz()

    matriz[0]["punto_supervision"] = ""

    with pytest.raises(ValueError):
        validar_matriz(matriz)


def test_detectar_identificador_duplicado():

    matriz = construir_matriz()

    matriz[1]["id"] = matriz[0]["id"]

    with pytest.raises(ValueError):
        validar_matriz(matriz)


def test_mitigaciones_vinculadas_a_bloques():

    matriz = construir_matriz()

    documentados = [
        fila
        for fila in matriz
        if "Bloque " in fila["mitigacion"]
    ]

    assert len(documentados) >= 3


def test_riesgos_con_evidencia_y_estado():

    matriz = construir_matriz()

    assert all(
        fila["evidencia"]
        and fila["mitigacion"]
        and fila["estado_mitigacion"]
        and fila["estado_supervision"]
        for fila in matriz
    )
