
"""Bloque 37: seis verificaciones de una imagen Docker."""

import subprocess
import sys
import time

import httpx2

from casos import CASOS
from cliente_externo import ejecutar_tabla


IMAGEN = (
    sys.argv[1]
    if len(sys.argv) > 1
    else "archive-ai-lab:bloque37"
)
CONTENEDOR = "archive-ai-b37-verificador"
BASE = "http://127.0.0.1:8100"


def docker(*argumentos):
    return subprocess.run(
        ["docker", *argumentos],
        capture_output=True,
        text=True,
        check=False,
    )


def esperar_salud():
    for _ in range(30):
        try:
            with httpx2.Client(timeout=2.0) as cliente:
                respuesta = cliente.get(BASE + "/salud")
            if respuesta.status_code == 200:
                return True
        except httpx2.RequestError:
            pass
        time.sleep(1)
    return False


def esperar_healthy():
    for _ in range(30):
        resultado = docker(
            "inspect",
            "--format",
            "{{.State.Health.Status}}",
            CONTENEDOR,
        )
        if resultado.stdout.strip() == "healthy":
            return True
        time.sleep(1)
    return False


def ejecutar():
    comprobaciones = []

    def registrar(codigo, descripcion, correcto, evidencia):
        comprobaciones.append(correcto)
        estado = "PASA" if correcto else "FALLA"
        print(f"{estado} {codigo}: {descripcion} -> {evidencia}")

    existe = docker("image", "inspect", IMAGEN).returncode == 0
    registrar("IMG-1", "La imagen existe", existe, IMAGEN)

    if not existe:
        return 1

    # Evitar modificar un contenedor previo con el mismo nombre.
    if docker("container", "inspect", CONTENEDOR).returncode == 0:
        print(f"ERROR: Ya existe el contenedor {CONTENEDOR}")
        return 1

    try:
        inicio = docker(
            "run", "-d",
            "--name", CONTENEDOR,
            "-p", "127.0.0.1:8100:8000",
            "-e", "ARCHIVE_AI_MODO=demo",
            IMAGEN,
        )

        if inicio.returncode != 0:
            print("ERROR al arrancar el contenedor:")
            print(inicio.stderr.strip())
            return 1

        salud = esperar_salud()
        registrar(
            "IMG-2",
            "El contenedor responde en /salud",
            salud,
            "HTTP 200" if salud else "Sin respuesta HTTP 200",
        )

        usuario = docker("exec", CONTENEDOR, "id", "-u")
        uid = usuario.stdout.strip()
        no_root = usuario.returncode == 0 and uid.isdigit() and uid != "0"
        registrar(
            "IMG-3",
            "El proceso no corre como administrador",
            no_root,
            f"uid={uid or 'desconocido'}",
        )

        archivos = docker(
            "exec", CONTENEDOR,
            "sh", "-c",
            "test ! -e /app/.env && "
            "test ! -e /app/.git && "
            "test ! -e /app/.venv && "
            "test ! -e /app/entregas_core",
        )

        registrar(
            "IMG-4",
            "Sin archivos locales sensibles dentro",
            archivos.returncode == 0,
            "Exclusiones comprobadas",
        )

        try:
            resultados = ejecutar_tabla(BASE) if salud else []
            aprobados = sum(r["correcto"] for r in resultados)
            total = len(CASOS)
            todos_pasan = aprobados == total
        except httpx2.RequestError as error:
            aprobados = 0
            total = len(CASOS)
            todos_pasan = False
            print(f"Error HTTP: {type(error).__name__}")

        registrar(
            "IMG-5",
            "La tabla completa de casos pasa",
            todos_pasan,
            f"{aprobados} de {total} casos",
        )

        healthy = esperar_healthy()
        registrar(
            "IMG-6",
            "Docker declara healthy al contenedor",
            healthy,
            "healthy" if healthy else "No healthy",
        )

    finally:
        docker("rm", "-f", CONTENEDOR)
        print("\nContenedor temporal eliminado.")

    aprobadas = sum(comprobaciones)
    print(f"\n{aprobadas} de 6 comprobaciones cumplidas")
    return 0 if aprobadas == 6 else 1


if __name__ == "__main__":
    sys.exit(ejecutar())
