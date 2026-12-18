"""Swagger UI (/api/docs) powered by Flasgger using the OpenAPI 3 contract."""
import json
from pathlib import Path

from flasgger import Swagger
from flask import request, send_file

SPEC_PATH = Path(__file__).resolve().parent / "openapi.yaml"


def register_docs(app):
    """Expose local Swagger UI assets (no external CDN required at defense time)."""

    @app.after_request
    def _clean_openapi_spec(response):
        # Flasgger merges its Swagger 2.0 default template (adding `swagger` and
        # `definitions`). Strip those keys so Swagger UI receives a pure OpenAPI 3.0 document.
        if request.path == "/api/openapi.json" and response.is_json:
            data = response.get_json(silent=True) or {}
            data.pop("swagger", None)
            data.pop("definitions", None)
            data.pop("basePath", None)
            data.pop("host", None)
            response.set_data(json.dumps(data))
            response.mimetype = "application/json"
        return response

    @app.get("/api/openapi.yaml")
    def openapi_yaml():
        return send_file(SPEC_PATH, mimetype="application/yaml", as_attachment=False, download_name="openapi.yaml")

    if not SPEC_PATH.exists():
        return

    swagger_config = {
        "headers": [],
        "specs": [
            {
                "endpoint": "starclass_openapi",
                "route": "/api/openapi.json",
                "rule_filter": lambda rule: False,
                "model_filter": lambda tag: True,
            }
        ],
        "static_url_path": "/flasgger_static",
        "swagger_ui": True,
        "specs_route": "/api/docs/",
        "title": "StarClass API Documentation",
    }
    Swagger(app, template_file=str(SPEC_PATH), config=swagger_config)
