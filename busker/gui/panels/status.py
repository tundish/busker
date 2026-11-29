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

import tkinter as tk
from tkinter import ttk

from busker.gui.base import Assembly


class StatusPanel(Assembly):

    def build(self, parent: tk.Widget) -> Assembly:
        frame = self.parts.frame = ttk.Frame(parent)
        frame.rowconfigure(0, weight=1)
        frame.columnconfigure(0, weight=1)
        frame.columnconfigure(1, weight=0)
        frame.columnconfigure(2, weight=0)
        ttk.Sizegrip(frame).grid(row=0, column=2, sticky="SE")

        clock_display = self.parts.clock_display = ttk.Label(frame)
        clock_display.grid(row=0, column=1, padx=6, pady=3, sticky="SE")
        return self
