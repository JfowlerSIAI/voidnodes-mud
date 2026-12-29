"""Bag Race through the parser, with a fresh world and an old save."""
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


STRAP = "bag_race_lap_strap"
QUEST = "zone:bag_race"


class BagRaceTrips(unittest.TestCase):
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
            for line in commands.split("/"):
                self.game.handle_command(*parser.parse(line))
        return " ".join(out.getvalue().lower().split())

    def reload(self):
        self.play("save")
        slot = save._slot_name_for(self.game.state["world_seed_name"])
        self.game = Game()
        with redirect_stdout(io.StringIO()):
            self.game.load(slot)

    def reach_cut(self):
        bring_into_view(self.game, "bag_race")
        self.assertIn("bag race", self.play("seek"))
        self.assertIn("half an inch", self.play("seek bag race"))
        self.assertIn("neck and neck", self.play("look at needle"))
        self.assertEqual(self.game.current_room().id, "bag_race_scale")
        self.assertIn("in your palm", self.play("north"))
        self.assertIn("tips of your fingers", self.play("look in my hand"))
        self.assertIn("last ounce", self.play("read sign"))
        self.assertIn("soap", self.play("hint"))
        self.assertIn("one top tooth", self.play("east"))
        self.assertIn("to make a step", self.play("look stand"))
        self.assertIn("twenty little noses", self.play("look soap"))
        self.assertIn("fine long mustaches", self.play("look noses"))
        self.assertIn("one deep hole", self.play("west/look in blue bag"))
        self.assertIn("wind whistles", self.play("ten each"))
        self.assertIn("kiss", self.play("look at spring"))
        self.assertIn("wind whistles", self.play("put teeth in green bag"))
        self.play("put teeth in blue coat")
        self.assertNotIn(QUEST, self.game.state.get("quests", {}))
        self.assertIn("in your palm", self.play("look"))
        self.assertIn("green spits", self.play("put teeth in blue bag"))
        self.assertIn(QUEST, self.game.state["quests"])
        self.assertIn("bring the finish", self.play("quests"))
        self.assertIn("six yards", self.play("north"))
        self.assertIn("red arm", self.play("north"))
        self.assertIn("nothing in it", self.play("look at cuff"))
        self.assertIn("seat of your pants", self.play("pull handle"))
        self.assertIn("your nose goes out", self.play("lie flat"))
        self.assertIn("cup of tea", self.play("west"))
        self.assertIn("next line is blank", self.play("read book"))
        self.assertIn("nearest you", self.play("look in cup"))
        self.assertIn("old creases", self.play("east/look knees"))
        self.assertIn("booth bumps", self.play("draw knees to chin"))
        self.reload()
        self.assertEqual(self.game.current_room().id, "bag_race_cut")
        self.assertIn("bit of blue", self.play("quests"))

    def finish(self):
        self.assertIn("long zipper", self.play("look"))
        blocked = self.play("north")
        self.assertIn("red arm", blocked)
        self.assertNotIn("six yards", blocked)
        self.assertIn("buttons", self.play("look at red arm"))
        self.assertIn("two seats", self.play("east"))
        self.assertIn("still on the bag", self.play("look tape"))
        self.assertIn("race go by", self.play("look next seat"))
        self.assertIn("all the way down", self.play("look stands"))
        self.assertIn("his hat", self.play("look man"))
        self.assertIn("black heel", self.play("west/look milk teeth"))
        self.assertIn("pink curl of soap", self.play("look black heel"))
        self.assertIn("half an inch", self.play("look scale"))
        self.assertIn("half an inch", self.play("look brass hook"))
        self.assertIn("still a tie", self.play("pull strap"))
        self.assertIn("judge shakes his head", self.play("blue"))
        self.assertIn("still a tie", self.play("blue wins"))
        self.assertIn("lap of honor", self.play("slide hook to nose"))
        self.assertIn("complete", self.play("quests"))
        after = self.play("look")
        self.assertIn("rests against the pier", after)
        self.assertIn("nineteen little faces", self.play("look teeth"))
        self.assertNotIn("six yards", after)
        self.assertIn("take it by the loop", self.play("north"))
        self.assertEqual(self.game.current_room().id, "bag_race_booth")
        self.assertIn("clear of the ground", self.play("look film"))
        self.assertIn("still going up", self.play("look child"))
        self.assertNotIn(STRAP, self.game.explorer.inventory)
        self.assertIn("lap strap", self.play("ih"))
        self.play("south/north")
        self.assertIn("lap strap", self.play("ih"))
        for command in ("map", "map bag race", "map all"):
            self.assertIn("bag race", self.play(command))
        self.assertIn("6 motes", self.play("look Lap Strap"))
        self.play("take Lap Strap")
        self.reload()
        self.assertIn(STRAP, self.game.explorer.inventory)
        self.play("south/south/south")
        self.assertIn("weigh the same", self.play("look tiptoe"))
        self.play("seek home")
        self.assertEqual(self.game.current_room().id, "skerry_landing")

    def decide(self, choice, status, motes, supplies):
        before = self.game.seed.total_motes_fed
        pad = Counter(self.game.current_room().items)
        result = self.play(choice + " Lap Strap")
        self.assertIn("lanes of sky" if choice == "keep" else "wheels", result)
        self.reload()
        self.play("keep Lap Strap/feed Lap Strap")
        self.assertEqual(self.game.state["artifacts_status"][STRAP], status)
        self.assertNotIn(STRAP, self.game.explorer.inventory)
        self.assertIsNone(self.game.artifacts_db[STRAP]["location"])
        self.assertEqual(self.game.seed.total_motes_fed, before + motes)
        self.assertEqual(Counter(self.game.current_room().items), pad + Counter(supplies))
        self.assertEqual(self.game.state["zones_cleared"], 1)

    def test_fresh_keep(self):
        self.start()
        self.reach_cut()
        self.finish()
        self.decide("keep", "kept", 0, ["hide", "torn_fabric"])

    def test_old_world_feed(self):
        with patch.object(save, "_add_zones"):
            self.start()
        old = self.game.state["zone_artifacts"].copy()
        self.assertNotIn("bag_race", old)
        self.reload()
        choices = self.game.state["zone_artifacts"]
        self.assertEqual(choices["bag_race"], STRAP)
        for zone, artifact in old.items():
            self.assertEqual(choices[zone], artifact)
        self.reach_cut()
        self.finish()
        self.decide("feed", "fed", 6, [])
