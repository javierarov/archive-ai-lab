
import json
import re

from datetime import datetime, timezone
from pathlib import Path


RAIZ = Path(__file__).resolve().parent

RUTA_RESULTADO = (
    RAIZ / "resultados"
    / "matriz_riesgos_bloque32.json"
)


def puntaje_riesgo(probabilidad, impacto):

    for valor in (probabilidad, impacto):
        if type(valor) is not int or not 1 <= valor <= 5:
            raise ValueError(
                "Probabilidad e impacto deben "
                "ser enteros entre 1 y 5."
            )

    return probabilidad * impacto


def categoria_riesgo(puntaje):

    if puntaje >= 15:
        return "CRITICO"

    if puntaje >= 9:
        return "ALTO"

    if puntaje >= 4:
        return "MEDIO"

    return "BAJO"


def esta_en_el_limite(probabilidad, impacto):

    categoria_actual = categoria_riesgo(
        puntaje_riesgo(probabilidad, impacto)
    )

    vecinos = [
        (probabilidad + 1, impacto),
        (probabilidad - 1, impacto),
        (probabilidad, impacto + 1),
        (probabilidad, impacto - 1),
    ]

    for p, i in vecinos:

        if not (1 <= p <= 5 and 1 <= i <= 5):
            continue

        categoria_vecina = categoria_riesgo(
            puntaje_riesgo(p, i)
        )

        if categoria_vecina != categoria_actual:
            return True

    return False


RIESGOS = [
    {
        "id": "R01",
        "riesgo": (
            "Inyeccion indirecta de prompt "
            "mediante un documento recuperado."
        ),
        "probabilidad": 4,
        "impacto": 4,
        "evidencia": (
            "Bloque 31: se construyeron y "
            "detectaron ejemplos de instrucciones "
            "inyectadas en documentos y metadatos."
        ),
        "mitigacion": (
            "Bloque 31: filtrado de patrones en "
            "src/seguridad_prompts_bloque31.py "
            "y separacion de roles en "
            "src/integracion_rag_bloque31.py."
        ),
        "estado_mitigacion": "probada_en_laboratorio",
        "punto_supervision": (
            "Revision humana del documento "
            "marcado antes de autorizar su uso "
            "como contexto documental."
        ),
        "estado_supervision": "pendiente",
    },
    {
        "id": "R02",
        "riesgo": (
            "Exposicion de consultas o "
            "informacion sensible en registros."
        ),
        "probabilidad": 3,
        "impacto": 5,
        "evidencia": (
            "Bloques 23 y 28: los registros "
            "anteriores pueden conservar "
            "entradas y contenido textual."
        ),
        "mitigacion": (
            "Bloque 31: lista de campos "
            "permitidos, longitud y huella "
            "en src/observabilidad_bloque31.py. "
            "La migracion de registros antiguos "
            "sigue pendiente."
        ),
        "estado_mitigacion": "parcial",
        "punto_supervision": (
            "Revision humana de los campos "
            "registrados y su politica de "
            "retencion antes de habilitar "
            "auditoria con datos institucionales."
        ),
        "estado_supervision": "pendiente",
    },
    {
        "id": "R03",
        "riesgo": (
            "Clasificacion incorrecta de "
            "tipologias documentales."
        ),
        "probabilidad": 4,
        "impacto": 4,
        "evidencia": (
            "Bloque 30: el modelo local obtuvo "
            "65 por ciento de accuracy y no "
            "identifico ninguna de las cuatro "
            "actas de la muestra evaluada."
        ),
        "mitigacion": (
            "Bloque 30: benchmark, matrices de "
            "confusion y metricas individuales "
            "por tipologia. No se ha autorizado "
            "catalogacion automatica."
        ),
        "estado_mitigacion": "parcial",
        "punto_supervision": (
            "Validacion archivistica humana "
            "de la tipologia antes de aceptar "
            "una descripcion para catalogacion."
        ),
        "estado_supervision": "pendiente",
    },
    {
        "id": "R04",
        "riesgo": (
            "Activacion de un prompt modificado "
            "sin aprobacion humana."
        ),
        "probabilidad": 3,
        "impacto": 4,
        "evidencia": (
            "Bloque 32: se registraron dos "
            "versiones distintas y se verifico "
            "un flujo de aprobacion y rechazo."
        ),
        "mitigacion": (
            "Bloque 32: registro_prompts.py "
            "y grafo_supervision.py con "
            "interrupt y Command(resume)."
        ),
        "estado_mitigacion": "probada_en_simulacion",
        "punto_supervision": (
            "Nodo supervisar de "
            "grafo_supervision.py antes de "
            "autorizar la version propuesta."
        ),
        "estado_supervision": "simulado",
    },
    {
        "id": "R05",
        "riesgo": (
            "Descarte de documentos archivisticos "
            "legitimos por un falso positivo."
        ),
        "probabilidad": 3,
        "impacto": 3,
        "evidencia": (
            "Bloque 31: el filtro utiliza "
            "expresiones regulares; un documento "
            "puede citar instrucciones sospechosas "
            "sin intentar ejecutarlas."
        ),
        "mitigacion": (
            "Bloque 31: registro de documentos "
            "descartados y motivos mediante "
            "src/seguridad_prompts_bloque31.py."
        ),
        "estado_mitigacion": "parcial",
        "punto_supervision": (
            "Revision documental humana de "
            "los casos marcados antes de "
            "descartar definitivamente el "
            "material de una coleccion."
        ),
        "estado_supervision": "pendiente",
    },
    {
        "id": "R06",
        "riesgo": (
            "Dataset de entrenamiento poco "
            "representativo del archivo real."
        ),
        "probabilidad": 3,
        "impacto": 3,
        "evidencia": (
            "Bloque 29: corpus balanceado de "
            "50 ejemplos sinteticos. "
            "No representa necesariamente "
            "documentacion institucional real."
        ),
        "mitigacion": (
            "Bloque 29: validaciones de clases, "
            "balance y contaminacion mediante "
            "src/validar_dataset_bloque29.py."
        ),
        "estado_mitigacion": "parcial",
        "punto_supervision": (
            "Revision archivistica de una "
            "muestra etiquetada antes de "
            "aprobar cualquier entrenamiento."
        ),
        "estado_supervision": "pendiente",
    },
    {
        "id": "R07",
        "riesgo": (
            "Incompatibilidad o deprecacion "
            "del modelo de embeddings."
        ),
        "probabilidad": 2,
        "impacto": 4,
        "evidencia": (
            "Bloque 28: el RAG depende de "
            "un modelo de embeddings "
            "y de servicios externos."
        ),
        "mitigacion": (
            "Bloque 28: identificacion de "
            "modelos y pruebas de configuracion "
            "en tests/test_registro_rag_bloque28.py. "
            "Falta una politica de migracion."
        ),
        "estado_mitigacion": "parcial",
        "punto_supervision": (
            "Revision tecnica antes de cambiar "
            "el modelo o reconstruir el indice."
        ),
        "estado_supervision": "pendiente",
    },
]


def construir_matriz():

    matriz = []

    for riesgo in RIESGOS:

        fila = dict(riesgo)

        puntaje = puntaje_riesgo(
            fila["probabilidad"],
            fila["impacto"],
        )

        fila["puntaje"] = puntaje
        fila["categoria"] = categoria_riesgo(
            puntaje
        )

        fila["al_limite"] = esta_en_el_limite(
            fila["probabilidad"],
            fila["impacto"],
        )

        matriz.append(fila)

    return sorted(
        matriz,
        key=lambda fila: (
            -fila["puntaje"],
            fila["id"],
        ),
    )


def validar_matriz(matriz):

    if len(matriz) < 5:
        raise ValueError(
            "Se requieren al menos cinco riesgos."
        )

    identificadores = [
        fila["id"]
        for fila in matriz
    ]

    if len(identificadores) != len(
        set(identificadores)
    ):
        raise ValueError(
            "Existen identificadores duplicados."
        )

    for fila in matriz:

        for campo in (
            "riesgo",
            "evidencia",
            "mitigacion",
        ):

            if not fila.get(campo):
                raise ValueError(
                    f"Falta {campo} en {fila['id']}."
                )

        if fila["categoria"] in (
            "ALTO",
            "CRITICO",
        ):

            if not fila.get("punto_supervision"):
                raise ValueError(
                    "Riesgo alto o critico sin "
                    "supervision: " + fila["id"]
                )

            if not fila.get("estado_supervision"):
                raise ValueError(
                    "Falta estado de supervision."
                )

    # Al menos tres mitigaciones deben
    # referirse a bloques ya desarrollados.
    referencias = sum(
        bool(
            re.search(
                r"Bloque\s+\d+",
                fila["mitigacion"],
            )
        )
        for fila in matriz
    )

    if referencias < 3:
        raise ValueError(
            "Faltan mitigaciones documentadas "
            "en bloques anteriores."
        )

    return True


def main():

    matriz = construir_matriz()

    validar_matriz(matriz)

    print("BLOQUE 32: MATRIZ DE RIESGOS")
    print("=" * 70)

    print(
        f"{'ID':<6}"
        f"{'P':>4}"
        f"{'I':>4}"
        f"{'TOTAL':>8}"
        f"{'CATEGORIA':>13}"
        f"{'LIMITE':>10}"
    )

    for fila in matriz:

        print(
            f"{fila['id']:<6}"
            f"{fila['probabilidad']:>4}"
            f"{fila['impacto']:>4}"
            f"{fila['puntaje']:>8}"
            f"{fila['categoria']:>13}"
            f"{'SI' if fila['al_limite'] else 'NO':>10}"
        )

        print("  Riesgo:", fila["riesgo"])
        print("  Mitigacion:", fila["mitigacion"])
        print(
            "  Supervision:",
            fila["punto_supervision"],
        )
        print(
            "  Estado:",
            fila["estado_supervision"],
        )
        print()

    reporte = {
        "proyecto": "Archive AI Lab",
        "bloque": 32,
        "fecha_generacion": datetime.now(
            timezone.utc
        ).isoformat(),
        "escala": {
            "minimo": 1,
            "maximo": 5,
            "naturaleza": (
                "Estimaciones iniciales, "
                "no frecuencias medidas"
            ),
        },
        "total_riesgos": len(matriz),
        "riesgos": matriz,
    }

    RUTA_RESULTADO.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    RUTA_RESULTADO.write_text(
        json.dumps(
            reporte,
            indent=2,
            ensure_ascii=False,
        ) + "\n",
        encoding="utf-8",
    )

    print("=" * 70)
    print("MATRIZ VALIDADA")
    print("TOTAL DE RIESGOS:", len(matriz))
    print("REPORTE:", RUTA_RESULTADO)
    print("SIN LLAMADAS A MODELOS DE IA")


if __name__ == "__main__":
    main()
