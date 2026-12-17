"""Inspecciona un caso concreto sin escribir ni modificar resultados.

Ejemplo: python mirar.py MP-03
"""
import json
import sys
from ejecutar_matriz import abrir_cliente, cargar, ejecutar


def main():
    ident = sys.argv[1] if len(sys.argv) > 1 else "MP-01"
    casos = [x for x in cargar() if x["id"] == ident]
    if len(casos) != 1:
        print("No existe ese escenario")
        return 1
    cliente = abrir_cliente()
    try:
        resultado = ejecutar(cliente, casos)[0]
    finally:
        cliente.close()
        if hasattr(cliente, "_b42_carpeta"):
            cliente._b42_carpeta.cleanup()
    print(json.dumps(resultado, indent=2, ensure_ascii=False))
    return int(resultado["resultado"] != "PASA")

if __name__ == "__main__":
    raise SystemExit(main())
