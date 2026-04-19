# Corpus scripts (optional)

- **OpenAPI → Markdown:** `openapi_to_markdown.py` (used by `build_all.py` for REST + Python).
- **Java → Javadoc HTML:** `export_javadoc.py` / `export_javadoc.sh` run the JDK `javadoc` tool into
  `../docs/output/java-api/apidocs/`. `build_all.py` runs the same step when `javadoc` is available.

```bash
cd scripts
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python build_all.py
```

Writes `../docs/output/{rest-api,python-api}/reference.md` and (with a JDK) `../docs/output/java-api/apidocs/`.
