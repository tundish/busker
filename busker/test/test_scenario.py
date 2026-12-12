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

import logging
import pathlib
import shutil
import tempfile
import textwrap
import time
import unittest

import busker
from busker.scenario import Scenario
from busker.engine.engine import Engine


class ScenarioTests(unittest.TestCase):

    template = textwrap.dedent("""
    {{"seal": {seal}, "busker": "{version}", "type": "data/python"}}
    {{
    "type": "marking",
    "name": "test",
    }}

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

    def test_discover_playlist(self):
        scenarios = Scenario.discover(self.root)
        self.assertEqual(len(scenarios), 3)

    def test_open_close(self):
        scenarios = Scenario.discover(self.root)
        for n, s in enumerate(scenarios):
            with self.subTest(n=n, s=s):
                self.assertFalse(any(i in s.instances for i in s._items))
                self.assertTrue(s.open())
                self.assertTrue(all(i in s.instances for i in s._items))
                s.close()
                self.assertTrue(all(i in s.instances for i in s._items))
                self.assertTrue(all(isinstance(i, Engine) for i in s.instances.values()))

    def test_engine_attributes(self):
        scenarios = Scenario.discover(self.root)
        with self.assertLogs(scenarios[0].logger, level=logging.DEBUG) as log_context:
            with scenarios[0] as scenario:
                self.assertEqual(scenario.path, self.root.joinpath("a"))
                engine = next(iter(scenario.engines.values()))
                self.assertTrue(engine.enable)
                self.assertEqual(engine.turn, 0)
                self.assertTrue(any(str(engine.journal.uri) in i for i in log_context.output))
                engine.queues[0].put("?")
                time.sleep(0.2)
                self.assertEqual(engine.turn, 1)
                self.assertTrue(engine.queues[0].empty())

                rv = engine.journal.save(engine.journal.uri)
                self.assertEqual(rv, 223)

    def test_copy_journal(self):
        scenarios = Scenario.build(self.root)
        self.fail(scenarios)

    def test_delete_journal(self):
        scenarios = Scenario.discover(self.root)
        with self.assertLogs(scenarios[0].logger, level=logging.DEBUG) as log_context:
            with scenarios[0] as scenario:
                engine = next(iter(scenario.engines.values()))
                engine.journal.save(engine.journal.uri)
