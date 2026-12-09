from django.contrib.auth.models import User
from django.test import TestCase
from orienta.domain import (
    encrypt_response,
    finalize_riasec_attempt,
    save_riasec_progress,
    summarize,
)
from orienta.models import InterestResponse, Process, RiasecResult
from orienta.riasec import (
    INSTRUMENT_VERSION,
    SCORING_VERSION,
    RiasecValidationError,
    load_official_items,
    score_mini_ip,
)


class RiasecPureScoringTests(TestCase):
    def test_official_artifact_integrity_and_key(self):
        items = load_official_items()
        self.assertEqual(len(items), 30)
        self.assertEqual(items[0]["dimension"], "R")
        self.assertEqual(items[29]["dimension"], "C")

    def test_independent_hand_calculated_fixture(self):
        # R (1,7,13,19,25) = 4+3+2+1+0 = 10
        # I (2,8,14,20,26) = 4+4+4+3+2 = 17
        # A (3,9,15,21,27) = 0+1+0+1+0 = 2
        # S (4,10,16,22,28) = 3+3+3+3+3 = 15
        # E (5,11,17,23,29) = 2+2+1+1+2 = 8
        # C (6,12,18,24,30) = 1+0+2+4+4 = 11
        pattern = [
            4,
            4,
            0,
            3,
            2,
            1,
            3,
            4,
            1,
            3,
            2,
            0,
            2,
            4,
            0,
            3,
            1,
            2,
            1,
            3,
            1,
            3,
            1,
            4,
            0,
            2,
            0,
            3,
            2,
            4,
        ]
        answers = {idx: val for idx, val in enumerate(pattern, start=1)}
        result = score_mini_ip(answers)
        self.assertEqual(
            result.scores,
            {"R": 10, "I": 17, "A": 2, "S": 15, "E": 8, "C": 11},
        )
        self.assertEqual(result.ties, ())
        self.assertEqual(result.ordered_scales[0], ("I", 17))
        self.assertEqual(result.ordered_scales[-1], ("A", 2))

    def test_extremes_all_zero_and_all_four(self):
        res_min = score_mini_ip({i: 0 for i in range(1, 31)})
        self.assertEqual(res_min.scores, {d: 0 for d in "RIASEC"})
        self.assertEqual(res_min.ties, (("R", "I", "A", "S", "E", "C"),))

        res_max = score_mini_ip({i: 4 for i in range(1, 31)})
        self.assertEqual(res_max.scores, {d: 20 for d in "RIASEC"})
        self.assertEqual(res_max.ties, (("R", "I", "A", "S", "E", "C"),))

    def test_ties_preserve_canonical_order_without_single_winner(self):
        answers = {i: 0 for i in range(1, 31)}
        for i in (1, 7, 13, 19, 25):  # R = 15
            answers[i] = 3
        for i in (2, 8, 14, 20, 26):  # I = 15
            answers[i] = 3
        for i in (4, 10, 16, 22, 28):  # S = 5
            answers[i] = 1
        for i in (5, 11, 17, 23, 29):  # E = 5
            answers[i] = 1

        res = score_mini_ip(answers)
        self.assertEqual(res.ties, (("R", "I"), ("S", "E"), ("A", "C")))
        self.assertEqual([d for d, _ in res.ordered_scales], ["R", "I", "S", "E", "A", "C"])

    def test_missing_and_out_of_range_rejected(self):
        incomplete = {i: 2 for i in range(1, 30)}
        with self.assertRaises(RiasecValidationError):
            score_mini_ip(incomplete)

        out_of_range_low = {i: 2 for i in range(1, 31)}
        out_of_range_low[5] = -1
        with self.assertRaises(RiasecValidationError):
            score_mini_ip(out_of_range_low)

        out_of_range_high = {i: 2 for i in range(1, 31)}
        out_of_range_high[30] = 5
        with self.assertRaises(RiasecValidationError):
            score_mini_ip(out_of_range_high)

        non_int = {i: 2 for i in range(1, 31)}
        non_int[1] = True
        with self.assertRaises(RiasecValidationError):
            score_mini_ip(non_int)


class RiasecPersistenceAndMigrationTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="tester_sci02", password="ClaveSegura12345")
        self.process = Process.objects.create(owner=self.user)

    def test_resumption_and_no_incomplete_profile(self):
        count_1 = save_riasec_progress(self.process, {i: 3 for i in range(1, 16)})
        self.assertEqual(count_1, 15)
        self.assertFalse(RiasecResult.objects.filter(process=self.process).exists())

        with self.assertRaises(RiasecValidationError):
            finalize_riasec_attempt(self.process)
        self.assertFalse(RiasecResult.objects.filter(process=self.process).exists())

        count_2 = save_riasec_progress(self.process, {i: 1 for i in range(16, 31)})
        self.assertEqual(count_2, 30)

        res_1 = finalize_riasec_attempt(self.process, idempotency_key="attempt-001")
        self.assertEqual(res_1.instrument_version, INSTRUMENT_VERSION)
        self.assertEqual(res_1.scoring_version, SCORING_VERSION)
        self.assertEqual(
            res_1.as_dict(),
            {"R": 11, "I": 11, "A": 11, "S": 9, "E": 9, "C": 9},
        )

        res_2 = finalize_riasec_attempt(self.process, idempotency_key="attempt-001")
        self.assertEqual(res_1.pk, res_2.pk)
        self.assertEqual(RiasecResult.objects.filter(process=self.process).count(), 1)

    def test_legacy_12_item_process_preserved_without_conversion(self):
        legacy_user = User.objects.create_user(username="legacy_user", password="ClaveSegura12345")
        legacy_proc = Process.objects.create(owner=legacy_user)
        for item in range(1, 13):
            InterestResponse.objects.create(
                process=legacy_proc,
                item=item,
                encrypted_value=encrypt_response(legacy_proc.pk, item, 4),
            )

        legacy_proc.refresh_from_db()
        self.assertEqual(legacy_proc.instrument_version, "ORIENTA-EXPLORA-1")
        self.assertEqual(legacy_proc.scoring_version, "LEGACY-12-V1")
        self.assertEqual(len(summarize({i: 4 for i in range(1, 13)})), 6)

        with self.assertRaises(RiasecValidationError):
            finalize_riasec_attempt(legacy_proc)
