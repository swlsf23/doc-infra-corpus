# Java API output

This folder holds **JDK Javadoc HTML** (not Markdown).

Browse the generated site from the repo root:

**[`apidocs/index.html`](apidocs/index.html)**

The `apidocs/` tree is checked in so you can open it locally or serve it without running `javadoc` first. To refresh after changing Java sources (JDK on `PATH` or `JAVA_HOME`):

```bash
python3 scripts/export_javadoc.py
```
