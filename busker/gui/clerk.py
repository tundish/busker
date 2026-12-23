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
from functools import partial
import logging
import pathlib
import pkgutil

import tkinter as tk
from tkinter import ttk
from tkinter import font as tkfont

from types import SimpleNamespace as SN
import typing
import queue

from busker.scenario import Scenario


class Bulletin:

    topic_template = "<<{0}_set>>"
    _data : dict()

    @property
    def uri(self):
        return self._data.get("uri")

    @uri.setter
    def uri(self, value):
        self.set("uri", value)

    def __init__(self, root: tk.Tk):
        self._root = root

    def register(self, topic: str, callback: Callable):
        self._root.bind(self.topic_template.format(topic), callback, add="+")

    def set(self, attr: str, value):
        # TODO: Check attr and type of value
        self._data[attr] = value
        self._root.event_generate(self.topic_template.format(attr))


class Clerk:
    """
    Provides validation and logical consistency.
    Only loosely bound to a GUI.

    """

    def __init__(self, root: tk.Widget = None, **kwargs):
        self.logger = logging.getLogger(self.__class__.__name__)
        self.root = root
        self.lenses = []
        self.scenarios = dict()
        self.bulletin = Bulletin(root)

    def resolve_lenses(self, *args):
        for spec in args:
            obj = pkgutil.resolve_name(spec)
            self.lenses.append(obj)
            self.logger.info(f"Loaded lens {obj}")

    def load_scenarios(self, path: pathlib.Path):
        scenarios = Scenario.discover(path)
        if not scenarios:
            text = "\n".join((
                f"Unable to load scenarios from {path}.",
                "No .rht files were found in any subfolder of the one you selected.\n",
                "A Busker workspace should have at least one subdirectory which contains a .rht file.",
            ))
            raise UserWarning(text)

        for scenario in scenarios:
            scenario.open()
            self.scenarios[scenario.path] = scenario

        return scenarios

    @staticmethod
    def monitor(gui):
        logger = logging.getLogger("monitor")

        while True:
            try:
                text = gui.log_pnl.log_queue.get(block=False)
                gui.log_pnl.text_wgt.insert(tk.END, f"{text}\n")
                gui.log_pnl.text_wgt.see(tk.END)
            except queue.Empty:
                break

        gui.status_pnl.clock_display.configure(text=datetime.datetime.now().strftime("%H:%M"))
        gui.root.after(150, Clerk.monitor, gui)
