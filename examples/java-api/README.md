# Java API (dummy library surface)

About **twenty plain `.java` files** under [`src/io/docinfra/corpus/items/`](src/io/docinfra/corpus/items/) with **verbose Javadoc** on packages, types, and public members.

This is **not** an HTTP/REST server and **not** a Maven project: there is no `pom.xml`, nothing to compile for the corpus to be useful. The point is **source text** that looks like a small Java “items” library (`ItemsFacade`, `ItemsRepository`, DTO records, exceptions, health types).

## Where API reference text lives

In the `/** … */` blocks above `public` types and methods. **Rendered API docs (HTML):** install a JDK, then run [`scripts/export_javadoc.py`](../scripts/export_javadoc.py) or [`scripts/export_javadoc.sh`](../scripts/export_javadoc.sh). That produces standard **Javadoc HTML** under [`docs/output/java-api/apidocs/`](../docs/output/java-api/) — start at `apidocs/index.html` in your browser. [`scripts/build_all.py`](../scripts/build_all.py) runs the same step when `javadoc` is on your `PATH` (or `JAVA_HOME` is set).
