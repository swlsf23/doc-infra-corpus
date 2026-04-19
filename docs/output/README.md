# Generated outputs (`docs/output/`)

| Pillar | Output |
|--------|--------|
| `rest-api/` | [`reference.md`](rest-api/reference.md) — from OpenAPI YAML |
| `python-api/` | [`reference.md`](python-api/reference.md) — from OpenAPI YAML |
| `java-api/` | **HTML** — JDK Javadoc under [`java-api/apidocs/`](java-api/README.md) (`index.html` + class pages). See [`java-api/README.md`](java-api/README.md). |

Run [`scripts/build_all.py`](../scripts/build_all.py) (Markdown pillars + Javadoc if `javadoc` is available), or only Java HTML via [`scripts/export_javadoc.py`](../scripts/export_javadoc.py).
