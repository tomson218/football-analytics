"""
api/export_docs.py — Export the API documentation to docs/api/.

Writes:
  - docs/api/openapi.json — the OpenAPI spec FastAPI generates from the routes,
    models and docstrings.
  - docs/api/index.html   — a standalone Swagger UI page with the spec embedded,
    viewable without running the server ("Try it out" still needs it running).

Run from the backend/ directory after changing the API:
    python -m api.export_docs
"""
import json
from pathlib import Path
from common.constants import DOCS_DIR
from .main import app

API_DOCS_DIR = Path(DOCS_DIR) / "api"

HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>{title} — API docs</title>
  <link rel="stylesheet" href="https://unpkg.com/swagger-ui-dist@5/swagger-ui.css">
</head>
<body>
  <div id="swagger-ui"></div>
  <script src="https://unpkg.com/swagger-ui-dist@5/swagger-ui-bundle.js"></script>
  <script>
    SwaggerUIBundle({{
      spec: {spec},
      dom_id: '#swagger-ui',
      defaultModelsExpandDepth: 1,
    }});
  </script>
</body>
</html>
"""


def inline_refs(spec):
    """
    Replace every {"$ref": "#/components/schemas/X"} with the schema itself.
    Swagger UI cannot resolve these refs when index.html is opened from disk
    (file:// URL), so the embedded copy carries the schemas inline.

    Args:
        spec: OpenAPI spec.
    """
    schemas = spec["components"]["schemas"]

    def resolve(node):
        if "$ref" in node:
            return inline(schemas[node["$ref"].rsplit("/", 1)[1]])
        return node

    def inline(value):
        return json.loads(json.dumps(value), object_hook=resolve)

    return {**spec, "paths": inline(spec["paths"])}


def build_spec():
    """Return the app's OpenAPI spec with the local server address."""
    return {**app.openapi(), "servers": [{"url": "http://localhost:8080", "description": "Local server"}]}


def write_openapi_json(spec):
    """Save the spec to docs/api/openapi.json.

    Args:
        spec: OpenAPI spec.
    """
    spec_json = json.dumps(spec, indent=2, ensure_ascii=False)
    (API_DOCS_DIR / "openapi.json").write_text(spec_json + "\n", encoding="utf-8")


def write_swagger_page(spec):
    """Save a standalone Swagger page to docs/api/index.html.

    Args:
        spec: OpenAPI spec.
    """
    page_spec = json.dumps(inline_refs(spec), ensure_ascii=False)
    page = HTML.format(title=spec["info"]["title"], spec=page_spec)
    (API_DOCS_DIR / "index.html").write_text(page, encoding="utf-8")


def main() -> None:
    """Export the API documentation."""
    API_DOCS_DIR.mkdir(parents=True, exist_ok=True)
    spec = build_spec()
    write_openapi_json(spec)
    write_swagger_page(spec)
    print(f"API docs written to {API_DOCS_DIR}")


if __name__ == "__main__":
    main()
