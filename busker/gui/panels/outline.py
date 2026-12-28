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
import json
import logging
import math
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
        tree_wgt.grid(row=0, column=0, sticky="NESW")
        scroll_bar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=tree_wgt.yview)
        scroll_bar.grid(row=0, column=1, sticky="NS")
        tree_wgt.configure(yscrollcommand=scroll_bar.set, selectmode="browse")
        tree_wgt.bind("<<TreeviewSelect>>", self.on_select)

        self.clerk.bulletin.register("uri", self.on_uri_set)
        return self

    def on_select(self, event: tk.Event = None):
        parent = event.widget
        row = parent.selection()[0]
        self.logger.info(f"selected {row=}")
        self.clerk.bulletin.item = int(row)

    def on_uri_set(self, event: tk.Event = None):
        uri = pathlib.Path(self.clerk.bulletin.uri)
        engine = self.clerk.records[uri]

        try:
            journal = engine.journal
        except AttributeError as err:
            self.logger.info(f"{err=}")
            return

        with journal.write_lock:
            blocks = list(journal.adaptor.dump())

        header = json.loads(blocks[0])
        seal = header["seal"]

        for item in self.tree_wgt.get_children():
            tree.delete(item)

        pad = int(math.log10(len(blocks))) + 1
        path_len = 0
        for n, block in enumerate(blocks):
            try:
                h = json.loads(block)
            except (json.JSONDecodeError, TypeError):
                h = dict()

            if h.get("seal") == seal:
                block_type = h["type"]
                path = ".".join(h["path"])
                path_len = max(path_len, len(path))
                h_iid = self.tree_wgt.insert(
                    "", "end", str(n), text=f"{{0:0{pad}d}}".format(n),
                    values=[path, block_type]
                )
                self.clerk.records[n] = (seal, block)
            else:
                self.clerk.records[n] = (block_type, block)
                if block_type.startswith("text"):
                    e_iid = self.tree_wgt.insert(
                        h_iid, "end", str(n), text=str(n), values=[block.strip(), ""]
                    )
                else:
                    e_iid = self.tree_wgt.insert(
                        h_iid, "end", str(n), text=str(block), values=[]
                    )

        self.tree_wgt.column("#0", minwidth=10 * pad)
        self.tree_wgt.column("#1", minwidth=8 * path_len)
        self.tree_wgt.column("#2", minwidth=72)
