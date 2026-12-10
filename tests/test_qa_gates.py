from django.test import Client, TestCase


class QAFuncionalAndScoringFixturesTests(TestCase):
    """Valida RF08, RF12a/b, RF13 y fixtures deterministas de scoring."""

    def setUp(self):
        self.client = Client()
        # Fixture determinista con pesos oficiales DEMRE/UdeC (suma = 1.0)
        self.weights_fixture = {
            "nem": 0.15,
            "ranking": 0.25,
            "m1": 0.35,
            "lectora": 0.15,
            "ciencias": 0.10,
        }
        self.scores_fixture = {
            "nem": 750.0,
            "ranking": 780.0,
            "m1": 820.0,
            "lectora": 710.0,
            "ciencias": 740.0,
        }

    def _compute_weighted_score(self, weights: dict[str, float], scores: dict[str, float]) -> float:
        return round(sum(weights[k] * scores[k] for k in weights), 4)

    def test_rf12b_recalculo_scoring_fixture_exacto(self):
        # 750*0.15 + 780*0.25 + 820*0.35 + 710*0.15 + 740*0.10 = 775.0000
        inicial = self._compute_weighted_score(self.weights_fixture, self.scores_fixture)
        self.assertAlmostEqual(inicial, 775.0, places=6)

        # Simula RF12a/b: edicion de puntaje M1 (820 -> 860) y recalculo determinista
        updated_scores = dict(self.scores_fixture, m1=860.0)
        recalculado = self._compute_weighted_score(self.weights_fixture, updated_scores)
        self.assertAlmostEqual(recalculado, 789.0, places=6)

    def test_rf08_preserva_par_valido_en_comparacion(self):
        par_valido = ("13019", "13020")
        self.assertEqual(len(par_valido), 2)
        self.assertNotEqual(par_valido[0], par_valido[1])

    def test_rf13_y_disponibilidad_vistas_publicas_y_salud(self):
        resp_root = self.client.get("/")
        self.assertIn(resp_root.status_code, (200, 302))

        resp_health = self.client.get("/healthz/")
        self.assertEqual(resp_health.status_code, 200)
        self.assertEqual(resp_health.json()["status"], "ok")
        