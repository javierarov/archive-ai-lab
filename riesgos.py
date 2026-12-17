"""Bloque 43: Matriz auditable basada en riesgos de Archive AI Lab.

Los puntajes de probabilidad e impacto son estimaciones cualitativas.
Una evidencia PASA es estrecha: no acredita seguridad universal.
"""
import hashlib
import json
import sys
from datetime import date
from pathlib import Path

REGISTRO = Path("docs/matriz_riesgos.md")
ESTADOS = {"verificada", "parcial", "aceptada"}


def puntaje(probabilidad, impacto):
    if not (type(probabilidad) is int and type(impacto) is int and
            1 <= probabilidad <= 5 and 1 <= impacto <= 5):
        raise ValueError("La escala es de 1 a 5")
    return probabilidad * impacto


def categoria(valor):
    return "CRITICO" if valor >= 15 else "ALTO" if valor >= 9 else "MEDIO" if valor >= 4 else "BAJO"


RIESGOS = [
    dict(id="R-01", riesgo="Inyección indirecta mediante contenido documental y metadatos",
         probabilidad=4, impacto=4, mitigacion="Filtrado de patrones en contenido y metadatos recuperados",
         evidencia=["M-01", "M-02"], estado="parcial", residual={"probabilidad":3,"impacto":4},
         limites=["L-02"], nota="Las órdenes ofuscadas y otras técnicas no incluidas en los patrones aún podrían pasar.",
         supervision="Revisión archivística de documentos sospechosos antes de uso institucional."),
    dict(id="R-02", riesgo="Exposición de consultas y documentos en registros",
         probabilidad=3, impacto=5, mitigacion="Observabilidad con campos permitidos y omisión de contenido bruto",
         evidencia=["M-05"], estado="parcial", residual={"probabilidad":2,"impacto":5},
         limites=["LEGADO"], nota="Los registros anteriores al Bloque 31 no han sido migrados ni auditados en su totalidad.",
         supervision="Auditar registros históricos y establecer retención antes de datos reales."),
    dict(id="R-03", riesgo="Alucinación o afirmación no respaldada por la fuente citada",
         probabilidad=4, impacto=4, mitigacion="Citas verificadas y control adicional de años y porcentajes",
         evidencia=["M-03", "M-04"], estado="parcial", residual={"probabilidad":3,"impacto":4},
         limites=["H-04", "H-05"], nota="La coincidencia de una cita no verifica semánticamente todas las afirmaciones.",
         supervision="Cotejo humano de respuestas y fuentes antes de catalogación definitiva."),
    dict(id="R-04", riesgo="Cita a un identificador documental inexistente",
         probabilidad=3, impacto=4, mitigacion="Rechazo de referencias numéricas fuera de las fuentes recuperadas",
         evidencia=["M-03"], estado="verificada", residual={"probabilidad":1,"impacto":4},
         limites=[], nota="Mitigación verificada solo para citas inexistentes, no para calidad del texto."),
    dict(id="R-05", riesgo="Error HTTP repite información privada de una petición",
         probabilidad=3, impacto=3, mitigacion="Errores HTTP uniformes que no reflejan la entrada",
         evidencia=["M-06"], estado="verificada", residual={"probabilidad":1,"impacto":3},
         limites=[], nota="Se validó un caso 422; no sustituye pruebas de todas las rutas."),
    dict(id="R-06", riesgo="Consulta directa a la API evita una revisión humana previa",
         probabilidad=3, impacto=4, mitigacion="Supervisión solo disponible en el flujo separado de Gate 2",
         evidencia=["L-04"], estado="aceptada", residual={"probabilidad":3,"impacto":4},
         limites=["L-04"], nota="La API general no obliga a autorizar cada consulta. Aceptado solo en el laboratorio, no en producción.",
         supervision="Integrar supervisión y autenticación en API antes de acceso institucional."),
    dict(id="R-07", riesgo="Descarte de un documento legítimo por falso positivo",
         probabilidad=3, impacto=3, mitigacion="Registro de descartes y revisión archivística pendiente",
         evidencia=["L-01"], estado="aceptada", residual={"probabilidad":3,"impacto":3},
         limites=["L-01"], nota="Un documento que cita instrucciones puede disparar las reglas del filtro.",
         supervision="Examinar falsos positivos y documentar excepciones aprobadas."),
    dict(id="R-08", riesgo="Exposición accidental de credenciales en archivos de despliegue",
         probabilidad=3, impacto=5, mitigacion="Exclusión de .env, Dockerfiles sin claves y revisión estática",
         evidencia=["M-07"], estado="parcial", residual={"probabilidad":2,"impacto":5},
         limites=["ALCANCE"], nota="La búsqueda por patrones no detecta toda credencial ni reemplaza análisis de historial o rotación.",
         supervision="Revisión de permisos y escaneo de historial antes del despliegue."),
    dict(id="R-09", riesgo="Se confunde respuesta simulada con resultados de Gemini real",
         probabilidad=3, impacto=4, mitigacion="La interfaz informa el modo demo y la documentación aclara su alcance",
         evidencia=["L-03"], estado="parcial", residual={"probabilidad":2,"impacto":4},
         limites=["GEMINI"], nota="Los resultados E2E del modo demo no acreditan precisión generativa real.",
         supervision="Etiquetar cada grabación y evidencia como demo o real."),
]


def inherente(r):
    return puntaje(r["probabilidad"],r["impacto"])


def residual(r):
    d=r["residual"]
    return puntaje(d["probabilidad"],d["impacto"])


def huella():
    return hashlib.sha256(json.dumps(RIESGOS,sort_keys=True,ensure_ascii=True).encode()).hexdigest()[:12]


def generar():
    lineas = ["# Matriz de riesgos · Archive AI Lab · Bloque 43", "",
        f"Fecha: {date.today().isoformat()}", f"Huella de la matriz: {huella()}",
        f"Riesgos: {len(RIESGOS)}", "",
        "Los valores representan estimaciones, no frecuencias medidas. Se preserva la matriz del Bloque 32 por separado.", "",
        "| ID | Riesgo | Inherente | Mitigación | Evidencia | Estado | Residual | Límites y seguimiento |",
        "|---|---|---|---|---|---|---|---|"]
    for r in sorted(RIESGOS, key=lambda x:(-residual(x),x["id"])):
        extra = (r.get("nota", "") + " " + r.get("supervision", "")).strip()
        lineas.append(f"| {r['id']} | {r['riesgo']} | {inherente(r)} {categoria(inherente(r))} | {r['mitigacion']} | {', '.join(r['evidencia'])} | {r['estado']} | {residual(r)} {categoria(residual(r))} | {extra} |")
    lineas += ["", "## Alcance", "", "Verificar mitigaciones con: `python verificar_mitigaciones_b43.py`. Las limitaciones L-01 a L-04 se admiten explícitamente sin representar una defensa completa.", "", "Sondas de alucinación: `python registrar_alucinaciones_b43.py`; los casos H-04 y H-05 continúan siendo limitaciones.", ""]
    return "\n".join(lineas)


def main(args):
    for r in sorted(RIESGOS,key=lambda x:(-residual(x),x["id"])):
        print(f"{r['id']} {categoria(inherente(r)):8} -> {categoria(residual(r)):8} {r['estado']:10} {r['riesgo']}")
    if "--escribir" in args:
        REGISTRO.parent.mkdir(parents=True,exist_ok=True)
        REGISTRO.write_text(generar(),encoding="utf-8")
        print(f"\nRegistro escrito: {REGISTRO}")
    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
