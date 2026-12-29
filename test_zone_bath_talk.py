"""Bath Talk through the parser, with a fresh world and an older save."""
import io
import random
import tempfile
import unittest
from collections import Counter
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from engine import parser, save
from main import Game
from test_first_rooms import bring_into_view


PEG = "bath_talk_moon_peg"


class BathTalkTrips(unittest.TestCase):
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
            for command in commands.split("/"):
                self.game.handle_command(*parser.parse(command))
        return " ".join(out.getvalue().lower().split())

    def reload(self):
        self.play("save")
        slot = save._slot_name_for(self.game.state["world_seed_name"])
        self.game = Game()
        with redirect_stdout(io.StringIO()):
            self.game.load(slot)

    def coat_room(self):
        bring_into_view(self.game, "bath_talk")
        self.assertIn("bath talk", self.play("seek"))
        self.assertIn("small red flower", self.play("seek Bath Talk"))
        self.assertIn("drawn an ear", self.play("look flower"))
        self.assertIn("bath talk", self.play("map"))
        self.assertIn("wet coat", self.play("north"))
        self.assertIn("a bath for two", self.play("quests"))
        self.assertIn("red petal", self.play("look under bench"))
        self.assertIn("my fare", self.play("read petal"))
        self.assertIn("long board", self.play("look my fare"))
        self.assertIn("shirt", self.play("hint"))
        self.assertIn("my shirt", self.play("east"))
        self.assertIn("two good fists", self.play("look wash"))
        self.assertIn("the same word", self.play("look song"))
        self.assertIn("wet coat", self.play("west"))
        self.assertIn("every bone", self.play("say your moon"))
        self.assertIn("wet sleeves", self.play("whose moon"))
        self.assertIn("in every coat", self.play("read strip"))
        self.play("say my moonlight")
        self.assertIn("wet coat", self.play("look"))
        self.assertIn("cross cab", self.play("my"))
        self.assertIn("bath tile", self.play("quests"))

    def glass_stair(self):
        self.play("north")
        self.assertIn("resin", self.play("north"))
        self.assertEqual(self.game.current_room().id, "bath_talk_foot")
        self.assertIn("return for a penny", self.play("look eleventh toe"))
        self.play("west/take resin/east")
        self.assertIn("resin", self.game.explorer.inventory)
        self.assertIn("foot sticks", self.play("north"))
        self.assertIn("pair of wings", self.play("look duck"))
        self.assertIn("resin", self.game.explorer.inventory)
        self.assertIn("my duck", self.play("look"))
        self.play("south/drop resin")
        self.assertNotIn("resin", self.game.explorer.inventory)
        self.reload()
        again = self.play("north")
        self.assertIn("my duck", again)
        self.assertNotIn("foot sticks", again)
        self.play("south/take resin/east")
        self.assertIn("resin", self.game.explorer.inventory)

    def deep_bath(self, reply):
        self.assertIn("brass pans", self.play("north"))
        self.assertEqual(self.game.current_room().id, "bath_talk_pool")
        self.assertIn("black tip", self.play("look in water"))
        miss = self.play("white")
        self.assertIn("lost tooth", miss)
        self.assertIn("i was six", miss)
        self.assertIn("half a moon", self.play("share moon"))
        self.assertIn("milk tooth", self.play("look tooth"))
        self.assertIn("loose tile", self.play("look"))
        self.assertIn("your moon", self.play("turn tile"))
        self.reload()
        self.assertIn("across the cut", self.play("quests"))
        self.assertIn("my moon", self.play("look woman"))
        self.assertIn("tooth hitting", self.play("say my moon to stone"))
        self.assertIn("brass pans", self.play("north"))
        self.assertIn("neither moon moves", self.play(reply))
        self.assertIn("warms up", self.play("look"))
        self.assertIn("complete", self.play("quests"))
        self.reload()
        self.assertIn("moon peg", self.play("north"))
        self.assertEqual(self.game.current_room().id, "bath_talk_sill")
        self.assertIn("warms up", self.play("south"))
        self.play("north")
        self.assertIn("7 motes", self.play("look Moon Peg"))
        self.play("take Moon Peg")
        self.reload()
        self.assertIn(PEG, self.game.explorer.inventory)
        self.play("south/west/south/east")
        self.assertIn("the same word", self.play("look in drain"))
        self.play("west/south/seek home")
        self.assertEqual(self.game.current_room().id, "skerry_landing")
        self.assertIn("resin", self.game.explorer.inventory)

    def decide(self, choice, status, motes, supplies):
        before = self.game.seed.total_motes_fed
        expected = Counter(self.game.current_room().items) + Counter(supplies)
        self.play(choice + " Moon Peg")
        self.reload()
        for command in ("look", "keep Moon Peg", "feed Moon Peg"):
            self.play(command)
            self.assertEqual(self.game.state["artifacts_status"][PEG], status)
            self.assertEqual(self.game.seed.total_motes_fed, before + motes)
            self.assertEqual(Counter(self.game.current_room().items), expected)
            self.assertNotIn(PEG, self.game.explorer.inventory)
            self.assertEqual(self.game.state["zones_cleared"], 1)

    def test_fresh_keep(self):
        self.start()
        self.coat_room()
        self.glass_stair()
        self.deep_bath("say your moon to stone")
        self.decide("keep", "kept", 0, ["frozen_water", "luminous_moss"])

    def test_old_world_feed(self):
        with patch.object(save, "_add_zones"):
            self.start()
        old = self.game.state["zone_artifacts"].copy()
        self.assertNotIn("bath_talk", old)
        self.reload()
        choices = self.game.state["zone_artifacts"]
        self.assertEqual(choices["bath_talk"], PEG)
        for zone, artifact in old.items():
            self.assertEqual(choices[zone], artifact)
        self.coat_room()
        self.glass_stair()
        self.deep_bath("say my moon to her")
        self.decide("feed", "fed", 7, [])
