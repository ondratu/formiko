"""Tests of the bundled symbolic icons."""

import re
from pathlib import Path
from shutil import copytree

import gi
import pytest

gi.require_version("Gtk", "4.0")

from gi.repository import Gtk  # noqa: E402

from formiko.icons import find_icons_dir, register_icons  # noqa: E402

ROOT = Path(__file__).parent.parent
SYMBOLIC = ROOT / "icons" / "symbolic"
_NAME = re.compile(r'"([a-z0-9-]+-symbolic)"')


def used_icons():
    """Return names of all symbolic icons referenced by the code."""
    names = set()
    for source in (ROOT / "formiko").glob("*.py"):
        names.update(_NAME.findall(source.read_text(encoding="utf-8")))
    return sorted(names)


@pytest.fixture
def share(tmp_path):
    """Return a ``share`` directory laid out like an installation."""
    actions = tmp_path / "share" / "formiko" / "icons" / "hicolor"
    actions = actions / "scalable" / "actions"
    copytree(SYMBOLIC, actions, ignore=lambda *_: ["README.rst"])
    return tmp_path / "share"


def test_used_icons_are_found_by_the_regexp():
    """The scan of the code finds the icons (guards the test itself)."""
    assert "format-text-bold-symbolic" in used_icons()


@pytest.mark.parametrize("icon", sorted(SYMBOLIC.glob("*.svg")), ids=str)
def test_icons_are_plain_filled_paths(icon):
    """Icons use fills only, so any GTK 4 version can recolor them."""
    text = icon.read_text(encoding="utf-8")
    assert "gpa:" not in text
    assert 'stroke="' not in text
    assert 'width="16" height="16"' in text


def test_find_icons_dir_finds_installation(share):
    """The icon directory is found in the given data directories."""
    found = find_icons_dir([str(share / "missing"), str(share)])
    assert found == str(share / "formiko" / "icons")


def test_find_icons_dir_not_installed(tmp_path):
    """Nothing is found when the icons are not installed."""
    assert find_icons_dir([str(tmp_path)]) is None


pytestmark_gtk = pytest.mark.gtk_integration


def _theme(search_path, name):
    theme = Gtk.IconTheme.new()
    theme.set_search_path([str(path) for path in search_path])
    theme.set_theme_name(name)
    return theme


@pytestmark_gtk
@pytest.mark.parametrize("theme_name", ["hicolor", "Adwaita", "NoSuchTheme"])
def test_no_icon_missing_in_any_theme(share, theme_name):
    """With the bundled icons no used icon is missing, whatever the theme."""
    theme = _theme([share / "formiko" / "icons"], theme_name)
    missing = [n for n in used_icons() if not theme.has_icon(n)]
    assert missing == []


@pytestmark_gtk
def test_theme_icon_wins_over_bundled_one(share, tmp_path):
    """An icon of the user's theme is used before the bundled one."""
    fake = tmp_path / "icons" / "Fake"
    (fake / "scalable" / "actions").mkdir(parents=True)
    (fake / "index.theme").write_text(
        "[Icon Theme]\nName=Fake\nComment=Fake\nDirectories=scalable/actions\n"
        "\n[scalable/actions]\nSize=16\nMinSize=1\nMaxSize=512\n"
        "Type=Scalable\nContext=Actions\n",
        encoding="utf-8",
    )
    own = fake / "scalable" / "actions" / "format-text-bold-symbolic.svg"
    own.write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16"/>',
        encoding="utf-8",
    )
    theme = _theme([tmp_path / "icons", share / "formiko" / "icons"], "Fake")
    found = theme.lookup_icon(
        "format-text-bold-symbolic",
        None,
        16,
        1,
        Gtk.TextDirection.LTR,
        0,
    )
    assert found.get_file().get_path() == str(own)
    other = theme.lookup_icon(
        "format-text-italic-symbolic",
        None,
        16,
        1,
        Gtk.TextDirection.LTR,
        0,
    )
    assert other.get_file().get_path().startswith(str(share))


@pytestmark_gtk
def test_register_icons_adds_search_path(share):
    """register_icons adds the directory to the display's icon theme."""
    from gi.repository import Gdk

    display = Gdk.Display.get_default()
    path = register_icons(display, [str(share)])
    theme = Gtk.IconTheme.get_for_display(display)
    assert path in theme.get_search_path()
    assert theme.has_icon("tab-new-symbolic")
    assert register_icons(display, [str(share)]) == path
    assert theme.get_search_path().count(path) == 1
