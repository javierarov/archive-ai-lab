
from typing import TypedDict
from uuid import uuid4

from langgraph.graph import (
    StateGraph,
    START,
    END,
)

from langgraph.checkpoint.memory import (
    InMemorySaver,
)

from langgraph.types import (
    Command,
    interrupt,
)

from registro_prompts import (
    obtener_prompt_desde_codigo,
    huella_prompt,
)


class EstadoDespliegue(TypedDict):
    huella_nueva: str
    aprobado: bool
    estado_despliegue: str


def proponer_version(estado: EstadoDespliegue):

    print(
        "Version propuesta:",
        estado["huella_nueva"],
    )

    return {
        "estado_despliegue": "pendiente_revision",
    }


def punto_supervision(estado: EstadoDespliegue):

    decision = interrupt({
        "motivo": (
            "Aprobar nueva version del "
            "prompt archivistico"
        ),
        "huella_propuesta": estado[
            "huella_nueva"
        ],
        "acciones": [
            "aprobar",
            "rechazar",
        ],
    })

    if type(decision) is not bool:
        raise ValueError(
            "La decision debe ser True o False."
        )

    return {
        "aprobado": decision,
    }


def aplicar_decision(estado: EstadoDespliegue):

    if estado["aprobado"]:

        print(
            "APROBADO:",
            estado["huella_nueva"],
        )

        return {
            "estado_despliegue": (
                "aprobado_en_simulacion"
            ),
        }

    print(
        "RECHAZADO:",
        estado["huella_nueva"],
    )

    return {
        "estado_despliegue": (
            "rechazado_en_simulacion"
        ),
    }


def construir_grafo():

    grafo = StateGraph(EstadoDespliegue)

    grafo.add_node(
        "proponer",
        proponer_version,
    )

    grafo.add_node(
        "supervisar",
        punto_supervision,
    )

    grafo.add_node(
        "aplicar",
        aplicar_decision,
    )

    grafo.add_edge(START, "proponer")
    grafo.add_edge("proponer", "supervisar")
    grafo.add_edge("supervisar", "aplicar")
    grafo.add_edge("aplicar", END)

    return grafo.compile(
        checkpointer=InMemorySaver()
    )


def probar_camino(
    aplicacion,
    huella,
    aprobacion,
):

    identificador = (
        "bloque32-" + uuid4().hex
    )

    configuracion = {
        "configurable": {
            "thread_id": identificador,
        }
    }

    print("\n" + "=" * 60)
    print(
        "CAMINO:",
        "APROBACION"
        if aprobacion
        else "RECHAZO",
    )

    resultado_inicial = aplicacion.invoke(
        {
            "huella_nueva": huella,
            "aprobado": False,
            "estado_despliegue": "sin_iniciar",
        },
        config=configuracion,
    )

    estado_pausado = aplicacion.get_state(
        configuracion
    )

    print(
        "Nodos pendientes:",
        estado_pausado.next,
    )

    print(
        "Estado antes de aprobar:",
        estado_pausado.values[
            "estado_despliegue"
        ],
    )

    assert "supervisar" in estado_pausado.next

    assert (
        estado_pausado.values[
            "estado_despliegue"
        ]
        == "pendiente_revision"
    )

    assert "__interrupt__" in resultado_inicial

    print(
        "SUPERVISION PENDIENTE:",
        resultado_inicial["__interrupt__"][0].value,
    )

    # La decision humana se simula.
    # No se despliega ningun prompt real.

    resultado_final = aplicacion.invoke(
        Command(resume=aprobacion),
        config=configuracion,
    )

    esperado = (
        "aprobado_en_simulacion"
        if aprobacion
        else "rechazado_en_simulacion"
    )

    assert (
        resultado_final["estado_despliegue"]
        == esperado
    )

    assert (
        resultado_final["aprobado"]
        is aprobacion
    )

    print(
        "RESULTADO FINAL:",
        resultado_final[
            "estado_despliegue"
        ],
    )

    print(
        "GRAFO FINALIZADO:",
        aplicacion.get_state(
            configuracion
        ).next == (),
    )

    return resultado_final


def main():

    prompt = obtener_prompt_desde_codigo(
        "src/integracion_rag_bloque31.py",
        "INSTRUCCIONES_SISTEMA",
    )

    huella = huella_prompt(prompt)

    print("BLOQUE 32: SUPERVISION HUMANA")
    print("=" * 60)

    print("Huella propuesta:", huella)

    aplicacion = construir_grafo()

    aprobar = probar_camino(
        aplicacion,
        huella,
        aprobacion=True,
    )

    rechazar = probar_camino(
        aplicacion,
        huella,
        aprobacion=False,
    )

    assert (
        aprobar["estado_despliegue"]
        == "aprobado_en_simulacion"
    )

    assert (
        rechazar["estado_despliegue"]
        == "rechazado_en_simulacion"
    )

    print("\n" + "=" * 60)
    print("AMBOS CAMINOS VERIFICADOS")
    print("SIN DESPLIEGUES REALES")
    print("SIN LLAMADAS A GEMINI")


if __name__ == "__main__":
    main()

