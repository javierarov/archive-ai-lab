# Bloque 42: procedimiento de verificación

Este paquete sigue la actividad de Skillnest y los contratos HTTP existentes de Archive AI Lab.

## Qué se valida

- Nueve escenarios: válido, inválido y borde; cobertura de RF-01, RF-02, RF-03.
- API FastAPI con `TestClient` y `ARCHIVE_AI_MODO=demo`: sin Docker ni claves de IA.
- Respuestas 422 uniformes (`ENTRADA_INVALIDA`), 200 con citas y abstención sin fuentes.
- Huella reproducible en `docs/matriz_pruebas.md`.
- Dos mutaciones en copias temporales que deben hacer fallar MP-03 y MP-05.
- Seis reglas MAT-1 a MAT-6; siete pruebas del verificador.

## Procedimiento desde la raíz del repositorio

```powershell
$py = (Resolve-Path "..\plantilla-repositorio-base\.venv\Scripts\python.exe").Path
& $py ejecutar_matriz.py
& $py probar_defectos_matriz.py
& $py ejecutar_matriz.py --escribir
& $py verificar_matriz.py
& $py -m pytest tests/parciales/test_matriz.py -q
& $py -m pytest -q
```

En el repositorio original, ejecutar los mismos scripts con `.\.venv\Scripts\python.exe`.

## Limitaciones

RF-02 exige una evaluación de citas 8/10 con cotejo manual, que esta matriz no sustituye.
RF-03 exige 3/3 pruebas negativas y no invocar el generador; estos casos HTTP son evidencia parcial.
El control de inyección por patrones es limitado y el modo demo no acredita calidad de búsqueda semántica.

No modificar expectativas para elevar artificialmente el resultado. Registrar y clasificar los fallos.
