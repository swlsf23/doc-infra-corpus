# Python API (illustrative)

**Sample** FastAPI code for a generic items REST API. This repo treats it as **dummy / corpus** text, not a service you must install or run.

**What doc tooling should read:** [`openapi.snapshot.yaml`](openapi.snapshot.yaml) — a committed OpenAPI 3 file aligned with this example. The Python scripts under `scripts/` use that snapshot only (no `pip install` of this app required for doc generation).

If you *choose* to run the app locally for your own experiments:

```bash
cd examples/python-api
python3.12 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app:app --reload --port 8000
```
