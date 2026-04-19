"""Optional: build a Javadoc-*inspired* single Markdown file (not used by ``build_all.py``).

For real JDK Javadoc **HTML** output, use ``export_javadoc.py`` / ``export_javadoc.sh`` instead.
"""

from __future__ import annotations

import re
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path


def _clean_doc_body(raw: str) -> str:
    lines = []
    for line in raw.splitlines():
        t = line.strip()
        if t.startswith("*"):
            t = t[1:].lstrip()
        if t.startswith("@param "):
            rest = t[len("@param ") :].strip()
            space = rest.find(" ")
            if space != -1:
                name, desc = rest[:space], rest[space + 1 :].strip()
                t = f"- **`{name}`:** {desc}"
            else:
                t = f"- **Parameter:** {rest}"
        elif t.startswith("@return "):
            t = f"- **Returns:** {t[len('@return ') :].strip()}"
        elif t.startswith("@throws "):
            t = f"- **Throws:** {t[len('@throws ') :].strip()}"
        lines.append(t)
    text = "\n".join(lines).strip()
    text = re.sub(r"\{@code\s+([^}]+)\}", r"`\1`", text)
    text = re.sub(r"\{@link\s+([^#}\s]+)(?:#[^}]+)?\}", r"`\1`", text)
    text = text.replace("<p>", "\n\n").replace("</p>", "")
    text = text.replace("<b>", "**").replace("</b>", "**")
    text = text.replace("<em>", "_").replace("</em>", "_")
    text = text.replace("<strong>", "**").replace("</strong>", "**")
    text = text.replace("<ul>", "").replace("</ul>", "")
    text = text.replace("<li>", "- ").replace("</li>", "")
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def _first_sentence(doc: str) -> str:
    if not doc:
        return ""
    # strip leading list markers / blank
    one = doc.strip().split("\n\n", 1)[0].strip()
    one = one.replace("\n", " ")
    for sep in (". ", "。", "? ", "! "):
        if sep in one[:400]:
            return one.split(sep, 1)[0] + sep.strip()
    return one[:200] + ("…" if len(one) > 200 else "")


def _anchor(*parts: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", "-".join(parts).lower()).strip("-")


def _inline_tags_in_plain_text(s: str) -> str:
    s = re.sub(r"\{@code\s+([^}]+)\}", r"`\1`", s)
    s = re.sub(r"\{@link\s+([^#}\s]+)(?:#[^}]+)?\}", r"`\1`", s)
    return s


def _parse_at_params_raw(raw: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for line in raw.splitlines():
        t = line.strip()
        if t.startswith("*"):
            t = t[1:].lstrip()
        if not t.startswith("@param "):
            continue
        rest = t[len("@param ") :].strip()
        space = rest.find(" ")
        if space == -1:
            continue
        name, desc = rest[:space], rest[space + 1 :].strip()
        desc = re.sub(r"\s+", " ", desc)
        out[name] = _inline_tags_in_plain_text(desc)
    return out


def _next_declaration_line(after: str) -> str:
    for ln in after.splitlines():
        t = ln.strip()
        if not t or t.startswith("import "):
            continue
        if t.startswith("@"):
            continue
        return t
    return ""


def extract_blocks_with_raw(java_source: str) -> list[tuple[str, str, str]]:
    """(raw_javadoc, cleaned_javadoc, declaration_line)."""
    out: list[tuple[str, str, str]] = []
    pos = 0
    while True:
        start = java_source.find("/**", pos)
        if start == -1:
            break
        end = java_source.find("*/", start + 3)
        if end == -1:
            break
        raw = java_source[start + 3 : end]
        after = java_source[end + 2 :]
        decl = _next_declaration_line(after)
        if decl:
            out.append((raw, _clean_doc_body(raw), decl))
        pos = end + 2
    return out


def _parse_type_header(decl: str) -> tuple[str, str] | None:
    """Return (kind_label, simple_name) e.g. ('Interface', 'ItemsRepository')."""
    m = re.search(r"\b(class|interface|enum|record)\s+(\w+)\b", decl)
    if not m:
        return None
    kind, name = m.group(1), m.group(2)
    return kind.capitalize(), name


def _parse_record_components(decl: str) -> list[tuple[str, str]] | None:
    m = re.search(r"\brecord\s+\w+\s*\(\s*([^)]*)\s*\)", decl)
    if not m:
        return None
    inner = m.group(1).strip()
    if not inner:
        return []
    parts: list[tuple[str, str]] = []
    for chunk in inner.split(","):
        chunk = chunk.strip()
        if not chunk:
            continue
        # last token is field name, rest is type (best-effort for corpus)
        bits = chunk.rsplit(None, 1)
        if len(bits) == 2:
            parts.append((bits[1], bits[0]))
        else:
            parts.append((chunk, ""))
    return parts


def _method_signature_from_decl(decl: str) -> str | None:
    """Short signature for tables, or None if not method-like."""
    decl_one = " ".join(decl.split())
    if re.search(r"\b(class|interface|enum|record)\s+\w+", decl_one):
        return None
    if "(" not in decl_one:
        return None
    decl_one = re.sub(r"^@\w+(?:\([^)]*\))?\s+", "", decl_one).strip()
    # Instance or static method with explicit return type
    m = re.search(
        r"(?:public|protected|private)\s+(?:static\s+)?(?:final\s+)?([\w.<>,\[\]\s]+?)\s+(\w+)\s*\(([^)]*)\)",
        decl_one,
    )
    if m:
        return f"{m.group(2)}({m.group(3)})"
    # Interface / implicit-public method: `HealthSnapshot probe();`
    m = re.search(r"^([\w.<>,\[\]]+?)\s+(\w+)\s*\(([^)]*)\)\s*;?\s*$", decl_one)
    if m:
        return f"{m.group(2)}({m.group(3)})"
    # Constructor: `public Foo() {`
    m = re.search(r"public\s+(\w+)\s*\(([^)]*)\)\s*\{?\s*$", decl_one)
    if m:
        return f"{m.group(1)}({m.group(2)})"
    return None


def _return_type_from_decl(decl: str) -> str:
    decl_one = " ".join(decl.split())
    decl_one = re.sub(r"^@\w+(?:\([^)]*\))?\s+", "", decl_one).strip()
    m = re.search(
        r"(?:public|protected|private)\s+(?:static\s+)?(?:final\s+)?([\w.<>,\[\]\s]+?)\s+(\w+)\s*\(",
        decl_one,
    )
    if m:
        return m.group(1).strip()
    m = re.search(r"^([\w.<>,\[\]]+?)\s+(\w+)\s*\(", decl_one)
    if m:
        return m.group(1).strip()
    # Constructor
    m = re.search(r"public\s+(\w+)\s*\(", decl_one)
    if m:
        return "—"
    return "`void`"


@dataclass
class MethodEntry:
    decl: str
    signature: str
    doc: str
    raw: str


@dataclass
class TypePage:
    pkg: str
    rel: str
    kind: str
    name: str
    type_doc: str
    type_raw: str
    methods: list[MethodEntry] = field(default_factory=list)
    record_components: list[tuple[str, str, str]] = field(default_factory=list)  # name, type, desc


def _parse_java_file(path: Path, src_root: Path, text: str) -> TypePage | tuple[str, str] | None:
    """Return TypePage, or (package, doc) for package-info, or None."""
    rel = str(path.relative_to(src_root)).replace("\\", "/")
    pkg_m = re.search(r"^\s*package\s+([\w.]+)\s*;", text, re.MULTILINE)
    pkg = pkg_m.group(1) if pkg_m else ""

    if path.name == "package-info.java":
        blocks = extract_blocks_with_raw(text)
        if blocks:
            raw, doc, decl = blocks[0]
            if decl.startswith("package"):
                return (pkg, doc)
        return (pkg, "_No package documentation._")

    blocks = extract_blocks_with_raw(text)
    if not blocks:
        return None

    first_raw, first_doc, first_decl = blocks[0]
    th = _parse_type_header(first_decl)
    if not th:
        return None
    kind, name = th

    page = TypePage(
        pkg=pkg,
        rel=rel,
        kind=kind,
        name=name,
        type_doc=first_doc,
        type_raw=first_raw,
    )

    comps = _parse_record_components(first_decl)
    if comps is not None:
        params = _parse_at_params_raw(first_raw)
        for fname, ftype in comps:
            page.record_components.append((fname, ftype, params.get(fname, "")))

    for raw, doc, decl in blocks[1:]:
        sig = _method_signature_from_decl(decl)
        if sig is None:
            continue
        page.methods.append(MethodEntry(decl=decl, signature=sig, doc=doc, raw=raw))

    return page


def render_java_tree(src_root: Path, *, title: str) -> str:
    src_root = src_root.resolve()
    files = sorted(src_root.rglob("*.java"))

    package_docs: dict[str, str] = {}
    types_by_pkg: dict[str, list[TypePage]] = defaultdict(list)
    all_types: list[TypePage] = []

    for path in files:
        text = path.read_text(encoding="utf-8")
        parsed = _parse_java_file(path, src_root, text)
        if isinstance(parsed, tuple):
            package_docs[parsed[0]] = parsed[1]
            continue
        if parsed is None:
            continue
        types_by_pkg[parsed.pkg].append(parsed)
        all_types.append(parsed)

    lines: list[str] = []
    lines.append(f"# {title}")
    lines.append("")
    lines.append(
        "This page mimics a **Javadoc HTML** overview: package navigation, type summary tables, "
        "then per-type sections with **Description**, **Record component summary** (where applicable), "
        "**Method summary**, and **Method detail**."
    )
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## Frames-style navigation")
    lines.append("")
    lines.append("| Section | Anchor |")
    lines.append("| --- | --- |")
    lines.append("| All packages | [#all-packages](#all-packages) |")
    for pkg in sorted(types_by_pkg.keys()):
        aid = _anchor("package", pkg)
        lines.append(f"| Package `{pkg}` | [#{aid}](#{aid}) |")
    for t in sorted(all_types, key=lambda x: (x.pkg, x.name)):
        aid = _anchor(t.pkg, t.name)
        lines.append(f"| {t.kind} `{t.name}` | [#{aid}](#{aid}) |")
    lines.append("")

    lines.append("---")
    lines.append("")
    lines.append("## All packages {#all-packages}")
    lines.append("")
    lines.append("| Package | Types |")
    lines.append("| --- | --- |")
    for pkg in sorted(types_by_pkg.keys()):
        names = ", ".join(f"`{t.name}`" for t in sorted(types_by_pkg[pkg], key=lambda x: x.name))
        panchor = _anchor("package", pkg)
        lines.append(f"| [`{pkg}`](#{panchor}) | {names} |")
    lines.append("")

    # Per-package sections
    for pkg in sorted(types_by_pkg.keys()):
        paid = _anchor("package", pkg)
        lines.append("---")
        lines.append("")
        lines.append(f"## Package `{pkg}` {{#{paid}}}")
        lines.append("")
        desc = package_docs.get(pkg, "_No package-info.java description._")
        lines.append("### Package description")
        lines.append("")
        lines.append(desc)
        lines.append("")
        lines.append("### Type summary")
        lines.append("")
        lines.append("| Kind | Name | Description |")
        lines.append("| --- | --- | --- |")
        for t in sorted(types_by_pkg[pkg], key=lambda x: x.name):
            taid = _anchor(t.pkg, t.name)
            summary = _first_sentence(t.type_doc).replace("|", "\\|")
            lines.append(f"| {t.kind} | [{t.name}](#{taid}) | {summary} |")
        lines.append("")

    # Per-type pages
    for t in sorted(all_types, key=lambda x: (x.pkg, x.name)):
        taid = _anchor(t.pkg, t.name)
        lines.append("---")
        lines.append("")
        lines.append(f"## {t.kind} {t.name} {{#{taid}}}")
        lines.append("")
        lines.append(f"| | |")
        lines.append(f"| --- | --- |")
        lines.append(f"| **Package** | `{t.pkg}` |")
        lines.append(f"| **Source file** | `{t.rel}` |")
        lines.append(f"| **Kind** | {t.kind} |")
        lines.append("")

        lines.append("### Type description")
        lines.append("")
        lines.append(t.type_doc if t.type_doc else "_No type-level Javadoc._")
        lines.append("")

        if t.record_components:
            lines.append("### Record component summary")
            lines.append("")
            lines.append("| | Field | Type | Description |")
            lines.append("| --- | --- | --- | --- |")
            for i, (fname, ftype, fdesc) in enumerate(t.record_components, start=1):
                d = fdesc.replace("|", "\\|")
                lines.append(f"| {i} | `{fname}` | `{ftype}` | {d} |")
            lines.append("")

        if t.methods:
            lines.append("### Method summary")
            lines.append("")
            lines.append("| Modifier | Return type | Method | Description |")
            lines.append("| --- | --- | --- | --- |")
            for m in t.methods:
                rt = _return_type_from_decl(m.decl).replace("|", "\\|")
                sig = m.signature.replace("|", "\\|")
                summ = _first_sentence(m.doc).replace("|", "\\|")
                lines.append(f"| `public` | `{rt}` | `{sig}` | {summ} |")
            lines.append("")

            lines.append("### Method detail")
            lines.append("")
            for i, m in enumerate(t.methods):
                mid = _anchor(t.pkg, t.name, "method", m.signature, str(i))
                lines.append(f"#### `{m.signature}` {{#{mid}}}")
                lines.append("")
                lines.append(f"*Declaration:* `{m.decl.strip()[:200]}{'…' if len(m.decl.strip()) > 200 else ''}`")
                lines.append("")
                lines.append(m.doc if m.doc else "_No Javadoc._")
                lines.append("")

    return "\n".join(lines).rstrip() + "\n"
