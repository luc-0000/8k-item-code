import unittest
from pathlib import Path

from us_item_code_agent import Form8KTextFactorAgent, load_taxonomy


class Form8KTextFactorAgentTest(unittest.TestCase):
    def test_default_taxonomy_loads_119_form_8k_labels(self):
        taxonomy = load_taxonomy()

        self.assertEqual(len(taxonomy), 119)
        self.assertEqual(
            {event.primary_category for event in taxonomy},
            {
                "leadership_and_governance",
                "financial_results",
                "strategic_transactions",
                "capital_and_financing",
                "operations_and_strategy",
                "risk_events",
                "regulatory_and_compliance",
                "shareholder_activity",
            },
        )

    def test_bio_essence_sample_extracts_expected_grounded_official_factors(self):
        sample = Path("tests/fixtures/bio_essence_2024_8k.htm")
        agent = Form8KTextFactorAgent()

        factors = agent.run_file(sample)
        result = agent.summarize(sample, factors)

        event_types = {item["tertiary_category"] for item in result["factors"]}
        self.assertTrue({"director_departure", "director_appointment"}.issubset(event_types))
        self.assertTrue(all(item["primary_category"] == "leadership_and_governance" for item in result["factors"]))
        self.assertTrue(all(item["secondary_category"] == "board_of_directors" for item in result["factors"]))
        self.assertTrue(all(item["grounding_score"] >= 0.4 for item in result["factors"]))


if __name__ == "__main__":
    unittest.main()
