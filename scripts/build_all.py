#!/usr/bin/env python3
"""Emit outputs under docs/output/ for each corpus pillar.

- **rest-api** / **python-api:** OpenAPI YAML → validated → ``reference.md`` (Markdown).
- **java-api:** JDK ``javadoc`` → **HTML** tree under ``docs/output/java-api/apidocs/`` (standard
  multi-file API docs). If ``javadoc`` is not installed, the Java step is skipped with a message.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

from openapi_spec_validator import validate

from openapi_to_markdown import load_spec, render_openapi_to_markdown

REPO_ROOT = Path(__file__).resolve().parents[1]
OUTPUT = REPO_ROOT / "docs" / "output"
REST_SPEC = REPO_ROOT / "examples" / "rest-api" / "openapi.yaml"
JAVA_SRC = REPO_ROOT / "examples" / "java-api" / "src"
JAVA_APIDOCS = OUTPUT / "java-api" / "apidocs"
PYTHON_SPEC = REPO_ROOT / "examples" / "python-api" / "openapi.snapshot.yaml"


def _write_md(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _process_openapi(name: str, spec_path: Path, title: str) -> None:
    spec = load_spec(str(spec_path))
    validate(spec)
    base = OUTPUT / name
    _write_md(base / "reference.md", render_openapi_to_markdown(spec, title=title))


def _find_javadoc() -> str | None:
    home = os.environ.get("JAVA_HOME")
    if home:
        p = Path(home) / "bin" / "javadoc"
        if p.is_file():
            return str(p)
    return shutil.which("javadoc")


def _process_java_javadoc() -> None:
    exe = _find_javadoc()
    if not exe:
        print(
            "WARN: javadoc not found — skipping Java HTML. Install a JDK and run:\n"
            "  python scripts/export_javadoc.py\n"
            "  # or:  bash scripts/export_javadoc.sh",
            file=sys.stderr,
        )
        return
    JAVA_APIDOCS.mkdir(parents=True, exist_ok=True)
    cmd = [
        exe,
        "-encoding",
        "UTF-8",
        "-charset",
        "UTF-8",
        "-docencoding",
        "UTF-8",
        "-sourcepath",
        str(JAVA_SRC),
        "-subpackages",
        "io.docinfra.corpus.items",
        "-d",
        str(JAVA_APIDOCS),
    ]
    r = subprocess.run(cmd)
    if r.returncode != 0:
        print(
            f"WARN: javadoc exited with {r.returncode}; Java HTML not updated. "
            "Fix JDK/source issues or run: python scripts/export_javadoc.py",
            file=sys.stderr,
        )
        return
    print(f"Java: wrote Javadoc HTML under {JAVA_APIDOCS}")


def main() -> int:
    OUTPUT.mkdir(parents=True, exist_ok=True)

    _process_openapi("rest-api", REST_SPEC, title="REST API (OpenAPI contract)")
    _process_openapi("python-api", PYTHON_SPEC, title="Python API (committed OpenAPI snapshot)")
    _process_java_javadoc()

    print(f"Done. Outputs under {OUTPUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
