"""Cup Chain through typed commands and temporary save slots."""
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


HANDLE = "cup_chain_blue_handle"
QUEST = "zone:cup_chain"


class CupChainTrips(unittest.TestCase):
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

    def retrieve(self, first_move):
        bring_into_view(self.game, "cup_chain")
        self.assertIn("cup chain", self.play("seek"))
        self.assertNotIn("four into three", self.play("quests"))
        self.assertIn("last applicant", self.play("seek Cup Chain"))
        self.assertEqual(self.game.current_room().id, "cup_chain_desk")
        self.assertIn("four into three", self.play("quests"))
        self.assertIn("top spoon", self.play("east/south"))
        self.assertIn("bowl of a spoon", self.play("look cut"))
        self.assertEqual(self.game.current_room().id, "cup_chain_cup")
        self.assertIn("live green sea", self.play("north"))
        self.assertNotIn("stocked", self.play("stock pond"))
        self.assertEqual(self.game.current_room().id, "cup_chain_drain")
        self.play("south/west")
        self.assertIn("i promise", self.play("look folded note"))
        self.assertIn("i promise", self.play("look under mouse"))
        self.assertIn("pencil point", self.play("look in box"))
        self.assertIn("anchor", self.play("look thread"))
        self.assertIn("in case of soup", self.play("read tag"))
        self.assertIn("opposite ways", self.play("look at both cranks"))
        self.assertIn("wet slip of paper", self.play("who"))
        self.assertIn("thumbs", self.play("unfold slip"))
        self.assertIn("thumbs", self.play("pull tail"))
        self.assertIn("back on the cranks", self.play("turn both the same way"))
        self.assertIn("wet sock", self.play("hint"))
        self.play("turn both cranks clockwise")
        self.assertNotIn(QUEST, self.game.state.get("quests", {}))
        self.assertIn("last applicant", self.play("quests"))
        self.assertIn("applied for the chair", self.play(first_move))
        self.assertIn(QUEST, self.game.state["quests"])
        self.assertIn("six white eggs", self.play("west/north"))
        self.assertIn("half moon", self.play("look toe"))
        self.assertIn("good run", self.play("look at the eggs"))
        self.assertIn("wet floor", self.play("south"))
        self.assertIn("thumbs", self.play("look under my foot"))
        self.assertIn("whorls", self.play("look thumbs"))
        self.assertIn("head of a pin", self.play("look heel"))
        self.assertIn("born", self.play("look at pin"))
        self.assertIn("one boot wide", self.play("share bed"))
        self.assertIn("one boot wide", self.play("move eggs"))
        self.assertIn("curl turns over", self.play("look eggs"))
        self.assertIn("whole boot hangs", self.play("point at the ceiling"))
        self.assertIn("scratching its ear", self.play("look eggs"))
        self.reload()
        self.assertIn("make room for the crab", self.play("quests"))
        self.assertIn("change of address", self.play("north/east"))
        self.assertIn("firm line", self.play("move crab to bath"))
        self.assertIn("ditch in the salt", self.play("look key"))
        self.assertIn("make room for the crab", self.play("quests"))
        self.assertIn("fresh rain", self.play("look boot"))
        self.assertIn("out pops the plug", self.play("move toad to boot"))
        self.assertIn("my mother", self.play("east/south"))
        self.assertIn("fish is looking in", self.play("look through hole"))
        self.assertIn("grapes", self.play("look handle"))
        self.assertIn("a bead of blue ink", self.play("look under bed"))
        self.assertIn("tip of his pen", self.play("look witness"))
        self.assertIn("top spoon", self.play("south"))
        self.assertEqual(self.game.current_room().id, "cup_chain_cup")
        ending = self.play("slide matchbox to hole")
        for phrase in ("too much salt", "for miles", "blue handle"):
            self.assertIn(phrase, ending)
        self.assertIn("crumb rides at anchor", self.play("look"))
        self.assertIn("wait for it", self.play("look witness"))
        self.assertIn("complete", self.play("quests"))
        self.assertIn("rubbed as smooth", self.play("look cut"))
        self.assertIn("old dent", self.play("south"))
        self.assertEqual(self.game.current_room().id, "cup_chain_tray")
        for cmd in ("map", "map Cup Chain", "map all"):
            self.assertIn("cup chain", self.play(cmd))
        self.reload()
        self.assertNotIn("old dent", self.play("north/south"))
        description = self.play("look Blue Handle")
        self.assertIn("+1", description)
        self.assertIn("7 motes", description)
        self.play("take Blue Handle")
        self.reload()
        self.assertIn(HANDLE, self.game.explorer.inventory)
        self.play("north/west/seek home")
        self.assertEqual(self.game.current_room().id, "skerry_landing")

    def decide(self, choice, status, motes):
        before = self.game.seed.total_motes_fed
        self.play(choice + " Blue Handle")
        self.reload()
        self.assertEqual(self.game.state["artifacts_status"][HANDLE], status)
        self.assertNotIn(HANDLE, self.game.explorer.inventory)
        self.play("keep Blue Handle/feed Blue Handle")
        self.assertEqual(self.game.seed.total_motes_fed - before, motes)
        self.assertEqual(self.game.state["artifacts_status"][HANDLE], status)
        self.assertIsNone(self.game.artifacts_db[HANDLE]["location"])

    def test_keep_in_fresh_world(self):
        self.start()
        self.retrieve("peg both ends")
        self.decide("keep", "kept", 0)
        bonus = zones.use_bonus(self.game.state, "fish")
        self.assertIn("blue handle", bonus.lower())
        self.reload()
        self.assertIsNone(zones.use_bonus(self.game.state, "fish"))

    def test_feed_in_old_world(self):
        with patch.object(save, "_add_zones"):
            self.start()
        old = self.game.state["zone_artifacts"].copy()
        self.assertNotIn("cup_chain", old)
        self.reload()
        self.assertEqual(self.game.state["zone_artifacts"]["cup_chain"], HANDLE)
        self.retrieve("turn both cranks")
        self.decide("feed", "fed", 7)
        self.assertIsNone(zones.use_bonus(self.game.state, "fish"))
        for zone, choice in old.items():
            self.assertEqual(self.game.state["zone_artifacts"][zone], choice)
