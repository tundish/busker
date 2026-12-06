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

import datetime
import logging
from types import SimpleNamespace

import tkinter as tk
from tkinter import ttk
from tkinter import font as tkfont


class Assembly:

    def __init__(self, clerk: Clerk, **kwargs):
        self.logger = logging.getLogger(self.__class__.__name__)
        self.parts = SimpleNamespace()
        self.parent = None
        self.clerk = clerk

    def __getattr__(self, name):
        return getattr(self.parts, name)

    def build(self, parent: tk.Widget, **kwargs) -> Assembly:
        self.parent = parent
        return self


class Themed(Assembly):

    def __init__(self, clerk: Clerk, theme: Theme, **kwargs):
        self.theme = theme
        super().__init__(clerk, **kwargs)

    def get_layout(self):
        pass

    def get_style(self):
        pass

