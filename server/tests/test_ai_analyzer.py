import unittest

from services.ai_analyzer import AIAnalyzer


class TestAIAnalyzer(unittest.TestCase):
    def test_no_findings_is_a_clean_result(self):
        result = AIAnalyzer.analyze_findings([])
        self.assertEqual(result["risk_score"], 0)
        self.assertEqual(result["summary"], "No security issues detected")
        self.assertEqual(result["recommendations"], ["System appears secure"])
        self.assertEqual(result["attack_patterns"], [])

    def test_one_critical_finding_scores_thirty(self):
        result = AIAnalyzer.analyze_findings([{"severity": "critical", "name": "Exposed .env"}])
        self.assertEqual(result["risk_score"], 30)
        self.assertIn("1 critical vulnerabilities", result["summary"])
        self.assertEqual(result["severity_counts"]["critical"], 1)

    def test_critical_points_are_capped_at_sixty(self):
        findings = [{"severity": "critical", "name": "x"}] * 5
        result = AIAnalyzer.analyze_findings(findings)
        self.assertEqual(result["risk_score"], 60)

    def test_total_score_is_capped_at_one_hundred(self):
        findings = (
            [{"severity": "critical", "name": "x"}] * 2
            + [{"severity": "high", "name": "x"}] * 4
            + [{"severity": "medium", "name": "x"}] * 4
            + [{"severity": "low", "name": "x"}] * 4
        )
        self.assertEqual(AIAnalyzer.analyze_findings(findings)["risk_score"], 100)

    def test_summary_reflects_high_severity_bands(self):
        three = [{"severity": "high", "name": "x"}] * 3
        self.assertIn("3 high and 0 medium", AIAnalyzer.analyze_findings(three)["summary"])

        four = [{"severity": "high", "name": "x"}] * 4
        self.assertIn("should be addressed soon", AIAnalyzer.analyze_findings(four)["summary"])

        eight = [{"severity": "high", "name": "x"}] * 8
        self.assertIn("need urgent attention", AIAnalyzer.analyze_findings(eight)["summary"])

        medium_only = [{"severity": "medium", "name": "x"}] * 3
        self.assertIn("3 medium severity issues", AIAnalyzer.analyze_findings(medium_only)["summary"])

        low_only = [{"severity": "low", "name": "x"}]
        self.assertEqual(
            AIAnalyzer.analyze_findings(low_only)["summary"],
            "Minor security improvements recommended",
        )

    def test_unknown_severity_is_counted_as_info_only(self):
        result = AIAnalyzer.analyze_findings([{"severity": "unknown", "name": "x"}])
        self.assertEqual(result["risk_score"], 0)
        self.assertEqual(result["severity_counts"]["info"], 0)

    def test_recommendations_follow_findings(self):
        findings = [
            {"severity": "medium", "name": "Missing HSTS", "port": 22},
            {"severity": "medium", "name": "Missing CSP", "port": 5432},
        ]
        recommendations = AIAnalyzer.analyze_findings(findings)["recommendations"]
        self.assertTrue(any("port 22" in item for item in recommendations))
        self.assertTrue(any("HSTS" in item for item in recommendations))
        self.assertTrue(any("Content-Security-Policy" in item for item in recommendations))
        self.assertTrue(any("database ports" in item for item in recommendations))

    def test_default_recommendation_when_nothing_matches(self):
        result = AIAnalyzer.analyze_findings([{"severity": "low", "name": "Minor issue"}])
        self.assertEqual(result["recommendations"], ["Continue regular security monitoring"])

    def test_attack_patterns_are_listed_for_critical_and_high(self):
        findings = [{"severity": "critical", "name": "x"}, {"severity": "high", "name": "y"}]
        patterns = AIAnalyzer.analyze_findings(findings)["attack_patterns"]
        self.assertEqual(len(patterns), 2)
        self.assertIn(
            "No immediate attack patterns detected",
            AIAnalyzer.analyze_findings([{"severity": "low", "name": "z"}])["attack_patterns"],
        )


if __name__ == "__main__":
    unittest.main()
