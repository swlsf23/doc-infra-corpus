#!/usr/bin/env bash
# Generate standard JDK Javadoc HTML for examples/java-api (no Maven).
# Requires a JDK on PATH (javadoc) or JAVA_HOME pointing at one.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SRC="$ROOT/examples/java-api/src"
OUT="$ROOT/docs/output/java-api/apidocs"
mkdir -p "$OUT"

if [[ -n "${JAVA_HOME:-}" && -x "${JAVA_HOME}/bin/javadoc" ]]; then
  JAVADOC="${JAVA_HOME}/bin/javadoc"
else
  JAVADOC="javadoc"
fi

exec "$JAVADOC" \
  -encoding UTF-8 \
  -charset UTF-8 \
  -docencoding UTF-8 \
  -sourcepath "$SRC" \
  -subpackages io.docinfra.corpus.items \
  -d "$OUT" \
  "$@"
