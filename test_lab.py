import unittest
from simulate import load, route


class RoutingTests(unittest.TestCase):
    def setUp(self):
        self.graph, self.lans = load()

    def test_direct(self):
        self.assertEqual(route(self.graph, self.lans, 'R1', 'R2'), (['R1', 'R2'], 11))

    def test_backup(self):
        self.assertEqual(route(self.graph, self.lans, 'R1', 'R2', [('R2','R1')]),
                         (['R1', 'R3', 'R2'], 41))

    def test_isolation(self):
        self.assertIsNone(route(self.graph, self.lans, 'R1', 'R2',
                                [('R1','R2'), ('R3','R1')]))

    def test_cost_change(self):
        self.graph['R1']['R2'] = 60
        self.assertEqual(route(self.graph, self.lans, 'R1', 'R2')[1], 41)
