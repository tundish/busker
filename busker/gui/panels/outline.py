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
import logging
import pathlib
import queue
import tkinter as tk
from tkinter import ttk
from tkinter import font as tkfont

from busker.gui.base import Assembly


class OutlinePanel(Assembly):

    def build(self, parent: tk.Widget) -> Assembly:
        frame = self.parts.frame = ttk.Frame(parent)
        frame.columnconfigure(0, weight=1)
        frame.columnconfigure(1, weight=0)
        frame.rowconfigure(0, weight=1)

        tree_wgt = self.parts.tree_wgt = ttk.Treeview(frame, show="tree headings", columns=("pos", "end"))
        tree_wgt["columns"] = ("pos", "pos")
        tree_wgt.grid(row=0, column=0, sticky="NESW")
        scroll_bar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=tree_wgt.yview)
        scroll_bar.grid(row=0, column=1, sticky="NS")
        tree_wgt.configure(yscrollcommand=scroll_bar.set, selectmode="browse")
        tree_wgt.bind("<<TreeviewSelect>>", self.on_select)

        self.clerk.bulletin.register("uri", self.on_uri_set)
        return self

    def on_select(self, event=None):
        self.logger.log(f"selected {event}")

    def on_uri_set(self, event: tk.Event = None):
        uri = pathlib.Path(self.clerk.bulletin.uri)
        engine = self.clerk.records[uri]
        print(f"{engine.journal.adaptor.tree=}")
        with engine.journal.write_lock:
            text = uri.read_text()
        print(f"{text=}")
        self.logger.info(f"{uri=}")
