
import ast
import difflib
import hashlib

from datetime import datetime, timezone
from pathlib import Path


RAIZ = Path(__file__).resolve().parent


def obtener_prompt_desde_codigo(archivo, variable):
    """Lee una constante de texto sin ejecutar el módulo."""

    ruta = RAIZ / archivo
    contenido = ruta.read_text(encoding="utf-8-sig")
    arbol = ast.parse(contenido)

    for nodo in arbol.body:
        if not isinstance(nodo, ast.Assign):
            continue

        nombres = [
            objetivo.id
            for objetivo in nodo.targets
            if isinstance(objetivo, ast.Name)
        ]

        if variable not in nombres:
            continue

        valor = nodo.value

        if isinstance(valor, ast.Constant):
            if isinstance(valor.value, str):
                return valor.value

        if (
            isinstance(valor, ast.Call)
            and isinstance(valor.func, ast.Attribute)
            and valor.func.attr == "strip"
            and isinstance(valor.func.value, ast.Constant)
            and isinstance(valor.func.value.value, str)
            and not valor.args
            and not valor.keywords
        ):
            return valor.func.value.value.strip()

    raise ValueError(
        f"No se encontró la constante {variable} "
        f"en {archivo}"
    )


def huella_prompt(texto):
    return hashlib.sha256(
        texto.encode("utf-8")
    ).hexdigest()[:12]


class RegistroDePrompts:

    def __init__(self):
        self.versiones = []

    def registrar(
        self,
        nombre,
        texto,
        autor,
        nota,
        origen,
    ):
        if not texto.strip():
            raise ValueError("El prompt no puede estar vacío.")

        version = {
            "nombre": nombre,
            "numero_version": len(self.versiones) + 1,
            "texto": texto,
            "huella": huella_prompt(texto),
            "autor": autor,
            "fecha": datetime.now(
                timezone.utc
            ).isoformat(),
            "nota": nota,
            "origen": origen,
        }

        self.versiones.append(version)
        return version

    def ultima(self, nombre):
        candidatas = [
            version
            for version in self.versiones
            if version["nombre"] == nombre
        ]

        return candidatas[-1] if candidatas else None


def comparar_prompts(anterior, nuevo):

    return list(
        difflib.unified_diff(
            anterior.splitlines(),
            nuevo.splitlines(),
            fromfile="version_anterior",
            tofile="version_nueva",
            lineterm="",
        )
    )


def main():

    prompt_original = obtener_prompt_desde_codigo(
        "registro_rag.py",
        "PROMPT",
    )

    instrucciones_seguras = obtener_prompt_desde_codigo(
        "src/integracion_rag_bloque31.py",
        "INSTRUCCIONES_SISTEMA",
    )

    registro = RegistroDePrompts()

    registro.registrar(
        nombre="instrucciones_rag_archivistico",
        texto=prompt_original,
        autor="Archive AI Lab",
        nota="Versión original del flujo RAG del Bloque 28",
        origen="registro_rag.py",
    )

    registro.registrar(
        nombre="instrucciones_rag_archivistico",
        texto=instrucciones_seguras,
        autor="Archive AI Lab",
        nota=(
            "Instrucciones del sistema con controles "
            "contra inyección indirecta, Bloque 31"
        ),
        origen="src/integracion_rag_bloque31.py",
    )

    print("BLOQUE 32: VERSIONADO DE PROMPTS")
    print("=" * 60)

    for version in registro.versiones:
        print(
            f"v{version['numero_version']} | "
            f"{version['huella']} | "
            f"{version['nota']}"
        )

    print("\nHUELLAS DIFERENTES:")

    print(
        registro.versiones[0]["huella"]
        != registro.versiones[1]["huella"]
    )

    print("\nÚLTIMA VERSIÓN:")

    ultima = registro.ultima(
        "instrucciones_rag_archivistico"
    )

    print(
        f"v{ultima['numero_version']} | "
        f"{ultima['huella']}"
    )

    print("\nDIFERENCIAS:")

    for linea in comparar_prompts(
        prompt_original,
        instrucciones_seguras,
    ):
        print(linea)

    print("\nSIN LLAMADAS A MODELOS DE IA")


if __name__ == "__main__":
    main()
