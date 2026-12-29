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


ZONE = "dawn_call"
PIN = "dawn_call_pay_pin"
QUEST = "zone:dawn_call"


class DawnCallTrips(unittest.TestCase):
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

    def retrieve(self):
        self.assertEqual(self.game.state["zone_artifacts"][ZONE], PIN)
        bring_into_view(self.game, "dawn_call")
        self.assertIn("dawn call", self.play("seek"))
        self.assertNotIn("six by the bird", self.play("quests"))
        self.assertIn("slippers", self.play("seek dawn call"))
        self.assertIn("brown fur", self.play("look slippers"))
        self.assertIn("six lengths", self.play("north"))
        self.assertIn("his big toe", self.play("look boy"))
        self.assertIn("empty collar", self.play("east"))
        self.assertEqual(self.game.current_room().id, "dawn_call_court")
        for cmd in ("map", "map dawn call", "map all"):
            self.assertIn("dawn call", self.play(cmd))
        self.assertIn("six wet prints", self.play("look window"))
        self.assertIn("tongue in the gap", self.play("look tooth"))
        self.assertIn("a little breath", self.play("listen"))
        self.assertIn("pup opens one eye", self.play("listen to dogs"))
        self.assertIn("quick puff", self.play("long whistle"))
        self.assertIn("just like it", self.play("sneeze"))
        self.assertIn("thumb on the catch", self.play("north"))
        self.assertIn("shoulders", self.play("look at the six dogs"))
        self.assertIn("folded note", self.play("look collar"))
        self.assertIn("map", self.play("read folded note"))
        self.assertIn("barrel", self.play("look back of note"))
        self.assertIn("cold feet", self.play("look key"))
        self.assertIn("dog stairs", self.play("hint"))
        self.assertNotIn(QUEST, self.game.state.get("quests", {}))
        self.assertIn("two leashes", self.play("say short whistle"))
        self.assertIn("six dogs sit", self.play("look"))
        self.assertIn("one tooth gone", self.play("look comb"))
        self.assertIn("tiptoe", self.play("look in the linen closet/look closet"))

        self.assertIn("broken tooth", self.play("east"))
        self.assertIn("size of a match", self.play("look burn"))
        self.assertIn("see the sky", self.play("look through hole"))
        self.assertIn("one long blast", self.play("north"))
        self.assertIn("moon in his teeth", self.play("look whistle"))
        self.assertIn("moon in his teeth", self.play("look through steam whistle"))
        self.assertIn("hind feet", self.play("look twelve"))
        self.assertIn("green world", self.play("south/south"))
        self.assertIn("little dog call", self.play("quests"))
        self.play("north/west")
        self.reload()
        self.assertEqual(self.game.current_room().id, "dawn_call_court")
        self.assertIn("six dogs sit", self.play("look"))
        self.assertIn("six heads tip", self.play("whistle six times"))
        self.assertIn("air to spare", self.play("listen"))
        self.play("say whistle for half a breath")
        self.assertIn("little dog call", self.play("quests"))
        self.assertIn("thumb on the catch", self.play("north"))
        self.assertIn("silver watch", self.play("whistle in one long breath"))
        watch = self.play("look silver watch")
        self.assertIn("second lid", watch)
        self.assertIn("silver ears", watch)
        self.assertIn("laughing", self.play("look hair"))
        self.assertIn("smooth track", self.play("look pea"))
        self.assertIn("back to your shoe", self.play("look under his chin"))
        self.assertIn("laughing", self.play("look under second lid"))
        self.assertIn("biscuit", self.play("point at his bill"))
        self.assertIn("pay clerk", self.play("quests"))
        self.assertIn("full night's pay", self.play("point to his throat"))
        self.assertIn("six laps", self.play("look"))
        self.assertIn("complete", self.play("quests"))
        self.reload()
        self.assertIn("six laps", self.play("look"))
        self.assertIn("tip of his tail", self.play("look pup"))
        window = self.play("north")
        self.assertIn("brass flower", window)
        self.assertIn("forty years apart", window)
        self.assertIn("take the pay pin home", window)
        self.assertEqual(self.game.current_room().id, "dawn_call_pay")
        self.assertNotIn("brass flower", self.play("south/north"))
        description = self.play("look Pay Pin")
        self.assertIn("+1 to one heal", description)
        self.assertIn("7 motes", description)
        self.play("take Pay Pin")
        self.reload()
        self.assertIn(PIN, self.game.explorer.inventory)
        self.play("south/west/south/seek home")
        self.assertEqual(self.game.current_room().id, "skerry_landing")

    def decide(self, choice, status, reward):
        before = self.game.seed.total_motes_fed
        self.play(choice + " Pay Pin")
        self.reload()
        self.assertNotIn(PIN, self.game.explorer.inventory)
        self.assertEqual(self.game.state["artifacts_status"][PIN], status)
        self.play("keep Pay Pin/feed Pay Pin")
        self.assertEqual(self.game.seed.total_motes_fed - before, reward)
        self.assertEqual(self.game.state["artifacts_status"][PIN], status)
        self.assertIsNone(self.game.artifacts_db[PIN]["location"])
        return zones.use_bonus(self.game.state, "heal")

    def test_fresh_world_keep(self):
        self.start()
        self.retrieve()
        self.assertIn("breath", self.decide("keep", "kept", 0).lower())
        self.reload()
        self.assertIsNone(zones.use_bonus(self.game.state, "heal"))

    def test_old_world_feed(self):
        with patch.object(save, "_add_zones"):
            self.start()
        old = self.game.state["zone_artifacts"].copy()
        self.assertNotIn(ZONE, old)
        self.reload()
        for zone, artifact in old.items():
            self.assertEqual(self.game.state["zone_artifacts"][zone], artifact)
        self.retrieve()
        self.assertIsNone(self.decide("feed", "fed", 7))
