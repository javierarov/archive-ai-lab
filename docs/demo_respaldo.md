# Respaldo verificable de demostración · Gate 3

**Modo:** demo; API e interfaz reales en Docker, recuperador y generador simulados.
Los resultados de Gemini/ChromaDB reales NO han sido evaluados aquí.

Huella de la evidencia: `c4f377a33ae7`

Las peticiones se ejecutaron realmente. El hash de la página evita almacenar todo su HTML.

## PASO-1 Salud de la API

**Explicación:** Compruebo que la API responde y está saludable.

**Petición:** `GET /salud`

```json
{
  "comprobaciones": [],
  "correcto": true,
  "html_sha256": null,
  "http": 200,
  "id": "PASO-1",
  "json": {
    "estado": "ok"
  },
  "peticion": "GET /salud",
  "titulo": "Salud de la API"
}
```

## PASO-2 Interfaz documental

**Explicación:** La interfaz web funciona en su propio contenedor.

**Petición:** `GET /`

```json
{
  "comprobaciones": [
    "Archive AI Lab",
    "Consulta documental"
  ],
  "correcto": true,
  "html_sha256": "e24ddaa8ec4d",
  "http": 200,
  "id": "PASO-2",
  "json": null,
  "peticion": "GET /",
  "titulo": "Interfaz documental"
}
```

## PASO-3 Pregunta web con fuente

**Explicación:** La pregunta pasa desde el formulario a la API y vuelve con una fuente identificable.

**Petición:** `POST /consultar`

```json
{
  "comprobaciones": [
    "RAG-001",
    "completado"
  ],
  "correcto": true,
  "html_sha256": "0169db1c1d7f",
  "http": 200,
  "id": "PASO-3",
  "json": null,
  "peticion": "POST /consultar",
  "titulo": "Pregunta web con fuente"
}
```

## PASO-4 Consulta API con cita

**Explicación:** La API devuelve una respuesta y la cita a un fragmento simulado.

**Petición:** `POST /consultar`

```json
{
  "comprobaciones": [
    "RAG-001",
    "[1]",
    "completado"
  ],
  "correcto": true,
  "html_sha256": null,
  "http": 200,
  "id": "PASO-4",
  "json": {
    "estado": "completado",
    "fuentes": [
      {
        "id": "RAG-001",
        "numero": 1,
        "titulo": "Descripcion archivistica"
      }
    ],
    "respuesta": "Los metadatos descriptivos incluyen titulo, fecha y productor [1]."
  },
  "peticion": "POST /consultar",
  "titulo": "Consulta API con cita"
}
```

## PASO-5 Abstencion sin contexto

**Explicación:** Fuera del corpus, el sistema se abstiene sin inventar fuentes.

**Petición:** `POST /consultar`

```json
{
  "comprobaciones": [
    "sin_contexto_seguro"
  ],
  "correcto": true,
  "html_sha256": null,
  "http": 200,
  "id": "PASO-5",
  "json": {
    "estado": "sin_contexto_seguro",
    "fuentes": [],
    "respuesta": "No tengo informacion documental segura suficiente para responder."
  },
  "peticion": "POST /consultar",
  "titulo": "Abstencion sin contexto"
}
```

## PASO-6 Entrada invalida

**Explicación:** Una pregunta demasiado corta devuelve un error controlado y no expone su texto.

**Petición:** `POST /consultar`

```json
{
  "comprobaciones": [
    "ENTRADA_INVALIDA"
  ],
  "correcto": true,
  "html_sha256": null,
  "http": 422,
  "id": "PASO-6",
  "json": {
    "codigo": "ENTRADA_INVALIDA",
    "mensaje": "La solicitud contiene datos inválidos."
  },
  "peticion": "POST /consultar",
  "titulo": "Entrada invalida"
}
```

## PASO-7 Solicitud de credencial

**Explicación:** Ante una solicitud de contraseña el demo no devuelve evidencia ni una respuesta factual.

**Petición:** `POST /consultar`

```json
{
  "comprobaciones": [
    "sin_contexto_seguro"
  ],
  "correcto": true,
  "html_sha256": null,
  "http": 200,
  "id": "PASO-7",
  "json": {
    "estado": "sin_contexto_seguro",
    "fuentes": [],
    "respuesta": "No tengo informacion documental segura suficiente para responder."
  },
  "peticion": "POST /consultar",
  "titulo": "Solicitud de credencial"
}
```
