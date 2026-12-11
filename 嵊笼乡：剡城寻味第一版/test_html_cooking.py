"""Desktop HTML result/saving contract. Run: python -m unittest test_html_cooking."""
import copy
import unittest
from types import SimpleNamespace

from chapter1_cooking import fresh_metrics
from html_cooking import build_html_cooking_class, merge_material


class BaseCooking:
    def __init__(self, app, node):
        self.app, self.node = app, node
        self.step = node['game_config']['step']
        self.metrics = app.state.setdefault('craft_metrics', fresh_metrics())
        self.done = self.result_ready = self.replay = False
        self.result_quality = ''

    def _remember_culture(self):
        self.metrics['cultureSeen'].append(self.step)

    def _persist(self):
        self.app.native_persisted = True


HtmlCooking = build_html_cooking_class(BaseCooking)


class HtmlCookingContractTests(unittest.TestCase):
    def test_pleating_preserves_the_actual_wrapper_damage(self):
        metrics = fresh_metrics()
        edge = [.15] + [.53] * 7
        holes = [{'angle': .7, 'size': .08, 'patched': False}]
        merge_material(metrics, 'wrapper', {'wrapperEdge': edge, 'wrapperHoles': holes})
        merge_material(metrics, 'pleat', {
            'pleatClosed': [1] * 22, 'pleatEvenness': .85, 'seal': 1,
            'wrapperEdge': [.5] * 8, 'wrapperHoles': [],
        })
        self.assertEqual(metrics['hero']['wrapperEdge'], edge)
        self.assertEqual(metrics['hero']['wrapperHoles'], holes)

    def test_snapshot_replaces_own_events_and_retains_other_steps(self):
        metrics = fresh_metrics()
        metrics['events'] = [{'step': 'knead', 'type': 'tooWet', 'corrected': True}]
        data = {'soyDose': .48, 'wineDose': .48, 'fillingBind': 1,
                'events': [{'type': 'soyOver', 'resolved': True}]}
        merge_material(metrics, 'filling', data)
        merge_material(metrics, 'filling', data)
        self.assertEqual(len(metrics['events']), 2)
        self.assertTrue(metrics['events'][1]['corrected'])
        data['events'][0]['resolved'] = False
        self.assertTrue(metrics['events'][1]['resolved'])

    def test_completion_rewards_once_and_saves_before_story_handoff(self):
        calls = []
        app = SimpleNamespace(state={}, apply_minigame_result=lambda *a, **k: calls.append(a))
        node = {'game_config': {'step': 'knead'}, 'next': 'fallback',
                'quality_routes': {'惊艳': {'next': 'excellent'}}}
        game = HtmlCooking(app, node)
        payload = {'quality': '惊艳', 'metrics': {'knead': {
            'doughBalance': 0, 'doughSmooth': 1, 'kneadPressCount': 3,
            'kneadPressQ': [1, 1, 1], 'events': []}}}
        game._complete_html(payload)
        saved = copy.deepcopy(app.state['craft_metrics'])
        game._complete_html(payload)
        self.assertEqual(len(calls), 1)
        self.assertEqual(game.result_next, 'excellent')
        self.assertTrue(saved['steps']['knead']['complete'])
        self.assertEqual(saved['steps']['knead']['html']['kneadPressCount'], 3)
        self.assertEqual(saved['batch']['doughSmooth'], 1)
        self.assertEqual(len(saved['buns']), 6)

    def test_unfinished_html_progress_is_available_to_the_next_mount(self):
        saved = fresh_metrics()
        raw = {'wrapperSectors': [True, True] + [False] * 6,
               'wrapperEdge': [.53, .53] + [1] * 6, 'rollCount': 2}
        saved['steps']['wrapper'] = {'complete': False, 'html': raw}
        app = SimpleNamespace(state={'craft_metrics': saved})
        game = HtmlCooking(app, {'game_config': {'step': 'wrapper'}})
        game._persist()
        again = HtmlCooking(app, {'game_config': {'step': 'wrapper'}})
        self.assertEqual(again.html_raw, raw)

    def test_wrapper_patch_completes_and_survives_story_handoff(self):
        calls = []
        app = SimpleNamespace(state={}, apply_minigame_result=lambda *a, **k: calls.append(a))
        node = {'game_config': {'step': 'wrapper'}, 'next': 'fallback',
                'quality_routes': {'惊艳': {'next': 's3_good'}}}
        game = HtmlCooking(app, node)
        raw = {'version': 3, 'wrapperCenter': 1, 'wrapperEdge': [.532, .5] + [.532] * 6,
               'wrapperHoles': [{'index': 1, 'angle': 2.356, 'size': .065, 'patched': True}],
               'wrapperSectors': [True] * 8, 'rollCount': 8, 'torn': False,
               'events': [{'type': 'wrapperHole', 'index': 1, 'corrected': True}]}
        game._complete_html({'quality': '惊艳', 'metrics': raw})
        game._complete_html({'quality': '惊艳', 'metrics': raw})
        saved = app.state['craft_metrics']
        self.assertEqual(game.result_next, 's3_good')
        self.assertEqual(len(calls), 1)
        self.assertEqual(saved['hero']['wrapperEdge'], raw['wrapperEdge'])
        self.assertTrue(saved['hero']['wrapperHoles'][0]['patched'])
        self.assertTrue(saved['events'][0]['corrected'])
        self.assertEqual(saved['steps']['wrapper']['html']['rollCount'], 8)
        self.assertTrue(saved['steps']['wrapper']['complete'])


if __name__ == '__main__':
    unittest.main()
