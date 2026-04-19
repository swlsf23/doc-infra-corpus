"""Run the JDK ``javadoc`` tool to emit HTML under ``docs/output/java-api/apidocs/``."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
JAVA_SRC = REPO_ROOT / "examples" / "java-api" / "src"
OUT = REPO_ROOT / "docs" / "output" / "java-api" / "apidocs"


def _find_javadoc() -> str | None:
    home = os.environ.get("JAVA_HOME")
    if home:
        p = Path(home) / "bin" / "javadoc"
        if p.is_file():
            return str(p)
    return shutil.which("javadoc")


def main() -> int:
    exe = _find_javadoc()
    if not exe:
        print(
            "ERROR: javadoc not found. Install a JDK (e.g. Temurin 21) and ensure "
            "`javadoc` is on PATH or set JAVA_HOME.",
            file=sys.stderr,
        )
        return 1

    OUT.mkdir(parents=True, exist_ok=True)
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
        str(OUT),
    ]
    cmd.extend(sys.argv[1:])
    print("Running:", " ".join(cmd))
    subprocess.run(cmd, check=True)
    print(f"Wrote Javadoc HTML under {OUT}")
    print(f"Open: file://{OUT.resolve()}/index.html")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
