#!/usr/bin/env python
#   encoding: utf-8

# Copyright (C) 2026 D E Haynes
# This file is part of busker.

# Busker is free software: you can redistribute it and/or modify it under the terms of the
# GNU General Public License as published by the Free Software Foundation, either version 3 of the License,
# or (at your option) any later version.
#
# Busker is distributed in the hope that it will be useful, but WITHOUT ANY WARRANTY; without even
# the implied warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.
# See the GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License along with busker.
# If not, see <https://www.gnu.org/licenses/>.

from collections import namedtuple
import logging
import platform

import tkinter as tk
from tkinter import ttk

try:
    import pygments
    import pygments.styles
except ModuleNotFoundError:
    pygments = None


class Theme:
    """
    Align GUI theme with Pygments style.
    Incorporate Dark mode.

    see bootstack/widgets/theme_toggle
    # TODO: apply fnmatch selection of elements
    # README: https://tkdocs.com/shipman/ttk-layouts.html
    # READMEL https://tkdocs.com/shipman/ttk-map.html

    background='black',
    foreground='white',
    highlightthickness='20',
    font=('Helvetica', 18, 'bold'))

    """

    Params = namedtuple("ThemeParams", ["mode"])

    def __init__(self, root: tk.Widget = None, style_capture_en: bool = False, **kwargs):
        self.root = root
        self.style_capture_en = style_capture_en
        if pygments:
            # print(f"{list(pygments.styles.get_all_styles())=}")
            pass

    def walk_layout(self, parent: tk.Widget):
        yield parent
        for child in parent.winfo_children():
            yield from self.walk_layout(child)

    def export_themes(self, *theme_names, **kwargs):
        platform_alias = platform.system_alias(platform.system(), platform.release(), platform.version())
        style = ttk.Style(self.root)
        for theme_name in theme_names:
            style.theme_use(theme_name)
            print(f"{platform_alias=}")
            print(f"{platform.uname()=}")

            print(f"{theme_name=}")

            element_names = style.element_names()
            for element_name in element_names:
                print(f"{element_name=}")
                element_options = style.element_options(element_name)
                for element_option in element_options:
                    val = style.lookup(element_name, element_option)
                    print(f"{element_option=} {val=}")

    def load_theme(self, theme_name):
        # TODO
        # self.root.theme_create(theme_name, theme_parent: str, theme_settings: dict)
        pass

    def use(self, theme_name: str, dark_mode: bool = False):
        # Emits <<ThemeChanged>>
        self.root.theme_use(theme_name)
        pass
