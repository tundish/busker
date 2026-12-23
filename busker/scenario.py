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

from collections import UserDict
from collections import UserList
from collections import UserString
import itertools
import logging
import operator
import os.path
import pathlib
import pkgutil
import re
import tempfile
import time
import weakref


import busker
from busker.engine.engine import Engine
from busker.model.types import Adaptor
from busker.model.types import BackendType
from busker.model.types import Lens
from busker.model.types import Selector

"""
Demo of multiple threads accessing the same Journal, eg:
    + A thread running an asyncio web stack
    + A continuous mapper / design rule checker
    + A backend text console
    + A sync / backup thread

Need to manage the write lock, etc.

"""


class Scenario:
    "A manager of engines"
    # TODO: Generate a diff for each change to a Journal?

    # instances = weakref.WeakValueDictionary()
    journal_lenses = [
        "busker.model.descent:Descent",
        "busker.model.search:Search",
        "busker.model.syntax:Syntax",
        "busker.model.travel:Travel",
    ]

    @classmethod
    def discover(cls, playlist_path: pathlib.Path) -> list[Scenario]:
        patterns = [playlist_path.glob(f"*/*{i}") for t in BackendType for i in t.value]
        resources = sorted(path for pattern in patterns for path in pattern)
        return [
            cls(*children)
            for _, children in itertools.groupby(resources, key=operator.attrgetter("parent"))
        ]

    @staticmethod
    def uri_fields(name: str) -> tuple:
        parts = re.split(r"[_-]+", name)
        return tuple(int(i) if i.isdigit() else i for i in parts)

    @staticmethod
    def uri_next(name: str, avoid: list[str] = [], sep="-", fmt="{0:02d}") -> str:
        avoid_ints = {j for i in avoid + [name] for j in Scenario.uri_fields(i) if isinstance(j, int)}
        fields = list(Scenario.uri_fields(name))
        try:
            int_index = len(fields) - next(n for n, val in enumerate(reversed(fields)) if isinstance(val, int)) - 1
        except StopIteration:
            fields.append(fmt.format(0))
            return sep.join(fields)

        int_next = fields[int_index]
        while int_next in avoid_ints:
            int_next += 1

        fields[int_index] = int_next
        fields = [fmt.format(i) if isinstance(i, int) else i for i in fields]
        return sep.join(fields)

    @staticmethod
    def stats(path):
        return dict(
            mtime=time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(path.stat().st_mtime)),
            size=f"{path.stat().st_size/1E3:0.3f}K" if path.is_file() else "",
        )

    def __init__(self, *args: tuple[Path], **kwargs):
        self.logger = logging.getLogger(self.__class__.__name__)
        self._items = list(args)
        self._active = None
        self._instances = dict()

    def __repr__(self):
        return f"{self.path.name}@{self.path.parent.as_posix()}"

    def __enter__(self):
        items = self.open()
        for item in items:
            self.logger.debug(f"Opened {item}")
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        return bool(self.close())

    @property
    def path(self):
        rv = pathlib.Path(os.path.commonpath(self._items)).resolve()
        if rv.is_file():
            return rv.parent
        return rv

    def open(self, *args: tuple[Lens | Selector], **kwargs) -> Path | None:
        rv = []
        lenses = [pkgutil.resolve_name(i) for i in self.journal_lenses]
        for item in self._items:
            if item not in self._instances:
                self._instances[item] = Engine.build(*lenses, path=item, **kwargs)
                rv.append(item)
        return rv

    def close(self) -> None:
        for i in self.engines.values():
            i.stop()

    def clone(self, origin: Engine, debug=False):
        original_uri = origin.journal.uri
        avoid = [i.stem for i in self.engines]
        next_uri = original_uri.parent.joinpath(self.uri_next(
            original_uri.stem, avoid=avoid
        )).with_suffix(original_uri.suffix)

        text_len = origin.journal.save(next_uri)
        self.logger.info(f"Saved {text_len} chars to {next_uri}")

        lenses = [pkgutil.resolve_name(i) for i in self.journal_lenses]
        rv = Engine.build(*lenses, path=next_uri)
        self._items.append(next_uri)
        self._instances[next_uri] = rv
        return rv

    def delete(self, engine: Engine, debug=False):
        # FIXME: Use property?
        engine.stop()
        with engine.journal.write_lock:
            del self._instances[engine.journal.uri]
            self._items.remove(engine.journal.uri)
            engine.journal.uri.unlink()

    @property
    def engines(self) -> dict[Path, Engine]:
        return {k: self._instances[k] for k in self._items if k in self._instances}

    @property
    def active(self) -> pathlib.Path | str:
        return self._active

    @active.setter
    def active(self, item):
        try:
            engine = self._instances[self._active]
        except KeyError:
            pass
        else:
            with engine.journal.write_lock:
                engine.stop()

        self._active = item
        engine = self._instances[self._active]
        with engine.journal.write_lock:
            engine.run()

    @active.deleter
    def active(self) -> Engine:
        engine = self._instances.pop(self._active)
        with engine.journal.write_lock:
            engine.stop()
            self._items.remove(self._active)
            engine.journal.uri.unlink()
            self._active = None
