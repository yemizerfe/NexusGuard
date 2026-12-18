# services/ai_analyzer.py - Improved risk scoring
from typing import List, Dict

# Points per finding, highest severity first. Each bucket is capped so one
# noisy category cannot hide the rest of the picture.
SEVERITY_POINTS = {
    "critical": (30, 60),
    "high": (10, 30),
    "medium": (3, 9),
    "low": (1, 3),
}


class AIAnalyzer:

    @staticmethod
    def _count_severities(findings: List[Dict]) -> Dict[str, int]:
        counts = {"critical": 0, "high": 0, "medium": 0, "low": 0, "info": 0}
        for finding in findings:
            severity = str(finding.get("severity", "low")).lower()
            if severity in counts:
                counts[severity] += 1
        return counts

    @staticmethod
    def _summarize(counts: Dict[str, int]) -> str:
        if counts["critical"] > 0:
            return f"Found {counts['critical']} critical vulnerabilities requiring immediate action"
        if counts["high"] >= 8:
            return f"Found {counts['high']} high-severity issues that need urgent attention"
        if counts["high"] >= 4:
            return f"Found {counts['high']} high-severity issues that should be addressed soon"
        if counts["high"] >= 1:
            return f"Found {counts['high']} high and {counts['medium']} medium severity issues"
        if counts["medium"] >= 3:
            return f"Found {counts['medium']} medium severity issues to review"
        return "Minor security improvements recommended"

    @staticmethod
    def _recommendations(findings: List[Dict], counts: Dict[str, int]) -> List[str]:
        recommendations = []

        if counts["critical"] > 0:
            recommendations.append("Fix critical findings before any other work")

        # Port 22 (SSH) open
        if any(f.get("port") == 22 for f in findings):
            recommendations.append("Close SSH port 22 or restrict access with firewall")

        # Missing HSTS
        if any("HSTS" in str(f.get("name", "")) for f in findings):
            recommendations.append("Enable HSTS to enforce HTTPS connections")

        # Missing CSP
        if any("CSP" in str(f.get("name", "")) for f in findings):
            recommendations.append("Implement Content-Security-Policy to prevent XSS")

        # Open database ports
        if any(f.get("port") in (3306, 5432, 6379) for f in findings):
            recommendations.append("Close database ports or restrict access")

        if not recommendations:
            recommendations.append("Continue regular security monitoring")

        return recommendations[:5]

    @staticmethod
    def analyze_findings(findings: List[Dict]) -> Dict:
        """Analyze security findings with context-aware risk scoring"""

        if not findings:
            return {
                "risk_score": 0,
                "summary": "No security issues detected",
                "recommendations": ["System appears secure"],
                "attack_patterns": []
            }

        counts = AIAnalyzer._count_severities(findings)

        total_risk = sum(
            min(counts[severity] * points, cap)
            for severity, (points, cap) in SEVERITY_POINTS.items()
        )
        risk_score = min(total_risk, 100)

        attack_patterns = []
        if counts["critical"] > 0:
            attack_patterns.append("Critical vulnerabilities - immediate exploitation risk")
        if counts["high"] > 0:
            attack_patterns.append("Authentication bypass or data exposure possible")

        return {
            "risk_score": risk_score,
            "summary": AIAnalyzer._summarize(counts),
            "attack_patterns": attack_patterns or ["No immediate attack patterns detected"],
            "recommendations": AIAnalyzer._recommendations(findings, counts),
            "severity_counts": counts,
        }
