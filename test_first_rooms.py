"""First-room presentation and a large optional zone collection."""
import io
import os
import re
import unittest
from contextlib import redirect_stdout
from types import SimpleNamespace
from unittest.mock import patch

from commands.movement import MovementMixin
from engine import display, parser


class FirstRooms(unittest.TestCase):
    def test_colour_and_gutter(self):
        with patch("shutil.get_terminal_size", return_value=os.terminal_size((44, 20))):
            with redirect_stdout(io.StringIO()) as out:
                display.room_desc("Red wire curls by a tall pile of cloth. The wind sings.")
                display.prose("Aspects: " + display.aspect_text("The rain finds a way in."))
        lines = re.sub(r"\x1b\[[0-9;]*m", "", out.getvalue()).splitlines()
        self.assertEqual(len(lines), 3)
        self.assertTrue(all(line.startswith("  ") and len(line) <= 42 for line in lines))

    def test_large_collection(self):
        view = MovementMixin()
        pad = SimpleNamespace(id="skerry_landing", zone="skerry", exits={})
        view.current_room = lambda: pad
        view.seed = SimpleNamespace(motes=5)
        view.rooms = {str(n): SimpleNamespace(zone=str(n)) for n in range(93)}
        view.state = {"current_phase": "explorer", "zones": {
            k: dict(entry_room=k, name="Path " + k, landing_clue="A bird calls.", aspect="Song")
            for k in view.rooms}}
        for page, count in [("1", 5), ("19", 3), ("20", 0), ("all", 93)]:
            with redirect_stdout(io.StringIO()) as out:
                view.cmd_zones(parser.parse("zones " + page)[1])
            self.assertEqual(out.getvalue().count("A bird calls."), count)
        self.assertEqual(view._match_zone_by_aspect(["path", "92"], pad)[1].zone, "92")
