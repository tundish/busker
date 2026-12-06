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


import importlib.resources
import tomllib
import unittest
from unittest import mock

from busker.gui.theme import Theme


class ThemeTests(unittest.TestCase):

    def setUp(self):
        self.themes = dict()
        for theme_name in ("solarized",):
            with importlib.resources.path("busker.data", f"themes/{theme_name}.toml") as path:
                text = path.read_text()
            self.themes[theme_name] = tomllib.loads(text)

    def test_theme_no_tk(self):
        theme = Theme()
        self.assertTrue(theme)

    def test_theme_format_styles(self):
        data = {}
        theme = Theme()
        rv = theme.format_styles(data)
        self.assertIsInstance(rv, dict)
        self.assertIn("metadata", rv)
