"""Sanity checks:  python3 -m unittest discover simulation"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import benchmark  # noqa: E402
import config as C  # noqa: E402
import matcher  # noqa: E402
from policies import decide_ask, expected_costs, run_policy  # noqa: E402


class WorkedExample(unittest.TestCase):
    """Section IV-A: p = (0.7, 0.3), e = 0.05, k = 0, default weights."""

    def test_reversible_acts(self):
        e_act, e_ask = expected_costs(0.7, "reversible", 0, 0.05, C.DEFAULTS)
        self.assertAlmostEqual(e_act, 0.3)
        self.assertAlmostEqual(e_ask, 1.55)

    def test_irreversible_asks(self):
        e_act, e_ask = expected_costs(0.7, "irreversible", 0, 0.05, C.DEFAULTS)
        self.assertAlmostEqual(e_act, 3.0)
        self.assertAlmostEqual(e_ask, 2.0)
        cmd = {"candidates": ["a", "b"], "probs": [0.7, 0.3], "reversibility": "irreversible"}
        self.assertTrue(decide_ask("proposed", cmd, 0, 0.05, C.DEFAULTS, None))


class Matcher(unittest.TestCase):
    def test_typo_distance(self):
        self.assertEqual(matcher.edit_distance("login", "lgoin"), 1)
        self.assertTrue(matcher.word_matches("paymnt", "payment"))
        self.assertFalse(matcher.word_matches("bug", "bud"))

    def test_every_template_parses(self):
        for action, templates in matcher.TEMPLATES.items():
            target = matcher.TARGETS[action][-1] if action in matcher.TARGETS else None
            for t in templates:
                text = t.format(ref="login bug", target=target)
                self.assertEqual(matcher.parse_command(text), (action, "login bug", target), text)

    def test_reference_qualifiers(self):
        self.assertEqual(matcher.parse_reference("dana's login bug"), (["login", "bug"], None, "dana"))
        self.assertEqual(matcher.parse_reference("login bug task in to do"), (["login", "bug"], "to do", None))


class Benchmark(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.boards, cls.commands = benchmark.build()

    def test_sizes(self):
        self.assertEqual(len(self.boards), C.N_BOARDS)
        self.assertEqual(sum(c["split"] == "dev" for c in self.commands), C.N_DEV_COMMANDS)
        self.assertEqual(sum(c["split"] == "test" for c in self.commands), C.N_TEST_COMMANDS)
        for b in self.boards:
            self.assertTrue(C.MIN_CARDS <= len(b["cards"]) <= C.MAX_CARDS)

    def test_all_actions_and_templates_used(self):
        self.assertEqual({c["action"] for c in self.commands}, set(C.ACTIONS))

    def test_no_board_in_both_splits(self):
        dev = {c["board"] for c in self.commands if c["split"] == "dev"}
        test = {c["board"] for c in self.commands if c["split"] == "test"}
        self.assertFalse(dev & test)

    def test_every_command_parses_back(self):
        for c in self.commands:
            action, _, target = matcher.parse_command(c["text"])
            self.assertEqual(action, c["action"], c["text"])
            self.assertEqual(target, c["target"], c["text"])

    def test_ambiguous_and_gold_present(self):
        for c in self.commands:
            self.assertGreaterEqual(len(c["candidates"]), 2)
            self.assertIn(c["gold"], c["candidates"])
            self.assertAlmostEqual(sum(c["probs"]), 1.0, places=4)

    def test_deterministic(self):
        _, again = benchmark.build()
        self.assertEqual(again, self.commands)

    def test_always_act_never_asks_always_ask_always_asks(self):
        test = [c for c in self.commands if c["split"] == "test"]
        self.assertFalse(any(o["asked"] for o in run_policy("always_act", test, 0.05, C.DEFAULTS)))
        self.assertTrue(all(o["asked"] for o in run_policy("always_ask", test, 0.05, C.DEFAULTS)))

    def test_no_user_error_means_asking_is_always_right(self):
        test = [c for c in self.commands if c["split"] == "test"]
        self.assertFalse(any(o["wrong"] for o in run_policy("always_ask", test, 0.0, C.DEFAULTS)))


if __name__ == "__main__":
    unittest.main()
