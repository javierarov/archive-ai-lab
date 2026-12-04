
"""Bloque 34: resumen de cobertura y presupuesto."""

from ficha_datos import cargar


def resumen(ficha):
    rf = ficha["rf"]
    rnf = ficha["rnf"]
    cajones = ficha["cajones"]
    criterios = ficha["criterios"]
    hitos = ficha["hitos"]

    cubiertos = {c["cubre"] for c in criterios}
    ids_criterios = {c["id"] for c in criterios}

    exigidos = (
        set(cajones["Imprescindible"])
        | set(rnf)
    )

    sin_criterio = sorted(exigidos - cubiertos)

    criterios_sin_hito = sorted(
        ids_criterios
        - {
            cid
            for h in hitos
            for cid in h["criterios"]
        }
    )

    total = sum(h["horas"] for h in hitos)
    tope = ficha["disponibles"] - ficha["margen"]

    print(f"RF: {len(rf)} | RNF: {len(rnf)}")
    print(
        "Alcance: imprescindibles",
        len(cajones["Imprescindible"]),
        "| deseables",
        len(cajones["Deseable"]),
        "| fuera de alcance",
        len(cajones["Fuera de alcance"]),
    )

    print("Criterios de aceptación:", len(criterios))

    print(
        "Imprescindibles y RNF sin criterio:",
        ", ".join(sin_criterio) or "ninguno",
    )

    print(
        f"Hitos: {len(hitos)} | "
        f"Horas planificadas: {total:.1f} "
        f"de {tope:.1f} h posibles"
    )

    print(
        "Criterios sin hito:",
        ", ".join(criterios_sin_hito) or "ninguno",
    )

    hitos_sin_criterio = [
        h["id"]
        for h in hitos
        if not h["criterios"]
    ]

    print(
        "Hitos sin criterio:",
        ", ".join(hitos_sin_criterio) or "ninguno",
    )


if __name__ == "__main__":
    resumen(cargar())

