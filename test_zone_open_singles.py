"""Play Open Singles through the parser with temporary save slots."""
import io
import random
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from engine import parser, save, zones
from main import Game
from test_first_rooms import bring_into_view


STRAINER = "open_singles_duck_strainer"


class OpenSinglesTrips(unittest.TestCase):
    def setUp(self):
        self.addCleanup(random.setstate, random.getstate())
        random.seed(3)
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        slots = patch.object(save, "SAVE_DIR", Path(tmp.name))
        slots.start()
        self.addCleanup(slots.stop)

    def start(self):
        self.game = Game()
        with redirect_stdout(io.StringIO()):
            self.game.new_game()
        self.play("skip/east/south")

    def play(self, commands):
        with redirect_stdout(io.StringIO()) as out:
            for cmd in commands.split("/"):
                self.game.handle_command(*parser.parse(cmd))
        return " ".join(out.getvalue().lower().split())

    def reload(self):
        self.play("save")
        slot = save._slot_name_for(self.game.state["world_seed_name"])
        self.game = Game()
        with redirect_stdout(io.StringIO()):
            self.game.load(slot)

    def play_match(self, last_move):
        bring_into_view(self.game, "open_singles")
        self.assertIn("open singles", self.play("seek"))
        self.assertNotIn("seconds on the house", self.play("quests"))
        self.play("seek open singles")
        self.assertEqual(self.game.current_room().id, "open_singles_gate")
        self.assertIn("empty saucer", self.play("north"))
        self.assertIn("open singles", self.play("map"))
        self.assertIn("six slow tries", self.play("west"))
        self.assertIn("six bumps", self.play("look o"))
        self.assertIn("great loops", self.play("look under the book"))
        self.assertIn("brass mill", self.play("east/east"))
        self.assertIn("empty saucer", self.play("west"))
        self.assertIn("a whole sunday", self.play("look in drawer"))
        self.assertIn("white ball", self.play("look sunday"))
        self.assertIn("bigger one", self.play("look tooth"))
        self.assertIn("two cups of tea", self.play("look price"))
        self.assertIn("yolk", self.play("read pink paper"))
        self.assertIn("six good stitches", self.play("look spoon"))
        self.assertIn("clears the net", self.play("look at cup"))
        self.assertIn("pink finger", self.play("serve duck"))
        self.assertIn("remind him", self.play("look finger"))
        self.assertIn("hooks east", self.play("hint"))
        self.play("serve tea cold")
        self.assertIn("empty saucer", self.play("look"))
        self.assertIn("what comes first", self.play("quests"))
        self.assertIn("still warm", self.play("serve tea"))
        self.assertIn("blue plate", self.play("quests"))
        self.reload()
        self.assertIn("island of gravy", self.play("serve ball"))
        self.assertIn("pink foot", self.play("look duck"))
        self.assertIn("comes back alive", self.play("serve duck"))
        self.assertIn("bend your knees", self.play("look pea"))
        self.assertIn("five good stitches", self.play("look spoon"))
        self.assertIn("crouches", self.play("look duck"))
        self.assertIn("whole bin", self.play("duck"))
        self.assertEqual(self.game.current_room().id, "open_singles_end")
        self.assertIn("both bells", self.play("quests"))
        self.assertIn("flood of peas", self.play("north"))
        self.assertIn("six feet short", self.play("north"))
        self.assertEqual(self.game.current_room().id, "open_singles_net")
        self.assertIn("one bell at each end", self.play("west"))
        self.assertIn("two bells", self.play("east"))
        self.assertIn("ridge of dirt", self.play("look shoe"))
        self.assertIn("sits down", self.play("look strings"))
        self.assertIn("side by side", self.play("ring one bell"))
        self.play("ring three bells")
        self.assertIn("flood of peas", self.play("look"))
        rally = self.play(last_move)
        self.assertIn("split peas", rally)
        self.assertIn("small wet head", rally)
        self.assertIn("foot bath", rally)
        self.assertIn("small round o", self.play("look"))
        self.assertIn("complete", self.play("quests"))

    def retrieve(self):
        self.reload()
        self.assertIn("two wet prints", self.play("south/north"))
        self.assertIn("sit down", self.play("look women"))
        self.assertIn("two drops", self.play("look in book"))
        self.assertIn("long low bow", self.play("north"))
        self.assertEqual(self.game.current_room().id, "open_singles_bath")
        self.assertIn("open singles", self.play("map open singles"))
        self.assertIn("four heads turn", self.play("look bath"))
        self.assertIn("what a jump", self.play("look board"))
        self.assertIn("7 motes", self.play("look Duck Strainer"))
        self.play("take Duck Strainer")
        self.reload()
        self.assertIn(STRAINER, self.game.explorer.inventory)
        self.play("south/south/south/seek home")
        self.assertEqual(self.game.current_room().id, "skerry_landing")

    def decide(self, choice, status, motes):
        before = self.game.seed.total_motes_fed
        ending = self.play(choice + " Duck Strainer")
        self.assertIn("green thread" if choice == "keep" else "arm in arm", ending)
        self.reload()
        self.play("keep Duck Strainer/feed Duck Strainer")
        self.assertEqual(self.game.state["artifacts_status"][STRAINER], status)
        self.assertEqual(self.game.seed.total_motes_fed, before + motes)
        self.assertEqual(self.game.state["zones_cleared"], 1)
        self.assertNotIn(STRAINER, self.game.explorer.inventory)

    def test_fresh_world_keep(self):
        self.start()
        self.reload()
        self.play_match("lift my foot")
        self.retrieve()
        self.decide("keep", "kept", 0)
        self.assertIn("duck strainer", zones.use_bonus(self.game.state, "fish").lower())
        self.reload()
        self.assertIsNone(zones.use_bonus(self.game.state, "fish"))

    def test_old_world_feed(self):
        with patch.object(save, "_add_zones"):
            self.start()
        old = self.game.state["zone_artifacts"].copy()
        self.assertNotIn("open_singles", old)
        self.reload()
        self.assertEqual(self.game.state["zone_artifacts"]["open_singles"], STRAINER)
        for zone, choice in old.items():
            self.assertEqual(self.game.state["zone_artifacts"][zone], choice)
        self.play_match("put a pea in each dish")
        self.retrieve()
        self.decide("feed", "fed", 7)
        self.assertIsNone(self.game.artifacts_db[STRAINER]["location"])
        self.assertIsNone(zones.use_bonus(self.game.state, "fish"))
