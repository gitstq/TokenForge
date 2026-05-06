"""
TokenForge Reporters - Console output formatter
控制台输出格式化模块
"""

import os
import sys
from typing import Dict, List, Optional


class ConsoleReporter:
    """Format and display results in terminal with rich formatting."""

    def __init__(self, verbose: bool = False):
        self.verbose = verbose
        self.use_color = self._supports_color()

    def _supports_color(self) -> bool:
        """Check if terminal supports color output."""
        if os.environ.get("NO_COLOR"):
            return False
        if not hasattr(sys.stdout, "isatty"):
            return True  # Assume color support in piped mode
        return True

    def _color(self, text: str, code: str) -> str:
        """Apply ANSI color code."""
        if not self.use_color:
            return text
        return f"\033[{code}m{text}\033[0m"

    def _bold(self, text: str) -> str:
        return self._color(text, "1")

    def _green(self, text: str) -> str:
        return self._color(text, "32")

    def _red(self, text: str) -> str:
        return self._color(text, "31")

    def _yellow(self, text: str) -> str:
        return self._color(text, "33")

    def _blue(self, text: str) -> str:
        return self._color(text, "34")

    def _cyan(self, text: str) -> str:
        return self._color(text, "36")

    def _magenta(self, text: str) -> str:
        return self._color(text, "35")

    def _gray(self, text: str) -> str:
        return self._color(text, "90")

    def report_analysis(self, result: Dict) -> None:
        """Display analysis results."""
        summary = result["summary"]
        token = result["token_analysis"]
        cost = result["cost_analysis"]
        content = result["content_analysis"]
        optimization = result["optimization"]

        print()
        print(self._bold("╔══════════════════════════════════════════════════════════╗"))
        print(self._bold("║          ⚡ TokenForge - Content Analysis Report         ║"))
        print(self._bold("╚══════════════════════════════════════════════════════════╝"))
        print()

        # Summary section
        print(self._cyan("📋 Summary"))
        print("─" * 55)
        print(f"  Content Length:     {summary['content_length']:>10,} chars")
        print(f"  Estimated Tokens:   {summary['estimated_tokens']:>10,}")
        print(f"  Estimated Cost:     ${summary['estimated_cost_usd']:>10.6f}")
        print(f"  Target Model:       {summary['model']:>10}")
        print(f"  Content Type:       {summary['content_type']:>10} "
              f"({summary['content_confidence']*100:.0f}% confidence)")
        opt_pct = summary["optimization_potential_pct"]
        print(f"  Optimization:       {self._green(f'{opt_pct}%'):>10} potential")
        print(f"  Recommended:        {summary['recommended_strategy']:>10} strategy")
        print(f"  Analysis Time:      {summary['analysis_time_ms']:>10.1f} ms")
        print()

        # Token breakdown
        print(self._cyan("📊 Token Breakdown"))
        print("─" * 55)
        bd = token.get("breakdown", {})
        print(f"  Total Lines:        {bd.get('lines', 0):>10,}")
        print(f"  Total Words:        {bd.get('words', 0):>10,}")
        print(f"  Chars/Token:        {token.get('chars_per_token', 0):>10.2f}")
        if bd.get("code_blocks", 0) > 0:
            print(f"  Code Blocks:        {bd.get('code_blocks', 0):>10,}")
        if bd.get("urls", 0) > 0:
            print(f"  URLs:               {bd.get('urls', 0):>10,}")
        if bd.get("inline_code", 0) > 0:
            print(f"  Inline Code:        {bd.get('inline_code', 0):>10,}")
        if bd.get("non_ascii_chars", 0) > 0:
            print(f"  Non-ASCII Chars:    {bd.get('non_ascii_chars', 0):>10,}")
        print()

        # Cost analysis
        print(self._cyan("💰 Cost Analysis"))
        print("─" * 55)
        print(f"  Input Tokens:       {cost.get('input_tokens', 0):>10,}")
        print(f"  Est. Output Tokens: {cost.get('estimated_output_tokens', 0):>10,}")
        print(f"  Input Cost:         ${cost.get('input_cost', 0):>10.6f}")
        print(f"  Output Cost:        ${cost.get('output_cost', 0):>10.6f}")
        print(f"  {self._bold('Total Cost:')}         ${cost.get('total_cost', 0):>10.6f}")
        print()

        # Content classification
        classification = content.get("classification", {})
        scores = classification.get("scores", {})
        if scores:
            print(self._cyan("🏷️  Content Classification"))
            print("─" * 55)
            for ctype, score in list(scores.items())[:5]:
                bar_len = int(score / 5)
                bar = "█" * bar_len + "░" * (20 - bar_len)
                color = self._green if ctype == classification["type"] else self._gray
                print(f"  {ctype:<15} {color(bar)} {score}")
            print()

        # Top token-consuming lines
        top_lines = result.get("line_analysis", {}).get("top_lines", [])
        if top_lines:
            print(self._cyan("📈 Top Token-Consuming Lines"))
            print("─" * 55)
            for line_info in top_lines[:5]:
                line_num = line_info["line"]
                tokens = line_info["tokens"]
                ltype = line_info["type"]
                preview = f"...{line_info.get('preview', '')[-40:]}" if self.verbose else ""
                type_icon = {"blank": "⬜", "comment": "💬", "import": "📦",
                             "code": "🔧", "error": "❌", "url": "🔗",
                             "file_path": "📁", "definition": "📐"}.get(ltype, "📝")
                print(f"  {type_icon} Line {line_num:<5} {tokens:>5} tokens  {ltype:<12} {preview}")
            print()

        # Recommendations
        recommendations = result.get("recommendations", [])
        if recommendations:
            print(self._cyan("💡 Optimization Recommendations"))
            print("─" * 55)
            for rec in recommendations:
                type_icon = {"high": "🔴", "medium": "🟡", "low": "🟢", "info": "ℹ️"}.get(rec["type"], "•")
                print(f"  {type_icon} {rec['message']}")
                if self.verbose:
                    print(f"     {self._gray(rec['detail'])}")
                    print(f"     Strategy: {rec['strategy']}")
            print()

        # Optimization potential
        if optimization.get("reasons"):
            print(self._cyan("🎯 Optimization Potential Breakdown"))
            print("─" * 55)
            for reason in optimization["reasons"]:
                print(f"  • {reason}")
            print()

        print(self._gray(f"  Analysis completed in {summary['analysis_time_ms']:.1f}ms"))
        print()

    def report_estimate(self, result: Dict) -> None:
        """Display cost estimation results."""
        if "models" in result:
            # Multi-model comparison
            print()
            print(self._bold("╔══════════════════════════════════════════════════════════╗"))
            print(self._bold("║          ⚡ TokenForge - Multi-Model Cost Estimate       ║"))
            print(self._bold("╚══════════════════════════════════════════════════════════╝"))
            print()
            print(f"  Content Length: {result['content_length']:,} chars")
            print()
            print(f"  {'Model':<22} {'Tokens':>10} {'Cost (USD)':>12} {'Context Use':>12}")
            print("  " + "─" * 60)

            for model_id, data in result["models"].items():
                marker = ""
                if result.get("cheapest") and result["cheapest"][0] == model_id:
                    marker = self._green(" 💰 Cheapest")
                elif result.get("most_expensive") and result["most_expensive"][0] == model_id:
                    marker = self._red(" 💸 Most Expensive")

                print(f"  {data['name']:<22} {data['tokens']:>10,} "
                      f"${data['cost_usd']:>11.6f} {data['context_usage_pct']:>11.2f}%{marker}")
            print()
        else:
            # Single model
            print()
            print(self._bold("╔══════════════════════════════════════════════════════════╗"))
            print(self._bold("║          ⚡ TokenForge - Token Cost Estimate             ║"))
            print(self._bold("╚══════════════════════════════════════════════════════════╝"))
            print()
            print(f"  Model:              {result['model_name']}")
            print(f"  Estimated Tokens:   {result['tokens']:,}")
            print(f"  Input Cost:         ${result['input_cost_usd']:.6f}")
            print(f"  Output Cost:        ${result['output_cost_usd']:.6f}")
            print(f"  {self._bold('Total Cost:')}         ${result['cost_usd']:.6f}")
            print(f"  Context Usage:      {result['context_usage_pct']:.2f}%")
            print(f"  Max Context:        {result['max_context']:,} tokens")
            print()

    def report_dashboard(self, result: Dict) -> None:
        """Display dashboard statistics."""
        print()
        print(self._bold("╔══════════════════════════════════════════════════════════╗"))
        print(self._bold("║          ⚡ TokenForge - Usage Dashboard                 ║"))
        print(self._bold("╚══════════════════════════════════════════════════════════╝"))
        print()
        print(f"  Period:              Last {result['period_days']} days")
        print(f"  Total Operations:    {result['total_operations']:,}")
        print(f"  Tokens Processed:    {result['total_tokens_processed']:,}")
        saved_tokens = result["total_tokens_saved"]
        print(f"  Tokens Saved:        {self._green(f'{saved_tokens:,}')}")
        print(f"  Avg Reduction:       {result['avg_reduction_pct']}%")
        print(f"  Compressions:        {result['total_compressions']:,}")
        print(f"  Analyses:            {result['total_analyses']:,}")
        print()

        # Strategy distribution
        dist = result.get("strategy_distribution", {})
        if dist:
            print(self._cyan("📊 Strategy Distribution"))
            print("─" * 40)
            for strategy, count in sorted(dist.items(), key=lambda x: -x[1]):
                bar_len = min(int(count / max(max(dist.values()), 1) * 20), 20)
                bar = "█" * bar_len + "░" * (20 - bar_len)
                print(f"  {strategy:<15} {self._green(bar)} {count}")
            print()

        # Daily breakdown
        daily = result.get("daily_breakdown", {})
        if daily:
            print(self._cyan("📅 Daily Breakdown"))
            print("─" * 55)
            print(f"  {'Date':<12} {'Tokens':>12} {'Saved':>12} {'Ops':>8}")
            for day, data in sorted(daily.items(), reverse=True)[:7]:
                saved = data["saved"]
                print(f"  {day:<12} {data['tokens']:>12,} "
                      f"{self._green(f'{saved:,}'):>12} {data['operations']:>8}")
            print()

    def report_benchmark(self, result: Dict) -> None:
        """Display benchmark results."""
        print()
        print(self._bold("╔══════════════════════════════════════════════════════════╗"))
        print(self._bold("║          ⚡ TokenForge - Compression Benchmark           ║"))
        print(self._bold("╚══════════════════════════════════════════════════════════╝"))
        print()
        print(f"  Original Tokens:    {result['original_tokens']:,}")
        print(f"  Original Length:    {result['original_length']:,} chars")
        print()

        print(f"  {'Strategy':<15} {'Tokens':>10} {'Reduction':>12} {'Time':>10}")
        print("  " + "─" * 50)

        for strategy, data in result["strategies"].items():
            red_pct = data["reduction_pct"]
            print(f"  {strategy:<15} {data['tokens']:>10,} "
                  f"{self._green(f'{red_pct}%'):>12} {data['time_ms']:>8.1f}ms")

        print()

        # Recommendation
        rec = result.get("recommendation", {})
        if rec:
            print(self._cyan("🎯 Recommendation"))
            print("─" * 40)
            print(f"  Strategy: {self._bold(rec.get('recommended_strategy', 'N/A'))}")
            print(f"  Reason:   {rec.get('reason', 'N/A')}")
            print()
