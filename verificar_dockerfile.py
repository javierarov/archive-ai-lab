
"""Verifica siete reglas básicas del Dockerfile del Bloque 37."""

import re
import sys
from pathlib import Path


def obtener_instrucciones(texto):
    """Une instrucciones Dockerfile divididas con barra invertida."""
    instrucciones = []
    actual = ""

    for linea in texto.splitlines():
        linea = linea.strip()
        if not linea or linea.startswith("#"):
            continue

        continua = linea.endswith("\\")
        actual += (" " if actual else "") + linea.rstrip("\\").strip()

        if not continua:
            instrucciones.append(actual)
            actual = ""

    return instrucciones


def ejecutar(ruta):
    archivo = Path(ruta)
    if not archivo.is_file():
        print(f"ERROR: No existe {archivo}")
        return 1

    instrucciones = obtener_instrucciones(
        archivo.read_text(encoding="utf-8")
    )
    mayusculas = [linea.upper() for linea in instrucciones]

    def posicion(prefijo):
        return next(
            (i for i, linea in enumerate(mayusculas)
             if linea.startswith(prefijo)),
            -1,
        )

    pos_requirements = posicion("COPY REQUIREMENTS.TXT ")
    pos_pip = next(
        (i for i, linea in enumerate(mayusculas)
         if linea.startswith("RUN ") and "PIP INSTALL" in linea),
        -1,
    )
    pos_codigo = next(
        (i for i, linea in enumerate(mayusculas)
         if linea.startswith("COPY ")
         and not linea.startswith("COPY REQUIREMENTS.TXT ")),
        -1,
    )

    base_fija = any(
        re.match(r"^FROM\s+PYTHON:\d+\.\d+-SLIM(?:\s|$)", linea)
        for linea in mayusculas
    )

    dependencias_antes = (
        pos_requirements >= 0
        and pos_pip > pos_requirements
        and pos_codigo > pos_pip
    )

    escucha_externa = any(
        linea.startswith("CMD ")
        and "UVICORN" in linea
        and "--HOST" in linea
        and "0.0.0.0" in linea
        for linea in mayusculas
    )

    usuario_comun = any(
        linea.startswith("USER ")
        and linea.split()[1].lower() not in ("root", "0")
        for linea in instrucciones
    )

    patron_secreto = re.compile(
        r"(KEY|TOKEN|SECRET|PASSWORD)", re.IGNORECASE
    )
    sin_secretos = not any(
        linea.startswith(("ENV ", "ARG "))
        and patron_secreto.search(linea)
        for linea in instrucciones
    )

    ruta_ignore = Path(".dockerignore")
    exclusiones = set()
    if ruta_ignore.is_file():
        exclusiones = {
            linea.strip().rstrip("/")
            for linea in ruta_ignore.read_text(
                encoding="utf-8"
            ).splitlines()
            if linea.strip() and not linea.lstrip().startswith("#")
        }

    dockerignore_seguro = {
        ".env", ".git", ".venv"
    }.issubset(exclusiones)

    tiene_salud = any(
        linea.startswith("HEALTHCHECK ")
        and "/SALUD" in linea
        for linea in mayusculas
    )

    comprobaciones = [
        ("DF-1", "Imagen base con versión fija", base_fija),
        ("DF-2", "Dependencias antes del código", dependencias_antes),
        ("DF-3", "Servicio escucha en 0.0.0.0", escucha_externa),
        ("DF-4", "Usuario sin privilegios", usuario_comun),
        ("DF-5", "Sin secretos en ENV ni ARG", sin_secretos),
        ("DF-6", ".dockerignore protege archivos", dockerignore_seguro),
        ("DF-7", "Comprobación de salud", tiene_salud),
    ]

    aprobadas = 0
    for identificador, descripcion, cumple in comprobaciones:
        estado = "PASA" if cumple else "FALLA"
        print(f"{estado} {identificador}: {descripcion}")
        aprobadas += int(cumple)

    print(f"\n{aprobadas} de 7 reglas cumplidas")
    return 0 if aprobadas == 7 else 1


if __name__ == "__main__":
    sys.exit(
        ejecutar(sys.argv[1] if len(sys.argv) > 1 else "Dockerfile")
    )
