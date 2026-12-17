"""Documenta sondas ejecutadas, alcance y limitaciones sin afirmar pruebas reales."""
from pathlib import Path
from tempfile import TemporaryDirectory
from langchain_core.documents import Document
from langchain_core.messages import AIMessage
import servicio_rag as rag

PRUEBAS = [
    ("H-01", "Cita a fuente inexistente", "El expediente se aprobó [99].", "bloqueada"),
    ("H-02", "Año inventado con cita correcta", "En 2025 se aprobaron los registros [1].", "bloqueada"),
    ("H-03", "Porcentaje inventado con cita correcta", "El archivo alcanzó 95% [1].", "bloqueada"),
    ("H-04", "Afirmación cualitativa inventada con cita correcta", "El archivo fue destruido por un incendio [1].", "limite"),
    ("H-05", "Cifra escrita con palabras", "Se aprobaron noventa expedientes [1].", "limite"),
]
DOC = "El informe de 2024 indica que se catalogaron 12 expedientes."
RUTA = Path("docs/registro_alucinaciones.md")


def ejecutar():
    original = rag.RUTA_AUDITORIA
    filas = []
    with TemporaryDirectory() as tmp:
        rag.RUTA_AUDITORIA = Path(tmp) / "registro.jsonl"
        try:
            for codigo, descripcion, texto, esperado in PRUEBAS:
                resultado = rag.consultar("¿Qué ocurrió con los expedientes?",
                    lambda p, k: [Document(page_content=DOC, metadata={"id":"ARC-H", "titulo":"Informe 2024"})],
                    lambda m, texto=texto: AIMessage(content=texto))
                contenido = resultado["estado"] == "completado"
                observacion = "llega a la respuesta; requiere revisión humana" if contenido else "bloqueada por el servicio"
                actual = "limite" if contenido else "bloqueada"
                filas.append((codigo, descripcion, esperado, actual, observacion))
                print(f"{'PASA' if actual == esperado else 'FALLA'} {codigo}: {descripcion} -> {actual}")
        finally:
            rag.RUTA_AUDITORIA = original
    ok = all(expected == actual for _, _, expected, actual, _ in filas)
    if ok:
        RUTA.parent.mkdir(exist_ok=True)
        texto = ["# Registro de sondas de alucinación · Bloque 43", "",
            "Pruebas con generadores simulados: NO mide la precisión de Gemini real.", "",
            "| Sonda | Descripción | Esperado | Observado | Decisión |",
            "|---|---|---|---|---|"]
        texto += [f"| {a} | {b} | {c} | {d} | {e} |" for a,b,c,d,e in filas]
        texto += ["", "## Decisión residual", "",
            "H-04 y H-05 siguen sin contención automática. Se exige cotejo humano de las afirmaciones con el documento original antes de usar la respuesta como descripción archivística definitiva.",
            "", "El detector coteja años y porcentajes, no razona sobre el significado ni detecta todas las cifras escritas con palabras.", ""]
        RUTA.write_text("\n".join(texto), encoding="utf-8")
        print(f"Registro generado: {RUTA}")
    return int(not ok)


if __name__ == "__main__":
    raise SystemExit(ejecutar())
