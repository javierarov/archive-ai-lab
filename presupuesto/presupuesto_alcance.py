
"""Bloque 33: estimacion y recorte del MVP."""

FACTOR_NOVEDAD = 1.5
HORAS_DISPONIBLES = 20
RESERVA_PRUEBAS_DOCS = 0.30
MARGEN_IMPREVISTOS = 0.20

CAPAS_OBLIGATORIAS = {
    "api",
    "rag",
    "contenedor",
}

funcionalidades = [
    {
        "id": "RF-01",
        "nombre": "Servicio HTTP con FastAPI",
        "horas": 2,
        "capa": "api",
        "tipo": "imprescindible",
        "novedad": True,
        "sistema_real": False,
    },
    {
        "id": "RF-02",
        "nombre": "Consulta RAG con citas",
        "horas": 2,
        "capa": "rag",
        "tipo": "imprescindible",
        "novedad": False,
        "sistema_real": False,
    },
    {
        "id": "RF-03",
        "nombre": "Abstencion sin contexto seguro",
        "horas": 1,
        "capa": "rag",
        "tipo": "imprescindible",
        "novedad": False,
        "sistema_real": False,
    },
    {
        "id": "RNF-03",
        "nombre": "Contenedor Docker reproducible",
        "horas": 2,
        "capa": "contenedor",
        "tipo": "imprescindible",
        "novedad": True,
        "sistema_real": False,
    },
    {
        "id": "RF-04",
        "nombre": "Supervision integrada en la API",
        "horas": 2,
        "capa": "api",
        "tipo": "deseable",
        "novedad": True,
        "sistema_real": False,
    },
    {
        "id": "RF-05",
        "nombre": "Repositorio institucional externo",
        "horas": 10,
        "capa": "otra",
        "tipo": "fuera de alcance",
        "novedad": True,
        "sistema_real": True,
    },
]


def horas_reales(funcionalidad):
    factor = (
        FACTOR_NOVEDAD
        if funcionalidad["novedad"]
        else 1
    )
    return funcionalidad["horas"] * factor


def presupuesto():
    reserva = (
        HORAS_DISPONIBLES
        * RESERVA_PRUEBAS_DOCS
    )
    margen = (
        HORAS_DISPONIBLES
        * MARGEN_IMPREVISTOS
    )
    neto = HORAS_DISPONIBLES - reserva - margen
    return neto, reserva, margen


def recortar(lista):
    limite, _, _ = presupuesto()
    usado = 0
    dentro = []
    fuera = []

    orden = sorted(
        lista,
        key=lambda f: (
            f["tipo"] != "imprescindible",
            horas_reales(f),
        ),
    )

    for f in orden:
        horas = horas_reales(f)

        if f["tipo"] == "fuera de alcance":
            fuera.append((f, "fuera de alcance"))
            continue

        if f["sistema_real"]:
            fuera.append(
                (f, "requiere sistemas reales")
            )
            continue

        if usado + horas <= limite:
            dentro.append(f)
            usado += horas
        else:
            fuera.append(
                (f, "no cabe en el presupuesto")
            )

    return dentro, fuera, usado


def informe():
    dentro, fuera, usado = recortar(
        funcionalidades
    )
    neto, reserva, margen = presupuesto()

    print("ARCHIVE AI LAB - PRESUPUESTO MVP")
    print()
    print(f"Horas disponibles: {HORAS_DISPONIBLES}")
    print(f"Pruebas y defensa: {reserva:.1f} h")
    print(f"Imprevistos: {margen:.1f} h")
    print(f"Presupuesto construccion: {neto:.1f} h")
    print()

    print(f"DENTRO DEL MVP ({usado:.1f} h)")

    for f in dentro:
        print(
            f"- {f['id']}: {f['nombre']} "
            f"({horas_reales(f):.1f} h)"
        )

    print()
    print("FUERA DEL MVP")

    for f, motivo in fuera:
        print(
            f"- {f['id']}: {f['nombre']} "
            f"({motivo})"
        )

    capas_cubiertas = {
        f["capa"]
        for f in dentro
    }

    faltantes = (
        CAPAS_OBLIGATORIAS
        - capas_cubiertas
    )

    print()

    if faltantes:
        print(
            "ATENCION: capas sin cubrir:",
            ", ".join(sorted(faltantes)),
        )
    else:
        print(
            "Las tres capas obligatorias "
            "estan cubiertas."
        )

    print(
        f"Horas de construccion disponibles "
        f"sin asignar: {neto - usado:.1f}"
    )


if __name__ == "__main__":
    informe()
