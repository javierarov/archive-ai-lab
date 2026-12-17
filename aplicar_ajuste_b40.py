"""Modifica un único elemento del recuperador simulado, con precondiciones estrictas."""
from pathlib import Path

RUTA = Path("servicio_rag.py")


def aplicar(numero: int):
    texto = RUTA.read_text(encoding="utf-8")
    if numero == 1:
        buscar = '        "catalog",\n    )\n\n    pregunta_normalizada = pregunta.casefold()'
        poner = '        "catalog",\n        "ficha",  # B40-A1: ficha descriptiva en modo demo\n    )\n\n    pregunta_normalizada = pregunta.casefold()'
    elif numero == 2:
        buscar = '    pregunta_normalizada = pregunta.casefold()\n\n    if not any('
        poner = ('    pregunta_normalizada = pregunta.casefold()\n\n'
                 '    # B40-A2: no simular evidencia ante solicitudes de contraseñas.\n'
                 '    if "contraseña" in pregunta_normalizada:\n'
                 '        return []\n\n'
                 '    if not any(')
    else:
        raise ValueError("Ajuste debe ser 1 o 2")
    if texto.count(buscar) != 1:
        raise RuntimeError(f"No se puede aplicar A{numero}: código distinto al esperado o ya ajustado")
    RUTA.write_text(texto.replace(buscar, poner, 1), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    import sys
    aplicar(int(sys.argv[1]))
