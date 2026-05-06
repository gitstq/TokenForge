"""
TokenForge Reporters - Markdown output formatter
Markdown输出格式化模块
"""

from typing import Dict


class MarkdownReporter:
    """Format results as Markdown."""

    def report_analysis(self, result: Dict) -> str:
        """Format analysis result as Markdown."""
        summary = result["summary"]
        token = result["token_analysis"]
        cost = result["cost_analysis"]
        optimization = result["optimization"]
        recommendations = result.get("recommendations", [])

        lines = [
            "# ⚡ TokenForge Analysis Report",
            "",
            "## 📋 Summary",
            "",
            f"| Metric | Value |",
            f"|--------|-------|",
            f"| Content Length | {summary['content_length']:,} chars |",
            f"| Estimated Tokens | {summary['estimated_tokens']:,} |",
            f"| Estimated Cost | ${summary['estimated_cost_usd']:.6f} |",
            f"| Target Model | {summary['model']} |",
            f"| Content Type | {summary['content_type']} ({summary['content_confidence']*100:.0f}% confidence) |",
            f"| Optimization Potential | **{summary['optimization_potential_pct']}%** |",
            f"| Recommended Strategy | `{summary['recommended_strategy']}` |",
            "",
            "## 📊 Token Breakdown",
            "",
            f"| Metric | Value |",
            f"|--------|-------|",
            f"| Total Lines | {token.get('breakdown', {}).get('lines', 0):,} |",
            f"| Total Words | {token.get('breakdown', {}).get('words', 0):,} |",
            f"| Chars/Token | {token.get('chars_per_token', 0):.2f} |",
            "",
            "## 💰 Cost Analysis",
            "",
            f"| Metric | Value |",
            f"|--------|-------|",
            f"| Input Tokens | {cost.get('input_tokens', 0):,} |",
            f"| Est. Output Tokens | {cost.get('estimated_output_tokens', 0):,} |",
            f"| Input Cost | ${cost.get('input_cost', 0):.6f} |",
            f"| Output Cost | ${cost.get('output_cost', 0):.6f} |",
            f"| **Total Cost** | **${cost.get('total_cost', 0):.6f}** |",
            "",
        ]

        # Recommendations
        if recommendations:
            lines.extend([
                "## 💡 Recommendations",
                "",
            ])
            for rec in recommendations:
                type_icon = {"high": "🔴", "medium": "🟡", "low": "🟢", "info": "ℹ️"}.get(rec["type"], "•")
                lines.append(f"- {type_icon} **{rec['message']}** — {rec['detail']}")
                lines.append(f"  - Strategy: `{rec['strategy']}`")
            lines.append("")

        # Optimization potential
        if optimization.get("reasons"):
            lines.extend([
                "## 🎯 Optimization Potential",
                "",
            ])
            for reason in optimization["reasons"]:
                lines.append(f"- {reason}")
            lines.append("")

        return "\n".join(lines)

    def report_estimate(self, result: Dict) -> str:
        """Format estimate result as Markdown."""
        lines = [
            "# ⚡ TokenForge Cost Estimate",
            "",
        ]

        if "models" in result:
            lines.extend([
                f"Content Length: {result['content_length']:,} chars",
                "",
                "| Model | Tokens | Cost (USD) | Context Usage |",
                "|-------|--------|------------|---------------|",
            ])
            for model_id, data in result["models"].items():
                marker = ""
                if result.get("cheapest") and result["cheapest"][0] == model_id:
                    marker = " 💰"
                elif result.get("most_expensive") and result["most_expensive"][0] == model_id:
                    marker = " 💸"
                lines.append(
                    f"| {data['name']}{marker} | {data['tokens']:,} | "
                    f"${data['cost_usd']:.6f} | {data['context_usage_pct']:.2f}% |"
                )
        else:
            lines.extend([
                f"| Metric | Value |",
                f"|--------|-------|",
                f"| Model | {result['model_name']} |",
                f"| Estimated Tokens | {result['tokens']:,} |",
                f"| Total Cost | ${result['cost_usd']:.6f} |",
                f"| Context Usage | {result['context_usage_pct']:.2f}% |",
            ])

        lines.append("")
        return "\n".join(lines)

    def report_dashboard(self, result: Dict) -> str:
        """Format dashboard result as Markdown."""
        lines = [
            "# ⚡ TokenForge Usage Dashboard",
            "",
            f"**Period:** Last {result['period_days']} days",
            "",
            "## 📊 Overview",
            "",
            "| Metric | Value |",
            "|--------|-------|",
            f"| Total Operations | {result['total_operations']:,} |",
            f"| Tokens Processed | {result['total_tokens_processed']:,} |",
            f"| Tokens Saved | **{result['total_tokens_saved']:,}** |",
            f"| Avg Reduction | {result['avg_reduction_pct']}% |",
            "",
        ]

        daily = result.get("daily_breakdown", {})
        if daily:
            lines.extend([
                "## 📅 Daily Breakdown",
                "",
                "| Date | Tokens | Saved | Operations |",
                "|------|--------|-------|------------|",
            ])
            for day, data in sorted(daily.items(), reverse=True):
                lines.append(
                    f"| {day} | {data['tokens']:,} | {data['saved']:,} | {data['operations']} |"
                )
            lines.append("")

        return "\n".join(lines)

    def report_benchmark(self, result: Dict) -> str:
        """Format benchmark result as Markdown."""
        lines = [
            "# ⚡ TokenForge Compression Benchmark",
            "",
            f"Original Tokens: **{result['original_tokens']:,}**",
            f"Original Length: **{result['original_length']:,}** chars",
            "",
            "| Strategy | Tokens | Reduction | Time |",
            "|----------|--------|-----------|------|",
        ]

        for strategy, data in result["strategies"].items():
            lines.append(
                f"| `{strategy}` | {data['tokens']:,} | **{data['reduction_pct']}%** | {data['time_ms']:.1f}ms |"
            )

        rec = result.get("recommendation", {})
        if rec:
            lines.extend([
                "",
                f"## 🎯 Recommendation",
                f"**Strategy:** `{rec.get('recommended_strategy', 'N/A')}`",
                f"**Reason:** {rec.get('reason', 'N/A')}",
            ])

        lines.append("")
        return "\n".join(lines)
