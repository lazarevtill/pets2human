import random
import unittest

from experiments import b01_human_response as b01


def play(seed, response=0.0, shared=False, minutes=10):
    """Synthetic session: 0.3 s sounds; optional planted human reply about 1 s after a call."""
    rng, n = random.Random(seed), minutes * 600
    dog, human = [], []
    for k in range(n - 50):
        rate = (0.04 if k // 1200 % 2 else 0.004) if shared else 0.016
        if rng.random() < rate:
            dog.append((k / 10, k / 10 + 0.3))
            if rng.random() < response:
                human.append((k / 10 + 1, k / 10 + 1.3))
        if rng.random() < rate / 2:
            human.append((k / 10, k / 10 + 0.3))
    calls = b01.audible(dog, n)
    return {"day": "d", "dog": str(seed % 2), "n": n, "human": b01.audible(human, n),
            "dog_bits": calls, "pant": calls}


class HumanResponseTest(unittest.TestCase):
    def gains(self, **options):
        """Gain at the call, and that gain minus the before-call placebo."""
        sessions = [play(seed, **options) for seed in range(80)]
        values, primary = b01.estimate(sessions, draws=3)
        before, _ = b01.estimate(sessions, draws=3, lead=b01.LEAD)
        return primary["gain"], b01.contrast(values, before)["gain"]

    def test_planted_reply_is_found_and_absent_reply_is_not(self):
        self.assertGreater(min(self.gains(response=0.3)), 0.15)
        self.assertLess(max(map(abs, self.gains())), 0.03)

    def test_placebo_contrast_removes_shared_activity(self):
        self.assertLess(abs(self.gains(shared=True)[1]), 0.03)
        self.assertGreater(self.gains(shared=True, response=0.3)[1], 0.1)

    def test_bit_sets_agree_with_a_plain_reading_of_the_definitions(self):
        s = play(3, response=0.3, minutes=8)
        n = s["n"]
        dog, human = ([s[key] >> k & 1 for k in range(n)] for key in ("dog_bits", "human"))

        def stratum(k):
            if not 10 <= k < n - 40 or any(human[k - 10:k + 3]) or any(dog[k - 10:k]):
                return None
            past = [j for j in range(k) if human[j]]
            if not past:
                return "none yet"
            return sum(k - past[-1] > edge for edge in (20, 40, 80, 160))

        kinds = [stratum(k) for k in range(n)]
        expected = [0, 0, 0.0]
        for k in range(n):
            if kinds[k] is None or not dog[k]:
                continue
            pool = [j for j in range(n) if j // 300 == k // 300
                    and kinds[j] == kinds[k] and not dog[j]]
            if len(pool) >= 10:
                expected[0] += 1
                expected[1] += any(human[k + 3:k + 21])
                expected[2] += sum(any(human[j + 3:j + 21]) for j in pool) / len(pool)
        actual = b01.run([s])["d", "1"]
        self.assertGreater(actual[0], 20)
        self.assertEqual(actual[:2], expected[:2])
        self.assertAlmostEqual(actual[2], expected[2])

    def test_step_edges_and_verdict(self):
        self.assertEqual(b01.audible([(1.1, 1.2), (1.95, 2.01)], 30), 1 << 11 | 1 << 19 | 1 << 20)
        good = {"interval": [0.01, 0.2], "p_one_sided": 0.001}
        unclear = {"interval": [-0.01, 0.2], "p_one_sided": 0.2}
        small = {"interval": [-0.1, 0.04], "p_one_sided": 0.5}
        self.assertEqual(b01.verdict(good, good, {"dog": 0.05}), "supported within scope")
        self.assertEqual(b01.verdict(good, unclear, {"dog": 0.05}), "inconclusive")
        self.assertEqual(b01.verdict(small, unclear, {"dog": 0.0}), "contradicted")

    def test_sliding_keeps_the_amount_of_calling(self):
        s = play(4, minutes=2)
        moved = b01.slide([s], random.Random(0))[0]
        self.assertNotEqual(moved["dog_bits"], s["dog_bits"])
        self.assertEqual(moved["dog_bits"].bit_count(), s["dog_bits"].bit_count())


if __name__ == "__main__":
    unittest.main()
