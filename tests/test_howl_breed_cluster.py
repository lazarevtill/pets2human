import unittest

try:
    import numpy as np
    from scipy import stats

    from experiments import howl_breed_cluster as h
except ImportError:
    h = None

try:
    from statsmodels.multivariate.factor_rotation import rotate_factors
except ImportError:
    rotate_factors = None


@unittest.skipIf(h is None, "needs experiments/howl_breed_cluster_requirements.txt")
class HowlBreedClusterTest(unittest.TestCase):
    def setUp(self):
        self.rng = np.random.default_rng(7)

    def test_breed_key_drops_brackets_and_case(self):
        self.assertEqual(h.breed_key(" Great Pyrenees (Pyrenean Mountain Dog) "), "great pyrenees")
        self.assertEqual(h.breed_key("German  Shepherd Dog (Alsatian)"), "german shepherd dog")
        self.assertEqual(h.breed_key("Dachshund, Wire-haired"), "dachshund")
        self.assertEqual(h.variety_key("Dachshund, Wire-haired"), "dachshund, wire-haired")

    def test_oblimin_keeps_the_common_part(self):
        A = self.rng.normal(size=(18, 6))
        L, Phi, converged = h.oblimin(A)
        self.assertTrue(converged)
        np.testing.assert_allclose(L @ Phi @ L.T, A @ A.T, atol=1e-8)
        np.testing.assert_allclose(np.diag(Phi), 1, atol=1e-10)
        # The audit's rotation-free check rests on this: a rotation never leaves the span of A.
        Q = np.linalg.qr(A)[0]
        np.testing.assert_allclose(L, Q @ (Q.T @ L), atol=1e-8)

    @unittest.skipIf(rotate_factors is None, "statsmodels not installed")
    def test_oblimin_matches_statsmodels(self):
        A = self.rng.normal(size=(18, 6))
        L, _, _ = h.oblimin(A, eps=1e-9)
        L_sm, _ = rotate_factors(A, "oblimin", 0, "oblique", tol=1e-9, max_tries=5000)
        np.testing.assert_allclose(L, L_sm, atol=1e-4)

    def simulate(self, n, s2):
        x = self.rng.normal(size=(n, 3))
        X = h.design(x[:, 0], x[:, 1], self.rng.integers(0, 2, n), self.rng.integers(0, 2, n))
        beta = np.array([1.0, 0.2, -0.1, 0.3, 0.05, -0.05, 0.1])
        Y = (X @ beta)[:, None] + self.rng.normal(0, 0.5, (n, 1)) + self.rng.normal(0, np.sqrt(s2), (n, 3))
        return X, Y, beta

    def test_equal_variances_give_least_squares_on_dog_means(self):
        X, Y, _ = self.simulate(80, np.array([0.3, 0.3, 0.3]))
        fit = h.ml_random_intercept(X, Y, equal_resid=True)
        np.testing.assert_allclose(fit["coef"], h.ols(X, Y.mean(axis=1)), atol=1e-8)

    def test_likelihood_matches_scipy(self):
        X, Y, _ = self.simulate(60, np.array([0.1, 0.4, 0.9]))
        fit = h.ml_random_intercept(X, Y)
        mean = (X @ fit["coef"])[:, None] * np.ones(3)
        ll = stats.multivariate_normal(np.zeros(3), fit["V"]).logpdf(Y - mean).sum()
        self.assertAlmostEqual(fit["loglik"], ll, places=6)
        self.assertGreaterEqual(fit["loglik"], h.ml_random_intercept(X, Y, equal_resid=True)["loglik"] - 1e-6)

    def test_recovers_known_coefficients(self):
        X, Y, beta = self.simulate(4000, np.array([0.1, 0.4, 0.9]))
        fit = h.ml_random_intercept(X, Y)
        np.testing.assert_allclose(fit["coef"], beta, atol=4 * fit["se"].max())
        np.testing.assert_allclose(np.diag(fit["V"]) - fit["V"][0, 1], [0.1, 0.4, 0.9], atol=0.06)

    def test_missing_outcome_stops(self):
        # The void first scoring run averaged over parts that were undefined; this must now stop.
        import pandas as pd
        dogs = pd.DataFrame({"rd_sc": [0.1, 0.2], "age_sc": [0, 1], "female": [0, 1], "neutered": [1, 0],
                             "root_dist": [1, 2], "breed_key": ["a", "b"], "variety_key": ["a", "b"]})
        with self.assertRaises(SystemExit):
            h.breed_analysis(dogs, np.array([0.5, np.nan]), 1, 0, 1)

    def test_groups_move_together(self):
        # Each dog twice, grouped by dog: same draws, same least-squares fits, same interval.
        X, Y, _ = self.simulate(40, np.array([0.2, 0.2, 0.2]))
        y = Y.mean(axis=1)
        a = h.cluster_bootstrap(X, y, np.arange(40), np.random.default_rng(1), draws=200)
        b = h.cluster_bootstrap(np.repeat(X, 2, axis=0), np.repeat(y, 2), np.repeat(np.arange(40), 2),
                                np.random.default_rng(1), draws=200)
        self.assertAlmostEqual(a["low"], b["low"], places=10)
        self.assertAlmostEqual(a["high"], b["high"], places=10)


if __name__ == "__main__":
    unittest.main()
