"""Penny Show through the parser, with a fresh world and an older save."""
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


class PennyShowTrips(unittest.TestCase):
    artifact = "penny_show_palm_stage"
    quest = "zone:penny_show"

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

    def retrieve(self, bridge):
        bring_into_view(self.game, "penny_show")
        self.assertIn("penny show", self.play("seek"))
        ticket = self.play("seek Penny Show")
        self.assertIn("polish", self.play("look at thumb"))
        self.assertIn("half price", self.play("read ticket"))
        self.assertIn("brass thumb", ticket)
        self.assertIn("both hands go in free", ticket)
        self.assertIn("guest of the other", self.play("look hands"))
        self.assertIn("pink stamp", self.play("look at my hands"))
        self.assertEqual(self.game.current_room().id, "penny_show_window")
        self.assertIn("somebody winks", self.play("west"))
        self.assertIn("poor test", self.play("look in box"))
        self.assertIn("brown wing", self.play("look other eye"))
        self.assertIn("feet up", self.play("look seats"))
        self.assertIn("one at a time", self.play("read strip"))
        self.assertIn("hundred hands", self.play("wave"))
        self.assertIn("one empty seat", self.play("wink back"))
        self.assertIn("stool", self.play("north"))
        self.assertIn("iron weight", self.play("west"))
        self.assertIn("stage rises", self.play("south"))
        self.assertIn("broad palm", self.play("south"))
        self.assertIn("pink ticket", self.play("north"))
        self.assertEqual(self.game.current_room().id, "penny_show_row")
        self.assertIn("brass ear", self.play("west"))
        self.assertEqual(self.game.current_room().id, "penny_show_row")
        self.assertIn("great praise", self.play("quests"))
        self.assertIn("tip up behind", self.play("look"))
        self.assertIn("warm nut", self.play("look behind me"))
        self.assertIn("torn end", self.play("look at the pink ticket"))
        self.assertIn("o in one", self.play("look plug"))
        self.assertIn("into the hub", self.play("look wheel"))
        self.assertIn("moth", self.play("look in the box"))
        self.assertIn("folded note", self.play("look moth"))
        self.assertIn("lining", self.play("read folded note"))
        self.assertIn("six pale eggs", self.play("look lining"))
        self.assertIn("fine saw", self.play("look eggs"))
        self.assertIn("his realm", self.play("lift box"))
        self.play("pull both handles sideways")
        self.assertIn("stage rises", self.play("look"))
        self.assertIn("roof", self.play("hint"))
        self.assertIn("mind the gap", self.play("pull both handles down"))
        self.assertIn(self.quest, self.game.state["quests"])
        self.reload()
        self.assertIn("four little dents", self.play("look"))
        self.assertIn("good inch short", self.play("look"))
        self.assertIn("thumb", self.play("look at the far lip"))
        self.assertIn("bare head", self.play("push king"))
        crossing = self.play(bridge)
        self.assertIn("fingertips catch", crossing)
        self.assertIn("whole cast", crossing)
        self.assertIn("bend at the waist", crossing)
        self.assertIn("six seats for my coat", self.play("read folded note"))
        self.assertIn("small teeth", self.play("look in sleeve"))
        self.assertIn("out of the hub", self.play("look wheel"))
        self.assertIn("gray stone", self.play("look ticket"))
        self.assertIn("half of a heel", self.play("look stone"))
        self.assertIn("tin hat", self.play("clap"))
        self.assertIn("palm is full", self.play("look"))
        self.assertIn("one hand free", self.play("look"))
        self.assertIn("hands are free", self.play("untie the bows"))
        self.assertIn("half a black star", self.play("look"))
        self.assertIn("kiss", self.play("boo"))
        self.assertIn("other half", self.play("bravo"))
        self.assertIn("brass ear", self.play("west"))
        self.assertIn("palm stage", self.play("clap my hands together"))
        self.assertIn("box stands open", self.play("look"))
        self.assertIn("saving it for last", self.play("look moth"))
        self.assertIn("complete", self.play("quests"))
        self.reload()
        self.assertIn("bolt lies in the dust", self.play("west"))
        self.assertIn("a fish puts it back", self.play("look pond"))
        self.assertIn("dark dots", self.play("look under felt"))
        self.assertEqual(self.game.current_room().id, "penny_show_road")
        for command in ("map", "map Penny Show", "map all"):
            self.assertIn("penny show", self.play(command))
        self.assertIn("sticks beat time", self.play("east"))
        self.assertIn("silver shine", self.play("west"))
        description = self.play("look Palm Stage")
        self.assertIn("+1", description)
        self.assertIn("craft", description)
        self.assertIn("8 motes", description)
        self.play("take Palm Stage")
        self.reload()
        self.assertIn(self.artifact, self.game.explorer.inventory)
        self.play("east/east/east/seek home")
        self.assertEqual(self.game.current_room().id, "skerry_landing")

    def decide(self, choice, status, reward):
        before = self.game.seed.total_motes_fed
        result = self.play(choice + " Palm Stage")
        self.assertIn("workbench" if status == "kept" else "deep bow", result)
        self.reload()
        self.assertEqual(self.game.state["artifacts_status"][self.artifact], status)
        self.play("keep Palm Stage/feed Palm Stage")
        self.assertEqual(self.game.seed.total_motes_fed - before, reward)
        self.assertEqual(self.game.state["artifacts_status"][self.artifact], status)
        self.assertEqual(self.game.state["zones_cleared"], 1)
        self.assertNotIn(self.artifact, self.game.explorer.inventory)
        self.assertIsNone(self.game.artifacts_db[self.artifact]["location"])

    def test_fresh_world_keep(self):
        self.start()
        self.retrieve("hold out both hands")
        self.decide("keep", "kept", 0)
        self.assertIsNone(zones.use_bonus(self.game.state, "upgrade"))
        bonus = zones.use_bonus(self.game.state, "craft")
        self.assertIn("palm stage", bonus.lower())
        self.reload()
        self.assertIsNone(zones.use_bonus(self.game.state, "craft"))

    def test_old_world_feed(self):
        with patch.object(save, "_add_zones"):
            self.start()
        old = self.game.state["zone_artifacts"].copy()
        self.assertNotIn("penny_show", old)
        self.reload()
        choices = self.game.state["zone_artifacts"]
        self.assertEqual(choices["penny_show"], self.artifact)
        for zone, artifact in old.items():
            self.assertEqual(choices[zone], artifact)
        self.retrieve("hook fingers")
        self.decide("feed", "fed", 8)
        self.assertIsNone(zones.use_bonus(self.game.state, "craft"))
