"""Whisper Cliff through typed commands and temporary save slots."""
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


ZONE = "whisper_cliff"
COAT = "whisper_cliff_word_coat"
QUEST = "zone:whisper_cliff"


class WhisperCliffTests(unittest.TestCase):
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
        bring_into_view(self.game, "whisper_cliff")
        self.assertIn("whisper cliff", self.play("seek"))
        graft = self.game.state["zones"][ZONE]["graft"]
        self.assertEqual(graft["cost"], 40)
        self.assertEqual(graft["habitat"], "sea cliff")
        self.assertIn("stone hums", self.play("seek Whisper Cliff"))
        self.assertIn("hear the birds", self.play("look birds"))
        self.assertIn("fat end first", self.play("look feather"))
        self.assertIn("back it comes", self.play("blow on feather"))
        self.assertIn("you both sneeze", self.play("listen"))
        self.assertIn("against your teeth", self.play("look feather"))
        self.assertIn("speck of blue", self.play("look feather"))
        self.assertIn("stone hums", self.play("look"))
        self.assertIn("bare heels", self.play("west"))
        self.assertIn("top step", self.play("east"))
        self.assertIn("ten bare toes", self.play("east"))
        self.assertIn("the other sleeve", self.play("quests"))
        self.assertIn("both sleeves", self.play("read folded note"))
        self.assertIn("sewn", self.play("look scales"))
        self.assertIn("whole cliff says oh", self.play("whisper"))
        self.play("walk backwards sideways")
        self.assertIn("egg on every step", self.play("look"))
        self.assertIn("plank", self.play("hint"))
        self.assertIn("hollow of your knee", self.play("walk backwards"))
        self.assertEqual(self.game.current_room().id, "whisper_cliff_stair")
        self.assertIn(QUEST, self.game.state["quests"])
        self.assertNotIn("ten bare toes", self.play("look"))
        self.assertIn("blue chalk", self.play("south"))
        self.assertIn("painted elbow", self.play("south"))
        self.reload()
        self.assertIn("loose strand", self.play("quests"))
        self.assertIn("bent arm", self.play("look spool"))
        self.assertIn("wedge of daylight", self.play("look under spool"))
        self.assertIn("thin one", self.play("look beneath the spool"))
        self.assertIn("six little kinks", self.play("look inside cuff"))
        self.assertIn("tea", self.play("look green thread"))
        self.assertIn("brown leaf", self.play("look tea"))
        self.assertIn("bread", self.play("look strand"))
        self.assertIn("still soft", self.play("look crumb"))
        self.assertIn("white mittens", self.play("wind on spool"))
        self.assertIn("thumb and under", self.play("wind thread from thumb to elbow and back"))
        self.assertIn("evening", self.play("look thread"))
        self.assertIn("bare wrists", self.play("west"))
        self.assertIn("doorstep", self.play("north"))
        self.assertEqual(self.game.current_room().id, "whisper_cliff_beach")
        self.assertIn("her ear", self.play("flap arms"))
        self.assertIn("as far as her ear", self.play("join cuffs"))
        self.assertIn("white armpits", self.play("look blue bird"))
        self.assertIn("a parting", self.play("look sea"))
        self.assertIn("palms", self.play("look seal skin"))
        self.play("spread arms sideways tomorrow")
        self.assertIn("doorstep", self.play("north"))
        result = self.play("spread arms")
        self.assertIn("stay right where", result)
        self.assertIn("word coat", result)
        shore = self.play("look")
        self.assertIn("twelve heads", shore)
        self.assertIn("tuft of silver fur", shore)
        self.assertNotIn("dry seal skin", shore)
        self.assertIn("for the road", self.play("look seal skin"))
        self.assertIn("complete", self.play("quests"))
        self.reload()
        self.assertIn("warm chins", self.play("north"))
        self.assertEqual(self.game.current_room().id, "whisper_cliff_mending")
        self.assertIn("handle of a blue cup", self.play("look at the bread string"))
        self.assertIn("a little bill", self.play("look bird"))
        self.assertIn("the first inch", self.play("look green thread"))
        for command in ("map", "map Whisper Cliff", "map all"):
            self.assertIn("whisper cliff", self.play(command))
        self.assertIn("twelve heads", self.play("south"))
        self.assertNotIn("warm chins", self.play("north"))
        description = self.play("look Word Coat")
        self.assertIn("healing roll", description)
        self.assertIn("8 motes", description)
        self.play("take Word Coat")
        self.reload()
        self.assertIn(COAT, self.game.explorer.inventory)
        self.play("south")
        self.assertIn("a parting", self.play("look sea"))
        self.play("east")
        self.assertIn("farther under", self.play("look under the spool"))
        self.assertIn("being evening", self.play("look beneath spool"))
        self.assertIn("being evening", self.play("look spool"))
        self.play("north/north/west")
        self.assertIn("wrong ear", self.play("look feather"))
        self.play("seek home")
        self.assertEqual(self.game.current_room().id, "skerry_landing")

    def decide(self, choice, status, reward):
        before = self.game.seed.total_motes_fed
        result = self.play(choice + " Word Coat")
        self.assertIn("night's sleep" if status == "kept" else "own names", result)
        self.reload()
        self.play("keep Word Coat/feed Word Coat/keep Word Coat/feed Word Coat")
        self.assertEqual(self.game.seed.total_motes_fed, before + reward)
        self.assertEqual(self.game.state["artifacts_status"][COAT], status)
        self.assertEqual(self.game.state["zones_cleared"], 1)
        self.assertNotIn(COAT, self.game.explorer.inventory)

    def test_keep(self):
        self.start()
        self.retrieve()
        self.decide("keep", "kept", 0)
        self.assertIn("warm hand", zones.use_bonus(self.game.state, "heal").lower())
        self.reload()
        self.assertIsNone(zones.use_bonus(self.game.state, "heal"))
        self.play("switch steward")
        before = self.game.seed.motes
        self.assertIn("75 motes", self.play("graft Whisper Cliff"))
        self.assertEqual(self.game.seed.motes, before)

    def test_feed_old_world(self):
        with patch.object(save, "_add_zones"):
            self.start()
        old = self.game.state["zone_artifacts"].copy()
        self.assertNotIn(ZONE, old)
        self.reload()
        self.assertEqual(self.game.state["zone_artifacts"][ZONE], COAT)
        for zone, choice in old.items():
            self.assertEqual(self.game.state["zone_artifacts"][zone], choice)
        self.retrieve()
        self.decide("feed", "fed", 8)
        self.assertIsNone(zones.use_bonus(self.game.state, "heal"))
        self.assertIsNone(self.game.artifacts_db[COAT]["location"])
