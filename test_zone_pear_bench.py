"""Pear Bench through the command parser and temporary save slots."""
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


class PearBenchTrips(unittest.TestCase):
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

    def try_the_case(self, stroke="slide my hand down the smooth rim"):
        bring_into_view(self.game, "pear_bench")
        self.assertIn("pear bench", self.play("seek"))
        self.assertNotIn("who opened the hand", self.play("quests"))
        self.assertIn("court step", self.play("seek Pear Bench"))
        self.assertIn("play a tune", self.play("look favorite gate"))
        self.assertIn("three bites", self.play("north"))
        self.assertIn("small feet", self.play("east"))
        self.assertEqual(self.game.current_room().id, "pear_bench_bar")
        self.assertIn("five turns", self.play("examine snail"))
        self.assertIn("pear seed", self.play("look in shell"))
        self.assertIn("blue wool", self.play("look pear seed"))
        self.assertIn("wheelbarrow", self.play("read folded note"))
        self.assertIn("six small arrows", self.play("look little map"))
        self.assertIn("little brush", self.play("accuse wolf"))
        self.assertIn("wet with spit", self.play("let wolf plead"))
        self.assertIn("four countries", self.play("bite pear"))
        self.assertIn("lifts one foot", self.play("look third gate"))
        self.assertIn("one string", self.play("quests"))
        self.assertIn("free to all", self.play("west"))
        self.assertIn("starts again", self.play("look ear"))
        self.assertIn("us too", self.play("look all"))
        self.assertIn("for the dog", self.play("look laws"))
        self.assertIn("five knocks", self.play("north"))
        self.assertIn("first cut", self.play("east"))
        self.assertIn("six little hammers", self.play("east"))
        self.assertIn("quiet bits", self.play("look ear"))
        self.assertIn("word yes", self.play("look pipe"))
        self.assertIn("long squeak", self.play("look yes"))
        self.play("west")
        self.assertEqual(self.game.current_room().id, "pear_bench_stump")
        self.assertIn("five strings", self.play("slide my hand down the smooth rim"))
        self.assertIn("best chance", self.play("hint"))
        self.assertIn("five more sit tight", self.play("tug first string"))
        self.reload()
        self.assertIn("six cuts", self.play("quests"))
        self.assertIn("fine soft brush", self.play("look"))
        self.assertIn("downhill", self.play("look rim"))
        self.assertIn("two small dents", self.play("look sixth cut"))
        self.assertIn("frayed", self.play("look cuff"))
        self.assertIn("hair of string", self.play("look my sleeve"))
        self.assertIn("sweep of your sleeve", self.play("look strings"))
        self.assertIn("on foot", self.play("brush one string"))
        self.assertIn("on foot", self.play("tug first string"))
        self.play("slide hand across grass")
        self.assertIn("fine soft brush", self.play("look"))
        self.assertIn("in his cap", self.play(stroke))
        self.assertIn("chalk", self.play("south"))
        self.assertIn("six holes", self.play("look my sleeve"))
        self.assertIn("still holding", self.play("look wolf"))
        self.assertIn("little wheels", self.play("look wall"))
        self.assertIn("whoever", self.play("write fourth law"))
        self.assertIn("whoever", self.play("mine"))
        self.assertIn("who made the pear fall", self.play("quests"))
        self.assertIn("small feet", self.play("east"))
        self.assertIn("bus fare", self.play("compare sleeves"))
        self.assertIn("white mark of a snail", self.play("look"))
        self.assertIn("tucked the other one in", self.play("look under the blanket"))
        self.assertIn("complete", self.play("quests"))

    def bring_home(self):
        self.reload()
        self.assertIn("buttons with one hand", self.play("look"))
        arrival = self.play("east")
        self.assertIn("six children", arrival)
        self.assertIn("must save the seeds", arrival)
        self.assertIn("drawn in the teeth", self.play("look near desk"))
        self.assertIn("halfway down", self.play("look wall"))
        self.assertIn("pear mold", arrival)
        self.assertEqual(self.game.current_room().id, "pear_bench_country")
        self.play("west")
        self.assertNotIn("six children fall", self.play("east"))
        for cmd in ("map", "map Pear Bench", "map all"):
            self.assertIn("pear bench", self.play(cmd))
        mold = self.play("look Pear Mold")
        self.assertIn("torn fabric and resin", mold)
        self.assertIn("7 motes", mold)
        self.play("take Pear Mold")
        self.reload()
        self.assertIn("pear_bench_mold", self.game.explorer.inventory)
        self.play("west/south/seek home")
        self.assertEqual(self.game.current_room().id, "skerry_landing")

    def decide(self, choice):
        before = self.game.seed.total_motes_fed
        expected = Counter(self.game.current_room().items)
        if choice == "keep":
            expected.update(["torn_fabric", "resin"])
        status = "kept" if choice == "keep" else "fed"
        motes = before + (7 if choice == "feed" else 0)
        self.play(choice + " Pear Mold")
        self.reload()
        for cmd in ("look", "keep Pear Mold", "feed Pear Mold"):
            self.play(cmd)
            self.assertEqual(Counter(self.game.current_room().items), expected)
            self.assertEqual(self.game.seed.total_motes_fed, motes)
            self.assertEqual(self.game.state["artifacts_status"]["pear_bench_mold"], status)
            self.assertNotIn("pear_bench_mold", self.game.explorer.inventory)
            self.assertEqual(self.game.state["zones_cleared"], 1)

    def test_fresh_world_keep(self):
        self.start()
        self.try_the_case("brush strings with cuff")
        self.bring_home()
        self.decide("keep")

    def test_old_world_feed(self):
        with patch.object(save, "_add_zones"):
            self.start()
        old = self.game.state["zone_artifacts"].copy()
        self.assertNotIn("pear_bench", old)
        self.reload()
        choices = self.game.state["zone_artifacts"]
        self.assertEqual(choices["pear_bench"], "pear_bench_mold")
        for zone, artifact in old.items():
            self.assertEqual(choices[zone], artifact)
        self.try_the_case()
        self.bring_home()
        self.decide("feed")
