
"""Gate 2: consulta RAG con autorizacion humana."""

import argparse
import json

from typing import TypedDict
from uuid import uuid4

from langgraph.graph import (
    StateGraph,
    START,
    END,
)

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command, interrupt

from registro_prompts import huella_prompt

from src.integracion_rag_bloque31 import (
    INSTRUCCIONES_SISTEMA,
)

from servicio_rag import (
    consultar,
    recuperar_demo,
    generar_demo,
    recuperar_real,
    generar_real,
)


class EstadoConsulta(TypedDict, total=False):
    pregunta: str
    k: int
    aprobado: bool
    estado: str
    resultado: dict


def construir_grafo_supervisado(
    recuperar,
    generar,
):
    """Protege la consulta con una interrupcion."""

    def supervisar(estado: EstadoConsulta):

        decision = interrupt({
            "accion": "autorizar_consulta_rag",
            "huella_prompt": huella_prompt(
                INSTRUCCIONES_SISTEMA
            ),
            "longitud_pregunta": len(
                estado["pregunta"]
            ),
            "k": estado["k"],
            "opciones": [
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
            "estado": (
                "autorizado"
                if decision
                else "no_autorizado"
            ),
        }

    def elegir_ruta(estado: EstadoConsulta):

        if estado["aprobado"] is True:
            return "ejecutar"

        return "rechazar"

    def ejecutar(estado: EstadoConsulta):

        # Este nodo solo es alcanzable
        # despues de una aprobacion.
        resultado = consultar(
            pregunta=estado["pregunta"],
            k=estado["k"],
            recuperar=recuperar,
            generar=generar,
        )

        return {
            "estado": "ejecutado",
            "resultado": resultado,
        }

    def rechazar(estado: EstadoConsulta):

        # No llama al recuperador ni al modelo.
        return {
            "estado": "rechazado",
            "resultado": {
                "estado": "rechazado_por_supervisor",
                "respuesta": (
                    "Consulta no autorizada "
                    "por la supervision humana."
                ),
                "fuentes": [],
            },
        }

    grafo = StateGraph(EstadoConsulta)

    grafo.add_node("supervisar", supervisar)
    grafo.add_node("ejecutar", ejecutar)
    grafo.add_node("rechazar", rechazar)

    grafo.add_edge(START, "supervisar")

    grafo.add_conditional_edges(
        "supervisar",
        elegir_ruta,
        {
            "ejecutar": "ejecutar",
            "rechazar": "rechazar",
        },
    )

    grafo.add_edge("ejecutar", END)
    grafo.add_edge("rechazar", END)

    return grafo.compile(
        checkpointer=InMemorySaver()
    )


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--modo",
        choices=("demo", "real"),
        default="demo",
    )

    parser.add_argument(
        "--pregunta",
        default=(
            "Que metadatos descriptivos permiten "
            "identificar un documento?"
        ),
    )

    parser.add_argument(
        "--k",
        type=int,
        choices=(3, 6),
        default=3,
    )

    args = parser.parse_args()

    recuperar = (
        recuperar_demo
        if args.modo == "demo"
        else recuperar_real
    )

    generar = (
        generar_demo
        if args.modo == "demo"
        else generar_real
    )

    aplicacion = construir_grafo_supervisado(
        recuperar,
        generar,
    )

    configuracion = {
        "configurable": {
            "thread_id": "gate2-" + uuid4().hex,
        }
    }

    print("\nGATE 2: CONSULTA SUPERVISADA")
    print("MODO:", args.modo.upper())

    resultado_inicial = aplicacion.invoke(
        {
            "pregunta": args.pregunta,
            "k": args.k,
            "aprobado": False,
            "estado": "pendiente",
        },
        config=configuracion,
    )

    if "__interrupt__" not in resultado_inicial:
        raise RuntimeError(
            "El grafo no se interrumpio."
        )

    print("\nSUPERVISION PENDIENTE")

    print(
        json.dumps(
            resultado_inicial[
                "__interrupt__"
            ][0].value,
            indent=2,
            ensure_ascii=False,
        )
    )

    print(
        "\nNo se ha ejecutado "
        "ninguna consulta RAG."
    )

    respuesta = input(
        "\nAutorizar consulta? [s/n]: "
    ).strip().lower()

    if respuesta not in ("s", "n"):
        print(
            "Decision invalida. "
            "La consulta permanece sin ejecutar."
        )
        return

    aprobado = respuesta == "s"

    resultado_final = aplicacion.invoke(
        Command(resume=aprobado),
        config=configuracion,
    )

    print("\nESTADO FINAL:")
    print(resultado_final["estado"])

    print("\nRESULTADO:")

    print(
        json.dumps(
            resultado_final["resultado"],
            indent=2,
            ensure_ascii=False,
        )
    )

    print(
        "\nGRAFO FINALIZADO:",
        aplicacion.get_state(
            configuracion
        ).next == (),
    )


if __name__ == "__main__":
    main()
