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


LENS = "pie_reel_hen_lens"
QUEST = "zone:pie_reel"


class PieReelTrips(unittest.TestCase):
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

    def retrieve(self):
        bring_into_view(self.game, "pie_reel")
        self.assertIn("pie reel", self.play("seek"))
        self.assertIn("round window", self.play("seek Pie Reel"))
        self.assertEqual(self.game.current_room().id, "pie_reel_grave")
        self.assertIn("size of a pea", self.play("look in window"))
        self.assertIn("thumb grip", self.play("hint"))
        self.assertIn("other way", self.play("turn crank backward"))
        self.assertIn("two cars back", self.play("listen"))
        self.assertIn("round window", self.play("look"))
        self.assertIn("pip.", self.play("turn crank"))
        self.assertIn("drawn a mouth", self.play("look ear"))
        self.assertIn("wheel go by", self.play("look mouth"))
        self.assertIn(QUEST, self.game.state["quests"])
        self.assertIn("lowest eye", self.play("quests"))

        self.assertIn("small tongues", self.play("west"))
        self.assertIn("one large brown eye", self.play("look through slice"))
        self.assertIn("plate dips", self.play("north"))
        self.assertIn("round mirror", self.play("north"))
        self.assertIn("brass pin", self.play("east/east"))
        self.assertEqual(self.game.current_room().id, "pie_reel_drum")
        self.assertIn("hot pie", self.play("south"))
        self.assertIn("crust of a pie", self.play("look through window"))
        self.assertIn("back toe", self.play("look at foot"))
        self.assertIn("good pants", self.play("look toe"))
        self.assertIn("flush", self.play("look pin"))
        self.assertIn("six little spots", self.play("put dot after shot"))
        self.assertIn("lowest eye", self.play("quests"))
        self.assertIn("switch plate", self.play("lick pie off lens"))
        self.assertIn("last wheel", self.play("look foot"))
        self.reload()

        self.assertIn("before the hen", self.play("quests"))
        self.assertIn("second crank", self.play("north"))
        self.assertIn("silver", self.play("look film"))
        self.assertIn("mirror", self.play("look silver"))
        self.assertIn("gold ring", self.play("look behind mirror"))
        self.assertIn("hold still", self.play("look inside ring"))
        self.assertIn("march", self.play("turn crank forward"))
        self.assertIn("brass pin", self.play("east"))
        reverse = self.play("play film backward")
        self.assertIn("holds it steady", reverse)
        self.assertIn("length of the rail", reverse)
        self.assertIn("as high as it dares", self.play("look drum"))
        self.assertIn("little finger", self.play("look at the last car"))
        self.assertIn("brass pin", self.play("east"))
        self.assertIn("rocks on its pin", self.play("south"))
        self.assertIn("white wing", self.play("look in slot"))
        self.assertIn("whole sentence", self.play("put dot after he"))
        self.assertIn("loose dot", self.play("quests"))
        self.assertIn("he shot. the hen saved", self.play("move it after shot"))
        self.assertIn("goes on running", self.play("look low eye"))
        self.assertIn("cut still shows", self.play("look"))
        self.assertIn("complete", self.play("quests"))

        self.reload()
        self.assertIn("cut still shows", self.play("look"))
        self.assertIn("loose hen lens", self.play("north/east"))
        self.assertIn("a very small pencil", self.play("look egg"))
        self.assertIn("got there first", self.play("look chick"))
        self.assertEqual(self.game.current_room().id, "pie_reel_nest")
        for command in ("map", "map Pie Reel", "map all"):
            self.assertIn("pie reel", self.play(command))
        description = self.play("look Hen Lens")
        self.assertIn("craft roll", description)
        self.assertIn("8 motes", description)
        self.play("take Hen Lens")
        self.reload()
        self.assertIn(LENS, self.game.explorer.inventory)
        self.assertIn("got there first", self.play("look crack"))
        self.play("west/south/south/seek home")
        self.assertEqual(self.game.current_room().id, "skerry_landing")

    def decide(self, choice, status, reward):
        before = self.game.seed.total_motes_fed
        self.play(choice + " Hen Lens")
        self.reload()
        self.assertEqual(self.game.state["artifacts_status"][LENS], status)
        self.assertNotIn(LENS, self.game.explorer.inventory)
        self.assertEqual(self.game.seed.total_motes_fed - before, reward)
        self.play("keep Hen Lens/feed Hen Lens")
        self.assertEqual(self.game.state["artifacts_status"][LENS], status)
        self.assertEqual(self.game.seed.total_motes_fed - before, reward)
        self.assertEqual(self.game.state["zones_cleared"], 1)

    def test_fresh_world_keep(self):
        self.start()
        self.reload()
        self.retrieve()
        self.decide("keep", "kept", 0)
        self.assertIn("hen lens", zones.use_bonus(self.game.state, "craft").lower())
        self.reload()
        self.assertIsNone(zones.use_bonus(self.game.state, "craft"))

    def test_old_world_feed(self):
        with patch.object(save, "_add_zones"):
            self.start()
        old = self.game.state["zone_artifacts"].copy()
        self.assertNotIn("pie_reel", old)
        self.reload()
        choices = self.game.state["zone_artifacts"]
        self.assertEqual(choices["pie_reel"], LENS)
        for zone, artifact in old.items():
            self.assertEqual(choices[zone], artifact)
        self.retrieve()
        self.decide("feed", "fed", 8)
        self.assertIsNone(self.game.artifacts_db[LENS]["location"])
        self.assertIsNone(zones.use_bonus(self.game.state, "craft"))
