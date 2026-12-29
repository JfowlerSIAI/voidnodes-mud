"""Beacon erosion, using isolated room and save fixtures."""
import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from engine import erosion, map_renderer, parser, save
from main import Game


class EelTests(unittest.TestCase):
    def setUp(self):
        self.g = Game()
        state = save.new_game_state()
        state.update(current_phase="steward", tutorial_complete=True,
                     steward_location="ws_shore", explorer_location="skerry_landing",
                     cleared_zones=["white_steps"], beacons={"white_steps": "ws_shore"})
        self.g.state = state
        self.g._hydrate()
        self.zone = state["zones"]["white_steps"]

    def cmd(self, line):
        with redirect_stdout(io.StringIO()) as out:
            self.g.handle_command(*parser.parse(line))
        return out.getvalue()

    def test_noise_and_loss_survive_reloads(self):
        self.g.rooms["ws_loft"].items = ["wire"]
        for line in ("look", "take missing", "fish", "map"):
            self.cmd(line)
        self.assertNotIn("eel_noise", self.zone)
        self.g.current_room().items = ["wire", "wire"]
        self.assertIn("Pale fins", self.cmd("take all"))
        self.assertIn("One more job", self.cmd("scavenge"))
        with tempfile.TemporaryDirectory() as tmp, patch.object(save, "SAVE_DIR", Path(tmp)):
            for eaten in (False, True):
                self.g._dehydrate()
                save.save_game(self.g.state, slot_name="edge")
                self.g.state = save.load_game("edge")
                self.g._hydrate()
                shore = self.g.current_room()
                self.assertEqual("north" in shore.exits, not eaten)
                self.assertIn("up", shore.exits)
                if not eaten:
                    self.assertIn("One more job", self.cmd("look"))
                    before = shore.items.count("wire")
                    self.assertIn("bite off", self.cmd("scavenge"))
                    self.assertEqual(shore.items.count("wire"), before + 1)
        self.assertEqual(self.g.rooms["ws_loft"].items, [])
        self.assertIn("teeth marks", self.cmd("look"))
        layouts = map_renderer.zone_layouts(self.g.state["zones"])
        self.assertEqual([x[2] for x in layouts["white_steps"]["grid"]], ["ws_shore"])
        self.assertEqual(len(map_renderer.ZONE_LAYOUTS["white_steps"]["grid"]), 2)

    def test_both_roles_and_protected_ground(self):
        state = self.g.state
        state.update(current_phase="explorer", explorer_location="ws_shore",
                     steward_location="ws_loft")
        self.g.current_room().resources["fish_water"] = "wild"
        self.assertIn("Pale fins", self.cmd("fish"))
        state["beacons"].clear()
        self.cmd("scavenge")
        self.assertEqual(self.zone["eel_noise"], 1)
        state["beacons"]["white_steps"] = "ws_shore"
        self.cmd("scavenge")
        self.assertIn("It holds", self.cmd("scavenge"))
        state["steward_location"] = "skerry_shelter"
        state["grafted_zones"] = {"white_steps": {"anchor": "skerry_shelter", "entry": "ws_shore"}}
        self.cmd("scavenge")
        self.assertIn("north", self.g.current_room().exits)

    def test_protect_people_and_open_story(self):
        loft = self.g.rooms["ws_loft"]
        loft.npcs.append("guest")
        self.assertIsNone(erosion._edge(self.g, self.zone))
        loft.npcs.clear()
        self.zone["mystery"] = {"steps": [{"room": loft.id}]}
        self.assertIsNone(erosion._edge(self.g, self.zone))
        self.g.state.setdefault("quests", {})["zone:white_steps"] = {"status": "complete"}
        self.assertEqual(erosion._edge(self.g, self.zone)[0], loft)
