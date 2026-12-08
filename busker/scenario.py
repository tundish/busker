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
import pathlib
import tempfile
import time
import weakref


import busker
from busker.model.journal import Journal
from busker.model.multipart import Multipart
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
    "A manager of journals"

    instances = weakref.WeakValueDictionary()

    @classmethod
    def discover(cls, playlist_path: pathlib.Path):
        patterns = [playlist_path.glob(f"*/*{i}") for t in BackendType for i in t.value]
        resources = sorted(path for pattern in patterns for path in pattern)
        return [
            cls(parent, *children)
            for parent, children in itertools.groupby(resources, key=operator.attrgetter("parent"))
        ]

    @staticmethod
    def stats(path):
        return dict(
            mtime=time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(path.stat().st_mtime)),
            size=f"{path.stat().st_size/1E3:0.3f}K" if path.is_file() else "",
        )

    def __init__(self, path: pathlib.Path, *args: tuple[Path], **kwargs):
        self.path = path
        self._items = list(args)

    def __repr__(self):
        return f"{self.path.name}@{self.path.parent.as_posix()}"

    def __enter__(self):
        self.open()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        return bool(self.close())

    def open(self, *args: tuple[Lens | Selector]) -> Path | None:
        rv = []
        for item in self._items:
            adaptor = Multipart(factory={dict: UserDict, list: UserList, str: UserString})
            if item not in self.instances:
                self.instances[item] = Journal(adaptor, *args, uri=item)
                rv.append(item)
        return rv

    def close(self) -> None:
        pass

    def clone(self, name, debug=False):
        with tempfile.TemporaryDirectory(prefix="busker_", delete=not debug) as temp_dir:
            temp_path = pathlib.Path(temp_dir)
            # TODO: get journal write locks.

    @property
    def journals(self):
        # TODO: Discover
        return self.args
