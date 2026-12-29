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
from busker.gui.base import Record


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
            chunks = list(journal.adaptor.dump())

        header = json.loads(chunks[0])
        seal = header["seal"]

        for item in self.tree_wgt.get_children():
            tree.delete(item)

        pad = int(math.log10(len(chunks))) + 1
        path_len = 0
        for n, chunk in enumerate(chunks):
            try:
                h = json.loads(chunk)
            except (json.JSONDecodeError, TypeError):
                h = dict()

            if h.get("seal") == seal:
                r = Record(seal=seal, chunk=n, type=h["type"], text=chunk, path=h["path"])
                path = ".".join(r.path)
                path_len = max(path_len, len(path))
                h_iid = self.tree_wgt.insert(
                    "", "end", str(n), text=f"{{0:0{pad}d}}".format(n),
                    values=[path, r.type]
                )
                self.clerk.records[n] = r
            else:
                r = Record(chunk=n, type=h.get("type", r.type), text=chunk, path=r.path)
                self.clerk.records[n] = r
                if r.type.startswith("text"):
                    e_iid = self.tree_wgt.insert(
                        h_iid, "end", str(n), text=str(n), values=[chunk.strip(), ""]
                    )
                else:
                    e_iid = self.tree_wgt.insert(
                        h_iid, "end", str(n), text=str(chunk), values=[]
                    )

        self.tree_wgt.column("#0", minwidth=10 * pad)
        self.tree_wgt.column("#1", minwidth=8 * path_len)
        self.tree_wgt.column("#2", minwidth=72)
