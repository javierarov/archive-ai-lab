"""Cuenta fricciones documentales y secciones exigidas por el Bloque 44."""
import argparse
import re
import unicodedata
from collections import Counter
from pathlib import Path

SECCIONES = [
    "Descripción", "Requisitos", "Instalación", "Configuración", "Cómo arrancar",
    "Cómo comprobar", "Pruebas", "Decisiones", "Estructura", "Limitaciones",
    "Problemas frecuentes",
]


def normal(texto):
    return "".join(c for c in unicodedata.normalize("NFKD", texto.casefold()) if not unicodedata.combining(c))


def secciones(texto):
    """Devuelve títulos h2 normalizados a cuerpo en Markdown."""
    resultados = {}
    for m in re.finditer(r"(?m)^##\s+(.+?)\s*$", texto):
        inicio = m.end()
        siguiente = re.search(r"(?m)^##\s+", texto[inicio:])
        fin = inicio + siguiente.start() if siguiente else len(texto)
        resultados[normal(m.group(1))] = texto[inicio:fin].strip()
    return resultados


def fricciones(ruta=Path('docs/diario_de_friccion.md')):
    texto = ruta.read_text(encoding='utf-8')
    filas = []
    for linea in texto.splitlines():
        if re.match(r'^\| F-\d{2} \|', linea):
            trozos = [x.strip() for x in linea.strip('|').split('|')]
            if len(trozos) >= 4:
                filas.append((trozos[0], trozos[2]))
    return filas


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--readme',default='README.md')
    args=p.parse_args()
    filas=fricciones()
    readme=Path(args.readme).read_text(encoding='utf-8')
    titulos=set(secciones(readme))
    conteo=Counter(n for _,n in filas)
    for n in SECCIONES:
        if conteo[n]:
            print(f'{n:22s} {conteo[n]}')
    print(f'\n{len(filas)} fricciones en {len(conteo)} secciones')
    faltan=[n for n in sorted(conteo) if not any(normal(n) in t for t in titulos)]
    if faltan:
        for x in faltan: print('FALTA sección:',x)
        return 1
    print(f'{args.readme} cubre las {len(conteo)} secciones del diario')
    return 0

if __name__=='__main__':
    raise SystemExit(main())
