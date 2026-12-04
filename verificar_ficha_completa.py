"""Bloque 34: validacion integral de la ficha de diseno de Archive AI Lab."""

import re
import sys
from pathlib import Path

from ficha_datos import cargar
from verificar_ficha import RUTA, leer_secciones, verificar

RUTA_REVISION = Path("docs/revision_alcance.md")


def revisar():
    texto = Path(RUTA).read_text(encoding="utf-8")
    errores, avisos = verificar(texto)
    if errores:
        return errores, avisos

    secciones = leer_secciones(texto)
    for numero in (4, 5):
        cuerpo = secciones[numero][1]
        if "[PENDIENTE" in cuerpo or "[COMPLETAR" in cuerpo:
            errores.append(f"la seccion {numero} tiene marcas pendientes")

    ficha = cargar()
    criterios = ficha["criterios"]
    hitos = ficha["hitos"]
    existentes = set(ficha["rf"]) | set(ficha["rnf"])
    exigidos = set(ficha["cajones"]["Imprescindible"]) | set(ficha["rnf"])

    escritos = len(re.findall(r"(?m)^- CA-\d{2}\b", secciones[4][1]))
    if escritos != len(criterios):
        errores.append("hay criterios CA con formato no reconocido")
    if len({c["id"] for c in criterios}) != len(criterios):
        errores.append("hay identificadores CA duplicados")

    cubiertos = set()
    for criterio in criterios:
        identificador = criterio["id"]
        requisito = criterio["cubre"]
        if requisito not in existentes:
            errores.append(f"{identificador} cubre un requisito inexistente: {requisito}")
        cubiertos.add(requisito)
        if not re.search(r"\d", criterio["texto"]):
            avisos.append(f"{identificador} no contiene un dato numerico verificable")

    for requisito in sorted(exigidos - cubiertos):
        errores.append(f"{requisito} no tiene criterio de aceptacion")

    if not 3 <= len(hitos) <= 6:
        errores.append(f"hay {len(hitos)} hitos y deben ser entre 3 y 6")
    escritos_hitos = len(re.findall(r"(?m)^- H\d+\s*\(", secciones[5][1]))
    if escritos_hitos != len(hitos):
        errores.append("hay hitos con formato no reconocido")
    if len({h["id"] for h in hitos}) != len(hitos):
        errores.append("hay identificadores de hitos duplicados")

    criterios_existentes = {c["id"] for c in criterios}
    criterios_con_hito = set()
    requisitos_con_hito = set()
    for hito in hitos:
        hid = hito["id"]
        if not hito["cubre"] or not hito["criterios"]:
            errores.append(f"{hid} necesita requisitos y criterios de aceptacion")
        for rid in hito["cubre"]:
            if rid not in existentes:
                errores.append(f"{hid} cubre un requisito inexistente: {rid}")
            requisitos_con_hito.add(rid)
        for cid in hito["criterios"]:
            if cid not in criterios_existentes:
                errores.append(f"{hid} cita un criterio inexistente: {cid}")
            criterios_con_hito.add(cid)

    for rid in sorted(exigidos - requisitos_con_hito):
        errores.append(f"{rid} no tiene un hito que lo cubra")
    for cid in sorted(criterios_existentes - criterios_con_hito):
        errores.append(f"{cid} no tiene un hito que lo compruebe")

    total = sum(h["horas"] for h in hitos)
    tope = ficha["disponibles"] - ficha["margen"]
    if total > tope + 1e-9:
        errores.append(f"los hitos suman {total:g} h y el tope es {tope:g} h")
    if any(h["horas"] <= 0 for h in hitos):
        errores.append("todos los hitos deben tener horas positivas")

    if not RUTA_REVISION.is_file():
        errores.append(f"falta {RUTA_REVISION}")
    else:
        revision = RUTA_REVISION.read_text(encoding="utf-8")
        hallazgos = re.findall(r"(?m)^- Hallazgo \d+", revision)
        decisiones = re.findall(
            r"(?m)^  Decisión: (aceptado|rechazado|aplazado)\b", revision
        )
        if len(hallazgos) < 2:
            errores.append("se requieren al menos 2 hallazgos en la revision")
        if len(decisiones) < len(hallazgos):
            errores.append("cada hallazgo necesita una linea '  Decisión:' valida")

    return errores, avisos


if __name__ == "__main__":
    errores, avisos = revisar()
    for aviso in avisos:
        print("AVISO:", aviso)
    for error in errores:
        print("ERROR:", error)
    if errores:
        print(f"\n{len(errores)} problema(s) por resolver")
        sys.exit(1)
    print("Ficha verificada: las cinco secciones son coherentes")
