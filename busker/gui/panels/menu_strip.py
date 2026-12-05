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

from functools import partial
import pathlib
import tkinter as tk
from tkinter import ttk
from tkinter import font as tkfont

try:
    from tkinter.fontchooser import FontChooser
except ModuleNotFoundError:
    # < 3.16
    FontChooser = None

from busker.gui.base import Themed
from busker.gui.menu import Scenario


class MenuStripPanel(Themed):

    def on_select(self, event : tk.Event = None):
        self.logger.info(f"selected {event}")

    def set_global_font(self, font: tkfont.Font = None):
        self.logger.info(font)

    def build(self, parent: ttk.Widget) -> Assembly:
        menu = self.parts.menu = tk.Menu(parent, tearoff=0, takefocus=1)
        menu.add_command(label="File", underline=0)

        view_menu = tk.Menu(parent)
        menu.add_cascade(menu=view_menu, label="View", underline=0)

        theme_menu = tk.Menu(master=view_menu, tearoff=False)
        view_menu.add_cascade(menu=theme_menu, label="Theme", underline=0)

        theme_mode_var = tk.BooleanVar(master=theme_menu)
        theme_name_var = tk.StringVar(master=theme_menu)

        style = ttk.Style()
        if self.theme.style_capture_en:
            theme_menu.add_command(label="Export", underline=1, command=self.on_export_theme)

        theme_menu.add_checkbutton(label="Dark mode", var=theme_mode_var)

        if FontChooser is not None:  # FIXME: Do in Theme
            font_chooser = FontChooser(title="Global Font", command=self.set_global_font)
            theme_menu.add_command(label="Fonts...", underline=0, command=font_chooser.show)

        # for theme_name in self.clerk.theme_names:
        for theme_name in style.theme_names():
            func = partial(style.theme_use, theme_name)
            theme_menu.add_radiobutton(label=f"Tk {theme_name.title()}", var=theme_name_var, command=func)

        menu.add_command(label="Help", underline=0)
        # menu.add_command(label="Reload", underline=0, accelerator="Ctrl+R", command=on_select)
        # parent.bind("<Button-3>", do_popup)
        # parent.bind('<ButtonRelease-3>', do_popup)
        return self
 
    def on_export_theme(self, event: tk.Event = None, **kwargs):
        style = ttk.Style(self.theme.root)
        theme_name = style.theme_use()
        self.theme.export_themes(theme_name)
