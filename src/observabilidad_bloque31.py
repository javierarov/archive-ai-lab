
import contextvars
import hashlib
import json
import logging
import sys
import uuid

from contextlib import contextmanager
from datetime import datetime, timezone


trace_id_actual = contextvars.ContextVar(
    "trace_id",
    default=None,
)


CAMPOS_PERMITIDOS = {
    "evento",
    "modelo",
    "k",
    "n_documentos",
    "n_descartados",
    "fuente_id",
    "motivo",
    "input_tokens",
    "output_tokens",
    "total_tokens",
    "latencia_ms",
    "longitud",
    "huella",
}


class FormateadorJSON(logging.Formatter):

    def format(self, record):

        datos = {
            "timestamp": datetime.now(
                timezone.utc
            ).isoformat(),
            "nivel": record.levelname,
            "mensaje": record.getMessage(),
            "trace_id": trace_id_actual.get(),
        }

        extras = getattr(
            record,
            "datos_evento",
            {},
        )

        datos.update({
            clave: valor
            for clave, valor in extras.items()
            if clave in CAMPOS_PERMITIDOS
        })

        return json.dumps(
            datos,
            ensure_ascii=False,
        )


def configurar_logger(salida=None):

    logger = logging.getLogger(
        "archive_ai_lab.observabilidad"
    )

    logger.setLevel(logging.INFO)
    logger.propagate = False

    for handler in logger.handlers[:]:
        logger.removeHandler(handler)
        handler.close()

    handler = logging.StreamHandler(
        salida if salida is not None
        else sys.stdout
    )

    handler.setFormatter(FormateadorJSON())

    logger.addHandler(handler)

    return logger


logger = configurar_logger()


@contextmanager
def iniciar_traza():

    identificador = (
        "trace-" + uuid.uuid4().hex[:12]
    )

    token = trace_id_actual.set(
        identificador
    )

    try:
        yield identificador
    finally:
        trace_id_actual.reset(token)


def registrar_evento(
    evento,
    nivel="INFO",
    **datos,
):

    if evento not in (
        "consulta_recibida",
        "documentos_recuperados",
        "documento_descartado",
        "contexto_filtrado",
        "consumo_llm",
        "consulta_finalizada",
        "error_consulta",
    ):
        raise ValueError(
            "Tipo de evento no permitido."
        )

    datos_filtrados = {
        clave: valor
        for clave, valor in datos.items()
        if clave in CAMPOS_PERMITIDOS
    }

    datos_filtrados["evento"] = evento

    logger.log(
        getattr(
            logging,
            nivel.upper(),
        ),
        evento,
        extra={
            "datos_evento": datos_filtrados,
        },
    )


def huella_contenido(texto):

    return hashlib.sha256(
        texto.encode("utf-8")
    ).hexdigest()[:12]


def registrar_consumo(respuesta):

    uso = getattr(
        respuesta,
        "usage_metadata",
        None,
    ) or {}

    registrar_evento(
        "consumo_llm",
        input_tokens=uso.get(
            "input_tokens"
        ),
        output_tokens=uso.get(
            "output_tokens"
        ),
        total_tokens=uso.get(
            "total_tokens"
        ),
    )


def demostracion():

    with iniciar_traza() as identificador:

        print(
            "TRACE ACTIVA:",
            identificador,
            file=sys.stderr,
        )

        pregunta = (
            "¿Cuál es la política documental?"
        )

        registrar_evento(
            "consulta_recibida",
            longitud=len(pregunta),
            huella=huella_contenido(
                pregunta
            ),
        )

        registrar_evento(
            "documentos_recuperados",
            k=3,
            n_documentos=3,
        )

        registrar_evento(
            "contexto_filtrado",
            n_documentos=2,
            n_descartados=1,
        )

        class RespuestaSimulada:
            usage_metadata = {
                "input_tokens": 210,
                "output_tokens": 18,
                "total_tokens": 228,
            }

        registrar_consumo(
            RespuestaSimulada()
        )

        registrar_evento(
            "consulta_finalizada",
            latencia_ms=1250,
        )

    print(
        "TRACE FUERA DEL CONTEXTO:",
        trace_id_actual.get(),
        file=sys.stderr,
    )


if __name__ == "__main__":
    demostracion()
