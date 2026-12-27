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

import argparse
import datetime
from functools import partial
import logging
import pathlib
import pkgutil
import tkinter as tk
from tkinter import ttk
from tkinter import font as tkfont

from types import SimpleNamespace as SN
import sys


import busker
from busker.gui.clerk import Clerk
from busker.gui.theme import Theme

from busker.gui.base import Assembly
from busker.gui.panels.editor import EditorPanel
from busker.gui.panels.file_tree import FileTreePanel
from busker.gui.panels.log import LogPanel
from busker.gui.panels.menu_strip import MenuStripPanel
from busker.gui.panels.outline import OutlinePanel
from busker.gui.panels.status import StatusPanel

from busker.main import Console
from busker.model.types import BackendType


"""
Demo of multiple threads accessing the same Journal, eg:
    + A thread running an asyncio web stack
    + A continuous mapper / design rule checker
    + A backend text console
    + A sync / backup thread

Need to manage the write lock, etc.

"""

def build_gui(args: argparse.Namespace):
    logger = logging.getLogger("gui")
    kwargs = vars(args)
    rv = SN(clerk=Clerk(root:=tk.Tk(), **kwargs), theme=Theme(root, **kwargs))
    try:
        rv.clerk.load_scenarios(args.playlist)
    except UserWarning as warning:
        for line in str(warning).splitlines():
            if line:
                logger.warning(line.strip())

    root.title(f"Busker {busker.__version__}")
    root.columnconfigure(0, weight=1)
    root.rowconfigure(0, weight=1)

    base = ttk.Frame(root)
    base.columnconfigure(0, weight=1)
    base.rowconfigure(0, weight=1)
    base.rowconfigure(1, weight=0)

    base_split = ttk.PanedWindow(base, orient=tk.HORIZONTAL)
    base_split.grid(row=0, column=0, sticky="NESW")

    left_split = ttk.PanedWindow(base_split, orient=tk.VERTICAL)
    base_split.add(left_split, weight=0)

    right_split = ttk.PanedWindow(base_split, orient=tk.HORIZONTAL)
    base_split.add(right_split, weight=1)

    outline_pnl = OutlinePanel(rv.clerk).build(right_split)
    right_split.add(outline_pnl.frame, weight=0)

    rv.file_tree_pnl = FileTreePanel(rv.clerk).build(left_split)
    left_split.add(rv.file_tree_pnl.frame, weight=0)

    book = ttk.Notebook(left_split)
    book.enable_traversal()
    left_split.add(book)

    rv.log_pnl = LogPanel(rv.clerk).build(left_split)
    book.add(rv.log_pnl.frame, text="Log")

    rv.edit_pnl = EditorPanel(rv.clerk).build(right_split)
    right_split.add(rv.edit_pnl.frame)

    rv.status_pnl = StatusPanel(rv.clerk).build(base)
    rv.status_pnl.frame.grid(row=1, column=0, sticky="NESW")

    rv.menu_strip = MenuStripPanel(rv.clerk, rv.theme).build(base)
    root.configure(menu=rv.menu_strip.menu)
    base.grid(row=0, column=0, sticky="NESW")
    root.grid()

    rv.clerk.resolve_lenses(*Console.journal_lenses)
    root.after(500, rv.log_pnl.monitor)
    return rv


def start():
    pass


def main(args):
    args.playlist.mkdir(parents=True, exist_ok=True)
    gui = build_gui(args)
    gui.theme.root.mainloop()
    return 0


def parser():
    rv = argparse.ArgumentParser(usage=__doc__, fromfile_prefix_chars="=")
    rv.convert_arg_line_to_args = lambda x: x.split()
    rv.add_argument(
        "--debug", action="store_true", default=False,
        help=f"Display debug logs"
    )
    rv.add_argument(
        "--capture-styles", dest="style_capture_en", action="store_true", default=False,
        help=f"Capture GUI styles"
    )
    rv.add_argument(
        "--playlist", type=pathlib.Path,
        default=(default := pathlib.Path.home().joinpath("busker_playlist").resolve()),
        help=f"Specify a playlist location [{default}]"
    )
    return rv


def run():
    p = parser()
    args = p.parse_args()
    level = logging.DEBUG if args.debug else logging.INFO
    logging.basicConfig(
        format="{asctime}| {levelname:>8}| {name:<18} | {message}",
        datefmt="",
        style="{",
        stream=sys.stderr,
        level=level,
    )
    logger = logging.getLogger("main")
    if args.playlist:
        if args.playlist.is_file():
            p.print_help()
            logger.error(f"'{args.playlist}' is a file. A playlist is a directory.")
            sys.exit(2)
    rv = main(args)
    sys.exit(rv)


if __name__ == "__main__":
    run()
