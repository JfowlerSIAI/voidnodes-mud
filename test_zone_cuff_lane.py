"""Cuff Lane through the command parser and temporary save slots."""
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


CUFF = "cuff_lane_gilt_cuff"


class CuffLaneTrips(unittest.TestCase):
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
        self.play("skip", "east", "south")

    def play(self, *commands):
        with redirect_stdout(io.StringIO()) as out:
            for command in commands:
                self.game.handle_command(*parser.parse(command))
        return " ".join(out.getvalue().lower().split())

    def reload(self):
        self.play("save")
        slot = save._slot_name_for(self.game.state["world_seed_name"])
        self.game = Game()
        with redirect_stdout(io.StringIO()):
            self.game.load(slot)

    def retrieve(self, last_move):
        bring_into_view(self.game, "cuff_lane")
        self.assertIn("cuff lane", self.play("seek"))
        self.assertNotIn("best coat", self.play("quests"))
        self.play("seek Cuff Lane")
        self.assertEqual(self.game.current_room().id, "cuff_lane_step")
        self.assertIn("brass bell", self.play("look"))
        self.assertIn("little waist", self.play("look bell"))
        self.assertIn("white speck", self.play("look under bridge"))
        self.play("seek home")
        self.assertEqual(self.game.current_room().id, "skerry_landing")
        self.assertIn("big button", self.play("seek Cuff Lane", "north"))
        self.assertIn("bell goes ting", self.play("bite button"))
        self.assertIn("best coat", self.play("look bell"))
        self.assertIn("six little white goats", self.play("look under collar"))
        self.assertIn("halfway down the block", self.play("look long sock"))
        self.assertIn("shadow", self.play("look sleeve"))
        self.assertIn("one finger left over", self.play("look shadow"))
        self.assertIn("two heads", self.play("quests"))
        self.assertIn("deep burp", self.play("button coat"))
        self.assertEqual(self.game.current_room().id, "cuff_lane_door")
        self.assertIn("weighs a good deal less", self.play("west"))
        self.assertIn("left coat", self.play("look coat"))
        self.assertIn("a white cheese", self.play("look goat"))
        self.play("east", "north")
        self.assertEqual(self.game.current_room().id, "cuff_lane_turn")
        self.assertIn("faces out over the cut", self.play("north"))
        self.assertIn("both his ears", self.play("turn"))
        self.assertIn("four hands free", self.play("quests"))
        self.assertIn("open hooks", self.play("look arms"))
        self.assertIn("fence turns", self.play("look plate"))
        self.assertIn("both his ears", self.play("spin the plate"))
        self.assertIn("keep it that size", self.play("look pocket"))
        self.assertIn("two pairs of hooks", self.play("link elbows"))
        self.reload()
        self.assertIn("two coat tails", self.play("quests"))
        self.assertIn("pinch it shut", self.play("look"))
        self.assertIn("one leg snags", self.play("east"))
        self.assertIn("for the fun of it", self.play("look line"))
        self.play("west")
        self.assertIn("opposite ways", self.play("look folds"))
        self.assertIn("turn either way", self.play("look plate"))
        self.assertIn("penny jumps", self.play("turn iron plate"))
        self.assertIn("how many legs", self.play("hint"))
        self.assertIn("lands back", self.play("tuck both tails"))
        self.assertIn("penny jumps", self.play("lower both tails"))
        self.assertIn("a penny jumps", self.play("hop again"))
        self.play("tuck one sleeve")
        self.assertIn("two coat tails", self.play("quests"))
        self.assertIn("faces out over the cut", self.play("north"))
        self.assertIn("warm penny", self.play(last_move))
        self.assertIn("tooth marks", self.play("look"))
        self.assertIn("smooth horn", self.play("look at button"))
        self.assertIn("changes hands", self.play("look under the plate"))
        self.assertIn("complete", self.play("quests"))
        arrive = self.play("north")
        self.assertIn("ends of your hair", arrive)
        self.assertIn("fits your little finger", arrive)
        self.assertIn("small brown egg", self.play("look"))
        self.assertIn("inside the big bell", self.play("look through knot"))
        self.assertIn("small pink foot", self.play("look in egg"))
        self.assertIn("still rocking", self.play("look penny"))
        self.assertIn("half its face", self.play("look crack"))
        self.play("south")
        self.assertNotIn("ends of your hair", self.play("north"))
        self.assertEqual(self.game.current_room().id, "cuff_lane_pocket")
        for cmd in ("map", "map Cuff Lane", "map all"):
            self.assertIn("cuff lane", self.play(cmd))
        description = self.play("look Gilt Cuff")
        self.assertIn("+1 to one heal roll", description)
        self.assertIn("6 motes", description)
        self.play("take Gilt Cuff")
        self.reload()
        self.assertIn(CUFF, self.game.explorer.inventory)
        self.play("south", "south", "south", "seek home")
        self.assertEqual(self.game.current_room().id, "skerry_landing")

    def decide(self, choice, status, reward, effect):
        before = self.game.seed.total_motes_fed
        self.assertIn(effect, self.play(choice + " Gilt Cuff"))
        self.assertEqual(self.game.seed.total_motes_fed, before + reward)
        self.reload()
        self.play("keep Gilt Cuff", "feed Gilt Cuff")
        self.assertNotIn(CUFF, self.game.explorer.inventory)
        self.assertEqual(self.game.state["artifacts_status"][CUFF], status)
        self.assertEqual(self.game.seed.total_motes_fed, before + reward)
        self.assertEqual(self.game.state["zones_cleared"], 1)

    def test_fresh_world_keep(self):
        self.start()
        self.retrieve("tuck one tail")
        self.decide("keep", "kept", 0, "last stitch")
        bonus = zones.use_bonus(self.game.state, "heal")
        self.assertIn("holds steady", bonus.lower())
        self.reload()
        self.assertIsNone(zones.use_bonus(self.game.state, "heal"))

    def test_old_world_feed(self):
        with patch.object(save, "_add_zones"):
            self.start()
        old = self.game.state["zone_artifacts"].copy()
        self.assertNotIn("cuff_lane", old)
        self.reload()
        choices = self.game.state["zone_artifacts"]
        self.assertEqual(choices["cuff_lane"], CUFF)
        for zone, artifact in old.items():
            self.assertEqual(choices[zone], artifact)
        self.retrieve("release left tail")
        self.decide("feed", "fed", 6, "hard squeeze")
        self.assertIsNone(self.game.artifacts_db[CUFF]["location"])
        self.assertIsNone(zones.use_bonus(self.game.state, "heal"))
