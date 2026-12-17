# Bloque 44 · Instrucciones de comprobación

## Alcance y honestidad

La evaluación del README es sobre el sistema **demo** con API real FastAPI y modelos/documentos simulados.
No demuestra calidad de Gemini ni despliegue productivo. El diario de fricción es una revisión estática
de las instrucciones antiguas; no se realizó una evaluación con usuario ajeno al proyecto.

## Orden propuesto

1. Desde `main` actualizado, crear la rama `feature/bloque44-readme` y extraer el ZIP.
2. Ejecutar `python contar_friccion.py --readme README.md`.
3. Ejecutar `python verificar_readme.py` y `python -m pytest -q` desde el entorno virtual existente.
4. Hacer commit de los archivos B44 antes de ejecutar el ensayo en frío.
5. Ejecutar `python probar_en_frio.py` desde la rama que contiene el commit. El script clona el **commit** a un directorio temporal, crea su propio entorno virtual, instala dependencias, ejecuta todas las pruebas, inicia una API demo local y consulta una fuente. Puede descargar paquetes; requiere conexión al índice de Python.
6. Si los cinco pasos pasan, subir y abrir PR para fusionarlo. Si un paso falla, revisar la causa y corregir antes de publicar.

## Límites

- Una instalación fría completa necesita conexión para instalar paquetes; no se finge el paso si falta conectividad.
- No es necesario Docker para la prueba en frío; la ruta de Docker ya se validó en los bloques 38–41.
- El ensayo usa `127.0.0.1:9876` y no guarda credenciales ni envía solicitudes a Gemini.
- El script no usa ni modifica `vectorstore/`, `.env` ni carpetas de otros proyectos.
