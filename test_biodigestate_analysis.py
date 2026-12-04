import unittest

from biodigestate_analysis import analyze


class AnalyzeTests(unittest.TestCase):
    def setUp(self):
        self.rows = [
            {"crop": "wheat", "treatment": "Mineral", "yield_t_ha": "6", "n_kg_ha": "120"},
            {"crop": "wheat", "treatment": "Mineral", "yield_t_ha": "8", "n_kg_ha": "120"},
            {"crop": "wheat", "treatment": "Biodigestate", "yield_t_ha": "7", "n_kg_ha": "100"},
            {"crop": "wheat", "treatment": "Biodigestate", "yield_t_ha": "9", "n_kg_ha": "100"},
        ]

    def test_summarizes_replicates_and_compares_to_reference(self):
        results = analyze(self.rows)
        biodigestate = next(row for row in results if row["treatment"] == "Biodigestate")
        self.assertEqual(biodigestate["replicates"], 2)
        self.assertEqual(biodigestate["mean_yield_t_ha"], 8)
        self.assertEqual(biodigestate["mean_n_kg_ha"], 100)
        self.assertEqual(biodigestate["yield_per_nutrient_kg"], 0.08)
        self.assertAlmostEqual(biodigestate["relative_yield_pct"], 800 / 7)

    def test_handles_zero_nutrient_and_zero_reference_yield(self):
        rows = [
            {"crop": "rice", "treatment": "Mineral", "yield_t_ha": "0", "n_kg_ha": "0"},
            {"crop": "rice", "treatment": "Biodigestate", "yield_t_ha": "0", "n_kg_ha": "10"},
        ]
        results = analyze(rows)
        biodigestate = next(row for row in results if row["treatment"] == "Biodigestate")
        mineral = next(row for row in results if row["treatment"] == "Mineral")
        self.assertEqual(biodigestate["yield_per_nutrient_kg"], 0)
        self.assertIsNone(biodigestate["relative_yield_pct"])
        self.assertIsNone(mineral["yield_per_nutrient_kg"])
        self.assertIsNone(mineral["relative_yield_pct"])

    def test_supports_a_different_nutrient_column(self):
        rows = [
            {"crop": "wheat", "treatment": "Mineral", "yield_t_ha": "6", "p_kg_ha": "40"},
            {"crop": "wheat", "treatment": "Biodigestate", "yield_t_ha": "6", "p_kg_ha": "30"},
        ]
        results = analyze(rows, nutrient_column="p_kg_ha")
        biodigestate = next(row for row in results if row["treatment"] == "Biodigestate")
        self.assertEqual(biodigestate["mean_p_kg_ha"], 30)
        self.assertEqual(biodigestate["yield_per_nutrient_kg"], 0.2)

    def test_requires_reference_for_each_crop(self):
        with self.assertRaisesRegex(ValueError, "no reference treatment"):
            analyze([self.rows[-1]])

    def test_rejects_negative_values(self):
        bad_row = dict(self.rows[0], n_kg_ha="-1")
        with self.assertRaisesRegex(ValueError, "non-negative"):
            analyze([bad_row])


if __name__ == "__main__":
    unittest.main()
