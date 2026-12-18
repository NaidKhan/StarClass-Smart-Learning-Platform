"""Insert an auto-generated endpoint contract table from openapi.yaml into D-2."""
from pathlib import Path
import re
import yaml

ROOT = Path(__file__).resolve().parent.parent
spec = yaml.safe_load((ROOT / "backend" / "starclass" / "openapi.yaml").read_text(encoding="utf-8"))
doc_path = ROOT / "docs" / "D-2_System_Design.md"

TAG_ORDER = ["Public", "Auth", "Courses", "Questions", "Exams", "Live Sessions", "Admin", "Dashboard"]
METHOD_ORDER = ["get", "post", "put", "delete", "patch"]


def access_label(operation):
    if not operation.get("security"):
        return "Public"
    desc = operation.get("description", "")
    match = re.search(r"Allowed roles: ([^.]+)\.", desc)
    if match:
        return match.group(1).replace("teacher, admin", "Teacher / Admin").replace("student", "Student")
    return "Any authenticated"


def params_label(operation):
    parts = []
    for param in operation.get("parameters", []):
        if param["in"] == "path":
            parts.append(f"`{param['name']}` (path)")
        else:
            parts.append(f"`{param['name']}` (query)")
    body = operation.get("requestBody", {})
    if body:
        schema = body.get("content", {}).get("application/json", {}).get("schema", {})
        ref = schema.get("$ref", "")
        parts.append(f"body `{ref.split('/')[-1]}`" if ref else "JSON body")
    return ", ".join(parts) or "—"


def success_label(operation):
    responses = operation.get("responses", {})
    for code in ("201", "200"):
        if code in responses:
            return f"{code} {responses[code]['description']}"
    return "200 OK"


sections = []
sections.append("The table below is generated from `backend/starclass/openapi.yaml` (OpenAPI 3.0.3). "
                "All protected routes require `Authorization: Bearer <JWT>`; responses use the unified envelope described in §5.1.")
count = 0
for tag in TAG_ORDER:
    rows = []
    for path, methods in spec["paths"].items():
        for method in METHOD_ORDER:
            if method not in methods:
                continue
            operation = methods[method]
            if tag not in operation.get("tags", []):
                continue
            rows.append(
                f"| `{method.upper()}` | `{path}` | {access_label(operation)} | {operation['summary']} | {params_label(operation)} | {success_label(operation)} |"
            )
            count += 1
    if rows:
        sections.append(f"\n#### {tag}\n")
        sections.append("| Method | Path | Access | Purpose | Parameters / body | Success response |")
        sections.append("|---|---|---|---|---|---|")
        sections.extend(rows)

table = "\n".join(sections) + f"\n\n*Total: {count} documented operations across {len(spec['paths'])} paths (generated from the OpenAPI contract).*"
text = doc_path.read_text(encoding="utf-8")
text = re.sub(r"<!-- BEGIN_API_CONTRACT -->.*?<!-- END_API_CONTRACT -->",
              f"<!-- BEGIN_API_CONTRACT -->\n{table}\n<!-- END_API_CONTRACT -->", text, flags=re.S)
doc_path.write_text(text, encoding="utf-8")
print(f"Inserted {count} operations across {len(spec['paths'])} paths into D-2")
