"""Turn OpenAPI 3.x into **human-readable** Markdown API reference.

This module intentionally does **not** dump giant JSON blobs into the output. The
reference text comes from OpenAPI fields such as ``summary``, ``description``,
parameter descriptions, and schema ``description`` / property metadata—rendered
as tables and short prose so ``docs/output/*/reference.md`` reads like documentation.
"""

from __future__ import annotations

import json
from collections.abc import Mapping, MutableMapping
from typing import Any


def _esc(s: str) -> str:
    return s.replace("\r\n", "\n").replace("\n", " ").replace("|", "\\|").strip()


def _resolve_ref(spec: Mapping[str, Any], ref: str, *, _seen: set[str] | None = None) -> Any:
    """Follow an internal JSON Pointer (e.g. #/components/schemas/Item)."""
    if not ref.startswith("#/"):
        return None
    _seen = _seen or set()
    if ref in _seen:
        return None
    _seen.add(ref)
    node: Any = spec
    for part in ref[2:].split("/"):
        if not isinstance(node, MutableMapping):
            return None
        node = node.get(part)
    return node


def _type_label(schema: Mapping[str, Any] | None, spec: Mapping[str, Any]) -> str:
    if not schema:
        return "object"
    if "$ref" in schema:
        name = schema["$ref"].split("/")[-1]
        return f"[{name}](#schema-{name.lower()})"
    t = schema.get("type")
    if t == "array":
        items = schema.get("items") or {}
        return f"array of {_type_label(items, spec)}"
    if isinstance(t, list):
        return " | ".join(str(x) for x in t)
    fmt = schema.get("format")
    if fmt:
        return f"{t} ({fmt})" if t else str(fmt)
    return str(t or "object")


def _render_object_properties(
    schema: Mapping[str, Any],
    spec: Mapping[str, Any],
    *,
    required_keys: set[str] | None = None,
) -> list[str]:
    """Markdown table rows for an object schema (no raw JSON)."""
    required_keys = required_keys or set(schema.get("required") or [])
    props = schema.get("properties")
    if not isinstance(props, dict) or not props:
        return ["_No properties defined in this schema._", ""]

    lines = ["| Property | Type | Required | Description |", "| --- | --- | --- | --- |"]
    for key in sorted(props.keys()):
        sub = props[key]
        if not isinstance(sub, dict):
            continue
        if "$ref" in sub:
            sub = _resolve_ref(spec, sub["$ref"]) or sub
        if not isinstance(sub, dict):
            continue
        desc = _esc(str(sub.get("description") or ""))
        req = "yes" if key in required_keys else "no"
        lines.append(f"| `{key}` | {_type_label(sub, spec)} | {req} | {desc} |")
    lines.append("")
    return lines


def _render_schema_section(name: str, schema: Mapping[str, Any], spec: Mapping[str, Any]) -> list[str]:
    anchor = f"schema-{name.lower()}"
    lines = [f'<a id="{anchor}"></a>', f"### {name}", ""]

    desc = schema.get("description")
    if desc:
        lines.append(str(desc).strip())
        lines.append("")

    if schema.get("type") == "object" or schema.get("properties"):
        lines.extend(_render_object_properties(schema, spec))
    elif "$ref" in schema:
        resolved = _resolve_ref(spec, schema["$ref"])
        if isinstance(resolved, dict):
            lines.extend(_render_object_properties(resolved, spec))
        else:
            lines.append(f"See reference: `{schema['$ref']}`")
            lines.append("")
    else:
        lines.append(f"**Type:** {_type_label(schema, spec)}")
        if schema.get("example") is not None:
            lines.append("")
            lines.append(f"**Example:** {_esc(str(schema['example']))}")
        lines.append("")

    return lines


def _deref_parameter(p: Mapping[str, Any], spec: Mapping[str, Any]) -> Mapping[str, Any]:
    if "$ref" in p:
        resolved = _resolve_ref(spec, p["$ref"])
        if isinstance(resolved, dict):
            return resolved
    return p


def _describe_request_body(rb: Mapping[str, Any], spec: Mapping[str, Any]) -> list[str]:
    lines: list[str] = []
    lines.append("**Request body**" + (" _(required)_" if rb.get("required") else " _(optional)_"))
    lines.append("")
    for ct, body in (rb.get("content") or {}).items():
        if not isinstance(body, dict):
            continue
        lines.append(f"- **Media type:** `{ct}`")
        sch = body.get("schema")
        if isinstance(sch, dict) and "$ref" in sch:
            ref_name = sch["$ref"].split("/")[-1]
            lines.append(f"  - **Schema:** [{ref_name}](#schema-{ref_name.lower()}) (see Data models below).")
        elif isinstance(sch, dict) and sch.get("properties"):
            lines.append("  - **Fields:**")
            lines.append("")
            lines.extend(["  " + x for x in _render_object_properties(sch, spec)])
        elif isinstance(sch, dict):
            lines.append(f"  - **Shape:** {_type_label(sch, spec)}")
        ex = body.get("example")
        if ex is not None:
            if isinstance(ex, (dict, list)):
                ex_s = json.dumps(ex, ensure_ascii=False)
            else:
                ex_s = str(ex)
            lines.append(f"  - **Example value:** `{_esc(ex_s)}`")
        lines.append("")
    return lines


def _describe_response(code: str, r: Mapping[str, Any], spec: Mapping[str, Any]) -> str:
    desc = _esc(str(r.get("description") or ""))
    parts = [desc]
    for ct, body in (r.get("content") or {}).items():
        sch = body.get("schema") if isinstance(body, dict) else None
        if isinstance(sch, dict) and "$ref" in sch:
            n = sch["$ref"].split("/")[-1]
            parts.append(f"Body `{ct}`: schema [{n}](#schema-{n.lower()})")
        elif isinstance(sch, dict) and sch.get("properties"):
            parts.append(f"Body `{ct}`: object with fields {', '.join(sorted(sch['properties'].keys()))}")
    return _esc(" — ".join(parts))


def render_openapi_to_markdown(spec: Mapping[str, Any], *, title: str | None = None) -> str:
    """Emit Markdown API reference: prose + tables only (no full-spec JSON dumps)."""
    info = spec.get("info") or {}
    doc_title = title or str(info.get("title") or "API reference")
    version = info.get("version", "")
    desc = info.get("description")

    lines: list[str] = []
    lines.append(f"# {doc_title}")
    if version:
        lines.append("")
        lines.append(f"**Version:** `{_esc(str(version))}`")
    if desc:
        lines.append("")
        lines.append(str(desc).strip())

    lines.append("")
    lines.append("## Overview")
    lines.append("")
    lines.append(
        "This page is generated from an OpenAPI description. Narrative text comes from "
        "each operation’s summary and description, from parameter and field descriptions, "
        "and from component schema descriptions—not from dumping the raw YAML/JSON spec."
    )
    lines.append("")
    lines.append("## Endpoints")
    lines.append("")

    paths = spec.get("paths") or {}
    for path in sorted(paths.keys()):
        path_item = paths[path]
        if not isinstance(path_item, dict):
            continue

        inherited_params = [p for p in (path_item.get("parameters") or []) if isinstance(p, dict)]

        for method in ("get", "post", "put", "patch", "delete", "head", "options"):
            op = path_item.get(method)
            if not isinstance(op, dict):
                continue

            op_params = inherited_params + [p for p in (op.get("parameters") or []) if isinstance(p, dict)]
            op_id = op.get("operationId") or f"{method}_{path}".replace("/", "_")
            summary = op.get("summary") or op_id
            op_desc = op.get("description")

            lines.append(f"## `{method.upper()} {path}`")
            lines.append("")
            lines.append(f"**{ _esc(str(summary)) }**")
            lines.append("")
            if op_desc:
                lines.append(str(op_desc).strip())
                lines.append("")

            if op_params:
                lines.append("### Parameters")
                lines.append("")
                lines.append("| Name | In | Required | Description |")
                lines.append("| --- | --- | --- | --- |")
                for raw in op_params:
                    p = _deref_parameter(raw, spec)
                    name = p.get("name", "")
                    inn = p.get("in", "")
                    req = "yes" if p.get("required") else "no"
                    pd = p.get("description") or ""
                    sch = p.get("schema")
                    if isinstance(sch, dict) and not pd:
                        pd = str(sch.get("description") or "")
                    lines.append(f"| `{name}` | {inn} | {req} | {_esc(str(pd))} |")
                lines.append("")

            rb = op.get("requestBody")
            if isinstance(rb, dict):
                lines.append("### Request body")
                lines.append("")
                lines.extend(_describe_request_body(rb, spec))

            responses = op.get("responses") or {}
            if responses:
                lines.append("### Responses")
                lines.append("")
                lines.append("| HTTP status | Meaning |")
                lines.append("| --- | --- |")
                for code in sorted(responses.keys(), key=lambda c: (len(str(c)), str(c))):
                    r = responses[code]
                    if not isinstance(r, dict):
                        lines.append(f"| `{code}` | |")
                        continue
                    if "$ref" in r:
                        resolved = _resolve_ref(spec, r["$ref"])
                        if isinstance(resolved, dict):
                            r = resolved
                    lines.append(f"| `{code}` | {_describe_response(str(code), r, spec)} |")
                lines.append("")

    comps = spec.get("components", {}).get("schemas") or {}
    if isinstance(comps, dict) and comps:
        lines.append("## Data models")
        lines.append("")
        lines.append(
            "Structured request and response bodies use these models. "
            "Each table lists fields as they would appear in API documentation—not as raw JSON Schema."
        )
        lines.append("")
        for name in sorted(comps.keys()):
            sch = comps[name]
            if isinstance(sch, dict):
                lines.extend(_render_schema_section(name, sch, spec))

    return "\n".join(lines).rstrip() + "\n"


def load_spec(path: str) -> dict[str, Any]:
    if path.endswith(".yaml") or path.endswith(".yml"):
        import yaml

        with open(path, encoding="utf-8") as f:
            data = yaml.safe_load(f)
    else:
        import json

        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    if not isinstance(data, dict):
        raise ValueError("OpenAPI document must be a JSON/YAML object at the root.")
    return data
