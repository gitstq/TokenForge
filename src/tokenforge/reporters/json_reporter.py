"""
TokenForge Reporters - JSON output formatter
JSON输出格式化模块
"""

import json
from typing import Dict


class JSONReporter:
    """Format results as JSON."""

    def report_analysis(self, result: Dict) -> str:
        """Format analysis result as JSON."""
        return json.dumps(result, indent=2, ensure_ascii=False, default=str)

    def report_estimate(self, result: Dict) -> str:
        """Format estimate result as JSON."""
        return json.dumps(result, indent=2, ensure_ascii=False, default=str)

    def report_dashboard(self, result: Dict) -> str:
        """Format dashboard result as JSON."""
        return json.dumps(result, indent=2, ensure_ascii=False, default=str)

    def report_benchmark(self, result: Dict) -> str:
        """Format benchmark result as JSON."""
        return json.dumps(result, indent=2, ensure_ascii=False, default=str)
