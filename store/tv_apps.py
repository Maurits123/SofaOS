"""Import trusted TV web projects and identify APIs that need a source port."""
from pathlib import Path
import re
import shutil
import tempfile
from uuid import uuid4
from xml.etree import ElementTree


def inspect_project(root, port=False):
    manifest = root / "config.xml"
    name, start = root.name, "index.html"
    if manifest.is_file():
        try:
            widget = ElementTree.parse(manifest).getroot()
        except ElementTree.ParseError as error:
            raise ValueError("Invalid config.xml") from error
        name = widget.findtext("{*}name", "").strip() or name
        content = widget.find("{*}content")
        if content is not None:
            start = content.get("src", start)
    entry = (root / start).resolve()
    if not entry.is_relative_to(root.resolve()) or entry.suffix.lower() not in (".html", ".htm"):
        raise ValueError("Choose a local HTML entry inside the project.")
    if not entry.is_file():
        raise ValueError("Build the project first. Its HTML entry is missing.")
    dependencies = set()
    for file in root.rglob("*"):
        if file.suffix.lower() in (".js", ".mjs", ".html", ".htm"):
            source = file.read_text(encoding="utf-8", errors="replace")
            if port and "tizen.application.getCurrentApplication().exit()" in source:
                source = source.replace("tizen.application.getCurrentApplication().exit()", "window.close()")
                file.write_text(source, encoding="utf-8")
            dependencies.update(re.findall(r"\b(tizen|webapis|samsung)\s*\.", source))
    return name, entry, sorted(dependencies)


def import_project(source, library):
    source = source.resolve()
    if library.resolve().is_relative_to(source):
        raise ValueError("Select the app folder, not its parent.")
    if any(path.is_symlink() or path.is_junction() for path in source.rglob("*")):
        raise ValueError("Remove linked files from the app folder before importing.")
    library.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=library) as temporary:
        project = Path(temporary) / source.name
        shutil.copytree(source, project, ignore=shutil.ignore_patterns(".git", "node_modules"))
        name, entry, dependencies = inspect_project(project, port=True)
        if dependencies:
            raise ValueError("Port these APIs first: " + ", ".join(dependencies))
        destination = library / uuid4().hex / source.name
        destination.parent.mkdir()
        project.rename(destination)
        return name, destination / entry.relative_to(project)


def installed(library):
    apps = []
    for folder in sorted(library.glob("?" * 32 + "/*")):
        try:
            name, entry, dependencies = inspect_project(folder)
        except (OSError, ValueError):
            continue
        if not dependencies:
            apps.append((name, entry))
    return sorted(apps)
