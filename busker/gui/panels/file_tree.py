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
from functools import partial
import pathlib
import tkinter as tk
from tkinter import ttk
from tkinter import font as tkfont

from busker.gui.base import Assembly
from busker.scenario import Scenario


class FileTreePanel(Assembly):

    def select_tree_item(self, event=None, parent=None):
        self.logger.info(f"{parent=} {event=}")
        row = parent.identify_row(event.y)
        parent.selection_set(row)
        item = parent.item(row)
        uri = item.get("values", [None])[-1]
        self.logger.info(f"selected {row=} {uri=}")

        self.clerk.bulletin.uri = uri

    def action_tree_item(self, event=None, parent=None):
        self.logger.info(f"{parent=} {event=}")
        row = parent.identify_row(event.y)
        parent.selection_set(row)
        iid = parent.selection()
        text = parent.item(iid, "text")
        self.logger.info(f"activated {iid=} {text=}")

    def display_tree_item_context_menu(self, event=None, parent=None):
        row = parent.identify_row(event.y)
        parent.selection_set(row)
        self.logger.info(f"{row=}")
        # TODO: Pick the menu here.
        try:
            self.logger.info(event)
            self.menus[0].tk_popup(event.x_root, event.y_root)
        finally:
            self.menus[0].grab_release()

    def build_context_menus(self, parent: tk.Widget):
        menus = self.parts.menus = [
            tk.Menu(parent, tearoff=0, takefocus=1)
        ]

        menus[0].add_command(label="Cut")
        menus[0].add_command(label="Copy")
        menus[0].add_command(label="Paste")
        menus[0].add_command(label="Reload", underline=1, accelerator="Ctrl+R")
        menus[0].add_separator()
        menus[0].add_command(label ="Rename")
        parent.bind("<Button-1>", partial(self.select_tree_item, parent=parent))
        parent.bind("<Button-3>", partial(self.action_tree_item, parent=parent))
        parent.bind(
            "<ButtonRelease-3>",
            partial(self.display_tree_item_context_menu, parent=parent)
        )
        return self

    def update_view(self, tree: tk.Widget, path=None):
        for item in tree.get_children():
            tree.delete(item)

        path_len = 0
        scenarios = {p: i for p, i in self.clerk.records.items() if isinstance(i, Scenario)}
        for p, s in scenarios.items():
            path_len = max(path_len, len(repr(s)))
            try:
                s_iid = tree.insert(
                    "", "end", repr(s), text=repr(s),
                    values=[i or "" for i in s.stats(p).values()] + [p]
                )
            except tk.TclError as err:
                logger.warning(err)

            for n, e in enumerate(s.engines.values()):
                uri = e.journal.uri
                e_iid = tree.insert(
                    s_iid, "end", str(uri), text=uri.name,
                    values=[i or "" for i in s.stats(uri).values()] + [uri]
                )

        tree.column("#0", minwidth=8 * path_len)
        tree.column("#1", minwidth=160)

    def build(self, parent: tk.Widget, **kwargs):
        super().build(parent)

        style = ttk.Style()
        family = next(iter({"Courier New", "Liberation Mono", "Ubuntu Mono"}.intersection(set(tkfont.families()))))
        self.logger.info(f"Selected font family '{family}'")
        """
        fonts = [
            tkfont.Font(family=family, size=12, weight="bold"),
            tkfont.Font(family=family, size=12, weight="normal"),
        ]
        style.configure("Treeview.Heading", font=fonts[0].actual(), rowheight=24)
        style.configure("Treeview", font=fonts[1].actual(), rowheight=24)
        """
        frame = self.parts.frame = ttk.Frame(parent)
        frame.columnconfigure(0, weight=1)
        frame.columnconfigure(1, weight=0)
        frame.rowconfigure(0, weight=1)

        tree_wgt = self.parts.tree_wgt = ttk.Treeview(frame, show="tree headings", columns=("size", "modified"))
        # tree_wgt["columns"] = ("size", "saved")
        """
        tree_wgt.column("#0", minwidth=fonts[0].measure("0" * 36))
        tree_wgt.column("#1", minwidth=fonts[0].measure("0" * 20))
        tree_wgt.column("#2", minwidth=fonts[0].measure("0" * 6))
        """
        tree_wgt.grid(row=0, column=0, sticky="NESW")
        scroll_bar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=tree_wgt.yview)
        scroll_bar.grid(row=0, column=1, sticky="NS")
        tree_wgt.configure(yscrollcommand=scroll_bar.set, selectmode="browse")
        tree_wgt.bind("<<TreeviewSelect>>", self.on_file_select)  # ?

        self.build_context_menus(tree_wgt)
        self.update_view(tree_wgt)

        self.clerk.root.bind("<<file_open>>", self.on_file_open, add="+")
        return self

    def on_file_open(self, event: tk.Event=None):
        self.rows = self.update_view(self.parts.tree_wgt)

    def on_file_select(self, event=None):
        self.logger.debug(f"selected {event}")
