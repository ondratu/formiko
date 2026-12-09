"""Symbolic icons bundled with Formiko.

Formiko uses named symbolic icons (``format-text-bold-symbolic``, ...). GTK
looks them up in the user's icon theme, its parents and ``hicolor`` only,
and themes such as Breeze lack many of the names. The application therefore
installs its own set to ``share/formiko/icons/hicolor/scalable/actions`` and
adds that directory to the icon search path, where it acts as the last
fallback: an icon from the user's theme still wins.
"""

import sys
from os.path import isdir, join

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Gdk", "4.0")

from gi.repository import Gdk, GLib, Gtk  # noqa: E402

#: Location of the icon set relative to a ``share`` directory.
ICONS_SUBDIR = join("formiko", "icons")
_ACTIONS_SUBDIR = join("hicolor", "scalable", "actions")


def share_dirs():
    """Return the ``share`` directories an installation can be found in."""
    return [
        GLib.get_user_data_dir(),
        *GLib.get_system_data_dirs(),
        join(sys.prefix, "share"),
    ]


def find_icons_dir(directories=None):
    """Return the directory with the bundled icons or None if not found."""
    for directory in share_dirs() if directories is None else directories:
        candidate = join(directory, ICONS_SUBDIR)
        if isdir(join(candidate, _ACTIONS_SUBDIR)):
            return candidate
    return None


def register_icons(display=None, directories=None):
    """Add the bundled icons to the icon search path of ``display``.

    Return the added directory, or None if the icons are not installed.
    """
    path = find_icons_dir(directories)
    if path is None:
        return None
    theme = Gtk.IconTheme.get_for_display(display or Gdk.Display.get_default())
    if path not in theme.get_search_path():
        theme.add_search_path(path)
    return path
