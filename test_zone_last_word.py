"""Eight Suppers through the parser, with fresh and older temporary saves."""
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


class LastWordTrips(unittest.TestCase):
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

    def room(self, name):
        self.assertEqual(self.game.current_room().id, "last_word_" + name)

    def retrieve(self, ending):
        bring_into_view(self.game, "last_word")
        self.assertIn("last word", self.play("seek"))
        self.assertNotIn("eight suppers", self.play("quests"))
        self.play("seek Last Word")
        self.assertIn("size of your finger", self.play("look ninth cord"))
        self.assertIn("holds on", self.play("look west cord"))
        self.assertIn("count to eight", self.play("look cords"))
        self.room("porch")
        first_map = self.play("map")
        self.assertIn("last word", first_map)
        self.assertIn("wrong end", self.play("west"))
        self.room("hill")
        self.assertIn("whole house", self.play("look"))
        self.assertIn("grass sits up", self.play("look knot"))
        self.play("east")
        self.room("porch")
        self.assertNotEqual(first_map, self.play("map"))
        self.assertIn("latch snaps shut", self.play("north/north"))
        self.assertIn("all eight hands", self.play("look shoe"))
        self.assertIn("coming down in sheets", self.play("look spider"))
        self.assertIn("under grandpa's ear", self.play("look ear"))
        self.assertIn("warm spot", self.play("look minute"))
        self.assertIn("wet day", self.play("look ninth cord"))
        self.room("table")
        self.assertIn("chirp for the mice", self.play("east"))
        self.assertIn("dry corn", self.play("south"))
        self.room("kitchen")
        self.assertIn("beans play", self.play("look lid"))
        self.assertIn("eight suppers", self.play("quests"))
        self.assertIn("little bows", self.play("look at the cords"))
        self.assertIn("folded note", self.play("look in sack"))
        self.assertIn("eleven", self.play("read back of note"))
        self.assertIn("nose print", self.play("look eleven"))
        self.assertIn("dry grain", self.play("south"))
        self.assertIn("four fingers", self.play("look toad"))
        self.assertIn("her cheek", self.play("look fingers"))
        self.assertIn("used to be a fence", self.play("look wash"))
        self.play("north")
        self.assertIn("yellow mitten", self.play("mix both"))
        self.assertIn("wrong way", self.play("soft corn"))
        self.assertIn("thunder", self.play("hint"))
        self.assertIn("dry corn", self.play("look"))
        self.assertIn("chute", self.play("dry corn"))
        self.reload()
        self.assertIn("one mouth", self.play("quests"))
        self.assertIn("one hand free", self.play("north/west"))
        self.assertIn("more rain", self.play("chirp crunch gulp"))
        self.play("say chirp for the toads")
        self.assertIn("one mouth", self.play("quests"))
        self.assertIn("wood block", self.play("chirp for the mice"))
        self.assertIn("open hand", self.play("look"))
        self.assertIn("quarter turn", self.play("all three"))
        self.assertIn("quarter turn", self.play("more rain"))
        self.assertIn("sit like this", self.play("look at roof"))
        self.play("how far can the rain see")
        self.assertIn("three pictures", self.play("quests"))
        self.assertIn("little door", self.play("look peach"))
        self.assertIn("orchard", self.play("look inside stone"))
        self.assertIn("orchard", self.play("look behind the door"))
        self.assertIn("forty little nicks", self.play("look under the block"))
        self.assertIn("his size", self.play("look spare hand"))
        self.assertIn("latch snaps shut", self.play("north"))
        self.assertIn("supper tin", self.play(ending))
        self.room("table")
        self.assertIn("soft corn", self.play("look"))
        self.assertIn("complete", self.play("quests"))
        self.reload()
        self.assertIn("shoe off", self.play("look"))
        self.assertIn("two little girls", self.play("look bow"))
        self.assertIn("supper tin", self.play("north"))
        self.room("cupboard")
        self.assertIn("7 motes", self.play("look Supper Tin"))
        self.play("take Supper Tin")
        self.reload()
        self.assertIn("last_word_tin", self.game.explorer.inventory)
        self.play("south")
        self.assertIn("tips of his fingers", self.play("look spider"))
        self.play("south")
        self.assertIn("holds on", self.play("look ninth cord"))
        self.play("seek home")
        self.assertEqual(self.game.current_room().id, "skerry_landing")

    def decide(self, choice, status, motes, supplies):
        before = self.game.seed.total_motes_fed
        expected = Counter(self.game.current_room().items) + Counter(supplies)
        result = self.play(choice + " Supper Tin")
        self.reload()
        for commands in ("look", "keep Supper Tin/feed Supper Tin"):
            self.play(commands)
            self.assertEqual(Counter(self.game.current_room().items), expected)
            self.assertEqual(self.game.seed.total_motes_fed, before + motes)
            self.assertEqual(self.game.state["artifacts_status"]["last_word_tin"], status)
            self.assertNotIn("last_word_tin", self.game.explorer.inventory)
            self.assertEqual(self.game.state["zones_cleared"], 1)
        return result

    def test_keep_spare_hand(self):
        self.start()
        self.retrieve("say a spare hand")
        result = self.decide("keep", "kept", 0, ["preserved_food", "luminous_moss"])
        self.assertIn("eight small sets of teeth", result)
        graft = self.game.state["zones"]["last_word"]["graft"]
        self.assertEqual(graft["cost"], 40)
        self.assertEqual(graft["habitat"], "desert wash")
        self.play("switch steward")
        before = self.game.seed.motes
        self.assertIn("75 motes", self.play("graft Last Word"))
        self.assertEqual(self.game.seed.motes, before)

    def test_old_world_feed_gold_cocoon_ending(self):
        with patch.object(save, "_add_zones"):
            self.start()
        old = self.game.state["zone_artifacts"].copy()
        self.assertNotIn("last_word", old)
        self.reload()
        choices = self.game.state["zone_artifacts"]
        self.assertEqual(choices["last_word"], "last_word_tin")
        for zone, artifact in old.items():
            self.assertEqual(choices[zone], artifact)
        self.retrieve("whisper gold cocoon")
        self.assertIn("small voice", self.decide("feed", "fed", 7, []))
        self.assertIsNone(self.game.artifacts_db["last_word_tin"]["location"])
