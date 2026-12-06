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

import pathlib
import shutil
import tempfile
import textwrap
import time
import unittest

import busker
from busker.scenario import Scenario


class ScenarioTests(unittest.TestCase):

    template = textwrap.dedent("""
    {{"seal": {seal}, "busker": "{version}", "type": "text/plain"}}

    Origin: {path}

    """).lstrip()

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp(prefix="test_"))
        for sub in "abc":
            parent = self.root.joinpath(sub)
            parent.mkdir()
            for n in range(3):
                seal = time.strftime("%Y%m%d%H%M%S")
                path = parent.joinpath(f"test-{n:02d}.rht")
                text = self.template.format(seal=seal, version=busker.__version__, path=path)
                path.write_text(text)

    def tearDown(self):
        paths = list(self.root.glob("*/*.rht"))
        shutil.rmtree(self.root)
        self.assertFalse(self.root.exists())

    def test_copy_journal(self):
        self.fail(self.root)

    def test_delete_journal(self):
        self.fail(self.root)
