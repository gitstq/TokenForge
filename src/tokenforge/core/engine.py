"""
TokenForge Core - Main Engine
主引擎模块 - 整合所有组件
"""

import json
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

from .config import ConfigManager
from .estimator import TokenEstimator
from ..compressors import (
    CompressionPipeline,
    WhitespaceCompressor,
    CommentCompressor,
    DuplicateCompressor,
    ANSICompressor,
    LineTruncator,
    SemanticCompressor,
    ImportDedupCompressor,
)
from ..analyzers import ContentAnalyzer


class TokenForgeEngine:
    """
    Main TokenForge engine - orchestrates all components.
    """

    def __init__(self, config: Optional[ConfigManager] = None):
        self.config = config or ConfigManager()
        self.estimator = TokenEstimator()
        self.analyzer = ContentAnalyzer()

    def analyze(self, content: str, rules_path: Optional[str] = None,
                model: str = "gpt-4", verbose: bool = False) -> Dict:
        """
        Analyze content for token optimization opportunities.

        Args:
            content: Text content to analyze
            rules_path: Optional custom rules file
            model: Target LLM model
            verbose: Enable verbose output

        Returns:
            Analysis result dictionary
        """
        start_time = time.time()

        # Load custom rules if provided
        custom_rules = self._load_rules(rules_path) if rules_path else {}

        # Run content analysis
        content_analysis = self.analyzer.analyze(content)

        # Token estimation
        token_detail = self.estimator.estimate_detailed(content)
        model_config = self.config.get_model_config(model)
        cost_estimate = self.estimator.estimate_cost(content, model_config)

        # Line-by-line analysis
        line_analysis = self.estimator.estimate_lines(content)

        # Calculate optimization potential
        optimization = self._calculate_optimization_potential(
            content_analysis, token_detail, line_analysis
        )

        # Apply custom rules
        if custom_rules:
            optimization = self._apply_custom_rules(optimization, custom_rules)

        elapsed = time.time() - start_time

        result = {
            "summary": {
                "content_length": len(content),
                "estimated_tokens": token_detail["total_tokens"],
                "estimated_cost_usd": cost_estimate["total_cost"],
                "model": model,
                "content_type": content_analysis["classification"]["type"],
                "content_confidence": content_analysis["classification"]["confidence"],
                "optimization_potential_pct": optimization["potential_pct"],
                "recommended_strategy": optimization["recommended_strategy"],
                "analysis_time_ms": round(elapsed * 1000, 1),
            },
            "token_analysis": token_detail,
            "cost_analysis": cost_estimate,
            "content_analysis": content_analysis,
            "line_analysis": {
                "total_tokens": line_analysis["total_tokens"],
                "total_lines": line_analysis["total_lines"],
                "avg_tokens_per_line": line_analysis["average_tokens_per_line"],
                "top_lines": sorted(
                    line_analysis["lines"],
                    key=lambda x: x["tokens"],
                    reverse=True
                )[:10] if not verbose else line_analysis["lines"],
            },
            "optimization": optimization,
            "recommendations": content_analysis["recommendations"],
        }

        # Save to history
        self._save_to_history(result)

        return result

    def compress(self, content: str, strategy: str = "balanced",
                 rules_path: Optional[str] = None,
                 preserve_patterns: Optional[List[str]] = None,
                 max_tokens: Optional[int] = None,
                 model: str = "gpt-4") -> Dict:
        """
        Compress content using specified strategy.

        Args:
            content: Text content to compress
            strategy: Compression strategy (aggressive/balanced/conservative)
            rules_path: Optional custom rules file
            preserve_patterns: Regex patterns to preserve
            max_tokens: Maximum target token count
            model: Target LLM model

        Returns:
            Compression result dictionary
        """
        start_time = time.time()

        # Load custom rules
        custom_rules = self._load_rules(rules_path) if rules_path else {}

        # Get strategy config
        strategy_config = self.config.get_strategy_config(strategy)

        # Build compression pipeline
        pipeline = CompressionPipeline().build_strategy(strategy)

        # Apply preserve patterns
        preserved = {}
        if preserve_patterns:
            content, preserved = self._preserve_patterns(content, preserve_patterns)

        # Run compression
        compressed, stats = pipeline.run(content)

        # Restore preserved patterns
        if preserved:
            compressed = self._restore_patterns(compressed, preserved)

        # Calculate token estimates
        original_tokens = self.estimator.estimate(content)
        compressed_tokens = self.estimator.estimate(compressed)
        reduction_pct = round((1 - compressed_tokens / max(original_tokens, 1)) * 100, 1)

        # Apply max_tokens limit if specified
        if max_tokens and compressed_tokens > max_tokens:
            compressed, compressed_tokens = self._truncate_to_tokens(
                compressed, max_tokens
            )

        # Calculate cost savings
        model_config = self.config.get_model_config(model)
        original_cost = self.estimator.estimate_cost(content, model_config)
        compressed_cost = self.estimator.estimate_cost(compressed, model_config)

        elapsed = time.time() - start_time

        result = {
            "compressed": compressed,
            "original_tokens": original_tokens,
            "compressed_tokens": compressed_tokens,
            "reduction_pct": reduction_pct,
            "strategy": strategy,
            "tokens_saved": original_tokens - compressed_tokens,
            "cost_original_usd": original_cost["total_cost"],
            "cost_compressed_usd": compressed_cost["total_cost"],
            "cost_saved_usd": round(original_cost["total_cost"] - compressed_cost["total_cost"], 6),
            "compression_stats": stats,
            "compression_time_ms": round(elapsed * 1000, 1),
        }

        # Save to history
        self._save_to_history({
            "type": "compress",
            "strategy": strategy,
            "original_tokens": original_tokens,
            "compressed_tokens": compressed_tokens,
            "reduction_pct": reduction_pct,
            "model": model,
            "timestamp": time.time(),
        })

        return result

    def estimate(self, content: str, model: str = "gpt-4") -> Dict:
        """Estimate token count and cost for content."""
        model_config = self.config.get_model_config(model)
        estimator = TokenEstimator(model=model, chars_per_token=model_config.get("chars_per_token", 3.5))
        tokens = estimator.estimate(content)
        cost = estimator.estimate_cost(content, model_config)
        detail = estimator.estimate_detailed(content)

        return {
            "model": model,
            "model_name": model_config.get("name", model),
            "tokens": tokens,
            "cost_usd": cost["total_cost"],
            "input_cost_usd": cost["input_cost"],
            "output_cost_usd": cost["output_cost"],
            "max_context": model_config.get("max_context", 128000),
            "context_usage_pct": round(tokens / model_config.get("max_context", 128000) * 100, 2),
            "detail": detail,
        }

    def estimate_all_models(self, content: str) -> Dict:
        """Estimate token count and cost across all models."""
        results = {}
        all_models = self.config.get_all_models()

        for model_id, model_config in all_models.items():
            estimator = TokenEstimator(
                model=model_id,
                chars_per_token=model_config.get("chars_per_token", 3.5)
            )
            tokens = estimator.estimate(content)
            cost = estimator.estimate_cost(content, model_config)

            results[model_id] = {
                "name": model_config.get("name", model_id),
                "tokens": tokens,
                "cost_usd": cost["total_cost"],
                "max_context": model_config.get("max_context", 128000),
                "context_usage_pct": round(tokens / model_config.get("max_context", 128000) * 100, 2),
            }

        # Sort by cost
        sorted_results = dict(
            sorted(results.items(), key=lambda x: x[1]["cost_usd"])
        )

        return {
            "content_length": len(content),
            "models": sorted_results,
            "cheapest": next(iter(sorted_results.items())) if sorted_results else None,
            "most_expensive": list(sorted_results.items())[-1] if sorted_results else None,
        }

    def benchmark(self, content: str) -> Dict:
        """Benchmark all compression strategies on content."""
        results = {}
        original_tokens = self.estimator.estimate(content)

        for strategy in ["conservative", "balanced", "aggressive"]:
            result = self.compress(content, strategy=strategy)
            results[strategy] = {
                "tokens": result["compressed_tokens"],
                "reduction_pct": result["reduction_pct"],
                "time_ms": result["compression_time_ms"],
                "tokens_saved": result["tokens_saved"],
            }

        return {
            "original_tokens": original_tokens,
            "original_length": len(content),
            "strategies": results,
            "recommendation": self._recommend_strategy(results, original_tokens),
        }

    def get_dashboard(self, days: int = 7) -> Dict:
        """Get token usage dashboard data."""
        history = self._load_history()
        now = time.time()
        cutoff = now - (days * 86400)

        recent = [h for h in history if h.get("timestamp", 0) >= cutoff]

        total_tokens = sum(h.get("original_tokens", h.get("tokens", 0)) for h in recent)
        total_saved = sum(h.get("tokens_saved", 0) for h in recent if "tokens_saved" in h)
        total_compressions = sum(1 for h in recent if h.get("type") == "compress")
        total_analyses = sum(1 for h in recent if h.get("type") != "compress")

        # Strategy distribution
        strategy_counts = {}
        for h in recent:
            s = h.get("strategy", "unknown")
            strategy_counts[s] = strategy_counts.get(s, 0) + 1

        # Daily breakdown
        daily = {}
        for h in recent:
            ts = h.get("timestamp", 0)
            day_key = time.strftime("%Y-%m-%d", time.localtime(ts))
            if day_key not in daily:
                daily[day_key] = {"tokens": 0, "saved": 0, "operations": 0}
            daily[day_key]["tokens"] += h.get("original_tokens", h.get("tokens", 0))
            daily[day_key]["saved"] += h.get("tokens_saved", 0)
            daily[day_key]["operations"] += 1

        return {
            "period_days": days,
            "total_operations": len(recent),
            "total_tokens_processed": total_tokens,
            "total_tokens_saved": total_saved,
            "total_compressions": total_compressions,
            "total_analyses": total_analyses,
            "avg_reduction_pct": round(
                sum(h.get("reduction_pct", 0) for h in recent if "reduction_pct" in h) /
                max(total_compressions, 1), 1
            ),
            "strategy_distribution": strategy_counts,
            "daily_breakdown": daily,
            "history_entries": len(history),
        }

    def _calculate_optimization_potential(self, content_analysis: Dict,
                                          token_detail: Dict,
                                          line_analysis: Dict) -> Dict:
        """Calculate overall optimization potential."""
        potential = 0
        reasons = []

        # Check for removable content
        patterns = content_analysis.get("patterns", {})
        stats = content_analysis.get("statistics", {})

        # ANSI codes
        if "ansi_escape" in patterns:
            pct = patterns["ansi_escape"]["pct_of_total"]
            potential += pct * 0.9
            reasons.append(f"ANSI codes ({pct:.1f}%)")

        # Blank lines
        blank_pct = stats.get("blank_lines", 0) / max(stats.get("total_lines", 1), 1) * 100
        if blank_pct > 10:
            potential += blank_pct * 0.5
            reasons.append(f"Blank lines ({blank_pct:.1f}%)")

        # Duplicates
        if "repeated_line" in patterns:
            pct = patterns["repeated_line"]["pct_of_total"]
            potential += pct * 0.8
            reasons.append(f"Duplicate lines ({pct:.1f}%)")

        # Long lines
        if "long_line" in patterns:
            pct = patterns["long_line"]["pct_of_total"]
            potential += pct * 0.3
            reasons.append(f"Long lines ({pct:.1f}%)")

        # Comments
        if "markdown_header" in patterns:
            count = patterns["markdown_header"]["count"]
            if count > 5:
                potential += min(count * 0.5, 5)
                reasons.append(f"Comment/header lines ({count})")

        # Content type bonus
        content_type = content_analysis.get("classification", {}).get("type", "")
        if content_type == "log":
            potential += 15
            reasons.append("Log content (high optimization potential)")
        elif content_type == "code":
            potential += 5
            reasons.append("Code content (moderate optimization)")

        potential = min(potential, 80)

        # Recommend strategy
        if potential > 40:
            recommended = "aggressive"
        elif potential > 20:
            recommended = "balanced"
        else:
            recommended = "conservative"

        return {
            "potential_pct": round(potential, 1),
            "recommended_strategy": recommended,
            "reasons": reasons,
        }

    def _apply_custom_rules(self, optimization: Dict, rules: Dict) -> Dict:
        """Apply custom rules to optimization analysis."""
        # Custom rules can override strategy recommendation
        if "strategy" in rules:
            optimization["recommended_strategy"] = rules["strategy"]

        # Custom preserve patterns
        if "preserve" in rules:
            existing = optimization.get("reasons", [])
            optimization["reasons"] = existing + [f"Custom rules applied: {len(rules.get('preserve', []))} patterns preserved"]

        return optimization

    def _preserve_patterns(self, content: str, patterns: List[str]) -> tuple:
        """Preserve content matching patterns by replacing with placeholders."""
        import re
        preserved = {}
        result = content

        for i, pattern in enumerate(patterns):
            placeholder = f"__TOKENFORGE_PRESERVE_{i}__"
            matches = re.findall(pattern, content)
            if matches:
                preserved[placeholder] = matches
                result = re.sub(pattern, placeholder, result)

        return result, preserved

    def _restore_patterns(self, content: str, preserved: Dict) -> str:
        """Restore preserved patterns."""
        result = content
        for placeholder, matches in preserved.items():
            # Restore first match for each placeholder
            if matches:
                result = result.replace(placeholder, matches[0], 1)
        return result

    def _truncate_to_tokens(self, content: str, max_tokens: int) -> tuple:
        """Truncate content to approximately max_tokens."""
        lines = content.split("\n")
        result_lines = []
        current_tokens = 0

        for line in lines:
            line_tokens = self.estimator.estimate(line)
            if current_tokens + line_tokens > max_tokens:
                break
            result_lines.append(line)
            current_tokens += line_tokens

        result = "\n".join(result_lines)
        actual_tokens = self.estimator.estimate(result)
        return result, actual_tokens

    def _load_rules(self, rules_path: str) -> Dict:
        """Load custom rules from YAML or JSON file."""
        path = Path(rules_path)
        if not path.exists():
            return {}

        try:
            if path.suffix in (".yaml", ".yml"):
                # Simple YAML parser (no PyYAML dependency)
                return self._parse_simple_yaml(path.read_text(encoding="utf-8"))
            elif path.suffix == ".json":
                return json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            pass

        return {}

    def _parse_simple_yaml(self, content: str) -> Dict:
        """Parse simple YAML without external dependencies."""
        result = {}
        current_section = None

        for line in content.split("\n"):
            stripped = line.strip()
            if not stripped or stripped.startswith("#"):
                continue

            if line.startswith("  ") and ":" in stripped:
                # Key-value pair
                key, _, value = stripped.partition(":")
                key = key.strip()
                value = value.strip().strip('"').strip("'")

                if current_section and current_section in result:
                    if isinstance(result[current_section], dict):
                        # Try to parse value
                        if value.lower() == "true":
                            value = True
                        elif value.lower() == "false":
                            value = False
                        elif value.isdigit():
                            value = int(value)
                        result[current_section][key] = value
            elif ":" in stripped and not line.startswith(" "):
                # Section header
                key, _, value = stripped.partition(":")
                key = key.strip()
                value = value.strip().strip('"').strip("'")
                current_section = key

                if value:
                    result[key] = value
                else:
                    result[key] = {}

        return result

    def _save_to_history(self, data: Dict) -> None:
        """Save operation to history."""
        if not self.config.get("history.enabled", True):
            return

        history_path = self.config.get_history_path()
        history_path.parent.mkdir(parents=True, exist_ok=True)

        try:
            history = self._load_history()
            data["timestamp"] = time.time()

            history.append(data)

            # Trim to max entries
            max_entries = self.config.get("history.max_entries", 10000)
            if len(history) > max_entries:
                history = history[-max_entries:]

            with open(history_path, "w", encoding="utf-8") as f:
                json.dump(history, f, ensure_ascii=False)
        except Exception:
            pass  # History is non-critical

    def _load_history(self) -> List[Dict]:
        """Load operation history."""
        history_path = self.config.get_history_path()

        if not history_path.exists():
            return []

        try:
            with open(history_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return []

    def _recommend_strategy(self, results: Dict, original_tokens: int) -> Dict:
        """Recommend best strategy based on benchmark results."""
        best = min(results.items(), key=lambda x: x[1]["time_ms"])

        # Consider reduction vs time trade-off
        best_reduction = max(results.items(), key=lambda x: x[1]["reduction_pct"])

        if best_reduction[1]["reduction_pct"] - best[1]["reduction_pct"] > 10:
            recommended = best_reduction[0]
            reason = f"Highest reduction ({best_reduction[1]['reduction_pct']}%)"
        else:
            recommended = best[0]
            reason = f"Best time/reduction ratio"

        return {
            "recommended_strategy": recommended,
            "reason": reason,
            "details": results,
        }
