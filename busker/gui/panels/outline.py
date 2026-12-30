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

from collections.abc import Mapping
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
from busker.model.types import ElementType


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
            # chunks = list(journal.adaptor.dump())
            text = journal.adaptor.load(uri)
            chunks = list(journal.adaptor.scan(text))

        """
        header = json.loads(chunks[0])
        seal = header["seal"]
        """

        for item in self.tree_wgt.get_children():
            tree.delete(item)

        pad = int(math.log10(len(chunks))) + 1
        path_len = 0
        for n, chunk in enumerate(chunks):
            r = self.clerk.records[n] = Record(
                seal=chunk["seal"], index=n, type=chunk["type"], path=chunk["path"],
                text=chunk["text"], parser=chunk.get("parser"), payload=chunk.get("payload")
            )
            self.logger.info(f"{r=}")

            # Make a pair of handler metadata and code
            if isinstance(r.payload, Mapping) and r.payload.get("type") == ElementType.HANDLER.value:
                r.pair = n + 1
            elif "code" in r.type and self.clerk.records[n - 1].pair == n:
                r.pair = n - 1

            path = ".".join(r.path)
            path_len = max(path_len, len(path))
            if r.pair is not None and r.pair < n:
                prior = self.clerk.records[n - 1]
                c_iid = self.tree_wgt.insert(
                    str(r.pair), "end", str(n), text=prior.payload.get("text", ""),
                    values=[path, r.type]
                )
            else:
                c_iid = self.tree_wgt.insert(
                    "", "end", str(n), text=f"{{0:0{pad}d}}".format(n), values=[path, r.type]
                )

        self.tree_wgt.column("#0", minwidth=10 * pad)
        self.tree_wgt.column("#1", minwidth=8 * path_len)
        self.tree_wgt.column("#2", minwidth=72)
