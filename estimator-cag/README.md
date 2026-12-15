# Software Estimator

Servicio FastAPI y cliente Streamlit para estimar proyectos de software con un formulario tipado. El proveedor LLM se llama a través de `LLMWrapper`, que mantiene fallback, caché exacta en Redis y observabilidad con structlog. La respuesta del modelo sigue siendo texto libre.

## Requisitos

- Python 3.11+ y [uv](https://docs.astral.sh/uv/) para ejecución local, o Docker Compose para la API y Redis.
- Una clave `OPENAI_API_KEY` o `ANTHROPIC_API_KEY` en `.env` (partir de `.env.example`).
- Redis accesible en `REDIS_URL` para la caché.

## Arranque

Desde este directorio:

```bash
cp .env.example .env
# Configura una clave de proveedor en .env
docker compose up --build
```

En otra terminal, para el cliente:

```bash
uv sync
uv run streamlit run streamlit_app.py
```

La API queda en `http://localhost:8000`, su documentación en `/docs` y el formulario en `http://localhost:8501`. Para arrancar la API sin Docker: `uv run uvicorn app.main:app --reload` (Redis debe estar disponible).

## Contrato

`POST /api/v1/estimate` acepta `description` (20 a 2000 caracteres), `project_type` (`mobile_app`, `web_saas`, `internal_tool`, `data_pipeline`), `detail_level` (`summary`, `medium`, `detailed`) y `output_format` (`phases_table`, `line_items`, `narrative`). Responde con `text` y `prompt_version`.

```bash
curl -X POST http://localhost:8000/api/v1/estimate \
  -H 'Content-Type: application/json' \
  -d '{"description":"Portal para reservar clases de música con pagos y recordatorios.","project_type":"web_saas","detail_level":"medium","output_format":"phases_table"}'
```

El prompt activo es `app/prompts/estimation/v1/`. `loader.py` renderiza mensajes de sistema y usuario separados. Una versión futura puede añadirse en `v2/` y seleccionarse desde el servicio. `POST /api/v1/estimate/stream` acepta el mismo body y emite tokens por SSE; el demo está en `/static/sse_demo.html`.

## Tests

```bash
uv sync --group dev
uv run pytest -q
uv run ruff check app streamlit_app.py tests
```

Los tests de `tests/prompts/` prueban únicamente el texto renderizado; no verifican la calidad de las respuestas del modelo ni llaman a proveedores externos.
