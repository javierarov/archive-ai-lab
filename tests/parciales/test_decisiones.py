"""Pruebas puras de lectura de decisiones y limitaciones."""
from verificar_decisiones import leer_decisiones, leer_limitaciones


def test_detecta_campos_de_decision():
    texto='''## D-77 Ejemplo

- **Estado:** vigente
- **Contexto:** contexto
- **Decisión:** opción
- **Alternativas descartadas:** otra
- **Costo:** costo
'''
    campos=leer_decisiones(texto)['D-77']
    assert len(campos)==5 and campos['Estado']=='vigente'


def test_ignora_filas_malformadas_de_limitaciones():
    texto='''| LIM-01 | no hace | alucinaciones:H-04 | R-03 | efecto | decision |
| LIM-02 | inválida | demasiadas | barras | en | una | celda |
'''
    assert list(leer_limitaciones(texto))==['LIM-01']


def test_no_acepta_decisiones_sin_estado():
    assert leer_decisiones('## D-01 Vacía\n- **Costo:** algo')['D-01'].get('Estado') is None
