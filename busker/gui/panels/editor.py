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

import logging
import queue
import tkinter as tk
from tkinter import ttk
from tkinter import font as tkfont
from types import SimpleNamespace as SN

from busker.gui.base import Assembly
from busker.gui.base import LogBridge


class EditorPanel(Assembly):

    def build(self, parent: tk.Widget) -> Assembly:
        frame = self.parts.frame = ttk.Frame(parent)
        frame.columnconfigure(0, weight=1)
        frame.columnconfigure(1, weight=0)
        frame.rowconfigure(0, weight=1)

        text_wgt = self.parts.text_wgt = tk.Text(frame)
        text_wgt.grid(row=0, column=0, sticky="NESW")
        scroll_bar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=text_wgt.yview)
        scroll_bar.grid(row=0, column=1, sticky="NS")
        text_wgt.configure(yscrollcommand=scroll_bar.set)

        self.clerk.bulletin.register("item", self.on_item_set)
        return self

    def on_item_set(self, event: tk.Event = None):
        item = self.clerk.bulletin.item
        block_type, block = self.clerk.records[item]
        if isinstance(block_type, int):
            # JSON seal
            pass
        elif block_type.endswith("json"):
            pass
        elif block_type.endswith("python"):
            pass
        elif block_type.endswith("speechmark"):
            pass

        self.text_wgt.delete("1.0", tk.END)
        self.text_wgt.insert(tk.END, f"{block}\n")
