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


BLOCK = "town_cut_proof_block"


class TownCutTrips(unittest.TestCase):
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

    def cut_spade(self, first_move):
        bring_into_view(self.game, "town_cut")
        self.assertIn("town cut", self.play("seek"))
        self.assertIn("frame without a door", self.play("seek Town Cut"))
        self.assertIn("loaf of bread", self.play("look umbrella"))
        self.assertIn("little shiver", self.play("blow on roof"))
        self.assertIn("whole street", self.play("look drop"))
        self.reload()
        self.assertIn("cutting bench", self.play(first_move))
        self.assertIn("part of him gets wet", self.play("look umbrella"))
        self.assertIn("next sheet down", self.play("look through hole"))
        self.assertIn("white root", self.play("north"))
        self.assertEqual(self.game.current_room().id, "town_cut_steps")
        self.assertIn("six cuts", self.play("south"))
        self.assertIn("five days farther", self.play("look sky"))
        self.assertIn("steel gouge", self.play("east"))
        self.assertIn("black spade", self.play("quests"))
        self.assertIn("little ditch", self.play("look at trial cut"))
        self.assertIn("ring of white", self.play("look at wet print"))
        self.assertIn("folded note", self.play("look at elbow"))
        self.assertIn("two rows", self.play("read folded note"))
        self.assertIn("six little yards", self.play("look at sketch"))
        self.assertIn("bean vine", self.play("look at fences"))
        self.assertIn("stump", self.play("look at white spot"))
        self.assertIn("two leaves", self.play("look at stump"))
        self.assertIn("vest pocket", self.play("cut inside the line"))
        self.play("cut around button")
        self.assertIn("black spade", self.play("quests"))
        self.assertIn("kiss the paper", self.play("hint"))
        self.assertIn("stands proud", self.play("cut around the spade"))
        self.assertIn("by way of your sleeve", self.play("look elbow"))
        self.assertIn("like a shell", self.play("look cut"))
        self.assertIn("zone:town_cut", self.game.state["quests"])
        self.reload()
        self.assertIn("which side", self.play("quests"))

    def print_map(self, rail):
        self.assertIn("two slots", self.play("north"))
        self.assertIn("changed sides", self.play("look at first print"))
        self.assertIn("rail on your right", self.play("east"))
        self.assertIn("thumbnail", self.play("look rail"))
        self.assertIn("both readers", self.play("north"))
        self.play("south/west")
        self.assertEqual(self.game.current_room().id, "town_cut_press")
        self.assertIn("snail", self.play("fit rail in right slot"))
        self.assertIn("long way down", self.play("put rail right"))
        self.assertIn("grain of light", self.play(rail))
        self.assertIn("fresh map", self.play("west"))
        self.assertIn("bald spot", self.play("buy map"))
        self.assertIn("spin on a finger", self.play("look at sheet"))
        self.assertIn("right way up", self.play("look at blue corner"))
        self.assertIn("tip of his nose", self.play("look in drop"))
        self.assertIn("under his chin", self.play("look at umbrella"))
        self.assertIn("six little empty gates", self.play("look through keyhole"))
        self.assertIn("bank of dirt", self.play("north"))
        self.assertIn("proof block", self.play("spin map"))
        self.assertIn("starts to ring", self.play("look radishes"))
        self.assertIn("empty frame", self.play("look"))
        self.assertIn("the opening", self.play("quests"))
        self.assertIn("complete", self.play("quests"))

    def retrieve(self, first_move, rail="fit rail in left slot"):
        self.cut_spade(first_move)
        self.print_map(rail)
        self.reload()
        climb = self.play("north")
        self.assertIn("iron bars", climb)
        self.assertIn("iron hoop", climb)
        self.assertIn("gets up and goes in", self.play("look girl"))
        self.assertIn("daisy", self.play("look house"))
        self.assertEqual(self.game.current_room().id, "town_cut_orchard")
        self.assertIn("town cut", self.play("map"))
        self.assertIn("empty frame", self.play("south"))
        self.assertNotIn("iron bars", self.play("north"))
        description = self.play("look Proof Block")
        self.assertIn("upgrade", description)
        self.assertIn("7 motes", description)
        self.play("take Proof Block")
        self.reload()
        self.assertIn(BLOCK, self.game.explorer.inventory)
        self.assertIn("radishes", self.play("south"))
        self.play("seek home")
        self.assertEqual(self.game.current_room().id, "skerry_landing")

    def decide(self, choice, status, reward, fragment):
        before = self.game.seed.total_motes_fed
        self.assertIn(fragment, self.play(choice + " Proof Block"))
        self.reload()
        self.play("keep Proof Block/feed Proof Block")
        self.assertEqual(self.game.seed.total_motes_fed, before + reward)
        self.assertEqual(self.game.state["artifacts_status"][BLOCK], status)
        self.assertNotIn(BLOCK, self.game.explorer.inventory)
        self.assertEqual(self.game.state["zones_cleared"], 1)

    def test_fresh_keep(self):
        self.start()
        self.retrieve("open umbrella")
        self.decide("keep", "kept", 0, "measuring for shelves")
        self.assertIn("proof block", zones.use_bonus(self.game.state, "upgrade").lower())
        self.reload()
        self.assertIsNone(zones.use_bonus(self.game.state, "upgrade"))

    def test_old_world_feed(self):
        with patch.object(save, "_add_zones"):
            self.start()
        old = self.game.state["zone_artifacts"].copy()
        self.assertNotIn("town_cut", old)
        self.reload()
        self.assertEqual(self.game.state["zone_artifacts"]["town_cut"], BLOCK)
        for zone, choice in old.items():
            self.assertEqual(self.game.state["zone_artifacts"][zone], choice)
        self.retrieve("tap roof", "put rail left")
        self.decide("feed", "fed", 7, "six yards full of sun")
        self.assertIsNone(self.game.artifacts_db[BLOCK]["location"])
        self.assertIsNone(zones.use_bonus(self.game.state, "upgrade"))
