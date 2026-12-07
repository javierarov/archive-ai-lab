
"""
Gate 2: evaluación reproducible de recuperación documental.

Reutiliza los rankings de Chroma guardados en el Bloque 27.
No llama a Gemini ni modifica los resultados originales.
"""

import json
from math import isclose
from pathlib import Path

from src.metricas_recuperacion_bloque27 import (
    evaluar_caso,
    promediar,
)


RAIZ = Path(__file__).resolve().parent

RUTA_EVIDENCIA = (
    RAIZ / "resultados" / "evaluacion_rag_bloque27.json"
)

VALORES_K = (3, 5)


def evaluar_recuperacion():
    if not RUTA_EVIDENCIA.is_file():
        raise FileNotFoundError(
            f"No se encontró la evidencia: {RUTA_EVIDENCIA}"
        )

    with RUTA_EVIDENCIA.open(encoding="utf-8") as archivo:
        evidencia = json.load(archivo)

    casos = evidencia["resultados"]

    if not casos:
        raise ValueError("No hay consultas para evaluar.")

    if len(casos) != evidencia["total_preguntas"]:
        raise ValueError(
            "El número de consultas no coincide "
            "con el reporte original."
        )

    print("=" * 60)
    print("GATE 2: EVALUACIÓN DE RECUPERACIÓN")
    print("=" * 60)
    print("Colección:", evidencia["coleccion"])
    print("Modelo de embeddings:", evidencia["modelo"])
    print("Consultas:", len(casos))
    print("Fuente:", RUTA_EVIDENCIA.name)

    resultados = {}

    for k in VALORES_K:
        metricas = []

        print(f"\nRESULTADOS PARA k={k}")
        print("-" * 60)

        for numero, caso in enumerate(casos, start=1):
            ids = caso["ids_recuperados"][:k]
            relevantes = caso["ids_relevantes"]

            resultado = evaluar_caso(ids, relevantes)
            metricas.append(resultado)

            recall = resultado["recall"]
            texto_recall = (
                "N/A" if recall is None else f"{recall:.3f}"
            )

            print(
                f"Caso {numero:02d} | "
                f"Precision@{k}: {resultado['precision']:.3f} | "
                f"Recall@{k}: {texto_recall}"
            )

        promedios = {
            "precision": promediar(
                fila["precision"] for fila in metricas
            ),
            "recall": promediar(
                fila["recall"] for fila in metricas
            ),
            "f1": promediar(
                fila["f1"] for fila in metricas
            ),
        }

        # Comprobación contra las métricas guardadas.
        originales = evidencia["promedios"][f"k{k}"]

        for nombre, valor in promedios.items():
            if not isclose(
                valor,
                originales[nombre],
                rel_tol=1e-9,
                abs_tol=1e-12,
            ):
                raise AssertionError(
                    f"La métrica {nombre} para k={k} "
                    "no coincide con la evidencia original."
                )

        resultados[k] = promedios

    print("\n" + "=" * 60)
    print("RESUMEN COMPARATIVO")
    print("=" * 60)

    for k, promedios in resultados.items():
        print(
            f"k={k} | "
            f"Precision@k={promedios['precision']:.3f} | "
            f"Recall@k={promedios['recall']:.3f} | "
            f"F1={promedios['f1']:.3f}"
        )

    print("\nVALIDACIÓN: métricas coincidentes con el Bloque 27")
    print("SIN NUEVAS LLAMADAS A GEMINI")

    return resultados


if __name__ == "__main__":
    evaluar_recuperacion()
