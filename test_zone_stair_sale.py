"""Stair Sale through typed commands and temporary saves."""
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


YARD = "stair_sale_sunday_yard"


class StairSaleTrips(unittest.TestCase):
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

    def retrieve(self, count="hold up three fingers"):
        bring_into_view(self.game, "stair_sale")
        self.assertIn("stair sale", self.play("seek"))
        self.assertNotIn("how much sunday", self.play("quests"))
        fare = self.game.seed.motes
        self.assertIn("knuckle", self.play("seek stair sale"))
        self.assertEqual(self.game.seed.motes, fare - 1)
        self.assertEqual(self.game.current_room().id, "stair_sale_mat")
        self.assertIn("pink spot", self.play("look through glass"))
        self.assertIn("knee height", self.play("look"))
        # Check the free ride without a random growth spurt at dawn.
        with patch.dict(self.game.events_db, steward_events=[]):
            self.play("seek home")
        self.assertEqual(self.game.current_room().id, "skerry_landing")
        self.assertEqual(self.game.seed.motes, fare - 1)
        self.assertIn("knuckle", self.play("seek stair sale"))
        self.assertIn("one ear", self.play("wave back"))
        self.assertIn("somebody home", self.play("quests"))
        self.assertIn("up one stair", self.play("knock back"))
        self.assertIn("much deeper", self.play("look bag"))
        self.assertIn("two small prints", self.play("ih print"))
        self.reload()
        self.assertNotIn("one knuckle knocks", self.play("look"))
        self.assertIn("tips meet", self.play("look through glass"))
        self.assertIn("three brass hooks", self.play("north"))
        self.assertIn("wet thumb", self.play("look at the low hook"))
        self.assertIn("tufts bow", self.play("look bag"))
        self.assertIn("brim", self.play("lift middle hook"))
        self.assertIn("brim", self.play("try middle hook"))
        self.assertIn("which hook", self.play("quests"))
        door = self.play("west")
        self.assertIn("corner to corner", self.play("look in school bag"))
        self.assertIn("three glass marbles", self.play("look floor"))
        self.assertIn("a little lower", door)
        self.assertLess(door.index("slides loose"), door.index("bag hits"))
        self.assertIn("low hook lifts", self.play("east/lift the low hook"))
        self.assertIn("how many seats", self.play("quests"))
        self.reload()
        self.assertIn("how many seats", self.play("quests"))
        self.assertIn("four coats", self.play("north"))
        self.assertIn("saving that pea", self.play("sit in lap"))
        self.assertIn("flat pea", self.play("look in the lap"))
        self.assertIn("ticket sewn", self.play("look in sleeve"))
        self.assertIn("on the seam", self.play("look at sea"))
        self.assertIn("saving that pea", self.play("say four seats"))
        self.assertIn("saving that pea", self.play("show her four fingers"))
        self.assertIn("three pairs", self.play("east"))
        self.assertIn("three men sit", self.play("west/" + count))
        self.assertIn("at what sound", self.play("quests"))
        self.play("north")
        self.assertIn("six knees", self.play("west"))
        self.assertEqual(self.game.current_room().id, "stair_sale_counter")
        self.assertIn("a brass rule", self.play("look counter"))
        self.assertIn("two left hands", self.play("look hands"))
        self.assertEqual(self.play("read card").count("meanwhile"), 2)
        self.assertIn("better grip", self.play("read next card"))
        sounds = self.play("listen")
        self.assertLess(sounds.index("scrape"), sounds.index("click"))
        self.assertLess(sounds.index("click"), sounds.index("thump"))
        self.assertIn("pants button", self.play("when the bag hits the floor"))
        self.play("say when the key falls")
        self.assertIn("at what sound", self.play("quests"))
        self.assertIn("six knees", self.play("west"))
        self.assertIn("instant of slack", self.play("hint"))
        self.assertIn("goes slack", self.play("look at the wool"))
        cut = self.play("say when the key turns")
        self.assertIn("she snips", cut)
        self.assertIn("sunday yard rolls", cut)
        self.assertIn("back at the foot", self.play("read card"))
        self.assertIn("better grip", self.play("read next card"))
        self.assertIn("shy shoe", self.play("look"))
        self.assertIn("complete", self.play("quests"))
        self.assertIn("a little late", self.play("west"))
        self.assertEqual(self.game.current_room().id, "stair_sale_parlor")
        for command in ("map", "map stair sale", "map all"):
            self.assertIn("stair sale", self.play(command))
        self.reload()
        self.assertIn("dish of milk", self.play("east/look"))
        self.assertNotIn("a little late", self.play("west"))
        description = self.play("look Sunday Yard")
        self.assertIn("two pieces of torn fabric", description)
        self.assertIn("6 motes", description)
        self.play("take Sunday Yard")
        self.reload()
        self.assertIn(YARD, self.game.explorer.inventory)
        self.play("east/south/south/south/seek home")
        self.assertEqual(self.game.current_room().id, "skerry_landing")

    def decide(self, choice, status, supplies, motes):
        before = Counter(self.game.current_room().items)
        total = self.game.seed.total_motes_fed
        result = self.play(choice + " Sunday Yard")
        self.assertIn("sickbed" if choice == "keep" else "coat pocket", result)
        self.reload()
        for command in ("", "keep Sunday Yard", "feed Sunday Yard"):
            if command:
                self.play(command)
            self.assertEqual(self.game.state["artifacts_status"][YARD], status)
            self.assertNotIn(YARD, self.game.explorer.inventory)
            self.assertEqual(Counter(self.game.current_room().items), before + supplies)
            self.assertEqual(self.game.seed.total_motes_fed, total + motes)
            self.assertEqual(self.game.state["zones_cleared"], 1)

    def test_keep_fresh_world(self):
        self.start()
        self.retrieve()
        self.decide("keep", "kept", Counter(torn_fabric=2, rope=1), 0)

    def test_feed_old_world(self):
        with patch.object(save, "_add_zones"):
            self.start()
        old = self.game.state["zone_artifacts"].copy()
        self.assertNotIn("stair_sale", old)
        self.reload()
        choices = self.game.state["zone_artifacts"]
        self.assertEqual(choices["stair_sale"], YARD)
        for zone, artifact in old.items():
            self.assertEqual(choices[zone], artifact)
        self.retrieve("three coats")
        self.decide("feed", "fed", Counter(), 6)
        self.assertIsNone(self.game.artifacts_db[YARD]["location"])
