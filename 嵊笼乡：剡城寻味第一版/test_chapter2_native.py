"""Run with python -m unittest test_chapter2_native. Real Tk canvas and isolated saves."""
import copy
import json
import os
from pathlib import Path
import tempfile
import tkinter as tk
import unittest
from unittest.mock import patch

from engine import GameApp, DEFAULT_STATE, IngredientMatchMiniGame
from chapter2_content import STORY


class NativeChapter2Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.env = patch.dict(os.environ, {'SLX_DISABLE_WEBVIEW2': '1'})
        cls.env.start()
        cls.temp = tempfile.TemporaryDirectory(prefix='slx-native-test-')
        cls.root = tk.Tk()
        cls.app = GameApp(cls.root, Path(__file__).parent, Path(cls.temp.name))
        cls.root.attributes('-fullscreen', False)
        cls.root.geometry('960x540')
        if cls.app.pet:
            cls.app.pet.shutdown()

    @classmethod
    def tearDownClass(cls):
        cls.app.on_close()
        cls.env.stop()
        cls.temp.cleanup()

    def setUp(self):
        self.app._clear_play_session()
        self.app.state = copy.deepcopy(DEFAULT_STATE)

    def goto(self, node):
        self.app.goto(node)
        self.root.update()
        return self.app.mini_game

    def resume(self):
        self.app._clear_play_session()
        self.app.state = self.app.save_manager.load('auto')['state']
        return self.goto(self.app.state['node'])

    def test_matching_restores_deck_pairs_and_quality(self):
        game = self.goto('z2_2B_game')
        self.assertFalse(game.html_enabled)
        for round_index in range(3):
            p = game.progress
            for name in IngredientMatchMiniGame.STAGE_PAIRS[round_index]:
                pair = [i for i, card in enumerate(p['cards']) if card == name]
                for i in pair:
                    game.flip(i)
            before = copy.deepcopy(p)
            game = self.resume()
            self.assertEqual(game.progress, before)
            game.next_round()
        game.complete('惊艳')
        self.assertEqual(self.app.current_node_id, 'z2_2B_001')
        self.assertEqual(self.app.state['minigame_results']['chapter2_food_match']['quality'], '惊艳')

    def test_rubbing_has_real_strokes_and_restores_before_peel(self):
        game = self.goto('z2_hide_game')
        game.action()
        game.rub(320, 230, 0)
        game = self.resume()
        self.assertEqual(game.progress['rubbed'], [0])
        self.assertEqual(game.progress['strokes'], [[320, 230]])
        for _ in range(14):
            game.action()
        self.assertEqual(len(game.progress['rubbed']), 15)
        self.assertGreater(len(game.progress['strokes']), 100)
        game.prepare_peel()
        game.action()
        game.complete('惊艳')
        self.assertEqual(self.app.current_node_id, 'z2_hide_002')

    def test_confrontations_preview_retry_and_all_accepted_routes(self):
        for node_id in ('z2_2E_round1', 'z2_2E_round2', 'z2_2E_round3'):
            game = self.goto(node_id)
            node = STORY[node_id]
            wrong = next(i for i, item in enumerate(node['evidence']) if item['id'] not in [node['correct_evidence']] + node.get('acceptable_evidence', []))
            game.select(wrong)
            self.assertEqual(self.app.current_node_id, node_id)
            game.present()
            game = self.resume()
            self.assertEqual(self.app.state['confrontation_misses'][node_id], 1)
            self.assertTrue(game.progress['tried'])
            for _ in range(2):
                game.select(wrong)
                game.present()
            self.assertEqual(self.app.current_node_id, node['fail_next'])
            game = self.goto(node_id)
            right = next(i for i, item in enumerate(node['evidence']) if item['id'] == node['correct_evidence'])
            game.select(right)
            game.present()
            self.assertEqual(self.app.current_node_id, node['success_next'])

    def test_export_preserves_every_node_route_and_evidence(self):
        web = json.loads((Path(__file__).parents[1] / 'docs/data/chapter2.json').read_text(encoding='utf-8'))['nodes']
        for node_id, node in STORY.items():
            for key in ('gameplay', 'next', 'success_next', 'fail_next', 'correct_evidence', 'acceptable_evidence', 'evidence', 'quality_routes', 'game_config'):
                self.assertEqual(web[node_id].get(key), node.get(key), (node_id, key))


if __name__ == '__main__':
    unittest.main()
