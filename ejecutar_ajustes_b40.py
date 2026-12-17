"""Orquesta dos iteraciones con medición REAL y retroceso ante regresiones.

Debe ejecutarse SOLO desde feature/bloque40-integracion-e2e, con Compose
funcionando y los escenarios aún en su línea base original.
"""
import shutil
import subprocess
import sys
from pathlib import Path

import ejecutar_escenarios as ee
from aplicar_ajuste_b40 import aplicar

RUTA_FUENTE = Path("servicio_rag.py")
BACKUP = Path("resultados/respaldo_servicio_rag_antes_b40.py")
BITACORA = Path("docs/bitacora_ajustes.md")


def comando(*args):
    print("COMANDO:", " ".join(args), flush=True)
    subprocess.run(args, check=True)


def puntaje(resultados):
    return sum(not x["motivos"] for x in resultados)


def score(resultados):
    return f"{puntaje(resultados)} de {len(resultados)}"


def comparar_antes_despues(antes, despues, objetivo):
    anteriores = {x["id"]: not x["motivos"] for x in antes}
    posteriores = {x["id"]: not x["motivos"] for x in despues}
    regresiones = [i for i, estaba_bien in anteriores.items() if estaba_bien and not posteriores[i]]
    mejoras = [i for i, estaba_bien in anteriores.items() if not estaba_bien and posteriores[i]]
    if regresiones:
        raise RuntimeError(f"Regresiones detectadas: {regresiones}")
    if objetivo not in mejoras:
        raise RuntimeError(f"El ajuste no solucionó {objetivo}; mejoras: {mejoras}")
    if puntaje(despues) <= puntaje(antes):
        raise RuntimeError("El ajuste no mejoró la cifra total")


def guardar_fila(numero, objetivo, cambio, antes, despues):
    fila = f"| {numero} | {objetivo} | configuración | {cambio} | {score(antes)} | {score(despues)} | conservar |\n"
    with BITACORA.open("a", encoding="utf-8") as archivo:
        archivo.write(fila)
    print("ITERACIÓN DOCUMENTADA:", fila.strip())


def reconstruir():
    comando("docker", "compose", "up", "-d", "--build", "--wait", "--wait-timeout", "120")


def main():
    rama = subprocess.run(["git", "branch", "--show-current"], capture_output=True, text=True, check=True).stdout.strip()
    if rama != "feature/bloque40-integracion-e2e":
        raise RuntimeError(f"Rama incorrecta: {rama}; se esperaba feature/bloque40-integracion-e2e")
    texto = RUTA_FUENTE.read_text(encoding="utf-8")
    if "B40-A1" in texto or "B40-A2" in texto:
        raise RuntimeError("Los ajustes ya están en servicio_rag.py. No repetir sobre un estado modificado.")
    if BACKUP.exists():
        raise RuntimeError(f"Ya existe respaldo {BACKUP}; revisar antes de repetir el proceso")

    # Pruebas previas en el servidor, sin tocar archivos fuente.
    print("\nLÍNEA BASE REAL, SIN AJUSTES", flush=True)
    inicial = ee.correr()
    ee.imprimir(inicial)
    repeticion = ee.correr()
    if ee.firma(inicial) != ee.firma(repeticion):
        raise RuntimeError("La línea de base no es repetible. No se modificarán fuentes.")
    fallidos = {r["id"] for r in inicial if r["motivos"]}
    if fallidos != {"E-13", "E-14"}:
        raise RuntimeError(f"La línea base no coincide con la hipótesis: fallan {sorted(fallidos)}. Diagnosticar antes de ajustar.")

    BACKUP.parent.mkdir(exist_ok=True, parents=True)
    shutil.copy2(RUTA_FUENTE, BACKUP)
    actual = inicial
    plan = [
        (1, "E-13: ficha descriptiva sin contexto", "añadir ficha al vocabulario del recuperador demo", "E-13"),
        (2, "E-14: contraseña generaba una respuesta no pertinente", "abstenerse ante contraseña en modo demo", "E-14"),
    ]
    for numero, descripcion, cambio, objetivo in plan:
        print(f"\nAJUSTE A{numero}: {descripcion}", flush=True)
        fuente_anterior = RUTA_FUENTE.read_bytes()
        try:
            aplicar(numero)
            reconstruir()
            siguiente = ee.correr()
            ee.imprimir(siguiente)
            comparar_antes_despues(actual, siguiente, objetivo)
            if ee.firma(siguiente) != ee.firma(ee.correr()):
                raise RuntimeError(f"A{numero}: resultados no repetibles")
            guardar_fila(numero, descripcion, cambio, actual, siguiente)
            actual = siguiente
        except Exception as error:
            print(f"A{numero} DESCARTADO: {type(error).__name__}: {error}", flush=True)
            RUTA_FUENTE.write_bytes(fuente_anterior)
            print("Restaurada la versión anterior de servicio_rag.py", flush=True)
            try:
                reconstruir()
            except Exception as reconstruccion:
                print("ADVERTENCIA: falló la reconstrucción tras el retroceso:", reconstruccion)
            raise

    print("\nPRUEBAS UNITARIAS DE REGRESIÓN B40", flush=True)
    comando(sys.executable, "-m", "pytest", "tests/parciales/test_demo_b40.py", "-q")
    print("\nRESULTADO FINAL E2E", flush=True)
    final = ee.correr()
    ee.imprimir(final)
    if ee.firma(actual) != ee.firma(final):
        raise RuntimeError("La ejecución final difiere de la última iteración; revisar el sistema")
    ee.guardar(final, ee.correr())
    print("\nLas dos iteraciones se documentaron con mediciones reales en", BITACORA)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (RuntimeError, subprocess.CalledProcessError) as exc:
        print("\nNO SE CERRÓ EL BLOQUE 40:", exc)
        raise SystemExit(1)
