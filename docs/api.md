# Referencia de la API · Archive AI Lab

Esta página se genera a partir de OpenAPI y de peticiones ejecutadas en memoria con el modo **demo**. No mide Gemini ni ChromaDB reales.

Huella del contrato y ejemplos: `546b44a42e2b`

## Contrato OpenAPI

FastAPI expone el contrato interactivo en `http://127.0.0.1:8765/docs` cuando Docker Compose está activo.

| Método | Ruta | Propósito | Respuestas declaradas por OpenAPI |
|---|---|---|---|
| GET | `/salud` | Comprobar estado del servicio | 200 |
| POST | `/consultar` | Consultar el archivo documental | 200, 422 |

## Esquemas y reglas

- `POST /consultar`: JSON con `pregunta` obligatoria, texto de entre 3 y 500 caracteres, sin espacios iniciales o finales.
- Respuesta de consulta: `estado`, `respuesta` y `fuentes`, con `numero`, `id` y `titulo` por fuente.
- `GET /salud`: cuerpo JSON con `estado` igual a `ok` cuando el servicio está disponible.
- Código 200 con `sin_contexto_seguro` o `sin_citas_verificables` es abstención, no un error HTTP.
- Los errores 422, 404 y 405 usan el contrato uniforme de `servicio/errores.py`. Los cuerpos de abajo se obtuvieron realmente.

## Ejemplos ejecutados en modo demo

### API-01: Salud del servicio

**Petición**

```json
{
  "metodo": "GET",
  "ruta": "/salud"
}
```

**Respuesta HTTP 200**

```json
{
  "estado": "ok"
}
```

### API-02: Consulta archivística con fuente (demo)

**Petición**

```json
{
  "metodo": "POST",
  "ruta": "/consultar",
  "json": {
    "pregunta": "¿Qué metadatos identifican un documento?"
  }
}
```

**Respuesta HTTP 200**

```json
{
  "estado": "completado",
  "respuesta": "Los metadatos descriptivos incluyen titulo, fecha y productor [1].",
  "fuentes": [
    {
      "numero": 1,
      "id": "RAG-001",
      "titulo": "Descripcion archivistica"
    }
  ]
}
```

### API-03: Consulta fuera de alcance y abstención

**Petición**

```json
{
  "metodo": "POST",
  "ruta": "/consultar",
  "json": {
    "pregunta": "¿Qué temperatura hace en Neptuno?"
  }
}
```

**Respuesta HTTP 200**

```json
{
  "estado": "sin_contexto_seguro",
  "respuesta": "No tengo informacion documental segura suficiente para responder.",
  "fuentes": []
}
```

### API-04: Falta el campo obligatorio

**Petición**

```json
{
  "metodo": "POST",
  "ruta": "/consultar",
  "json": {}
}
```

**Respuesta HTTP 422**

```json
{
  "codigo": "ENTRADA_INVALIDA",
  "mensaje": "La solicitud contiene datos inválidos."
}
```

### API-05: Pregunta demasiado corta

**Petición**

```json
{
  "metodo": "POST",
  "ruta": "/consultar",
  "json": {
    "pregunta": "ab"
  }
}
```

**Respuesta HTTP 422**

```json
{
  "codigo": "ENTRADA_INVALIDA",
  "mensaje": "La solicitud contiene datos inválidos."
}
```

### API-06: Pregunta supera 500 caracteres

**Petición**

```json
{
  "metodo": "POST",
  "ruta": "/consultar",
  "json": {
    "pregunta": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
  }
}
```

**Respuesta HTTP 422**

```json
{
  "codigo": "ENTRADA_INVALIDA",
  "mensaje": "La solicitud contiene datos inválidos."
}
```

### API-07: Ruta inexistente

**Petición**

```json
{
  "metodo": "GET",
  "ruta": "/ruta-inexistente"
}
```

**Respuesta HTTP 404**

```json
{
  "codigo": "NO_ENCONTRADO",
  "mensaje": "El recurso solicitado no existe."
}
```

### API-08: Método no permitido

**Petición**

```json
{
  "metodo": "GET",
  "ruta": "/consultar"
}
```

**Respuesta HTTP 405**

```json
{
  "codigo": "METODO_NO_PERMITIDO",
  "mensaje": "El método HTTP no está permitido."
}
```

## Seguridad y límites

- Todas las peticiones de esta referencia se ejecutan contra dobles simulados, sin credenciales reales.
- Las citas existentes pueden no demostrar la verdad de una afirmación; revisa `docs/registro_alucinaciones.md`.
- El servicio expuesto no exige autenticación ni revisión humana obligatoria; es un laboratorio educativo.
- Para regenerar: `python generar_api_md.py`. Para verificar vigencia: `python generar_api_md.py --comprobar`.
