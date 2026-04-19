"""Validate an OpenAPI 3 document on disk."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from openapi_spec_validator import validate

from openapi_to_markdown import load_spec


def main() -> int:
    p = argparse.ArgumentParser(description="Validate OpenAPI 3.x YAML or JSON.")
    p.add_argument("path", type=Path, help="Path to openapi.yaml or openapi.json")
    args = p.parse_args()
    path = args.path.resolve()
    if not path.is_file():
        print(f"Not a file: {path}", file=sys.stderr)
        return 2
    validate(load_spec(str(path)))
    print(f"OK: {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
