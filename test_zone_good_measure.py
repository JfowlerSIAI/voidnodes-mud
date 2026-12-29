"""Good Measure through the command parser and temporary save slots."""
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


FAN = "good_measure_bread_fan"
QUEST = "zone:good_measure"


class GoodMeasureTrips(unittest.TestCase):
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

    def retrieve(self, last="stick fan in hole", fit="slide hole over grip", hook="put hole on fan"):
        bring_into_view(self.game, "good_measure")
        self.assertIn("good measure", self.play("seek"))
        self.assertIn("little breeze", self.play("seek Good Measure"))
        self.assertIn("both blink", self.play("look through holes"))
        self.assertIn("brown feathers", self.play("look crack"))
        self.assertEqual(self.game.current_room().id, "good_measure_shop")
        self.assertIn("a hole to go", self.play("quests"))
        self.assertIn("row of tails", self.play("east"))
        self.assertIn("swept it clean", self.play("look cut"))
        self.play("west")
        self.assertIn("folded note", self.play("look crumb"))
        self.assertIn("pear", self.play("read folded note"))
        self.assertIn("brass key", self.play("look pear"))
        self.assertIn("round door", self.play("look key"))
        self.assertIn("whole kitchen", self.play("fan hard"))
        self.assertIn("worn smooth in two places", self.play("look fan"))
        self.assertIn("crumb in its bill", self.play("look big fan"))
        self.assertNotIn(QUEST, self.game.state.get("quests", {}))
        self.assertIn("one stroke", self.play("hint"))
        self.assertIn("smaller red knit cap", self.play("fan gently"))
        self.assertIn("all ten", self.play("look holes"))
        self.assertIn("shadow", self.play("look in bag"))
        self.assertIn("tuft of wool", self.play("look cap"))
        self.assertIn("six little beaks", self.play("look crack"))
        self.assertIn("pocket", self.play("quests"))
        self.assertIn("drawing", self.play("north/look in pocket"))
        self.assertIn("penny", self.play("lift coat"))
        self.assertIn("hang the coat back up", self.play(hook))
        self.assertIn("same year", self.play("look at the dates"))
        self.assertIn("spilled seed", self.play("north"))
        self.assertIn("two little right hands", self.play("look card"))
        self.assertIn("little split", self.play("look grip"))
        self.assertIn("little brass latch", self.play("look dents"))
        self.assertIn("socket", self.play("east"))
        self.assertIn("loose wind", self.play("east"))
        self.assertEqual(self.game.current_room().id, "good_measure_yard")
        self.assertIn("same side", self.play("look card"))
        self.assertIn("helped him draw", self.play("look thumbs"))
        self.assertIn("moon", self.play("stand fan up"))
        self.assertIn("lost the hill", self.play("step through hole"))
        self.assertIn("moon", self.play("put hole in stone"))
        self.assertIn("moon", self.play("fit hole around dent"))
        self.assertIn("moon", self.play("use thumb"))
        self.assertIn("good deal older", self.play("look thumb"))
        self.assertIn("size of his finger", self.play("south"))
        self.assertIn("size of my spoon", self.play("look baker"))
        self.play("north")
        self.reload()
        self.assertIn("fits the grip", self.play("quests"))
        self.assertIn("boy's thumb", self.play(fit))
        self.assertIn("empty one for you", self.play("look hands"))
        self.assertIn("slide it home", self.play("look"))
        self.assertIn("feather", self.play("look in hole"))
        self.assertIn("right side up", self.play("blade in hole"))
        self.assertIn("right side up", self.play("put hole on grip"))
        self.assertIn("wide blade", self.play("slip hole over grip"))
        self.assertIn("loose wind", self.play("east"))
        self.assertIn("set up the big fan", self.play("quests"))
        solved = self.play(last)
        self.assertIn("bite of toast", solved)
        self.assertIn("bread fan", solved)
        self.assertIn("two empty hands", self.play("look"))
        self.assertIn("complete", self.play("quests"))
        self.reload()
        self.assertIn("two empty hands", self.play("look"))
        self.assertIn("eleven inches", self.play("east"))
        self.assertEqual(self.game.current_room().id, "good_measure_stall")
        for command in ("map", "map Good Measure", "map all"):
            self.assertIn("good measure", self.play(command))
        self.play("west/east")
        description = self.play("look Bread Fan")
        self.assertIn("preserved food and wire", description)
        self.assertIn("6 motes", description)
        self.play("take Bread Fan")
        self.reload()
        self.assertIn(FAN, self.game.explorer.inventory)
        self.assertIn("green leaf", self.play("west/look fan"))
        self.assertIn("6 motes", self.play("look Bread Fan"))
        self.assertIn("6 motes", self.play("south/south/look Bread Fan"))
        self.assertIn("swept it clean", self.play("look step"))
        self.play("west/seek home")
        self.assertEqual(self.game.current_room().id, "skerry_landing")

    def decide(self, choice, status, reward, motes, fragment):
        before = Counter(self.game.current_room().items)
        fed = self.game.seed.total_motes_fed
        self.assertIn(fragment, self.play(choice + " Bread Fan"))
        self.reload()
        for retry in ("keep Bread Fan", "feed Bread Fan"):
            self.play(retry)
            self.assertEqual(self.game.state["artifacts_status"][FAN], status)
            self.assertNotIn(FAN, self.game.explorer.inventory)
            self.assertIsNone(self.game.artifacts_db[FAN]["location"])
            self.assertEqual(Counter(self.game.current_room().items), before + reward)
            self.assertEqual(self.game.seed.total_motes_fed, fed + motes)
            self.assertEqual(self.game.state["zones_cleared"], 1)

    def test_fresh_world_keep(self):
        self.start()
        self.retrieve("slide grip in", "hole grip", "hole fan")
        supplies = Counter(["preserved_food", "wire"])
        self.decide("keep", "kept", supplies, 0, "end of the land")

    def test_old_world_feed(self):
        with patch.object(save, "_add_zones"):
            self.start()
        old = self.game.state["zone_artifacts"].copy()
        self.assertNotIn("good_measure", old)
        self.reload()
        choices = self.game.state["zone_artifacts"]
        self.assertEqual(choices["good_measure"], FAN)
        for zone, artifact in old.items():
            self.assertEqual(choices[zone], artifact)
        self.retrieve()
        self.decide("feed", "fed", Counter(), 6, "six crumbs of light")
