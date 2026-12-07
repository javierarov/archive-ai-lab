
"""Bloque 36: ejecución de casos desde un cliente HTTP externo."""

import sys

import httpx2

from casos import CASOS, ejecutar_caso


BASE_URL = "http://127.0.0.1:8765"


def ejecutar_tabla(base_url=BASE_URL):
    """Ejecuta todos los casos contra un servidor en marcha."""

    resultados = []

    with httpx2.Client(
        base_url=base_url,
        timeout=10.0,
    ) as cliente:
        for caso in CASOS:
            correcto, estado, cuerpo = ejecutar_caso(
                cliente,
                caso,
            )

            resultados.append({
                "caso": caso,
                "correcto": correcto,
                "estado_obtenido": estado,
                "cuerpo": cuerpo,
            })

    return resultados


def main():
    try:
        resultados = ejecutar_tabla()
    except httpx2.RequestError as error:
        print(
            "No fue posible conectar con el servicio: "
            f"{type(error).__name__}"
        )
        return 1

    for resultado in resultados:
        caso = resultado["caso"]
        estado = (
            "PASA" if resultado["correcto"] else "FALLA"
        )

        print(
            f"{estado} {caso['id']}: "
            f"esperado {caso['estado']}, "
            f"obtenido {resultado['estado_obtenido']}"
        )

    aprobados = sum(
        resultado["correcto"]
        for resultado in resultados
    )

    print(
        f"\nResultado externo: "
        f"{aprobados}/{len(resultados)} casos aprobados"
    )

    return 0 if aprobados == len(resultados) else 1


if __name__ == "__main__":
    sys.exit(main())
