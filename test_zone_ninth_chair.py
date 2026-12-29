import io
import random
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from engine import parser, save
from main import Game
from test_first_rooms import bring_into_view


BOAT = "ninth_chair_sauce_boat"
QUEST = "zone:ninth_chair"


class NinthChairTrips(unittest.TestCase):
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

    def cook(self, spoon="one beat"):
        bring_into_view(self.game, "ninth_chair")
        self.assertIn("ninth chair", self.play("seek"))
        self.assertNotIn("a supper for one more", self.play("quests"))
        self.assertIn("brown rings", self.play("seek Ninth Chair"))
        self.assertEqual(self.game.current_room().id, "ninth_chair_sink")
        self.assertIn("gray lump", self.play("read open note"))
        self.assertIn("blue onions", self.play("look in saucer"))
        self.assertIn("words round the edge", self.play("look at town stone"))
        self.assertIn("called me in to supper", self.play("read edge"))
        self.assertIn("stone", self.play("look at gray lump"))
        self.assertIn("dent", self.play("look at stone"))
        self.assertIn("one town at a time", self.play("read list"))
        self.assertIn("red string", self.play("look at spoon"))
        self.assertIn("brass tag", self.play("look at red string"))
        self.assertIn("return with the pan", self.play("read brass tag"))
        self.assertIn("to be kind", self.play("scrape pan"))
        self.assertIn("leaks", self.play("hint"))
        self.play("pour water into jug")
        self.assertNotIn(QUEST, self.game.state.get("quests", {}))
        self.assertIn("brown rings", self.play("look"))
        self.assertIn("half the broth", self.play("pour water into the pan"))
        self.assertIn("one town at a time", self.play("read note"))
        self.assertIn("nine bits", self.play("look tag"))
        self.assertIn(QUEST, self.game.state["quests"])
        self.assertIn("lift the roast", self.play("quests"))
        self.assertIn("handprints", self.play("east"))
        self.assertIn("middle spoon", self.play("south"))
        self.assertIn("all three with one finger", self.play("look"))
        self.assertIn("whole fall", self.play("look apples"))
        self.assertIn("carried the cider", self.play("look"))
        self.assertIn("cold stone", self.play("north"))
        self.assertIn("ride on a fork", self.play("north/east"))
        self.assertEqual(self.game.current_room().id, "ninth_chair_slab")
        self.assertIn("hard cider", self.play("west"))
        self.assertIn("fizz", self.play("pour water"))
        self.assertIn("wet roar", self.play("deglaze with cider"))
        self.assertIn("flat nose", self.play("look under rail"))
        self.reload()
        self.assertIn("one beat", self.play("look"))
        self.assertIn("wets his knee", self.play("test spoon"))
        self.assertIn("thin, thick, sticky", self.play("look spoons"))
        self.assertIn("your cuff", self.play("look thin"))
        self.assertIn("little roads", self.play("look thick"))
        self.assertIn("spoon comes too", self.play("look sticky"))
        self.assertIn("wets his knee", self.play("taste thick"))
        self.assertIn("takes the crust off", self.play("thickest one"))
        self.assertIn("wets his knee", self.play("thin one"))
        self.assertIn("one beat", self.play("look"))
        self.assertIn("wets his knee", self.play("one"))
        self.assertIn("you nod", self.play(spoon))
        self.assertIn("six cold pats", self.play("east"))
        self.assertIn("yellow eye", self.play("melt butter"))
        self.assertIn("grip on the hem", self.play("look cloth"))
        self.assertIn("ninth has a bell", self.play("look under cloth"))
        self.assertIn("ride on a fork", self.play("east"))
        self.assertIn("take the sauce boat", self.play("whisk in the butter"))
        self.assertEqual(self.game.current_room().id, "ninth_chair_slab")
        self.assertIn("brass tag", self.play("look"))
        self.assertIn("round the world", self.play("look tag"))
        self.assertIn("complete", self.play("quests"))
        supper = self.play("east")
        self.assertIn("first helping", supper)
        self.assertIn("you sit down beside him", supper)
        self.assertIn("halfway to yours", self.play("look rung"))
        self.assertIn("open the book flat", self.play("look at the last page"))
        self.assertIn("the apple", self.play("look at my thumb"))
        self.assertIn("a little sock", self.play("look bell"))
        self.assertIn("two front teeth", self.play("look at the hole in the bread"))
        self.assertEqual(self.game.current_room().id, "ninth_chair_table")

    def bring_home(self):
        self.assertIn("felt socks", self.play("west/look under the white cloth"))
        self.assertIn("wide rung", self.play("east"))
        for command in ("map", "map Ninth Chair", "map all"):
            self.assertIn("ninth chair", self.play(command))
        description = self.play("look Sauce Boat")
        self.assertIn("two portions", description)
        self.assertIn("6 motes", description)
        self.play("take Sauce Boat")
        self.reload()
        self.assertIn(BOAT, self.game.explorer.inventory)
        self.play("west/south/west/seek home")
        self.assertEqual(self.game.current_room().id, "skerry_landing")

    def decide(self, choice):
        before = self.game.seed.total_motes_fed
        food = self.game.current_room().items.count("preserved_food")
        self.play(choice + " Sauce Boat")
        self.reload()
        for command in ("look", choice + " Sauce Boat", "feed Sauce Boat", "keep Sauce Boat"):
            self.play(command)
            self.assertNotIn(BOAT, self.game.explorer.inventory)
            self.assertEqual(self.game.state["artifacts_status"][BOAT],
                             "kept" if choice == "keep" else "fed")
            self.assertEqual(self.game.seed.total_motes_fed - before,
                             6 if choice == "feed" else 0)
            self.assertEqual(self.game.current_room().items.count("preserved_food") - food,
                             2 if choice == "keep" else 0)
            self.assertEqual(self.game.state["zones_cleared"], 1)

    def test_fresh_world_keep(self):
        self.start()
        self.reload()
        self.cook("thick one")
        self.bring_home()
        self.decide("keep")

    def test_old_world_feed(self):
        with patch.object(save, "_add_zones"):
            self.start()
        old = self.game.state["zone_artifacts"].copy()
        self.assertNotIn("ninth_chair", old)
        self.reload()
        self.assertEqual(self.game.state["zone_artifacts"]["ninth_chair"], BOAT)
        self.cook()
        self.bring_home()
        self.decide("feed")
        self.assertIsNone(self.game.artifacts_db[BOAT]["location"])
        for zone, artifact in old.items():
            self.assertEqual(self.game.state["zone_artifacts"][zone], artifact)
