"""Bloque 43: seis reglas que conectan la matriz con mitigaciones ejecutables."""
import re
import sys
from pathlib import Path
from riesgos import ESTADOS, REGISTRO, RIESGOS, huella, inherente, residual
from verificar_mitigaciones_b43 import comprobaciones


def verificar():
    criterios = []
    def anotar(codigo, descripcion, ok, evidencia):
        criterios.append(bool(ok))
        print(f"{'PASA' if ok else 'FALLA'} {codigo}: {descripcion} -> {evidencia}")
    ids = [r.get("id") for r in RIESGOS]
    campos = {"id","riesgo","probabilidad","impacto","mitigacion","evidencia","estado","residual"}
    faltantes = [r.get("id", "?") for r in RIESGOS if not campos.issubset(r)]
    anotar("RIE-1", "estructura y cantidad", len(RIESGOS)>=6 and len(set(ids))==len(ids) and not faltantes,
           f"riesgos={len(RIESGOS)}; incompletos={faltantes}")
    try:
        puntuaciones = all(1 <= inherente(r) <= 25 and 1 <= residual(r) <= 25 and
                           residual(r) <= inherente(r) for r in RIESGOS)
    except (ValueError,KeyError,TypeError):
        puntuaciones = False
    anotar("RIE-2", "puntajes y residuales", puntuaciones, "escala 1-5; residual no superior al inherente")
    mal_estado = []
    for r in RIESGOS:
        if (r.get("estado") not in ESTADOS or not r.get("mitigacion") or
            (r.get("estado") in ("parcial","aceptada") and
             (not r.get("limites") or len(r.get("nota",""))<30 or not r.get("supervision")))):
            mal_estado.append(r.get("id"))
    anotar("RIE-3", "estado y limitaciones explícitos",not mal_estado,f"incompletos={mal_estado}")
    pruebas = comprobaciones()
    malas = [r["id"]+":"+e for r in RIESGOS for e in r.get("evidencia", [])
             if e not in pruebas or not pruebas[e][0]]
    anotar("RIE-4", "evidencia ejecutada",not malas,
           f"{len(pruebas)} sondas ejecutadas; fallos={malas}")
    if REGISTRO.exists():
        doc = REGISTRO.read_text(encoding="utf-8")
        m = re.search(r"Huella de la matriz: ([0-9a-f]{12})",doc)
        registrado = m.group(1) if m else None
        filas = re.findall(r"^\| R-\d{2} \|",doc,re.M)
    else:
        registrado,filas = None,[]
    anotar("RIE-5", "registro vigente", registrado==huella() and len(filas)==len(RIESGOS),
           f"huella={registrado}; filas={len(filas)}/{len(RIESGOS)}")
    control = Path("docs/registro_alucinaciones.md")
    texto = control.read_text(encoding="utf-8") if control.exists() else ""
    declaraciones = all(t in texto for t in ("H-04","H-05","revisión humana","Gemini"))
    anotar("RIE-6", "alucinaciones y límites declarados", declaraciones,
           f"registro={'presente' if control.exists() else 'ausente'}")
    print(f"\n{sum(criterios)} de 6 comprobaciones cumplidas")
    return int(not all(criterios))

if __name__ == "__main__":
    sys.exit(verificar())
