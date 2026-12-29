"""Atlas Tide through the command parser and temporary save slots."""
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


CLIP = "atlas_tide_cape_clip"
QUEST = "zone:atlas_tide"


class AtlasTideTrips(unittest.TestCase):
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

    def expedition(self, turn="turn atlas upside down"):
        bring_into_view(self.game, "atlas_tide")
        self.assertIn("atlas tide", self.play("seek"))
        self.assertNotIn("all hands", self.play("quests"))
        fare = self.game.seed.motes
        self.play("seek atlas tide")
        self.assertEqual(self.game.seed.motes, fare - 1)
        self.assertEqual(self.game.current_room().id, "atlas_tide_steps")
        self.assertIn("resin", self.play("look resin"))
        self.assertIn("a wooden peg stands open", self.play("look in resin"))
        self.assertIn("six little feet", self.play("look at the fly"))
        self.assertIn("halfway across", self.play("look atlas"))
        self.assertIn("head of hair", self.play("look ferry"))
        # Check the free ride without a random growth spurt at dawn.
        with patch.dict(self.game.events_db, steward_events=[]):
            self.play("seek home")
        self.assertEqual(self.game.current_room().id, "skerry_landing")
        self.assertEqual(self.game.seed.motes, fare - 1)
        self.play("seek atlas tide/take resin")
        self.assertIn("resin", self.game.explorer.inventory)
        self.assertIn("gold thread", self.play("look"))
        self.play("north")
        self.assertIn("one wing free", self.play("look at fly"))
        self.assertIn("heavy spoke", self.play("look wheel"))
        self.assertIn("one knee", self.play("move weight to gull"))
        self.assertIn("gauge", self.play("hint"))
        self.assertIn("eel swims", self.play("west"))
        self.play("east/slide weight to seal")
        self.assertNotIn(QUEST, self.game.state.get("quests", {}))
        self.assertIn("iron weight", self.play("look"))
        self.assertIn("boat lifts free", self.play("slide weight to eel"))
        self.assertIn("as long as she holds", self.play("look whale"))
        self.assertIn("girl has gone", self.play("read small print"))
        self.assertIn("what wind", self.play("quests"))
        self.reload()
        self.assertIn("what wind", self.play("quests"))
        self.assertIn("little shirt", self.play("east"))
        self.assertIn("sewn shut", self.play("look shirt"))
        self.assertIn("red flag", self.play("kiss sail"))
        self.assertIn("throws out both arms", self.play("blow on shirt"))
        self.play("north")
        self.assertIn("stiff page", self.play("north"))
        self.assertEqual(self.game.current_room().id, "atlas_tide_press")
        self.assertIn("map of the shop", self.play("look under dial"))
        self.assertIn("put his pot down", self.play("look hands"))
        self.assertIn("two thumbs kiss", self.play("look cook"))
        self.assertIn("pin bites", self.play("turn atlas"))
        self.assertIn("knuckle", self.play("pull pin"))
        self.assertIn("knuckle", self.play("set dial to eight"))
        self.assertIn("how many hands", self.play("quests"))
        self.assertIn("catch flies out", self.play("set dial to sixteen"))
        self.assertIn("hat has come off", self.play("west"))
        self.assertIn("very small book", self.play("look in pocket"))
        self.assertIn("right shoe", self.play("read pocket atlas"))
        self.play("take torn fabric")
        self.assertIn("torn_fabric", self.game.explorer.inventory)
        self.play("east")
        self.assertIn("half a turn", self.play("look rim"))
        self.assertIn("going the other way", self.play("look under the brass rail"))
        self.assertIn("tower of men", self.play("turn page"))
        self.assertIn("stiff page", self.play("north"))
        turned = self.play(turn)
        self.assertIn("all eight men lean", turned)
        self.assertIn("page turns", turned)
        self.assertIn("thin blue tide", self.play("look"))
        journal = self.play("quests")
        self.assertIn("all hands", journal)
        self.assertIn("complete", journal)
        self.assertIn("two pegs", self.play("north"))
        self.assertIn("a wet nose print", self.play("look cut"))
        self.assertEqual(self.game.current_room().id, "atlas_tide_cape")
        for command in ("map", "map atlas tide", "map all"):
            self.assertIn("atlas tide", self.play(command))
        self.play("south/west/south/south/seek home")
        self.assertEqual(self.game.current_room().id, "skerry_landing")
        self.play("seek atlas tide/north/north/east/north")
        self.assertEqual(self.game.current_room().id, "atlas_tide_cape")
        self.assertIn("7 motes", self.play("look Cape Clip"))
        self.play("take Cape Clip")
        self.reload()
        self.assertIn(CLIP, self.game.explorer.inventory)
        self.assertIn("a wet nose print", self.play("look over edge"))
        self.play("south/south/west/south/seek home")
        self.assertEqual(self.game.current_room().id, "skerry_landing")

    def decide(self, choice, status, reward):
        before = self.game.seed.total_motes_fed
        self.play(choice + " Cape Clip")
        self.assertEqual(self.game.state["artifacts_status"][CLIP], status)
        self.reload()
        self.play("keep Cape Clip/feed Cape Clip")
        self.assertEqual(self.game.state["artifacts_status"][CLIP], status)
        self.assertEqual(self.game.seed.total_motes_fed, before + reward)
        self.assertEqual(self.game.state["zones_cleared"], 1)
        self.assertNotIn(CLIP, self.game.explorer.inventory)
        self.assertIsNone(self.game.artifacts_db[CLIP]["location"])

    def test_fresh_world_keep(self):
        self.start()
        self.expedition("stand book on edge")
        self.decide("keep", "kept", 0)
        self.assertIn("cape clip", zones.use_bonus(self.game.state, "upgrade").lower())
        self.reload()
        self.assertIsNone(zones.use_bonus(self.game.state, "upgrade"))

    def test_old_world_feed(self):
        with patch.object(save, "_add_zones"):
            self.start()
        old = self.game.state["zone_artifacts"].copy()
        self.assertNotIn("atlas_tide", old)
        self.reload()
        choices = self.game.state["zone_artifacts"]
        self.assertEqual(choices["atlas_tide"], CLIP)
        for zone, artifact in old.items():
            self.assertEqual(choices[zone], artifact)
        self.expedition()
        self.decide("feed", "fed", 7)
        self.assertIsNone(zones.use_bonus(self.game.state, "upgrade"))
