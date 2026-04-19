# Synthetic API documentation corpus

Small, **generic** examples for comparing how API documentation can be authored and consumed:

| Location | What it is |
|----------|------------|
| [`examples/java-api/`](examples/java-api/) | **Plain Java library-style API** (~20 `.java` files with Javadoc under [`src/io/docinfra/corpus/items/`](examples/java-api/src/io/docinfra/corpus/items/)) — no Maven, not HTTP |
| [`examples/python-api/`](examples/python-api/) | Illustrative FastAPI-style code + **committed** [`openapi.snapshot.yaml`](examples/python-api/openapi.snapshot.yaml) |
| [`examples/rest-api/`](examples/rest-api/) | **Contract-only** REST API as [`openapi.yaml`](examples/rest-api/openapi.yaml) (no implementation) |

**You do not need to compile Java or run servers** for the REST/Python pillars (OpenAPI YAML only). For the Java pillar, **Javadoc in source** is the input; the **generated artifact** is normal **JDK Javadoc HTML** under [`docs/output/java-api/apidocs/`](docs/output/java-api/apidocs/) (checked in so you can browse it in the repo—open `index.html`).

## Optional: regenerate outputs under `docs/output/`

```bash
cd scripts
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python build_all.py
```

That writes **`docs/output/{rest-api,python-api}/reference.md`** from OpenAPI (validated). For Java, if `javadoc` is on your `PATH` (or `JAVA_HOME` is set), it also runs **`javadoc`** into **`docs/output/java-api/apidocs/`** — open `index.html` in a browser.

Java HTML only (no Python deps beyond stdlib for this step):

```bash
python3 scripts/export_javadoc.py
# or:  bash scripts/export_javadoc.sh
```

## Validate one file

```bash
cd scripts && pip install -r requirements.txt
python validate_spec.py ../examples/rest-api/openapi.yaml
```

## Non-goals

No real customer data, no proprietary third-party APIs, no production guarantees. Pin versions in `scripts/requirements.txt` if you use the optional generator.
