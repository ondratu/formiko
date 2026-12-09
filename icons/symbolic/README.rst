Symbolic icons
==============

Symbolic toolbar icons used by Formiko. They are installed to
``share/formiko/icons/hicolor/scalable/actions`` and added to the icon search
path at startup (see ``formiko/icons.py``), so they are used only where the
user's icon theme does not provide an icon of the same name.

All icons are plain 16x16 SVG files with filled paths, which every GTK 4
version can recolor. Each icon is either from the GNOME Icon Development
Kit (public domain, CC0) or made for Formiko (BSD licence, see ``COPYING``).

Icons from the GNOME Icon Development Kit
-----------------------------------------

Source: https://gitlab.gnome.org/Teams/Design/icon-development-kit

Licence: `CC0 1.0 Universal
<https://creativecommons.org/publicdomain/zero/1.0/>`_ (public domain
dedication, see ``COPYING.md`` in the repository). Original author of the
icons: Jakub Steiner.

The originals use the new GTK path format with strokes, which only GTK 4.20
and newer can render. They were converted to plain filled paths by
``icons/gpa2symbolic.py``; only the default state of each icon is kept.

.. list-table::
   :header-rows: 1

   * - Formiko icon
     - Icon Development Kit icon
   * - ``format-indent-less-symbolic``
     - ``indent-less``
   * - ``format-indent-more-symbolic``
     - ``indent-more``
   * - ``format-text-bold-symbolic``
     - ``text-bold``
   * - ``format-text-code-symbolic``
     - ``code``
   * - ``format-text-italic-symbolic``
     - ``text-italic``
   * - ``format-text-larger-symbolic``
     - ``text-large``
   * - ``format-text-strikethrough-symbolic``
     - ``text-strikethrough``
   * - ``insert-link-symbolic``
     - ``insert-link``
   * - ``network-error-symbolic``
     - ``cloud-exclamation``
   * - ``sidebar-show-symbolic``
     - ``sidebar-left``
   * - ``tab-new-symbolic``
     - ``tab-oldschool``
   * - ``text-editor-symbolic``
     - ``pencil``
   * - ``view-dual-symbolic``
     - ``view-dual``
   * - ``view-list-bullet-symbolic``
     - ``view-list-bullet``
   * - ``view-list-ordered-symbolic``
     - ``view-list-ordered``

Icon made for Formiko
---------------------

``format-text-blockquote-symbolic`` was drawn by hand for Formiko (the Icon
Development Kit has no such icon) and is licensed under the BSD licence of
the project. It is the only icon here that ``icons/gpa2symbolic.py`` does not
generate.

Adding an icon
--------------

Every icon name used in the code (``grep -rhoE '"[a-z0-9-]+-symbolic"'
formiko/*.py | sort -u``) must exist here, otherwise it is missing with icon
themes that lack it; ``tests/test_icons.py`` checks this. Take new icons only
from sources with a licence compatible with BSD (CC0, MIT, BSD, Apache 2.0)
and list their origin and licence in this file.
