"""Convert GNOME Icon Development Kit icons to plain symbolic SVG.

The Icon Development Kit (CC0) ships icons in the GTK path format with
``gpa:`` attributes, stroked paths and several states. GTK older than 4.20
cannot render strokes in symbolic icons, so this script turns every icon
into plain filled paths - the same format as the other icons in
``icons/symbolic`` - using Inkscape's "Stroke to Path".

Usage::

    git clone https://gitlab.gnome.org/Teams/Design/icon-development-kit.git
    python3 icons/gpa2symbolic.py icon-development-kit/icons icons/symbolic

Inkscape (1.x) must be installed.
"""

import re
import sys
from pathlib import Path
from shutil import which
from subprocess import run
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET

SVG = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVG)
GPA = "https://www.gtk.org/grappa"
COLOR = "#2e3436"
#: Icon Development Kit name -> name used by Formiko (without "-symbolic").
ICONS = {
    "cloud-exclamation": "network-error",
    "code": "format-text-code",
    "indent-less": "format-indent-less",
    "indent-more": "format-indent-more",
    "insert-link": "insert-link",
    "sidebar-left": "sidebar-show",
    "text-bold": "format-text-bold",
    "text-italic": "format-text-italic",
    "text-large": "format-text-larger",
    "text-strikethrough": "format-text-strikethrough",
    "pencil": "text-editor",
    "tab-oldschool": "tab-new",
    "view-dual": "view-dual",
    "view-list-bullet": "view-list-bullet",
    "view-list-ordered": "view-list-ordered",
}
_SHAPES = {"path", "rect", "circle", "ellipse", "line", "polyline", "polygon"}
_ATTRS = ("d", "x", "y", "width", "height", "cx", "cy", "r", "rx", "ry")
_ATTRS += ("x1", "y1", "x2", "y2", "points", "fill-rule", "clip-rule")
_ATTRS += ("stroke-width", "stroke-linecap", "stroke-linejoin", "transform")
_ATTRS += ("stroke-miterlimit", "stroke-opacity", "fill-opacity", "opacity")


def _tag(name):
    return f"{{{SVG}}}{name}"


def _in_default_state(element):
    """Return True if the element is drawn in the default (first) state."""
    if element.get("visibility") == "hidden":
        return False
    states = element.get(f"{{{GPA}}}states")
    return states is None or bool(
        {"all", "0", "outline"} & set(states.split()),
    )


def _clean(element):
    """Return a copy with plain black fill/stroke and no ``gpa:`` data."""
    clean = ET.Element(element.tag)
    for key in _ATTRS:
        if element.get(key) is not None:
            clean.set(key, element.get(key))
    for paint in ("fill", "stroke"):
        value = element.get(paint, "none" if paint == "stroke" else "#000")
        clean.set(paint, "none" if value.strip() == "none" else "#000000")
    return clean


def prepare(source, destination):
    """Write ``source`` with only the default-state shapes, plain paints."""
    root = ET.parse(source).getroot()  # noqa: S314
    out = ET.Element(
        _tag("svg"),
        {"width": "16", "height": "16", "viewBox": "0 0 16 16"},
    )
    for element in root.iter():
        if element.tag in map(_tag, _SHAPES) and _in_default_state(element):
            out.append(_clean(element))
    ET.ElementTree(out).write(destination, encoding="unicode")


def stroke_to_path(source, destination, inkscape):
    """Convert strokes of ``source`` to filled paths with Inkscape."""
    actions = "select-all:all;object-to-path;object-stroke-to-path"
    actions += f";export-filename:{destination};export-plain-svg;export-do"
    run(
        [inkscape, f"--actions={actions}", str(source)],
        check=True,
        capture_output=True,
    )


def _style(element):
    style = dict(
        item.split(":", 1)
        for item in element.get("style", "").split(";")
        if ":" in item
    )
    return {**element.attrib, **style}


def collect(source):
    """Return ``[(d, opacity, fill_rule)]`` of all paths in ``source``."""
    paths = []
    for element in ET.parse(source).getroot().iter(_tag("path")):  # noqa: S314
        style = _style(element)
        if style.get("fill", "#000000") == "none":
            continue
        if style.get("transform", "none") != "none":
            msg = "unexpected transform in converted icon"
            raise ValueError(msg)
        opacity = float(style.get("fill-opacity", 1)) * float(
            style.get("opacity", 1),
        )
        paths.append((element.get("d"), opacity, style.get("fill-rule")))
    return paths


def render(paths):
    """Return the symbolic SVG text for the collected paths."""
    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" '
        'viewBox="0 0 16 16">',
    ]
    for data, opacity, fill_rule in paths:
        attrs = f'fill="{COLOR}"'
        if opacity < 1:
            attrs += f' fill-opacity="{opacity:g}"'
        if fill_rule and fill_rule != "nonzero":
            attrs += f' fill-rule="{fill_rule}"'
        compact = re.sub(r"\s+", " ", data).strip()
        lines.append(f'  <path {attrs} d="{compact}"/>')
    lines.append("</svg>")
    return "\n".join(lines) + "\n"


def main(argv):
    """Convert the icons listed in ``ICONS``."""
    if len(argv) != 3:  # noqa: PLR2004
        sys.stderr.write(__doc__)
        return 2
    source, destination = Path(argv[1]), Path(argv[2])
    inkscape = which("inkscape")
    if inkscape is None:
        sys.stderr.write("Inkscape is required\n")
        return 1
    destination.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory() as tmp:
        for name, target in ICONS.items():
            plain = Path(tmp) / "plain.svg"
            filled = Path(tmp) / "filled.svg"
            prepare(source / f"{name}.svg", plain)
            stroke_to_path(plain, filled, inkscape)
            icon = destination / f"{target}-symbolic.svg"
            icon.write_text(render(collect(filled)), encoding="utf-8")
            sys.stdout.write(f"{name} -> {icon}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
